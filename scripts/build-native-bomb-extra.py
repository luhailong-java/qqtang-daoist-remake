"""Prepare remaining bomb inventory stills from inert fixed ZIP data.

The source client and PYC are never executed. Root alone generates images and
installs graphics. This converter writes only its isolated batch and two docs.
"""
import argparse
from collections import Counter, defaultdict
import copy
import hashlib
from importlib import util
import io
import json
import math
import struct
from datetime import date, datetime, timezone
from pathlib import Path
import re
import zipfile
from PIL import Image, ImageDraw, __version__ as PILLOW_VERSION
ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / 'assets/native-client-ui/bomb-extra-v1'
DOC = ROOT / 'docs/NATIVE_BOMB_EXTRA_20261129.json'
ARCHIVE = ROOT / '.artifacts/reference-inputs/QQTang-Local-v1.3.4.zip'
ARCHIVE_SHA = 'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7'
PREFIX = 'QQTang-Local/runtime/client-patched/'
EXCLUDED = (18, 19, 24, 65, 93, 94, 95, 96, 97, 98, 99, 100, 101, 102, 103, 104, 124, 126, 138, 139, 142, 158, 240, 254)
TOTAL = 271
CLASS_TOTAL = 271
PAGE_COUNT = 12
# Fill only after actually opening the corresponding decoded contact page.
DESIGNS = {}
VIEWED_PAGES = ()
SOURCE_OBSERVATIONS = {}


def own_module(name, relative):
    spec = util.spec_from_file_location(name, ROOT / relative)
    result = util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result

base = own_module('bomb_frozen_fpack_primitives', 'scripts/build-native-fpack-extra.py')
codec, catalog, fit_base, shared = base.codec, base.catalog, base.fit_base, base.shared
require, sha = base.require, base.sha

def ref(path):
    path = path.resolve(strict=True)
    require(path.is_relative_to(ROOT), 'Bomb reference escaped repository')
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': sha(path.read_bytes())}

def save(path, data, check=False, immutable=False):
    resolved = path.resolve()
    dated_readback = (resolved.parent == (ROOT / 'docs').resolve()
                      and re.fullmatch(r'NATIVE_BOMB_EXTRA_READBACK_[0-9]{8}(?:_[a-z0-9-]+)?\.json', resolved.name))
    require(resolved.is_relative_to(HERE.resolve()) or dated_readback
            or resolved in (DOC.resolve(), DOC.with_suffix('.md').resolve()),
            'Bomb output escaped isolated batch')
    for parent in (path, *path.parents):
        if parent == ROOT:
            break
        require(not parent.exists() or not (parent.is_symlink() or getattr(parent, 'is_junction', lambda: False)()),
                'Bomb output traverses link')
    if check or (immutable and path.exists()):
        require(path.read_bytes() == data, 'Read-only/immutable bomb replay differs: ' + path.name)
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
                'Bomb PNG pixel/mode/extent replay differs')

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
                if values[0] != b'bomb':
                    continue
                require(type(values[1]) is int and type(values[2]) is bytes and type(values[3]) is bytes,
                        'Catalog bomb schema differs')
                numbers.add(values[1])
                output[values[1]].append({'catalogId': key['value'], 'table': analysis['table'], 'rowIndex': row_index,
                    'name': values[2].decode('gbk'), 'description': values[3].decode('gbk'),
                    'sourceArchiveMember': member, 'sourceSha256': sha(raw), 'literalVersion': version,
                    'resourceCategoryField0': 'bomb', 'resourceNumberField1': values[1],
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
        draw.text((left + 5, top + 5), f'C{record["classIndex"]:03} bomb{first["resourceNumber"]} f{first["frameIndex"]}', fill='#244c41')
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
            if '/bomb/' in item['nativePath']:
                existing.add(item['nativePath'])
                excluded.append({'nativePath': item['nativePath'], 'itemId': item['itemId'], 'manifest': ref(path)})
    require(existing == {f'res/uiRes/icon/bomb/bomb{i}.img' for i in EXCLUDED}, 'Existing bomb exclusions changed')
    resources, classes, by_rgba = [], [], {}
    with zipfile.ZipFile(ARCHIVE) as archive:
        restored_member = 'QQTang-Local/runtime/patches/item-resource-index.json'
        restored_raw = archive.read(restored_member)
        require(sha(restored_raw) == 'aaef2410d597a9342ad690d166c164354ac8e96657d9bda9ca3f0235452fe098',
                'Pinned actual restoration index changed')
        restored_document = json.loads(restored_raw)
        restored_rows = restored_document['items']
        restored_rows = [r for r in restored_rows if r['category'] == 'bomb']
        catalog_path = ROOT / 'references/qqtang-item-data/catalog.json'
        require(sha(catalog_path.read_bytes()) == '115930d870aeb74280e22548d85211f996087443cfb81f3c16aa199572c2db9f',
                'Pinned extracted catalog changed')
        extracted_rows = [r for r in json.loads(catalog_path.read_bytes())['items'] if r['category'] == 'bomb']
        fields = ('item_id', 'category', 'resource_id', 'name', 'description', 'installed_files')
        require(len(restored_rows) == len(extracted_rows) == 295
                and [[r[k] for k in fields] for r in restored_rows] == [[r[k] for k in fields] for r in extracted_rows],
                'Actual restoration six-field tuples differ from extracted catalog')
        restored_by_number = {r['resource_id']: r for r in restored_rows}
        require(len(restored_by_number) == 295, 'Duplicate restoration resource number')
        index = archive.read(PREFIX + 'data/object.idx')
        package_size = archive.getinfo(PREFIX + 'data/object.pkg').file_size
        packed = [r['path'].replace(chr(92), '/').casefold() for r in codec.reader.parse_index(index, package_size)['entries']]
        require(not any(p.startswith('res/uires/icon/bomb/') for p in packed), 'Unexpected bomb package mirrors')
        semantics, coverage = catalog_evidence(archive)
        entries = []
        for member in archive.namelist():
            match = re.fullmatch(re.escape(PREFIX) + r'res/uiRes/icon/bomb/bomb([0-9]+)\.img', member)
            if match:
                entries.append((int(match.group(1)), member))
        require(len(entries) == len({n for n, _ in entries}) == 295, 'Fixed source bomb census changed')
        for number, member in sorted(entries):
            native = member[len(PREFIX):]
            if native in existing:
                continue
            original = archive.read(member)
            metadata, _ = codec.reader.inspect_dimg(original, metadata_only=True)
            require(metadata['strictDeclaredStructureAccepted'] and metadata['frameCount'] == 1
                    and not metadata['trailingByteLength'], 'Unsupported bomb DIMG source')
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
            require({e['table'] for e in evidence if e['literalVersion'] == 848} == {'itemList', 'commodityList'},
                    'Missing actual848 explicit bomb catalog binding')
            actual_tuple = restored_by_number[number]
            require(actual_tuple['category'] == 'bomb' and actual_tuple['resource_id'] == number
                    and native in actual_tuple['installed_files']
                    and any(e['literalVersion'] == 848 and e['table'] == 'itemList'
                            and e['catalogId'] == actual_tuple['item_id'] and e['name'] == actual_tuple['name']
                            and e['description'] == actual_tuple['description'] for e in evidence),
                    'Actual inventory tuple/installed path differs from literal848 catalog binding')
            resources.append({'nativePath': native, 'resourceNumber': number, 'sourceArchiveMember': member,
                'sourceLoose': True, 'sourcePacked': False, 'sourceSha256': sha(original), 'sourceBytes': len(original),
                'metadata': metadata, 'positions': positions, 'catalogSemanticEvidence': evidence,
                'actualRestorationTuple': actual_tuple,
                'scope': 'Inventory still of bubble skin only; no world bubble animation, timing, or attachment inference'})
    require(len(resources) == TOTAL and len(classes) == CLASS_TOTAL
            and all(len(r['positions']) == 1 and not r['positions'][0]['empty'] for r in resources),
            'Remaining271 resource/271unique bomb census changed')
    numbers = {r['resourceNumber'] for r in resources}
    for record in coverage:
        record['remainingResourceNumbersCovered'] = sorted(numbers & set(record['allCategoryResourceNumbers']))
        record['remainingResourceCoverageCount'] = len(record['remainingResourceNumbersCovered'])
    require([c['remainingResourceCoverageCount'] for c in coverage][1::2] == [TOTAL, TOTAL],
            'Actual848 bomb catalog version coverage changed')
    contacts = [source_contact(classes[start:start + 24], HERE / f'source-contact-{start // 24 + 1:02}.png', check,
                               7 if start == 264 else 6) for start in range(0, CLASS_TOTAL, 24)]
    source = {'schemaVersion': 1, 'id': 'native-bomb-extra-v1', 'sourceArchive': ref(ARCHIVE),
        'excludedExisting24': excluded, 'sourceResourceCount': TOTAL, 'declaredFramePositions': TOTAL,
        'decodedNonemptyPositions': TOTAL, 'independentRgbaClasses': CLASS_TOTAL,
        'resources': resources, 'uniqueRgbaClasses': classes, 'sourceContacts': contacts, 'catalogVersionCoverage': coverage,
        'actualRestorationIndex': {'sourceArchiveMember': restored_member, 'sha256': sha(restored_raw),
            'extractedCatalog': ref(catalog_path), 'sixFieldsVerifiedForAll295': list(fields),
            'categoryRows': 295, 'remainingRows': TOTAL, 'sourceCodeExecuted': False},
        'sourcePackageIndexAudit': {'sourceArchiveMember': PREFIX + 'data/object.idx', 'sourceIndexSha256': sha(index),
            'sourcePackageByteLength': package_size, 'familyPackedPathCount': 0, 'actualIndexParsed': True},
        'sourceGeometryDistribution': {'pixelModes': dict(Counter(str(r['metadata']['frames'][0]['pixelMode']) for r in resources)),
            'fullyOpaqueUniqueClasses': sum(c['sourceFullyOpaque'] for c in classes), 'fullyOpaquePositions': sum(c['sourceFullyOpaque'] * len(c['positions']) for c in classes)},
        'sourceAliasClasses': [c for c in classes if len(c['positions']) > 1],
        'aliasPolicy': 'Only exact size+complete RGBA alias; original offsets remain per position; semantic evidence retained per source',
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
            require(int(key) not in descriptions, 'Duplicate actual observed bomb design')
            descriptions[int(key)] = text
        pages += part['actuallyViewedSourcePages']
    pages = sorted(set(pages))
    require(all(1 <= n <= PAGE_COUNT for n in pages), 'Invalid observed bomb page')
    require(all(index // 24 + 1 in pages and isinstance(text, str) and text for index, text in descriptions.items()),
            'Each bomb design requires its actually opened source page')
    return descriptions, pages


def image_jobs(source, check=False, documentation=True):
    descriptions, viewed = designs()
    by_number = {r['resourceNumber']: r for r in source['resources']}
    style = [ROOT / 'references/image/current-20261127/01-mail-event.png',
             ROOT / 'references/image/current-20261127/team-ui-v2.png']
    purposes = ['用户指定邮件UI：玉绿象牙白暖金颜色、细腻金玉木绢材质；不复制UI文字或夜景人物',
                '用户指定组队UI：圆润Q版细描边、云纹金玉小物的材质和完成度；不复制框架、文案或头像']
    ready, pending = [], []
    for page, start in enumerate(range(0, CLASS_TOTAL, 24), 1):
        classes = source['uniqueRgbaClasses'][start:start + 24]
        missing = [c['classIndex'] for c in classes if c['classIndex'] not in descriptions]
        if missing:
            pending.append({'jobId': f'bomb-{page:02}', 'sourceClassesAwaitingActualViewAndDesign': missing})
            continue
        require(page in viewed, 'Bomb contact was not actually opened')
        columns, rows = (7, 1) if page == PAGE_COUNT else (6, 4)
        cells, clauses = [], []
        for slot, record in enumerate(classes):
            index = record['classIndex']; position = record['positions'][0]; number = position['resourceNumber']
            own_design = descriptions[index]
            aliases = [by_number[p['resourceNumber']] for p in record['positions']]
            evidence = [e for r in aliases for e in r['catalogSemanticEvidence']]
            cells.append({'cellIndex': slot, 'row': slot // columns, 'column': slot % columns,
                'classIndex': index, 'resourceNumber': number, 'nativePath': position['nativePath'],
                'sourceFrameIndex': 0, 'observedOwnDesign': own_design,
                'sourceFullyOpaque': record['sourceFullyOpaque'], 'catalogEvidence': evidence,
                'sourceNativeAliases': [{'nativePath': r['nativePath'], 'resourceNumber': r['resourceNumber'],
                                        'sourceSha256': r['sourceSha256']} for r in aliases]})
            clauses.append(f'第{slot+1}格（第{slot//columns+1}行第{slot%columns+1}列，bomb{number}）：{own_design}')
        prompt = (f'为原创游戏“灵葫大作战”绘制道家Q版泡泡皮肤库存小物图集，精确{columns}列×{rows}行，行优先共{len(cells)}格。'
            '每格是一件完整独立的原创糖泡或灵玉小物，逐格外形、材质与配件必须不同，不用同一颗球仅换色复制。'
            '前两张为用户指定风格参考：邮件/组队的玉绿、象牙白、暖金与朱砂桃粉点缀，细腻手绘，柔和明暗，圆润大形，清楚小尺寸轮廓。'
            '第三张为本页真实原生库存图接触表，仅参考每格物件类别、几何、数量、方向、可见配件关系；旧像素画法、品牌、原IP人物、源中文字与英文不照搬。'
            '所有拟人表情与动物形象均独立原创Q版；逐格注明有脸才画脸，无脸不擅自加五官，非球形物件不强改成球。'
            '这批只画库存静帧小物，不画人物手持场景，不制作世界泡泡动作、时序或挂点。'
            '每件完整轮廓整体约占本格宽高55%，四边至少40像素真实Alpha0，邻格至少48像素连续透明走廊；眼耳、叶、柄、细绳、封口与独立配件全部完整在本格，不跨格不截断。'
            '整张图物件外侧真正RGBA透明；禁白底、黑底、彩色全页雾底、棋盘、网格、编号、文字、标签、水印和额外展示者。'
            '泡壁允许指定的半透明细节，主体仍清楚，背景和格间真实Alpha0；不画漫过整格的光晕。\n' + '\n'.join(clauses))
        references = [*style, HERE / f'source-contact-{page:02}.png']
        details = []
        for image, purpose in zip(references, [*purposes, '实际源语义/数量/方向；拼图所含原图逐张见sourceReferenceCompositeMembers'], strict=True):
            detail = {**ref(image), 'absolutePath': str(image.resolve()), 'purpose': purpose}
            sidecar = Path(str(image) + '.source.json')
            if sidecar.exists():
                detail['sourceRecord'] = ref(sidecar)
                detail['originRecord'] = json.loads(sidecar.read_bytes())
            details.append(detail)
        job_id = f'bomb-{page:02}'
        job = {'schemaVersion':1, 'id':job_id, 'grid':{'columns':columns,'rows':rows,'order':'row-major'},
            'subjectCount':len(cells), 'emptyCellIndices':[], 'cells':cells,
            'motherFile':f'assets/native-client-ui/bomb-extra-v1/mother-{job_id}-v1.png',
            'sourceRecords':ref(HERE/'source-records.json'), 'sourceContract':ref(HERE/'source-contract.json'),
            'observedDesigns':ref(HERE/('designs-observed.json' if page <= 6 else f'designs-observed-page-{page:02}.json')),
            'references':details,
            'sourceReferenceCompositeMembers':json.loads(Path(str(references[-1])+'.source.json').read_bytes())['members'],
            'sourceContactActuallyViewedOn':'2026-11-27', 'sameCategoryAcceptedReferenceFound':False,
            'sameCategoryReferenceStatus':'Existing24 bubble-skin inventory candidates remain visualAccepted=false; no same-category user acceptance found; actual source geometry only',
            'input':{'prompt':prompt,'referenced_image_paths':[str(q.resolve()) for q in references],'transparent_background':True},
            'generationPerformed':False, 'requestedRawMarginPixels':40, 'visibleThreshold':8,
            'raw24pxOr48pxShortfallMustRemainWarning':True, 'completeOwnershipCellsOnly':True,
            'packagingMayAddTransparentPaddingOnly':True, 'sourceAlphaUsedToMaskOwnArt':False,
            'notWorldAnimationOrAttachment':True}
        save_json(HERE/f'imagegen-job-{job_id}.json',job,check,immutable=True)
        save(HERE/f'prompt-{job_id}-v1.txt',(prompt+'\n').encode('utf8'),check,immutable=True)
        ready.append(job)
    plan={'schemaVersion':1,'id':source['id'],'sourceRecords':ref(HERE/'source-records.json'),
        'resourceCount':TOTAL,'positions':TOTAL,'independentRgbaClasses':CLASS_TOTAL,
        'preparedJobCount':len(ready),'expectedTotalJobs':PAGE_COUNT,'jobs':ready,'pendingJobs':pending,
        'sourceContactsActuallyViewedPages':viewed,
        'route':'Root builtin image_gen only; request preparation is not generation evidence',
        'nativeRuntimeVerified':False,'visualAccepted':False,'worldArtOrAttachmentCompleted':False}
    save_json(HERE/'imagegen-jobs.json',plan,check)
    if documentation:
        document(source,plan,check=check)
    return plan


def document(source, plan, manifest=None, check=False):
    exported=manifest['convertedNativeResourceCount'] if manifest else 0
    value={'schemaVersion':1,'id':source['id'],'sourceRecords':ref(HERE/'source-records.json'),
        'sourceContract':ref(HERE/'source-contract.json'),'sourceResources':TOTAL,'sourcePositions':TOTAL,
        'uniqueSourceRgbaClasses':CLASS_TOTAL,'sourceContactsActuallyViewedPages':plan['sourceContactsActuallyViewedPages'],
        'preparedJobs':plan['preparedJobCount'],'expectedJobs':PAGE_COUNT,'nativeCandidatesExported':exported,
        'originalProgramsExecuted':False,'nativeRuntimeVerified':False,'visualAccepted':False,
        'worldArtOrAttachmentCompleted':False,'fullGameArtComplete':False}
    if manifest:
        value.update({'manifest':ref(HERE/'manifest.json'),'rawWarningCount':manifest['rawWarningCount'],
            'nativeClipAudit':manifest['nativeClipAudit'],'verifiedUpstreamGenerationRecords':manifest['verifiedUpstreamGenerationRecords'],
            'reportedUpstreamGenerationCountIncludingEdits':manifest['reportedUpstreamGenerationCountIncludingEdits'],
            'verifiedUpstreamGenerationRecordCount':manifest['verifiedUpstreamGenerationRecordCount'],
            'upstreamGenerationRecordsWithoutDisclosedCount':manifest['upstreamGenerationRecordsWithoutDisclosedCount'],
            'actualBatchGenerationRecords':manifest['actualBatchGenerationRecords'],
            'reportedBatchGenerationCountIncludingEdits':manifest['reportedBatchGenerationCountIncludingEdits'],
            'builtinSubmissionAccounting':manifest['builtinSubmissionAccounting'],
            'actualMotherViewRecords':manifest['actualMotherViewRecords'],
            'referenceInputs':manifest['referenceInputs'],'previews':manifest['previews'],
            'minimalRealImageRepairClasses':manifest['minimalRealImageRepairClasses']})
    save_json(DOC,value,check)
    coverage = [(r['literalVersion'], r['table'], r['remainingResourceCoverageCount']) for r in source['catalogVersionCoverage']]
    lines=['# 道家Q版泡泡皮肤库存候选准备','',
        '固定QQTang-Local v1.3.4 ZIP源bomb295条，排除inventory-v1旧24后271资源、271非空单帧、271独立完整RGBA。没有真别名；旧24不改。',
        '全为loose；实际object.idx解析没有包内镜像。mode3共233，mode8共38；原尺寸、像素mode、raw offset、empty标志和全部非pixel字节保持。',
        f'实际catalog表覆盖（版本、表、剩余资源数）：{coverage}。仅按实际category+resourceNumber tuple绑定，未执行源代码/PYC或任何客户端程序。',
        '逐页实际打开源接触表后逐格设计新的道家Q版泡泡库存小物。原同类24件仍为待用户视觉审核的候选；没有同类已验收引用，不将库存图计作世界动画。',
        f'源接触表实际查看页：{plan["sourceContactsActuallyViewedPages"]}；准备请求{plan["preparedJobCount"]}/{PAGE_COUNT}；实际原生导出{exported}/{TOTAL}。',
        '完整母图/完整矩形RGBA归属保留并重拼核对；真实3px归属带不得含Alpha≥8，24px留白/48px走廊不足仍WARN；只加24px实际Alpha0，不键色、不擦低Alpha、不借原Alpha蒙皮。',
        '库存静帧不等于世界泡泡动作、原时序、挂点或实际客户端；这些及用户视觉、整款美术完成均未验。','', '## 参考图','',
        '每次实际生成前，root须打开所选请求input内三张真实输入；下列清单按成图目标列出绝对路径、用途及拼图原图。原F盘参考经字节不变拷贝，原绝对路径与SHA保存在source.json。','']
    if manifest:
        lines += [f'本批实际导出 {exported} 路径；来源独立RGBA {CLASS_TOTAL}，原生独立RGBA以manifest核验值为准。本批12张真实返回母图／{manifest["builtinSubmissionAccounting"]["successfulHostImageReturnCount"]}次成功返回，另有{manifest["builtinSubmissionAccounting"]["knownFailedToolSubmissionCount"]}次已记录的失败工具提交，已知工具提交总数{manifest["builtinSubmissionAccounting"]["knownToolSubmissionCount"]}；失败的模型端计数未披露，总模型生成数保持null。另连同旧24排除依据核验的全上游共{manifest["verifiedUpstreamGenerationRecordCount"]}份生成记录，其中{len(manifest["upstreamGenerationRecordsWithoutDisclosedCount"])}份历史记录未披露调用数，全上游调用总数保持null，不能计作本批新生成。raw留白/走廊等WARN {manifest["rawWarningCount"]} 项均保留。',
            f'原生Alpha≥8裁切 {manifest["nativeClipAudit"]["visibleAlpha8PixelsClipped"]}；Alpha1–7重采样尾部裁切 {manifest["nativeClipAudit"]["lowAlpha1To7PixelsClipped"]}，按每个原生位置计数；全母图和完整RGBA格未擦除。',
            '实际参考输入、各母图/修稿/原native/decoded/完整raw格/pad格和交付接触表逐图清单：`assets/native-client-ui/bomb-extra-v1/reference-inputs.json`。用户视觉与客户端运行验收仍false。','']
    for canonical_job in plan['jobs']:
        job, _ = checked_request(canonical_job)
        lines += [f'### {job["motherFile"]}', '']
        for entry in job['references']:
            origin=entry.get('originRecord',{})
            original=origin.get('originAbsolutePath') or origin.get('sourceAbsolutePath') or origin.get('absoluteOriginalPath')
            lines.append(f'- `{entry["absolutePath"]}` — {entry["purpose"]}'+(f'；原图 `{original}`' if original else ''))
        lines+=['- 拼图所含原图：']+[f'  - `{entry["absolutePath"]}`（bomb{entry["resourceNumber"]}）' for entry in job['sourceReferenceCompositeMembers']]+['']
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
    path = ROOT / request['motherFile']
    require(path.resolve().is_relative_to(HERE.resolve()) and path.suffix == '.png', 'Bomb mother escaped batch')
    if not path.is_file():
        return None, None, []
    generation_path = Path(str(path) + '.generation.json')
    generation = json.loads(generation_path.read_bytes())
    master = ref(path)
    require(generation['file'] == master['file'] and generation['sha256'] == master['sha256']
            and generation.get('tool') == 'image_gen.imagegen' and generation.get('route') == 'builtin'
            and generation.get('art_source') == 'host_image' and generation.get('generationCount') == 1,
            'Bomb actual host-image identity differs')
    submission = ROOT / generation['submission']['file']
    require(ref(submission) == generation['submission'], 'Actual submission SHA differs')
    submitted = json.loads(submission.read_bytes())['input']
    require(submitted == request['input'] and submitted.get('transparent_background') is True,
            'Actual bomb input differs from selected immutable request')
    if request.get('minimalRealImageRepair'):
        provenance = json.loads((ROOT / request['sourceProvenance']['file']).read_bytes())
        crop_ref = {'file': provenance['file'], 'sha256': provenance['sha256']}
        require(generation.get('editedFrom') == crop_ref,
                'Actual minimal repair generation must explicitly retain its input crop edit lineage')
    with Image.open(path) as actual:
        require(actual.mode == 'RGBA' and min(actual.size) >= 512
                and list(actual.size) == generation['nativeSize'], 'Bomb mother mode/extent differs')
        image = actual.copy()
    evidence = shared.evidence({'generationRecord': ref(generation_path), 'sourceRecord': ref(request_path)})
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
    require(columns * rows == len(request['cells']), 'Every ownership grid cell must have one explicit source binding')
    nominal_x = [image.width * i // columns for i in range(columns + 1)]
    nominal_y = [image.height * i // rows for i in range(rows + 1)]
    cuts_x, cuts_y = nominal_x, nominal_y
    row_x = None
    if policy:
        require(policy['master'] == origin['master'] and policy['actualSize'] == list(image.size),
                'Bomb ownership policy refers to another mother')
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
    for slot, mapping in enumerate(request['cells']):
        row, col = divmod(slot, columns)
        rect = (row_x[row][col], cuts_y[row], row_x[row][col + 1], cuts_y[row + 1])
        picture = image.crop(rect)
        replay.paste(picture, (rect[0], rect[1]))  # Exact completeRGBA, never mask/composite.
        plane = picture.getchannel('A')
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
    require(len(original_mothers) == len(full_jobs), 'Original bomb requests must use distinct mother files')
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
        require(re.fullmatch(r'bomb-[A-Za-z0-9-]+', request['id']), 'Invalid isolated repair identity')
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
            require(evidence.setdefault(record['file'], record) == record, 'Conflicting bomb evidence')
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
        for record in verified + shared.evidence({'sourceRecord': request['sourceProvenance']}):
            require(evidence.setdefault(record['file'], record) == record, 'Conflicting minimal repair evidence')
    return cells, {'schemaVersion': 1, 'id': 'native-bomb-extra-v1', 'masters': reports,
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
                draw.text((x + 5, top + 4), f'bomb{item["resourceNumber"]} native1x +2x', fill=ink)
                sheet.paste(picture, (x + 5, top + 40), picture)
                sheet.paste(large, (x + 83, top + 22), large)
                draw.text((x + 5, top + 172), f'{picture.width}x{picture.height} off={frame["frameOffset"]}', fill=ink)
        path = HERE / f'contact-native-light-dark-{start // 24 + 1:02}.png'
        save_png(path, sheet, check)
        contacts.append(ref(path))
    return contacts


def actual_mother_reviews(audit):
    """Bind operator view records to the exact returned mothers, not approval."""
    records = []
    for mother in audit['masters']:
        path = HERE / 'mother-reviews' / f'{mother["jobId"]}-{mother["master"]["sha256"][:12]}.json'
        require(path.is_file(), 'Actual mother still awaits explicit image review: ' + mother['jobId'])
        review = json.loads(path.read_bytes())
        def exact_identity(value, expected):
            return {k: value.get(k) for k in ('file', 'sha256')} == expected
        require(exact_identity(review['mother'], mother['master'])
                and exact_identity(review['generationRecord'], mother['generationRecord'])
                and exact_identity(review['request'], mother['imagegenRequest'])
                and review['actuallyOpenedWith'] == 'tools.view_image'
                and review['visualAccepted'] is False and review['nativeRuntimeVerified'] is False,
                'Actual mother review refers to another image/request or relabels acceptance')
        require([(c['classIndex'], c['resourceNumber']) for c in review['cells']]
                == [(c['classIndex'], c['resourceNumber']) for c in mother['cells']],
                'Actual mother review source bindings differ')
        selected = {c['classIndex'] for c in mother['cells'] if c['selectedForNative']}
        require(all(b.get('classIndex') is not None and b['classIndex'] not in selected
                    for b in review.get('semanticBlockers', [])),
                'Selected bomb class still has a semantic review blocker')
        records.append(ref(path))
    return records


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
            'sameCategoryReferenceStatus': '旧24件泡泡皮肤仍为待用户审核候选；无同类已验收引用'}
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
    output = {'schemaVersion': 1, 'id': 'native-bomb-extra-v1-actual-reference-inputs',
        'selectedGenerationRequests': ref(HERE / 'selected-generation-requests.json') if (HERE/'selected-generation-requests.json').exists() else None,
        'referenceJobs': [jobs[key] for key in sorted(jobs)], 'nativeImages': images,
        'deliveryContacts': contacts, 'referenceComposites': [composites[key] for key in sorted(composites)],
        'snapshotPolicy': 'Actual image inputs are repository snapshots. Each snapshot source record retains its original user F-drive absolute path and exact byte SHA; historical old references are not relabelled as current inputs.',
        'worldArtOrAttachmentCompleted': False, 'nativeRuntimeVerified': False, 'visualAccepted': False}
    path = HERE / 'reference-inputs.json'
    save_json(path, output, check)
    return ref(path)


def export(source, plan, check=False):
    require(plan['preparedJobCount'] == PAGE_COUNT and not plan['pendingJobs'], 'All271 actual observed bomb designs required')
    cells, audit = gate_masters(plan)
    require(audit['allOwnershipPassed'] and len(cells) == CLASS_TOTAL,
            'Real bomb gate blockers: ' + json.dumps([{'jobId': m['jobId'], 'blockers': m['blockers']}
                for m in audit['masters'] if m['blockers']], ensure_ascii=False))
    save_json(HERE / 'master-grid-audit.json', audit, check)
    evidence_graph = ref(HERE / 'master-grid-audit.json')
    # Preserve every complete original ownership crop, including the old cells
    # superseded by a minimal repair; raw mothers themselves are never rewritten.
    for mother in audit['masters']:
        with Image.open(ROOT / mother['master']['file']) as image:
            reassembled = Image.new('RGBA', image.size)
            for record in mother['cells']:
                rectangle = tuple(record['sourceRectLTRB'])
                picture = image.crop(rectangle)
                path = HERE / 'raw-ownership' / mother['jobId'] / f'class-{record["classIndex"]:03}.png'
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
                    'Bomb nonpixel bytes changed')
            inspected, _ = codec.reader.inspect_dimg(encoded, metadata_only=True)
            expected = copy.deepcopy(original['metadata'])
            expected['sha256'] = sha(encoded)
            expected['frames'][0]['encodedPixelSha256'] = sha(encoded[begin:end])
            require(inspected == expected and len(decoded) == 1 and decoded[0][0] == native,
                    'Bomb metadata/full structure differs')
            picture = decoded[0][1]
            require(picture.getchannel('A').getextrema()[1] >= 8, 'Native frame has no visible paint')
            # No minimum-Alpha requirement: an observed opaque source subject
            # or self-contained scene may correctly remain an opaque native tile.
            key = (picture.size, sha(picture.tobytes()))
            require(index in by_class_output or key not in unique, 'Independent bomb classes collapsed')
            require(by_class_output.setdefault(index, key) == key, 'Original true alias output differs')
            unique.add(key)
            patch, png = HERE / 'patch' / original['nativePath'], HERE / 'decoded' / f'bomb{original["resourceNumber"]}-00.png'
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
                'verifiedPaintEvidenceFiles': sorted({r['file']: r for r in (
                    ref(raw_path), ref(raw_provenance), ref(painted_path), ref(provenance),
                    ref(source_png), ref(Path(str(source_png) + '.source.json')),
                    origin['master'], origin['generationRecord'], origin['imagegenRequest'])}.values(),
                    key=lambda r: r['file']),
                'verifiedPaintEvidenceGraph': evidence_graph,
                'evidenceScope': 'Direct actual per-resource lineage files plus complete shared SHA-bound upstream graph; transitive records are checked per mother and retained centrally instead of duplicated in every item',
                'technicalFormatVerified': True, 'nonpixelSourceBytesPreserved': True,
                'nativeEncodedRoundTripVerified': True, 'sourceFrameOrderPreserved': True,
                'sourceAlphaReused': False, 'sourcePixelsReused': False,
                'nativeRuntimeVerified': False, 'visualAccepted': False, 'accepted': False})
    generation_records = [r for r in audit['verifiedPaintEvidenceFiles'] if r['file'].endswith('.png.generation.json')]
    batch_generation_records = [r for r in generation_records if (ROOT / r['file']).is_relative_to(HERE)]
    disclosed_counts = [(r, json.loads((ROOT / r['file']).read_bytes()).get('generationCount'))
                        for r in generation_records]
    unknown_counts = [r for r, count in disclosed_counts if type(count) is not int or count < 1]
    known_count = sum(count for _, count in disclosed_counts if type(count) is int and count >= 1)
    failures = []
    for path in sorted(HERE.glob('failed-generation-attempts-*.json')):
        attempt = json.loads(path.read_bytes())
        require(attempt.get('tool') == 'image_gen.imagegen' and attempt.get('returnedImages') == 0
                and attempt.get('modelSideGenerationCount') is None
                and isinstance(attempt.get('jobs'), list) and attempt['jobs']
                and all(isinstance(j.get('job'), str) and isinstance(j.get('error'), str)
                        for j in attempt['jobs']), 'Failed builtin attempt accounting schema differs')
        failures.append({'record': ref(path), 'knownFailedToolSubmissionCount': len(attempt['jobs']),
                         'returnedImageCount': 0, 'modelSideGenerationCount': None})
    failed_count = sum(r['knownFailedToolSubmissionCount'] for r in failures)
    manifest = {'schemaVersion': 1, 'id': source['id'], 'scope': '271 bubble-skin inventory-only stills from271 independent sourceRGBA classes; no world/timing/attachment inference',
        'sourceContract': ref(HERE / 'source-contract.json'), 'sourceRecords': ref(HERE / 'source-records.json'),
        'imagegenJobs': ref(HERE / 'imagegen-jobs.json'), 'items': items,
        'convertedNativeResourceCount': TOTAL, 'sourcePositions': TOTAL, 'independentSourceRgbaClasses': CLASS_TOTAL,
        'selectedMasterAtlasCount': len({origin['master']['file'] for _, origin in cells.values()}),
        'originalAtlasCount': PAGE_COUNT, 'minimalRealImageRepairClasses': audit['minimalRepairClasses'],
        'verifiedUpstreamGenerationRecords': generation_records,
        'verifiedUpstreamGenerationRecordCount': len(generation_records),
        'reportedUpstreamGenerationCountIncludingEdits': None if unknown_counts else known_count,
        'reportedUpstreamKnownGenerationCount': known_count,
        'upstreamGenerationRecordsWithoutDisclosedCount': unknown_counts,
        'actualBatchGenerationRecords': batch_generation_records,
        'reportedBatchGenerationCountIncludingEdits': sum(json.loads((ROOT / r['file']).read_bytes())['generationCount']
                                                         for r in batch_generation_records),
        'builtinSubmissionAccounting': {'successfulHostImageReturnCount': len(batch_generation_records),
            'successfulToolSubmissionCount': len(batch_generation_records),
            'knownFailedToolSubmissionCount': failed_count,
            'knownToolSubmissionCount': len(batch_generation_records) + failed_count,
            'actualModelSideTotalGenerationCount': None,
            'failedSubmissionRecords': failures,
            'scope': 'Successful host returns and known tool submissions only; failures disclose no model-side generation accounting. Never infer a total model generation count from success images.'},
        'generationCountScope': 'Legacy reportedBatchGenerationCountIncludingEdits counts successful host image returns only, not all submissions or model-side generations. Full upstream count also reaches historical records through source/exclusion records and remains null when undisclosed.',
        'masterGridAudit': ref(HERE / 'master-grid-audit.json'),
        'actualMotherViewRecords': actual_mother_reviews(audit),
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
                      ('ownership-cuts.json', 'ownershipCuts'), ('cell-repairs.json', 'cellRepairSelection')):
        if (HERE / name).exists():
            manifest[key] = ref(HERE / name)
    manifest['referenceInputs'] = actual_reference_report(items, manifest['previews'], audit, check)
    save_json(HERE / 'manifest.json', manifest, check)
    document(source, plan, manifest, check)
    return {'nativeResources': TOTAL, 'nativePositions': TOTAL, 'uniqueNativeRgbaClasses': len(unique),
            'rawWarningCount': manifest['rawWarningCount'], 'nativeClipAudit': manifest['nativeClipAudit'],
            'readOnlyReplay': check, 'manifestSha256': ref(HERE / 'manifest.json')['sha256'], 'actualClientMutated': False}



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



def audit_read(path):
    return json.loads(path.read_bytes())


def direct_dimg(data):
    require(data[:8] == b'QQF\x1aDIMG', 'DIMG signature differs')
    header = struct.unpack_from('<8I', data, 8)
    version, info, count, directions, _, _, canvas_w, canvas_h = header
    require(version in (65536, 65537) and info == 24 and count == directions == 1, 'DIMG structure differs')
    marker, x, y, mode, width, height, unknown = struct.unpack_from('<Iii4I', data, 40)
    require(marker == 0 and mode in (3, 8) and 0 < width <= 4096 and 0 < height <= 4096, 'Frame structure differs')
    pixels = width * height
    end = 68 + pixels * (4 if mode == 8 else 3)
    require(end == len(data), 'DIMG has truncated or unparsed bytes')
    payload = data[68:end]
    if mode == 8:
        picture = Image.frombytes('RGBA', (width, height), payload, 'raw', 'BGRA')
    else:
        rgba = bytearray()
        for packed, opacity in zip(struct.unpack_from('<' + str(pixels) + 'H', payload), payload[2 * pixels:], strict=True):
            rgba.extend((((packed >> 11) & 31) * 255 // 31, ((packed >> 5) & 63) * 255 // 63,
                         (packed & 31) * 255 // 31, (min(32, opacity) * 255 + 16) // 32))
        picture = Image.frombytes('RGBA', (width, height), bytes(rgba))
    return {'headerWords': list(header), 'declaredCanvas': [canvas_w, canvas_h], 'frameOffset': [x, y],
            'pixelMode': mode, 'width': width, 'height': height, 'unknownImageHeaderWord': unknown,
            'payloadStart': 68, 'payloadEnd': end}, picture


def direct_encoded_pixels(picture, mode):
    values = struct.iter_unpack('4B', picture.tobytes())
    if mode == 8:
        return bytes(component for r, g, b, a in values for component in (b, g, r, a))
    colors, alpha = bytearray(), bytearray()
    for r, g, b, a in values:
        packed = ((r * 31 + 127) // 255 << 11) | ((g * 63 + 127) // 255 << 5) | ((b * 31 + 127) // 255)
        colors.extend(struct.pack('<H', packed))
        alpha.append((a * 32 + 127) // 255)
    return bytes(colors + alpha)


def transformed_cell(padded, operation, size):
    """Replay recorded whole-cell affine geometry and count every clipped alpha."""
    scale = operation['uniformScale']
    require(math.isfinite(scale) and scale > 0, 'Invalid uniform transform')
    extent = (math.ceil(padded.width * scale), math.ceil(padded.height * scale))
    require(list(extent) == operation['transformedWholeCellSize'], 'Whole-cell extent differs')
    transformed = padded.convert('RGBa').transform(extent, Image.Transform.AFFINE,
        (1 / scale, 0, 0, 0, 1 / scale, 0), Image.Resampling.BICUBIC).convert('RGBA')
    alpha = transformed.getchannel('A')
    bounds = alpha.point(lambda a: 255 if a >= 8 else 0).getbbox()
    require(bounds is not None and list(bounds) == operation['transformedVisibleAlpha8BBox'], 'Visible transformed bounds differ')
    drawn = (bounds[2] - bounds[0], bounds[3] - bounds[1])
    position = ((size[0] - drawn[0]) // 2 - bounds[0], (size[1] - drawn[1]) // 2 - bounds[1])
    require(list(position) == operation['placementPx'], 'Native placement differs')
    rectangle = (max(0, -position[0]), max(0, -position[1]),
                 min(extent[0], size[0] - position[0]), min(extent[1], size[1] - position[1]))
    require(list(rectangle) == operation['nativeFrameClipSourceRectLTRB'], 'Native clip rectangle differs')
    full, kept = alpha.histogram(), alpha.crop(rectangle).histogram()
    high = sum(full[8:]) - sum(kept[8:])
    low = sum(full[1:8]) - sum(kept[1:8])
    zero = full[0] - kept[0]
    require(high == operation['visibleAlpha8PixelsClipped'] == 0
            and low == operation['lowAlpha1To7PixelsClipped']
            and zero == operation['alphaZeroPixelsOutsideNativeFrame'], 'Actual clipped Alpha counts differ')
    result = Image.new('RGBA', size)
    result.alpha_composite(transformed.crop(rectangle), (max(0, position[0]), max(0, position[1])))
    return result, low


def independent_readback(manifest_sha=None, contacts_viewed=False):
    manifest_path = HERE / 'manifest.json'
    require(manifest_path.exists(), 'Awaiting real271 native export; no manifest exists')
    frozen_sha = sha(manifest_path.read_bytes())
    require(manifest_sha is None or frozen_sha == manifest_sha, 'Pinned manifest SHA differs')
    manifest, source = audit_read(manifest_path), audit_read(HERE / 'source-records.json')
    contract = audit_read(HERE / 'source-contract.json')
    require(contract['items'] == source['resources'], 'Source contract/resources differ')
    require(len(manifest['items']) == len(source['resources']) == len(source['uniqueRgbaClasses']) == 271,
            'Bomb271 census differs')
    archive_path = ROOT / source['sourceArchive']['file']
    with archive_path.open('rb') as stream:
        require(hashlib.file_digest(stream, 'sha256').hexdigest() == ARCHIVE_SHA, 'Pinned source ZIP differs')
    originals = {r['nativePath']: r for r in source['resources']}
    source_unique, native_unique, records, master_cache = set(), set(), [], {}
    clipped_low_total, selected_corridor_count = 0, 0
    with zipfile.ZipFile(archive_path) as archive:
        for item in manifest['items']:
            original = originals[item['nativePath']]
            raw = archive.read(original['sourceArchiveMember'])
            require(sha(raw) == original['sourceSha256'] == item['sourceSha256'], 'Source file SHA differs')
            before, source_picture = direct_dimg(raw)
            patch_path = ROOT / item['file']
            disk = patch_path.read_bytes()
            require(sha(disk) == item['sha256'], 'Native disk SHA differs')
            after, picture = direct_dimg(disk)
            require(before == after and len(raw) == len(disk) and raw[:68] == disk[:68]
                    and raw[before['payloadEnd']:] == disk[after['payloadEnd']:], 'Native metadata/nonpixel bytes differ')
            require(len(item['frames']) == 1, 'Manifest frame count differs')
            frame = item['frames'][0]
            for key in ('width', 'height', 'pixelMode', 'frameOffset'):
                require(frame[key] == after[key], 'Recorded native frame geometry differs')
            png_path = ROOT / frame['file']
            with Image.open(png_path) as png:
                require(png.mode == 'RGBA' and png.size == picture.size and png.tobytes() == picture.tobytes(),
                        'Disk PNG does not equal direct binary decode')
            require(sha(png_path.read_bytes()) == frame['sha256']
                    and sha(picture.tobytes()) == frame['decodedRgbaSha256'], 'Decoded PNG/SHA differs')
            require(picture.getchannel('A').getextrema()[1] >= 8, 'Native has no visible art')
            class_index = original['positions'][0]['classIndex']
            source_class = source['uniqueRgbaClasses'][class_index]
            with Image.open(ROOT / source_class['sourcePng']['file']) as source_png:
                require(source_png.mode == 'RGBA' and source_png.size == source_picture.size
                        and source_png.tobytes() == source_picture.tobytes(), 'ZIP/source PNG exactRGBA differs')
            require(source_class['sourceFullyOpaque'] == item['sourceFullyOpaque']
                    == (source_picture.getchannel('A').getextrema() == (255, 255)), 'Source opacity classification differs')
            source_unique.add((source_picture.size, sha(source_picture.tobytes())))
            native_key = (picture.size, sha(picture.tobytes()))
            require(native_key not in native_unique, 'Distinct classes collapsed')
            native_unique.add(native_key)
            origin = frame['derivedFrom']
            master_path = ROOT / origin['master']['file']
            if master_path not in master_cache:
                require(ref(master_path) == origin['master'], 'Mother SHA differs')
                with Image.open(master_path) as master:
                    require(master.mode == 'RGBA', 'Mother not RGBA')
                    master_cache[master_path] = master.copy()
            master = master_cache[master_path]
            rectangle = tuple(origin['sourceRectLTRB'])
            owned = master.crop(rectangle)
            with Image.open(HERE / 'raw-cells' / f'class-{class_index:03}.png') as raw_cell:
                require(raw_cell.mode == 'RGBA' and raw_cell.size == owned.size and raw_cell.tobytes() == owned.tobytes(),
                        'Complete selected raw cell changed')
            with Image.open(ROOT / origin['file']) as padded:
                require(padded.mode == 'RGBA' and padded.size == (owned.width + 48, owned.height + 48)
                        and padded.crop((24, 24, 24 + owned.width, 24 + owned.height)).tobytes() == owned.tobytes(),
                        'Padded inner completeRGBA differs')
                alpha = padded.getchannel('A')
                for band in ((0, 0, 24, padded.height), (0, 0, padded.width, 24),
                             (padded.width - 24, 0, padded.width, padded.height),
                             (0, padded.height - 24, padded.width, padded.height)):
                    require(alpha.crop(band).getextrema() == (0, 0), 'Padding not actual Alpha0')
                fitted, clipped_low = transformed_cell(padded, frame['operation'], picture.size)
            require(direct_encoded_pixels(fitted, after['pixelMode']) == disk[68:],
                    'Recorded complete-cell affine fit does not produce actual native payload')
            clipped_low_total += clipped_low
            alpha = master.getchannel('A')
            left, top, right, bottom = rectangle
            for band in ((max(0, left - 1), top, min(master.width, left + 2), bottom),
                         (max(0, right - 1), top, min(master.width, right + 2), bottom),
                         (left, max(0, top - 1), right, min(master.height, top + 2)),
                         (left, max(0, bottom - 1), right, min(master.height, bottom + 2))):
                require(alpha.crop(band).getextrema()[1] < 8, 'Visible paint crosses selected3px corridor')
                selected_corridor_count += 1
            request_path = ROOT / origin['imagegenRequest']['file']
            require(ref(request_path) == origin['imagegenRequest'], 'Selected image request SHA differs')
            request = audit_read(request_path)
            matching = [c for c in request['cells'] if c['classIndex'] == class_index]
            require(len(matching) == 1 and matching[0]['resourceNumber'] == item['resourceNumber']
                    and matching[0]['nativePath'] == item['nativePath'], 'Native/request source binding differs')
            records.append({'resourceNumber': item['resourceNumber'], 'classIndex': class_index,
                'nativePath': item['nativePath'], 'native': ref(patch_path), 'decoded': ref(png_path),
                'nativeRgbaSha256': native_key[1], 'geometry': after, 'sourceFullyOpaque': item['sourceFullyOpaque'],
                'wholeCellAffineToActualEncodedPayloadVerified': True, 'only24pxAlpha0Pad': True,
                'actualReferenceInputs': [{'absolutePath': str(Path(p).resolve())} for p in request['input']['referenced_image_paths']],
                'imagegenRequest': ref(request_path)})
    require(len(source_unique) == len(native_unique) == len(records) == 271, 'Independent completeRGBA census differs')
    grid = audit_read(ROOT / manifest['masterGridAudit']['file'])
    original_snapshots, unused_original_snapshots = 0, 0
    for mother in grid['masters']:
        master_path = ROOT / mother['master']['file']
        with Image.open(master_path) as master:
            reassembled = Image.new('RGBA', master.size)
            rectangles, area = [], 0
            for cell in mother['cells']:
                rectangle = tuple(cell['sourceRectLTRB'])
                left, top, right, bottom = rectangle
                require(0 <= left < right <= master.width and 0 <= top < bottom <= master.height,
                        'Ownership rectangle escapes mother')
                require(all(min(right, r[2]) <= max(left, r[0]) or min(bottom, r[3]) <= max(top, r[1]) for r in rectangles),
                        'Ownership cells overlap')
                rectangles.append(rectangle)
                area += (right - left) * (bottom - top)
                path = HERE / 'raw-ownership' / mother['jobId'] / f'class-{cell["classIndex"]:03}.png'
                with Image.open(path) as crop:
                    require(crop.mode == 'RGBA' and crop.size == (right - left, bottom - top)
                            and crop.tobytes() == master.crop(rectangle).tobytes(), 'Saved original ownership crop changed')
                    reassembled.paste(crop, (left, top))
                original_snapshots += 1
                unused_original_snapshots += not cell['selectedForNative']
            require(area == master.width * master.height and reassembled.tobytes() == master.tobytes(),
                    'Saved ownership files fail exact complete mother RGBA reassembly')
    require(manifest['nativeClipAudit']['visibleAlpha8PixelsClipped'] == 0
            and manifest['nativeClipAudit']['lowAlpha1To7PixelsClipped'] == clipped_low_total,
            'Actual aggregate clipped alpha differs')
    verified, expanded, queue = {}, set(), [manifest_path, HERE / 'source-contract.json', HERE / 'source-records.json']
    def visit(value):
        if isinstance(value, dict):
            if isinstance(value.get('file'), str) and isinstance(value.get('sha256'), str):
                path = ROOT / value['file']
                require(path.is_file(), 'Missing referenced file: ' + str(path))
                previous = verified.get(value['file'])
                if previous is None:
                    previous = sha(path.read_bytes())
                    verified[value['file']] = previous
                require(previous == value['sha256'], 'Evidence file SHA differs: ' + str(path))
                if path.suffix == '.json' and path.is_relative_to(HERE):
                    queue.append(path)
            for nested in value.values():
                visit(nested)
        elif isinstance(value, list):
            for nested in value:
                visit(nested)
    while queue:
        path = queue.pop()
        if path not in expanded:
            expanded.add(path)
            visit(audit_read(path))
    contacts = []
    for item in manifest['previews']:
        require(ref(ROOT / item['file']) == item, 'Contact SHA differs')
        contacts.append({**item, 'actualViewAttestedByOperator': contacts_viewed,
                         'lightDarkAndNative1x2xReview': contacts_viewed})
    require(sha(manifest_path.read_bytes()) == frozen_sha, 'Manifest changed during audit')
    return {'schemaVersion': 1, 'id': 'native-bomb-extra-v1-independent-readback',
        'auditedAt': datetime.now(timezone.utc).isoformat(), 'frozenManifest': ref(manifest_path),
        'auditor': ref(Path(__file__).resolve()), 'pillowVersion': PILLOW_VERSION,
        'method': 'Independent direct struct/Pillow DIMG decoding, encoding and affine replay; these audit functions never call project/native decoder, encoder or fit helpers',
        'sourceResources': 271, 'sourceNonemptyPositions': 271, 'sourceUniqueCompleteRgbaClasses': len(source_unique),
        'nativeDiskResources': 271, 'nativeNonemptyPositions': 271, 'nativeUniqueCompleteRgbaClasses': len(native_unique),
        'selectedOwnership3pxBandsChecked': selected_corridor_count, 'completeSavedOwnershipCropsChecked': original_snapshots,
        'unusedOriginalCropsRetainedAndChecked': unused_original_snapshots, 'allSavedMothersReassembledRgbaExactly': True,
        'verifiedEvidenceGraphFileCount': len(verified), 'rawWarningsRetained': manifest['rawWarningCount'],
        'actualAlpha8PixelsClipped': 0, 'actualAlpha1To7PixelsClipped': clipped_low_total,
        'sourceOpaqueSubjectsNotRequiredToHaveTransparentNativePixels': True,
        'allOriginalMetadataAndNonpixelBytesPreserved': True, 'actualBinaryToPngRgbaMatch': True,
        'resources': records, 'contacts': contacts, 'existingFilesModifiedByAudit': False,
        'newImageGenerationByAudit': False, 'originalProgramsExecuted': False, 'providedClientMutated': False,
        'nativeRuntimeVerified': False, 'visualAccepted': False, 'worldArtOrAttachmentCompleted': False,
        'sourceTimingVerified': False, 'fullGameArtComplete': False}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--readback', action='store_true')
    parser.add_argument('--manifest-sha256')
    parser.add_argument('--contacts-viewed', action='store_true')
    parser.add_argument('--write-readback-report', action='store_true')
    parser.add_argument('--verified-on', type=date.fromisoformat,
                        help='Actual independent readback date; not a generation date')
    parser.add_argument('--report-revision',
                        help='New immutable report suffix when an earlier same-day freeze is retained')
    parser.add_argument('--source',action='store_true')
    parser.add_argument('--gate',action='store_true')
    parser.add_argument('--prepare-ownership',action='store_true')
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--job',choices=[f'bomb-{i:02}' for i in range(1,PAGE_COUNT+1)])
    args=parser.parse_args()
    if args.readback:
        require(not(args.source or args.gate or args.prepare_ownership or args.check or args.job), 'Readback cannot mutate/export')
        result = independent_readback(args.manifest_sha256, args.contacts_viewed)
        if args.write_readback_report:
            require(args.manifest_sha256 is not None, 'Dated readback freeze requires explicit actual manifest SHA')
            require(args.verified_on is not None, 'Dated readback freeze requires explicit --verified-on')
            result['verifiedOn'] = args.verified_on.isoformat()
            require(args.report_revision is None or re.fullmatch('[a-z0-9-]+', args.report_revision),
                    'Invalid immutable report revision')
            suffix = '_' + args.report_revision if args.report_revision else ''
            path = ROOT / f'docs/NATIVE_BOMB_EXTRA_READBACK_{args.verified_on.strftime("%Y%m%d")}{suffix}.json'
            require(not path.exists(), 'Frozen dated readback already exists; refuse overwrite')
            save_json(path, result)
        print(json.dumps({k:result[k] for k in ('nativeDiskResources','nativeUniqueCompleteRgbaClasses','allSavedMothersReassembledRgbaExactly','actualAlpha8PixelsClipped','actualAlpha1To7PixelsClipped','verifiedEvidenceGraphFileCount')}, ensure_ascii=False))
        return
    require(not(args.manifest_sha256 or args.contacts_viewed or args.write_readback_report or args.verified_on or args.report_revision), 'Readback flags require --readback')
    require(sum((args.source,args.gate,args.prepare_ownership))<=1,'Choose source, gate or ownership')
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
