"""Complete missing mapElem frame inventory; inert archive data only.

Only the isolated map-elements-extra-v1 batch and its dated documentation are
written. No source program, original client, aggregator or Git operation runs.
"""
import argparse
from collections import Counter
import hashlib
from importlib import util
import io
import json
from pathlib import Path
import re
import zipfile
from PIL import Image, ImageDraw, __version__ as PILLOW_VERSION

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / 'assets/native-client-maps/map-elements-extra-v1'
DOC = ROOT / 'docs/NATIVE_MAP_ELEMENTS_EXTRA_20261129.json'
ARCHIVE = ROOT / '.artifacts/reference-inputs/QQTang-Local-v1.3.4.zip'
ARCHIVE_SHA = 'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7'
PREFIX = 'QQTang-Local/runtime/client-patched/'
spec = util.spec_from_file_location('map_elements_codec', ROOT / 'scripts/native-ui-format.py')
codec = util.module_from_spec(spec)
spec.loader.exec_module(codec)


def require(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def ref(path):
    path = path.resolve(strict=True)
    require(path.is_relative_to(ROOT), 'Reference escaped project')
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': sha(path.read_bytes())}


def save(path, raw, check=False, immutable=False):
    path = path.resolve()
    require(path.is_relative_to(HERE.resolve()) or path in (DOC.resolve(), DOC.with_suffix('.md').resolve()),
            'Map output escaped isolated scope')
    for parent in (path, *path.parents):
        if parent == ROOT:
            break
        require(not parent.exists() or not (parent.is_symlink() or getattr(parent, 'is_junction', lambda: False)()),
                'Map output traverses link')
    if check or (immutable and path.exists()):
        require(path.read_bytes() == raw, 'Immutable/read-only map replay differs: ' + str(path))
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)


def save_json(path, value, check=False, immutable=False):
    save(path, (json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + '\n').encode('utf-8'), check, immutable)


def save_png(path, picture, check=False):
    stream = io.BytesIO()
    picture.save(stream, format='PNG', optimize=True)
    save(path, stream.getvalue(), check)
    with Image.open(path) as actual:
        require((actual.mode, actual.size, actual.tobytes()) == (picture.mode, picture.size, picture.tobytes()),
                'Saved map PNG pixel replay differs')


def freeze_selection(check=False):
    path = HERE / 'frozen-missing-selection-20261129.json'
    if path.exists():
        return json.loads(path.read_bytes())
    require(not check, 'Missing immutable map selection')
    coverage = ROOT / 'docs/native-art-coverage-20261129.json'
    current = json.loads(coverage.read_bytes())
    selected = ROOT / 'assets/native-client-maps/selected-v1/manifest.json'
    manifest = json.loads(selected.read_bytes())
    missing = [r for r in current['resources'] if r['nativePath'].lower().startswith('object/mapelem/')
               and r['preparedCandidateCount'] == 0]
    require(len(missing) == 230, 'Expected exactly230 mapElem paths with no prepared candidate')
    prepared = {r['nativePath'].casefold() for r in manifest['items']}
    require(not any(r['nativePath'].casefold() in prepared for r in missing), 'Missing selection overlaps prepared map candidate')
    value = {'schemaVersion': 1, 'capturedOn': '2026-11-29', 'coverageSnapshot': ref(coverage),
             'selectedMapManifestAtCapture': ref(selected), 'preparedNativePathCountAtCapture': len(prepared),
             'policy': 'Only exact230 no-prepared-candidate paths, not all uninstalled/rejected candidate maps. Frozen source list remains stable when root changes aggregate.',
             'items': missing, 'priorIncompleteSequenceResources': manifest['excludedUnexportedResources'],
             'staticSourcePathInventoryIsNotActiveRuntimeReachability': True, 'wholeGamePercentage': None}
    save_json(path, value, immutable=True)
    return value


def natural(value):
    return [int(s) if s.isdigit() else s for s in re.split(r'(\d+)', value)]


def make_pages(classes, resources):
    """Keep related complete resources contiguous, deduplicating exactRGBA only."""
    groups = []
    seen = set()
    for resource in resources:
        indices = [p['classIndex'] for p in resource['positions'] if not p['empty'] and p['classIndex'] not in seen]
        indices = list(dict.fromkeys(indices))
        seen.update(indices)
        if not indices:
            continue
        c = [classes[i] for i in indices]
        kind = ('large' if any(max(v['size']) > 500 and min(v['size']) > 200 for v in c)
                else 'strip' if any(max(v['size']) > 200 for v in c)
                else 'opaque-terrain' if all(v['sourceFullyOpaque'] for v in c) else 'alpha-object-state')
        groups.append((resource['family'], kind, indices))
    pages = []
    for family, kind, indices in groups:
        columns, rows = {'large': (1, 1), 'strip': (2, 3), 'opaque-terrain': (6, 4), 'alpha-object-state': (6, 4)}[kind]
        capacity = columns * rows
        if pages and (pages[-1]['family'], pages[-1]['kind']) == (family, kind) and len(pages[-1]['classIndices']) + len(indices) <= capacity:
            pages[-1]['classIndices'].extend(indices)
        else:
            require(len(indices) <= capacity, 'A source sequence exceeds page geometry; explicit sequence split required')
            pages.append({'id': f'map-elements-{len(pages)+1:02}', 'family': family, 'kind': kind,
                          'columns': columns, 'rows': rows, 'classIndices': indices, 'requestedSize': [1536, 1024]})
    require(sorted(i for p in pages for i in p['classIndices']) == list(range(len(classes))), 'Map class page coverage differs')
    return pages


def source_contact(classes, page, check=False):
    # Debug/reference layout only. Source art never becomes output pixels/masks.
    columns, rows = page['columns'], page['rows']
    width, height = 256, 256
    if page['kind'] == 'strip':
        width, height = 640, 320
    elif page['kind'] == 'large':
        width, height = 1200, 1080
    sheet = Image.new('RGB', (columns * width, rows * height), '#e9e3d8')
    draw = ImageDraw.Draw(sheet)
    members = []
    for slot, index in enumerate(page['classIndices']):
        record = classes[index]
        picture = Image.open(ROOT / record['sourcePng']['file']).convert('RGBA')
        scale = min(4, (width-28)/picture.width, (height-82)/picture.height)
        picture = picture.resize((max(1, round(picture.width*scale)), max(1, round(picture.height*scale))), Image.Resampling.NEAREST)
        left, top = slot % columns * width, slot // columns * height
        first = record['positions'][0]
        draw.text((left+5, top+5), f'C{index:03} {first["resourceKey"]} f{first["frameIndex"]}', fill='#244c41')
        x, y = left+(width-picture.width)//2, top+28+(height-82-picture.height)//2
        draw.rectangle((x-1,y-1,x+picture.width,y+picture.height), outline='#97a199')
        sheet.paste(picture, (x,y), picture)
        draw.text((left+5, top+height-45), f'{record["size"]} off={first["frameOffset"]} A={record["alphaExtrema"]}', fill='#244c41')
        draw.text((left+5, top+height-25), f'{len(record["positions"])} exactRGBA positions', fill='#244c41')
        members.append({'classIndex': index, 'sourcePng': record['sourcePng'],
                        'absolutePath': str((ROOT/record['sourcePng']['file']).resolve()), 'positions': record['positions']})
    path = HERE / f'source-contact-{page["id"].rsplit("-",1)[1]}.png'
    save_png(path, sheet, check)
    record = {'schemaVersion':1, **ref(path), 'absolutePath': str(path.resolve()), 'pageSpec': page,
              'members': members, 'referenceOnly':True, 'notRuntimeArt':True,
              'purpose':'Complete sourceRGBA, all ordered frame positions, facing/state and native geometry reference only; no source pixels/Alpha in own art',
              'sourceCodeExecuted':False}
    save_json(Path(str(path)+'.source.json'), record, check)
    return record


def sources(check=False):
    frozen = freeze_selection(check)
    with ARCHIVE.open('rb') as stream:
        require(hashlib.file_digest(stream,'sha256').hexdigest()==ARCHIVE_SHA, 'Pinned map archive SHA differs')
    production_path = ROOT / 'assets/maps/production-index.json'
    production = json.loads(production_path.read_bytes())
    binding = {e['candidatePath'].replace(chr(92),'/').casefold():e for e in production['elements']}
    classes, resources, lookup = [], [], {}
    with zipfile.ZipFile(ARCHIVE) as archive:
        package = archive.read(PREFIX+'data/object.pkg')
        index = archive.read(PREFIX+'data/object.idx')
        entries = {e['path'].replace(chr(92),'/').casefold():e for e in codec.reader.parse_index(index,len(package))['entries']}
        for selected in sorted(frozen['items'], key=lambda r:natural(r['nativePath'])):
            native = selected['nativePath']
            entry = entries[native.casefold()]
            raw, compressed_sha = codec.reader.unpack_resource(package,entry)
            require(sha(raw)==selected['sourceSha256'], 'Pinned source map resource SHA differs')
            metadata,_ = codec.reader.inspect_dimg(raw,metadata_only=True)
            require(metadata['strictDeclaredStructureAccepted'] and not metadata['trailingByteLength'], 'Unparsed native map structure')
            stem = Path(native).stem
            number = int(re.search(r'(\d+)',stem).group(1))
            state = stem.rsplit('_',1)[-1]
            stand_path = re.sub(r'_(die|trigger|move)\.img$', '_stand.img',native.casefold())
            e = binding.get(stand_path)
            geometry = None if e is None else {'elementId':e['elementId'],'candidateStandPath':e['candidatePath'],
                'footprintCells':e['footprintCells'],'gridAttrRaw':e['gridAttr'],'mapElemOffsetRaw':e['mapElemOffsetRaw'],
                'lifeTimeRaw':e['lifeTime'],'canMoveRaw':e['canMove'],'usedBySourceMapCount':e['usedByMapCount'],
                'usedBySourceMaps':e['usedByMaps'],'bindingStatus':e['familyMappingStatus'],
                'actionPathAssociation':'Exact same-family elem-number stem; action suffix filename association is candidate, not native lookup/timing proof'}
            positions=[]
            for frame in metadata['frames']:
                position={'nativePath':native,'resourceKey':stem,'resourceNumber':number,'family':native.split('/')[2],
                    'stateSuffix':state,'frameIndex':frame['index'],'empty':frame['empty'],'frameOffset':frame['frameOffset'],
                    'classIndex':None}
                if not frame['empty']:
                    picture=codec.decode_native_frame(raw,frame)
                    key=(picture.size,sha(picture.tobytes()))
                    if key not in lookup:
                        ordinal=len(classes);lookup[key]=ordinal;png=HERE/'source-decoded'/f'class-{ordinal:03}.png'
                        save_png(png,picture,check)
                        save_json(Path(str(png)+'.source.json'),{'schemaVersion':1,**ref(png),'sourceArchiveSha256':ARCHIVE_SHA,
                            'nativePath':native,'sourcePackageEntry':entry,'sourceContainerSha256':sha(raw),'sourceFrame':frame,
                            'decodedRgbaSha256':key[1],'referenceOnly':True,'notRuntimeArt':True,'originalProgramExecuted':False},check)
                        classes.append({'classIndex':ordinal,'size':list(picture.size),'decodedRgbaSha256':key[1],'sourcePng':ref(png),
                            'alphaExtrema':list(picture.getchannel('A').getextrema()),'sourceFullyOpaque':picture.getchannel('A').getextrema()==(255,255),
                            'positions':[]})
                    position['classIndex']=lookup[key]
                    classes[position['classIndex']]['positions'].append(position.copy())
                positions.append(position)
            resources.append({'nativePath':native,'family':native.split('/')[2],'resourceKey':stem,'resourceNumber':number,
                'stateSuffix':state,'sourcePacked':True,'sourceLoose':False,'sourcePackageEntry':entry,
                'sourceSha256':sha(raw),'compressedSha256':compressed_sha,'metadata':metadata,'positions':positions,
                'mapGeometryCandidate':geometry,'sourceFrameDurationMs':None,'nativeSequencePhaseMeaningVerified':False,
                'unboundGeometryPolicy':'Keep every original frame size/offset/header and fullRGBA; never infer collision/occlusion/edge mask from alpha or resource number'})
    require(len(resources)==230 and sum(len(r['positions']) for r in resources)==615 and len(classes)==498,
            'Map source230/615/498 census differs')
    pages=make_pages(classes,resources)
    contacts=[source_contact(classes,page,check) for page in pages]
    value={'schemaVersion':1,'id':'native-map-elements-extra-v1','capturedOn':'2026-11-29','sourceArchive':ref(ARCHIVE),
        'sourceArchiveIdentity':'community-patched-client-data; official original/target version unverified',
        'frozenMissingSelection':ref(HERE/'frozen-missing-selection-20261129.json'),'productionGeometryEvidence':ref(production_path),
        'sourcePackageSha256':sha(package),'sourceIndexSha256':sha(index),'sourcePackageBytes':len(package),
        'resourceCount':230,'declaredPositions':615,'nonemptyPositions':609,'structuralEmptyPositions':6,
        'independentRgbaClasses':498,'aliasClasses':[c for c in classes if len(c['positions'])>1],
        'familyResources':dict(Counter(r['family'] for r in resources)),
        'frameCountDistribution':dict(Counter(str(r['metadata']['frameCount']) for r in resources)),
        'candidateGeometryBoundResources':sum(r['mapGeometryCandidate'] is not None for r in resources),
        'resources':resources,'uniqueRgbaClasses':classes,'pageSpecs':pages,'sourceContacts':contacts,
        'preservationLocks':['Every declared position/order including6 empty markers','all frame dimensions/offsets','declared canvas/directions/unknown header words',
            'all nonpixel bytes','source map grid attributes/footprint/offset unchanged','ordered distinct sourceRGBA receives distinct own frame art; only fullRGBA exact aliases may reuse'],
        'gridPitchEvidence':{'pixels':40,'report':ref(ROOT/'docs/MAP_ANCHOR_EVIDENCE_20261028.md'),
            'mapFrameOffsetCombinationKnown':False,'combinedRenderOrigin':None,'occlusionAndEdgeMaskMeaningVerified':False},
        'sourcePixelsReused':False,'sourceAlphaUsedToMaskOwnArt':False,'sourceCodeExecuted':False,
        'sourceTimingVerified':False,'nativeRuntimeVerified':False,'geometryAccepted':False,'visualAccepted':False,
        'allMapArtComplete':False,'wholeGamePercentage':None,'pillowVersion':PILLOW_VERSION}
    save_json(HERE/'source-records.json',value,check)
    save_json(HERE/'source-contract.json',{'schemaVersion':1,'sourceRecords':ref(HERE/'source-records.json'),
        'sourceArchiveSha256':ARCHIVE_SHA,'items':resources,'nativeRuntimeVerified':False,'sourceTimingVerified':False,
        'providedClientMutated':False},check)
    print(json.dumps({k:value[k] for k in ('resourceCount','declaredPositions','nonemptyPositions','structuralEmptyPositions','independentRgbaClasses','candidateGeometryBoundResources')}),
          'pages',len(pages),'contract',ref(HERE/'source-contract.json')['sha256'])
    return value


def reference_materials(source, check=False):
    original=Path('F:/work/image/designs/world-map-original-20260925/world-map-original.png')
    destination=HERE/'style-reference-world-map.png'
    raw=original.read_bytes()
    save(destination,raw,check,immutable=True)
    save_json(Path(str(destination)+'.source.json'),{'schemaVersion':1,**ref(destination),
        'originalAbsolutePath':str(original.resolve()),'originalSha256':sha(raw),'copiedOn':'2026-11-29',
        'actuallyViewedOriginalOn':'2026-11-29','purpose':'Primary map drawing, Daoist architecture/rocks/plants, environment palette, round Q proportions and painted materials; UI text/layout excluded',
        'operation':'Byte-identical current original snapshot; no image editing','acceptance':'User supplied visual direction, not map geometry/runtime approval'},check,immutable=True)
    production=json.loads((ROOT/'assets/maps/production-index.json').read_bytes())
    by_id={e['elementId']:e for e in production['elements']}
    by_native={r['nativePath']:r for r in source['resources']}
    for page in source['pageSpecs']:
        peers={}
        for index in page['classIndices']:
            # Cross-family exactRGBA aliases may have inconsistent old own stand
            # candidates. Keep primary page family peers; list all aliases in job.
            for position in source['uniqueRgbaClasses'][index]['positions']:
                if position['family'] != page['family']:
                    continue
                geometry=by_native[position['nativePath']]['mapGeometryCandidate']
                if geometry:
                    e=by_id[geometry['elementId']]
                    peers[e['elementId']]=e
        if not peers:
            continue
        columns=min(6,len(peers));cellw,cellh=256,240
        sheet=Image.new('RGB',(columns*cellw,((len(peers)+columns-1)//columns)*cellh),'#eae5d9')
        draw=ImageDraw.Draw(sheet);members=[]
        for slot,(element,e) in enumerate(sorted(peers.items())):
            art=e['runtimeOriginalArt'];path=ROOT/art['file']
            require(sha(path.read_bytes())==art['sha256'],'Existing own map peer bytes changed')
            image=Image.open(path).convert('RGBA');scale=min(1,(cellw-24)/image.width,(cellh-60)/image.height)
            image=image.resize((max(1,round(image.width*scale)),max(1,round(image.height*scale))),Image.Resampling.LANCZOS)
            left,top=slot%columns*cellw,slot//columns*cellh
            sheet.paste(image,(left+(cellw-image.width)//2,top+25+(cellh-60-image.height)//2),image)
            draw.text((left+5,top+5),f'{element} {Path(art["file"]).stem.split("-",1)[-1]}',fill='#244c41')
            draw.text((left+5,top+cellh-25),'OWN CANDIDATE / NOT USER ACCEPTED',fill='#653f2b')
            members.append({'elementId':element,'file':art['file'],'absolutePath':str(path.resolve()),'sha256':art['sha256'],
                'purpose':'Existing project stand identity/material reference for corresponding die/trigger sequence; static candidate is not accepted animation',
                'sourceArtworkRecord':art})
        path=HERE/f'own-peer-contact-{page["id"].rsplit("-",1)[1]}.png'
        save_png(path,sheet,check)
        save_json(Path(str(path)+'.source.json'),{'schemaVersion':1,**ref(path),'absolutePath':str(path.resolve()),
            'pageId':page['id'],'members':members,'userVisualAccepted':False,
            'purpose':'Matching own Daoist Q stand candidates; continuity reference only. Every source member is explicitly listed.'},check)


def image_jobs(source, check=False):
    observed_path=HERE/'designs-observed.json'
    observed=json.loads(observed_path.read_bytes())
    descriptions={int(k):v for k,v in observed['designs'].items()}
    actually_viewed=set(observed['actuallyViewedSourcePages'])
    actually_viewed_peers=set(observed['actuallyViewedOwnPeerPages'])
    jobs=[];pending=[]
    for page in source['pageSpecs']:
        number=int(page['id'].rsplit('-',1)[1])
        if any(i not in descriptions for i in page['classIndices']):
            pending.append({'pageId':page['id'],'classIndices':page['classIndices'],'status':'source contact requires actual view and individual design'});continue
        require(number in actually_viewed,'Source page has not actually been opened')
        styles=[HERE/'style-reference-world-map.png']
        peer=HERE/f'own-peer-contact-{number:02}.png'
        if peer.exists():
            require(number in actually_viewed_peers,'Matching own peer contact has not actually been opened')
            styles.append(peer)
        styles.append(HERE/f'source-contact-{number:02}.png')
        refs=[]
        for path in styles:
            provenance=json.loads(Path(str(path)+'.source.json').read_bytes())
            refs.append({**ref(path),'absolutePath':str(path.resolve()),'purpose':provenance['purpose'],
                         'referenceProvenance':ref(Path(str(path)+'.source.json')),
                         'allCompositeMembers':provenance.get('members',[]),
                         'originalAbsolutePath':provenance.get('originalAbsolutePath')})
        require(len(refs)<=5,'Too many map image references')
        cells=[];clauses=[]
        for slot,index in enumerate(page['classIndices']):
            c=source['uniqueRgbaClasses'][index];first=c['positions'][0]
            cells.append({'cellIndex':slot,'row':slot//page['columns'],'column':slot%page['columns'],
                          'classIndex':index,'sourceNativeSize':c['size'],'sourceFullyOpaque':c['sourceFullyOpaque'],
                          'orderedSourcePositionsAndExactRgbaAliases':c['positions'],'individualDesign':descriptions[index]})
            clauses.append(f'第{slot+1}格，第{slot//page["columns"]+1}行第{slot%page["columns"]+1}列，C{index:03}，{first["resourceKey"]} 原帧{first["frameIndex"]}，完整原生框{c["size"]}：{descriptions[index]}')
        unused=list(range(len(cells),page['columns']*page['rows']))
        prompt=('为《灵葫大作战》绘制可拆分的原创道家Q版地图图元完整状态图集。\n'
            f'画布1536×1024，严格{page["columns"]}列×{page["rows"]}行，行优先顺序，固定等大格。只画本页列出的对象/破坏残片/触发状态。\n'
            '第1参考为用户当前地图：沿用温润青玉、朱砂漆木、象牙白石、少量暖金和清透湖蓝，圆润Q版体块，精细但小尺寸可辨的描边及柔和手绘明暗。不可复制地图UI、标签或完整场景。'
            '自有同类接触表只用于同一物体静态外观与材质连续，未获用户动画验收；最后的源图接触表只参考每格的物件用途、前后左右、阶段和完整原生框比例，必须重绘成我们的原创道家Q版，不保留原像素。\n'
            '相机固定为原图正面偏俯视的地图图元视角，无透视镜头变化；一组连续阶段必须是同一物体相同材质同一尺度，破碎由完整裂开到碎屑扩散，触发依次下压/爆裂/降层。各阶段不能简单复制同一帧，也不能仅换色。'
            '保留每个完整原生框内的相对构图和基座位置，原生框大小/偏移不同的阶段依源接触表形变演进；不以可见物的中心替代原框注册。输出完整对象和全部飞散碎片、烟尘/火花，不裁尖、不掉零件。\n'
            '本页所有独立物件及残片之外必须为真实RGBA透明Alpha0，不画地面、投影底板、纸卡、棋盘格、背景色、发光矩形、画框、文字、编号、格线或水印。形体与所有粒子距离所在格边至少24px，格间保留至少48px清晰透明隔离带，不得跨格。'
            '冰晶/火焰/白烟仍需有可见非透明颜色和体积，不能把整个阶段擦空。\n'
            + '\n'.join(clauses)+'\n'
            + ('未使用格（按1开始编号）'+','.join(str(i+1) for i in unused)+'整格必须真实Alpha0，不生成任何图形。\n' if unused else '全部格均有目标，无空格。\n')
            + '只返回单张真实透明图集。不能用文字说明或接触表截图替代成图。')
        prompt_path=HERE/'image-jobs'/f'{page["id"]}.txt'
        save(prompt_path,prompt.encode('utf-8'),check,immutable=True)
        job={'schemaVersion':1,'id':page['id'],'state':'ready-not-generated','art_source':'host_image',
             'tool':'image_gen.imagegen via root agent','transparent_background':True,'requestedSize':[1536,1024],
             'pageSpec':page,'sourceContract':ref(HERE/'source-contract.json'),'sourceRecords':ref(HERE/'source-records.json'),
             'promptFile':ref(prompt_path),'promptAbsolutePath':str(prompt_path.resolve()),'references':refs,
             'referenced_image_paths':[r['absolutePath'] for r in refs],'cells':cells,'unusedCellIndices':unused,
             'outputPngAbsolutePath':str((HERE/f'mother-{number:02}.png').resolve()),
             'allReferencesActuallyViewedOn':'2026-11-29','newImageGenerationPerformed':False,'visualAccepted':False,
             'nativeRuntimeVerified':False,'sourceTimingVerified':False,'allMapArtComplete':False}
        path=HERE/'image-jobs'/f'{page["id"]}.json'
        save_json(path,job,check,immutable=True)
        jobs.append({**ref(path),'absolutePath':str(path.resolve()),'jobId':page['id'],'targetClassCount':len(cells),
                     'referenceCount':len(refs),'grid':[page['columns'],page['rows']]})
    queue={'schemaVersion':1,'capturedOn':'2026-11-29','sourceContract':ref(HERE/'source-contract.json'),
           'sourcePaths':230,'declaredFramePositions':615,'nonemptyFramePositions':609,'structuralEmpties':6,
           'independentRgbaClasses':498,'ready':jobs,'pendingActualSourceViewAndDesign':pending,
           'successfulGeneratedImages':0,'newImageGenerationPerformed':False,'nativeExports':0,
           'allMapArtComplete':False,'staticSourceInventoryIsNotActualRuntimeReachability':True}
    save_json(HERE/'image-job-queue.json',queue,check)
    save_json(DOC,{'schemaVersion':1,'stage':'Recoverable source/design preparation; not generated or exported',
        'sourceContract':ref(HERE/'source-contract.json'),'sourceRecords':ref(HERE/'source-records.json'),
        'imageJobQueue':ref(HERE/'image-job-queue.json'),'readyJobCount':len(jobs),'pendingPageCount':len(pending),
        'sourcePaths':230,'sourceFramePositions':615,'sourceNonemptyPositions':609,'sourceStructuralEmptyPositions':6,
        'independentRgbaClasses':498,'aliasClassCount':len(source['aliasClasses']),
        'sourceTrailingBytes':0,'allDirections':1,'candidateGeometryBoundResources':source['candidateGeometryBoundResources'],
        'geometryUnboundResources':230-source['candidateGeometryBoundResources'],
        'originalIncompleteSevenPathSetsRetained':json.loads((HERE/'frozen-missing-selection-20261129.json').read_bytes())['priorIncompleteSequenceResources'],
        'knownLimits':['137 map geometry associations are candidates;93 remain unbound, no field invented',
            'Source phase order preserved but milliseconds/loop/native phase meanings unknown',
            'Cross-family exactRGBA aliases share newly authored picture; old own static peer identities can conflict and are not automatically accepted',
            'Existing map candidates have no established user bulk approval; matching peers recorded as unaccepted candidates',
            'Source path inventory is not verified startup/in-game reachability and is no whole-game percentage'],
        'newImageGenerationPerformed':False,'successfulGeneratedImages':0,'nativeExportCount':0,
        'sourceProgramsExecuted':False,'actualClientMutated':False,'visualAccepted':False,
        'geometryAccepted':False,'sourceTimingVerified':False,'nativeRuntimeVerified':False,'allMapArtComplete':False},check)
    save(DOC.with_suffix('.md'),(
        '# 地图图元补齐准备记录（2026-11-29）\n\n'
        f'固定 ZIP 中 230 条无候选路径共有 615 声明帧位：609 非空、6 原结构空位。完整尺寸+RGBA 精确去重后 498 类、71 组同源别名；无尾字节，方向字段均为 1。\n\n'
        f'当前仅 {len(jobs)} 页已实际打开对应源图/参考并逐格设计，{len(pending)} 页仍待实际看图和设计。实际生成 0 张、原生导出 0 条；准备页不算成图。\n\n'
        '不可变任务、逐图绝对参考路径和拼图全部成员见 `assets/native-client-maps/map-elements-extra-v1/image-job-queue.json` 与其逐页 JSON。主风格快照源为 `F:/work/image/designs/world-map-original-20260925/world-map-original.png`；自有同类静态候选仅作连续性参照，没有用户整批验收。\n\n'
        '原 7 套未齐序列均列入本批全部帧合同，不以代表静帧代替。137 路径可关联旧生产元素候选，93 条绑定未知；原占地/格属性/偏移均不改，原生连边、遮挡语义与实速仍未验。整款游戏全部美术、手游、原版运行均未完成验收。\n'
    ).encode('utf-8'),check)
    print('ready',len(jobs),'pending',len(pending),'queue',ref(HERE/'image-job-queue.json')['sha256'])


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',action='store_true')
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--references',action='store_true')
    parser.add_argument('--jobs',action='store_true')
    args=parser.parse_args()
    if args.source:
        sources(args.check)
    elif args.references:
        reference_materials(json.loads((HERE/'source-records.json').read_bytes()),args.check)
    elif args.jobs:
        image_jobs(json.loads((HERE/'source-records.json').read_bytes()),args.check)
    else:
        parser.error('Use --source; generation/gate/export stages will be added after actual source inspection')


if __name__=='__main__':
    main()
