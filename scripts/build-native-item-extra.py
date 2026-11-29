"""Prepare remaining item inventory stills from inert fixed ZIP data.

The source client and PYC are never executed. Root alone generates images and
installs graphics. This converter writes only its isolated batch and two docs.
"""
import argparse
from collections import Counter, defaultdict
import copy
from datetime import date
import hashlib
from importlib import util
import io
import json
from pathlib import Path
import re
import struct
import zipfile
from PIL import Image, ImageDraw, __version__ as PILLOW_VERSION
ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / 'assets/native-client-ui/item-extra-v1'
DOC = ROOT / 'docs/NATIVE_ITEM_EXTRA_20261129.json'
ARCHIVE = ROOT / '.artifacts/reference-inputs/QQTang-Local-v1.3.4.zip'
ARCHIVE_SHA = 'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7'
PREFIX = 'QQTang-Local/runtime/client-patched/'
EXCLUDED = (99, 473, 477, 20020, 20027, 20028, 20030, 20032, 20033, 20034, 20035, 20036, 20037, 20038, 20039, 20040, 20042, 20043, 20044, 20045, 20047, 20048, 20050, 20058, 20059, 20060, 20061, 20062, 20063, 20064, 20100, 20101)
TOTAL = 194
CLASS_TOTAL = 71
PAGE_COUNT = 3
# Fill only after actually opening the corresponding decoded contact page.
DESIGNS = {}
VIEWED_PAGES = ()
SOURCE_OBSERVATIONS = {}


def own_module(name, relative):
    spec = util.spec_from_file_location(name, ROOT / relative)
    result = util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result

base = own_module('item_frozen_fpack_primitives', 'scripts/build-native-fpack-extra.py')
codec, catalog, fit_base, shared = base.codec, base.catalog, base.fit_base, base.shared
require, sha = base.require, base.sha

def ref(path):
    path = path.resolve(strict=True)
    require(path.is_relative_to(ROOT), 'Item reference escaped repository')
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': sha(path.read_bytes())}

def save(path, data, check=False, immutable=False):
    resolved = path.resolve()
    require(resolved.is_relative_to(HERE.resolve()) or resolved in (DOC.resolve(), DOC.with_suffix('.md').resolve()),
            'Item output escaped isolated batch')
    for parent in (path, *path.parents):
        if parent == ROOT:
            break
        require(not parent.exists() or not (parent.is_symlink() or getattr(parent, 'is_junction', lambda: False)()),
                'Item output traverses link')
    if check or (immutable and path.exists()):
        require(path.read_bytes() == data, 'Read-only/immutable item replay differs: ' + path.name)
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)

def save_json(path, value, check=False, immutable=False):
    save(path, (json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + '\n').encode('utf-8'),
         check, immutable)

def save_png(path, picture, check=False):
    stream = io.BytesIO()
    picture.save(stream, format='PNG', optimize=True)
    save(path, stream.getvalue(), check)
    with Image.open(path) as actual:
        require((actual.mode, actual.size, actual.tobytes()) == (picture.mode, picture.size, picture.tobytes()),
                'Item PNG pixel/mode/extent replay differs')

def paint_evidence(seed):
    """Verify paint lineage without treating old exclusion stock as new art.

    Source contracts/records are hashed here and replayed independently by
    sources(). Their older inventory exclusions are source-planning evidence,
    not the generated paint lineage of this batch.
    """
    verified, expanded = {}, set()
    planning_records = {HERE / 'source-records.json', HERE / 'source-contract.json'}
    def add(name, expected=None):
        path = Path(name)
        if not path.is_absolute():
            path = ROOT / path
        path = path.resolve()
        if not path.is_relative_to(ROOT):
            return
        record = ref(path)
        require(expected is None or record['sha256'] == expected, 'Item paint evidence SHA differs: ' + record['file'])
        require(verified.setdefault(record['file'], record) == record, 'Conflicting item paint evidence identity')
        if record['file'] in expanded:
            return
        expanded.add(record['file'])
        if path in planning_records:
            return
        if path.suffix == '.json':
            visit(json.loads(path.read_bytes()))
        elif path.suffix.lower() == '.png':
            for suffix in ('.source.json', '.provenance.json', '.generation.json'):
                sidecar = Path(str(path) + suffix)
                if sidecar.is_file():
                    add(sidecar)
    def visit(value):
        if isinstance(value, dict):
            if isinstance(value.get('file'), str):
                add(value['file'], value.get('sha256'))
            for key, child in value.items():
                if key in ('file', 'sha256'):
                    continue
                if isinstance(child, str) and key in ('generationRecord', 'provenance', 'sourceRecord',
                        'sourceProvenanceRecord', 'editedFrom', 'editedFromGenerationRecord'):
                    add(child)
                else:
                    visit(child)
        elif isinstance(value, list):
            for child in value:
                visit(child)
    visit(seed)
    return [verified[key] for key in sorted(verified)]


def catalog_evidence(archive):
    output, coverage = defaultdict(list), []
    for name in catalog.MODULES:
        for extension in ('pyc', 'py'):
            member = PREFIX + f'object/{name}.{extension}'
            raw = archive.read(member)
            if extension == 'pyc':
                tree, _, analysis = catalog.source_analysis(name, raw)
                stores, _ = catalog.literal_tables(tree)
                version = 163
            else:
                stores, analysis = catalog.analyze_source(name, raw)
                version = 848
            table = next(s['node'] for s in stores if s['name'] == catalog.MODULES[name]['table'])
            numbers = set()
            for row_index, (key, row) in enumerate(table['pairs']):
                values = [v['value'] for v in row['children']]
                if values[0] != b'item':
                    continue
                require(type(values[1]) is int and type(values[2]) is bytes and type(values[3]) is bytes,
                        'Catalog item schema differs')
                numbers.add(values[1])
                output[values[1]].append({'catalogId': key['value'], 'table': analysis['table'], 'rowIndex': row_index,
                    'name': values[2].decode('gbk'), 'description': values[3].decode('gbk'),
                    'sourceArchiveMember': member, 'sourceSha256': sha(raw), 'literalVersion': version,
                    'resourceCategoryField0': 'item', 'resourceNumberField1': values[1],
                    'mapping': 'Explicit category+resource number tuple; not item-ID filename inference'})
            coverage.append({'sourceArchiveMember': member, 'sourceSha256': sha(raw), 'literalVersion': version,
                'table': analysis['table'], 'allCategoryResourceNumbers': sorted(numbers),
                'sourceCodeExecuted': False})
    return output, coverage

def source_contact(classes, path, check=False, columns=6):
    width, height = 234, 234
    sheet = Image.new('RGB', (width * columns, height * ((len(classes) + columns - 1) // columns)), '#eee8dc')
    draw = ImageDraw.Draw(sheet)
    members = []
    for ordinal, record in enumerate(classes):
        left, top = ordinal % columns * width, ordinal // columns * height
        picture = Image.open(ROOT / record['sourcePng']['file']).convert('RGBA')
        scale = min(4, 200 / picture.width, 156 / picture.height)
        picture = picture.resize((max(1, round(picture.width * scale)), max(1, round(picture.height * scale))),
                                 Image.Resampling.NEAREST)
        sheet.paste(picture, (left + (width - picture.width) // 2, top + 30 + (156 - picture.height) // 2), picture)
        first = record['positions'][0]
        draw.text((left + 5, top + 5), f'C{record["classIndex"]:03} item{first["resourceNumber"]} f{first["frameIndex"]}', fill='#244c41')
        draw.text((left + 5, top + 194), f'size={record["size"]} off={first["frameOffset"]}', fill='#244c41')
        draw.text((left + 5, top + 212), f'alpha={record["alphaExtrema"]} aliases={len(record["positions"])}', fill='#244c41')
        members.append({'classIndex': record['classIndex'], 'resourceNumber': first['resourceNumber'],
                        'nativePath': first['nativePath'], 'sourcePng': record['sourcePng'],
                        'absolutePath': str((ROOT / record['sourcePng']['file']).resolve())})
    save_png(path, sheet, check)
    save_json(Path(str(path) + '.source.json'), {'schemaVersion': 1, **ref(path), 'members': members,
              'purpose': 'Original inventory subject function/type/count/direction only; no source pixels or Alpha reused',
              'notWorldAttachmentReference': True, 'sourceCodeExecuted': False}, check)
    return ref(path)

def sources(check=False):
    with ARCHIVE.open('rb') as stream:
        require(hashlib.file_digest(stream, 'sha256').hexdigest() == ARCHIVE_SHA, 'Pinned ZIP changed')
    existing, excluded = set(), []
    for folder in ('inventory-v1', 'inventory-phases-v1'):
        path = ROOT / f'assets/native-client-ui/{folder}/manifest.json'
        for item in json.loads(path.read_bytes())['items']:
            if '/item/' in item['nativePath']:
                existing.add(item['nativePath'])
                excluded.append({'nativePath': item['nativePath'], 'itemId': item['itemId'], 'manifest': ref(path)})
    require(existing == {f'res/uiRes/icon/item/item{i}.img' for i in EXCLUDED}, 'Existing item exclusions changed')
    resources, classes, by_rgba = [], [], {}
    with zipfile.ZipFile(ARCHIVE) as archive:
        index = archive.read(PREFIX + 'data/object.idx')
        package_size = archive.getinfo(PREFIX + 'data/object.pkg').file_size
        packed = [r['path'].replace(chr(92), '/').casefold() for r in codec.reader.parse_index(index, package_size)['entries']]
        require(not any(p.startswith('res/uires/icon/item/') for p in packed), 'Unexpected item package mirrors')
        semantics, coverage = catalog_evidence(archive)
        entries = []
        for member in archive.namelist():
            match = re.fullmatch(re.escape(PREFIX) + r'res/uiRes/icon/item/item([0-9]+)\.img', member, flags=re.IGNORECASE)
            if match:
                entries.append((int(match.group(1)), member))
        require(len(entries) == len({n for n, _ in entries}) == 226, 'Fixed source item census changed')
        for number, member in sorted(entries):
            native = member[len(PREFIX):]
            if native in existing:
                continue
            original = archive.read(member)
            metadata, _ = codec.reader.inspect_dimg(original, metadata_only=True)
            require(metadata['strictDeclaredStructureAccepted'] and metadata['frameCount'] == 1
                    and not metadata['trailingByteLength'], 'Unsupported item DIMG source')
            positions = []
            for frame in metadata['frames']:
                position = {'nativePath': native, 'resourceNumber': number, 'frameIndex': frame['index'],
                            'empty': frame['empty'], 'frameOffset': frame.get('frameOffset'), 'classIndex': None}
                if not frame['empty']:
                    picture = codec.decode_native_frame(original, frame)
                    key = (picture.size, sha(picture.tobytes()))
                    if key not in by_rgba:
                        class_index = len(classes)
                        by_rgba[key] = class_index
                        png = HERE / 'source-decoded' / f'class-{class_index:03}.png'
                        save_png(png, picture, check)
                        save_json(Path(str(png) + '.source.json'), {'schemaVersion': 1, **ref(png),
                            'referenceOnly': True, 'notRuntimeArt': True, 'sourceArchiveSha256': ARCHIVE_SHA,
                            'sourceArchiveMember': member, 'sourceContainerSha256': sha(original), 'nativePath': native,
                            'sourceFrame': frame, 'decodedRgbaSha256': key[1], 'sourceCodeExecuted': False,
                            'operation': 'Exact native complete RGBA decode; no Alpha masking or original art reuse'}, check)
                        classes.append({'classIndex': class_index, 'size': list(picture.size), 'decodedRgbaSha256': key[1],
                            'sourcePng': ref(png), 'positions': [], 'alphaExtrema': list(picture.getchannel('A').getextrema()),
                            'sourceFullyOpaque': picture.getchannel('A').getextrema() == (255, 255)})
                    position['classIndex'] = by_rgba[key]
                    classes[position['classIndex']]['positions'].append(position.copy())
                positions.append(position)
            evidence = semantics.get(number, [])
            resources.append({'nativePath': native, 'resourceNumber': number, 'sourceArchiveMember': member,
                'sourceLoose': True, 'sourcePacked': False, 'sourceSha256': sha(original), 'sourceBytes': len(original),
                'metadata': metadata, 'positions': positions, 'catalogSemanticEvidence': evidence,
                'scope': 'Uncatalogued inventory item still; no numeric-ID function or world binding inferred'})
    # A cross-exclusion alias is evidence only, verified from complete source bytes.
    with zipfile.ZipFile(ARCHIVE) as archive:
        old = archive.read(PREFIX+'res/uiRes/icon/item/item99.img')
        old_meta, _ = codec.reader.inspect_dimg(old, metadata_only=True)
        old_picture = codec.decode_native_frame(old, old_meta['frames'][0])
        for number in (30098, 30099):
            resource = next(r for r in resources if r['resourceNumber'] == number)
            pic = Image.open(ROOT/classes[resource['positions'][0]['classIndex']]['sourcePng']['file'])
            require(pic.mode == old_picture.mode and pic.size == old_picture.size
                    and pic.tobytes() == old_picture.tobytes(), 'Cross-excluded original alias differs')
    require(len(resources) == TOTAL and len(classes) == CLASS_TOTAL
            and all(len(r['positions']) == 1 and not r['positions'][0]['empty'] for r in resources),
            'Remaining194 resources/71 complete-RGBA classes changed')
    numbers = {r['resourceNumber'] for r in resources}
    for record in coverage:
        record['remainingResourceNumbersCovered'] = sorted(numbers & set(record['allCategoryResourceNumbers']))
        record['remainingResourceCoverageCount'] = len(record['remainingResourceNumbersCovered'])
    contacts = [source_contact(classes[start:start + 24], HERE / f'source-contact-{start // 24 + 1:02}.png', check,
                               6) for start in range(0, CLASS_TOTAL, 24)]
    frozen_exclusions = json.loads((HERE/'excluded-existing-bundle-20261129.json').read_bytes())
    require(len(frozen_exclusions['items']) == 32 and {r['nativePath'] for r in frozen_exclusions['items']} == existing, 'Frozen current-bundle exclusions differ')
    source = {'schemaVersion': 1, 'id': 'native-item-extra-v1', 'sourceArchive': ref(ARCHIVE),
        'frozenBundleExclusionEvidence':ref(HERE/'excluded-existing-bundle-20261129.json'),
        'excludedExisting32': excluded, 'sourceResourceCount': TOTAL, 'declaredFramePositions': TOTAL,
        'decodedNonemptyPositions': TOTAL, 'independentRgbaClasses': CLASS_TOTAL,
        'resources': resources, 'uniqueRgbaClasses': classes, 'sourceContacts': contacts, 'catalogVersionCoverage': coverage,
        'sourcePackageIndexAudit': {'sourceArchiveMember': PREFIX + 'data/object.idx', 'sourceIndexSha256': sha(index),
            'sourcePackageByteLength': package_size, 'familyPackedPathCount': 0, 'actualIndexParsed': True},
        'sourceGeometryDistribution': {'pixelModes': dict(Counter(str(r['metadata']['frames'][0]['pixelMode']) for r in resources)),
            'versions':dict(Counter(str(r['metadata']['version']) for r in resources)),
            'declaredCanvases':dict(Counter(str(r['metadata']['declaredCanvas']) for r in resources)),
            'frameSizes':dict(Counter(str([r['metadata']['frames'][0]['width'],r['metadata']['frames'][0]['height']]) for r in resources)),
            'frameOffsets':dict(Counter(str(r['metadata']['frames'][0]['frameOffset']) for r in resources)),
            'trailingByteLengths':dict(Counter(str(r['metadata']['trailingByteLength']) for r in resources)),
            'fullyOpaqueUniqueClasses': sum(c['sourceFullyOpaque'] for c in classes), 'fullyOpaquePositions': sum(c['sourceFullyOpaque'] * len(c['positions']) for c in classes)},
        'sourceAliasClasses': [c for c in classes if len(c['positions']) > 1],
        'aliasPolicy': 'Only exact size+complete RGBA alias; original offsets remain per position; semantic evidence retained per source',
        'excludedCrossAliasEvidence':[{'remainingResourceNumbers':[30098,30099],'excludedInstalledResourceNumber':99,
            'evidence':'Exact source size and whole RGBA match; not a reuse authorization or visual acceptance',
            'ownImageReuseSelected':False}],
        'sourceAlphaUsedToMaskOwnArt': False, 'sourcePixelsReused': False, 'originalProgramsExecuted': False,
        'nativeRuntimeVerified': False, 'visualAccepted': False, 'worldArtOrAttachmentCompleted': False,
        'sourceTimingVerified': False, 'sourceFrameDurationMs': None, 'pillowVersion': PILLOW_VERSION}
    save_json(HERE / 'source-records.json', source, check)
    save_json(HERE / 'source-contract.json', {'schemaVersion': 1, 'id': source['id'],
        'sourceArchiveSha256': ARCHIVE_SHA, 'sourceRecords': ref(HERE / 'source-records.json'),
        'items': resources, 'catalogVersionCoverage': coverage, 'sourceTimingVerified': False,
        'nativeRuntimeVerified': False, 'providedClientMutated': False}, check)
    return source


def designs():
    path = HERE / 'designs-observed.json'
    if not path.exists():
        return {}, []
    value = json.loads(path.read_bytes())
    descriptions = {int(k): v for k, v in value['designs'].items()}
    pages = value['actuallyViewedSourcePages']
    for extra in sorted(HERE.glob('designs-observed-page-*.json')):
        part = json.loads(extra.read_bytes())
        for key, text in part['designs'].items():
            require(int(key) not in descriptions, 'Duplicate actual observed item design')
            descriptions[int(key)] = text
        pages += part['actuallyViewedSourcePages']
    pages = sorted(set(pages))
    require(all(1 <= n <= PAGE_COUNT for n in pages), 'Invalid observed item page')
    require(all(index // 24 + 1 in pages and isinstance(text, str) and text for index, text in descriptions.items()),
            'Each item design requires its actually opened source page')
    return descriptions, pages


def image_jobs(source, check=False, documentation=True):
    descriptions, viewed = designs()
    by_number = {r['resourceNumber']:r for r in source['resources']}
    styles=[HERE/'style-reference-mail.png',HERE/'style-reference-team.png',HERE/'style-reference-tooltip-paper.png']
    purposes=['当前用户邮件UI：玉绿/象牙白/暖金配色、细腻金玉小物材质；不复制文字/整页框架',
        '当前用户组队UI：圆润Q版比例、细描边与小尺寸明暗完成度；不复制头像/面板',
        '仅指定卡片/卷轴使用象牙纸纤维、细金边；其他物件不能加纸底、卡框或统一面板']
    ready,pending=[],[]
    for page,start in enumerate(range(0,CLASS_TOTAL,24),1):
        classes=source['uniqueRgbaClasses'][start:start+24]
        missing=[c['classIndex'] for c in classes if c['classIndex'] not in descriptions]
        if missing:
            pending.append({'jobId':f'item-{page:02}','sourceClassesAwaitingActualViewAndDesign':missing})
            continue
        require(page in viewed,'Item source contact was not actually opened')
        columns,rows=6,4
        cells,clauses=[],[]
        for slot,c in enumerate(classes):
            index=c['classIndex'];pos=c['positions'][0];number=pos['resourceNumber']
            aliases=[by_number[x['resourceNumber']] for x in c['positions']]
            evidence=[e for x in aliases for e in x['catalogSemanticEvidence']]
            cells.append({'cellIndex':slot,'row':slot//columns,'column':slot%columns,'classIndex':index,
                'resourceNumber':number,'nativePath':pos['nativePath'],'sourceFrameIndex':0,
                'observedOwnDesign':descriptions[index],'sourceFullyOpaque':c['sourceFullyOpaque'],
                'catalogEvidence':evidence,'originalFunctionVerified':bool(evidence),
                'sourceNativeAliases':[{'nativePath':x['nativePath'],'resourceNumber':x['resourceNumber'],
                    'sourceSha256':x['sourceSha256'],'declaredCanvas':x['metadata']['declaredCanvas'],
                    'frameOffset':x['positions'][0]['frameOffset']} for x in aliases]})
            clauses.append(f'第{slot+1}格（第{slot//columns+1}行第{slot%columns+1}列，item{number}，class{index}）：{descriptions[index]}')
        empty=list(range(len(cells),24))
        blank=('最后第24格必须全透明，不画第24个物件。' if empty else '')
        prompt=(f'为原创游戏“灵葫大作战”绘制道家Q版物品库存透明图集，横向3:2，精确6列×4行，行优先；本页{len(cells)}件完整独立物品。'+blank+
            '前三张为实际风格输入：邮件图的玉绿象牙白暖金与朱砂点缀、金玉木绢质感；组队图的圆润Q版、清爽细描边和小物精度；纸质参考仅给明确指定的卡片/卷轴用。'
            '第四张是本页实际原客户端源接触表，只核对各格物件类型、方向、数量、组件与角标；必须全部重画成原创道家Q物件，不能照抄源像素/Alpha、旧IP人物/头像、塑料蓝边、原文字/字母/商标。'
            '每格按下文独立设计；不能把一件万能葫芦、药瓶、风景、纸卡改色复用。源真别名只在导出时映射，不在图集中再重复画。'
            '卡片、卷纸保留自己的完整实心纸面；工具、奖章、布囊、瓶子、食材、珠晶本体外侧必须真透明，不得给它们加纸底或整个方框。叉/扳手开口、提角空隙与绳间空处也是真透明。'
            '青玉小圆章/暖金圆章按各格指定数量和右上位置放置，圆章用抽象水旋或云印，不写P或其他字母；圆章与主体都完整归属同一格。'
            '每件完整轮廓占本格宽高约50%到55%；四边至少40像素实际Alpha0，邻格至少48像素连续透明走廊；细绳、叉尖、旗带、角标与小火苗全部留在本格，不跨格、不截断。'
            '高分辨率细腻手绘清楚材质和柔和体积，便于缩至约21到56像素原生小图读轮廓；不是像素格、3D渲染或写实照片。'
            '整张物件外侧是真RGBA透明，禁止白底/黑底/纸底/棋盘/雾幕/地面影盘、格线、格号、文字、标签、水印、额外展示手或面板。\n'+'\n'.join(clauses))
        references=[*styles,HERE/f'source-contact-{page:02}.png']
        details=[]
        for image,purpose in zip(references,[*purposes,'本页原物件形状/数量/方向/组件与角标；拼图所有原图逐张列在sourceReferenceCompositeMembers'],strict=True):
            detail={**ref(image),'absolutePath':str(image.resolve()),'purpose':purpose}
            sidecar=Path(str(image)+'.source.json')
            if sidecar.exists():detail.update({'sourceRecord':ref(sidecar),'originRecord':json.loads(sidecar.read_bytes())})
            details.append(detail)
        job_id=f'item-{page:02}'
        job={'schemaVersion':1,'id':job_id,'grid':{'columns':columns,'rows':rows,'order':'row-major'},
            'subjectCount':len(cells),'emptyCellIndices':empty,'cells':cells,
            'motherFile':f'assets/native-client-ui/item-extra-v1/mother-{job_id}-v1.png',
            'sourceRecords':ref(HERE/'source-records.json'),'sourceContract':ref(HERE/'source-contract.json'),
            'observedDesigns':ref(HERE/'designs-observed.json'),'references':details,
            'sourceReferenceCompositeMembers':json.loads(Path(str(references[-1])+'.source.json').read_bytes())['members'],
            'sourceContactActuallyViewedOn':'2026-11-29','sameCategoryAcceptedReferenceFound':False,
            'sameCategoryReferenceStatus':'Only eight specific basket/ring/桂灯童 frames have prior user visual approval; none proves this item category accepted; no unrelated accepted art attached.',
            'input':{'prompt':prompt,'referenced_image_paths':[str(q.resolve()) for q in references],'transparent_background':True},
            'generationPerformed':False,'requestedRawMarginPixels':40,'visibleThreshold':8,
            'raw24pxOr48pxShortfallMustRemainWarning':True,'completeOwnershipCellsOnly':True,
            'packagingMayAddTransparentPaddingOnly':True,'sourceAlphaUsedToMaskOwnArt':False,
            'notWorldAnimationOrAttachment':True}
        save_json(HERE/f'imagegen-job-{job_id}.json',job,check,immutable=True)
        save(HERE/f'prompt-{job_id}-v1.txt',(prompt+'\n').encode('utf8'),check,immutable=True)
        ready.append(job)
    plan={'schemaVersion':1,'id':source['id'],'sourceRecords':ref(HERE/'source-records.json'),
        'resourceCount':TOTAL,'positions':TOTAL,'independentRgbaClasses':CLASS_TOTAL,
        'preparedJobCount':len(ready),'expectedTotalJobs':PAGE_COUNT,'jobs':ready,'pendingJobs':pending,
        'sourceContactsActuallyViewedPages':viewed,'route':'Root builtin image_gen only; request preparation is not generation evidence',
        'nativeRuntimeVerified':False,'visualAccepted':False,'worldArtOrAttachmentCompleted':False}
    save_json(HERE/'imagegen-jobs.json',plan,check)
    planned_references(source,plan,check)
    if documentation:document(source,plan,check=check)
    return plan


def planned_references(source, plan, check=False):
    mappings={c['classIndex']:(job,c) for job in plan['jobs'] for c in job['cells']}
    natives=[]
    for original in source['resources']:
        index=original['positions'][0]['classIndex']
        if index not in mappings:continue
        job,cell=mappings[index]
        natives.append({'resourceNumber':original['resourceNumber'],'nativePath':original['nativePath'],
            'plannedNativeAbsolutePath':str((HERE/'patch'/original['nativePath']).resolve()),
            'plannedDecodedAbsolutePath':str((HERE/'decoded'/f'item{original["resourceNumber"]}-00.png').resolve()),
            'plannedMotherAbsolutePath':str((ROOT/job['motherFile']).resolve()),
            'classIndex':index,'cellIndex':cell['cellIndex'],'referenceJobId':job['id'],
            'actualImageInputsPlanned':job['references'],'observedOwnDesign':cell['observedOwnDesign'],
            'sourceDeclaredCanvas':original['metadata']['declaredCanvas'],
            'sourceFrame':original['metadata']['frames'][0],
            'sameSourceAliasNativePaths':[x['nativePath'] for x in cell['sourceNativeAliases']],
            'generationPerformed':False,'nativeCandidateExported':False})
    value={'schemaVersion':1,'preparedOn':'2026-11-29','sourceContract':ref(HERE/'source-contract.json'),
        'imagegenJobs':ref(HERE/'imagegen-jobs.json'),'nativeImages':natives,
        'motherImages':[{'plannedImageAbsolutePath':str((ROOT/j['motherFile']).resolve()),'jobId':j['id'],
            'request':ref(HERE/f'imagegen-job-{j["id"]}.json'),'actualImageInputsPlanned':j['references'],
            'subjectCount':j['subjectCount'],'emptyCellIndices':j['emptyCellIndices'],'generationPerformed':False} for j in plan['jobs']],
        'referenceComposites':[{'absolutePath':str((HERE/f'source-contact-{n:02}.png').resolve()),
            **ref(HERE/f'source-contact-{n:02}.png'),'members':json.loads((HERE/f'source-contact-{n:02}.png.source.json').read_bytes())['members']} for n in range(1,PAGE_COUNT+1)],
        'generationEvidence':'Preparation only. Actual submission, tool return and generated mother sidecar are still required.',
        'sameCategoryAcceptanceInferred':False,'visualAccepted':False,'nativeRuntimeVerified':False}
    save_json(HERE/'reference-inputs-planned.json',value,check)


def document(source, plan, manifest=None, check=False):
    exported=manifest['convertedNativeResourceCount'] if manifest else 0
    value={'schemaVersion':1,'id':source['id'],'preparedOn':'2026-11-29',
        'sourceRecords':ref(HERE/'source-records.json'),'sourceContract':ref(HERE/'source-contract.json'),
        'perImagePlannedReferences':ref(HERE/'reference-inputs-planned.json'),
        'sourceResources':TOTAL,'sourcePositions':TOTAL,'uniqueSourceRgbaClasses':CLASS_TOTAL,
        'sourceContactsActuallyViewedPages':plan['sourceContactsActuallyViewedPages'],
        'preparedJobs':plan['preparedJobCount'],'expectedJobs':PAGE_COUNT,'nativeCandidatesExported':exported,
        'originalProgramsExecuted':False,'nativeRuntimeVerified':False,'visualAccepted':False,
        'worldArtOrAttachmentCompleted':False,'fullGameArtComplete':False}
    if manifest:
        value.update({'manifest':ref(HERE/'manifest.json'),'rawWarningCount':manifest['rawWarningCount'],
            'nativeClipAudit':manifest['nativeClipAudit'],'verifiedUpstreamGenerationRecords':manifest['verifiedUpstreamGenerationRecords'],
            'reportedUpstreamGenerationCountIncludingEdits':manifest['reportedUpstreamGenerationCountIncludingEdits'],
            'referenceInputs':manifest['referenceInputs'],'previews':manifest['previews'],
            'minimalRealImageRepairClasses':manifest['minimalRealImageRepairClasses'],
            'unusedCellPolicy':manifest.get('unusedCellExceptions'),
            'originalStrictEmptyAlpha0Gate':manifest.get('originalStrictEmptyAlpha0Gate'),
            'actualMotherSemanticObservationRecords':manifest['staticSemanticObservationRecords']})
        for filename,key in [('native-independent-readback-20261129.json','independentNativeReadback'),
                             ('native-contact-review-20261129.json','actualNativeContactReview')]:
            if (HERE/filename).exists():value[key]=ref(HERE/filename)
    save_json(DOC,value,check)
    lines=['# 道家Q版 item 库存候选准备：2026-11-29','',
        '固定QQTang-Local v1.3.4 ZIP源226条item库存路径；排除当前bundle中32条后，194资源、194非空单帧、71独立完整RGBA。全为loose，无包内镜像、无尾部。192个mode3、2个mode8；逐资源保留原版本、画布、裁片尺寸、offset和全部非pixel字节。',
        '本批未编入当前848商品catalog；旧163两表仅明确item1闪电卡/item2贝氏弯刀/item3少林金刚脚。其余编号不当作商品ID或功能证据。源图实际所见形状、数量、方向与组件关系逐格记录；未确定用途明确记为未知。',
        '16组完整RGBA真alias保留原位置。item24002一族60路径同一源类；item30098/30099另与已装item99源图同RGBA，先记录证据，不据此冒称既有稿已验收。',
        f'源接触表实际打开页：{plan["sourceContactsActuallyViewedPages"]}；不可变请求{plan["preparedJobCount"]}/{PAGE_COUNT}；原生导出{exported}/{TOTAL}。',
        '完整母图/完整矩形RGBA格保留并重拼；真实3px归属带A>=8不得相交；24px留白与48px走廊不足保留WARN；只加实际Alpha0，不键色、不擦低Alpha、不借原Alpha蒙皮。不能用统一纸底替代物件真实透明。',
        '已验收的8张仅为特定珍藏篮/玉环/桂灯童帧，不推广为整个item类别已验收。本批视觉、原时序、挂点、运行、整款及手游完成均未验。','', '## 逐张成图参考图','',
        '每次实际出图前root须打开该请求input内真实图像，最多5张，并逐张作为image input传入。准备请求不算生成证据。快照原绝对路径与SHA保存在source.json。','']
    if manifest:
        clip=manifest['nativeClipAudit']
        lines += [f'本批已实际导出{exported}资源、{manifest["independentNativeRgbaClasses"]}类原生RGBA，真实返回母图{manifest["reportedUpstreamGenerationCountIncludingEdits"]}张。原始WARN共{manifest["rawWarningCount"]}条保留；A>=8裁切{clip["visibleAlpha8PixelsClipped"]}，A1..7重采样尾部超原生边界{clip["lowAlpha1To7PixelsClipped"]}，完整母图与所有原格保留。','',
            'item-03第24格无任何原生目标，实测A0..1，未满足请求的Alpha0。原strict阻塞审计保留；唯一exception钉住该母图SHA与此slot、maxA1；完整unused RGBA格保存并重拼，不擦Alpha1、不造Alpha0、不编码到任何资源，不推广至目标槽。','',
            '已实际打开的母图可见两项请求偏差：桃灵底部叶片为4（请求2）、流风纹4条（请求7）；继续记为视觉待验，不声称逐装饰数量精确通过。','',
            '全部194原生目标、3张真实母图、72个完整ownership格（含1个unused）的实际参考绝对路径/用途、71类拼图原图：`assets/native-client-ui/item-extra-v1/reference-inputs.json`。9页native浅/深底接触表见manifest.previews；没有额外模型调用。','',
            '独立回读：`assets/native-client-ui/item-extra-v1/native-independent-readback-20261129.json`；原尺寸实际打开记录：`assets/native-client-ui/item-extra-v1/native-contact-review-20261129.json`；只读重放收据：`assets/native-client-ui/item-extra-v1/readonly-replay-receipt-20261129.json`。这些是静态候选证据，visualAccepted/nativeRuntimeVerified/fullGameArtComplete仍false。','']
    for job in plan['jobs']:
        lines += [f'### {job["motherFile"]}', '']
        for entry in job['references']:
            origin=entry.get('originRecord',{})
            original=origin.get('originAbsolutePath') or origin.get('sourceAbsolutePath') or origin.get('absoluteOriginalPath')
            lines.append(f'- `{entry["absolutePath"]}` — {entry["purpose"]}'+(f'；原图 `{original}`' if original else ''))
        lines += ['', '参考拼图全部原图：','']
        lines += [f'- `{entry["absolutePath"]}` — class{entry["classIndex"]} / item{entry["resourceNumber"]}' for entry in job['sourceReferenceCompositeMembers']]
        lines += ['']
    save(DOC.with_suffix('.md'), ('\n'.join(lines)+'\n').encode('utf8'),check)
    save(HERE/'README.md', ('\n'.join(lines)+'\n').encode('utf8'),check)


def checked_request(job):
    """A correction is a new immutable request, never a silently changed input."""
    request_path = HERE / f'imagegen-job-{job["id"]}.json'
    selection_path = HERE / 'selected-generation-requests.json'
    if selection_path.exists():
        selected = json.loads(selection_path.read_bytes()).get('requests', {}).get(job['id'])
        if selected:
            request_path = ROOT / selected['file']
            require(request_path.resolve().is_relative_to(HERE.resolve())
                    and ref(request_path) == selected, 'Selected generation request SHA/path differs')
    request = json.loads(request_path.read_bytes())
    keys = ('classIndex', 'resourceNumber', 'nativePath', 'sourceFrameIndex')
    require(request['id'] == job['id'] and request['grid'] == job['grid']
            and request['subjectCount'] == job['subjectCount']
            and [tuple(c[k] for k in keys) for c in request['cells']] == [tuple(c[k] for k in keys) for c in job['cells']],
            'Selected corrected request changes source class binding')
    return request, request_path


def verified_master(request, request_path):
    require(0 < len(request['input'].get('referenced_image_paths', [])) <= 5, 'Host image inputs require1..5 actual reference paths')
    path = ROOT / request['motherFile']
    require(path.resolve().is_relative_to(HERE.resolve()) and path.suffix == '.png', 'Item mother escaped batch')
    if not path.is_file():
        return None, None, []
    generation_path = Path(str(path) + '.generation.json')
    generation = json.loads(generation_path.read_bytes())
    master = ref(path)
    require(generation['file'] == master['file'] and generation['sha256'] == master['sha256']
            and generation.get('tool') == 'image_gen.imagegen' and generation.get('route') == 'builtin'
            and generation.get('art_source') == 'host_image' and generation.get('generationCount') == 1,
            'Item actual host-image identity differs')
    submission = ROOT / generation['submission']['file']
    require(ref(submission) == generation['submission'], 'Actual submission SHA differs')
    submitted = json.loads(submission.read_bytes())['input']
    require(submitted == request['input'] and submitted.get('transparent_background') is True,
            'Actual item input differs from selected immutable request')
    if request.get('minimalRealImageRepair'):
        provenance = json.loads((ROOT / request['sourceProvenance']['file']).read_bytes())
        crop_ref = {'file': provenance['file'], 'sha256': provenance['sha256']}
        require(generation.get('editedFrom') == crop_ref,
                'Actual minimal repair generation must explicitly retain its input crop edit lineage')
    with Image.open(path) as actual:
        require(actual.mode == 'RGBA' and min(actual.size) >= 512
                and list(actual.size) == generation['nativeSize'], 'Item mother mode/extent differs')
        image = actual.copy()
    evidence = paint_evidence({'generationRecord': ref(generation_path), 'sourceRecord': ref(request_path)})
    return image, {'master': master, 'generationRecord': ref(generation_path), 'imagegenRequest': ref(request_path)}, evidence


def measured_band(alpha, rectangle):
    plane = alpha.crop(tuple(rectangle))
    counts = plane.histogram()
    return {'rectLTRB': list(rectangle), 'alphaExtrema': list(plane.getextrema()), 'alpha0PixelCount': counts[0],
            'lowAlpha1To7PixelCount': sum(counts[1:8]), 'alpha8PixelCount': sum(counts[8:]),
            'visibleThreshold': 8, 'lowAlphaNotClaimedAsAlpha0': True}


def whole_partition(request, request_path, policy=None, suppressed_classes=()):
    image, origin, evidence = verified_master(request, request_path)
    if image is None:
        return {}, {'jobId': request['id'], 'passedOwnership': False, 'warnings': [],
                    'blockers': [{'id': 'awaiting-real-builtin-mother', 'expectedFile': request['motherFile']}]}, evidence
    columns, rows = request['grid']['columns'], request['grid']['rows']
    occupied = {c['cellIndex']: c for c in request['cells']}
    empty_slots = set(request.get('emptyCellIndices', []))
    require(len(occupied) == len(request['cells']) and not (set(occupied) & empty_slots)
            and set(occupied) | empty_slots == set(range(columns * rows)),
            'Every ownership cell must bind one source class or an explicit truly empty slot')
    nominal_x = [image.width * i // columns for i in range(columns + 1)]
    nominal_y = [image.height * i // rows for i in range(rows + 1)]
    cuts_x, cuts_y = nominal_x, nominal_y
    row_x = None
    if policy:
        require(policy['master'] == origin['master'] and policy['actualSize'] == list(image.size),
                'Item ownership policy refers to another mother')
        cuts_x, cuts_y = policy['cutsX'], policy['cutsY']
        row_x = policy.get('rowCutsX')
    require(len(cuts_x) == columns + 1 and len(cuts_y) == rows + 1
            and cuts_x[0] == cuts_y[0] == 0 and cuts_x[-1] == image.width and cuts_y[-1] == image.height
            and all(a < b for cuts in (cuts_x, cuts_y) for a, b in zip(cuts, cuts[1:])), 'Invalid complete partition')
    row_x = row_x or [cuts_x] * rows
    require(len(row_x) == rows and all(len(cuts) == columns + 1 and cuts[0] == 0 and cuts[-1] == image.width
            and all(a < b for a, b in zip(cuts, cuts[1:])) for cuts in row_x), 'Invalid row ownership partition')
    alpha = image.getchannel('A')
    warnings, blockers, cells, cell_reports = [], [], {}, []
    if alpha.histogram()[0] == 0:
        blockers.append({'id': 'atlas-has-no-actual-Alpha0-exterior'})
    nominal_bands = base.strips(alpha, nominal_x, 'x', 1) + base.strips(alpha, nominal_y, 'y', 1)
    warnings.extend({'id': 'WARN-raw-nominal3px-crossing', **b} for b in nominal_bands if b['alpha8PixelCount'])
    raw48 = base.strips(alpha, cuts_x, 'x', 24) + base.strips(alpha, cuts_y, 'y', 24)
    warnings.extend({'id': 'WARN-raw48px-corridor-under24-per-side', **b} for b in raw48 if b['alpha8PixelCount'])
    replay = Image.new('RGBA', image.size)
    for slot in range(columns * rows):
        mapping = occupied.get(slot)
        row, col = divmod(slot, columns)
        rect = (row_x[row][col], cuts_y[row], row_x[row][col + 1], cuts_y[row + 1])
        picture = image.crop(rect)
        replay.paste(picture, (rect[0], rect[1]))  # Exact completeRGBA, never mask/composite.
        plane = picture.getchannel('A')
        if mapping is None:
            empty_report={'cellIndex':slot,'classIndex':None,'resourceNumber':None,'empty':True,
                'sourceRectLTRB':list(rect),'selectedForNative':False,'actualAlphaExtrema':list(plane.getextrema()),
                'wholeEmptyCellRetained':True,'nativeTargetCount':0,'requestActualAlpha0Met':plane.getextrema()==(0,0)}
            if plane.getextrema() != (0, 0):
                strict={'id':'expected-empty-grid-slot-has-nonzero-Alpha','cellIndex':slot,
                    'actualAlphaExtrema':list(plane.getextrema()),'noPixelsErased':True}
                exception_path=HERE/'unused-cell-exceptions.json'
                exceptions=json.loads(exception_path.read_bytes()).get('entries',[]) if exception_path.exists() else []
                allowed=[x for x in exceptions if x['jobId']==request['id'] and x['master']==origin['master']
                    and x['cellIndex']==slot and x['expectedNativeTargetCount']==0
                    and x['maximumObservedAlphaAllowed']==1 and x['requiredActualAlphaExtrema']==[0,1]
                    and list(plane.getextrema())==[0,1]]
                if allowed:
                    require(len(allowed)==1,'Duplicate exact unused-cell exception')
                    historical=allowed[0]['originalStrictGate']
                    require(ref(ROOT/historical['file'])==historical,'Original strict empty blocker audit changed')
                    warnings.append({'id':'WARN-exact-unused-cell-Alpha1-tail-retained-request-Alpha0-unmet',
                        'cellIndex':slot,'originalStrictBlocker':strict,'exceptionPolicy':ref(exception_path),
                        'appliesOnlyToThisMasterShaAndUnusedSlot':True,'noPixelErasedOrEncoded':True})
                    empty_report.update({'originalStrictBlockerRetained':strict,'unusedCellException':ref(exception_path)})
                else:
                    blockers.append(strict)
            cell_reports.append(empty_report)
            continue
        if plane.histogram()[0] == 0:
            blockers.append({'id':'subject-cell-has-no-actual-Alpha0','classIndex':mapping['classIndex']})
        bounds = plane.point(lambda value: 255 if value >= 8 else 0).getbbox()
        margins = [bounds[0], bounds[1], picture.width - bounds[2], picture.height - bounds[3]] if bounds else None
        bands = [measured_band(alpha, band['rectLTRB']) for band in base.cell_edge_bands(alpha, rect, 1)]
        margin_bands = [measured_band(alpha, band['rectLTRB']) for band in base.cell_edge_bands(alpha, rect, 24)]
        crossings = [{'id': 'visible-art-crosses-real3px-ownership', 'classIndex': mapping['classIndex'], **b}
                     for b in bands if b['alpha8PixelCount']]
        selected = mapping['classIndex'] not in suppressed_classes
        report = {'cellIndex': slot, 'classIndex': mapping['classIndex'], 'resourceNumber': mapping['resourceNumber'],
            'sourceRectLTRB': list(rect), 'visibleAlpha8BBox': list(bounds) if bounds else None,
            'visibleMarginsLTRB': margins, **base.alpha_distribution(plane),
            'actualOwnership3pxBands': bands, 'raw24pxPerSideBands': margin_bands,
            'sourceFullyOpaque': mapping.get('sourceFullyOpaque'), 'selectedForNative': selected}
        if not selected:
            report['unusedOriginalBlockersRetained'] = crossings
            report['selectionReason'] = 'Replaced only by explicitly bound minimal real-image repair; original RGBA retained'
        else:
            blockers.extend(crossings)
            if bounds is None:
                blockers.append({'id': 'missing-independent-visible-subject', 'classIndex': mapping['classIndex']})
            else:
                if plane.getextrema()[1] < 200:
                    warnings.append({'id': 'WARN-whole-subject-semitransparent-review-at-native-scale',
                                     'classIndex': mapping['classIndex'], 'actualMaximumAlpha': plane.getextrema()[1],
                                     'visibleThresholdUnchanged': 8})
                cells[mapping['classIndex']] = (picture.copy(), {**origin, 'jobId': request['id'], 'cellIndex': slot,
                    'sourceRectLTRB': list(rect), 'observedOwnDesign': mapping['observedOwnDesign'],
                    'rawVisibleAlpha8BBox': list(bounds), 'sourceFullyOpaque': mapping.get('sourceFullyOpaque')})
        if margins and min(margins) < 24:
            warnings.append({'id': 'WARN-original-cell-margin-below24', 'requiredMargin': 24,
                             'classIndex': mapping['classIndex'], 'actualMarginsLTRB': margins})
        requested_margin = request.get('requestedRawMarginPixels', 24)
        if margins and requested_margin > 24 and min(margins) < requested_margin:
            warnings.append({'id': 'WARN-original-cell-margin-below-requested', 'requestedMargin': requested_margin,
                             'classIndex': mapping['classIndex'], 'actualMarginsLTRB': margins,
                             'notRelabelledAsPassingThePromptRequest': True})
        cell_reports.append(report)
    require(replay.tobytes() == image.tobytes(), 'Complete rectangular cells do not reassemble exact mother RGBA')
    report = {'jobId': request['id'], **origin, 'actualSize': list(image.size),
        'alphaExtrema': list(alpha.getextrema()), **base.alpha_distribution(alpha), 'grid': request['grid'],
        'nominalCutsX': nominal_x, 'nominalCutsY': nominal_y, 'ownershipCutsX': cuts_x, 'ownershipCutsY': cuts_y,
        'ownershipRowCutsX': row_x, 'nominal3pxBands': nominal_bands, 'raw48pxBands': raw48,
        'cells': cell_reports, 'warnings': warnings, 'blockers': blockers, 'passedOwnership': not blockers,
        'wholeMotherRgbaReassemblyVerified': True, 'motherRgbaSha256': sha(image.tobytes()),
        'rawPixelsEdited': False, 'largestComponentSelection': False, 'worldAttachmentOffsets': False}
    return cells, report, evidence


def gate_masters(plan):
    policies_path = HERE / 'ownership-cuts.json'
    policies = json.loads(policies_path.read_bytes()).get('masters', {}) if policies_path.exists() else {}
    repair_selection = HERE / 'cell-repairs.json'
    repairs = json.loads(repair_selection.read_bytes()).get('requests', []) if repair_selection.exists() else []
    full_jobs = json.loads((HERE / 'imagegen-jobs.json').read_bytes())['jobs']
    all_bindings = {c['classIndex']: c for job in full_jobs for c in job['cells']}
    original_ids = {job['id'].casefold() for job in full_jobs}
    original_mothers = {(ROOT / checked_request(job)[0]['motherFile']).resolve() for job in full_jobs}
    require(len(original_mothers) == len(full_jobs), 'Original item requests must use distinct mother files')
    suppressed, repair_requests, repair_ids, repair_mothers = set(), [], set(), set()
    for record in repairs:
        path = ROOT / record['file']
        require(path.resolve().is_relative_to(HERE.resolve()) and ref(path) == record,
                'Minimal repair request SHA/path differs')
        request = json.loads(path.read_bytes())
        require(request.get('minimalRealImageRepair') is True and request.get('sourceProvenance'),
                'Minimal repair must retain an explicit original completeRGBA source crop')
        require(request['id'].casefold() not in original_ids | repair_ids
                and (ROOT / request['motherFile']).resolve() not in original_mothers | repair_mothers
                and request['subjectCount'] == len(request['cells']), 'Minimal repair identity/count/mother differs')
        require(re.fullmatch(r'item-[A-Za-z0-9-]+', request['id']), 'Invalid isolated repair identity')
        repair_ids.add(request['id'].casefold())
        repair_mothers.add((ROOT / request['motherFile']).resolve())
        for cell in request['cells']:
            original = all_bindings[cell['classIndex']]
            require(all(cell[k] == original[k] for k in ('classIndex', 'resourceNumber', 'nativePath', 'sourceFrameIndex'))
                    and cell['classIndex'] not in suppressed, 'Repair source binding duplicate/differs')
            suppressed.add(cell['classIndex'])
        repair_requests.append((request, path))
    cells, reports, evidence = {}, [], {}
    selected_classes = {c['classIndex'] for job in plan['jobs'] for c in job['cells']}
    for job in plan['jobs']:
        request, path = checked_request(job)
        local, report, verified = whole_partition(request, path, policies.get(job['id']), suppressed)
        cells.update(local)
        reports.append(report)
        for record in verified:
            require(evidence.setdefault(record['file'], record) == record, 'Conflicting item evidence')
    for request, path in repair_requests:
        if not selected_classes.intersection(c['classIndex'] for c in request['cells']):
            continue
        crop_provenance_path = ROOT / request['sourceProvenance']['file']
        require(ref(crop_provenance_path) == request['sourceProvenance'], 'Repair crop provenance SHA differs')
        crop_provenance = json.loads(crop_provenance_path.read_bytes())
        crop_path, parent_path = ROOT / crop_provenance['file'], ROOT / crop_provenance['derivedFrom']['file']
        require(ref(crop_path)['sha256'] == crop_provenance['sha256']
                and ref(parent_path) == crop_provenance['derivedFrom'], 'Repair crop/parent SHA differs')
        require(crop_path.resolve() in {Path(value).resolve() for value in request['input']['referenced_image_paths']},
                'Actual minimal repair input must include the complete original crop')
        crop_rectangle = tuple(crop_provenance['operation']['sourceRectLTRB'])
        with Image.open(parent_path) as parent, Image.open(crop_path) as crop:
            require(parent.mode == crop.mode == 'RGBA' and len(crop_rectangle) == 4
                    and 0 <= crop_rectangle[0] < crop_rectangle[2] <= parent.width
                    and 0 <= crop_rectangle[1] < crop_rectangle[3] <= parent.height
                    and parent.crop(crop_rectangle).size == crop.size
                    and parent.crop(crop_rectangle).tobytes() == crop.tobytes(),
                    'Repair input is not a complete unchangedRGBA source rectangle')
        for cell in request['cells']:
            matched = [(m, c) for m in reports for c in m.get('cells', [])
                       if c['classIndex'] == cell['classIndex']]
            # A single-page read-only gate may include another class in the same
            # small repair. Its actual selected page is validated at full export.
            if cell['classIndex'] not in selected_classes:
                continue
            require(len(matched) == 1 and matched[0][0]['master'] == crop_provenance['derivedFrom'],
                    'Minimal repair crop is not from this class selected original mother')
            require(crop_provenance['generationRecord'] == matched[0][0]['generationRecord'],
                    'Minimal repair crop generation record is not the actual original mother lineage')
            rectangle = matched[0][1]['sourceRectLTRB']
            require(crop_rectangle[0] <= rectangle[0] < rectangle[2] <= crop_rectangle[2]
                    and crop_rectangle[1] <= rectangle[1] < rectangle[3] <= crop_rectangle[3],
                    'Minimal repair crop truncates an original ownership cell')
        local, report, verified = whole_partition(request, path, policies.get(request['id']))
        cells.update({key: value for key, value in local.items() if key in selected_classes})
        reports.append(report)
        for record in verified + paint_evidence({'sourceRecord': request['sourceProvenance']}):
            require(evidence.setdefault(record['file'], record) == record, 'Conflicting minimal repair evidence')
    return cells, {'schemaVersion': 1, 'id': 'native-item-extra-v1', 'masters': reports,
        'allOwnershipPassed': all(r['passedOwnership'] for r in reports), 'selectedCellCount': len(cells),
        'selectedExpectedClassCount': len(selected_classes), 'rawMarginWarningsPreserved': True,
        'transparentPaddingRequired': 24, 'visibleThreshold': 8,
        'minimalRepairClasses': sorted(suppressed & selected_classes),
        'verifiedPaintEvidenceFiles': [evidence[key] for key in sorted(evidence)],
        'visualAccepted': False, 'nativeRuntimeVerified': False}


def native_contacts(items, check=False):
    contacts = []
    for start in range(0, len(items), 24):
        subset = items[start:start + 24]
        columns, width, half = 6, 234, 194
        sheet = Image.new('RGB', (columns * width, ((len(subset) + columns - 1) // columns) * half * 2), '#eee8dc')
        draw = ImageDraw.Draw(sheet)
        for slot, item in enumerate(subset):
            x, y = slot % columns * width, slot // columns * half * 2
            sheet.paste('#173e36', (x, y + half, x + width, y + 2 * half))
            frame = item['frames'][0]
            picture = Image.open(ROOT / frame['file']).convert('RGBA')
            large = picture.resize((picture.width * 2, picture.height * 2), Image.Resampling.NEAREST)
            for top, ink in ((y, '#244c41'), (y + half, '#fff3df')):
                draw.text((x + 5, top + 4), f'item{item["resourceNumber"]} native1x +2x', fill=ink)
                sheet.paste(picture, (x + 5, top + 40), picture)
                sheet.paste(large, (x + 83, top + 22), large)
                draw.text((x + 5, top + 172), f'{picture.width}x{picture.height} off={frame["frameOffset"]}', fill=ink)
        path = HERE / f'contact-native-light-dark-{start // 24 + 1:02}.png'
        save_png(path, sheet, check)
        contacts.append(ref(path))
    return contacts


def actual_reference_report(items, previews, audit, check=False):
    """Describe actual selected inputs per image, with snapshots and composites."""
    jobs, composites = {}, {}
    for mother in audit['masters']:
        request_path = ROOT / mother['imagegenRequest']['file']
        request = json.loads(request_path.read_bytes())
        generation = json.loads((ROOT / mother['generationRecord']['file']).read_bytes())
        submission = json.loads((ROOT / generation['submission']['file']).read_bytes())['input']
        require(submission == request['input'], 'Reference report cannot relabel actual submitted inputs')
        described = {str(Path(r.get('absolutePath', str(ROOT / r['file']))).resolve()): r
                     for r in request.get('references', [])}
        inputs = []
        for value in submission['referenced_image_paths']:
            path = Path(value).resolve()
            known = described.get(str(path), {})
            entry = {**ref(path), 'absolutePath': str(path),
                'purpose': known.get('purpose', '以此不可变请求的精确提示词指定用途为准')}
            source_path = Path(str(path) + '.source.json')
            if source_path.is_file():
                source_record = json.loads(source_path.read_bytes())
                entry['sourceRecord'] = ref(source_path)
                if source_record.get('sourceAbsolutePath') or source_record.get('originAbsolutePath'):
                    require(source_record.get('file', entry['file']) == entry['file'] and source_record['sha256'] == entry['sha256'],
                            'Style snapshot/source record identity differs')
                    entry['snapshotOriginAbsolutePath'] = source_record.get('sourceAbsolutePath') or source_record['originAbsolutePath']
                    entry['snapshotCopiedOn'] = source_record.get('copiedOn')
                    entry['snapshotCopyOperation'] = source_record.get('operation')
                if source_record.get('members'):
                    members = []
                    for member in source_record['members']:
                        original = ROOT / member['sourcePng']['file']
                        require(ref(original) == member['sourcePng'], 'Reference composite member SHA differs')
                        members.append({'absolutePath': str(original.resolve()), **member['sourcePng'],
                            'classIndex': member['classIndex'], 'resourceNumber': member['resourceNumber'],
                            'nativePath': member['nativePath']})
                    composites[str(path)] = {**ref(path), 'absolutePath': str(path),
                        'sourceRecord': ref(source_path), 'members': members,
                        'purpose': '只参考原物类型、数量、方向和语义；不复用原像素或Alpha'}
                    entry['compositeMembersListedAtAbsolutePath'] = str(path)
            provenance_path = Path(str(path) + '.provenance.json')
            if provenance_path.is_file():
                provenance = json.loads(provenance_path.read_bytes())
                entry['provenance'] = ref(provenance_path)
                if provenance.get('derivedFrom') and provenance.get('operation', {}).get('sourceRectLTRB'):
                    parent = ROOT / provenance['derivedFrom']['file']
                    entry['completeRgbaCropOf'] = {'absolutePath': str(parent.resolve()),
                        **provenance['derivedFrom'], 'sourceRectLTRB': provenance['operation']['sourceRectLTRB'],
                        'generationRecord': provenance.get('generationRecord')}
            inputs.append(entry)
        jobs[mother['jobId']] = {'jobId': mother['jobId'], 'request': ref(request_path),
            'requestAbsolutePath': str(request_path.resolve()), 'mother': mother['master'],
            'motherAbsolutePath': str((ROOT / mother['master']['file']).resolve()),
            'generationRecord': mother['generationRecord'], 'actualImageInputReferences': inputs,
            'sameCategoryAcceptedReferenceFound': False,
            'sameCategoryReferenceStatus': '旧六件item仍为候选；未声称已视觉验收'}
    images = []
    source_records = json.loads((HERE / 'source-records.json').read_bytes())
    source_class_by_path = {r['nativePath']: r['positions'][0]['classIndex'] for r in source_records['resources']}
    for item in items:
        frame = item['frames'][0]
        origin = frame['derivedFrom']
        job = jobs[origin['jobId']]
        class_index = source_class_by_path[item['nativePath']]
        raw_cell = HERE / 'raw-cells' / f'class-{class_index:03}.png'
        padded_cell = HERE / 'painted-cells' / f'class-{class_index:03}.png'
        raw_ownership = HERE / 'raw-ownership' / origin['jobId'] / f'class-{class_index:03}.png'
        images.append({'resourceNumber': item['resourceNumber'], 'nativePath': item['nativePath'],
            'nativeFileAbsolutePath': str((ROOT / item['file']).resolve()),
            'decodedImageAbsolutePath': str((ROOT / frame['file']).resolve()),
            'sourceClassIndex': class_index,
            'completeRawCell': {**ref(raw_cell), 'absolutePath': str(raw_cell.resolve())},
            'completePaddedCell': {**ref(padded_cell), 'absolutePath': str(padded_cell.resolve())},
            'completeRawOwnershipCell': {**ref(raw_ownership), 'absolutePath': str(raw_ownership.resolve())},
            'derivativeOperation': 'Complete unchangedRGBA crop, then24px actualAlpha0 padding and deterministic native fit; no additional model call',
            'referenceJobId': origin['jobId'], 'actualImageInputReferences': job['actualImageInputReferences']})
    contacts = []
    for index, preview in enumerate(previews):
        subset = items[index * 24:(index + 1) * 24]
        job_ids = sorted({item['frames'][0]['derivedFrom']['jobId'] for item in subset})
        actual_inputs = []
        for job_id in job_ids:
            for entry in jobs[job_id]['actualImageInputReferences']:
                if entry not in actual_inputs:
                    actual_inputs.append(entry)
        contacts.append({**preview, 'imageAbsolutePath': str((ROOT / preview['file']).resolve()),
            'nativeResourceNumbers': [item['resourceNumber'] for item in subset],
            'referenceJobIds': job_ids, 'actualImageInputReferences': actual_inputs,
            'operation': 'Only frozen native PNG compositing on light/dark backgrounds; no image model call'})
    output = {'schemaVersion': 1, 'id': 'native-item-extra-v1-actual-reference-inputs',
        'selectedGenerationRequests': ref(HERE / 'selected-generation-requests.json') if (HERE/'selected-generation-requests.json').exists() else None,
        'referenceJobs': [jobs[key] for key in sorted(jobs)], 'nativeImages': images,
        'deliveryContacts': contacts, 'referenceComposites': [composites[key] for key in sorted(composites)],
        'snapshotPolicy': 'Actual image inputs are repository snapshots. Each snapshot source record retains its original user F-drive absolute path and exact byte SHA; historical old references are not relabelled as current inputs.',
        'worldArtOrAttachmentCompleted': False, 'nativeRuntimeVerified': False, 'visualAccepted': False}
    ownership=[]
    for master in audit['masters']:
        job=jobs[master['jobId']]
        for cell in master['cells']:
            name=(f'empty-slot-{cell["cellIndex"]:03}.png' if cell.get('empty') else f'class-{cell["classIndex"]:03}.png')
            raw=HERE/'raw-ownership'/master['jobId']/name
            ownership.append({**ref(raw),'imageAbsolutePath':str(raw.resolve()),
                'master':master['master'],'masterAbsolutePath':str((ROOT/master['master']['file']).resolve()),
                'referenceJobId':master['jobId'],'cellIndex':cell['cellIndex'],'classIndex':cell['classIndex'],
                'selectedForNative':cell['selectedForNative'],'emptyUnusedCell':cell.get('empty',False),
                'actualAlphaExtrema':cell.get('actualAlphaExtrema'),
                'actualImageInputReferences':job['actualImageInputReferences'],
                'operation':'Complete original RGBA ownership crop retained; no new image-model call'})
    output['completeOwnershipCellsIncludingUnused']=ownership
    output['unusedOwnershipCellCount']=sum(x['emptyUnusedCell'] or not x['selectedForNative'] for x in ownership)
    path = HERE / 'reference-inputs.json'
    save_json(path, output, check)
    return ref(path)


def export(source, plan, check=False):
    require(plan['preparedJobCount'] == PAGE_COUNT and not plan['pendingJobs'], 'All71 actual observed item designs required')
    cells, audit = gate_masters(plan)
    require(audit['allOwnershipPassed'] and len(cells) == CLASS_TOTAL,
            'Real item gate blockers: ' + json.dumps([{'jobId': m['jobId'], 'blockers': m['blockers']}
                for m in audit['masters'] if m['blockers']], ensure_ascii=False))
    save_json(HERE / 'master-grid-audit.json', audit, check)
    # Preserve every complete original ownership crop, including the old cells
    # superseded by a minimal repair; raw mothers themselves are never rewritten.
    for mother in audit['masters']:
        with Image.open(ROOT / mother['master']['file']) as image:
            reassembled = Image.new('RGBA', image.size)
            for record in mother['cells']:
                rectangle = tuple(record['sourceRectLTRB'])
                picture = image.crop(rectangle)
                name = (f'empty-slot-{record["cellIndex"]:03}.png' if record.get('empty') else f'class-{record["classIndex"]:03}.png')
                path = HERE / 'raw-ownership' / mother['jobId'] / name
                save_png(path, picture, check)
                reassembled.paste(picture, rectangle[:2])
                save_json(Path(str(path) + '.provenance.json'), {'schemaVersion': 1, **ref(path),
                    'derivedFrom': mother['master'], 'generationRecord': mother['generationRecord'],
                    'operation': {'type': 'complete unchangedRGBA rectangular ownership crop',
                                  'sourceRectLTRB': list(rectangle), 'selectedForNative': record['selectedForNative'],
                                  'pixelsEdited': False, 'allComponentsRetained': True},
                    'visualAccepted': False, 'nativeRuntimeVerified': False}, check)
            require(reassembled.tobytes() == image.tobytes(), 'Raw ownership disk plan fails whole-mother RGBA reassembly')
    items, unique, by_class_output = [], set(), {}
    with zipfile.ZipFile(ARCHIVE) as archive:
        for original in source['resources']:
            native = original['metadata']['frames'][0]
            index = original['positions'][0]['classIndex']
            raw_cell, origin = cells[index]
            raw_path = HERE / 'raw-cells' / f'class-{index:03}.png'
            save_png(raw_path, raw_cell, check)
            source_png = ROOT / source['uniqueRgbaClasses'][index]['sourcePng']['file']
            raw_provenance = Path(str(raw_path) + '.provenance.json')
            save_json(raw_provenance, {'schemaVersion': 1, **ref(raw_path), 'derivedFrom': origin['master'],
                'generationRecord': origin['generationRecord'], 'sourceRecord': ref(Path(str(source_png) + '.source.json')),
                'imagegenRequest': origin['imagegenRequest'],
                'operation': {'type': 'complete rawRGBA rectangle crop', **origin, 'pixelsEdited': False,
                              'sourceAlphaReused': False, 'allComponentsRetained': True},
                'visualAccepted': False, 'nativeRuntimeVerified': False}, check)
            padded = base.complete_cell_padding(raw_cell)
            painted_path = HERE / 'painted-cells' / f'class-{index:03}.png'
            save_png(painted_path, padded, check)
            provenance = Path(str(painted_path) + '.provenance.json')
            save_json(provenance, {'schemaVersion': 1, **ref(painted_path), 'derivedFrom': ref(raw_path),
                'sourceRecord': ref(raw_provenance), 'generationRecord': origin['generationRecord'],
                'operation': {'type': 'add24px actualAlpha0 around complete unchangedRGBA cell',
                    'paddingLTRB': [24, 24, 24, 24], 'originalRGBABytesInsidePadPreserved': True,
                    'backgroundKeyed': False, 'pixelsDeleted': False, 'largestComponentSelection': False},
                'visualAccepted': False, 'nativeRuntimeVerified': False}, check)
            fitted, operation = fit_base.visible_fit_full_cell(padded, (native['width'], native['height']))
            raw = archive.read(original['sourceArchiveMember'])
            require(sha(raw) == original['sourceSha256'], 'Original frame SHA differs')
            encoded, _, decoded = codec.replace_frames(raw, {0: fitted})
            begin, end = native['pixelDataOffset'], native['pixelDataOffset'] + native['pixelByteLength']
            require(len(raw) == len(encoded) and raw[:begin] == encoded[:begin] and raw[end:] == encoded[end:],
                    'Item nonpixel bytes changed')
            inspected, _ = codec.reader.inspect_dimg(encoded, metadata_only=True)
            expected = copy.deepcopy(original['metadata'])
            expected['sha256'] = sha(encoded)
            expected['frames'][0]['encodedPixelSha256'] = sha(encoded[begin:end])
            require(inspected == expected and len(decoded) == 1 and decoded[0][0] == native,
                    'Item metadata/full structure differs')
            picture = decoded[0][1]
            require(picture.getchannel('A').getextrema()[1] >= 8, 'Native frame has no visible paint')
            require(picture.getchannel('A').getextrema()[0] == 0, 'Item native must retain actual transparent exterior')
            # No minimum-Alpha requirement: an observed opaque source subject
            # or self-contained scene may correctly remain an opaque native tile.
            key = (picture.size, sha(picture.tobytes()))
            require(index in by_class_output or key not in unique, 'Independent item classes collapsed')
            require(by_class_output.setdefault(index, key) == key, 'Original true alias output differs')
            unique.add(key)
            patch, png = HERE / 'patch' / original['nativePath'], HERE / 'decoded' / f'item{original["resourceNumber"]}-00.png'
            save(patch, encoded, check)
            save_png(png, picture, check)
            disk = patch.read_bytes()
            disk_metadata, _ = codec.reader.inspect_dimg(disk, metadata_only=True)
            require(disk == encoded and disk_metadata == inspected
                    and codec.decode_native_frame(disk, native).tobytes() == Image.open(png).tobytes(),
                    'Actual disk native/PNG RGBA readback differs')
            frame = {**ref(png), 'index': 0, 'sourceFrameIndex': 0, 'empty': False,
                'width': native['width'], 'height': native['height'], 'pixelMode': native['pixelMode'],
                'frameOffset': native['frameOffset'], 'decodedRgbaSha256': key[1],
                'alphaExtrema': list(picture.getchannel('A').getextrema()),
                'derivedFrom': {**ref(painted_path), 'provenance': ref(provenance), **origin},
                'operation': operation, 'sourceFrameDurationMs': None}
            items.append({**ref(patch), 'nativePath': original['nativePath'], 'resourceNumber': original['resourceNumber'],
                'sourceSha256': original['sourceSha256'], 'sourceLoose': True, 'sourcePacked': False,
                'sourceDeclaredCanvas': original['metadata']['declaredCanvas'], 'frames': [frame],
                'sourceFullyOpaque': source['uniqueRgbaClasses'][index]['sourceFullyOpaque'],
                'catalogSemanticEvidence': original['catalogSemanticEvidence'],
                'verifiedPaintEvidenceFiles': paint_evidence({'provenance': ref(provenance)}),
                'technicalFormatVerified': True, 'nonpixelSourceBytesPreserved': True,
                'nativeEncodedRoundTripVerified': True, 'sourceFrameOrderPreserved': True,
                'sourceAlphaReused': False, 'sourcePixelsReused': False,
                'nativeRuntimeVerified': False, 'visualAccepted': False, 'accepted': False})
    generation_records = [r for r in audit['verifiedPaintEvidenceFiles'] if r['file'].endswith('.png.generation.json')]
    manifest = {'schemaVersion': 1, 'id': source['id'], 'scope': '194 item inventory-only stills from71 independent sourceRGBA classes; no world inference',
        'sourceContract': ref(HERE / 'source-contract.json'), 'sourceRecords': ref(HERE / 'source-records.json'),
        'imagegenJobs': ref(HERE / 'imagegen-jobs.json'), 'items': items,
        'convertedNativeResourceCount': TOTAL, 'sourcePositions': TOTAL, 'independentSourceRgbaClasses': CLASS_TOTAL, 'independentNativeRgbaClasses': len(unique),
        'selectedMasterAtlasCount': len({origin['master']['file'] for _, origin in cells.values()}),
        'originalAtlasCount': PAGE_COUNT, 'minimalRealImageRepairClasses': audit['minimalRepairClasses'],
        'verifiedUpstreamGenerationRecords': generation_records,
        'reportedUpstreamGenerationCountIncludingEdits': sum(json.loads((ROOT / r['file']).read_bytes())['generationCount']
                                                           for r in generation_records),
        'masterGridAudit': ref(HERE / 'master-grid-audit.json'),
        'rawWarningCount': sum(len(r['warnings']) for r in audit['masters']),
        'packaging': 'Only24px actualAlpha0 around complete rawRGBA ownership cells; exactRGBA crop and whole-mother reassembly',
        'converterSources': [ref(Path(__file__).resolve()), ref(ROOT / 'scripts/build-native-fpack-extra.py'),
            ref(ROOT / 'scripts/native-ui-format.py'), ref(ROOT / 'scripts/inspect-reference-dimg.py'),
            ref(ROOT / 'scripts/build-native-emotion-static.py'), ref(ROOT / 'scripts/build-native-mouth-extra.py'),
            ref(ROOT / 'scripts/native-ui-catalog-brand.py')],
        'pillowVersion': PILLOW_VERSION, 'previews': native_contacts(items, check),
        'nativeClipAudit': {'visibleAlpha8PixelsClipped': sum(i['frames'][0]['operation']['visibleAlpha8PixelsClipped'] for i in items),
            'lowAlpha1To7PixelsClipped': sum(i['frames'][0]['operation']['lowAlpha1To7PixelsClipped'] for i in items),
            'fullRawMothersAndCellsRetained': True, 'largestComponentSelection': False},
        'nonpixelSourceBytesPreserved': True, 'nativeFrameStructurePreserved': True,
        'sourceAlphaReused': False, 'sourcePixelsReused': False, 'art_source': 'host_image',
        'nativeBuildInvokesImageModel': False, 'sourceFrameDurationMs': None, 'sourceTimingVerified': False,
        'nativeRuntimeVerified': False, 'visualAccepted': False, 'accepted': False, 'installedToClient': False,
        'providedClientMutated': False, 'worldArtOrAttachmentCompleted': False, 'fullGameArtComplete': False}
    for name, key in (('selected-generation-requests.json', 'selectedGenerationRequests'),
                      ('ownership-cuts.json', 'ownershipCuts'), ('cell-repairs.json', 'cellRepairSelection'),
                      ('unused-cell-exceptions.json','unusedCellExceptions'),
                      ('strict-empty-alpha0-gate-20261129.json','originalStrictEmptyAlpha0Gate')):
        if (HERE / name).exists():
            manifest[key] = ref(HERE / name)
    manifest['staticSemanticObservationRecords'] = [ref(p) for p in sorted(HERE.glob('mother-semantic-observation*.json'))]
    manifest['validationRejectedRequestRecords'] = [ref(p) for p in sorted(HERE.glob('result-*-rejected.json'))]
    manifest['rejectedValidationCallsDoNotCountAsGeneratedImages'] = True
    manifest['referenceInputs'] = actual_reference_report(items, manifest['previews'], audit, check)
    save_json(HERE / 'manifest.json', manifest, check)
    document(source, plan, manifest, check)
    return {'nativeResources': TOTAL, 'nativePositions': TOTAL, 'uniqueNativeRgbaClasses': len(unique),
            'rawWarningCount': manifest['rawWarningCount'], 'nativeClipAudit': manifest['nativeClipAudit'],
            'readOnlyReplay': check, 'manifestSha256': ref(HERE / 'manifest.json')['sha256'], 'actualClientMutated': False}



def read_one_dimg(data):
    """Decode from actual header bytes, independently of the export modules."""
    require(data[:8] == b'QQF\x1aDIMG', 'DIMG signature differs')
    header = struct.unpack_from('<8I', data, 8)
    version, info_size, frame_count, directions, _, _, canvas_w, canvas_h = header
    require(version in (65536, 65537) and info_size == 24 and frame_count == directions == 1,
            'Unexpected batch DIMG structure')
    marker, x, y, mode, width, height, unknown = struct.unpack_from('<Iii4I', data, 40)
    require(marker == 0 and mode in (3, 8) and 0 < width <= 4096 and 0 < height <= 4096,
            'Unexpected batch frame')
    payload_start = 68
    count = width * height
    payload_end = payload_start + count * (4 if mode == 8 else 3)
    require(payload_end == len(data), 'Unparsed or truncated DIMG bytes')
    payload = data[payload_start:payload_end]
    if mode == 8:
        picture = Image.frombytes('RGBA', (width, height), payload, 'raw', 'BGRA')
    else:
        rgb565 = struct.unpack_from('<' + str(count) + 'H', payload)
        alpha = payload[count * 2:]
        rgba = bytearray()
        for packed, opacity in zip(rgb565, alpha, strict=True):
            rgba.extend((((packed >> 11) & 31) * 255 // 31,
                         ((packed >> 5) & 63) * 255 // 63,
                         (packed & 31) * 255 // 31,
                         (min(32, opacity) * 255 + 16) // 32))
        picture = Image.frombytes('RGBA', (width, height), bytes(rgba))
    return {'headerWords': list(header), 'declaredCanvas': [canvas_w, canvas_h],
            'frameOffset': [x, y], 'pixelMode': mode, 'width': width, 'height': height,
            'unknownImageHeaderWord': unknown, 'payloadStart': payload_start,
            'payloadEnd': payload_end}, picture


def independent_readback(manifest_sha256, check=False, verified_on=None):
    """Read source/native bytes with struct+Pillow, never call project codecs."""
    manifest_path = HERE / 'manifest.json'
    require(ref(manifest_path)['sha256'] == manifest_sha256, 'Pinned item manifest differs')
    manifest = json.loads(manifest_path.read_bytes())
    source = json.loads((HERE / 'source-records.json').read_bytes())
    require(len(manifest['items']) == len(source['resources']) == TOTAL, 'Independent resource count differs')
    archive_path = ROOT / source['sourceArchive']['file']
    require(sha(archive_path.read_bytes()) == ARCHIVE_SHA, 'Independent fixed ZIP differs')
    by_path = {r['nativePath']: r for r in source['resources']}
    old_keys, new_keys, class_outputs, rows = set(), set(), {}, []
    master_cache = {}
    visible_clips = low_clips = pad_bands = 0
    with zipfile.ZipFile(archive_path) as archive:
        for item in manifest['items']:
            original = by_path[item['nativePath']]
            old_bytes = archive.read(original['sourceArchiveMember'])
            require(sha(old_bytes) == original['sourceSha256'] == item['sourceSha256'], 'Independent source SHA differs')
            before, old_picture = read_one_dimg(old_bytes)
            patch_path = ROOT / item['file']; patch_bytes = patch_path.read_bytes()
            require(sha(patch_bytes) == item['sha256'], 'Independent native disk SHA differs')
            after, picture = read_one_dimg(patch_bytes)
            require(before == after and old_bytes[:68] == patch_bytes[:68]
                    and old_bytes[before['payloadEnd']:] == patch_bytes[after['payloadEnd']:]
                    and len(old_bytes) == len(patch_bytes), 'Independent native metadata/nonpixel bytes differ')
            require(len(item['frames']) == 1, 'Independent native frame count differs')
            frame = item['frames'][0]
            for key in ('width', 'height', 'frameOffset', 'pixelMode'):
                require(frame[key] == after[key], 'Independent native frame geometry differs')
            png_path = ROOT / frame['file']
            with Image.open(png_path) as png:
                require(png.mode == picture.mode == 'RGBA' and png.size == picture.size
                        and png.tobytes() == picture.tobytes(), 'Independent native binary/PNG fullRGBA differs')
            require(sha(png_path.read_bytes()) == frame['sha256']
                    and sha(picture.tobytes()) == frame['decodedRgbaSha256'], 'Independent PNG identity differs')
            index = original['positions'][0]['classIndex']
            source_png_path = ROOT / source['uniqueRgbaClasses'][index]['sourcePng']['file']
            with Image.open(source_png_path) as source_png:
                require(source_png.mode == old_picture.mode and source_png.size == old_picture.size
                        and source_png.tobytes() == old_picture.tobytes(), 'Independent ZIP source/PNG pixels differ')
            old_key = (old_picture.size, sha(old_picture.tobytes())); new_key = (picture.size, sha(picture.tobytes()))
            old_keys.add(old_key)
            require(index in class_outputs or new_key not in new_keys, 'Independent classes collapsed')
            require(class_outputs.setdefault(index, new_key) == new_key, 'Independent original true alias output differs')
            new_keys.add(new_key)
            origin = frame['derivedFrom']; master_path = ROOT / origin['master']['file']
            if str(master_path) not in master_cache:
                require(ref(master_path) == origin['master'], 'Independent actual mother SHA differs')
                with Image.open(master_path) as master: master_cache[str(master_path)] = master.copy()
            parent = master_cache[str(master_path)]; rectangle = tuple(origin['sourceRectLTRB'])
            whole = parent.crop(rectangle)
            raw_path = HERE / 'raw-cells' / f'class-{index:03}.png'
            with Image.open(raw_path) as raw:
                require(raw.mode == whole.mode == 'RGBA' and raw.size == whole.size
                        and raw.tobytes() == whole.tobytes(), 'Independent raw completeRGBA crop differs')
            with Image.open(ROOT / origin['file']) as padded:
                require(padded.mode == 'RGBA' and padded.size == (whole.width + 48, whole.height + 48)
                        and padded.crop((24, 24, 24 + whole.width, 24 + whole.height)).tobytes() == whole.tobytes(),
                        'Independent added padding changed originalRGBA')
                alpha = padded.getchannel('A')
                for band in ((0, 0, 24, padded.height), (0, 0, padded.width, 24),
                        (padded.width - 24, 0, padded.width, padded.height),
                        (0, padded.height - 24, padded.width, padded.height)):
                    require(alpha.crop(band).getextrema() == (0, 0), 'Independent padding band not actualAlpha0')
                    pad_bands += 1
                op = frame['operation']; scale = op['uniformScale']; extent = tuple(op['transformedWholeCellSize'])
                transformed = padded.convert('RGBa').transform(extent, Image.Transform.AFFINE,
                    (1 / scale, 0, 0, 0, 1 / scale, 0), Image.Resampling.BICUBIC).convert('RGBA')
            position = op['placementPx']; ta = transformed.getchannel('A'); clipped_visible = clipped_low = 0
            for y in range(transformed.height):
                for x in range(transformed.width):
                    if not(0 <= x + position[0] < picture.width and 0 <= y + position[1] < picture.height):
                        v = ta.getpixel((x, y)); clipped_visible += v >= 8; clipped_low += 0 < v < 8
            require(clipped_visible == op['visibleAlpha8PixelsClipped'] == 0
                    and clipped_low == op['lowAlpha1To7PixelsClipped'], 'Independent native clipping count differs')
            visible_clips += clipped_visible; low_clips += clipped_low
            intersection = tuple(op['nativeFrameClipSourceRectLTRB'])
            fitted = Image.new('RGBA', picture.size)
            fitted.alpha_composite(transformed.crop(intersection), (max(0, position[0]), max(0, position[1])))
            if after['pixelMode'] == 8:
                expected_payload = fitted.tobytes('raw', 'BGRA')
            else:
                packed, opacity = bytearray(), bytearray()
                for red, green, blue, a in fitted.getdata():
                    value = (((red * 31 + 127) // 255) << 11) | (((green * 63 + 127) // 255) << 5) | ((blue * 31 + 127) // 255)
                    packed.extend(struct.pack('<H', value)); opacity.append((a * 32 + 127) // 255)
                expected_payload = bytes(packed + opacity)
            require(patch_bytes[68:] == expected_payload, 'Independent full affineRGBA/encoded payload differs')
            rows.append({'nativePath': item['nativePath'], 'classIndex': index,
                'nativeSha256': item['sha256'], 'decodedRgbaSha256': sha(picture.tobytes()),
                'metadataAndNonpixelBytesPreserved': True, 'fullAffinePayloadReplayVerified': True,
                'completeRawRgbaCropVerified': True, 'addedPaddingBandsVerified': 4})
    require(len(old_keys) == len(new_keys) == len(class_outputs) == CLASS_TOTAL
            and len(rows) == TOTAL, 'Independent71-class/194-resource census differs')
    audit = json.loads((ROOT / manifest['masterGridAudit']['file']).read_bytes())
    rejoined = []
    for entry in audit['masters']:
        master_path = ROOT / entry['master']['file']
        with Image.open(master_path) as master:
            replay, coverage = Image.new('RGBA', master.size), Image.new('L', master.size)
            for cell in entry['cells']:
                rect = tuple(cell['sourceRectLTRB'])
                name = (f'empty-slot-{cell["cellIndex"]:03}.png' if cell.get('empty') else f'class-{cell["classIndex"]:03}.png')
                crop_path = HERE / 'raw-ownership' / entry['jobId'] / name
                with Image.open(crop_path) as crop:
                    require(crop.mode == master.mode == 'RGBA' and crop.size == (rect[2] - rect[0], rect[3] - rect[1])
                            and crop.tobytes() == master.crop(rect).tobytes(), 'Independent ownership crop changed')
                    require(coverage.crop(rect).getextrema() == (0, 0), 'Independent ownership rectangles overlap')
                    if cell.get('empty') and crop.getchannel('A').getextrema()!=(0,0):
                        require(cell['classIndex'] is None and cell['selectedForNative'] is False
                            and cell['nativeTargetCount']==0 and crop.getchannel('A').getextrema()==(0,1)
                            and cell['requestActualAlpha0Met'] is False,'Unused nonzero-alpha cell policy differs')
                        policy=cell['unusedCellException'];require(ref(ROOT/policy['file'])==policy,'Unused exception SHA changed')
                        entries=json.loads((ROOT/policy['file']).read_bytes())['entries']
                        matches=[x for x in entries if x['master']==entry['master'] and x['jobId']==entry['jobId']
                            and x['cellIndex']==cell['cellIndex'] and x['expectedNativeTargetCount']==0
                            and x['maximumObservedAlphaAllowed']==1 and x['requiredActualAlphaExtrema']==[0,1]]
                        require(len(matches)==1,'Independent exact unused-slot exception missing')
                        require(ref(ROOT/matches[0]['originalStrictGate']['file'])==matches[0]['originalStrictGate'],
                            'Independent original strict blocker evidence changed')
                    replay.paste(crop, rect[:2]); coverage.paste(255, rect)
            require(coverage.getextrema() == (255, 255) and replay.tobytes() == master.tobytes(),
                    'Independent ownership rectangles leave holes or fail completeRGBA mother rejoin')
            rejoined.append({'master':entry['master'],'jobId':entry['jobId'],'size':list(master.size),
                             'completeRgbaReassemblyVerified':True,'allOriginalIncludingUnusedCellsRetained':True})
    require(isinstance(verified_on, str), 'Specify actual independent readback date')
    verified_on = date.fromisoformat(verified_on).isoformat()
    report = {'schemaVersion':1,'verifiedOn':verified_on,'scope':'Independent direct struct/Pillow source/native disk readback and affine payload replay',
        'manifest':ref(manifest_path),'verifier':ref(Path(__file__).resolve()),'sourceArchiveSha256':ARCHIVE_SHA,
        'nativeResourcesReadBack':TOTAL,'independentSourceRgbaClasses':len(old_keys),
        'independentNativeRgbaClasses':len(new_keys),'sourceAliasPositionsPreserved':TOTAL-CLASS_TOTAL,
        'nativeVisibleAlpha8PixelsClipped':visible_clips,'nativeLowAlpha1To7PixelsClipped':low_clips,
        'actualAddedAlpha0PaddingBandsReadBack':pad_bands,'wholeMothersRejoined':rejoined,
        'sourceProgramsExecuted':False,'projectCodecFunctionsCalledByThisIndependentReadback':False,
        'nativeRuntimeVerified':False,'visualAccepted':False,'worldArtOrAttachmentCompleted':False,
        'pillowVersion':PILLOW_VERSION,'resources':rows}
    path = HERE / f'native-independent-readback-{verified_on.replace("-", "")}.json'
    save_json(path,report,check)
    return {k:v for k,v in report.items() if k not in ('resources','wholeMothersRejoined')}



def prepare_ownership(plan, check=False):
    """Plan complete rectangles at actual empty >=8 boundaries; never edit pixels."""
    existing_path = HERE / 'ownership-cuts.json'
    existing = json.loads(existing_path.read_bytes()).get('masters', {}) if existing_path.exists() else {}
    found, results = {}, []
    for job in plan['jobs']:
        request, request_path = checked_request(job)
        path = ROOT / request['motherFile']
        if not path.is_file():
            continue
        with Image.open(path) as image:
            require(image.mode == 'RGBA', 'Ownership requires actual RGBA mother')
            alpha, width, height = image.getchannel('A'), image.width, image.height
        columns, rows = request['grid']['columns'], request['grid']['rows']
        nominal_x = [width * i // columns for i in range(columns + 1)]
        nominal_y = [height * i // rows for i in range(rows + 1)]
        def clear(axis, boundary, start, end):
            rectangle = ((max(0, boundary - 1), start, min(width, boundary + 2), end) if axis == 'x'
                         else (start, max(0, boundary - 1), end, min(height, boundary + 2)))
            return sum(alpha.crop(rectangle).histogram()[8:]) == 0
        def nearest(axis, boundary, start, end):
            extent = width if axis == 'x' else height
            if boundary in (0, extent):
                return boundary if clear(axis, boundary, start, end) else None
            candidates = [p for p in range(max(1, boundary - 48), min(extent, boundary + 49))
                          if clear(axis, p, start, end)]
            return min(candidates, key=lambda p: abs(p - boundary)) if candidates else None
        cuts_y = [nearest('y', y, 0, width) for y in nominal_y]
        row_x = ([[nearest('x', x, top, bottom) for x in nominal_x]
                  for top, bottom in zip(cuts_y, cuts_y[1:])] if None not in cuts_y else [])
        passed = None not in cuts_y and all(None not in row for row in row_x)
        results.append({'jobId': job['id'], 'complete3pxEmptyPartitionFound': passed,
                        'cutsY': cuts_y, 'rowCutsX': row_x})
        if passed:
            record = {'master': ref(path), 'actualSize': [width, height],
                'cutsX': nominal_x, 'cutsY': cuts_y, 'rowCutsX': row_x,
                'operation': 'Complete rectangular ownership only; no RGBA pixel changed; nearest actual >=8-empty3px within48px nominal boundary; full canvas retained',
                'rawNominalCorridorShortfallsRemainWarnings': True, 'visibleThresholdUnchanged': 8}
            # Explicit existing frozen policy wins only when it refers to this
            # exact current master; normal gate revalidates all its bands.
            found[job['id']] = existing.get(job['id'], record) if existing.get(job['id'], {}).get('master') == record['master'] else record
    save_json(existing_path, {'schemaVersion': 1, 'masters': found}, check)
    return {'sourceImagePixelsEdited': False, 'plannedExistingMothers': len(found), 'results': results}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',action='store_true')
    parser.add_argument('--gate',action='store_true')
    parser.add_argument('--prepare-ownership',action='store_true')
    parser.add_argument('--independent-check',action='store_true')
    parser.add_argument('--manifest-sha256')
    parser.add_argument('--verified-on', type=date.fromisoformat,
                        help='Independent readback date in the user timezone; not a generation date')
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--job',choices=[f'item-{i:02}' for i in range(1,PAGE_COUNT+1)])
    args=parser.parse_args()
    require(sum((args.source,args.gate,args.prepare_ownership,args.independent_check))<=1,'Choose source, gate, ownership or independent readback')
    if args.independent_check:
        require(args.manifest_sha256 and re.fullmatch('[0-9a-f]{64}',args.manifest_sha256),'Pin exact frozen manifest SHA for independent readback')
        require(args.verified_on is not None, 'Specify actual independent readback date with --verified-on')
        print(json.dumps(independent_readback(args.manifest_sha256,args.check,args.verified_on.isoformat()),ensure_ascii=False))
        return
    if args.prepare_ownership:
        print(json.dumps(prepare_ownership(json.loads((HERE/'imagegen-jobs.json').read_bytes()),args.check),ensure_ascii=False))
        return
    require(args.job is None or args.gate,'--job requires --gate')
    if args.gate:
        plan=json.loads((HERE/'imagegen-jobs.json').read_bytes())
        if args.job: plan={**plan,'jobs':[j for j in plan['jobs'] if j['id']==args.job]}
        _,audit=gate_masters(plan)
        print(json.dumps({'allOwnershipPassed':audit['allOwnershipPassed'],'selectedCellCount':audit['selectedCellCount'],
            'selectedExpectedClassCount':audit['selectedExpectedClassCount'],
            'allSourceClassesPlanned':plan['preparedJobCount']==PAGE_COUNT and not plan['pendingJobs'],
            'masters':[{'jobId':m['jobId'],'passedOwnership':m['passedOwnership'],'blockers':m['blockers']} for m in audit['masters']]},ensure_ascii=False))
        return
    source=sources(args.check)
    plan=image_jobs(source,args.check,documentation=not(HERE/'manifest.json').exists())
    result={'sourceResourceCount':TOTAL,'decodedNonemptyPositions':TOTAL,'independentRgbaClasses':CLASS_TOTAL,
            'preparedJobs':plan['preparedJobCount'],'pendingJobs':len(plan['pendingJobs'])}
    if not args.source: result=export(source,plan,args.check)
    print(json.dumps(result,ensure_ascii=False))


if __name__=='__main__':
    main()
