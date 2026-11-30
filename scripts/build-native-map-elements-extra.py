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
import struct
import zipfile
import zlib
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
    # Inspect the lexical path before resolution, so a junction cannot disappear
    # from the safety check by resolving into another directory.
    lexical=path.absolute()
    for parent in (lexical, *lexical.parents):
        if parent == ROOT:
            break
        require(not parent.exists() or not (parent.is_symlink() or getattr(parent, 'is_junction', lambda: False)()),
                'Map output traverses link')
    path=lexical.resolve()
    require(HERE.resolve().is_relative_to(ROOT.resolve()),'Isolated map batch resolved outside project')
    require(path.is_relative_to(HERE.resolve()) or path in (DOC.resolve(), DOC.with_suffix('.md').resolve()),
            'Map output escaped isolated scope')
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


def image_jobs(source, check=False, documentation=True):
    observed_path=HERE/'designs-observed.json'
    observed=json.loads(observed_path.read_bytes())
    descriptions={int(k):v for k,v in observed['designs'].items()}
    render_roles={int(k):v for k,v in observed.get('renderRoles',{}).items()}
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
            if index in render_roles:
                cellw,cellh=1536/page['columns'],1024/page['rows']
                ratio=min((cellw-48)/c['size'][0],(cellh-48)/c['size'][1])
                w,h=c['size'][0]*ratio,c['size'][1]*ratio
                l,t=slot%page['columns']*cellw+(cellw-w)/2,slot//page['columns']*cellh+(cellh-h)/2
                cells[-1]['renderRole']=render_roles[index]
                cells[-1]['requestedRegisteredFullFrameRectangle']=[round(v,4) for v in (l,t,l+w,t+h)]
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
        terrain=[c for c in cells if c.get('renderRole')]
        if terrain:
            all_opaque=len(terrain)==len(cells) and all(c['renderRole'].get('fullRectangleOpaque',c['sourceFullyOpaque']) for c in terrain)
            if not all_opaque:
                for c in cells:
                    if 'requestedRegisteredFullFrameRectangle' not in c:
                        cw,ch=1536/page['columns'],1024/page['rows'];w,h=c['sourceNativeSize']
                        k=min((cw-48)/w,(ch-48)/h)
                        l,t=c['column']*cw+(cw-w*k)/2,c['row']*ch+(ch-h*k)/2
                        c['requestedRegisteredFullFrameRectangle']=[round(v,4) for v in (l,t,l+w*k,t+h*k)]
                rects='\n'.join(f'第{c["cellIndex"]+1}格C{c["classIndex"]:03}原框注册矩形（left,top,right,bottom）={c["requestedRegisteredFullFrameRectangle"]}，比例={c["sourceNativeSize"]}，规则='+(
                    '矩形全铺满不透明Alpha至少252' if c.get('renderRole',{}).get('fullRectangleOpaque',False)
                    else '按逐格说明画水/岸/物件，非物件与岸外真实Alpha0；完整形状在注册框内，允许需要拼接的水/墙/毯触及注册框边') for c in cells)
                prompt=('为《灵葫大作战》绘制原创道家Q版地图图元的注册完整帧图集。1536×1024，'
                    f'严格{page["columns"]}列×{page["rows"]}行，行优先固定等大格。第一参考为当前用户地图环境画法：清透湖蓝、温润青灰/象牙白岩石、浅玉青苔、朱砂漆木与少量暖金青铜，圆润Q版体块、柔和手绘明暗。自有同类接触表若有只用于相同器物材质连续，未获用户动画验收。最后源接触表只用于完整框比例、用途与状态/连边位置，必须原创重绘。\n'
                    '本页同时明确区分独立器物、带透明岸外的水边拼片、或完整注册复合图元，逐格Alpha规则优先，不能一律画成独立卡片或一律铺不透明底。地块和复合毯墙允许沿注册矩形边延续，不加额外透明缩边；非实体区域必须真正Alpha0。格间均真实透明，不跨格，不画纸底、地面投影、天空或完整风景。\n'
                    '保持原生40px格的岸线/墙线/毯线分布，不擅自翻转连接方向、改变高低或重心。不把未知占地当成已证明的碰撞。空心拱门、物件间隙、岸外与复合庭院未覆盖区域保留真实透明。无可识别人名/英雄或固定原创人物身份；无主灵甲、灯架只作器物。\n'
                    +rects+'\n'+'\n'.join(clauses)+'\n'
                    +('未使用格'+','.join(str(i+1) for i in unused)+'必须整格Alpha0，无任何图形。\n' if unused else '')
                    +'不画文字、编号、格线、水印。只返回单张真实RGBA图集。')
            else:
                rects='\n'.join(f'第{c["cellIndex"]+1}格C{c["classIndex"]:03}必须铺满的原框矩形（画布像素left,top,right,bottom）={c["requestedRegisteredFullFrameRectangle"]}，整块尺寸比例={c["sourceNativeSize"]}' for c in cells)
                prompt=('为《灵葫大作战》绘制原创道家Q版地图连续地块图集，单图1536×1024，'
                f'严格{page["columns"]}列×{page["rows"]}行、行优先固定等大格。\n'
                '第一参考为当前用户地图画法与环境色：清透湖蓝、温润青灰/象牙白岩石、浅玉青苔、少量暖金青铜，圆润体块、柔和手绘明暗，无像素马赛克。末张接触表仅参考原完整框的地面区域、岸线/轨道/连边方向与全部相位，不复制原像素。\n'
                '这是一组可拼接的平面/立壁地块，不是透明独立物件。每格在下列明确矩形内绘制完整画面并彻底铺满，所有矩形内像素Alpha至少252、原生编码后整块不透明；矩形外和格间必须真实Alpha0。不得自动给地块留圆角透明边、投影、卡片/纸底或景框。不要把所有地块画成一座山、一张全景图或孤岛。\n'
                '保留矩形本身的长宽比与朝向。相邻地块的岸线、墙线、轨道或水纹在相同原生40px节奏处相接，不得擅自翻转、改高低、补台阶或把未知连边改成道路。连续相位只改变相应内部纹理，固定边框必须稳定。\n'
                +rects+'\n'+'\n'.join(clauses)+'\n'
                +('其余未使用格'+','.join(str(i+1) for i in unused)+'整格Alpha0，无任何内容。\n' if unused else '')
                    +'不画标签、数字、文字、格线、水印；只返回一张真实RGBA图集。')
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
        executable=HERE/'imagegen-requests'/f'{page["id"]}.json'
        save_json(executable,{'schemaVersion':1,'id':page['id'],'sourceJob':ref(path),
            'motherFile':(HERE/f'mother-{number:02}.png').relative_to(ROOT).as_posix(),
            'input':{'prompt':prompt,'referenced_image_paths':[r['absolutePath'] for r in refs],
                     'transparent_background':True},
            'grid':{'columns':page['columns'],'rows':page['rows']},'cells':cells,'emptyCellIndices':unused,
            'sourceContract':ref(HERE/'source-contract.json'),'newImageGenerationPerformed':False,
            'allSelectedReferenceImagesActuallyViewed':True,'referenceList':refs,
            'technicalBoundary':'Generation preparation only; actual output/model/quality/count recorded only on real returned image.'},
            check,immutable=True)
        jobs.append({**ref(path),'absolutePath':str(path.resolve()),'jobId':page['id'],'targetClassCount':len(cells),
                     'referenceCount':len(refs),'grid':[page['columns'],page['rows']],
                     'imagegenRequest':ref(executable),'imagegenRequestAbsolutePath':str(executable.resolve())})
    returned=generation_inventory()
    subset_path=HERE/'ready-subset-v1/manifest.json'
    subset=json.loads(subset_path.read_bytes()) if subset_path.exists() else None
    exported=subset['convertedNativeResourceCount'] if subset else 0
    queue={'schemaVersion':1,'capturedOn':'2026-11-29','sourceContract':ref(HERE/'source-contract.json'),
           'sourcePaths':230,'declaredFramePositions':615,'nonemptyFramePositions':609,'structuralEmpties':6,
           'independentRgbaClasses':498,'ready':jobs,'pendingActualSourceViewAndDesign':pending,
           'successfulGeneratedImages':returned['successfulReturnedImages'],
           'newImageGenerationPerformed':bool(returned['successfulReturnedImages']),'nativeExports':exported,
           'readySubsetManifest':ref(subset_path) if subset else None,
           'allMapArtComplete':False,'staticSourceInventoryIsNotActualRuntimeReachability':True}
    save_json(HERE/'image-job-queue.json',queue,check)
    if not documentation:
        return queue
    save_json(DOC,{'schemaVersion':1,'stage':'Recoverable actual-artwork subset plus remaining source/design preparation' if subset else 'Recoverable source/design preparation; native export not completed',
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
        'newImageGenerationPerformed':bool(returned['successfulReturnedImages']),
        'successfulGeneratedImages':returned['successfulReturnedImages'],'nativeExportCount':exported,
        'readySubsetManifest':ref(subset_path) if subset else None,
        'readySubsetDecodedNonemptyPositions':subset['decodedNonemptyPositions'] if subset else 0,
        'readySubsetDefaultInstallResourceCount':subset['defaultInstallResourceCount'] if subset else 0,
        'readySubsetIsCompleteWholeMapBatch':False,'recoveryUpdatedOn':'2026-11-30' if subset else None,
        'knownToolSubmissionLowerBound':returned['knownToolSubmissionLowerBound'],
        'sourceProgramsExecuted':False,'actualClientMutated':False,'visualAccepted':False,
        'geometryAccepted':False,'sourceTimingVerified':False,'nativeRuntimeVerified':False,'allMapArtComplete':False,
        'independentSourceReadback':ref(HERE/'source-independent-readback-20261129.json')
            if (HERE/'source-independent-readback-20261129.json').exists() else None},check)
    save(DOC.with_suffix('.md'),(
        '# 地图图元补齐准备记录（2026-11-29）\n\n'
        f'固定 ZIP 中 230 条无候选路径共有 615 声明帧位：609 非空、6 原结构空位。完整尺寸+RGBA 精确去重后 498 类、71 组同源别名；无尾字节，方向字段均为 1。\n\n'
        f'当前 {len(jobs)} 页已实际打开对应源图/参考并逐格设计，{len(pending)} 页仍待实际看图和设计。实际返回 {returned["successfulReturnedImages"]} 张（含全部失败/真实修正版）；已导出 {exported} 条完整原生候选子集，整批230条尚未齐；准备页不算成图。\n\n'
        + ('2026-11-30接续：仅前37类实际画面已通过严格ownership/Alpha8边界/固定源框门禁，闭合成14条原生资源/39非空帧。其余44原始页仍待真实返回。第二页从A3上排6格、A2下排6格、B2末1格精确选择，未选失败格/原未用格完整保留，不擦像素、不套源Alpha、不拼接冒称新生母图。保守源Alpha包络安装资格为0，不自动安装。逐图绝对参考与全部拼图成员在`assets/native-client-maps/map-elements-extra-v1/ready-subset-v1/REFERENCE_IMAGES.md`。\n\n' if subset else '')
        +
        '不可变任务、逐图绝对参考路径和拼图全部成员见 `assets/native-client-maps/map-elements-extra-v1/image-job-queue.json` 与其逐页 JSON。主风格快照源为 `F:/work/image/designs/world-map-original-20260925/world-map-original.png`；自有同类静态候选仅作连续性参照，没有用户整批验收。\n\n'
        '原 7 套未齐序列均列入本批全部帧合同，不以代表静帧代替。137 路径可关联旧生产元素候选，93 条绑定未知；原占地/格属性/偏移均不改，原生连边、遮挡语义与实速仍未验。整款游戏全部美术、手游、原版运行均未完成验收。\n'
        '独立源回读使用 ZIP/index/zlib/struct/Pillow 重新验证 230 文件、615 帧位与 498 完整 RGBA 类，不调用项目图像解码器；它是源数据验证，不代表本批成图或原生替换完成。\n'
    ).encode('utf-8'),check)
    print('ready',len(jobs),'pending',len(pending),'queue',ref(HERE/'image-job-queue.json')['sha256'])


def alpha_stats(image):
    a=image.getchannel('A');hist=a.histogram();bbox=a.point(lambda v:255 if v>=8 else 0).getbbox()
    return {'alphaExtrema':list(a.getextrema()),'alpha8BoundingBox':list(bbox) if bbox else None,
            'alpha0Pixels':hist[0],'alpha1To7Pixels':sum(hist[1:8]),'alpha8Pixels':sum(hist[8:]),
            'alpha255Pixels':hist[255],'totalPixels':image.width*image.height}


def load_request(record):
    path=ROOT/record['file']
    require(path.resolve().is_relative_to(HERE.resolve()) and ref(path)==record,'Map request identity/scope differs')
    request=json.loads(path.read_bytes())
    require(request['input'].get('transparent_background') is True and 1<=len(request['input']['referenced_image_paths'])<=5,
            'Map request must retain actual transparency/1..5 reference inputs')
    for reference in request['referenceList']:
        require(ref(ROOT/reference['file'])=={k:reference[k] for k in ('file','sha256')},'Map image reference bytes changed')
    require(request['input']['referenced_image_paths']==[r['absolutePath'] for r in request['referenceList']],
            'Map actual image input order differs from recorded references')
    return request,path


def verified_master(request,request_path):
    path=ROOT/request['motherFile']
    require(path.resolve().is_relative_to(HERE.resolve()) and path.suffix=='.png','Map mother escaped isolated batch')
    if not path.exists():
        return None,None
    generation_path=Path(str(path)+'.generation.json')
    require(generation_path.is_file(),'Map returned mother has no real generation provenance')
    generation=json.loads(generation_path.read_bytes())
    require(generation.get('tool')=='image_gen.imagegen' and generation.get('route')=='builtin'
            and generation.get('art_source')=='host_image' and generation.get('generationCount')==1
            and generation['file']==ref(path)['file'] and generation['sha256']==ref(path)['sha256'],
            'Map real builtin returned image identity differs')
    submission=ROOT/generation['submission']['file'];require(ref(submission)==generation['submission'],'Map submitted request SHA differs')
    require(json.loads(submission.read_bytes())['input']==request['input'],'Actual map submission input differs from immutable request')
    require(ref(ROOT/generation['returnedMetadata']['file'])==generation['returnedMetadata'],'Map returned metadata SHA differs')
    require(ref(ROOT/generation['prompt']['file'])==generation['prompt']
            and (ROOT/generation['prompt']['file']).read_text(encoding='utf-8')==request['input']['prompt'],
            'Map actual submitted prompt differs')
    expected=[(r['file'],r['sha256']) for r in request['referenceList']]
    require([(r['file'],r['sha256']) for r in generation['references']]==expected,'Actual map generation references/order differ')
    if request.get('minimalRealImageRepair'):
        require(generation.get('editedFrom')==request['editedFromCompleteOwnershipCrop'],
                'Map actual repair must preserve explicit input crop edit lineage')
    if request.get('fullPageRealImageRepair') or request.get('completePageSplitRepair'):
        require(generation.get('editedFrom')==request['editedFromMother']
                and request['input']['referenced_image_paths'][0]==str((ROOT/request['editedFromMother']['file']).resolve()),
                'Map actual full-page repair must actually edit its bound original mother first')
    with Image.open(path) as actual:
        require(actual.mode=='RGBA' and actual.size==(1536,1024) and generation['nativeSize']==list(actual.size),
                'Map actual mother mode/size differs from exact registered atlas contract')
        picture=actual.copy()
    return picture,{'master':ref(path),'generationRecord':ref(generation_path),'imagegenRequest':ref(request_path)}


def edge_bands(rect,width):
    l,t,r,b=rect
    return [(l,t,min(r,l+width),b),(max(l,r-width),t,r,b),(l,t,r,min(b,t+width)),(l,max(t,b-width),r,b)]


def band(alpha,rect):
    p=alpha.crop(rect);h=p.histogram()
    return {'rectLTRB':list(rect),'alphaExtrema':list(p.getextrema()),'alpha8Pixels':sum(h[8:]),
            'alpha1To7Pixels':sum(h[1:8]),'alpha0Pixels':h[0],'visibleThreshold':8}


def enclosed_actual_alpha0_holes(picture):
    alpha=picture.getchannel('A');body=alpha.point(lambda v:255 if v>=8 else 0)
    padded=Image.new('L',(picture.width+2,picture.height+2));padded.paste(body,(1,1))
    ImageDraw.floodfill(padded,(0,0),128)
    interior=padded.crop((1,1,picture.width+1,picture.height+1));pixels=interior.load();seen=set();areas=[]
    for y in range(picture.height):
        for x in range(picture.width):
            if pixels[x,y]!=0 or (x,y) in seen:continue
            todo=[(x,y)];seen.add((x,y));actual0=0
            while todo:
                xx,yy=todo.pop();actual0+=alpha.getpixel((xx,yy))==0
                for nx,ny in ((xx-1,yy),(xx+1,yy),(xx,yy-1),(xx,yy+1)):
                    if 0<=nx<picture.width and 0<=ny<picture.height and pixels[nx,ny]==0 and (nx,ny) not in seen:
                        seen.add((nx,ny));todo.append((nx,ny))
            if actual0:areas.append(actual0)
    return sorted(areas,reverse=True)


def outside_counts(picture,rectangle):
    """Counts only. Never edit or mask delivered own pixels."""
    l,t,r,b=rectangle;hist=picture.getchannel('A').histogram();inside=picture.getchannel('A').crop((l,t,r,b)).histogram()
    return {'outsideAlpha8Pixels':sum(hist[8:])-sum(inside[8:]),
            'outsideAlpha1To7Pixels':sum(hist[1:8])-sum(inside[1:8])}


def partition(request,request_path,policies,check=False,suppressed=()):
    picture,origin=verified_master(request,request_path)
    if picture is None:
        return {},{'jobId':request['id'],'passed':False,'warnings':[],
                   'blockers':[{'id':'awaiting-real-builtin-returned-mother','file':request['motherFile']}],'cells':[]}
    columns,rows=request['grid']['columns'],request['grid']['rows']
    nominal_x=[picture.width*i//columns for i in range(columns+1)]
    nominal_y=[picture.height*i//rows for i in range(rows+1)]
    policy=policies.get(request['id'])
    cuts_x,cuts_y,row_x=nominal_x,nominal_y,None
    if policy:
        require(policy['master']==origin['master'] and policy['actualSize']==list(picture.size),'Map ownership adjustment belongs to another image')
        cuts_x,cuts_y=policy['cutsX'],policy['cutsY'];row_x=policy.get('rowCutsX')
    for cuts,last,length in ((cuts_x,picture.width,columns+1),(cuts_y,picture.height,rows+1)):
        require(len(cuts)==length and cuts[0]==0 and cuts[-1]==last and all(type(x)is int for x in cuts)
                and all(a<b for a,b in zip(cuts,cuts[1:])),'Incomplete map ownership partition')
    row_x=row_x or [cuts_x]*rows
    require(len(row_x)==rows and all(len(c)==columns+1 and c[0]==0 and c[-1]==picture.width
            and all(type(x)is int for x in c) and all(a<b for a,b in zip(c,c[1:])) for c in row_x),'Invalid map row ownership cuts')
    occupied={c['cellIndex']:c for c in request['cells']};empty=set(request['emptyCellIndices'])
    require(len(occupied)==len(request['cells']) and not(set(occupied)&empty)
            and set(occupied)|empty==set(range(columns*rows)),'Map cells do not exactly cover complete atlas')
    restored=Image.new('RGBA',picture.size);a=picture.getchannel('A');blockers=[];warnings=[];reports=[];usable={}
    if a.histogram()[0]==0:blockers.append({'id':'mother-has-no-actual-Alpha0'})
    all_rectangles=[]
    for slot in range(columns*rows):
        y,x=divmod(slot,columns);rect=(row_x[y][x],cuts_y[y],row_x[y][x+1],cuts_y[y+1])
        crop=picture.crop(rect);restored.paste(crop,(rect[0],rect[1]));mapping=occupied.get(slot)
        filename=HERE/'ownership'/request['id']/f'cell-{slot:02}.png';save_png(filename,crop,check)
        report={'cellIndex':slot,'masterRectangleLTRB':list(rect),'crop':ref(filename),**alpha_stats(crop),
                'nativeTargetCount':len(mapping['orderedSourcePositionsAndExactRgbaAliases']) if mapping else 0,
                'classIndex':mapping['classIndex'] if mapping else None,'selectedForNative':False,'wholeRgbaRetained':True}
        all_rectangles.append(list(rect))
        if not mapping:
            report['unused']=True
            if crop.getchannel('A').getextrema()!=(0,0):
                blockers.append({'id':'strict-unused-cell-is-not-actual-Alpha0','cellIndex':slot,
                                 'alphaExtrema':list(crop.getchannel('A').getextrema()),'unusedRgbaRetained':True,
                                 'notEncodedToAnyNativeTarget':True,'noThresholdExceptionInThisBatch':True})
            reports.append(report);continue
        i=mapping['classIndex'];visible=report['alpha8BoundingBox'];cross=[]
        if not visible:cross.append({'id':'missing-visible-target','classIndex':i})
        if not report['alpha0Pixels']:cross.append({'id':'target-ownership-has-no-actual-Alpha0-exterior','classIndex':i})
        if i in (82,83,84,91,92,93):
            holes=enclosed_actual_alpha0_holes(crop)
            minimum=max(9,(visible[2]-visible[0])*(visible[3]-visible[1])//100) if visible else 9
            report['sealActualAlpha0InteriorHoleAreas']=holes;report['minimumSealMainHoleAlpha0Area']=minimum
            if not holes or holes[0]<minimum:
                cross.append({'id':'open-line-seal-has-no-main-actualAlpha0-interior','classIndex':i,'actualHoleAreas':holes,'minimumArea':minimum})
        narrow=[band(a,r) for r in edge_bands(rect,3)]
        cross.extend({'id':'Alpha8-target-crosses-real3px-ownership','classIndex':i,**v} for v in narrow if v['alpha8Pixels'])
        report['ownershipBoundaryBands']=narrow
        requested=[band(a,r) for r in edge_bands(rect,24)]
        warnings.extend({'id':'WARN-requested24px-raw-margin-unmet','classIndex':i,**v} for v in requested if v['alpha8Pixels'])
        frame_rect=(policy or {}).get('frameRectangles',{}).get(str(i))
        if frame_rect is None:
            planned=mapping.get('requestedRegisteredFullFrameRectangle')
            if planned:
                frame_rect=list(planned)
            else:
                # Full source-frame aspect only. No visible-bbox/inventory fitting.
                w,h=mapping['sourceNativeSize'];scale=min((rect[2]-rect[0])/w,(rect[3]-rect[1])/h)
                l=rect[0]+((rect[2]-rect[0])-w*scale)/2;t=rect[1]+((rect[3]-rect[1])-h*scale)/2
                frame_rect=[l,t,l+w*scale,t+h*scale]
        require(len(frame_rect)==4 and rect[0]<=frame_rect[0]<frame_rect[2]<=rect[2]
                and rect[1]<=frame_rect[1]<frame_rect[3]<=rect[3],'Registered frame rectangle escaped complete ownership')
        sw,sh=mapping['sourceNativeSize'];sx=(frame_rect[2]-frame_rect[0])/sw;sy=(frame_rect[3]-frame_rect[1])/sh
        require(abs(sx-sy)<0.001,'Map frame registration would nonuniformly distort original frame')
        # Integer outer envelope counts conservatively; exact sample clipping is
        # independently reported after decoding, never erasing lowAlpha tails.
        import math
        local=[math.ceil(frame_rect[0]-rect[0]),math.ceil(frame_rect[1]-rect[1]),
               math.floor(frame_rect[2]-rect[0]),math.floor(frame_rect[3]-rect[1])]
        require(local[0]<local[2] and local[1]<local[3],'Registered frame contains no complete pixels')
        outside=outside_counts(crop,local);report.update(outside)
        if outside['outsideAlpha8Pixels']:
            cross.append({'id':'registered-frame-would-clip-visible-Alpha8','classIndex':i,**outside})
        if outside['outsideAlpha1To7Pixels']:
            warnings.append({'id':'WARN-native-window-excludes-lowAlpha1to7-tail-complete-raw-retained','classIndex':i,**outside})
        opaque=mapping.get('renderRole',{}).get('fullRectangleOpaque',mapping['sourceFullyOpaque'])
        if opaque:
            inside=crop.getchannel('A').crop(tuple(local));mn,mx=inside.getextrema()
            if mn<252:cross.append({'id':'opaque-terrain-window-has-Alpha-below252','classIndex':i,'actualExtrema':[mn,mx]})
        selected=i not in suppressed
        report.update({'registeredFrameRectangle':frame_rect,'uniformNativePixelsToMasterScale':sx,
                       'sourceNativeSize':[sw,sh],'sourceFullyOpaque':mapping['sourceFullyOpaque'],
                       'renderRole':mapping.get('renderRole'),'selectedForNative':selected,
                       'currentCellBlockers':cross,'sourceAlphaMaskUsed':False,'visibleBoundingBoxFitUsed':False})
        if selected:
            blockers.extend(cross)
            usable[i]={'picture':crop,'mapping':mapping,'registration':report,
                       'origin':origin,'jobId':request['id'],'request':ref(request_path)}
        elif cross:
            warnings.append({'id':'WARN-unused-original-cell-blockers-retained-because-real-repair-selected',
                             'classIndex':i,'blockers':cross})
        reports.append(report)
    require(restored.tobytes()==picture.tobytes(),'Complete map ownership does not restore exact motherRGBA')
    return usable,{'jobId':request['id'],**origin,'actualSize':list(picture.size),'grid':request['grid'],
        'cutsX':cuts_x,'cutsY':cuts_y,'rowCutsX':row_x,'completeMotherRgbaSha256':sha(picture.tobytes()),
        'completeOriginalRgbaReassemblyVerified':True,'allOwnershipRectangles':all_rectangles,
        'cells':reports,'warnings':warnings,'blockers':blockers,'passed':not blockers,
        'pixelErasurePerformed':False,'largestComponentSelection':False,'sourceAlphaMaskUsed':False}


def gate_masters(check=False):
    queue=json.loads((HERE/'image-job-queue.json').read_bytes())
    policies_path=HERE/'ownership-cuts.json'
    policies=json.loads(policies_path.read_bytes()).get('masters',{}) if policies_path.exists() else {}
    repairs_path=HERE/'cell-repairs.json'
    repairs=json.loads(repairs_path.read_bytes()).get('requests',[]) if repairs_path.exists() else []
    requests=[j['imagegenRequest'] for j in queue['ready']]
    bindings={};records=[];suppressed=set();repair_requests=[];whole_replaced=set();repair_class_selections={}
    originals_by_id={}
    for row in requests:
        q,p=load_request(row)
        for c in q['cells']:
            require(c['classIndex'] not in bindings,'Original map class bound twice')
            bindings[c['classIndex']]=c
        records.append((q,p,False))
        originals_by_id[q['id']]=(q,p)
    page_path=HERE/'page-repairs.json'
    page_config=json.loads(page_path.read_bytes()) if page_path.exists() else {}
    for row in page_config.get('requests',[]):
        q,p=load_request(row);original_id=q.get('replacesOriginalJobId')
        require(q.get('fullPageRealImageRepair') is True and original_id in originals_by_id,
                'Whole-page map repair lacks exact original request binding')
        original,original_path=originals_by_id[original_id]
        require(q['replacesOriginalRequest']==ref(original_path) and q['cells']==original['cells']
                and q['grid']==original['grid'] and q['emptyCellIndices']==original['emptyCellIndices'],
                'Whole-page repair changed original cells/frame aliases/geometry')
        require(ref(ROOT/q['editedFromMother']['file'])==q['editedFromMother']
                and q['input']['referenced_image_paths'][0]==str((ROOT/q['editedFromMother']['file']).resolve()),
                'Whole-page repair actual target is missing/not first image input')
        require(ref(ROOT/q['initialStrictGate']['file'])==q['initialStrictGate'],'Original strict gate history changed')
        require(original_id not in whole_replaced,'Two whole-page repair selections for same original')
        whole_replaced.add(original_id)
        for c in q['cells']:
            require(c['classIndex'] not in suppressed,'Whole-page repair source target duplicate')
            suppressed.add(c['classIndex'])
        repair_requests.append((q,p,True))
    for plan in page_config.get('completePageSplitRepairs',[]):
        original_id=plan['replacesOriginalJobId']
        require(original_id in originals_by_id and original_id not in whole_replaced,
                'Split page repair duplicates or lacks its exact original page')
        original,original_path=originals_by_id[original_id]
        require(plan['replacesOriginalRequest']==ref(original_path)
                and plan['sourceContract']==ref(HERE/'source-contract.json'),
                'Split page repair source page/contract changed')
        bound_contract=json.loads((HERE/'source-contract.json').read_bytes())
        source_records_path=ROOT/bound_contract['sourceRecords']['file']
        require(ref(source_records_path)==bound_contract['sourceRecords'],
                'Split page original source records changed')
        source_classes={c['classIndex']:c for c in json.loads(source_records_path.read_bytes())['uniqueRgbaClasses']}
        old_cells={c['classIndex']:c for c in original['cells']};replacement_cells=set()
        class_selections=plan.get('classSelections',{})
        require(not class_selections or set(class_selections)=={r['file'] for r in plan['requests']},
                'Split page class selections differ from the exact selected request list')
        split_requests=[]
        for row in plan['requests']:
            q,p=load_request(row)
            qclasses={c['classIndex'] for c in q['cells']}
            require(len(qclasses)==len(q['cells']),'Split repair repeats a class within a returned page')
            choice=class_selections.get(row['file']);selected=qclasses
            if choice:
                selected=set(choice['selectedClassIndices'])
                require(selected and len(selected)==len(choice['selectedClassIndices']) and selected<=qclasses,
                        'Split repair selected a class outside its exact returned page')
                require(choice['actualMother']==ref(ROOT/q['motherFile']),
                        'Split repair class selection belongs to another returned master SHA')
            require(q.get('completePageSplitRepair') is True
                    and q.get('replacesOriginalJobId')==original_id
                    and q.get('replacesOriginalRequest')==ref(original_path)
                    and q.get('sourceContract')==plan['sourceContract']
                    and q.get('rootOriginalMother',q.get('editedFromMother'))==plan['actualReturnedOriginalMother']
                    and ref(ROOT/q['editedFromMother']['file'])==q['editedFromMother']
                    and q['input']['referenced_image_paths'][0]==str((ROOT/q['editedFromMother']['file']).resolve()),
                    'Split page repair lacks its exact actual image/source binding')
            if q['editedFromMother']!=plan['actualReturnedOriginalMother']:
                previous,previous_path=load_request(q['priorSplitRepair'])
                require(previous.get('completePageSplitRepair') is True
                        and previous['replacesOriginalJobId']==original_id
                        and previous['replacesOriginalRequest']==ref(original_path)
                        and previous.get('rootOriginalMother',previous.get('editedFromMother'))==plan['actualReturnedOriginalMother']
                        and previous['motherFile']==q['editedFromMother']['file']
                        and previous['cells']==q['cells'] and previous['grid']==q['grid']
                        and previous['emptyCellIndices']==q['emptyCellIndices'],
                        'Split repair revision changed its prior fixed frame/cell registration')
                prior_image,prior_origin=verified_master(previous,previous_path)
                require(prior_image is not None and prior_origin['master']==q['editedFromMother'],
                        'Split repair revision has no matching real previous returned master')
            require(q['emptyCellIndices']==[] and len(q['cells'])==q['grid']['columns']*q['grid']['rows'],
                    'Split replacement pages must contain every occupied cell and no unused cells')
            require(q.get('sourceFullFrameRegistrationProof') is not None,
                    'Split page repair requires a pre-generation complete source-frame viewport proof')
            proof_path=ROOT/q['sourceFullFrameRegistrationProof']['file']
            require(ref(proof_path)==q['sourceFullFrameRegistrationProof'],
                    'Split page source complete-frame proof changed')
            proof=json.loads(proof_path.read_bytes())
            require(proof['sourceContract']==plan['sourceContract'] and proof['jobId']==q['id']
                    and proof['allCompleteSourceFramesPreserved'] is True,
                    'Split page source complete-frame proof has another scope')
            proof_by_class={c['classIndex']:c for c in proof['classes']}
            require(set(proof_by_class)=={c['classIndex'] for c in q['cells']},
                    'Split page viewport proof class set differs')
            for c in q['cells']:
                i=c['classIndex'];require(i in old_cells and (i not in selected or i not in replacement_cells) and i not in suppressed,
                    'Split repair changed or duplicated original source class identities')
                require(all(c.get(k)==old_cells[i].get(k) for k in (
                    'sourceNativeSize','sourceFullyOpaque','orderedSourcePositionsAndExactRgbaAliases','renderRole')),
                    'Split repair changed complete source frames/aliases/render roles')
                proof_cell=proof_by_class[i];source_png=ROOT/proof_cell['completeSourcePng']['file']
                require(ref(source_png)==proof_cell['completeSourcePng']
                        and proof_cell['completeSourcePng']==source_classes[i]['sourcePng']
                        and proof_cell['completeSourceRgbaSha256']==source_classes[i]['decodedRgbaSha256']
                        and proof_cell['sourceSize']==c['sourceNativeSize']
                        and proof_cell['registeredMasterRectangle']==c['requestedRegisteredFullFrameRectangle']
                        and proof_cell['sourceCropLTRB']==[0,0,*c['sourceNativeSize']],
                        'Split repair viewport cropped or rebound an original complete source frame')
                with Image.open(source_png) as src:
                    src.load();require(src.mode=='RGBA' and list(src.size)==c['sourceNativeSize']
                        and sha(src.tobytes())==proof_cell['completeSourceRgbaSha256'],
                        'Split repair complete original source RGBA proof differs')
                if i in selected:replacement_cells.add(i)
            repair_class_selections[q['id']]=selected
            split_requests.append((q,p,True))
        require(replacement_cells==set(old_cells),
                'Split page repair did not preserve the exact whole original source class/alias set')
        whole_replaced.add(original_id);suppressed.update(replacement_cells)
        repair_requests.extend(split_requests)
    historical=[]
    for row in page_config.get('unselectedReturnedRequests',[]):
        q,p=load_request(row);require(q.get('fullPageRealImageRepair') is True or q.get('completePageSplitRepair') is True,
                                    'Historical returned page is not a real repair request')
        historical.append((q,p,False))
    for row in repairs:
        q,p=load_request(row)
        require(q.get('minimalRealImageRepair') is True and q.get('editedFromCompleteOwnershipCrop'),
                'Map repair needs actual complete ownership crop image input')
        crop=q['editedFromCompleteOwnershipCrop']
        require(ref(ROOT/crop['file'])==crop and q['input']['referenced_image_paths'][0]==str((ROOT/crop['file']).resolve()),
                'Minimal map repair must actually input its own original completeRGBA crop first')
        for c in q['cells']:
            i=c['classIndex'];require(i in bindings and i not in suppressed and
                all(c[k]==bindings[i][k] for k in ('classIndex','sourceNativeSize','orderedSourcePositionsAndExactRgbaAliases')),
                'Map repair changed source class/frame identity')
            suppressed.add(i)
        repair_requests.append((q,p,True))
    chosen={};reports=[]
    for request,path,is_repair in records+historical+repair_requests:
        excluded=({c['classIndex'] for c in request['cells']}-repair_class_selections[request['id']]
                  if request['id'] in repair_class_selections else (() if is_repair else suppressed))
        cells,report=partition(request,path,policies,check,suppressed=excluded)
        if request['id'] in repair_class_selections:
            report['exactSelectedClassIndices']=sorted(repair_class_selections[request['id']])
            report['unselectedOwnershipCellsRetainedAndNotEncoded']=True
        selected_page=not(request['id'] in whole_replaced or any(request['id']==old[0]['id'] for old in historical))
        report['selectedForNativePage']=selected_page
        if not selected_page:
            require(not cells,'Unselected whole page still contributes native classes')
            report['strictOriginalBlockersRetained']=list(report['blockers'])
            report['supersededOnlyByRealBoundImageRepair']=True
        require(not(set(chosen)&set(cells)),'Map selected class duplicate')
        chosen.update(cells);reports.append(report)
    all_blockers=[{'jobId':r['jobId'],**v} for r in reports if r['selectedForNativePage'] for v in r['blockers']]
    warnings=[{'jobId':r['jobId'],**v} for r in reports for v in r['warnings']]
    result={'schemaVersion':1,'capturedOn':'2026-11-29','sourceContract':ref(HERE/'source-contract.json'),
        'expectedIndependentClasses':498,'selectedClassesWithActualReturnedMothers':len(chosen),
        'actualReturnedMotherCount':sum('master' in r for r in reports),
        'actualReturnedSelectedMotherCount':sum('master' in r and r['selectedForNativePage'] for r in reports),'reports':reports,
        'blockers':all_blockers,'warnings':warnings,'passed':len(chosen)==498 and not all_blockers,
        'visualAccepted':False,'sourceTimingVerified':False,'nativeRuntimeVerified':False,'geometryAccepted':False,
        'wholeMapArtComplete':False,'unusedCellsNeverEncoded':True,'sourceAlphaMasksUsed':False}
    save_json(HERE/'gate-report.json',result,check)
    print('gate',len(chosen),'/498','blockers',len(all_blockers),'warnings',len(warnings))
    return chosen,result


def split_admission_selfcheck(check=False):
    """Reject altered split coverage/identity/registration without mutating any input."""
    import copy
    from unittest.mock import patch
    pages_path=HERE/'page-repairs.json';base=json.loads(pages_path.read_bytes())
    require(len(base.get('completePageSplitRepairs',[]))==1,'Selfcheck requires one explicit split page')
    plan=base['completePageSplitRepairs'][0];first=plan['requests'][0]['file'];last=plan['requests'][-1]['file']
    first_prior=json.loads((ROOT/first).read_bytes())['priorSplitRepair']['file']
    last_prior=json.loads((ROOT/last).read_bytes())['priorSplitRepair']['file']
    original_load=load_request;original_read=Path.read_bytes;results=[]
    tests=[('missing-class','Split page repair did not preserve the exact whole original source class/alias set'),
        ('duplicate-class','Split repair selected a class outside its exact returned page'),
        ('source-size','Split repair changed complete source frames/aliases/render roles'),
        ('source-alias-offset','Split repair changed complete source frames/aliases/render roles'),
        ('unused-slot','Split replacement pages must contain every occupied cell and no unused cells'),
        ('unrelated-edit-target','Split page repair lacks its exact actual image/source binding'),
        ('missing-real-prior','Split repair revision changed its prior fixed frame/cell registration'),
        ('changed-registered-window','Split repair revision changed its prior fixed frame/cell registration'),
        ('cropped-source-proof','Split repair viewport cropped or rebound an original complete source frame'),
        ('selection-other-sha','Split repair class selection belongs to another returned master SHA'),
        ('selection-overlap','Split repair changed or duplicated original source class identities'),
        ('selection-missing-class','Split page repair did not preserve the exact whole original source class/alias set'),
        ('selection-foreign-class','Split repair selected a class outside its exact returned page')]
    for case,expected in tests:
        config=copy.deepcopy(base);virtual={}
        cplan=config['completePageSplitRepairs'][0]
        if case=='missing-class':
            cplan['requests']=plan['requests'][:1]
            if cplan.get('classSelections'):cplan['classSelections']={first:cplan['classSelections'][first]}
        elif case=='selection-other-sha':cplan['classSelections'][first]['actualMother']['sha256']='0'*64
        elif case=='selection-overlap':cplan['classSelections'][plan['requests'][1]['file']]['selectedClassIndices'][0]=24
        elif case=='selection-missing-class':cplan['classSelections'][plan['requests'][1]['file']]['selectedClassIndices'].pop()
        elif case=='selection-foreign-class':cplan['classSelections'][last]['selectedClassIndices']=[30]
        def reader(path):
            if path==pages_path:return (json.dumps(config,ensure_ascii=False,indent=2)+'\n').encode()
            return virtual.get(path,original_read(path))
        def loader(record):
            q,p=original_load(record);q=copy.deepcopy(q)
            if record['file']==first_prior:
                if case=='source-size':q['cells'][0]['sourceNativeSize'][0]+=1
                elif case=='source-alias-offset':q['cells'][0]['orderedSourcePositionsAndExactRgbaAliases'][0]['frameOffset'][0]+=1
                elif case=='unused-slot':q['emptyCellIndices']=[999]
            if record['file']==first:
                if case=='source-size':q['cells'][0]['sourceNativeSize'][0]+=1
                elif case=='source-alias-offset':q['cells'][0]['orderedSourcePositionsAndExactRgbaAliases'][0]['frameOffset'][0]+=1
                elif case=='unused-slot':q['emptyCellIndices']=[999]
                elif case=='unrelated-edit-target':q['editedFromMother']=copy.deepcopy(plan['actualReturnedOriginalMother'])
                elif case=='missing-real-prior':q['priorSplitRepair']=plan['replacesOriginalRequest']
                elif case=='changed-registered-window':q['cells'][0]['requestedRegisteredFullFrameRectangle'][0]+=1
                elif case=='cropped-source-proof':
                    proof_path=ROOT/q['sourceFullFrameRegistrationProof']['file']
                    proof=json.loads(original_read(proof_path));proof['classes'][0]['sourceCropLTRB'][0]=1
                    virtual[proof_path]=(json.dumps(proof,ensure_ascii=False,indent=2)+'\n').encode()
                    q['sourceFullFrameRegistrationProof']['sha256']=sha(virtual[proof_path])
            if record['file'] in (last,last_prior) and case=='duplicate-class':q['cells'][0]['classIndex']=24
            return q,p
        with patch.object(Path,'read_bytes',reader),patch.dict(globals(),{'load_request':loader}):
            try:gate_masters(True)
            except ValueError as error:
                require(str(error)==expected,'Split selfcheck rejected at an unexpected guard: '+case+' / '+str(error))
                results.append({'case':case,'rejected':True,'guard':str(error)})
            else:raise ValueError('Altered split page was accepted: '+case)
    report={'schemaVersion':1,'verifiedOn':'2026-11-30','scope':'In-memory negative checks of exact split-page admission',
        'pageRepairSelection':ref(pages_path),'converter':ref(Path(__file__)),
        'checks':results,'passed':True,'inputFilesMutated':False,'sourceProgramsExecuted':False,
        'imageGenerationInvoked':False,'nativeRuntimeVerified':False}
    save_json(HERE/'split-repair-admission-selfcheck-20261130.json',report,check)
    print('split repair admission negative checks',len(results),'PASS')
    return report


def prepare_ownership(check=False):
    queue=json.loads((HERE/'image-job-queue.json').read_bytes())
    requests=[j['imagegenRequest'] for j in queue['ready']]
    repair_path=HERE/'cell-repairs.json'
    if repair_path.exists():requests+=json.loads(repair_path.read_bytes())['requests']
    page_path=HERE/'page-repairs.json'
    if page_path.exists():
        pages=json.loads(page_path.read_bytes());requests+=pages.get('requests',[])+pages.get('unselectedReturnedRequests',[])
        for plan in pages.get('completePageSplitRepairs',[]):requests+=plan['requests']
    selected_path=HERE/'ownership-cuts.json'
    selected=json.loads(selected_path.read_bytes()) if selected_path.exists() else {'schemaVersion':1,'masters':{},'policyFiles':{}}
    for record in requests:
        request,path=load_request(record);picture,origin=verified_master(request,path)
        if picture is None:continue
        if request['id'] in selected['masters']:
            require(selected['masters'][request['id']]['master']==origin['master'],'Selected ownership cuts belong to old mother')
            continue
        require(not check,'New actual mother needs its own complete ownership policy')
        columns,rows=request['grid']['columns'],request['grid']['rows'];a=picture.getchannel('A')
        nx=[picture.width*i//columns for i in range(columns+1)];ny=[picture.height*i//rows for i in range(rows+1)]
        def closest(nominal,before,after,vertical,top=0,bottom=None):
            bottom=picture.height if bottom is None else bottom
            candidates=sorted(range(max(before+3,nominal-48),min(after-2,nominal+49)),key=lambda p:(abs(p-nominal),p))
            for value in candidates:
                rect=(value-2,top,value+3,bottom) if vertical else (0,value-2,picture.width,value+3)
                if not band(a,rect)['alpha8Pixels']:return value
            return nominal
        cy=[0]+[closest(ny[i],ny[i-1],ny[i+1],False) for i in range(1,rows)]+[picture.height]
        cx=[]
        for y in range(rows):
            cx.append([0]+[closest(nx[i],nx[i-1],nx[i+1],True,cy[y],cy[y+1]) for i in range(1,columns)]+[picture.width])
        policy={'schemaVersion':1,'jobId':request['id'],'master':origin['master'],'actualSize':list(picture.size),
            'cutsX':nx,'cutsY':cy,'rowCutsX':cx,'frameRectangles':{},
            'operation':'Choose nearest actualAlpha>=8-clear5px band within48px of nominal border, preserving every rawRGBA rectangle; not editing pixels. Unresolved borders stay nominal and fail strict gate.',
            'visibleThreshold':8,'sourceAlphaUsed':False,'originalFullRgbaPreserved':True}
        policy_path=HERE/'ownership-policies'/f'{request["id"]}-{origin["master"]["sha256"][:12]}-auto.json'
        save_json(policy_path,policy,immutable=True)
        selected['masters'][request['id']]=policy;selected['policyFiles'][request['id']]=ref(policy_path)
    save_json(selected_path,selected,check)
    print('actual mother ownership policies',len(selected['masters']))


def registered_picture(selected,check=False):
    """Sample a complete registered frame, never fit its visible Alpha bounds."""
    raw=selected['picture'];r=selected['registration'];index=selected['mapping']['classIndex']
    original=HERE/'ownership'/selected['jobId']/f'cell-{r["cellIndex"]:02}.png'
    require(ref(original)==r['crop'],'Selected raw ownership crop SHA differs')
    padded=Image.new('RGBA',(raw.width+48,raw.height+48));padded.paste(raw,(24,24))
    require(padded.crop((24,24,24+raw.width,24+raw.height)).tobytes()==raw.tobytes(),
            'Added guard bands changed complete ownershipRGBA')
    for rect in edge_bands((0,0,padded.width,padded.height),24):
        require(padded.getchannel('A').crop(rect).getextrema()==(0,0),'Added map guard band is not actualAlpha0')
    guard_path=HERE/'registered-frames'/f'class-{index:03}-whole-ownership-alpha0-guard.png'
    save_png(guard_path,padded,check)
    l,t,rr,b=r['registeredFrameRectangle'];ol,ot,_,_=r['masterRectangleLTRB']
    w,h=selected['mapping']['sourceNativeSize'];sx=(rr-l)/w;sy=(b-t)/h
    require(abs(sx-sy)<0.001,'Registered map transform is not uniform')
    affine=[sx,0,l-ol+24,0,sy,t-ot+24]
    target=padded.convert('RGBa').transform((w,h),Image.Transform.AFFINE,tuple(affine),Image.Resampling.BICUBIC).convert('RGBA')
    require(alpha_stats(target)['alpha8Pixels']>0,'Registered own frame became visually empty')
    before_path=HERE/'registered-frames'/f'class-{index:03}-before-native.png';save_png(before_path,target,check)
    return target,{'classIndex':index,'completeOwnershipCrop':ref(original),'addedAlpha0Guard':ref(guard_path),
        'wholeOriginalRgbaRestoreVerified':True,'addedGuardPixelsPerSide':24,'actualAlpha0GuardBandCount':4,
        'registeredBeforeNative':ref(before_path),'nativeSize':[w,h],
        'nativeToGuardedOwnershipAffine':affine,'nativeToRawMasterRectangle':r['registeredFrameRectangle'],
        'fullSourceFrameAspectPreserved':True,'visibleBoundingBoxFitUsed':False,'sourceAlphaMaskUsed':False,
        'visibleAlpha8OutsideNativeWindow':r['outsideAlpha8Pixels'],
        'lowAlpha1To7OutsideNativeWindow':r['outsideAlpha1To7Pixels'],
        'registrationAcceptedByUser':False,'nativeRuntimeRegistrationVerified':False,
        'origin':selected['origin'],'imagegenRequest':selected['request']}


def parse_native_independently(data):
    """Direct byte reader: no project codec, source parser or native inspector."""
    require(data[:8]==b'QQF\x1aDIMG' and len(data)>=40,'Independent DIMG signature/header differs')
    header=list(struct.unpack_from('<8I',data,8));version,info,count,directions,*_=header
    require(version==65536 and info==24 and 1<=count<=512 and directions==1,'Independent map DIMG declarations differ')
    frames=[];images={};cursor=40
    for index in range(count):
        start=cursor;require(cursor+16<=len(data),'Independent frame header truncated')
        marker,x,y,mode=struct.unpack_from('<IiiI',data,cursor);cursor+=16
        require(marker==0 and mode in (0,3),'Independent map frame marker/mode differs')
        frame={'index':index,'offset':start,'frameOffset':[x,y],'pixelMode':mode,'empty':mode==0}
        if mode:
            require(cursor+12<=len(data),'Independent image metadata truncated')
            w,h,unknown=struct.unpack_from('<3I',data,cursor);cursor+=12
            require(0<w<=4096 and 0<h<=4096 and cursor+w*h*3<=len(data),'Independent frame extent/payload invalid')
            start_pixel=cursor;end=cursor+w*h*3;payload=data[cursor:end];cursor=end
            values=struct.unpack_from('<'+str(w*h)+'H',payload);opacities=payload[w*h*2:];rgba=bytearray()
            for rgb,a in zip(values,opacities,strict=True):
                rgba.extend((((rgb>>11)&31)*255//31,((rgb>>5)&63)*255//63,(rgb&31)*255//31,(min(32,a)*255+16)//32))
            image=Image.frombytes('RGBA',(w,h),bytes(rgba));images[index]=image
            frame.update({'width':w,'height':h,'unknownImageHeaderWord':unknown,'pixelDataOffset':start_pixel,
                          'pixelByteLength':end-start_pixel,'encodedPixelSha256':sha(payload)})
        else:frame.update({'width':0,'height':0})
        frames.append(frame)
    require(cursor==len(data),'Independent DIMG has unparsed trailing bytes')
    return {'headerWords':header,'declaredCanvas':header[6:8],'frames':frames,'byteLength':len(data)},images


def nonpixel_compare(original,patched,frames):
    require(len(original)==len(patched),'Map container length changed')
    cursor=0
    for frame in frames:
        if frame['empty']:continue
        start=frame['pixelDataOffset'];end=start+frame['pixelByteLength']
        require(original[cursor:start]==patched[cursor:start],'Original map nonpixel bytes changed')
        cursor=end
    require(original[cursor:]==patched[cursor:],'Original map tail/structural empty bytes changed')


def independent_quantized_rgba(image):
    result=bytearray()
    for r,g,b,a in image.getdata():
        result.extend((((r*31+127)//255)*255//31,((g*63+127)//255)*255//63,
                       ((b*31+127)//255)*255//31,(((a*32+127)//255)*255+16)//32))
    return Image.frombytes('RGBA',image.size,bytes(result))


def native_contacts(items,check=False,output_base=None):
    output_base=output_base or HERE
    frames=[(item,frame) for item in items for frame in item['frames'] if not frame['empty']]
    result=[]
    for page,start in enumerate(range(0,len(frames),20),1):
        batch=frames[start:start+20];cw,ch=420,324;columns=4;rows=(len(batch)+columns-1)//columns
        sheet=Image.new('RGB',(columns*cw,rows*ch),'#cfc7b8');draw=ImageDraw.Draw(sheet);members=[]
        for slot,(item,frame) in enumerate(batch):
            picture=Image.open(ROOT/frame['file']).convert('RGBA');left,top=slot%columns*cw,slot//columns*ch
            draw.text((left+5,top+4),item['nativePath'].split('mapElem/',1)[-1]+f' f{frame["index"]}',fill='#244c41')
            draw.text((left+5,top+20),f'{picture.size} off={frame["frameOffset"]} C{frame["sourceRgbaClassIndex"]}',fill='#244c41')
            # Exact native1x / nearest2x on both light and dark. Oversize frames
            # receive separate complete native1x/2x panels, never silently fit.
            if picture.width>95 or picture.height>84:
                big=output_base/'native-contact-large'/f'{Path(item["nativePath"]).parent.name}-{Path(item["nativePath"]).stem}-f{frame["index"]:03}.png'
                w,h=picture.size;panel=Image.new('RGB',(2*w+30,h+45),'#cfc7b8');pd=ImageDraw.Draw(panel)
                for xx,color,label in [(10,'#f2eadc','native1x light'),(w+20,'#253a42','native1x dark')]:
                    pd.text((xx,8),label,fill='#244c41');pd.rectangle((xx,30,xx+w-1,30+h-1),fill=color);panel.paste(picture,(xx,30),picture)
                large=Image.new('RGB',(4*w+30,2*h+45),'#cfc7b8');ld=ImageDraw.Draw(large)
                doubled=picture.resize((w*2,h*2),Image.Resampling.NEAREST)
                for xx,color,label in [(10,'#f2eadc','nearest2x light'),(2*w+20,'#253a42','nearest2x dark')]:
                    ld.text((xx,8),label,fill='#244c41');ld.rectangle((xx,30,xx+2*w-1,30+2*h-1),fill=color);large.paste(doubled,(xx,30),doubled)
                save_png(big,panel,check);big2=big.with_name(big.stem+'-2x.png');save_png(big2,large,check)
                # A visibly labelled scaled overview is supplementary only.
                overview=picture.copy();overview.thumbnail((190,220),Image.Resampling.LANCZOS)
                sheet.paste(overview,(left+(cw-overview.width)//2,top+50),overview)
                draw.text((left+5,top+ch-25),'OVERVIEW ONLY; exact1x/2x separate panels',fill='#6a422c')
                members.append({'nativePath':item['nativePath'],'frameIndex':frame['index'],'nativeFrame':ref(ROOT/frame['file']),
                    'exact1xPanel':ref(big),'exact2xPanel':ref(big2),'overviewIsNativeScale':False})
            else:
                for color,x in [('#f2eadc',left+5),('#253a42',left+cw//2+3)]:
                    draw.rectangle((x,top+43,x+cw//2-10,top+ch-8),fill=color)
                    sheet.paste(picture,(x+5,top+50),picture)
                    doubled=picture.resize((picture.width*2,picture.height*2),Image.Resampling.NEAREST)
                    sheet.paste(doubled,(x+5,top+50+picture.height+12),doubled)
                members.append({'nativePath':item['nativePath'],'frameIndex':frame['index'],
                    'nativeFrame':ref(ROOT/frame['file']),'exact1xAndNearest2xOnBothBackgrounds':True})
        path=output_base/f'native-contact-{page:02}.png';save_png(path,sheet,check)
        record={**ref(path),'absolutePath':str(path.resolve()),'members':members,
            'purpose':'Actual decoded native frames1x and nearest2x on light/dark; large complete frames in separate panels',
            'actuallyViewed':False,'notRuntimeScreenshot':True}
        save_json(Path(str(path)+'.source.json'),record,check);result.append(record)
    return result


def reference_report(items,masters,contacts,check=False,output_base=None):
    output_base=output_base or HERE
    sets={};delivered=[];technical_seen=set()
    for record in masters['reports']:
        if 'master' not in record:continue
        request_path=ROOT/record['imagegenRequest']['file'];request=json.loads(request_path.read_bytes())
        set_id=record['imagegenRequest']['sha256']
        sets[set_id]={'imagegenRequest':record['imagegenRequest'],'jobId':request['id'],
            'actualReferenceImageInputs':request['referenceList'],
            'allCompositeMembersExplicitInEachInput':True,'actuallyViewedByPreparingAgent':True,
            'generationRecord':record['generationRecord']}
        delivered.append({'file':record['master']['file'],'absolutePath':str((ROOT/record['master']['file']).resolve()),
            'sha256':record['master']['sha256'],'kind':'real-returned-mother','referenceSet':set_id,
            'actualReferencePathsAndPurposes':[{'absolutePath':r['absolutePath'],'purpose':r['purpose'],
                'allCompositeMembersInReferenceSet':set_id} for r in request['referenceList']]})
        for cell in record['cells']:
            delivered.append({'file':cell['crop']['file'],'absolutePath':str((ROOT/cell['crop']['file']).resolve()),
                'sha256':cell['crop']['sha256'],'kind':'whole-ownership-unused' if cell.get('unused') else 'whole-ownership-target',
                'referenceSet':set_id,'nativeTargetCount':cell['nativeTargetCount'],
                'actualReferencePathsAndPurposes':[{'absolutePath':r['absolutePath'],'purpose':r['purpose']} for r in request['referenceList']]})
    for item in items:
        frame_refs=[]
        for frame in item['frames']:
            if frame['empty']:continue
            request=frame['registeredOwnFrame']['imagegenRequest'];reference_set=sets[request['sha256']]
            entry={'sourceFrameIndex':frame['index'],'referenceSet':request['sha256'],
                'actualReferencePathsAndPurposes':[{'absolutePath':r['absolutePath'],'purpose':r['purpose'],
                    'allCompositeMembersInReferenceSet':request['sha256']} for r in reference_set['actualReferenceImageInputs']]}
            frame_refs.append(entry)
            delivered.append({'file':frame['file'],'absolutePath':str((ROOT/frame['file']).resolve()),'sha256':frame['sha256'],
                'kind':'decoded-native-frame','nativePath':item['nativePath'],**entry})
            for field in ('addedAlpha0Guard','registeredBeforeNative'):
                technical=frame['registeredOwnFrame'][field]
                if technical['file'] in technical_seen:continue
                technical_seen.add(technical['file'])
                delivered.append({**technical,'absolutePath':str((ROOT/technical['file']).resolve()),
                    'kind':'technical-'+field,'referenceSet':request['sha256'],
                    'newImageGenerationInvoked':False,'completeOwnershipRawRetained':True})
        delivered.append({'file':item['file'],'absolutePath':str((ROOT/item['file']).resolve()),'sha256':item['sha256'],
                          'kind':'native-multiframe-resource','nativePath':item['nativePath'],'orderedFrameReferences':frame_refs})
    for contact in contacts:
        delivered.append({'file':contact['file'],'absolutePath':contact['absolutePath'],'sha256':contact['sha256'],
            'kind':'native-delivery-contact','members':contact['members'],
            'referencePolicy':'Every member links to its delivered native frame above and its exact image input reference set; no new image model generation'})
        for member in contact['members']:
            for field in ('exact1xPanel','exact2xPanel'):
                if field not in member:continue
                panel=member[field]
                delivered.append({**panel,'absolutePath':str((ROOT/panel['file']).resolve()),
                    'kind':'technical-native-scale-panel','members':[{'nativeFrame':member['nativeFrame']}],
                    'newImageGenerationInvoked':False})
    for metadata_path in sorted((HERE/'recovery-diagnostics').glob('*.png.source.json')):
        diagnostic=json.loads(metadata_path.read_bytes());picture=ROOT/diagnostic['file']
        require(ref(picture)=={k:diagnostic[k] for k in ('file','sha256')},'Technical diagnostic image changed')
        parent=diagnostic['members'][0]['nativeFrame']
        require(any(d['file']==parent['file'] and d['sha256']==parent['sha256'] for d in delivered),
                'Technical diagnostic has no actual returned mother provenance')
        delivered.append({**diagnostic,'kind':'technical-RGBA-matte-preview','newImageGenerationInvoked':False})
    already={d['file'] for d in delivered}
    for row in generation_inventory()['returnedImages']:
        if row['image']['file'] in already:continue
        generation=json.loads((ROOT/row['generationRecord']['file']).read_bytes())
        submission=json.loads((ROOT/generation['submission']['file']).read_bytes())
        inputs=[]
        for reference in generation['references']:
            path=ROOT/reference['file'];sidecar=Path(str(path)+'.source.json')
            provenance=json.loads(sidecar.read_bytes()) if sidecar.exists() else {}
            inputs.append({**reference,'absolutePath':str(path.resolve()),
                'purpose':provenance.get('purpose',reference.get('role','See exact submitted prompt')),
                'originalAbsolutePath':provenance.get('originalAbsolutePath'),
                'allCompositeMembers':provenance.get('members',[])})
        require(submission['input']['referenced_image_paths']==[r['absolutePath'] for r in inputs],
                'Unselected returned image actual reference input list differs')
        delivered.append({'file':row['image']['file'],'absolutePath':str((ROOT/row['image']['file']).resolve()),
            'sha256':row['image']['sha256'],'kind':'actual-unselected-returned-image-retained-not-native',
            'generationRecord':row['generationRecord'],'actualReferencePathsAndPurposes':inputs,
            'nativeTargetCount':0,'originalCompleteRgbaRetained':True})
    result={'schemaVersion':1,'scope':'Every delivered native resource/frame, actual mother, complete unused/target ownership and contact; every actual input absolute path/purpose and all composite members',
            'referenceSets':sets,'deliveredImages':delivered,'sourcePixelsReused':False,'sourceAlphaMaskReused':False,
            'historicalPeerGenerationsAreNotNewBatchGenerations':True,'visualAccepted':False}
    save_json(output_base/'reference-inputs.json',result,check)
    lines=['# 逐成图实际参考（含完整原图与所有拼图成员）','','每张真实母图生成前打开了所列实际参考；技术切片/解码/接触图沿用其母图来源，不计新生图。','']
    for entry in delivered:
        lines+=['## '+entry['absolutePath'],'']
        if entry.get('referenceSet'):
            for r in sets[entry['referenceSet']]['actualReferenceImageInputs']:
                lines+=['- `'+r['absolutePath']+'` — '+r['purpose']+'。']
                for member in r.get('allCompositeMembers',[]):
                    lines+=['  - 拼图原图 `'+member['absolutePath']+'`。']
        elif entry.get('members'):
            for member in entry['members']:
                r=member.get('nativeFrame',member);lines+=['- 拼图原图 `'+str((ROOT/r['file']).resolve())+'`；生成参考见该帧条目。']
        elif entry.get('orderedFrameReferences'):
            for frame in entry['orderedFrameReferences']:
                lines+=['- 原帧 '+str(frame['sourceFrameIndex'])+'：']
                lines+=['  - `'+r['absolutePath']+'` — '+r['purpose']+'。' for r in frame['actualReferencePathsAndPurposes']]
        else:
            lines+=['- `'+r['absolutePath']+'` — '+r['purpose']+'。' for r in entry.get('actualReferencePathsAndPurposes',[])]
        lines+=['']
    save(output_base/'REFERENCE_IMAGES.md',('\n'.join(lines)+'\n').encode(),check)
    return ref(output_base/'reference-inputs.json')


def generation_inventory():
    rows=[];seen=set();failed=[]
    for path in sorted(HERE.rglob('*.png.generation.json')):
        value=json.loads(path.read_bytes())
        require(value.get('tool')=='image_gen.imagegen' and value.get('route')=='builtin'
                and value.get('art_source')=='host_image' and value.get('generationCount')==1,
                'Unexpected actual map generation accounting')
        picture=ROOT/value['file'];require(picture.resolve().is_relative_to(HERE.resolve())
            and ref(picture)=={k:value[k] for k in ('file','sha256')},'Returned map PNG byte identity/scope differs')
        for key in ('submission','returnedMetadata','prompt'):
            require(ref(ROOT/value[key]['file'])==value[key],'Returned map generation evidence differs: '+key)
        identity=(value.get('hostSource'),value['sha256'])
        if identity in seen:continue
        seen.add(identity)
        rows.append({'image':ref(picture),'generationRecord':ref(path),'hostSource':value.get('hostSource'),
                     'actualModel':value.get('actualModel'),'actualQuality':value.get('actualQuality'),
                     'submission':value['submission'],'returnedMetadata':value['returnedMetadata']})
    for path in sorted(HERE.rglob('*failed*.json')):
        value=json.loads(path.read_bytes())
        candidates=value if isinstance(value,list) else value.get('attempts',value.get('failures',[value]))
        for entry in candidates:
            if isinstance(entry,dict) and entry.get('tool')=='image_gen.imagegen' and entry.get('returnedImages')==0:
                failed.append({'record':ref(path),'attempt':entry,'modelSideGenerationCount':entry.get('modelSideGenerationCount')})
    return {'successfulReturnedImages':len(rows),'returnedImages':rows,'knownFailedNoImageAttempts':failed,
            'knownFailedNoImageAttemptCount':len(failed),'knownToolSubmissionLowerBound':len(rows)+len(failed),
            'modelSideGenerationCount':None,'historicalReferencedGenerationsCountedAsNew':False,
            'scope':'Actual returned image artifacts in this isolated batch including unselected/repair returns; source peer history is excluded'}


def audit_reference_bytes(check=False,ready_subset=False):
    output_base=HERE/'ready-subset-v1' if ready_subset else HERE
    report=json.loads((output_base/'reference-inputs.json').read_bytes());found={};occurrences=0
    def visit(value):
        nonlocal occurrences
        if isinstance(value,dict):
            if isinstance(value.get('file'),str) and isinstance(value.get('sha256'),str):
                path=(ROOT/value['file']).resolve(strict=True)
                require(path.is_relative_to(ROOT),'Delivered reference escaped project')
                require(sha(path.read_bytes())==value['sha256'],'Delivered reference bytes differ: '+value['file'])
                if value.get('absolutePath'):require(Path(value['absolutePath']).resolve()==path,'Reference absolute path differs')
                found[value['file']]=value['sha256'];occurrences+=1
            if value.get('originalAbsolutePath') and value.get('originalSha256'):
                require(sha(Path(value['originalAbsolutePath']).read_bytes())==value['originalSha256'],'Current style original byte snapshot differs')
            for child in value.values():visit(child)
        elif isinstance(value,list):
            for child in value:visit(child)
    visit(report)
    result={'schemaVersion':1,'checkedOn':'2026-11-30' if ready_subset else '2026-11-29','referenceInputs':ref(output_base/'reference-inputs.json'),
            'checkedFileReferenceOccurrences':occurrences,'uniqueActualFiles':len(found),
            'everyDeclaredFileShaAndAbsolutePathVerified':True,'everyCompositeMemberExplicit':True,
            'sourceStyleOriginalSnapshotsPreserved':True,'passed':True,'visualAccepted':False}
    save_json(output_base/('reference-byte-audit-20261130.json' if ready_subset else 'reference-byte-audit-20261129.json'),result,check)
    print('actual reference byte audit',occurrences,'occurrences',len(found),'unique PASS')
    return result


def document_native(manifest,check=False):
    identity=ref(HERE/'manifest.json');generation=generation_inventory()
    independent_path=HERE/'native-independent-readback-20261129.json';independent=None
    if independent_path.exists():
        independent=json.loads(independent_path.read_bytes())
        require(independent['manifest']==identity and independent['passed'],'Final map independent readback has another manifest')
    contact_path=HERE/'native-contact-review-20261129.json';review=None
    if contact_path.exists():
        review=json.loads(contact_path.read_bytes())
        require(review['manifest']==identity and review['allRequiredImagesActuallyViewed'] is True,
                'Native contact actual-view record belongs to another manifest/incomplete')
        expected={r['file']:r['sha256'] for r in manifest['contacts']}
        for c in manifest['contacts']:
            for member in c['members']:
                for key in ('exact1xPanel','exact2xPanel'):
                    if key in member:expected[member[key]['file']]=member[key]['sha256']
        require({r['file']:r['sha256'] for r in review['actuallyViewedImages']}==expected,
                'Final map actual-view report omits standard/large full native1x2x contact')
    warnings=sum(len(r['visualAlphaWarnings']) for r in manifest['items'])
    value={'schemaVersion':1,'checkedOn':'2026-11-29','stage':'Native static batch candidates exported; user/runtime/whole-map acceptance pending',
        'manifest':identity,'sourceContract':manifest['sourceContract'],'sourceRecords':manifest['sourceRecords'],
        'resources':230,'declaredPositions':615,'nonemptyPositions':609,'originalStructuralEmptyPositions':6,
        'independentRgbaClasses':498,'sourceAliasClasses':manifest['sourceAliasClassCount'],
        'actualGenerationAccounting':generation,'staticGate':manifest['gateReport'],
        'independentReadback':ref(independent_path) if independent else None,
        'nativeContactsActualView':ref(contact_path) if review else None,
        'referenceInputs':manifest['referenceInputs'],'referenceByteAudit':ref(HERE/'reference-byte-audit-20261129.json')
            if (HERE/'reference-byte-audit-20261129.json').exists() else None,
        'formatAndAllSourceNonpixelBytesVerified':True,'completeRgbaOwnershipIncludingUnusedRetained':True,
        'defaultInstallResourceCount':manifest['defaultInstallResourceCount'],'visualAlphaEnvelopeWarningCount':warnings,
        'defaultInstallEligibilityPolicy':manifest['defaultInstallPolicy'],
        'nativeRuntimeVerified':False,'sourceTimingVerified':False,'geometryAccepted':False,'visualAccepted':False,
        'installedToClient':False,'allMapArtComplete':False,'wholeGamePercentage':None,'mobileAcceptanceComplete':False,
        'readonlyReplayReceiptPath':'assets/native-client-maps/map-elements-extra-v1/readonly-replay-receipt-20261129.json',
        'knownLimits':['Source community-patched identity is not verified official historical version',
            '137 geometry associations remain candidates and93 are unbound; no grid/collision/occlusion field invented',
            'All ordered frame positions preserved, but milliseconds/loop/trigger/live movement unknown',
            'Source Alpha envelopes may differ; conservative default excludes mismatches rather than copying source masks',
            'All source inventory paths are not actual runtime startup/reachability proof',
            'Original map peers are unaccepted candidates, not broadly user-approved maps',
            'Only root handles aggregate/fixture/client/install/build/Git checkpoint/push']}
    save_json(DOC,value,check)
    save(DOC.with_suffix('.md'),(
        '# 道家 Q 版地图图元补齐静态交付（2026-11-29）\n\n'
        f'230 条原生路径、615 声明帧位（609 非空、6 原结构空位），完整 RGBA 精确去重 498 类，原同源别名 {manifest["sourceAliasClassCount"]} 组。所有帧位/尺寸/偏移/方向/未知头和非像素字节均保留。\n\n'
        f'真实返回 {generation["successfulReturnedImages"]} 张；已知无图失败 {generation["knownFailedNoImageAttemptCount"]} 次；已知工具提交至少 {generation["knownToolSubmissionLowerBound"]} 次。实际模型/质量未披露则保持 unknown，旧参考生成不计成本批。\n\n'
        f'完整母图和每格 RGBA（包括未用格）保留，可逐像素重拼。没有套源 Alpha、擦低 Alpha、取最大连通块或按可见边框适配；按注册完整原框统一采样。原生独立回读：{"已通过同SHA" if independent else "尚待实际执行"}；原尺寸明暗 1x/2x 接触图：{"已逐图实际打开" if review else "尚待逐图实际打开"}。\n\n'
        f'源/自有 Alpha 包络差异记录 {warnings} 项。沿用保守地图默认资格：仅整资源所有帧的原生不透明类别与 Alpha8 包络均相同者，共 {manifest["defaultInstallResourceCount"]} 条；技术资格不是用户验收，不擅自扩大安装集合。\n\n'
        '逐成图的实际参考绝对路径、用途、每个参考拼图的全部原图见 `assets/native-client-maps/map-elements-extra-v1/reference-inputs.json`。主风格来自 `F:/work/image/designs/world-map-original-20260925/world-map-original.png` 当前逐字节快照；同类自有静态候选仅作连续性参考，未声称用户整批通过。\n\n'
        '原 7 套缺序列均补全所有声明帧位，未用单静帧凑数。137 路径可关联元素几何候选，93 路径仍未知；格子/碰撞/遮挡/连边语义、原时序和运行挂点仍待证据。整款美术、客户端全流程和手游验收尚未完成。本窗口未改原客户端、聚合或 Git，主窗口后续统一合包验证与保存。\n'
    ).encode('utf-8'),check)


def structural_selfcheck(check=False):
    """Unshipped uniform byte planes exercise each original frame boundary."""
    source=json.loads((HERE/'source-records.json').read_bytes());originals=independent_archive_sources(source)
    positions=empty=0
    for resource in source['resources']:
        raw,metadata,_=originals[resource['nativePath']];synthetic={}
        for frame in metadata['frames']:
            if frame['empty']:empty+=1;continue
            w,h=frame['width'],frame['height'];n=frame['index']
            synthetic[n]=Image.new('RGBA',(w,h),((n*37+13)%256,(w*19+7)%256,(h*23+29)%256,255 if n%2 else 117))
        changed,_,_=codec.replace_frames(raw,synthetic)
        nonpixel_compare(raw,changed,metadata['frames']);after,decoded=parse_native_independently(changed)
        require(after['headerWords']==metadata['headerWords'],'Structural selfcheck changed declaration')
        for frame in after['frames']:
            if frame['empty']:continue
            require(independent_quantized_rgba(synthetic[frame['index']]).tobytes()==decoded[frame['index']].tobytes(),
                    'Structural selfcheck independent quantization mismatch')
            positions+=1
    result={'schemaVersion':1,'checkedOn':'2026-11-29','converter':ref(Path(__file__)),
        'codec':ref(ROOT/'scripts/native-ui-format.py'),'sourceContract':ref(HERE/'source-contract.json'),
        'actualSourceContainerLayoutsExercised':230,'unshippedSyntheticPlanes':positions,'originalEmptyMarkersPreserved':empty,
        'testScope':'In-memory byte layout, all nonpixel boundaries, independent RGB565/Alpha32 quantization; not generated artwork or a native-art acceptance run',
        'nativeArtFilesWrittenByThisCheck':0,'newModelImagesByThisCheck':0,'passed':True}
    save_json(HERE/'converter-structural-selfcheck-20261129.json',result,check)
    print('structural memory selfcheck230containers609planes6empty PASS; no art/native files written')
    return result


def snapshot_outputs():
    receipt=HERE/'readonly-replay-receipt-20261129.json'
    files=[p for p in HERE.rglob('*') if p.is_file() and p!=receipt]
    files+=[Path(__file__).resolve(),DOC,DOC.with_suffix('.md')]
    return {str(p.resolve()):{'sha256':sha(p.read_bytes()),'size':p.stat().st_size,'mtimeNs':p.stat().st_mtime_ns}
            for p in files if p.exists()}


def readonly_replay(record_receipt=False):
    before=snapshot_outputs();source=sources(True);reference_materials(source,True)
    if (HERE/'manifest.json').exists():
        manifest=export_native(source,True)
        identity=ref(HERE/'manifest.json')
        if (HERE/'native-independent-readback-20261129.json').exists():independent_readback(identity['sha256'],True)
        if (HERE/'reference-byte-audit-20261129.json').exists():audit_reference_bytes(True)
        document_native(manifest,True)
    else:
        image_jobs(source,True)
    subset_path=HERE/'ready-subset-v1/manifest.json'
    if subset_path.exists():
        export_native(source,True,True)
        if (subset_path.parent/'native-independent-readback-20261130.json').exists():
            independent_readback(ref(subset_path)['sha256'],True,True)
        if (subset_path.parent/'reference-byte-audit-20261130.json').exists():audit_reference_bytes(True,True)
    if (HERE/'split-repair-admission-selfcheck-20261130.json').exists():split_admission_selfcheck(True)
    if (HERE/'source-independent-readback-20261129.json').exists():independent_source_check(True)
    if (HERE/'converter-structural-selfcheck-20261129.json').exists():structural_selfcheck(True)
    after=snapshot_outputs();require(before==after,'Read-only map replay changed file set/size/SHA/mtime')
    result={'schemaVersion':1,'checkedOn':'2026-11-29','sourceContract':ref(HERE/'source-contract.json'),
        'manifest':ref(HERE/'manifest.json') if (HERE/'manifest.json').exists() else None,
        'converter':ref(Path(__file__)),'comparedActualFiles':len(before),
        'allFileSetSha256SizeAndMtimeNsUnchanged':True,'checkPerformedNoWrites':True,
        'receiptIsOnlySubsequentExplicitWrite':record_receipt,'passed':True,
        'sourceTimingVerified':False,'nativeRuntimeVerified':False,'visualAccepted':False}
    if record_receipt:save_json(HERE/'readonly-replay-receipt-20261129.json',result)
    print('read-only replay',len(before),'actual files SHA/size/mtime/fullset unchanged PASS')
    return result


def export_native(source,check=False,ready_subset=False):
    chosen,gate=gate_masters(check)
    output_base=HERE/'ready-subset-v1' if ready_subset else HERE
    if ready_subset:
        require(set(chosen)==set(range(37)),'Ready subset requires exactly the fixed first37 source classes')
        require(all(not r['blockers'] for r in gate['reports'] if r.get('selectedForNativePage') and 'master' in r),
                'A selected actual returned page failed strict ownership/window/Alpha gates')
        require(all(b['id']=='awaiting-real-builtin-returned-mother' for b in gate['blockers'])
                and len(gate['blockers'])==44,'Ready subset must leave exactly the other44 original pages pending')
        resources=[r for r in source['resources'] if any(not p['empty'] for p in r['positions'])
                   and all(p['empty'] or p['classIndex'] in chosen for p in r['positions'])]
        require(len(resources)==14 and sum(len(r['positions']) for r in resources)==39
                and all(not p['empty'] for r in resources for p in r['positions']),
                'Ready subset must retain exactly14 complete resources/39 nonempty positions')
    else:
        require(gate['passed'],'Map real-image/ownership/registered-window gate blocked; no native completion claim')
        resources=source['resources']
    transformed={};registrations={}
    for index in sorted(chosen):
        transformed[index],registrations[index]=registered_picture(chosen[index],check)
    items=[]
    with zipfile.ZipFile(ARCHIVE) as archive:
        package=archive.read(PREFIX+'data/object.pkg')
        for record in resources:
            original,compressed_sha=codec.reader.unpack_resource(package,record['sourcePackageEntry'])
            require(sha(original)==record['sourceSha256'] and compressed_sha==record['compressedSha256'],'Export source map bytes changed')
            replacements={p['frameIndex']:transformed[p['classIndex']] for p in record['positions'] if not p['empty']}
            output,metadata,_=codec.replace_frames(original,replacements)
            nonpixel_compare(original,output,record['metadata']['frames'])
            old,old_images=parse_native_independently(original);new,new_images=parse_native_independently(output)
            require(old['headerWords']==new['headerWords'],'Independent export header changed')
            patch=output_base/'patch'/record['nativePath'];save(patch,output,check)
            frames=[];warnings=[]
            for position,before,after in zip(record['positions'],old['frames'],new['frames'],strict=True):
                expected={k:v for k,v in before.items() if k!='encodedPixelSha256'}
                require({k:v for k,v in after.items() if k!='encodedPixelSha256'}==expected,'Independent export frame structure/offset changed')
                i=before['index']
                if before['empty']:
                    frames.append({'index':i,'sourceFrameIndex':i,'empty':True,'pixelMode':0,'width':0,'height':0,
                        'frameOffset':before['frameOffset'],'originalStructuralEmptyBytesPreserved':True});continue
                index=position['classIndex'];picture=new_images[i];expected_picture=independent_quantized_rgba(transformed[index])
                require(picture.tobytes()==expected_picture.tobytes(),'Independent encode math differs from actual native output')
                geometry=registrations[index]
                require(geometry['visibleAlpha8OutsideNativeWindow']==0,'Visible own art excluded from native frame')
                png=output_base/'decoded'/record['nativePath'].removesuffix('.img')/f'frame-{i:03}.png';save_png(png,picture,check)
                own_alpha=alpha_stats(picture);old_alpha=alpha_stats(old_images[i])
                matched=(old_alpha['alphaExtrema']==[255,255])==(own_alpha['alphaExtrema']==[255,255])
                envelope=own_alpha['alpha8BoundingBox']==old_alpha['alpha8BoundingBox']
                if not matched:warnings.append(f'source-opaque-class-differs-frame-{i}')
                if not envelope:warnings.append(f'source-own-visible-envelope-differs-frame-{i}')
                frames.append({**ref(png),'index':i,'sourceFrameIndex':i,'empty':False,'width':after['width'],
                    'height':after['height'],'pixelMode':3,'frameOffset':after['frameOffset'],
                    'sourceRgbaClassIndex':index,'sourceEncodedPixelSha256':before['encodedPixelSha256'],
                    'encodedPixelSha256':after['encodedPixelSha256'],'decodedRgbaSha256':sha(picture.tobytes()),
                    'decodedAlpha':{'extrema':own_alpha['alphaExtrema'],'alpha8BoundingBox':own_alpha['alpha8BoundingBox'],
                        'transparentPixelCount':own_alpha['alpha0Pixels'],'fullyOpaquePixelCount':own_alpha['alpha255Pixels'],
                        'totalPixels':own_alpha['totalPixels']},'sourceDecodedAlpha':old_alpha,
                    'sourceOpaqueClassMatched':matched,'sourceVisibleEnvelopeMatched':envelope,
                    'registeredOwnFrame':geometry,'sourceFrameDurationMs':None})
            g=record['mapGeometryCandidate'];eligible=not warnings
            item={**ref(patch),'nativePath':record['nativePath'],'elementId':g['elementId'] if g else None,'family':record['family'],
                'sourceSha256':record['sourceSha256'],'sourceCompressedSha256':record['compressedSha256'],
                'sourcePacked':True,'sourceLoose':False,'sourcePackageEntry':record['sourcePackageEntry'],
                'sourceDeclaredCanvas':record['metadata']['declaredCanvas'],'sourceFrameOrder':list(range(record['metadata']['frameCount'])),
                'frames':frames,'candidateRepresentation':'complete-sequence-candidate' if len(frames)>1 else 'static-single-frame',
                'sourceMapElemOffsetRaw':g['mapElemOffsetRaw'] if g else None,'sourceFootprintCells':g['footprintCells'] if g else None,
                'sourceGridAttr':g['gridAttrRaw'] if g else None,'bindingStatus':g['bindingStatus'] if g else 'unknown-resource-to-element-binding',
                'sourceGeometryAssociation':g,'sourceFrameDurationMs':None,'combinedRenderOriginKnown':False,'combinedRenderOrigin':None,
                'nativeTimingVerified':False,'nativeRuntimeVerified':False,'visualAccepted':False,'geometryAccepted':False,'accepted':False,
                'technicalFormatVerified':True,'nonpixelSourceBytesPreserved':True,'nativeEncodedRoundTripVerified':True,
                'containerNormalization':False,'packageCompressionRoundTripVerified':zlib.decompress(zlib.compress(output))==output,
                'visualAlphaWarnings':warnings,'defaultInstallEligible':eligible,
                'nativeDecodedAlphaClassAndEnvelopeMatchSource':eligible,
                'defaultInstallEligibilityVerifiedAfterNativeEncoding':True,'defaultInstallEligibilityIsVisualAcceptance':False,
                'knownSemanticIssues':['Source phase timing/occlusion/edge-mask/native lookup remain unverified'],
                'usedBySourceMapCount':g['usedBySourceMapCount'] if g else None}
            items.append(item)
    expected=(14,39,39) if ready_subset else (230,615,609)
    actual=(len(items),sum(len(i['frames']) for i in items),sum(not f['empty'] for i in items for f in i['frames']))
    require(actual==expected,'Export complete resource/declared/nonempty count differs')
    contacts=native_contacts(items,check,output_base);references=reference_report(items,gate,contacts,check,output_base)
    manifest={'schemaVersion':1,'id':'native-map-elements-extra-ready-subset-v1' if ready_subset else 'native-map-elements-extra-v1',
        'scope':'Fixed first37 classes as14 complete resources/39 nonempty positions; other44 original pages pending' if ready_subset else 'Complete230 missing mapElem source paths/all615 declared positions; unaccepted original DaoistQ registered art candidates',
        'sourceContract':ref(HERE/'source-contract.json'),'sourceRecords':ref(HERE/'source-records.json'),
        'gateReport':ref(HERE/'gate-report.json'),'items':items,'convertedNativeResourceCount':actual[0],
        'sourceFramePositions':actual[1],'decodedNonemptyPositions':actual[2],'structuralEmptyPositions':actual[1]-actual[2],
        'independentRgbaClasses':len(chosen),'sourceAliasClassCount':sum(len(c['positions'])>1 for c in source['uniqueRgbaClasses'] if c['classIndex'] in chosen),
        'readySubsetOnly':ready_subset,'selectedReturnedImageGatesPassed':True,
        'remainingOriginalPagesAwaitingActualReturn':44 if ready_subset else 0,
        'singleFrameNativeResources':sum(len(i['frames'])==1 for i in items),
        'completeSequenceNativeResources':sum(len(i['frames'])>1 for i in items),
        'defaultInstallNativePaths':[i['nativePath'] for i in items if i['defaultInstallEligible']],
        'defaultInstallResourceCount':sum(i['defaultInstallEligible'] for i in items),
        'defaultInstallPolicy':'Conservative prior map policy retained: exact decoded opaque class plusAlpha8 envelope equality on every nonempty frame. Eligibility is only static format/Alpha evidence, not approval or runtime reachability.',
        'nativeFrameStructurePreserved':True,'nonpixelSourceBytesPreserved':True,'inventoryFitPerformed':False,
        'alphaCropPerformed':False,'visibleBoundingBoxFitUsed':False,'registeredFullFrameSampling':True,
        'completeMotherOwnershipAndUnusedRgbaRetained':True,'sourceAlphaMaskReused':False,
        'referenceInputs':references,'contacts':contacts,'converterSources':[ref(Path(__file__)),ref(ROOT/'scripts/native-ui-format.py')],
        'imageProcessingRuntime':{'pillowVersion':PILLOW_VERSION},'sourceTimingVerified':False,'nativeRuntimeVerified':False,
        'sourceFrameDurationMs':None,'geometryAccepted':False,'visualAccepted':False,'accepted':False,
        'installedToClient':False,'providedClientMutated':False,'allMapArtComplete':False,'wholeGamePercentage':None,
        'staticSourceInventoryIsNotRuntimeReachability':True,'mobileAcceptanceComplete':False}
    save_json(output_base/'manifest.json',manifest,check)
    print('exported',len(items),'paths','nonempty',actual[2],'default eligible',manifest['defaultInstallResourceCount'],
          'manifest',ref(output_base/'manifest.json')['sha256'])
    return manifest


def independent_archive_sources(source):
    """Inert ZIP/index/zlib/struct/Pillow only, never call project codecs."""
    with ARCHIVE.open('rb') as stream:
        require(hashlib.file_digest(stream,'sha256').hexdigest()==ARCHIVE_SHA,'Independent original ZIP SHA differs')
    with zipfile.ZipFile(ARCHIVE) as archive:
        package=archive.read(PREFIX+'data/object.pkg');index=archive.read(PREFIX+'data/object.idx')
    require(sha(package)==source['sourcePackageSha256'] and sha(index)==source['sourceIndexSha256'],
            'Independent source package/index SHA differs')
    count_header=struct.unpack_from('<4I',index,0)
    require(count_header[2]==16 and count_header[3]==len(index)-16,'Independent index header differs')
    cursor=16;entries={}
    for ordinal in range(count_header[1]):
        start=cursor;length=struct.unpack_from('<H',index,cursor)[0];cursor+=2
        name=index[cursor:cursor+length].decode('gb18030');cursor+=length
        reserved,offset,raw_size,compressed_size=struct.unpack_from('<4I',index,cursor);cursor+=16
        require(0<length<=4096 and raw_size<=64*1024*1024 and compressed_size>0 and offset+compressed_size<=len(package),
                'Independent packed source index bounds differ')
        key=name.replace(chr(92),'/').casefold();require(key not in entries,'Independent duplicate package entry')
        entries[key]={'ordinal':ordinal,'indexOffset':start,'path':name,'reservedWord':reserved,'packageOffset':offset,
                      'rawByteLength':raw_size,'compressedByteLength':compressed_size}
    require(cursor==len(index),'Independent source index has trailing bytes')
    result={}
    for resource in source['resources']:
        entry=entries[resource['nativePath'].casefold()]
        require(entry==resource['sourcePackageEntry'],'Independent actual source index/contract entry differs')
        compressed=package[entry['packageOffset']:entry['packageOffset']+entry['compressedByteLength']]
        decoder=zlib.decompressobj();raw=decoder.decompress(compressed,entry['rawByteLength']+1)
        require(decoder.eof and not(decoder.unused_data or decoder.unconsumed_tail)
                and len(raw)==entry['rawByteLength'] and sha(raw)==resource['sourceSha256']
                and sha(compressed)==resource['compressedSha256'],'Independent packed source zlib/SHA differs')
        meta,pictures=parse_native_independently(raw)
        require(meta['declaredCanvas']==resource['metadata']['declaredCanvas']
                and len(meta['frames'])==resource['metadata']['frameCount'],'Independent source declarations differ')
        for before,frame,position in zip(resource['metadata']['frames'],meta['frames'],resource['positions'],strict=True):
            for key in frame:
                if key=='encodedPixelSha256':continue
                require(frame[key]==before[key],'Independent original native metadata differs: '+key)
            if frame['empty']:continue
            c=source['uniqueRgbaClasses'][position['classIndex']];picture=pictures[frame['index']]
            require(list(picture.size)==c['size'] and sha(picture.tobytes())==c['decodedRgbaSha256'],
                    'Independent full sourceRGBA/alias differs')
            with Image.open(ROOT/c['sourcePng']['file']) as png:
                require(png.mode=='RGBA' and png.size==picture.size and png.tobytes()==picture.tobytes(),
                        'Independent source decoded PNG differs')
        result[resource['nativePath']]=(raw,meta,pictures)
    return result


def independent_source_check(check=False):
    source=json.loads((HERE/'source-records.json').read_bytes());actual=independent_archive_sources(source)
    report={'schemaVersion':1,'checkedOn':'2026-11-29','sourceContract':ref(HERE/'source-contract.json'),
        'sourceRecords':ref(HERE/'source-records.json'),'sourceArchiveSha256':ARCHIVE_SHA,
        'actualPackedResources':len(actual),'declaredPositions':sum(len(r[1]['frames']) for r in actual.values()),
        'nonemptyPositions':sum(len(r[2]) for r in actual.values()),'completeIndependentRgbaClasses':498,
        'actualSourceAliasClassCount':len(source['aliasClasses']),'sourceParsedFromActualIndexAndZlibStreams':True,
        'directStructPillowFullRgbaDecode':True,'calledProjectCodecsForIndependentRead':False,
        'allSourceHeaderOffsetsOrdersAnd6EmptyMarkersVerified':True,
        'passed':True,'generatedArtworkCount':0,'nativeArtworkExportCount':0,
        'runtimeLoadVerified':False,'sourceTimingVerified':False,'geometryAccepted':False,
        'readOnlyOriginalSource':True,'originalProgramsExecuted':False}
    save_json(HERE/'source-independent-readback-20261129.json',report,check)
    print('independent source',len(actual),'paths615positions609nonempty498classes PASS')
    return report


def independent_readback(manifest_sha,check=False,ready_subset=False):
    output_base=HERE/'ready-subset-v1' if ready_subset else HERE
    require(manifest_sha and ref(output_base/'manifest.json')['sha256']==manifest_sha,'Pinned map manifest SHA differs')
    manifest=json.loads((output_base/'manifest.json').read_bytes());source=json.loads((HERE/'source-records.json').read_bytes())
    original=independent_archive_sources(source);gate=json.loads((HERE/'gate-report.json').read_bytes())
    require(manifest['gateReport']==ref(HERE/'gate-report.json'),'Pinned map raw-image gate differs')
    if ready_subset:
        require(manifest.get('readySubsetOnly') is True and manifest['convertedNativeResourceCount']==14
            and manifest['sourceFramePositions']==39 and manifest['independentRgbaClasses']==37
            and len(gate['blockers'])==44 and all(b['id']=='awaiting-real-builtin-returned-mother' for b in gate['blockers'])
            and all(not r['blockers'] for r in gate['reports'] if r.get('selectedForNativePage') and 'master' in r),
            'Independent ready subset has a failed actual image or changed exact scope')
    else:require(gate['passed'],'Pinned complete map raw-image gate differs')
    originals={r['nativePath']:r for r in source['resources']};class_output={};rows=[]
    for report in gate['reports']:
        if 'master' not in report:continue
        raw_path=ROOT/report['master']['file'];require(ref(raw_path)==report['master'],'Independent raw mother SHA differs')
        with Image.open(raw_path) as raw:
            restored=Image.new('RGBA',raw.size)
            for cell in report['cells']:
                crop=ROOT/cell['crop']['file'];require(ref(crop)==cell['crop'],'Independent whole ownership crop SHA differs')
                with Image.open(crop) as rgba:
                    rect=cell['masterRectangleLTRB']
                    require(rgba.mode=='RGBA' and rgba.size==(rect[2]-rect[0],rect[3]-rect[1]),'Independent ownership crop extent differs')
                    restored.paste(rgba,(rect[0],rect[1]))
                    if report.get('selectedForNativePage') and cell.get('selectedForNative'):
                        import math
                        a=rgba.getchannel('A');r=cell['registeredFrameRectangle']
                        crop_box=[math.ceil(r[0]-rect[0]),math.ceil(r[1]-rect[1]),
                                  math.floor(r[2]-rect[0]),math.floor(r[3]-rect[1])]
                        full=a.histogram();inside=a.crop(tuple(crop_box)).histogram()
                        require(sum(full[8:])-sum(inside[8:])==0,
                                'Independent selected actual ownership has Alpha8 outside fixed source window')
                        require(a.histogram()[0]>0,'Independent selected object has no true Alpha0 exterior')
                        for strip in edge_bands((0,0,rgba.width,rgba.height),3):
                            require(sum(a.crop(strip).histogram()[8:])==0,
                                    'Independent selected object crosses its complete ownership boundary')
            require(restored.tobytes()==raw.tobytes() and sha(raw.tobytes())==report['completeMotherRgbaSha256'],
                    'Independent complete motherRGBA/unused restoration failed')
    for item in manifest['items']:
        before_bytes,before,before_images=original[item['nativePath']]
        path=ROOT/item['file'];data=path.read_bytes();require(ref(path)=={k:item[k] for k in ('file','sha256')},'Independent map disk file SHA differs')
        after,images=parse_native_independently(data)
        require(before['headerWords']==after['headerWords'] and len(before['frames'])==len(after['frames'])==len(item['frames']),
                'Independent native declared header/frame order changed')
        nonpixel_compare(before_bytes,data,before['frames'])
        for first,actual,stored in zip(before['frames'],after['frames'],item['frames'],strict=True):
            require({k:v for k,v in first.items() if k!='encodedPixelSha256'}==
                    {k:v for k,v in actual.items() if k!='encodedPixelSha256'},'Independent frame metadata/nonpixel bytes changed')
            index=actual['index'];require(stored['index']==index and stored['empty']==actual['empty'],'Independent stored frame order differs')
            if actual['empty']:
                require(stored.get('originalStructuralEmptyBytesPreserved') is True,'Structural empty frame was invented/omitted');continue
            image=images[index];png=ROOT/stored['file'];require(ref(png)=={k:stored[k] for k in ('file','sha256')},'Independent decoded PNG SHA differs')
            with Image.open(png) as actual_png:
                require(actual_png.mode=='RGBA' and actual_png.size==image.size and actual_png.tobytes()==image.tobytes(),
                        'Independent DIMG/decoded PNG fullRGBA differs')
            require(sha(image.tobytes())==stored['decodedRgbaSha256'],'Independent decoded payload RGBA SHA differs')
            if stored['sourceRgbaClassIndex'] in (82,83,84,91,92,93):
                holes=enclosed_actual_alpha0_holes(image)
                require(holes and holes[0]>=9,'Independent native line-seal interior is opaque or only a tiny hole')
            registration=stored['registeredOwnFrame'];raw_path=ROOT/registration['completeOwnershipCrop']['file']
            guard_path=ROOT/registration['addedAlpha0Guard']['file']
            require(ref(raw_path)==registration['completeOwnershipCrop'] and ref(guard_path)==registration['addedAlpha0Guard'],
                    'Independent raw/guard PNG SHA differs')
            with Image.open(raw_path) as raw,Image.open(guard_path) as guard:
                require(guard.size==(raw.width+48,raw.height+48) and guard.mode==raw.mode=='RGBA'
                        and guard.crop((24,24,24+raw.width,24+raw.height)).tobytes()==raw.tobytes(),
                        'Independent guard does not preserve complete original cellRGBA')
                for strip in edge_bands((0,0,guard.width,guard.height),24):
                    require(guard.getchannel('A').crop(strip).getextrema()==(0,0),'Independent actualAlpha0 guard differs')
                replay=guard.convert('RGBa').transform(image.size,Image.Transform.AFFINE,
                    tuple(registration['nativeToGuardedOwnershipAffine']),Image.Resampling.BICUBIC).convert('RGBA')
                require(independent_quantized_rgba(replay).tobytes()==image.tobytes(),
                        'Independent registered complete-frame sampling/quantized payload differs')
            require(registration['visibleAlpha8OutsideNativeWindow']==0,'Independent registration reports visible clipping')
            source_class=originals[item['nativePath']]['positions'][index]['classIndex']
            require(source_class==stored['sourceRgbaClassIndex'],'Independent source class/frame alias binding differs')
            value=(image.size,sha(image.tobytes()));previous=class_output.setdefault(source_class,value)
            require(previous==value,'Exact full sourceRGBA alias did not preserve identical own nativeRGBA')
        rows.append({'nativePath':item['nativePath'],'file':item['file'],'sha256':item['sha256'],
            'declaredPositions':len(after['frames']),'nonemptyPositions':len(images),
            'fullHeaderOffsetsOrdersAndEmptyMarkersPreserved':True,'allNonpixelBytesIdentical':True})
    require(len(class_output)==(37 if ready_subset else 498),'Independent selected class count differs')
    collisions={}
    for index,value in class_output.items():collisions.setdefault(str(value),[]).append(index)
    duplicate=[v for v in collisions.values() if len(v)>1]
    require(not duplicate,'Distinct complete sourceRGBA phases collapsed to identical own native frames: '+str(duplicate))
    report={'schemaVersion':1,'checkedOn':'2026-11-30' if ready_subset else '2026-11-29','manifest':ref(output_base/'manifest.json'),
        'sourceContract':ref(HERE/'source-contract.json'),'converter':ref(Path(__file__)),
        'actualNativeResources':len(rows),'declaredPositions':sum(r['declaredPositions'] for r in rows),
        'decodedNonemptyPositions':sum(r['nonemptyPositions'] for r in rows),
        'structuralEmptyPositions':sum(r['declaredPositions']-r['nonemptyPositions'] for r in rows),
        'independentOwnNativeRgbaClasses':len(class_output),'independentOwnNativeUniqueRgba':len(collisions),
        'sourceAliasClasses':manifest['sourceAliasClassCount'],'allActualMotherFullRgbaAndUnusedCellsRestored':True,
        'allOriginalNativeNonpixelBytesPreserved':True,'actualAlpha0GuardBandsPerIndependentClass':4,
        'visibleAlpha8WindowClipping':0,'independentReadCalledProjectCodecs':False,
        'lowAlpha1To7OutsideWindowsRawRetained':sum(stored['registeredOwnFrame']['lowAlpha1To7OutsideNativeWindow']
            for item in manifest['items'] for stored in item['frames'] if not stored['empty']),
        'resources':rows,'passed':True,'nativeRuntimeVerified':False,'sourceTimingVerified':False,
        'visualAccepted':False,'geometryAccepted':False,'allMapArtComplete':False,'providedClientMutated':False}
    filename='native-independent-readback-20261130.json' if ready_subset else 'native-independent-readback-20261129.json'
    save_json(output_base/filename,report,check)
    print('independent native readback',len(rows),'paths',report['declaredPositions'],'positions',len(class_output),'unique PASS')
    return report


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',action='store_true')
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--references',action='store_true')
    parser.add_argument('--jobs',action='store_true')
    parser.add_argument('--prepare-ownership',action='store_true')
    parser.add_argument('--gate',action='store_true')
    parser.add_argument('--export',action='store_true')
    parser.add_argument('--export-ready-subset',action='store_true')
    parser.add_argument('--independent-source',action='store_true')
    parser.add_argument('--independent-check',action='store_true')
    parser.add_argument('--independent-ready-subset',action='store_true')
    parser.add_argument('--manifest-sha256')
    parser.add_argument('--self-check',action='store_true')
    parser.add_argument('--split-admission-selfcheck',action='store_true')
    parser.add_argument('--reference-audit',action='store_true')
    parser.add_argument('--reference-ready-subset-audit',action='store_true')
    parser.add_argument('--document',action='store_true')
    parser.add_argument('--record-readonly-replay',action='store_true')
    args=parser.parse_args()
    if args.source:
        sources(args.check)
    elif args.references:
        reference_materials(json.loads((HERE/'source-records.json').read_bytes()),args.check)
    elif args.jobs:
        image_jobs(json.loads((HERE/'source-records.json').read_bytes()),args.check)
    elif args.prepare_ownership:
        prepare_ownership(args.check)
    elif args.gate:
        gate_masters(args.check)
    elif args.independent_source:
        independent_source_check(args.check)
    elif args.independent_check:
        independent_readback(args.manifest_sha256,args.check)
    elif args.independent_ready_subset:
        independent_readback(args.manifest_sha256,args.check,True)
    elif args.self_check:
        structural_selfcheck(args.check)
    elif args.split_admission_selfcheck:
        split_admission_selfcheck(args.check)
    elif args.reference_audit:
        audit_reference_bytes(args.check)
    elif args.reference_ready_subset_audit:
        audit_reference_bytes(args.check,True)
    elif args.document:
        document_native(json.loads((HERE/'manifest.json').read_bytes()),args.check)
    elif args.record_readonly_replay:
        readonly_replay(True)
    elif args.export:
        export_native(json.loads((HERE/'source-records.json').read_bytes()),args.check)
    elif args.export_ready_subset:
        export_native(json.loads((HERE/'source-records.json').read_bytes()),args.check,True)
    elif args.check:
        readonly_replay()
    else:
        parser.error('Choose --source, --references, --jobs, --prepare-ownership, --gate, --export, --independent-source, --independent-check or --check')


if __name__=='__main__':
    main()
