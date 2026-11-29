"""Static cladorn body-inventory source contract and immutable host-art requests.

Only this new batch is writable. No source program, GUI, image API, client,
bundle or Git operation is invoked. Missing real artwork never counts complete.
"""
import argparse
from collections import Counter
import copy
import hashlib
from importlib import util
import inspect
from functools import lru_cache
import json
from pathlib import Path
import re
import zipfile

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / 'assets/native-client-ui/cladorn-extra-v1'
PLAN = ROOT / 'docs/NATIVE_CLADORN_EXTRA_20261127.json'
DOC = ROOT / 'docs/NATIVE_CLADORN_EXTRA_20261127.md'
STATUS = HERE / 'native-export-status-20261129.json'
STATUS_DOC = HERE / 'NATIVE_EXPORT_20261129.md'
CATALOG = ROOT / 'references/qqtang-item-data/catalog.json'
PREVIOUS = ROOT / 'assets/native-client-ui/inventory-v1/manifest.json'
spec = util.spec_from_file_location('cladorn_static_helpers', ROOT / 'scripts/build-native-extra-icons.py')
base = util.module_from_spec(spec)
spec.loader.exec_module(base)
base.HERE, base.PLAN, base.DOC = HERE, PLAN, DOC
codec = base.codec
_verified_generation = base.verified_generation
_inspected_mother = base.inspected_mother
_reader_inspect_dimg = codec.reader.inspect_dimg
_native_replace_frames = codec.replace_frames
OPAQUE_SOURCE = {'nativePath': 'res/uiRes/icon/cladorn/cladorn568.img',
    'sha256': 'c6d8fa2b43e379c48888a01d2005bf6a725580563e752fb5eb24e90d529256d3',
    'trailingByteLength': 516, 'trailingBytesSha256': '6ded93a41d14a55d88af0af9b2d3d4324b397927bd9421c1877f8c1c134274e5'}


def immutable(path, content, check=False):
    if path.is_file():
        if path.read_bytes() != content:
            raise ValueError('Issued cladorn reference/job cannot change in place: ' + str(path))
        return
    base.save(path, content, check)


def immutable_json(path, value, check=False):
    immutable(path, (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode('utf-8'), check)


def source_selection(check=False):
    with base.ARCHIVE.open('rb') as stream:
        if hashlib.file_digest(stream, 'sha256').hexdigest() != base.ARCHIVE_SHA:
            raise ValueError('Cladorn fixed ZIP hash differs')
    catalog = json.loads(CATALOG.read_bytes())
    previous = json.loads(PREVIOUS.read_bytes())
    excluded = {i['nativePath'].casefold(): i for i in previous['items']
                if i['nativePath'].casefold().startswith('res/uires/icon/cladorn/')}
    if len(excluded) != 6:
        raise ValueError('Cladorn previous inventory exclusion must contain exactly six paths')
    with zipfile.ZipFile(base.ARCHIVE) as archive:
        raw_index = archive.read(catalog['sourceMember'])
        if base.sha(raw_index) != catalog['sourceMemberSha256'] or catalog['sourceArchiveSha256'] != base.ARCHIVE_SHA:
            raise ValueError('Cladorn restoration catalog differs from fixed ZIP')
        actual_items = {i['item_id']: i for i in json.loads(raw_index)['items']}
        all_paths = {n[len(base.PREFIX):] for n in archive.namelist()
                     if n.startswith(base.PREFIX + 'res/uiRes/icon/cladorn/') and n.lower().endswith('.img')}
        records = []
        for row in sorted((i for i in catalog['items'] if i['category'] == 'cladorn'), key=lambda i: i['resource_id']):
            actual = actual_items[row['item_id']]
            if any(actual[k] != row[k] for k in ('category', 'resource_id', 'name', 'description', 'installed_files')):
                raise ValueError('Cladorn actual catalog item identity differs')
            paths = [p for p in row['installed_files'] if p.startswith('res/uiRes/icon/cladorn/') and p.lower().endswith('.img')]
            if len(paths) != 1 or paths[0] not in all_paths:
                raise ValueError('Cladorn catalog must bind exactly one real inventory path')
            path = paths[0]
            source_sha = base.sha(archive.read(base.PREFIX + path))
            if path.casefold() in excluded:
                if excluded[path.casefold()]['sourceSha256'] != source_sha:
                    raise ValueError('Cladorn old-six source bytes differ')
                continue
            records.append({'nativePath': path, 'category': 'cladorn', 'resourceNumber': row['resource_id'],
                'itemId': row['item_id'], 'sourceName': row['name'], 'sourceDescription': row['description'],
                'catalogRecord': row, 'sourceSha256': source_sha})
        if len(all_paths) != 365 or len(records) != 359 or len({r['nativePath'] for r in records}) != 359:
            raise ValueError('Cladorn source must close over 365 minus old six equals 359 paths')
        if {r['nativePath'].casefold() for r in records} | set(excluded) != {p.casefold() for p in all_paths}:
            raise ValueError('Cladorn explicit catalog paths do not close over original inventory')
    selection = {'schemaVersion': 1, 'scope': '359 remaining cladorn body-outfit inventory icons only',
        'catalog': base.ref(CATALOG), 'alreadyPreparedInventoryManifest': base.ref(PREVIOUS),
        'sourceArchiveRestorationIndex': {'member': catalog['sourceMember'], 'sha256': catalog['sourceMemberSha256']},
        'originalNativePathCount': 365, 'excludedAlreadyPreparedCount': 6,
        'excludedNativePaths': sorted(i['nativePath'] for i in excluded.values()), 'resources': records,
        'worldAnimationIncluded': False, 'sourceOfficialAuthenticity': catalog['officialOriginalAuthenticity'],
        'crossCategoryCapArtworkReuseAllowed': False,
        'oldInventorySixAreCandidatesUnlessSeparatelyAccepted': True}
    base.save_json(HERE / 'source-selection.json', selection, check)
    return selection


def source_metadata(raw, native_path, output=False):
    opaque = native_path == OPAQUE_SOURCE['nativePath']
    if opaque and not output and base.sha(raw) != OPAQUE_SOURCE['sha256']:
        raise ValueError('Cladorn opaque-source exact original hash differs')
    metadata, _ = _reader_inspect_dimg(raw, metadata_only=True, reference_only_version65537_suffix=opaque)
    if opaque:
        if (metadata['version'], metadata['parsedByteLength'], metadata['trailingByteLength'], metadata['trailingBytesSha256']) != (
                65537, 4712, OPAQUE_SOURCE['trailingByteLength'], OPAQUE_SOURCE['trailingBytesSha256']):
            raise ValueError('Cladorn exact bounded declared-frame/suffix contract differs')
        if metadata['strictDeclaredStructureAccepted'] or metadata['strictCompleteContainerAccepted']:
            raise ValueError('Cladorn opaque suffix must never be relabeled a complete-format acceptance')
    elif not metadata['strictDeclaredStructureAccepted'] or metadata['trailingByteLength']:
        raise ValueError('Unknown cladorn native framing/suffix is not accepted')
    return metadata


@lru_cache(None)
def opaque_original():
    with zipfile.ZipFile(base.ARCHIVE) as archive:
        raw = archive.read(base.PREFIX + OPAQUE_SOURCE['nativePath'])
    if base.sha(raw) != OPAQUE_SOURCE['sha256']:
        raise ValueError('Cladorn pinned opaque source changed')
    source_metadata(raw, OPAQUE_SOURCE['nativePath'])
    return raw


def exact_opaque_envelope(data):
    raw = opaque_original()
    return len(data) == len(raw) == 5228 and data[:68] == raw[:68] and data[4712:] == raw[4712:]


def bounded_native_inspect(data, **kwargs):
    if exact_opaque_envelope(data):
        kwargs['reference_only_version65537_suffix'] = True
    return _reader_inspect_dimg(data, **kwargs)


def preserved_opaque_replace_frames(original, pictures):
    if base.sha(original) != OPAQUE_SOURCE['sha256']:
        return _native_replace_frames(original, pictures)
    metadata = source_metadata(original, OPAQUE_SOURCE['nativePath'])
    if set(pictures) != {0} or pictures[0].size != (43, 27):
        raise ValueError('Cladorn568 replacement must exactly cover its one 43x27 declared frame')
    frame = metadata['frames'][0]
    encoded = codec.encode_pixels(pictures[0], frame['pixelMode'])
    if len(encoded) != 4644 or (frame['pixelDataOffset'], frame['pixelByteLength']) != (68, 4644):
        raise ValueError('Cladorn568 bounded pixel extent differs')
    output = original[:68] + encoded + original[4712:]
    if not exact_opaque_envelope(output):
        raise ValueError('Cladorn568 header/version/offset/opaque tail changed')
    after = source_metadata(output, OPAQUE_SOURCE['nativePath'], output=True)
    expected = copy.deepcopy(metadata)
    expected['sha256'] = base.sha(output)
    expected['frames'][0]['encodedPixelSha256'] = base.sha(encoded)
    if after != expected:
        raise ValueError('Cladorn568 metadata outside pixel SHA changed')
    return output, metadata, [(after['frames'][0], codec.decode_native_frame(output, after['frames'][0]))]


def prepare_sources(selection, check=False):
    package_path, index_path = ROOT / '.artifacts/reference-inputs/object.pkg', ROOT / '.artifacts/reference-inputs/object.idx'
    package, index = package_path.read_bytes(), index_path.read_bytes()
    packed = {e['path'].replace(chr(92), '/').casefold(): e for e in codec.reader.parse_index(index, len(package))['entries']}
    records, classes, by_pixels = [], [], {}
    with zipfile.ZipFile(base.ARCHIVE) as archive:
        if archive.read(base.PREFIX + 'data/object.pkg') != package or archive.read(base.PREFIX + 'data/object.idx') != index:
            raise ValueError('Cladorn package/index copies differ from ZIP')
        for chosen in selection['resources']:
            path = chosen['nativePath']
            raw = archive.read(base.PREFIX + path)
            if base.sha(raw) != chosen['sourceSha256']:
                raise ValueError('Cladorn source SHA differs')
            if path.casefold() in packed:
                packed_raw, _ = codec.reader.unpack_resource(package, packed[path.casefold()])
                if packed_raw != raw:
                    raise ValueError('Cladorn loose/package mirror differs')
            metadata = source_metadata(raw, path)
            positions = []
            for frame in metadata['frames']:
                position = {'nativePath': path, 'frameIndex': frame['index'], 'empty': frame['empty'],
                    'frameOffset': frame.get('frameOffset'), 'classIndex': None}
                if not frame['empty']:
                    picture = codec.decode_native_frame(raw, frame)
                    key = (picture.size, base.sha(picture.tobytes()))
                    if key not in by_pixels:
                        class_index = len(classes)
                        by_pixels[key] = class_index
                        png = HERE / 'source-decoded' / f'class-{class_index:03}.png'
                        base.save_png(png, picture, check)
                        classes.append({'classIndex': class_index, 'size': list(picture.size),
                            'decodedRgbaSha256': key[1], 'sourcePng': base.ref(png),
                            'sourceAlphaExtrema': list(picture.getchannel('A').getextrema()), 'positions': []})
                    position['classIndex'] = by_pixels[key]
                    classes[position['classIndex']]['positions'].append(position.copy())
                positions.append(position)
            records.append({**chosen, 'sourceArchiveMember': base.PREFIX + path, 'sourceLoose': True,
                'sourcePacked': path.casefold() in packed, 'declaredFramePositions': metadata['frameCount'],
                'decodedNonemptyPositions': sum(not f['empty'] for f in metadata['frames']),
                'metadata': metadata, 'positions': positions,
                'sourceOpaqueSuffixPreservationRequired': path == OPAQUE_SOURCE['nativePath']})
        body_path = 'object/cladorn/cladorn5_stand.img'
        body_raw = archive.read(base.PREFIX + body_path)
        if base.sha(body_raw) != '3b68a23bebf40d318cc3e6cd8e0fa2480c52cf17ed9e3d58fa5921978fd562c3':
            raise ValueError('Cladorn5 independent body reference differs')
        body_meta, _ = codec.reader.inspect_dimg(body_raw, metadata_only=True)
        body_frame = body_meta['frames'][1]
        body_png = HERE / 'source-body-supplements/cladorn5-stand-001.png'
        base.save_png(body_png, codec.decode_native_frame(body_raw, body_frame), check)
        body_evidence = {'schemaVersion': 1, 'nativePath': body_path, 'sourceArchiveMember': base.PREFIX + body_path,
            'sourceSha256': base.sha(body_raw), 'metadata': body_meta, 'selectedFrameIndex': 1,
            'selectedFrame': body_frame, 'sourcePng': base.ref(body_png),
            'purpose': 'cladorn5 inventory is a cross-category old cap52 byte collision; this item-owned declared body frame supplies body type/direction/tail geometry only',
            'worldAnimationExported': False, 'sourceProgramsExecuted': False}
        base.save_json(HERE / 'source-body-supplements/cladorn5-body-evidence.json', body_evidence, check)
    source = {'schemaVersion': 1, 'sourceArchive': base.ref(base.ARCHIVE), 'sourcePackage': base.ref(package_path),
        'sourceIndex': base.ref(index_path), 'selection': base.ref(HERE / 'source-selection.json'),
        'resources': records, 'uniqueRgbaClasses': classes, 'sourceContacts': [],
        'sourceResourceCount': len(records), 'declaredFramePositions': sum(r['declaredFramePositions'] for r in records),
        'decodedNonemptyPositions': sum(r['decodedNonemptyPositions'] for r in records), 'independentRgbaClasses': len(classes),
        'bodyGeometrySupplements': [base.ref(HERE / 'source-body-supplements/cladorn5-body-evidence.json')],
        'sourceOpaqueSuffixContract': OPAQUE_SOURCE, 'sourceOpaqueSuffixSemanticsVerified': False,
        'sourceProgramsExecuted': False, 'catalogMerchandiseIdMappingInferred': False,
        'sourceAlphaUsedToMaskOwnArt': False, 'nativeTimingVerified': False,
        'visualAccepted': False, 'nativeRuntimeVerified': False}
    if (source['sourceResourceCount'], source['declaredFramePositions'], source['decodedNonemptyPositions'],
            source['independentRgbaClasses']) != (359, 359, 359, 359):
        raise ValueError('Cladorn independently measured source census differs')
    if Counter(r['metadata']['version'] for r in records) != {65536: 315, 65537: 44} or Counter(
            f['pixelMode'] for r in records for f in r['metadata']['frames']) != {3: 315, 8: 44}:
        raise ValueError('Cladorn DIMG version/mode census differs')
    base.save_json(HERE / 'source-records.json', source, check)
    return source


def page_layouts(count):
    """Exact grids, no unpainted placeholders; retain early 24-cell pages."""
    layouts = {25: (5, 5), 24: (6, 4), 21: (7, 3), 20: (5, 4), 18: (6, 3),
               16: (4, 4), 15: (5, 3), 14: (7, 2), 12: (4, 3), 10: (5, 2),
               9: (3, 3), 8: (4, 2), 6: (3, 2), 4: (2, 2), 3: (3, 1), 2: (2, 1), 1: (1, 1)}
    preferred = (24, 25, 21, 20, 18, 16, 15, 14, 12)
    @lru_cache(None)
    def partition(left):
        if not left:
            return ()
        choices = []
        for size in preferred:
            if size <= left:
                tail = partition(left - size)
                if tail is not None:
                    choices.append((size, *tail))
        return min(choices, key=lambda v: (len(v), tuple(preferred.index(n) for n in v))) if choices else None
    sizes = partition(count)
    if sizes is None:
        if count in layouts:
            sizes = (count,)
        else:
            raise ValueError('Cladorn complete source classes cannot fit selected exact grids')
    return [(size, *layouts[size]) for size in sizes]


def prepare_groups(source, check=False):
    by_path = {r['nativePath']: r for r in source['resources']}
    groups, start = [], 0
    for page, (size, columns, rows) in enumerate(page_layouts(source['independentRgbaClasses']), 1):
        classes = source['uniqueRgbaClasses'][start:start + size]
        start += size
        displayed = copy.deepcopy(classes)
        for cls in displayed:
            if any(p['nativePath'] == 'res/uiRes/icon/cladorn/cladorn5.img' for p in cls['positions']):
                cls['sourcePng'] = base.ref(HERE / 'source-body-supplements/cladorn5-stand-001.png')
                with Image.open(ROOT / cls['sourcePng']['file']) as image:
                    cls['size'] = list(image.size)
        contact = base.contact(displayed, HERE / 'job-source-contacts' / f'cladorn-{page:02}.png', check, columns)
        cells = []
        for slot, cls in enumerate(classes):
            records = [by_path[p['nativePath']] for p in cls['positions']]
            first = records[0]
            bindings = [{k: r[k] for k in ('nativePath', 'itemId', 'category', 'resourceNumber', 'sourceName')}
                        for r in records]
            cells.append({'slot': slot, 'classIndex': cls['classIndex'],
                **{k: first[k] for k in ('nativePath', 'itemId', 'category', 'resourceNumber', 'sourceName')},
                'sourceSize': cls['size'], 'sourceDecodedRgbaSha256': cls['decodedRgbaSha256'],
                'sourcePositions': cls['positions'], 'sourceCatalogBindings': bindings})
        groups.append({'jobId': f'cladorn-{page:02}', 'sourceContact': contact,
            'sourceContactOriginals': [{**cls['sourcePng'], 'classIndex': cls['classIndex'],
                'purpose': 'item-owned body frame geometry supplement' if 'source-body-supplements/' in cls['sourcePng']['file']
                    else 'actual complete inventory source frame; geometry/type/direction only'} for cls in displayed],
            'grid': {'columns': columns, 'rows': rows, 'cellCount': size, 'order': 'row-major'}, 'cells': cells})
    if start != source['independentRgbaClasses']:
        raise ValueError('Cladorn grouping lost or duplicated source classes')
    base.save_json(HERE / 'source-job-groups.json', {'schemaVersion': 1, 'groups': groups}, check)
    return groups


def style_references():
    refs, origins = [], []
    for path in [ROOT / 'references/image/current-20261127/01-mail-event.png',
                 ROOT / 'references/image/current-20261127/team-ui-v2.png',
                 HERE / 'references/character-calligrapher-style.png']:
        reference = base.ref(path)
        sidecar = Path(str(path) + '.source.json')
        origin = json.loads(sidecar.read_bytes())
        if (origin['file'], origin['sha256']) != (reference['file'], reference['sha256']):
            raise ValueError('Cladorn actual style snapshot differs from origin evidence')
        refs.append(reference)
        origins.append({'snapshot': reference, 'sourceRecord': base.ref(sidecar),
            'sourceAbsolutePath': origin['sourceAbsolutePath'], 'purpose': origin['role']})
    return refs, origins


def prepare_jobs(source, groups, check=False, issue_through=15):
    jobs, pending = [], []
    for page, group in enumerate(groups, 1):
        job_id = group['jobId']
        semantic_path = HERE / 'semantic-parts' / (job_id + '.json')
        if page > issue_through or not semantic_path.is_file():
            pending.append(job_id)
            continue
        notes = json.loads(semantic_path.read_bytes())
        if notes['jobId'] != job_id or set(notes['classes']) != {str(c['classIndex']) for c in group['cells']}:
            raise ValueError('Cladorn semantic page must exactly cover actual complete source classes')
        if notes.get('actualSourceContactOpened') is not True or notes.get('sourceContact') != group['sourceContact']:
            raise ValueError('Cladorn page needs its actual source-contact image observation and exact reference')
        columns, rows, count = (group['grid'][k] for k in ('columns', 'rows', 'cellCount'))
        prompt = (f'为原创游戏《灵葫大作战》画道家Q版高清手绘身体装扮库存母图，精确{columns}列×{rows}行，'
            f'恰好{count}件完整独立服饰，横向逐行顺序，无空位或占位图。'
            '这是身体衣装/盔甲/袍裙/玩偶服/围巾等库存，不是帽子或头饰；不能把衣服画成道冠或面具。'
            '每格只画所指定的衣装本体与完整袖、领、下摆、鞋脚、尾、披风及配套组件；'
            '只有条目明确指定才用全新Q版无身份示范小身体，不复制原角色脸或原IP，不自行增加人头、头饰、场景或武器。'
            '附件1邮件与附件2组队图参考玉绿象牙白暖金、朱砂桃粉点缀的精细圆润道家Q手绘，'
            '绢、棉绒、皮革、玉、金属按物件分别表现，不把不同服饰统一成同款白绿袍。'
            '附件3只参考原创Q人物大头短身比例、宽松衣料和细腻手绘完成度，不复制参考人物身份或整张图。'
            '附件4是本页实际原件类型/方向/组合参照，旧蓝框、影子、商标、旧IP及像素线条不照搬，不复制源RGB/Alpha。'
            '全部重新原创设计，每个编号保持自己的服装种类、主色关系和功能，不用一件通用道袍填满不同格。'
            '真正RGBA透明PNG，主体外Alpha0；不画纸底、白底、灰底、彩雾、棋盘、光晕、格线、标签、数字、字母、水印。'
            '每件完整居中缩入本格，四边尽量至少24px真透明，相邻件尽量48px真透明走廊；'
            '长袖、裙摆、肩甲、裙边、手足、垂带、尾巴、翅与分离小件不能跨格或截断。不画世界动作连续帧。\n\n')
        cells = []
        for cell in group['cells']:
            note = notes['classes'][str(cell['classIndex'])]
            if not note.get('sourceVisualObservation') or not note.get('ownArtworkRequest'):
                raise ValueError('Every cladorn class needs an actual visual observation and individual body-outfit design')
            cells.append({**cell, **note})
            prompt += (f'第{cell["slot"] + 1}格（行{cell["slot"] // columns + 1}列{cell["slot"] % columns + 1}，'
                       f'cladorn资源{cell["resourceNumber"]}）：{note["ownArtworkRequest"]}\n')
        prompt_path = HERE / 'prompts' / (job_id + '.txt')
        immutable(prompt_path, prompt.encode('utf-8'), check)
        styles, origins = style_references()
        refs = [*styles, group['sourceContact']]
        if len(refs) > 5:
            raise ValueError('Builtin image tool accepts at most five actual reference images')
        actual_input = {'prompt': prompt, 'referenced_image_paths': [str((ROOT / r['file']).resolve()) for r in refs],
            'transparent_background': True}
        job = {'schemaVersion': 1, 'jobId': job_id, 'category': 'cladorn', 'grid': group['grid'],
            'motherOutput': (HERE / ('mother-' + job_id + '-v1.png')).relative_to(ROOT).as_posix(),
            'generationRecordOutput': (HERE / ('mother-' + job_id + '-v1.png.generation.json')).relative_to(ROOT).as_posix(),
            'prompt': base.ref(prompt_path), 'referencesInActualAttachmentOrder': refs, 'styleSnapshotSources': origins,
            'sourceSemanticPage': base.ref(semantic_path), 'cells': cells, 'input': actual_input,
            'transparentBackground': True, 'minimumTransparentMarginPx': 24, 'visibleAlphaGateThreshold': 8,
            'worldAnimationIncluded': False, 'sourceOnly': True, 'modelInvokedByThisScript': False,
            'crossCategoryCapArtworkReuseAllowed': False, 'outerCanvasExceptionsAllowed': False}
        path = HERE / ('imagegen-job-' + job_id + '.json')
        immutable_json(path, job, check)
        jobs.append({'jobId': job_id, **base.ref(path), 'cellCount': count, 'toolInputField': 'input'})
    base.save_json(HERE / 'generation-jobs.json', {'schemaVersion': 1, 'sourceRecords': base.ref(HERE / 'source-records.json'),
        'jobs': jobs, 'readyJobCount': len(jobs), 'plannedJobCount': len(groups), 'pendingSemanticPages': pending,
        'plannedCellCounts': [g['grid']['cellCount'] for g in groups], 'jobInputsImmutableAfterFirstIssue': True,
        'sourceOnly': True, 'nativeWorldAnimationIncluded': False, 'modelInvokedByThisScript': False}, check)
    return [json.loads((ROOT / row['file']).read_bytes()) for row in jobs]


def request_reference_plan(groups, jobs, check=False):
    styles, origins = style_references()
    issued = {j['jobId']: j for j in jobs}
    records, lines = [], ['# cladorn逐页请求参考图', '',
        '以下是固定请求所需的真实图片输入建议；只有实际生成记录才能证明已提交，不把准备清单冒称调用证据。', '']
    for group in groups:
        references = []
        for reference, origin in zip(styles, origins, strict=True):
            references.append({**reference, 'absolutePath': str((ROOT / reference['file']).resolve()),
                'purpose': origin['purpose'], 'sourceAbsolutePath': origin['sourceAbsolutePath'],
                'snapshotSourceRecord': origin['sourceRecord']})
        reference = group['sourceContact']
        references.append({**reference, 'absolutePath': str((ROOT / reference['file']).resolve()),
            'purpose': '本页实际身体衣装类型/方向/组合与完整组件；不复制旧IP或源RGB/Alpha',
            'compositeContainsOriginalImages': [{**picture,
                'absolutePath': str((ROOT / picture['file']).resolve())} for picture in group['sourceContactOriginals']]})
        job = issued.get(group['jobId'])
        record = {'jobId': group['jobId'], 'grid': group['grid'], 'referencesInRequiredAttachmentOrder': references,
            'immutableRequest': base.ref(HERE / ('imagegen-job-' + job['jobId'] + '.json')) if job else None,
            'suggestedMotherOutputAbsolutePath': str((HERE / ('mother-' + group['jobId'] + '-v1.png')).resolve()),
            'actualGenerationSubmissionClaimed': False}
        records.append(record)
        lines.extend([f'## {group["jobId"]}', '', '目标成图：`' + record['suggestedMotherOutputAbsolutePath'] + '`', ''])
        for ref in references:
            lines.append('- `' + ref['absolutePath'] + '`：' + ref['purpose'])
            if ref.get('sourceAbsolutePath'):
                lines.append('  逐字节来源原路径：`' + ref['sourceAbsolutePath'] + '`')
            if ref.get('compositeContainsOriginalImages'):
                lines.append('  该拼图实际所含原图：')
                lines.extend('  - `' + image['absolutePath'] + '`：' + image['purpose'] for image in ref['compositeContainsOriginalImages'])
        lines.append('')
    base.save_json(HERE / 'request-reference-plan.json', {'schemaVersion': 1, 'capturedOn': '2026-11-27',
        'plannedRequests': records, 'actualSubmissionEvidence': False,
        'sameCategoryAlreadyAcceptedOutfitsFound': False, 'previousSixAreUnacceptedCandidates': True,
        'actualImageGenerationInvokedByConverter': False}, check)
    base.save(HERE / 'REQUEST_REFERENCE_IMAGES.md', ('\n'.join(lines) + '\n').encode('utf-8'), check)


def source_stage(check=False, issue_through=15):
    frozen_source = check or any(HERE.glob('imagegen-job-*.json'))
    all_original_requests_issued = all((HERE / f'imagegen-job-cladorn-{page:02}.json').is_file()
                                      for page in range(1, 16))
    replay_requests = check or all_original_requests_issued
    if all_original_requests_issued and issue_through < 15:
        raise ValueError('All 15 original requests are already issued; cannot truncate the frozen request index')
    source = prepare_sources(source_selection(frozen_source), frozen_source)
    if source['sourceResourceCount'] != 359:
        raise ValueError('Cladorn source must contain all 359 remaining native resources')
    groups = prepare_groups(source, frozen_source)
    jobs = prepare_jobs(source, groups, replay_requests, issue_through)
    request_reference_plan(groups, jobs, replay_requests)
    plan = {'schemaVersion': 1, 'capturedOn': '2026-11-27',
        'sourceRecords': base.ref(HERE / 'source-records.json'), 'sourceSelection': base.ref(HERE / 'source-selection.json'),
        'generationJobs': base.ref(HERE / 'generation-jobs.json'), 'originalNativePaths': 365, 'excludedOldInventory': 6,
        'sourceResources': source['sourceResourceCount'], 'declaredFramePositions': source['declaredFramePositions'],
        'nonemptyPositions': source['decodedNonemptyPositions'], 'independentSourceRgbaClasses': source['independentRgbaClasses'],
        'sourceVersionCounts': dict(Counter(str(r['metadata']['version']) for r in source['resources'])),
        'sourcePixelModeCounts': dict(Counter(str(f['pixelMode']) for r in source['resources'] for f in r['metadata']['frames'])),
        'plannedJobs': len(groups), 'readyJobs': len(jobs), 'sourceOnly': True,
        'stage': 'source and immutable request preparation; actual returned artwork counted separately',
        'sourceOpaqueSuffixContract': OPAQUE_SOURCE, 'sourceOpaqueSuffixSemanticsVerified': False,
        'bodyGeometrySupplements': source['bodyGeometrySupplements'],
        'nativeExported': False, 'crossCategoryCapArtworkReuseAllowed': False, 'visualAccepted': False,
        'nativeRuntimeVerified': False, 'worldAnimationIncluded': False, 'fullGameArtComplete': False}
    base.save_json(PLAN, plan, replay_requests)
    base.save(DOC, ('# cladorn身体装扮库存：静态源与真实出图请求\n\n'
        f'原365路径明确排除旧inventory六件，剩359资源；{source["declaredFramePositions"]}帧位置、'
        f'{source["decodedNonemptyPositions"]}非空帧、{source["independentRgbaClasses"]}独立完整RGBA，'
        '仅同本批尺寸+逐RGBA相同的真别名共享自有原画。实际catalog itemId/category/resourceNumber/installed_files与ZIP原索引逐项核验，'
        '不按文件数字猜商品ID，不把cladorn5与cap52的跨类别旧字节碰撞当作复用头饰许可；'
        'cladorn5联系图实际使用其自身stand第1帧无头身体补充几何，原库存错图仍完整留证。'
        'cladorn568含516字节未知尾缀，仅精确原SHA/尾SHA匹配时作有界声明帧参考解码，'
        '严格完整容器/尾缀语义/运行认可仍false，后续原版本和尾字节完整保留，不删尾或改版本。\n\n'
        f'当前{len(groups)}页源联系图，{len(jobs)}页已有不可变实际input；未生成不计完成。'
        '每页实际输入为当前mail、当前team、人物服装参考、本页源contact四张，按用途分别记录；'
        '实际调用前Root仍须重新打开匹配四张并原样提交input。源contact只管实际类型、方向和组合，旧IP全部原创重设。'
        '未找到可直接复用且已验收的同类完整库存；旧inventory六件仍作为候选，不冒称验收资源。\n\n'
        '只做身体装扮库存静图，不代表世界角色动作；不执行原程序/GUI，不调用图像模型，不改Git/client/bundle或旧冻结批。'
        '严格export将保留size/mode/rawOffset/非像素字节、真实Alpha分布、真3px切界、完整raw/pad逐RGBA和磁盘回读；'
        '无真实原画时保持未导出、未验收。\n\n'
        '[每页请求的绝对参考路径、用途和拼图所含原图](../assets/native-client-ui/cladorn-extra-v1/REQUEST_REFERENCE_IMAGES.md)\n').encode('utf-8'), replay_requests)
    return source, groups, jobs



def verified_generation(job):
    """Verify the exact immutable host input, never infer hidden model settings."""
    mother_ref, generation_ref, generation = _verified_generation(job)
    base.ref(ROOT / job['prompt']['file'], job['prompt']['sha256'])
    submission = generation['submission']
    submitted = json.loads((ROOT / base.ref(ROOT / submission['file'], submission['sha256'])['file']).read_bytes())
    if submitted['input'] != job['input']:
        raise ValueError('Actual cladorn host parameters differ from the complete immutable job input')
    if (generation.get('tool'), generation.get('route'), generation.get('actualModel'), generation.get('actualQuality')) != (
            'image_gen.imagegen', 'builtin', None, None):
        raise ValueError('Cladorn requires its actual builtin host record with undisclosed model/quality kept null')
    if 'actualModel' not in generation or 'actualQuality' not in generation:
        raise ValueError('Cladorn actual model/quality evidence must be explicitly recorded as unknown')
    if generation.get('submittedParameters') != {'model': None, 'quality': None, 'transparent_background': True}:
        raise ValueError('Cladorn generation record must distinguish undisclosed model/quality from actual transparency input')
    with Image.open(ROOT / mother_ref['file']) as mother:
        if (mother.format, mother.mode, list(mother.size), list(mother.getchannel('A').getextrema())
            if mother.mode == 'RGBA' else None) != (
                'PNG', 'RGBA', generation['nativeSize'], generation['alphaExtrema']):
            raise ValueError('Actual cladorn mother PNG/RGBA geometry/alpha differs from its real record')
        if (generation.get('width'), generation.get('height'), generation.get('format'), generation.get('mode')) != (
                mother.width, mother.height, 'PNG', 'RGBA'):
            raise ValueError('Cladorn generation width/height/format/mode declarations differ from its actual PNG')
    return mother_ref, generation_ref, generation



def inspect_mother(job):
    # The frozen generic inspector has no npack outer-edge exceptions. It keeps
    # every raw RGBA sample, chooses only real Alpha8 three-pixel empty cuts,
    # rejects any visible ownership edge contact, and proves full reassembly.
    entries, audit = _inspected_mother(job)
    for cut in audit['ownershipCuts']:
        cut['rawRequested48PxCorridorWarning'] = not cut['requested48PixelCorridorAchieved']
    if any(c['rawRequested48PxCorridorWarning'] for c in audit['ownershipCuts']):
        audit['artworkWarnings'].append('raw-requested-48px-intercell-corridor-not-achieved-true-3px-cut-retained')
    mother = ROOT / audit['mother']['file']
    with Image.open(mother) as image:
        histogram = image.getchannel('A').histogram()
    audit.update({'alphaHistogram256': histogram, 'alpha0Pixels': histogram[0],
        'alpha1To7Pixels': sum(histogram[1:8]), 'alpha8To199Pixels': sum(histogram[8:200]),
        'alpha200To255Pixels': sum(histogram[200:]), 'rawBackgroundNotAssumedAllAlpha0': True,
        'outerEdgeExceptionsAllowed': False, 'backgroundKeyingPerformed': False,
        'largestComponentSelectionPerformed': False, 'visibleAlphaGateThreshold': 8})
    return entries, audit



def gate_implementation_id():
    frozen = base.ref(ROOT / 'scripts/build-native-extra-icons.py')['sha256']
    own = inspect.getsource(verified_generation) + inspect.getsource(inspect_mother)
    return base.sha((frozen + '\n' + own).encode('utf-8'))



def audit_mothers(jobs, check=False, output_path=None):
    gate_id = gate_implementation_id()
    contracts = [{'jobId': job['jobId'], **base.ref(HERE / ('imagegen-job-' + job['jobId'] + '.json'))}
                 for job in jobs]
    output_path = output_path or HERE / 'master-grid-audit.json'
    reusable = {}
    cache_paths = list(dict.fromkeys([output_path, HERE / 'master-grid-audit.json', HERE / 'repair-grid-audit.json']))
    if not check:
        for cache_path in cache_paths:
            if not cache_path.is_file():
                continue
            previous = json.loads(cache_path.read_bytes())
            previous_contracts = {row['jobId']: row for row in previous.get('sourceJobContracts', [])}
            for row in previous.get('items', []):
                reusable.setdefault(row['jobId'], []).append((previous.get('gateImplementationSha256'),
                    previous_contracts.get(row['jobId']), row))
    records = []
    for job, contract in zip(jobs, contracts, strict=True):
        missing = [name for name in ('motherOutput', 'generationRecordOutput') if not (ROOT / job[name]).is_file()]
        record = {'jobId': job['jobId'], 'missingOutputFields': missing,
                  'nativeWorldAnimationIncluded': False, 'visualAccepted': False, 'nativeRuntimeVerified': False}
        if missing:
            record.update({'state': 'awaiting-real-host-generation', 'passed': False})
        else:
            try:
                mother, generation, _ = verified_generation(job)
            except (ValueError, KeyError, OSError) as exc:
                record.update({'state': 'invalid-generation-evidence', 'passed': False, 'failure': str(exc),
                               'mother': base.ref(ROOT / job['motherOutput']),
                               'generationRecord': base.ref(ROOT / job['generationRecordOutput'])})
            else:
                cached = next((row for prior_gate, prior_contract, row in reusable.get(job['jobId'], [])
                    if prior_gate == gate_id and prior_contract == contract and
                    row.get('state') in ('technical-gate-passed', 'requires-real-host-image-edit') and
                    row.get('mother') == mother and row.get('generationRecord') == generation), None)
                if cached is not None:
                    # Submission, attachments and actual PNG metadata were
                    # reverified above. Reuse only the unchanged raw geometry
                    # measurement; --check deliberately never uses this cache.
                    records.append(copy.deepcopy(cached))
                    continue
                try:
                    _, measured = inspect_mother(job)
                    record.update({'state': 'technical-gate-passed', **measured})
                except (ValueError, KeyError, OSError) as exc:
                    record.update({'state': 'requires-real-host-image-edit', 'passed': False, 'failure': str(exc),
                                   'mother': base.ref(ROOT / job['motherOutput']),
                                   'generationRecord': base.ref(ROOT / job['generationRecordOutput'])})
            if record['state'] != 'technical-gate-passed':
                try:
                    with Image.open(ROOT / job['motherOutput']) as image:
                        if image.mode == 'RGBA':
                            hist = image.getchannel('A').histogram()
                            record.update({'alphaExtrema': list(image.getchannel('A').getextrema()),
                                'alphaHistogram256': hist, 'alpha0Pixels': hist[0], 'alpha1To7Pixels': sum(hist[1:8]),
                                'alpha8To199Pixels': sum(hist[8:200]), 'alpha200To255Pixels': sum(hist[200:]),
                                'rawBackgroundNotAssumedAllAlpha0': True})
                except (ValueError, OSError) as exc:
                    record['imageDiagnosticFailure'] = str(exc)
        records.append(record)
    report = {'schemaVersion': 1, 'capturedOn': '2026-11-29', 'items': records,
        'gateImplementationSha256': gate_id, 'sourceJobContracts': contracts,
        'plannedJobCount': len(jobs), 'returnedJobCount': sum(not r['missingOutputFields'] for r in records),
        'passedJobCount': sum(r['passed'] for r in records), 'allOwnershipPassed': all(r['passed'] for r in records),
        'actualVisibleAlphaThreshold': 8, 'minimumInternalEmptyCutGutterPx': 3,
        'rawRequestedMarginPx': 24, 'rawRequestedIntercellCorridorPx': 48,
        'outerCanvasExceptionsAllowed': False, 'failedOriginalMothersPreserved': True,
        'pixelCodeBackgroundKeyingPermitted': False, 'visualAccepted': False, 'nativeRuntimeVerified': False,
        'fullGameArtComplete': False}
    base.save_json(output_path, report, check)
    return report



def fix_registry():
    path = HERE / 'fix-generation-jobs.json'
    return json.loads(path.read_bytes())['jobs'] if path.is_file() else []


def repair_choices():
    choices, pending = {}, [(p, json.loads(p.read_bytes())) for p in sorted((HERE / 'repair-request-selections').glob('*.json'))]
    while pending:
        remaining, progressed = [], False
        for path, row in pending:
            prior = choices.get(row['paintJobId'])
            if row.get('supersedesRequest') != (prior['request'] if prior else None):
                remaining.append((path, row))
                continue
            base.ref(ROOT / row['request']['file'], row['request']['sha256'])
            choices[row['paintJobId']] = {**row, 'selectionRecord': base.ref(path)}
            progressed = True
        if not progressed:
            raise ValueError('Cladorn repair choices have a conflicting/missing explicit predecessor')
        pending = remaining
    return choices


def validate_repairs(jobs):
    originals = {j['jobId']: j for j in jobs}
    fixes = {}
    for fix in fix_registry():
        original = originals[fix['repairsJobId']]
        if fix['jobId'] in fixes or not re.fullmatch(re.escape(original['jobId']) + '-fix-[0-9]{2}', fix['jobId']):
            raise ValueError('Cladorn repair duplicate/unknown identity')
        if json.loads((HERE / ('imagegen-job-' + fix['jobId'] + '.json')).read_bytes()) != fix:
            raise ValueError('Cladorn repair registry differs from its immutable issued request')
        if fix['cells'] != original['cells'] or fix['grid'] != original['grid']:
            raise ValueError('Cladorn repair changed source classes, slots or grid')
        actual_refs = fix['referencesInActualAttachmentOrder']
        if not 1 <= len(actual_refs) <= 5 or fix['input']['referenced_image_paths'] != [
                str((ROOT / row['file']).resolve()) for row in actual_refs]:
            raise ValueError('Cladorn repair exceeds five actual image inputs or attachment order differs')
        for reference in actual_refs:
            base.ref(ROOT / reference['file'], reference['sha256'])
        if (fix['originalFailedMother'], fix['originalGenerationRecord']) != (
                base.ref(ROOT / original['motherOutput']), base.ref(ROOT / original['generationRecordOutput'])):
            raise ValueError('Cladorn repair differs from its actual initial output')
        initial_ref = fix['initialFailureAudit']
        initial_path = ROOT / base.ref(ROOT / initial_ref['file'], initial_ref['sha256'])['file']
        initial = json.loads(initial_path.read_bytes())['actualInitialMotherMeasurement']
        if (initial['mother'], initial['generationRecord']) != (fix['originalFailedMother'], fix['originalGenerationRecord']):
            raise ValueError('Cladorn repair initial measurement differs from its actual original mother')
        target = fix.get('actualEditTargetMother', fix['originalFailedMother'])
        if fix['referencesInActualAttachmentOrder'][0] != target:
            raise ValueError('Cladorn real edit target must be first actual image input')
        if fix.get('priorActualFailedRepairJob'):
            prior_ref = fix['priorActualFailedRepairJob']
            prior = json.loads((ROOT / base.ref(ROOT / prior_ref['file'], prior_ref['sha256'])['file']).read_bytes())
            if target != base.ref(ROOT / prior['motherOutput']):
                raise ValueError('Cladorn repeated repair does not target its actual preceding return')
        for correction in fix.get('semanticCorrections', []):
            matches = [c for c in original['cells'] if c['classIndex'] == correction['classIndex']]
            if len(matches) != 1 or matches[0]['slot'] + 1 != correction['slot'] or matches[0]['nativePath'] != correction['nativePath']:
                raise ValueError('Cladorn semantic correction ordinal/class/native binding differs')
        fixes[fix['jobId']] = fix
    for paint_id, choice in repair_choices().items():
        fix = fixes[choice['fixJobId']]
        if fix['repairsJobId'] != paint_id or choice['request'] != base.ref(HERE / ('imagegen-job-' + fix['jobId'] + '.json')):
            raise ValueError('Cladorn explicit selected repair differs from immutable request')
    return fixes


def semantic_review(job, required=False):
    if not job.get('semanticCorrections'):
        return None
    path = HERE / 'semantic-repair-reviews' / (job['jobId'] + '.json')
    if not path.is_file():
        if required:
            raise ValueError('Cladorn semantic correction needs actual returned-image review')
        return None
    row = json.loads(path.read_bytes())
    if (row.get('actualReturnedImageOpened') is not True or row.get('criterionChecksPassed') is not True or
            row.get('reviewedClassIndexes') != sorted(c['classIndex'] for c in job['semanticCorrections']) or
            row.get('mother') != base.ref(ROOT / job['motherOutput']) or
            row.get('generationRecord') != base.ref(ROOT / job['generationRecordOutput'])):
        raise ValueError('Cladorn narrow semantic review differs from actual immutable return')
    return base.ref(path)


def selected_jobs(jobs):
    fixes = validate_repairs(jobs)
    path = HERE / 'selected-mothers.json'
    if not path.is_file():
        return jobs
    selection, result = json.loads(path.read_bytes()), []
    choices = repair_choices()
    if not set(selection['overrides']).issubset(j['jobId'] for j in jobs):
        raise ValueError('Cladorn selected mother has an unknown original page')
    for original in jobs:
        chosen = selection['overrides'].get(original['jobId'])
        if not chosen:
            result.append(original)
            continue
        fix = fixes[chosen['fixJobId']]
        choice = choices[original['jobId']]
        if (choice['fixJobId'], choice['selectionRecord']) != (fix['jobId'], chosen['requestSelectionRecord']):
            raise ValueError('Cladorn selected return differs from explicit latest repair choice')
        if chosen['semanticCorrectionReview'] != semantic_review(fix, required=bool(fix.get('semanticCorrections'))):
            raise ValueError('Cladorn selected semantic repair differs from actual review')
        for key, target in [('mother', fix['motherOutput']), ('generationRecord', fix['generationRecordOutput'])]:
            if chosen[key] != base.ref(ROOT / target):
                raise ValueError('Cladorn selected repair output changed')
        if chosen['repairJobFile'] != base.ref(HERE / ('imagegen-job-' + fix['jobId'] + '.json')):
            raise ValueError('Cladorn selected repair request changed')
        if chosen.get('initialMotherAudit') != fix['initialFailureAudit']:
            raise ValueError('Cladorn selected repair lost its immutable initial measurement')
        result.append({**fix, 'originalJobId': original['jobId'], 'selection': base.ref(path)})
    return result


def prepare_fix_jobs(jobs, check=False):
    audit = audit_mothers(jobs, check)
    choices, known = repair_choices(), {j['jobId']: j for j in fix_registry()}
    originals = {j['jobId']: j for j in jobs}
    for measured in audit['items']:
        if measured['state'] != 'requires-real-host-image-edit' or measured['jobId'] in choices:
            continue
        original = originals[measured['jobId']]
        snapshot = HERE / 'initial-mother-audits' / (original['jobId'] + '.json')
        immutable_json(snapshot, {'schemaVersion': 1, 'actualInitialMotherMeasurement': measured,
            'visualAccepted': False, 'programmaticBackgroundRemovalPerformed': False}, check)
        fix_id = original['jobId'] + '-fix-01'
        prompt = ('编辑附件1这张真实返回的身体衣装母图，保留所有现有独立衣服身份、主色、材料、方向和完整组件，'
            '不是重新把全页画成同一件道袍或帽子。技术实测失败为：' + measured['failure'] + '。'
            f'仍精确{original["grid"]["columns"]}列×{original["grid"]["rows"]}行、'
            f'{original["grid"]["cellCount"]}件横向逐行，保持原格序。'
            '清除全部纸底/白底/彩雾/投影/连格光，主体外真正Alpha0；不能把白纸或半透明薄雾当透明。'
            '每件按自身中心等比缩小至本格宽高约65%，完整双袖、下摆、裤腿、手足、长尾、披风和分离附件全部留本格，'
            '四边至少48px真正透明，行列之间至少96px空带。不截组件、不按白色抠掉白衣料，不改变物件类型或增加头。'
            '附件2/3当前mail/team维持细腻道家Q手绘与金玉绢绒材质，附件4人物图仅参考短身体与服装完成度，'
            '附件5本页源contact仅核类型/方向/组合。不加编号、标签、文字、网格或水印。')
        prompt_path = HERE / 'prompts' / (fix_id + '.txt')
        immutable(prompt_path, prompt.encode('utf-8'), check)
        references = [measured['mother'], *original['referencesInActualAttachmentOrder']]
        fix = {**copy.deepcopy(original), 'jobId': fix_id, 'originalJobId': original['jobId'],
            'repairsJobId': original['jobId'], 'originalFailedMother': measured['mother'],
            'originalGenerationRecord': measured['generationRecord'], 'measuredInitialFailure': measured['failure'],
            'initialFailureAudit': base.ref(snapshot),
            'motherOutput': (HERE / ('mother-' + fix_id + '-v1.png')).relative_to(ROOT).as_posix(),
            'generationRecordOutput': (HERE / ('mother-' + fix_id + '-v1.png.generation.json')).relative_to(ROOT).as_posix(),
            'prompt': base.ref(prompt_path), 'referencesInActualAttachmentOrder': references,
            'input': {'prompt': prompt, 'referenced_image_paths': [str((ROOT / r['file']).resolve()) for r in references],
                'transparent_background': True}, 'sourceOnly': False}
        path = HERE / ('imagegen-job-' + fix_id + '.json')
        immutable_json(path, fix, check)
        immutable_json(HERE / 'repair-request-selections' / (fix_id + '.json'), {'schemaVersion': 1,
            'paintJobId': original['jobId'], 'fixJobId': fix_id, 'request': base.ref(path),
            'selectionAuthority': 'Real edit explicitly selected for the actual measured blocker; no synthetic pixel repair'}, check)
        known[fix_id] = fix
    base.save_json(HERE / 'fix-generation-jobs.json', {'schemaVersion': 1,
        'jobs': [known[k] for k in sorted(known)], 'allIssuedRequestsRetained': True}, check)
    return list(known.values())


def select_fixes(jobs, check=False):
    known = validate_repairs(jobs)
    choices = repair_choices()
    fixes = [known[c['fixJobId']] for c in choices.values()]
    audit = audit_mothers(fixes, check, HERE / 'repair-grid-audit.json')
    measured = {r['jobId']: r for r in audit['items']}
    overrides, pending, failed, unreviewed = {}, [], [], []
    for fix in fixes:
        row = measured[fix['jobId']]
        if row['state'] == 'awaiting-real-host-generation':
            pending.append(fix['jobId'])
            continue
        if not row['passed']:
            failed.append({'jobId': fix['jobId'], 'failure': row.get('failure')})
            continue
        review = semantic_review(fix)
        if fix.get('semanticCorrections') and review is None:
            unreviewed.append(fix['jobId'])
            continue
        overrides[fix['repairsJobId']] = {'fixJobId': fix['jobId'], 'mother': row['mother'],
            'generationRecord': row['generationRecord'],
            'repairJobFile': base.ref(HERE / ('imagegen-job-' + fix['jobId'] + '.json')),
            'requestSelectionRecord': choices[fix['repairsJobId']]['selectionRecord'],
            'initialMotherAudit': fix['initialFailureAudit'],
            'semanticCorrectionReview': review}
    base.save_json(HERE / 'selected-mothers.json', {'schemaVersion': 1, 'overrides': overrides,
        'pendingReturnedRepairs': pending, 'pendingTechnicalRepairs': failed, 'pendingSemanticReviews': unreviewed,
        'failedOriginalMothersRemainRecorded': True, 'selectionVisualAccepted': False}, check)
    selected_jobs(jobs)



def native_contacts(source, resources, check=False):
    by_path = {r['nativePath']: r for r in resources}
    classes = {c['classIndex']: c for c in source['uniqueRgbaClasses']}
    groups = json.loads((HERE / 'source-job-groups.json').read_bytes())['groups']
    contacts = []
    for group in groups:
        display_sources = {p['classIndex']: p for p in group['sourceContactOriginals']}
        columns, cell_w, cell_h = group['grid']['columns'], 224, 360
        sheet = Image.new('RGB', (columns * cell_w, group['grid']['rows'] * cell_h), '#eee8dc')
        draw = ImageDraw.Draw(sheet)
        for ordinal, cell in enumerate(group['cells']):
            original, item = classes[cell['classIndex']], by_path[cell['nativePath']]
            frame = item['frames'][0]
            x, y = ordinal % columns * cell_w, ordinal // columns * cell_h
            for row, (filename, background, label) in enumerate([
                (display_sources[cell['classIndex']]['file'], '#eee8dc',
                 'body-ref-f1' if cell['resourceNumber'] == 5 else 'source'),
                (frame['file'], '#eee8dc', 'own-light'), (frame['file'], '#173e36', 'own-dark')]):
                top = y + row * 120
                draw.rectangle((x, top, x + cell_w - 1, top + 119), fill=background)
                with Image.open(ROOT / filename) as image:
                    picture = image.convert('RGBA')
                scale = min(2, 204 / picture.width, 92 / picture.height)
                picture = picture.resize((max(1, round(picture.width * scale)), max(1, round(picture.height * scale))), Image.Resampling.NEAREST)
                sheet.paste(picture, (x + (cell_w - picture.width) // 2, top + 23 + (92 - picture.height) // 2), picture)
                draw.text((x + 4, top + 4), f'{label} C{cell["classIndex"]:03} r{cell["resourceNumber"]}',
                          fill='#f7efd8' if row == 2 else '#243d3a')
        path = HERE / 'native-contacts' / (group['jobId'] + '.png')
        base.save_png(path, sheet, check)
        contacts.append({'jobId': group['jobId'], **base.ref(path), 'sourceOwnLightOwnDark': True})
    return contacts



def delivery_references(source, jobs, manifest, check=False):
    classes = {c['classIndex']: c for c in source['uniqueRgbaClasses']}
    groups = json.loads((HERE / 'source-job-groups.json').read_bytes())['groups']
    contact_originals = {g['sourceContact']['file']: g['sourceContactOriginals'] for g in groups}
    groups_by_id = {g['jobId']: g for g in groups}

    def actual_mother_record(job):
        mother_ref, generation_ref, generation = verified_generation(job)
        references = []
        for attached in job['referencesInActualAttachmentOrder']:
            row = {**base.ref(ROOT / attached['file'], attached['sha256']),
                   'absolutePath': str((ROOT / attached['file']).resolve())}
            name = Path(attached['file']).name
            if name == '01-mail-event.png':
                row['purpose'] = '已验收道家Q版界面风格：玉绿、象牙白、暖金配色、圆润手绘与材质层次'
            elif name == 'team-ui-v2.png':
                row['purpose'] = '已验收道家Q版面板/控件的精细画法、金玉材质与轮廓完成度'
            elif name == 'character-calligrapher-style.png':
                row['purpose'] = '用户指定Q版短身体比例、宽袖/交领服装、绢料与金玉材质完成度；不复制人物身份或法器'
            elif 'job-source-contacts/' in attached['file']:
                row['purpose'] = '本页真实源物件类型、朝向、形状关系与组件归属；不复制原RGB/Alpha或旧IP'
                row['compositeContainsOriginalImages'] = [
                    {**base.ref(ROOT / picture['file'], picture['sha256']),
                     'absolutePath': str((ROOT / picture['file']).resolve()),
                     'classIndex': picture['classIndex'], 'purpose': picture['purpose']}
                    for picture in contact_originals[attached['file']]]
                if any('source-body-supplements/' in p['file'] for p in row['compositeContainsOriginalImages']):
                    row['bodyGeometrySupplementEvidence'] = base.ref(HERE / 'source-body-supplements/cladorn5-body-evidence.json')
            else:
                row['purpose'] = '本页已生成原画的真实图像编辑输入：保留各格独立身份、画法、完整组件和格序'
            if name in ('01-mail-event.png', 'team-ui-v2.png', 'character-calligrapher-style.png'):
                row['referenceSnapshotVersion'] = ('user-character-current-20261127' if name == 'character-calligrapher-style.png'
                                                   else 'current-20261127')
                sidecar = Path(str(ROOT / attached['file']) + '.source.json')
                if sidecar.is_file():
                    origin = json.loads(sidecar.read_bytes())
                    if (origin['file'], origin['sha256']) != (attached['file'], attached['sha256']):
                        raise ValueError('Cladorn delivered style reference differs from its snapshot source record')
                    row.update({'snapshotSourceRecord': base.ref(sidecar),
                        'sourceAbsolutePath': origin['sourceAbsolutePath'], 'sourcePurpose': origin['role'],
                        'snapshotCopiedOn': origin['copiedOn'],
                        'sourceTrace': '实际附图是仓库逐字节快照；此来源记录追溯实际F盘UI原路径或E盘人物原路径'})
                else:
                    row['sourceTrace'] = '历史真实提交的仓库附件；保留旧路径与SHA，不倒填当前F盘新版本'
            references.append(row)
        return {'jobId': job['jobId'], 'sourceJobId': job.get('originalJobId', job['jobId']),
            'outputRole': 'actual-host-generated-mother', 'image': mother_ref,
            'absolutePath': str((ROOT / job['motherOutput']).resolve()), 'referencesActuallyAttached': references,
            'referencesWereActualImageInputs': True, 'referenceOpeningEvidenceNotFabricatedByConverter': True,
            'immutableRequest': base.ref(HERE / ('imagegen-job-' + job['jobId'] + '.json')),
            'generationRecord': generation_ref, 'actualSubmission': generation['submission'],
            'actualReturnedMetadata': generation['returnedMetadata'], 'actualPrompt': generation['prompt'],
            'actualModel': generation['actualModel'], 'actualQuality': generation['actualQuality'],
            'requestPrompt': job['prompt'], 'derivedNativePaths': [c['nativePath'] for c in job['cells']]}

    records = [actual_mother_record(job) for job in jobs]
    selected_outputs = {row['image']['file'] for row in records}
    history_by_output = {}
    for request_path in sorted(HERE.glob('imagegen-job-*.json')):
        job = json.loads(request_path.read_bytes())
        if not all((ROOT / job[key]).is_file() for key in ('motherOutput', 'generationRecordOutput')):
            continue
        record = actual_mother_record(job)
        record['selectedForNativeExport'] = record['image']['file'] in selected_outputs
        record['sourceNativePaths'] = record.pop('derivedNativePaths')
        if record['image']['file'] in history_by_output:
            raise ValueError('Cladorn actual generation history must have one immutable request per actual output')
        history_by_output[record['image']['file']] = record
    history = list(history_by_output.values())
    if not selected_outputs.issubset(history_by_output):
        raise ValueError('Cladorn selected native mothers must all belong to verified actual generation history')
    by_class = {cell['classIndex']: row for job, row in zip(jobs, records, strict=True) for cell in job['cells']}
    by_source_job = {row['sourceJobId']: row for row in records}
    derived, contacts, emitted = [], [], set()
    for item in manifest['items']:
        for frame in item['frames']:
            if frame.get('empty'):
                continue
            row = by_class[frame['classIndex']]
            inherited_refs = []
            for original_ref in row['referencesActuallyAttached']:
                reference = {k: v for k, v in original_ref.items() if k != 'compositeContainsOriginalImages'}
                if 'compositeContainsOriginalImages' in original_ref:
                    reference['compositeOriginalsListedUnderMotherJobId'] = row['jobId']
                inherited_refs.append(reference)
            origin = frame['derivedFrom']
            provenance = json.loads((ROOT / origin['provenance']['file']).read_bytes())
            candidates = [
                ('unmodified-raw-ownership-cell', provenance['rawUnmodifiedOwnershipCell'],
                 '完整母图ownership矩形裁切；全部原RGBA、低Alpha尾部与组件原样保留'),
                ('transparent-canvas-packaged-cell', origin['paintedCell'],
                 '完整raw格无mask添加四边24px Alpha0透明canvas；不是新模型生成'),
                ('native-decoded-png', {k: frame[k] for k in ('file', 'sha256')},
                 '自有可见主体等比居中fit后编码到原DIMG，再从磁盘IMG解码；不是新模型生成')]
            for role, picture, purpose in candidates:
                if picture['file'] in emitted:
                    continue
                emitted.add(picture['file'])
                output = {'outputRole': role, 'image': base.ref(ROOT / picture['file'], picture['sha256']),
                    'absolutePath': str((ROOT / picture['file']).resolve()), 'nativePath': item['nativePath'],
                    'classIndex': frame['classIndex'], 'motherJobId': row['jobId'],
                    'derivedFromActualMother': row['image'], 'motherAbsolutePath': row['absolutePath'],
                    'derivationPurpose': purpose, 'inheritedActualGenerationReferences': inherited_refs,
                    'generationRecord': origin['generationRecord'], 'newModelGeneration': False}
                if role == 'native-decoded-png':
                    output['nativeImg'] = {k: item[k] for k in ('file', 'sha256')}
                    output['nativeImgAbsolutePath'] = str((ROOT / item['file']).resolve())
                derived.append(output)
    by_native = {item['nativePath']: item for item in manifest['items']}
    for contact in manifest['previews']:
        row = by_source_job[contact['jobId']]
        job = next(job for job in jobs if job.get('originalJobId', job['jobId']) == contact['jobId'])
        inputs = []
        for cell in job['cells']:
            original = next(p for p in groups_by_id[contact['jobId']]['sourceContactOriginals']
                            if p['classIndex'] == cell['classIndex'])
            native = by_native[cell['nativePath']]['frames'][0]
            for picture, purpose in [(original, 'source行：实际库存帧或明确标记的本物品body补充帧，仅作类型/方向对照'),
                                     (native, 'own-light与own-dark行：同一磁盘原生IMG解码PNG，仅改变展示底色')]:
                inputs.append({**base.ref(ROOT / picture['file'], picture['sha256']),
                    'absolutePath': str((ROOT / picture['file']).resolve()), 'purpose': purpose})
        contacts.append({'outputRole': 'native-source-light-dark-contact',
            'image': base.ref(ROOT / contact['file'], contact['sha256']),
            'absolutePath': str((ROOT / contact['file']).resolve()), 'motherJobId': row['jobId'],
            'directCompositionInputImages': inputs,
            'inheritedActualGenerationReferences': row['referencesActuallyAttached'],
            'newModelGeneration': False, 'nativeRuntimeVerified': False, 'visualAccepted': False})
    report = {'schemaVersion': 1, 'capturedOn': '2026-11-29', 'images': records,
        'actualGenerationHistory': history, 'actualReturnedGenerationCount': len(history),
        'nonselectedActualMotherCount': sum(not row['selectedForNativeExport'] for row in history),
        'derivedImages': derived, 'nativeContacts': contacts,
        'actualMotherCount': len(records), 'derivedImageCount': len(derived), 'nativeContactCount': len(contacts),
        'actualMotherCountScope': 'One selected real mother per original grid job; earlier edit-source mothers are listed in the actual attached references',
        'nativeDecodedImageCount': sum(row['outputRole'] == 'native-decoded-png' for row in derived),
        'sourceCompositeIsGeometryOnly': True, 'imageModelInvokedByConverter': False,
        'allDeliveredPngOutputsHaveAbsoluteReferencePathsAndPurposes': True}
    path = HERE / 'delivery-reference-list.json'
    base.save_json(path, report, check)
    lines = ['# cladorn成图实际参考图清单', '', '逐张列出宿主提交时实际附上的图片；源拼图仅用于商品类型、朝向和组件归属。', '',
        f'最终原生导出采用{len(records)}张母图；真实返回共{len(history)}张，其中'
        f'{sum(not row["selectedForNativeExport"] for row in history)}张保留为未采用的初稿或修稿证据。'
        '各次调用的model/quality均未由宿主披露，保持null。', '']
    for row in [*records, *(row for row in history if not row['selectedForNativeExport'])]:
        lines.extend([f'## {row["jobId"]}', '', f'成图：`{row["absolutePath"]}`', ''])
        if row.get('selectedForNativeExport') is False:
            lines.extend(['此图是保留的真实历史返回；未用于最终原生导出。', ''])
        for reference in row['referencesActuallyAttached']:
            lines.append(f'- `{reference["absolutePath"]}`：{reference["purpose"]}')
            if reference.get('sourceAbsolutePath'):
                lines.append(f'  来源原路径：`{reference["sourceAbsolutePath"]}`；快照来源记录：`{(ROOT / reference["snapshotSourceRecord"]["file"]).resolve()}`')
            elif reference.get('referenceSnapshotVersion'):
                lines.append('  ' + reference['sourceTrace'])
            if reference.get('compositeContainsOriginalImages'):
                lines.append('  拼图所含原图：' + '、'.join('`' + f['absolutePath'] + '`' for f in reference['compositeContainsOriginalImages']))
        lines.append('')
    lines.extend(['# 每张派生图的实际参考与用途', '',
        '以下是可复核的裁切、透明canvas包装、原生解码和对照拼图；均不是额外模型生成。完整拼图原图已在各母图条目列明。', ''])
    for row in [*derived, *contacts]:
        lines.extend([f'## {row["outputRole"]}：{row["absolutePath"]}', ''])
        if row.get('derivedFromActualMother'):
            lines.append(f'- 直接原画：`{row["motherAbsolutePath"]}`；{row["derivationPurpose"]}')
        for reference in row.get('inheritedActualGenerationReferences', []):
            lines.append(f'- 原画实际附图：`{reference["absolutePath"]}`；{reference["purpose"]}')
            if reference.get('sourceAbsolutePath'):
                lines.append(f'  来源原路径：`{reference["sourceAbsolutePath"]}`；快照来源记录：`{(ROOT / reference["snapshotSourceRecord"]["file"]).resolve()}`')
            elif reference.get('referenceSnapshotVersion'):
                lines.append('  ' + reference['sourceTrace'])
        if row.get('directCompositionInputImages'):
            lines.append('- 本拼图实际输入原图：')
            lines.extend(f'  - `{reference["absolutePath"]}`：{reference["purpose"]}'
                         for reference in row['directCompositionInputImages'])
        lines.append('')
    base.save(HERE / 'REFERENCE_IMAGES.md', ('\n'.join(lines) + '\n').encode('utf-8'), check)
    return base.ref(path)



def disk_readback(source, manifest, check=False):
    originals = {r['nativePath']: r for r in source['resources']}
    rows, classes, unique = [], {}, {}
    with zipfile.ZipFile(base.ARCHIVE) as archive:
        for item in manifest['items']:
            original = originals[item['nativePath']]
            raw = archive.read(original['sourceArchiveMember'])
            native = (ROOT / item['file']).read_bytes()
            if base.sha(raw) != original['sourceSha256'] or base.sha(native) != item['sha256'] or raw == native:
                raise ValueError('Cladorn on-disk native source/hash/actual replacement differs')
            actual_metadata = source_metadata(native, item['nativePath'], output=True)
            expected_metadata = copy.deepcopy(original['metadata'])
            expected_metadata['sha256'] = base.sha(native)
            cursor, preserved_ranges = 0, []
            for source_frame, expected_frame in zip(original['metadata']['frames'], expected_metadata['frames'], strict=True):
                start = source_frame['pixelDataOffset']
                end = start + source_frame['pixelByteLength']
                if raw[cursor:start] != native[cursor:start]:
                    raise ValueError('Cladorn actual on-disk native nonpixel declarations or raw frame offset changed')
                preserved_ranges.append([cursor, start])
                expected_frame['encodedPixelSha256'] = base.sha(native[start:end])
                cursor = end
            if len(native) != len(raw) or native[cursor:] != raw[cursor:] or actual_metadata != expected_metadata:
                raise ValueError('Cladorn disk native complete metadata/nonpixel byte extent differs')
            preserved_ranges.append([cursor, len(raw)])
            frames = []
            for frame, actual_frame, binding in zip(item['frames'], actual_metadata['frames'], original['positions'], strict=True):
                if binding['empty']:
                    if not frame['empty'] or not actual_frame['empty']:
                        raise ValueError('Cladorn source empty position changed')
                    continue
                decoded = codec.decode_native_frame(native, actual_frame)
                with Image.open(ROOT / frame['file']) as png:
                    if png.mode != 'RGBA' or png.size != decoded.size or png.tobytes() != decoded.tobytes():
                        raise ValueError('Cladorn actual on-disk IMG decode does not match on-disk PNG RGBA')
                if decoded.size != (actual_frame['width'], actual_frame['height']) or base.sha(decoded.tobytes()) != frame['decodedRgbaSha256']:
                    raise ValueError('Cladorn on-disk decoded size/RGBA hash differs')
                histogram = decoded.getchannel('A').histogram()
                if histogram[0] == 0 or sum(histogram[8:]) == 0:
                    raise ValueError('Cladorn own native frame lacks visible art or real transparent samples')
                key = (decoded.size, base.sha(decoded.tobytes()))
                index = binding['classIndex']
                if classes.setdefault(index, key) != key or unique.setdefault(key, index) != index:
                    raise ValueError('Cladorn source aliases changed or independent own rasters collapsed')
                frames.append({'index': frame['index'], 'classIndex': index, 'size': list(decoded.size),
                    'pixelMode': actual_frame['pixelMode'], 'rawFrameOffset': actual_frame['frameOffset'],
                    'decodedPng': base.ref(ROOT / frame['file']), 'decodedRgbaSha256': key[1],
                    'alphaExtrema': list(decoded.getchannel('A').getextrema()), 'alpha0Pixels': histogram[0],
                    'alpha1To7Pixels': sum(histogram[1:8]), 'alpha8To15Pixels': sum(histogram[8:16]),
                    'onDiskNativeDecodedRgbaEqualsOnDiskPng': True})
            rows.append({'nativePath': item['nativePath'], 'nativeImg': base.ref(ROOT / item['file']),
                'sourceVersion': original['metadata']['version'], 'fullSourceSha256': original['sourceSha256'],
                'preservedOpaqueTail': item.get('preservedOpaqueTail'),
                'completeMetadataComparedToSource': True, 'onlyPixelHashAndContainerHashDiffer': True,
                'sourceSizeModeOrderRawOffsetAndNonpixelBytesPreserved': True,
                'exactNonpixelByteRangesHalfOpen': preserved_ranges, 'frames': frames, 'passed': True})
    if (len(rows), len(classes), len(unique)) != (359, 359, 359):
        raise ValueError('Cladorn disk readback must verify 359 native resources and 359 independent own rasters')
    path = HERE / 'native-byte-readback.json'
    base.save_json(path, {'schemaVersion': 1, 'capturedOn': '2026-11-29', 'items': rows,
        'nativeResourceCount': len(rows), 'decodedPngCount': sum(len(r['frames']) for r in rows),
        'independentOwnNativeRgbaClasses': len(unique), 'actualDiskFilesReadBack': True,
        'sourceExactRgbaAliasesPreserved': True, 'sourceProgramsExecuted': False,
        'opaqueTailSemanticsVerified': False, 'containerNormalizationPerformed': False,
        'nativeRuntimeVerified': False, 'visualAccepted': False, 'fullGameArtComplete': False, 'passed': True}, check)
    return base.ref(path)



def export_native(source, jobs, check=False):
    selected = selected_jobs(jobs)
    selected_ids = {job['jobId'] for job in selected}
    pending_choices = [choice['fixJobId'] for choice in repair_choices().values()
                       if choice['fixJobId'] not in selected_ids]
    if pending_choices:
        raise ValueError('Cladorn explicitly selected repairs are not yet returned, reviewed and selected: ' + ', '.join(pending_choices))
    semantic_reviews = [semantic_review(job, required=True) for job in selected if job.get('semanticCorrections')]
    if len(selected) != 15 or sum(len(j['cells']) for j in selected) != 359:
        raise ValueError('Cladorn export needs all 15 actual mothers and all 359 independent classes')
    missing = [job['jobId'] for job in selected if any(not (ROOT / job[key]).is_file()
               for key in ('motherOutput', 'generationRecordOutput'))]
    if missing:
        raise ValueError('Cladorn actual host mothers/generation records still pending: ' + ', '.join(missing))
    distributions, warnings_by_path = [], {}
    for job in selected:
        _, measured = inspect_mother(job)
        proofs = {r['slot']: r for r in measured['cells']}
        for cell in job['cells']:
            rect = proofs[cell['slot']]['sourceCellRectLTRB']
            row = cell['slot'] // job['grid']['columns']
            short_adjacent_cuts = [c for c in measured['ownershipCuts']
                if not c['requested48PixelCorridorAchieved'] and
                ((c['axis'] == 'y' and c['actual'] in (rect[1], rect[3])) or
                 (c['axis'] == 'x' and c['row'] == row and c['actual'] in (rect[0], rect[2])))]
            warnings_by_path[cell['nativePath']] = (
                ['raw-requested-48px-intercell-corridor-not-achieved-true-3px-cut-retained']
                if short_adjacent_cuts else [])
        distributions.append({k: measured[k] for k in ('jobId', 'mother', 'generationRecord', 'nativeSize',
            'alphaExtrema', 'alphaHistogram256', 'alpha0Pixels', 'alpha1To7Pixels', 'alpha8To199Pixels',
            'alpha200To255Pixels', 'rawBackgroundNotAssumedAllAlpha0')})
    base.save_json(HERE / 'mother-alpha-distribution.json', {'schemaVersion': 1, 'items': distributions,
        'actualOwnershipVisibleAlphaThreshold': 8, 'allLowAlphaRgbaPreservedInCompleteRawAndPackagedCells': True,
        'backgroundKeyingOrAlphaThresholdIncreasePerformed': False, 'visualAccepted': False,
        'nativeRuntimeVerified': False}, check)
    by_path = {r['nativePath']: r for r in source['resources']}
    semantics = {str(c['classIndex']): c for j in jobs for c in j['cells']}
    corrected_semantics = {}
    for job in selected:
        if not job.get('semanticCorrections'):
            continue
        review_ref = semantic_review(job, required=True)
        review = json.loads((ROOT / review_ref['file']).read_bytes())
        request_ref = base.ref(HERE / ('imagegen-job-' + job['jobId'] + '.json'))
        for correction in job['semanticCorrections']:
            description = correction.get('ownArtworkDescriptionAfterCorrection')
            if description is None:
                description = ' '.join(review['observations'][:3])
            if not isinstance(description, str) or not description.strip():
                raise ValueError('Cladorn selected semantic correction needs its actual final artwork description')
            corrected_semantics[str(correction['classIndex'])] = {
                'ownArtworkDescription': description,
                'semanticCorrection': {'request': request_ref, 'criterionReview': review_ref,
                    'classIndex': correction['classIndex'], 'prompt': job['prompt'],
                    'slotOrdinal1Based': correction['slot'],
                    'sourceCellSlotZeroBased': correction['slot'] - 1,
                    'actualReturnedImageOpened': True, 'criterionChecksPassed': True,
                    'visualAccepted': False}}
    original_save, original_contacts = base.save, base.native_contacts
    original_verifier, original_inspector = base.verified_generation, base.inspected_mother
    original_reader, original_replacer = codec.reader.inspect_dimg, codec.replace_frames

    def cladorn_save(path, content, replay=False):
        if path.resolve() in (PLAN.resolve(), DOC.resolve(), (HERE / 'README.md').resolve()):
            return
        if path.resolve() == (HERE / 'source-contract.json').resolve():
            contract = json.loads(content)
            contract.update({'sourceOpaqueSuffixContract': OPAQUE_SOURCE,
                'opaqueTailStaticEnvelopeProof': base.ref(HERE / 'native-format-proofs/cladorn568-static-envelope-proof.json'),
                'opaqueSuffixSemanticsVerified': False, 'sourceCompleteOpaqueContainerVerified': False,
                'containerNormalizationPerformed': False,
                'sourcePixelReuseClaimScope': 'Decoded declared pixel planes only; opaque suffix preserved without interpretation',
                'bodyGeometrySupplements': source['bodyGeometrySupplements'],
                'crossCategoryCapArtworkReused': False})
            content = (json.dumps(contract, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
        if path.resolve() == (HERE / 'manifest.json').resolve():
            manifest = json.loads(content)
            reference_list = delivery_references(source, selected, manifest, replay)
            for item in manifest['items']:
                original = by_path[item['nativePath']]
                for field in ('itemId', 'category', 'resourceNumber', 'sourceName'):
                    item[field] = original[field]
                note = semantics[str(original['positions'][0]['classIndex'])]
                item.update({'sourceVisualObservation': note['sourceVisualObservation'],
                    'ownArtworkDescription': note['ownArtworkRequest'], 'inventoryOnly': True, 'worldAnimationIncluded': False})
                correction = corrected_semantics.get(str(original['positions'][0]['classIndex']))
                if correction is not None:
                    item['initialOwnArtworkRequest'] = note['ownArtworkRequest']
                    item.update(correction)
                if original['sourceOpaqueSuffixPreservationRequired']:
                    native = (ROOT / item['file']).read_bytes()
                    item['preservedOpaqueTail'] = {'sourceVersion': 65537,
                        'fullSourceSha256': original['sourceSha256'], 'fullSourceByteLength': 5228,
                        'declaredPrefixByteLength': 4712, 'pixelRangeHalfOpen': [68, 4712],
                        'tailRangeHalfOpen': [4712, 5228], 'trailingByteLength': 516,
                        'trailingBytesSha256': OPAQUE_SOURCE['trailingBytesSha256'],
                        'outputTrailingBytesSha256': base.sha(native[4712:]),
                        'sourceTailBytesExactlyPreserved': native[4712:] == opaque_original()[4712:],
                        'containerVersionChanged': False, 'opaqueTailSemanticsVerified': False,
                        'sourceCompleteContainerVerified': False, 'nativeRuntimeVerified': False}
                if original['resourceNumber'] == 5:
                    item['sourceInventoryIsCrossCategoryPlaceholderAlias'] = True
                    item['actualBodyGeometryReference'] = base.ref(HERE / 'source-body-supplements/cladorn5-body-evidence.json')
                    item['cap52OwnArtworkReused'] = False
                item['artworkWarnings'] = sorted(set(item['artworkWarnings']) | set(warnings_by_path[item['nativePath']]))
                for frame in item['frames']:
                    if frame.get('empty'):
                        continue
                    with Image.open(ROOT / frame['file']) as image:
                        hist = image.getchannel('A').histogram()
                        frame.update({'nativeAlphaExtrema': list(image.getchannel('A').getextrema()),
                            'nativeAlpha1To7Pixels': sum(hist[1:8]), 'nativeAlpha8To15Pixels': sum(hist[8:16])})
            manifest.update({'scope': '359 remaining explicitly catalog-bound cladorn body-outfit inventory IMG paths; world animation excluded',
                'sourceSelection': base.ref(HERE / 'source-selection.json'), 'sourceCatalog': base.ref(CATALOG),
                'originalNativeResourceCount': 365, 'excludedAlreadyPreparedNativeResourceCount': 6,
                'convertedNativeResourceCount': len(manifest['items']), 'inventoryOnly': True, 'worldAnimationIncluded': False,
                'motherAlphaDistribution': base.ref(HERE / 'mother-alpha-distribution.json'),
                'deliveryReferenceList': reference_list, 'nativeDiskReadback': disk_readback(source, manifest, replay),
                'requiredReferencePlan': base.ref(HERE / 'request-reference-plan.json'),
                'sourceOpaqueSuffixContract': OPAQUE_SOURCE,
                'opaqueTailStaticEnvelopeProof': base.ref(HERE / 'native-format-proofs/cladorn568-static-envelope-proof.json'),
                'opaqueSuffixSemanticsVerified': False, 'containerNormalizationPerformed': False,
                'sourcePixelReuseClaimScope': 'Decoded declared pixel planes only; opaque suffix preserved without interpretation',
                'bodyGeometrySupplements': source['bodyGeometrySupplements'], 'crossCategoryCapArtworkReused': False,
                'additionalRepairRequestSelections': [base.ref(path) for path in
                    sorted((HERE / 'repair-request-selections').glob('*.json'))],
                'semanticRepairCriterionReviews': semantic_reviews,
                'initialMotherAudits': [base.ref(path) for path in sorted((HERE / 'initial-mother-audits').glob('*.json'))],
                'semanticReviewChecklist': base.ref(HERE / 'semantic-review-checklist-20261127.json')
                    if (HERE / 'semantic-review-checklist-20261127.json').is_file() else None,
                'semanticReviewChecklistIsPendingTextContractNotReturnedArtworkAcceptance': True,
                'initialMotherSemanticSpotChecks': base.ref(HERE / 'mother-semantic-observations-20261127.json')
                    if (HERE / 'mother-semantic-observations-20261127.json').is_file() else None,
                'additionalMotherSemanticSpotChecks': [base.ref(path) for path in
                    sorted([*HERE.glob('mother-semantic-observations-*-20261127.json'),
                            *HERE.glob('mother-semantic-observations-*-20261128.json'),
                            *HERE.glob('mother-semantic-observations-*-20261129.json')])],
                'sourceFramePositions': 359, 'outerCanvasExceptionsAllowed': False,
                'actualModel': None, 'actualQuality': None, 'entrypoint': base.ref(Path(__file__).resolve())})
            manifest['converterSources'] = [base.ref(Path(__file__).resolve()), *manifest['converterSources']]
            if manifest['independentOwnNativeRgbaClasses'] != 359 or len(manifest['previews']) != 15:
                raise ValueError('Cladorn needs 359 distinct native own rasters and 15 native source/light/dark contacts')
            content = (json.dumps(manifest, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
        original_save(path, content, replay)

    try:
        base.save, base.native_contacts = cladorn_save, native_contacts
        base.verified_generation, base.inspected_mother = verified_generation, inspect_mother
        codec.reader.inspect_dimg, codec.replace_frames = bounded_native_inspect, preserved_opaque_replace_frames
        base.export_native(source, selected, check)
    finally:
        base.save, base.native_contacts = original_save, original_contacts
        base.verified_generation, base.inspected_mother = original_verifier, original_inspector
        codec.reader.inspect_dimg, codec.replace_frames = original_reader, original_replacer
    manifest_path = HERE / 'manifest.json'
    manifest = json.loads(manifest_path.read_bytes())
    reference_list = manifest['deliveryReferenceList']
    base.save_json(STATUS, {'schemaVersion': 1, 'capturedOn': '2026-11-29', 'manifest': base.ref(manifest_path),
        'sourcePreparationPlan': base.ref(PLAN), 'sourcePreparationDocument': base.ref(DOC),
        'sourceContract': manifest['sourceContract'], 'sourceSelection': base.ref(HERE / 'source-selection.json'),
        'sourceRecords': base.ref(HERE / 'source-records.json'), 'generationJobs': base.ref(HERE / 'generation-jobs.json'),
        'originalNativeResources': 365, 'excludedAlreadyPreparedResources': 6, 'convertedNativeResources': 359,
        'declaredFramePositions': 359, 'decodedNonemptyPositions': 359, 'independentSourceRgbaClasses': 359,
        'independentOwnNativeRgbaClasses': 359, 'nativeDiskReadback': manifest['nativeDiskReadback'],
        'deliveryReferenceList': reference_list, 'inventoryOnly': True, 'worldAnimationIncluded': False,
        'rawMarginWarningsRetained': True, 'visualAccepted': False, 'nativeRuntimeVerified': False,
        'providedClientMutated': False, 'installedToClient': False, 'fullGameArtComplete': False}, check)
    text = ('# cladorn身体余量库存原生候选\n\n'
        '固定ZIP原365条cladorn身体库存路径，明确排除旧inventory-v1的六条，本批359资源、359完整非空单帧、'
        '359类独立源RGBA与359类独立自有原生RGBA；没有真别名可少画。'
        '315个65536/mode3与44个65537/mode8，itemId/category/resourceNumber及installed_files均从实际ZIP原索引核验。\n\n'
        '15个源分组为12×24+25+25+21件；每组明确选择一张真实宿主母图，必要时采用真实编辑返回。'
        '初次图和修稿的逐次调用证据分别保留，不把选中母图数当作所有实际调用数。'
        '每件保留衣/甲/袍/裙/动物身体/围巾/披风/趣装等类型、方向和完整组件，'
        '有逐源观察与独立原创道家设计，不用同款道袍或头饰填充359资源。真实prompt、提交、返回记录和实际附件PNG逐项核验，'
        '宿主未披露的实际model/quality保持null。每页使用当前mail/team和用户人物参考以及自身sourcecontact；'
        '来源JSON逐字节追溯实际F盘UI原图和E盘人物原图，人物参考只用于Q比例/衣料/完成度，不复制人物身份。'
        '参考清单逐成图列出实际绝对路径、用途和源拼图包含的原图。\n\n'
        '可见ownership阈值固定8：内部切界优先48px透明走廊，最低仅允许至少3px实际空走廊；'
        'raw每侧24px或格间48px不足逐格逐cut保留WARN。任何外母图可见触边都会拦截，不继承npack特定PNG例外。'
        '完整raw格保留全部RGBA与Alpha1–7样本，无mask paste四边添加24px Alpha0 canvas，裁回逐RGBA相同；'
        '整母图重拼逐RGBA相同。不抠色、不删组件、不选最大组件、不抬阈值。mother-alpha-distribution保存256档真实Alpha分布，'
        'minAlpha0不被当作全底透明证明。\n\n'
        'cladorn5原库存是跨类别cap52旧字节碰撞，但本批独立画霸王龙身体，实际几何参考来自自身stand第1帧，无头、双臂双足和右尾；'
        '不复用cap52帽子成品。cladorn568原65537容器有516字节未知尾缀，原SHA/尾SHA精确绑定，'
        '只替换声明像素区[68,4712)，保留原版本、总长5228及尾[4712,5228)逐字节相同；'
        '完整容器语义和运行仍未证实，不套旧删尾或降版本方案。\n\n'
        '只对完整静态库存主体做A>=8内容框的.96等比居中fit；框外Alpha1–7样本未进入native的数量逐格计，原始raw/pad仍完整保留。'
        '359个磁盘原生IMG及359个磁盘decoded PNG实际回读比较；'
        '容器大小、mode、帧顺序、raw offset和全部非像素字节保留，完整metadata仅容器及像素哈希改变。'
        '--check重放所有来源、真实记录、裁切、缩放、编码、预览与磁盘回读，仅读取比较、不写文件。\n\n'
        '15页source/own浅底/own深底原生对照供候选检查。仅库存图标，不代表人物世界动作；'
        '视觉接受、原时序、运行及整款完成仍为false。本批不改实际客户端、统一包或Git。\n')
    text += '\n[逐成图实际参考图](REFERENCE_IMAGES.md) · [原生导出状态](native-export-status-20261129.json)\n'
    base.save(STATUS_DOC, text.encode('utf-8'), check)
    return manifest



def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--source', action='store_true')
    mode.add_argument('--jobs', action='store_true')
    mode.add_argument('--audit', action='store_true')
    mode.add_argument('--fix-jobs', action='store_true')
    mode.add_argument('--select-fixes', action='store_true')
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--issue-through', type=int, default=15)
    args = parser.parse_args()
    source, groups, jobs = source_stage(args.check, args.issue_through)
    result = {'sourceResources': source['sourceResourceCount'], 'declaredPositions': source['declaredFramePositions'],
        'nonemptyPositions': source['decodedNonemptyPositions'], 'independentRgbaClasses': source['independentRgbaClasses'],
        'plannedJobs': len(groups), 'readyJobs': len(jobs), 'sourceOnly': True,
        'actualArtworkComplete': False, 'nativeExported': False}
    if args.audit:
        audit = audit_mothers(selected_jobs(jobs), args.check)
        result.update({'returnedJobs': audit['returnedJobCount'], 'passedJobs': audit['passedJobCount'],
            'allOwnershipPassed': audit['allOwnershipPassed'] and len(jobs) == len(groups),
            'sourceOnly': False, 'visualAccepted': False, 'nativeRuntimeVerified': False})
    elif args.fix_jobs:
        result['fixJobs'] = [j['jobId'] for j in prepare_fix_jobs(jobs, args.check)]
    elif args.select_fixes:
        select_fixes(jobs, args.check)
        result['selection'] = json.loads((HERE / 'selected-mothers.json').read_bytes())
    elif not (args.source or args.jobs):
        manifest = export_native(source, jobs, args.check)
        result.update({'nativeResources': len(manifest['items']), 'nativeDiskReadbackPassed': True,
            'sourceOnly': False, 'actualArtworkComplete': True, 'nativeExported': True,
            'visualAccepted': False, 'nativeRuntimeVerified': False, 'fullGameArtComplete': False})
    print(json.dumps(result))


if __name__ == '__main__':
    main()
