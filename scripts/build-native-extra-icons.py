"""Prepare complete original icon evidence and explicit own-art sheet requests.

The selection is a native-path plan, not an inferred merchandise ID mapping.
Only exact size+decoded-RGBA classes may share own artwork. Source alpha is
never used to mask generated paint. Image generation is performed externally
through the host tool and must supply its real submission/result records.
"""
import argparse
from collections import Counter
import hashlib
from importlib import util
import io
import json
from pathlib import Path
import zipfile

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / 'assets/native-client-ui/extra-icons-v1'
PLAN = ROOT / 'docs/native-extra-icons-plan-20261116.json'
DOC = ROOT / 'docs/NATIVE_EXTRA_ICONS_20261116.md'
ARCHIVE = ROOT / '.artifacts/reference-inputs/QQTang-Local-v1.3.4.zip'
ARCHIVE_SHA = 'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7'
PREFIX = 'QQTang-Local/runtime/client-patched/'
spec = util.spec_from_file_location('extra_icons_codec', ROOT / 'scripts/native-ui-format.py')
codec = util.module_from_spec(spec)
spec.loader.exec_module(codec)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def ref(path, expected=None):
    path = path.resolve(strict=True)
    if not path.is_relative_to(ROOT):
        raise ValueError('Extra-icon reference escaped checkout')
    value = {'file': path.relative_to(ROOT).as_posix(), 'sha256': sha(path.read_bytes())}
    if expected is not None and value['sha256'] != expected:
        raise ValueError(f'Extra-icon input hash changed: {path}')
    return value


def save(path, data, check=False):
    resolved = path.resolve()
    if resolved not in (PLAN.resolve(), DOC.resolve()) and not resolved.is_relative_to(HERE.resolve()):
        raise ValueError('Extra-icon output escaped isolated batch')
    for parent in (path, *path.parents):
        if parent == ROOT:
            break
        if parent.exists() and (parent.is_symlink() or parent.is_junction()):
            raise ValueError('Extra-icon output traverses link')
    if check:
        if path.read_bytes() != data:
            raise ValueError(f'Extra-icon byte replay differs: {path}')
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)


def save_json(path, value, check=False):
    save(path, (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode('utf-8'), check)


def save_png(path, image, check=False):
    stream = io.BytesIO()
    image.save(stream, format='PNG', optimize=True)
    save(path, stream.getvalue(), check)


def contact(classes, path, check=False, columns=6):
    cell_w, cell_h = 230, 230
    sheet = Image.new('RGB', (columns * cell_w, ((len(classes) + columns - 1) // columns) * cell_h), '#eee8dc')
    draw = ImageDraw.Draw(sheet)
    for ordinal, record in enumerate(classes):
        left, top = ordinal % columns * cell_w, ordinal // columns * cell_h
        with Image.open(ROOT / record['sourcePng']['file']) as image:
            picture = image.convert('RGBA')
        scale = min(3, 162 / picture.width, 164 / picture.height)
        picture = picture.resize((round(picture.width * scale), round(picture.height * scale)), Image.Resampling.NEAREST)
        sheet.paste(picture, (left + (cell_w - picture.width) // 2, top + 34 + (164 - picture.height) // 2), picture)
        draw.text((left + 5, top + 4), f'C{record["classIndex"]:03} {record["positions"][0]["nativePath"].split("/")[-1]}', fill='#243d3a')
        draw.text((left + 5, top + 20), f'{record["size"]}  aliases:{len(record["positions"])}', fill='#243d3a')
        draw.text((left + 5, top + 208), f'first offset {record["positions"][0]["frameOffset"]}', fill='#243d3a')
    save_png(path, sheet, check)
    return ref(path)


def prepare_sources(selection, check=False):
    with ARCHIVE.open('rb') as stream:
        if hashlib.file_digest(stream, 'sha256').hexdigest() != ARCHIVE_SHA:
            raise ValueError('Pinned original archive changed')
    package_path, index_path = ROOT / '.artifacts/reference-inputs/object.pkg', ROOT / '.artifacts/reference-inputs/object.idx'
    package, index = package_path.read_bytes(), index_path.read_bytes()
    packed_entries = {e['path'].replace(chr(92), '/').casefold(): e
                      for e in codec.reader.parse_index(index, len(package))['entries']}
    records, classes, by_pixels = [], [], {}
    with zipfile.ZipFile(ARCHIVE) as archive:
        if archive.read(PREFIX + 'data/object.pkg') != package or archive.read(PREFIX + 'data/object.idx') != index:
            raise ValueError('Original package/index copies differ from pinned ZIP')
        for chosen in selection['resources']:
            native_path = chosen['nativePath']
            member = PREFIX + native_path
            original = archive.read(member)
            packed_entry = packed_entries.get(native_path.casefold())
            if packed_entry:
                packed_raw, _ = codec.reader.unpack_resource(package, packed_entry)
                if packed_raw != original:
                    raise ValueError('Icon has conflicting loose/package source bytes')
            if chosen.get('sourceSha256') and sha(original) != chosen['sourceSha256']:
                raise ValueError('Selected source native SHA changed')
            metadata, _ = codec.reader.inspect_dimg(original, metadata_only=True)
            if not metadata['strictDeclaredStructureAccepted'] or metadata['trailingByteLength']:
                raise ValueError('Source icon is not strict supported DIMG')
            positions = []
            for frame in metadata['frames']:
                position = {'nativePath': native_path, 'frameIndex': frame['index'], 'empty': frame['empty'],
                            'frameOffset': frame.get('frameOffset'), 'classIndex': None}
                if not frame['empty']:
                    picture = codec.decode_native_frame(original, frame)
                    key = (picture.size, sha(picture.tobytes()))
                    if key not in by_pixels:
                        class_index = len(classes)
                        by_pixels[key] = class_index
                        png = HERE / 'source-decoded' / f'class-{class_index:03}.png'
                        save_png(png, picture, check)
                        record = {'classIndex': class_index, 'size': list(picture.size), 'decodedRgbaSha256': key[1],
                                  'sourcePng': ref(png), 'sourceAlphaExtrema': list(picture.getchannel('A').getextrema()),
                                  'positions': []}
                        classes.append(record)
                    position['classIndex'] = by_pixels[key]
                    classes[position['classIndex']]['positions'].append(position.copy())
                positions.append(position)
            records.append({**chosen, 'sourceSha256': sha(original), 'sourceArchiveMember': member,
                            'sourceLoose': True, 'sourcePacked': packed_entry is not None,
                            'declaredFramePositions': metadata['frameCount'],
                            'decodedNonemptyPositions': sum(not f['empty'] for f in metadata['frames']),
                            'metadata': metadata, 'positions': positions})
    contacts = []
    for group in sorted({r['category'] for r in records}):
        selected = [c for c in classes if any(p['nativePath'].split('/')[3] == group for p in c['positions'])]
        contacts.append({'category': group, **contact(selected, HERE / 'source-contacts' / f'{group}.png', check)})
    source = {'schemaVersion': 1, 'sourceArchive': ref(ARCHIVE), 'sourcePackage': ref(package_path), 'sourceIndex': ref(index_path),
              'selection': ref(HERE / 'source-selection.json'),
              'resources': records, 'uniqueRgbaClasses': classes, 'sourceContacts': contacts,
              'sourceResourceCount': len(records), 'declaredFramePositions': sum(r['declaredFramePositions'] for r in records),
              'decodedNonemptyPositions': sum(r['decodedNonemptyPositions'] for r in records),
              'independentRgbaClasses': len(classes), 'sourceProgramsExecuted': False,
              'catalogMerchandiseIdMappingInferred': False, 'sourceAlphaUsedToMaskOwnArt': False,
              'nativeTimingVerified': False, 'visualAccepted': False, 'nativeRuntimeVerified': False}
    save_json(HERE / 'source-records.json', source, check)
    return source


def prepare_jobs(source, check=False):
    semantics = json.loads((HERE / 'source-semantics.json').read_bytes())
    by_class = {r['classIndex']: r for r in source['uniqueRgbaClasses']}
    if set(map(int, semantics['classes'])) != set(by_class):
        raise ValueError('Every independent source class needs an inspected semantic request')
    jobs = []
    styles = [ROOT / 'references/image/01-mail-event.png', ROOT / 'references/image/team-ui-v2.png']
    layouts = {'light': (3, 1), 'npcIcon': (7, 1), 'pet': (6, 3), 'petItem': (5, 2)}
    for category, (columns, rows) in layouts.items():
        records = [c for c in source['uniqueRgbaClasses']
                   if any(p['nativePath'].split('/')[3] == category for p in c['positions'])]
        if len(records) != columns * rows:
            raise ValueError('Requested sheet must contain complete exact cells without placeholders')
        source_contact = contact(records, HERE / 'job-source-contacts' / f'{category}.png', check, columns)
        prompt = ('为我们原创游戏《灵葫大作战》绘制一张真正透明RGBA的道家Q版高清手绘UI资源母图。'
            f'严格{columns}列×{rows}行，恰好{len(records)}个完整独立格，横向逐行顺序；没有多余格、空位或占位图。'
            '所有格边界只由等分坐标定义，不画网格线、标签、字母、编号或文字。每个格四边至少24个实际透明像素，'
            '相邻格之间至少48像素透明沟槽；不能让光效、飘带、耳朵、羽翼或装饰跨格，不能截断主体。'
            '背景全部真实Alpha0，不使用棋盘、白底、彩底、灰雾、底板、落地投影或背景矩形。'
            '附件1邮件和附件2组队图只参考细腻道家Q版画法：玉绿、象牙白、暖金，朱砂和桃粉点缀，'
            '饱满圆润，柔和手绘明暗，清楚轮廓，避免塑料3D、照片写实、硬边像素、模糊拉伸、噪点与水印。'
            '附件3是原客户端源格的功能、数量、朝向和动作结构参照；其中旧角色、面部、线条、颜色像素和Alpha轮廓不能复制描摹。'
            '全部改成下述新的自有道家身份和细节，不能把不同格画成同一张通用物品；只按明确相同的原RGBA类共享一次。'
            '这是UI库存/头像图标，不是世界角色动作，不画游戏画面或新的交互界面。每格内主体独立居中，完整保留配件。\n\n')
        if category == 'npcIcon':
            prompt += ('本张是7列单行、七个不同人物的头肩胸像。每个人只到胸部，不要画全身小人；头饰、头发、肩部完整，'
                       '下缘胸像自然结束但离格底仍留透明边，角色可略朝画面右。七人脸型年龄表情服饰明显不同，不套相同脸。\n')
        elif category == 'pet':
            prompt += ('本张18只不同自有灵宠，完整单体，禁止腾讯企鹅形象、现有动画角色或其他品牌宠物；'
                       '改画条目指定的鹤、墨灵等原创身份。所有尾、翅、耳、冠与手持法器完整且不跨格。\n')
        elif category == 'light':
            prompt += ('三个技能图标本体均含圆润玉绿暖金边的方牌，牌内为低对比青玉釉底；牌外透明，'
                       '三种技能动作清楚不同，不把整张sheet画成一块大面板。\n')
        for ordinal, record in enumerate(records):
            description = semantics['classes'][str(record['classIndex'])]
            prompt += f'格{ordinal + 1}（行{ordinal // columns + 1}列{ordinal % columns + 1}）：{description["ownArtworkRequest"]}\n'
        prompt_path = HERE / 'prompts' / f'{category}.txt'
        save(prompt_path, prompt.encode('utf-8'), check)
        jobs.append({'jobId': 'extra-' + category, 'category': category,
            'motherOutput': (HERE / f'mother-{category}-v1.png').relative_to(ROOT).as_posix(),
            'generationRecordOutput': (HERE / f'mother-{category}-v1.png.generation.json').relative_to(ROOT).as_posix(),
            'grid': {'columns': columns, 'rows': rows, 'cellCount': len(records), 'order': 'row-major'},
            'prompt': ref(prompt_path), 'referencesInActualAttachmentOrder': [ref(p) for p in styles] + [source_contact],
            'transparentBackground': True, 'minimumTransparentMarginPx': 24, 'visibleAlphaGateThreshold': 8,
            'cells': [{'slot': ordinal, 'classIndex': c['classIndex'], 'sourceSize': c['size'],
                       'sourceDecodedRgbaSha256': c['decodedRgbaSha256'], 'sourcePositions': c['positions'],
                       'sourceVisualObservation': semantics['classes'][str(c['classIndex'])]['sourceVisualObservation'],
                       'ownArtworkRequest': semantics['classes'][str(c['classIndex'])]['ownArtworkRequest']}
                      for ordinal, c in enumerate(records)]})
    job_file = HERE / 'generation-jobs.json'
    save_json(job_file, {'schemaVersion': 1, 'scope': 'Complete extra native icon paths with independently painted exact RGBA classes',
                        'sourceRecords': ref(HERE / 'source-records.json'), 'sourceSemantics': ref(HERE / 'source-semantics.json'),
                        'jobs': jobs, 'jobCount': len(jobs), 'imageModelInvokedByConverter': False,
                        'actualModel': None, 'actualQuality': None, 'sourceAlphaUsedToMaskOwnArt': False,
                        'visualAccepted': False, 'nativeRuntimeVerified': False}, check)
    stage_plan = {'schemaVersion': 1, 'capturedOn': '2026-11-16', 'sourceRecords': ref(HERE / 'source-records.json'),
                    'generationJobs': ref(job_file), 'sourceResourceCount': len(source['resources']),
                    'declaredFramePositions': source['declaredFramePositions'],
                    'decodedNonemptyPositions': source['decodedNonemptyPositions'],
                    'independentRgbaClasses': source['independentRgbaClasses'],
                    'categoryResourceCounts': dict(sorted(Counter(r['category'] for r in source['resources']).items())),
                    'sourceAlphaUsedToMaskOwnArt': False, 'catalogMerchandiseIdMappingInferred': False,
                    'nativeTimingVerified': False, 'nativeRuntimeVerified': False, 'visualAccepted': False,
                    'ownArtworkMothersReceived': False, 'installedToClient': False, 'fullGameArtComplete': False}
    save_json(HERE / 'source-plan.json', stage_plan, check)
    if not (HERE / 'manifest.json').is_file():
        save_json(PLAN, stage_plan, check)
    return jobs


def verified_generation(job):
    mother, generation_path = ROOT / job['motherOutput'], ROOT / job['generationRecordOutput']
    generation = json.loads(generation_path.read_bytes())
    mother_ref, generation_ref = ref(mother), ref(generation_path)
    if (generation['file'], generation['sha256']) != (mother_ref['file'], mother_ref['sha256']):
        raise ValueError('Returned mother differs from its true generation record')
    prompt = generation['prompt']
    actual_prompt = (ROOT / ref(ROOT / prompt['file'], prompt['sha256'])['file']).read_text('utf-8')
    submission = generation['submission']
    submitted = json.loads((ROOT / ref(ROOT / submission['file'], submission['sha256'])['file']).read_bytes())
    if submitted['tool'] != 'image_gen.imagegen' or submitted['input']['prompt'] != actual_prompt:
        raise ValueError('Exact actual prompt differs from actual host submission')
    if submitted['input'].get('transparent_background') is not True:
        raise ValueError('Actual mother submission did not request transparent background')
    actual_refs = [ref(Path(name)) for name in submitted['input']['referenced_image_paths']]
    expected_refs = job['referencesInActualAttachmentOrder']
    if actual_refs != expected_refs:
        raise ValueError('Actual source/style PNG attachment order or SHA differs from planned job')
    generation_refs = [{k: row[k] for k in ('file', 'sha256')} for row in generation['references']]
    if generation_refs != actual_refs:
        raise ValueError('Generation references do not match actual submitted PNGs')
    result = generation['returnedMetadata']
    ref(ROOT / result['file'], result['sha256'])
    planned_prompt = (ROOT / job['prompt']['file']).read_text('utf-8')
    if planned_prompt not in actual_prompt.replace('\\n', '\n'):
        raise ValueError('Actual host prompt omits or changes the complete planned cell contract')
    return mother_ref, generation_ref, generation


def prepare_fix_jobs(jobs, check=False):
    requests = []
    notes = []
    for job in jobs:
        mother, generation_ref, generation = verified_generation(job)
        try:
            _, audit = inspected_mother(job)
            notes.append({'jobId': job['jobId'], 'mother': mother, 'generationRecord': generation_ref,
                          'initialGatePassed': True, 'cells': audit['cells']})
        except ValueError as exc:
            notes.append({'jobId': job['jobId'], 'mother': mother, 'generationRecord': generation_ref,
                          'initialGatePassed': False, 'initialGateFailure': str(exc)})
        if job['category'] not in ('npcIcon', 'pet'):
            continue
        category = job['category']
        prompt = ('编辑附件1这张已经绘好的原创道家Q版UI母图。保留附件1的精细手绘质感、色彩、人物身份、表情、配件与严格格序。'
            '附件2和3仅为已确认美术风格，附件4只核对格序和功能结构，不复制旧形象或原Alpha。'
            f'保持{job["grid"]["columns"]}列×{job["grid"]["rows"]}行、共{len(job["cells"])}格，不新增格、字、网格线、标签或背景。'
            '必须真正RGBA透明背景，所有主体之外Alpha0；彻底去除现图连接格子的米白底、彩色雾、灰底、投影、边缘背景残带与杂色噪点。'
            '这不是把米白背景调浅，不能烘焙棋盘或黑白底；保存主体自己的白衣、毛发、羽毛和高光不透明。'
            '把每一个完整主体按原格中心等比例缩小到约80%，完整放回本格，四边至少24px实际透明边，'
            '相邻格至少48px完全透明沟槽，不裁掉耳、帽、头发、杖、翅或尾，不把不同主体连起来。\n\n')
        if category == 'npcIcon':
            prompt += ('本张7列单行，七个完整头肩胸像身份都保持，依次为云游货郎童、赤叶狐灵少女、巡山剑卫、白眉观主、'
                '桂庭女仙、开朗石匠、老采晶匠。仅去连成条的米白背景并为七个独立肖像补足四周透明空隙。'
                '保持第4人的如意杖、第6人的灯帽和石锤、第7人的灯帽和小镐，不能裁断这些可见配件；'
                '只显示到胸部，不扩成全身，人物不能越格。')
        else:
            prompt += ('本张6列×3行18只灵宠，其余16只保持附件1实际造型与动作。特别重绘第二行第4格与第二行第5格：'
                '它们现在仍画成黑白圆胖企鹅，必须替换为真正原创的白鹤，不能只沿用名字。\n'
                '第二行第4格：金冠白鹤童，有明显细长弯颈、额顶小羽冠、细长金色鹤喙、较修长的双腿、纯象牙白翅，'
                '翡翠与暖金道家饰品，保留金冠、朱砂围巾、画面左侧云头金权杖。\n'
                '第二行第5格：寒玉白鹤使，有明显细长弯颈、额顶小羽冠、细长鹤喙、较修长的双腿、白翼，'
                '保留青玉云纹眼罩、桃粉围巾和画面左侧冰玉如意杖，神态机灵略朝右。\n'
                '两只都不能黑白圆球身、短橙鸭嘴、黑翅、企鹅站姿或腾讯企鹅剪影；新鹤连颈、腿和法器完整留在各自格。')
        prompt += '\n这是一次真实图像编辑，不能靠后期抠色删背景；不要改变其余已正确主体的身份。\n'
        prompt_path = HERE / 'prompts' / f'{category}-fix-01.txt'
        save(prompt_path, prompt.encode('utf-8'), check)
        requests.append({'jobId': job['jobId'] + '-fix-01', 'repairsJobId': job['jobId'],
            'motherOutput': (HERE / f'mother-{category}-fixed-v1.png').relative_to(ROOT).as_posix(),
            'generationRecordOutput': (HERE / f'mother-{category}-fixed-v1.png.generation.json').relative_to(ROOT).as_posix(),
            'grid': job['grid'], 'prompt': ref(prompt_path),
            'referencesInActualAttachmentOrder': [mother, *job['referencesInActualAttachmentOrder']],
            'transparentBackground': True, 'cells': job['cells'], 'minimumTransparentMarginPx': 24,
            'visibleAlphaGateThreshold': 8, 'originalFailedMother': mother,
            'originalGenerationRecord': generation_ref, 'rootVisualReviewRequired': True})
    save_json(HERE / 'initial-mother-audit.json', {'schemaVersion': 1, 'items': notes,
        'sourceOfObservations': 'Actual source and returned mother images inspected; actual raw alpha measured',
        'knownSemanticFailures': ['pet row2 col4 and col5 remained penguin-shaped despite crane names'],
        'pixelCodeBackgroundKeyingPermitted': False, 'failedRawMothersPreserved': True}, check)
    save_json(HERE / 'fix-generation-jobs.json', {'schemaVersion': 1, 'jobs': requests,
        'imageModelInvokedByConverter': False, 'requiresRealHostImageEdit': True,
        'initialMotherAudit': ref(HERE / 'initial-mother-audit.json')}, check)
    return requests


def inspected_mother(job):
    mother_ref, generation_ref, generation = verified_generation(job)
    entries, proofs, cuts, nominal_proofs = [], [], [], []
    columns, rows = job['grid']['columns'], job['grid']['rows']
    with Image.open(ROOT / mother_ref['file']) as mother:
        if mother.mode != 'RGBA' or list(mother.size) != generation['nativeSize']:
            raise ValueError('Mother must have recorded native RGBA geometry')
        extrema = mother.getchannel('A').getextrema()
        if extrema[0] != 0 or extrema[1] < 200:
            raise ValueError(f'Mother lacks real transparent/visible alpha: {extrema}')
        visible = mother.getchannel('A').point(lambda value: 255 if value >= 8 else 0)

        def corridor_cut(length, nominal, radius, is_clear, is_empty_pixel, axis, row=None):
            candidates = range(max(24, nominal - radius), min(length - 24, nominal + radius) + 1)
            preferred = [cut for cut in candidates if is_clear(cut, 24, 24)]
            clear = preferred or [cut for cut in candidates if is_clear(cut, 1, 2)]
            if not clear:
                raise ValueError(f'No three-pixel alpha>=8 empty {axis} ownership corridor near {nominal}')
            actual = min(clear, key=lambda cut: (abs(cut - nominal), cut))
            left, right = actual, actual
            while left > 0 and is_empty_pixel(left - 1):
                left -= 1
            while right < length and is_empty_pixel(right):
                right += 1
            cuts.append({'axis': axis, 'row': row, 'nominal': nominal, 'actual': actual,
                         'verifiedEmptyCutGutterOnAxis': [actual - 1, actual + 2], 'requiredTrueEmptyCutGutterPx': 3,
                         'completeActualEmptyRunOnAxis': [left, right], 'completeActualEmptyRunLengthPx': right - left,
                         'requested48PixelCorridorAchieved': bool(preferred),
                         'threshold': 8, 'visibleComponentPixelsDeleted': 0})
            return actual

        ycuts = [0]
        for row in range(1, rows):
            nominal = mother.height * row // rows
            ycuts.append(corridor_cut(mother.height, nominal, max(4, mother.height // rows // 5),
                lambda cut, left, right: visible.crop((0, cut - left, mother.width, cut + right)).getbbox() is None,
                lambda pixel: visible.crop((0, pixel, mother.width, pixel + 1)).getbbox() is None, 'y'))
        ycuts.append(mother.height)
        row_xcuts = []
        for row in range(rows):
            xcuts = [0]
            for column in range(1, columns):
                nominal = mother.width * column // columns
                xcuts.append(corridor_cut(mother.width, nominal, max(4, mother.width // columns // 5),
                    lambda cut, left, right: visible.crop((cut - left, ycuts[row], cut + right, ycuts[row + 1])).getbbox() is None,
                    lambda pixel: visible.crop((pixel, ycuts[row], pixel + 1, ycuts[row + 1])).getbbox() is None,
                    'x', row))
            xcuts.append(mother.width)
            if xcuts != sorted(set(xcuts)):
                raise ValueError('Own icon column ownership cuts overlap')
            row_xcuts.append(xcuts)
        if ycuts != sorted(set(ycuts)):
            raise ValueError('Own icon row ownership cuts overlap')
        reconstructed = Image.new('RGBA', mother.size)
        for slot, cell in enumerate(job['cells']):
            column, row = slot % columns, slot // columns
            xcuts = row_xcuts[row]
            rect = [xcuts[column], ycuts[row], xcuts[column + 1], ycuts[row + 1]]
            picture = mother.crop(rect)
            reconstructed.paste(picture, (rect[0], rect[1]))
            alpha = picture.getchannel('A')
            bounds = alpha.point(lambda value: 255 if value >= 8 else 0).getbbox()
            if bounds is None:
                raise ValueError(f'Painted class {cell["classIndex"]} has no visible own subject')
            margins = [bounds[0], bounds[1], picture.width - bounds[2], picture.height - bounds[3]]
            if min(margins) < 1:
                raise ValueError('Own visible subject touches its actual ownership boundary')
            padded = Image.new('RGBA', (picture.width + 48, picture.height + 48))
            padded.paste(picture, (24, 24))
            if padded.crop((24, 24, 24 + picture.width, 24 + picture.height)).tobytes() != picture.tobytes():
                raise ValueError('Transparent canvas extension changed original straight RGBA')
            padded_margins = [value + 24 for value in margins]
            content = picture.crop(bounds)
            low_tail_pixels = sum(alpha.histogram()[1:8]) - sum(content.getchannel('A').histogram()[1:8])
            visible_before = sum(alpha.histogram()[8:])
            visible_after = sum(content.getchannel('A').histogram()[8:])
            if visible_before != visible_after:
                raise ValueError('Visible own components were lost at crop')
            operation = {'type': 'whole own mother ownership cell plus own alpha>=8 content bounds',
                'sourceCellRectLTRB': rect, 'contentRectWithinCellLTRB': list(bounds),
                'rawContentRectWithinOwnershipCellLTRB': list(bounds),
                'contentRectWithinPackagedCellLTRB': [value + 24 for value in bounds],
                'actualVisibleAlphaThreshold': 8, 'minimumVisibleTransparentMarginsPx': margins,
                'rawRequested24PxMarginsAchieved': min(margins) >= 24,
                'packagedCanvasPaddingLTRB': [24, 24, 24, 24],
                'packagedVisibleTransparentMarginsPx': padded_margins,
                'canvasPasteUsedAlphaMask': False, 'cropBackStraightRgbaExactlyMatchesOriginalCell': True,
                'canvasPaddingAffectsNativeSubjectFit': False, 'backgroundKeyingPerformed': False,
                'ownVisiblePixelsBeforeAndAfterCrop': [visible_before, visible_after],
                'ownAlpha1To7TailPixelsOutsideContentCrop': low_tail_pixels,
                'wholeUnfilteredCellPreserved': True, 'largestComponentSelectionPerformed': False,
                'sourceAlphaUsedToMaskOwnArt': False, 'sourceRgbReused': False, 'newModelGeneration': False}
            entries.append({'classIndex': cell['classIndex'], 'wholeCell': padded, 'rawOwnershipCell': picture, 'content': content,
                            'mother': mother_ref, 'generationRecord': generation_ref, 'operation': operation})
            proofs.append({'classIndex': cell['classIndex'], 'slot': slot, 'sourceCellRectLTRB': rect,
                           'alpha8BBox': list(bounds), 'visibleTransparentMarginsPx': margins,
                           'rawRequested24PxMarginsAchieved': min(margins) >= 24,
                           'packagedCanvasPaddingLTRB': [24, 24, 24, 24],
                           'packagedVisibleTransparentMarginsPx': padded_margins,
                           'cropBackOriginalRgbaVerified': True,
                           'lowAlphaTailCropPixels': low_tail_pixels, 'passed': True})
            nominal = [mother.width * column // columns, mother.height * row // rows,
                       mother.width * (column + 1) // columns, mother.height * (row + 1) // rows]
            original_bbox = visible.crop(nominal).getbbox()
            nominal_proofs.append({'slot': slot, 'nominalRectLTRB': nominal, 'rawAlpha8BBox': list(original_bbox),
                'rawVisibleMarginsPx': [original_bbox[0], original_bbox[1], nominal[2] - nominal[0] - original_bbox[2],
                                       nominal[3] - nominal[1] - original_bbox[3]]})
        if reconstructed.tobytes() != mother.tobytes():
            raise ValueError('Ownership partition did not preserve every original mother RGBA byte')
    return entries, {'jobId': job['jobId'], 'mother': mother_ref, 'generationRecord': generation_ref,
        'nativeSize': generation['nativeSize'], 'alphaExtrema': list(extrema), 'cells': proofs,
        'ownershipCuts': cuts, 'equalGridCutsAdjusted': any(c['nominal'] != c['actual'] for c in cuts),
        'rawNominalCellMargins': nominal_proofs, 'originalEntireMotherRgbaReconstructedExactly': True,
        'rawRequested24pxMarginWarning': any(not c['rawRequested24PxMarginsAchieved'] for c in proofs),
        'artworkWarnings': ['raw-requested-24px-per-side-not-achieved-complete-cell-canvas-padded']
                           if any(not c['rawRequested24PxMarginsAchieved'] for c in proofs) else [],
        'requestedMotherMarginPx': 24, 'requestedMotherInterCellCorridorPx': 48,
        'actualOwnershipCutEmptyGutterPx': 3, 'packagedCanvasPaddingPerSidePx': 24,
        'sourceAlphaMaskUsed': False, 'passed': True}


def selected_jobs(jobs):
    path = HERE / 'selected-mothers.json'
    if not path.is_file():
        return jobs
    selection = json.loads(path.read_bytes())
    fix_path = HERE / 'fix-generation-jobs.json'
    fixes = {j['jobId']: j for j in json.loads(fix_path.read_bytes())['jobs']}
    result = []
    for job in jobs:
        override = selection['overrides'].get(job['jobId'])
        if override is None:
            result.append(job)
            continue
        fix = fixes[override['fixJobId']]
        if fix['repairsJobId'] != job['jobId'] or fix['cells'] != job['cells'] or fix['grid'] != job['grid']:
            raise ValueError('Selected repair changed the original source class/slot contract')
        ref(ROOT / override['mother']['file'], override['mother']['sha256'])
        ref(ROOT / override['generationRecord']['file'], override['generationRecord']['sha256'])
        if (fix['motherOutput'], fix['generationRecordOutput']) != (override['mother']['file'], override['generationRecord']['file']):
            raise ValueError('Selected repair file is not the recorded exact repair job output')
        result.append({**job, **fix, 'originalJobId': job['jobId'], 'selection': ref(path)})
    return result


def select_fixes(jobs, check=False):
    fixes = json.loads((HERE / 'fix-generation-jobs.json').read_bytes())
    overrides = {}
    for fix in fixes['jobs']:
        mother, generation, _ = verified_generation(fix)
        inspected_mother(fix)
        overrides[fix['repairsJobId']] = {'mother': mother, 'generationRecord': generation,
                                        'fixJobId': fix['jobId'], 'repairJobFile': ref(HERE / 'fix-generation-jobs.json')}
    save_json(HERE / 'selected-mothers.json', {'schemaVersion': 1, 'overrides': overrides,
        'failedOriginalMothersRemainRecorded': True, 'initialAudit': ref(HERE / 'initial-mother-audit.json'),
        'selectionVisualAccepted': False}, check)


def native_contacts(source, resources, check=False):
    by_path = {r['nativePath']: r for r in resources}
    contacts = []
    for category in sorted({r['category'] for r in resources}):
        classes = [c for c in source['uniqueRgbaClasses']
                   if c['positions'][0]['nativePath'].split('/')[3] == category]
        columns, cell_w, cell_h = 6, 230, 480
        rows = (len(classes) + columns - 1) // columns
        sheet = Image.new('RGB', (columns * cell_w, rows * cell_h), '#eee8dc')
        draw = ImageDraw.Draw(sheet)
        for ordinal, original_class in enumerate(classes):
            left, top = ordinal % columns * cell_w, ordinal // columns * cell_h
            position = original_class['positions'][0]
            own = by_path[position['nativePath']]
            frame = own['frames'][position['frameIndex']]
            for row, (filename, background, label) in enumerate([
                (original_class['sourcePng']['file'], '#eee8dc', 'source'),
                (frame['file'], '#eee8dc', 'own-light'), (frame['file'], '#173e36', 'own-dark')]):
                y = top + row * 160
                draw.rectangle((left, y, left + cell_w - 1, y + 159), fill=background)
                with Image.open(ROOT / filename) as image:
                    picture = image.convert('RGBA')
                scale = min(2, 208 / picture.width, 118 / picture.height)
                picture = picture.resize((round(picture.width * scale), round(picture.height * scale)), Image.Resampling.NEAREST)
                sheet.paste(picture, (left + (cell_w - picture.width) // 2, y + 29 + (118 - picture.height) // 2), picture)
                draw.text((left + 5, y + 4), f'{label} C{original_class["classIndex"]:03} {original_class["size"]}',
                          fill='#f7efd8' if row == 2 else '#243d3a')
        path = HERE / 'native-contacts' / f'{category}.png'
        save_png(path, sheet, check)
        contacts.append({'category': category, **ref(path)})
    return contacts


def export_native(source, jobs, check=False):
    # Reuse only the independently corrected recursive reference verifier;
    # no frozen batch writer or artwork transformation is called.
    evidence_spec = util.spec_from_file_location('extra_icons_evidence', ROOT / 'scripts/build-native-ready-world.py')
    evidence_helper = util.module_from_spec(evidence_spec)
    evidence_spec.loader.exec_module(evidence_helper)
    painted, audits, verified = {}, [], {}
    for job in jobs:
        entries, audit = inspected_mother(job)
        audits.append(audit)
        lineage = {'generationRecord': audit['generationRecord']}
        if (HERE / 'initial-mother-audit.json').is_file():
            lineage['initialMotherAudit'] = ref(HERE / 'initial-mother-audit.json')
        if (HERE / 'selected-mothers.json').is_file():
            lineage['selectedMothers'] = ref(HERE / 'selected-mothers.json')
        for row in evidence_helper.paint_evidence(lineage):
            verified[row['file']] = row
            if row['file'].endswith('.generation.json'):
                generation = json.loads((ROOT / row['file']).read_bytes())
                if isinstance(generation.get('prompt'), dict):
                    actual_prompt = generation['prompt']
                    prompt_ref = ref(ROOT / actual_prompt['file'], actual_prompt['sha256'])
                    verified[prompt_ref['file']] = prompt_ref
        for entry in entries:
            if entry['classIndex'] in painted:
                raise ValueError('A source RGBA class was painted more than once')
            painted[entry['classIndex']] = entry
    if set(painted) != {c['classIndex'] for c in source['uniqueRgbaClasses']}:
        raise ValueError('Missing independently painted original RGBA classes')
    save_json(HERE / 'mother-gutter-audit.json', {'schemaVersion': 1, 'items': audits,
        'visibleAlphaThreshold': 8, 'requestedRawMarginPx': 24, 'requestedRawCorridorPx': 48,
        'actualRequiredEmptyCutGutterPx': 3, 'packagedCanvasPaddingPerSidePx': 24,
        'rawRequested24pxNotAssumedPassed': True, 'passed': True,
        'visualAccepted': False, 'nativeRuntimeVerified': False}, check)
    own_images, own_records = {}, {}
    for original_class in source['uniqueRgbaClasses']:
        class_index = original_class['classIndex']
        entry = painted[class_index]
        raw_cell_path = HERE / 'raw-ownership-cells' / f'class-{class_index:03}.png'
        save_png(raw_cell_path, entry['rawOwnershipCell'], check)
        cell_path = HERE / 'painted-cells' / f'class-{class_index:03}.png'
        save_png(cell_path, entry['wholeCell'], check)
        content = entry['content']
        width, height = original_class['size']
        scale = min(width / content.width, height / content.height) * .96
        extent = [max(1, round(content.width * scale)), max(1, round(content.height * scale))]
        position = [(width - extent[0]) // 2, (height - extent[1]) // 2]
        picture = Image.new('RGBA', (width, height))
        scaled = content.convert('RGBa').resize(tuple(extent), Image.Resampling.LANCZOS).convert('RGBA')
        picture.alpha_composite(scaled, tuple(position))
        if sum(picture.getchannel('A').histogram()[8:]) != sum(scaled.getchannel('A').histogram()[8:]):
            raise ValueError('Native static icon frame clips own visible components')
        operation = {'type': 'complete independent static UI icon, own content only, uniform centered fit',
            'sourceContentSize': list(content.size), 'uniformScale': scale, 'scaledSize': extent, 'placementPx': position,
            'targetFrameSize': [width, height], 'resampler': 'premultiplied-alpha LANCZOS',
            'sourceRawFrameOffsetAppliedAfterRaster': True, 'visibleOwnComponentsClipped': False,
            'sourceAlphaUsedToMaskOwnArt': False, 'originalRgbCopied': False, 'worldAnimationInvented': False,
            'newModelGeneration': False}
        provenance = {'schemaVersion': 1, 'classIndex': class_index, 'file': ref(cell_path)['file'],
            'sha256': ref(cell_path)['sha256'], 'mother': entry['mother'], 'generationRecord': entry['generationRecord'],
            'rawUnmodifiedOwnershipCell': ref(raw_cell_path),
            'sourceDecodedRgbaSha256': original_class['decodedRgbaSha256'], 'sourcePositions': original_class['positions'],
            'cellExtraction': entry['operation'], 'nativeStaticRegistration': operation,
            'visualAccepted': False, 'nativeRuntimeVerified': False}
        proof_path = Path(str(cell_path) + '.provenance.json')
        save_json(proof_path, provenance, check)
        own_images[class_index] = picture
        own_records[class_index] = {'paintedCell': ref(cell_path), 'provenance': ref(proof_path),
                                    'mother': entry['mother'], 'generationRecord': entry['generationRecord'],
                                    'artworkWarnings': [] if entry['operation']['rawRequested24PxMarginsAchieved'] else
                                        ['raw-requested-24px-per-side-not-achieved-complete-cell-canvas-padded'],
                                    'operation': operation}
    resources, class_decoded, own_to_source = [], {}, {}
    with zipfile.ZipFile(ARCHIVE) as archive:
        for original in source['resources']:
            # Later animated selections must supply their own shared registration
            # contract; independent per-phase fits are deliberately unsupported.
            if original['declaredFramePositions'] != 1:
                raise ValueError('Multi-position resource needs an explicit shared registration plan before native export')
            raw = archive.read(original['sourceArchiveMember'])
            if sha(raw) != original['sourceSha256']:
                raise ValueError('Original icon SHA changed before encoding')
            replacements = {p['frameIndex']: own_images[p['classIndex']] for p in original['positions'] if not p['empty']}
            encoded, _, _ = codec.replace_frames(raw, replacements)
            cursor = 0
            for frame in original['metadata']['frames']:
                start = frame['pixelDataOffset']
                if raw[cursor:start] != encoded[cursor:start]:
                    raise ValueError('Native icon nonpixel declarations/offsets/mode changed')
                cursor = start + frame['pixelByteLength']
            if len(raw) != len(encoded) or raw[cursor:] != encoded[cursor:] or raw == encoded:
                raise ValueError('Native icon byte extent changed or original image retained')
            after, _ = codec.reader.inspect_dimg(encoded, metadata_only=True)
            output = HERE / 'patch' / original['nativePath']
            save(output, encoded, check)
            frames = []
            for frame, binding in zip(after['frames'], original['positions'], strict=True):
                if binding['empty']:
                    frames.append({'index': frame['index'], 'empty': True})
                    continue
                picture = codec.decode_native_frame(encoded, frame)
                decoded_sha = sha(picture.tobytes())
                class_index = binding['classIndex']
                key = (picture.size, decoded_sha)
                if class_decoded.setdefault(class_index, key) != key:
                    raise ValueError('Exact original RGBA aliases lost identical own native pixels')
                if own_to_source.setdefault(key, class_index) != class_index:
                    raise ValueError('Distinct source classes collapsed to one own native raster')
                if not picture.getchannel('A').getbbox():
                    raise ValueError('A visible source icon became empty own artwork')
                decoded = HERE / 'decoded' / Path(original['nativePath']).with_suffix('') / f'{frame["index"]:03}.png'
                save_png(decoded, picture, check)
                frames.append({**ref(decoded), 'index': frame['index'], 'empty': False, 'classIndex': class_index,
                    'width': frame['width'], 'height': frame['height'], 'pixelMode': frame['pixelMode'],
                    'frameOffset': frame['frameOffset'], 'decodedRgbaSha256': decoded_sha,
                    'encodedPixelSha256': frame['encodedPixelSha256'], 'derivedFrom': own_records[class_index],
                    'nativeFrameDurationMs': None})
            resources.append({**ref(output), 'nativePath': original['nativePath'], 'category': original['category'],
                'sourceSha256': original['sourceSha256'], 'sourceLoose': original['sourceLoose'],
                'sourcePacked': original['sourcePacked'],
                'sourceDeclaredCanvas': original['metadata']['declaredCanvas'],
                'declaredFramePositions': original['declaredFramePositions'],
                'decodedNonemptyPositions': original['decodedNonemptyPositions'], 'frames': frames,
                'artworkWarnings': sorted({w for p in original['positions'] if not p['empty']
                                           for w in own_records[p['classIndex']]['artworkWarnings']}),
                'nonpixelSourceBytesPreserved': True, 'originalFrameOrderPreserved': True,
                'sourceExactRgbaAliasesPreserved': True, 'sourceAlphaReused': False, 'sourceRgbReused': False,
                'catalogMerchandiseIdMappingInferred': False, 'nativeRuntimeVerified': False,
                'nativeTimingVerified': False, 'visualAccepted': False, 'accepted': False})
    evidence = [verified[key] for key in sorted(verified)]
    contract = HERE / 'source-contract.json'
    save_json(contract, {'schemaVersion': 1, 'sourceRecords': ref(HERE / 'source-records.json'),
        'sourceArchive': ref(ARCHIVE), 'sourceArchiveSha256': ARCHIVE_SHA,
        'sourcePackage': source['sourcePackage'], 'sourceIndex': source['sourceIndex'], 'items': source['resources'],
        'sourceResourceCount': len(resources), 'declaredFramePositions': source['declaredFramePositions'],
        'decodedNonemptyPositions': source['decodedNonemptyPositions'],
        'independentRgbaClasses': source['independentRgbaClasses'], 'exactRgbaClassPositions': source['uniqueRgbaClasses'],
        'verifiedPaintEvidenceFiles': evidence, 'sourceProgramsExecuted': False, 'providedClientMutated': False,
        'catalogMerchandiseIdMappingInferred': False, 'visualAccepted': False, 'nativeRuntimeVerified': False}, check)
    previews = native_contacts(source, resources, check)
    manifest = {'schemaVersion': 1, 'scope': 'Additional complete native UI inventory icons absent from merchandise catalog',
        'sourceContract': ref(contract), 'items': resources, 'sourceResourceCount': len(resources),
        'declaredFramePositions': source['declaredFramePositions'], 'decodedNonemptyPositions': source['decodedNonemptyPositions'],
        'independentSourceRgbaClasses': len(class_decoded), 'independentOwnNativeRgbaClasses': len(own_to_source),
        'categoryResourceCounts': dict(sorted(Counter(r['category'] for r in resources).items())),
        'sourceExactRgbaAliasesPreserved': True, 'sourceAlphaReused': False, 'sourceRgbReused': False,
        'verifiedPaintEvidenceFiles': evidence, 'motherGutterAudit': ref(HERE / 'mother-gutter-audit.json'),
        'initialMotherAudit': ref(HERE / 'initial-mother-audit.json') if (HERE / 'initial-mother-audit.json').is_file() else None,
        'selectedMothers': ref(HERE / 'selected-mothers.json') if (HERE / 'selected-mothers.json').is_file() else None,
        'previews': previews,
        'converterSources': [ref(Path(__file__).resolve()), ref(ROOT / 'scripts/native-ui-format.py'),
                            ref(ROOT / 'scripts/inspect-reference-dimg.py'), ref(ROOT / 'scripts/build-native-ready-world.py')],
        'imageModelInvokedByConverter': False, 'catalogMerchandiseIdMappingInferred': False,
        'nativeRuntimeVerified': False, 'nativeTimingVerified': False, 'visualAccepted': False,
        'accepted': False, 'installedToClient': False, 'providedClientMutated': False, 'fullGameArtComplete': False}
    save_json(HERE / 'manifest.json', manifest, check)
    save_json(PLAN, {'schemaVersion': 1, 'capturedOn': '2026-11-16', 'manifest': ref(HERE / 'manifest.json'),
        'sourceRecords': ref(HERE / 'source-records.json'), 'sourceContract': ref(contract),
        'generationJobs': ref(HERE / 'generation-jobs.json'), 'sourceResourceCount': len(resources),
        'declaredFramePositions': source['declaredFramePositions'], 'decodedNonemptyPositions': source['decodedNonemptyPositions'],
        'independentSourceRgbaClasses': len(class_decoded), 'independentOwnNativeRgbaClasses': len(own_to_source),
        'categoryResourceCounts': manifest['categoryResourceCounts'], 'ownArtworkMothersReceived': True,
        'sourceAlphaUsedToMaskOwnArt': False, 'catalogMerchandiseIdMappingInferred': False,
        'nativeTimingVerified': False, 'nativeRuntimeVerified': False, 'visualAccepted': False,
        'installedToClient': False, 'providedClientMutated': False, 'fullGameArtComplete': False}, check)
    text = ('# 额外原生库存图标\n\n'
        f'{len(resources)}资源，{source["declaredFramePositions"]}个完整原位置，'
        f'{source["decodedNonemptyPositions"]}个非空位置，{len(class_decoded)}类独立源与自有原生RGBA。'
        '首批为light3、npcIcon7、pet18、petItem21；编号仅描述明确native路径，不推断商品ID或游戏功能名称。\n\n'
        '逐源静态解码并实际查看38类后，四张真实宿主image_gen母图分别绘制3个技能方牌、7个NPC胸像、'
        '18只原创灵宠和10个宠物物品。旧形象只参考图标功能与结构，NPC身份、企鹅和旧动漫相近形象均换为自有道家设计。'
        '所有母图保留真实prompt、提交参数、返回元数据、附件PNG哈希和实际尺寸；工具未披露型号与质量则保持未知。'
        '首轮NPC连成米白背景条、宠物全底Alpha最低17且两只仍呈企鹅；这些真实失败保留原母图和audit，'
        '选中修复图必须由真实image_gen编辑去底并把两只重绘为有长颈、细长喙、修长腿、白翼的鹤，不能程序抠色或只改名字。\n\n'
        '原raw请求每侧24像素/格间48像素，修复后NPC最窄空带29、宠物行间37像素，未完全达到请求，明确保留WARN。'
        '实际ownership切界优先用48像素空带，否则在至少3个真实Alpha≥8空像素的沟槽内切；阈值仍为8，未提高。'
        '每个完整原格用无mask paste加四边24像素透明canvas，裁回原格RGBA逐字节完全相同，'
        '全部格再拼回也逐字节等于整张母图；所有组件和Alpha1–7尾部均保存在raw格与包装格PNG，未抠色、删组件或重画。'
        '原道具书格切线396→397的完整空带与所有原/实际边距、切界在gutter审计逐项列出。'
        '缩放使用自有alpha≥8完整包围框，格外Alpha1–7低尾计数记录；不选择最大组件，不删除翅、耳、杖、铜钱等可见部分。'
        '仅对完整静态UI图标做等比居中缩小，原DIMG大小、mode、顺序、raw offset及全部非像素字节不变；'
        '没有使用原RGB或Alpha蒙皮，也没有借图标编造世界动画。多状态资源没有共同注册合同则拒绝导出。\n\n'
        '源2205–2209/2601/2602为7个确切同像素书图别名，2211–2213为3个晶簇别名，'
        '2214–2217为4个露珠别名；只在这些确切源RGBA相同位置共享同一自有像素，全部49路径保留。'
        '原ZIP/pkg/idx与来源链、母图、裁切、缩放、编码在--check重新核验，--check只读比较不写文件。\n\n'
        '静态source/own浅底/own深底对照用于候选检查，视觉接受、原时序、运行与整款完成仍未通过。'
        '本批不改客户端、统一包或Git，安装以统一包回执为准。\n')
    save(DOC, text.encode('utf-8'), check)
    save(HERE / 'README.md', ('# 额外原生UI图标\n\n'
        '49个明确native路径，38类独立自有画面，11个额外位置按原同RGBA别名复用。'
        '源全位置、offset和非pixel保留；真实母图来源、透明gutter与字节重放可核。'
        '视觉/运行待验，未在本批安装，整款仍未完成。\n\n'
        '[说明](../../../docs/NATIVE_EXTRA_ICONS_20261116.md)\n').encode('utf-8'), check)
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', action='store_true', help='Decode/rehash selected complete original states only')
    parser.add_argument('--jobs', action='store_true', help='Prepare exact host-tool requests after source inspection')
    parser.add_argument('--fix-jobs', action='store_true', help='Prepare exact true image edits for the failed original mothers')
    parser.add_argument('--select-fixes', action='store_true', help='Explicitly select both verified returned repairs after their gates pass')
    parser.add_argument('--check', action='store_true', help='Compare deterministic outputs; never write')
    args = parser.parse_args()
    selection = json.loads((HERE / 'source-selection.json').read_bytes())
    if len({r['nativePath'] for r in selection['resources']}) != len(selection['resources']):
        raise ValueError('Duplicate native path in source selection')
    source = prepare_sources(selection, args.check)
    if args.fix_jobs:
        prepare_fix_jobs(prepare_jobs(source, args.check), args.check)
    elif args.select_fixes:
        select_fixes(prepare_jobs(source, args.check), args.check)
    elif args.jobs:
        prepare_jobs(source, args.check)
    elif not args.source:
        jobs = prepare_jobs(source, args.check)
        export_native(source, selected_jobs(jobs), args.check)
    print(json.dumps({key: source[key] for key in ('sourceResourceCount', 'declaredFramePositions',
                                                 'decodedNonemptyPositions', 'independentRgbaClasses')}))


if __name__ == '__main__':
    main()
