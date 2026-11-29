"""Prepare original evidence and export distinct painted native prop/emote phases.

Source data is decoded statically. No original executable, launcher or PYC is run.
The root agent supplies actual host-generated sheets and their provenance records.
"""
import argparse
import hashlib
from importlib import util
import io
import json
import math
from pathlib import Path
import zlib
import zipfile

from PIL import Image, ImageDraw, __version__ as PILLOW_VERSION

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / 'assets/native-client-ui/emotion-props-motion-v1'
PLAN = ROOT / 'docs/NATIVE_EMOTION_PLAN_20261114.json'
PLAN_SHA = '41801873f00ee4169779d68f8f4211ffa478e46d36252b5752edd0b9b22cf88a'
ARCHIVE = ROOT / '.artifacts/reference-inputs/QQTang-Local-v1.3.4.zip'
ARCHIVE_SHA = 'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7'
PREFIX = 'QQTang-Local/runtime/client-patched/'
IDS = ('099', '101', '104', '107', '108', '114', '115', '124', '125', '126', '127')
EXPECTED_POSITIONS = {'099': 2, '101': 4, '104': 5, '107': 4, '108': 4,
                      '114': 2, '115': 6, '124': 2, '125': 2, '126': 2, '127': 2}
IDENTITY_REFS = {
    '101': 'assets/items/bubble-skins/fruit-dessert/icons/1486-birthday-cake-cloud-bubble.png',
    '114': 'assets/items/platform/icons/9020-rose-crystal-love-heart.png',
    '115': 'assets/items/platform/icons/9020-rose-crystal-love-heart.png',
    '124': 'assets/items/eye-adornments/icons/4504-jade-cuff-thumbs-up.png',
}
CONTACT_GROUPS = (('light-cake-sword', ('099', '101', '104')),
                  ('gas-steam-hearts', ('107', '108', '114', '115')),
                  ('gestures', ('124', '125', '126', '127')))
SHEETS = {
    'light-cake': {'grid': [3, 2], 'slots': [('099', 0), ('099', 1), ('101', 0), ('101', 1), ('101', 2), ('101', 3)]},
    'sword': {'grid': [2, 2], 'slots': [('104', 0), ('104', 2), ('104', 3), ('104', 4)]},
    'gas-steam': {'grid': [4, 2], 'slots': [('107', 0), ('107', 1), ('107', 2), ('107', 3),
                                        ('108', 0), ('108', 1), ('108', 2), ('108', 3)]},
    'hearts': {'grid': [4, 2], 'slots': [('114', 0), ('114', 1), ('115', 0), ('115', 1),
                                     ('115', 2), ('115', 3), ('115', 4), ('115', 5)]},
    'hands': {'grid': [3, 2], 'slots': [('124', 0), ('124', 1), ('125', 0),
                                    ('126', 0), ('127', 0), ('127', 1)]},
}
PHASE_DESCRIPTIONS = {
    '099': ('同一灯泡的较强暖橙外缘/亮态', '同一灯泡的另一亮度或灯晕态；不可复制第一位'),
    '101': ('同一蛋糕固定底线，较高直立烛火', '较矮烛火，原帧上边缩短1px而底线不变',
            '较高烛火，火舌向侧偏', '另一幅较矮、偏侧烛火；不可复制位1'),
    '104': ('斜向右上同一剑，刃上朱红痕，无脱离的大飞点',
            '与位0完全相同的源像素及偏移；保留重复原位',
            '同剑固定，两处朱红飞点在右侧下降', '同剑固定，一处较大朱红飞点更低',
            '同剑固定，仅小残点近消失，刃上痕仍在'),
    '107': ('固定棕色卷体，三道淡灰气线的首个弯向', '卷体大小/底线不变，灰气线相位2',
            '卷体大小/底线不变，灰气线相位3', '卷体大小/底线不变，灰气线相位4'),
    '108': ('固定右柄热杯，较连续的蒸汽首相', '固定杯体，蒸汽段向上移动/断开',
            '固定杯体，另一组蒸汽弯向/段位', '固定杯体，较散的末组蒸汽段'),
    '114': ('完整心形的较小舒张态', '完整心形的较大舒张态；两幅独立像素/几何'),
    '115': ('完整心，不能与114任一位当作源别名', '心中央裂缝初开', '裂缝更深且两侧将离开',
            '左右两半明显分开', '两片下降、破碎并缩短；不再完整心',
            '仅下缘两小片，原18×5且offset[2,14]；不得把完整心缩入'),
    '124': ('玉袖拇指向上手的首姿态', '同一手的略变拇指/掌形；源像素不同并下移1px'),
    '125': ('完整拇指向下手', '精确复用自有位0像素，但保留原offset[3,2]→[3,3]'),
    '126': ('完整双手握手', '精确复用自有位0像素，但保留原offset[1,3]→[1,4]'),
    '127': ('双指直立V手势', '稍侧转、张角改变的V手；原宽12→13且offset[4,0]→[3,0]'),
}
spec = util.spec_from_file_location('native_emotion_prop_base', ROOT / 'scripts/build-native-emotion-symbols.py')
base = util.module_from_spec(spec)
spec.loader.exec_module(base)
codec = base.codec


def sha(data):
    return hashlib.sha256(data).hexdigest()


def ref(path, expected=None):
    return base.ref(path, expected)


def save(path, data, check):
    destination = path.resolve()
    allowed = (HERE.resolve(), (ROOT / 'docs').resolve())
    if not any(destination.is_relative_to(folder) for folder in allowed):
        raise ValueError('Output escapes this batch or its own documentation')
    if destination.is_relative_to(allowed[1]) and destination.name not in {
            'NATIVE_EMOTION_PROPS_MOTION_20261116.md', 'NATIVE_EMOTION_PROPS_MOTION_20261116.json'}:
        raise ValueError('Unrelated documentation destination')
    for parent in (path, *path.parents):
        if parent == ROOT:
            break
        if parent.exists() and (parent.is_symlink() or getattr(parent, 'is_junction', lambda: False)()):
            raise ValueError('Output traverses a link or junction')
    if check:
        if path.read_bytes() != data:
            raise ValueError(f'Byte replay differs: {path}')
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)


def save_json(path, data, check):
    save(path, (json.dumps(data, ensure_ascii=False, indent=2) + '\n').encode('utf-8'), check)


def save_png(path, image, check):
    stream = io.BytesIO()
    image.save(stream, format='PNG', optimize=True)
    save(path, stream.getvalue(), check)
    with Image.open(path) as actual:
        if (actual.mode, actual.size, actual.tobytes()) != (image.mode, image.size, image.tobytes()):
            raise ValueError('PNG pixel replay differs')


def prepare_sources(check):
    ref(PLAN, PLAN_SHA)
    plan = json.loads(PLAN.read_bytes())
    records = {record['sourceId']: record for record in plan['resources'] if record['sourceId'] in IDS}
    if set(records) != set(IDS) or plan['sourceArchive']['sha256'] != ARCHIVE_SHA:
        raise ValueError('Pinned source scope changed')
    with ARCHIVE.open('rb') as stream:
        if hashlib.file_digest(stream, 'sha256').hexdigest() != ARCHIVE_SHA:
            raise ValueError('Pinned source archive changed')
    sources, pictures, originals = [], {}, {}
    with zipfile.ZipFile(ARCHIVE) as archive:
        for symbol in IDS:
            planned = records[symbol]
            member = PREFIX + planned['nativePath']
            original = archive.read(member)
            if sha(original) != planned['sourceSha256'] or planned['sourcePositions'] != EXPECTED_POSITIONS[symbol]:
                raise ValueError('Source file identity or complete phase count changed')
            metadata, _ = codec.reader.inspect_dimg(original, metadata_only=True)
            if (not metadata['strictDeclaredStructureAccepted'] or metadata['trailingByteLength']
                    or metadata['frameCount'] != EXPECTED_POSITIONS[symbol]
                    or len(metadata['frames']) != EXPECTED_POSITIONS[symbol]
                    or metadata['declaredCanvas'] != planned['declaredCanvas']):
                raise ValueError('Strict DIMG declaration changed')
            frames = []
            repeats = {}
            for native, planned_frame in zip(metadata['frames'], planned['frames'], strict=True):
                index = native['index']
                if index != planned_frame['index']:
                    raise ValueError('Original phase index order changed')
                if (native['empty'], native['pixelMode'], native['width'], native['height'], native['frameOffset']) != (
                        False, 3, planned_frame['width'], planned_frame['height'], planned_frame['frameOffset']):
                    raise ValueError('Original phase dimensions, pixel mode or offsets changed')
                start = native['pixelDataOffset']
                rgba = codec.reader.decode_frame_pixels(original[start:start + native['pixelByteLength']],
                                                        3, native['width'], native['height'])
                if sha(rgba) != planned_frame['rgbaSha256']:
                    raise ValueError('Original phase pixel hash changed')
                image = Image.frombytes('RGBA', (native['width'], native['height']), rgba)
                path = HERE / 'references/source-frames' / symbol / f'{index:02}.png'
                save_png(path, image, check)
                pictures[(symbol, index)] = image
                identity = (native['width'], native['height'], sha(rgba))
                repeated = repeats.setdefault(identity, index)
                frames.append({**ref(path), 'index': index, 'sourceFrameIndex': index,
                               'width': native['width'], 'height': native['height'],
                               'frameOffset': native['frameOffset'], 'pixelMode': 3,
                               'decodedRgbaSha256': sha(rgba),
                               'visiblePhaseRequirement': PHASE_DESCRIPTIONS[symbol][index],
                               'sameSourceRasterAsFrame': repeated if repeated != index else None,
                               'originalPositionRetained': True, 'sourceFrameDurationMs': None})
            union = [min(frame['frameOffset'][0] for frame in frames),
                     min(frame['frameOffset'][1] for frame in frames),
                     max(frame['frameOffset'][0] + frame['width'] for frame in frames),
                     max(frame['frameOffset'][1] + frame['height'] for frame in frames)]
            originals[symbol] = original
            sources.append({'nativePath': planned['nativePath'], 'sourceId': symbol,
                            'sourceSha256': sha(original), 'sourceArchiveMember': member,
                            'sourceLoose': True, 'sourcePacked': False, 'metadata': metadata,
                            'frames': frames, 'sourcePlanningRecord': planned,
                            'sourceRawOffsetFrameUnionLTRB': union,
                            'unionIsRuntimeClippingWindow': False,
                            'sourcePositions': len(frames), 'uniqueSourceRasters': len(repeats),
                            'nativeRuntimeVerified': False, 'sourceTimingVerified': False})
    if sum(source['sourcePositions'] for source in sources) != 35 or sum(source['uniqueSourceRasters'] for source in sources) != 32:
        raise ValueError('Expected 35 positions and 32 independent source rasters')
    return sources, pictures, originals


def source_contacts(sources, pictures, check):
    by_id = {source['sourceId']: source for source in sources}
    outputs = []
    for name, symbols in CONTACT_GROUPS:
        cell_width, row_height = 300, 280
        sheet = Image.new('RGB', (cell_width * 6, row_height * len(symbols)), '#eee6d4')
        draw = ImageDraw.Draw(sheet)
        for row, symbol in enumerate(symbols):
            source = by_id[symbol]
            for frame in source['frames']:
                index = frame['index']
                x, y = index * cell_width, row * row_height
                draw.rectangle((x, y, x + cell_width - 1, y + row_height - 1), outline='#9ab0a1')
                draw.text((x + 8, y + 8), f"source {symbol} / phase {index}", fill='#244e40')
                draw.text((x + 8, y + 26), f"{frame['width']}x{frame['height']} rawOffset={frame['frameOffset']}", fill='#244e40')
                if frame['sameSourceRasterAsFrame'] is not None:
                    draw.text((x + 8, y + 44), f"same raster as {frame['sameSourceRasterAsFrame']} / keep this slot", fill='#9a4934')
                # A common 26-square inspection coordinate grid shows raw stored
                # offsets. It is not a claimed source runtime clipping window.
                canvas = Image.new('RGBA', (26, 26))
                image = pictures[(symbol, index)]
                canvas.alpha_composite(image, tuple(frame['frameOffset']))
                enlarged = canvas.resize((208, 208), Image.Resampling.NEAREST)
                sheet.paste(enlarged, (x + 45, y + 64), enlarged)
        path = HERE / 'references' / f'phase-source-contact-{name}.png'
        save_png(path, sheet, check)
        save_json(Path(str(path) + '.source.json'), {
            'schemaVersion': 1, **ref(path), 'referenceOnly': True, 'notRuntimeArt': True,
            'sourceArchiveSha256': ARCHIVE_SHA, 'sourcePlan': ref(PLAN),
            'operation': 'Original decoded source RGBA on a common inspection-only offset grid, nearest8',
            'runtimeRenderClippingWindowAssumed': False,
            'sourceIds': list(symbols), 'frames': [frame for symbol in symbols for frame in by_id[symbol]['frames']]}, check)
        outputs.append(ref(path))
    contract_path = HERE / 'source-contract.json'
    save_json(contract_path, {'schemaVersion': 1, 'scope': 'Eleven exact original loose emote prop containers /35 stored positions',
                              'sourceArchiveSha256': ARCHIVE_SHA, 'sourceArchive': ref(ARCHIVE),
                              'sourcePlan': ref(PLAN), 'items': sources, 'sourceContacts': outputs,
                              'sourcePositions': 35, 'uniqueSourceRasters': 32,
                              'uniqueSourceOffsetStates': 34, 'sourceArchiveExecuted': False,
                              'providedClientMutated': False, 'visualAccepted': False,
                              'nativeRuntimeVerified': False, 'sourceTimingVerified': False}, check)
    return ref(contract_path), outputs


def prepare_plan(sources, contract, contacts, check, publish_docs=True):
    identities = []
    for symbol, filename in IDENTITY_REFS.items():
        artwork = ref(ROOT / filename)
        sidecar = ROOT / (filename + '.provenance.json')
        provenance = json.loads(sidecar.read_bytes())
        if (provenance['file'], provenance['sha256']) != (filename, artwork['sha256']):
            raise ValueError('Identity art and provenance disagree')
        mother = provenance['derivedFrom']
        ref(ROOT / mother['file'], mother['sha256'])
        generation = ref(ROOT / mother['generationRecord'])
        verified = base.evidence({'artwork': artwork, 'provenance': ref(sidecar), 'generationRecord': generation})
        identities.append({'sourceId': symbol, 'artwork': artwork, 'provenance': ref(sidecar),
                           'actualPaintedMother': {'file': mother['file'], 'sha256': mother['sha256']},
                           'generationRecord': generation, 'verifiedPaintEvidenceFiles': verified,
                           'identityOnly': True, 'existingArtIsNotCompleteMotion': True})
    sheets = []
    for name, sheet in SHEETS.items():
        sheets.append({'name': name, 'plannedFile': f'assets/native-client-ui/emotion-props-motion-v1/mother-{name}-v1.png',
                       'grid': sheet['grid'], 'rowMajorSlots': [
                           {'slotIndex': index, 'sourceId': symbol, 'sourceFrameIndex': phase,
                            'visiblePhaseRequirement': PHASE_DESCRIPTIONS[symbol][phase]}
                           for index, (symbol, phase) in enumerate(sheet['slots'])],
                       'expectedIndependentPaintedSlots': len(sheet['slots']),
                       'actualReturnedDimensions': None, 'generationRecord': None,
                       'paintedMasterExists': False, 'visualAccepted': False})
    data = {'schemaVersion': 1, 'capturedOn': '2026-11-16',
            'scope': 'Remaining eleven 01-symbols resources /35 original stored positions; source evidence and painting requirements only',
            'sourcePlan': ref(PLAN), 'sourceArchiveSha256': ARCHIVE_SHA, 'sourceContract': contract,
            'sourceContacts': contacts, 'sourceIds': list(IDS), 'sourceResources': 11,
            'sourcePositions': 35, 'uniqueSourceRasters': 32, 'uniqueSourceOffsetStates': 34,
            'confirmedWithinResourceRasterReuses': [{'sourceId': source['sourceId'], 'frame': frame['index'],
                                                      'sameRasterAs': frame['sameSourceRasterAsFrame'],
                                                      'originalFrameOffset': frame['frameOffset']}
                                                     for source in sources for frame in source['frames']
                                                     if frame['sameSourceRasterAsFrame'] is not None],
            'identityReferences': identities, 'plannedSheets': sheets,
            'plannedIndependentPaintedSlots': sum(len(sheet['slots']) for sheet in SHEETS.values()),
            'sourcePerFrameRequirements': [{'sourceId': source['sourceId'], 'sourcePositions': source['sourcePositions'],
                                           'sourceRawOffsetFrameUnionLTRB': source['sourceRawOffsetFrameUnionLTRB'],
                                           'frames': source['frames']} for source in sources],
            'registrationRequirements': [
                'Use one uniform scale and one body registration within each action family; no independent alpha-fit that makes cake/cup/coil breathe when flames or gas change.',
                'Keep the complete cell and all detached effects. Check actual alpha>=8 ownership gutters before slicing; no largest-component selection.',
                'Source raw frame sizes/offsets/index order/pixel mode and all nonpixel bytes stay exact. A declared DIMG canvas is not proven runtime clipping.',
                'Broken-heart phase5 is only low fragments,18x5 at raw offset[2,14]. Shared family registration must preserve this descent and reduced artwork extent.',
                'Only104 phase1,125 phase1,126 phase1 have confirmed reusable within-resource pixels. Preserve all35 original positions and offsets.',
                'Original duration, loop, fps and runtime branch remain unknown. Do not infer timing from the number of slots.'],
            'nativeCandidatesExported': 0, 'paintedSlotsGeneratedByThisConverter': 0,
            'nativeBuildInvokesImageModel': False, 'providedClientMutated': False,
            'sourceTimingVerified': False, 'nativeRuntimeVerified': False, 'visualAccepted': False,
            'allEmotionArtComplete': False, 'allUiArtComplete': False, 'fullGameArtComplete': False}
    save_json(HERE / 'phase-painting-plan.json', data, check)
    if not publish_docs:
        return data
    save_json(ROOT / 'docs/NATIVE_EMOTION_PROPS_MOTION_20261116.json', data, check)
    lines = ['# 道家 Q 版道具表情动作制作计划（11件/35位）', '',
             '已从固定来源ZIP静态解码全部35个原位并逐帧查看，原IMG及原程序未执行。'
             '共有32种像素图、34种含偏移状态。这里只准备来源与制作要求；新画稿和原生替换均尚未完成。', '',
             '源0/1完全重复只发生于104；125、126各自两位像素相同但原偏移上下相差1px。'
             '这些重复仍需保存全部原位，其他不同源像素不可用一幅静图填充。', '',
             '五张透明道具/FX母图规划共32独立槽；每格完整主体，统一画面尺度与家族基座位置，'
             '不由蒸汽/火焰/臭气包络逐帧改变杯、蛋糕或卷体大小。真实输出分辨率未知，按返回图实际几何和Alpha沟槽再决定裁切。', '',
             '| 图集 | 网格 | 行优先编号/原帧 |', '| --- | --- | --- |']
    for name, sheet in SHEETS.items():
        lines.append(f"| {name} | {sheet['grid'][0]}×{sheet['grid'][1]} | " + '，'.join(f'{symbol}/{phase}' for symbol, phase in sheet['slots']) + ' |')
    lines.extend(['', '| 编号/原位 | 尺寸 | 原偏移 | 绘制要求 |', '| --- | --- | --- | --- |'])
    for source in sources:
        for frame in source['frames']:
            lines.append(f"| {source['sourceId']}/{frame['index']} | {frame['width']}×{frame['height']} | {frame['frameOffset']} | {frame['visiblePhaseRequirement']} |")
    lines.extend(['', '115末位只有18×5的碎片低条，原offset[2,14]；不能把完整心塞进去。'
                  '动作相位用共同注册与尺寸关系保留下降/碎散，原生frame几何和偏移不改。', '',
                  '已有身份参考为1486双烛蛋糕、9020粉晶心、4504玉袖点赞手；只作身份母稿，不算连续动作完成。', '',
                  '[灯泡/蛋糕/剑源相位](../assets/native-client-ui/emotion-props-motion-v1/references/phase-source-contact-light-cake-sword.png) · '
                  '[气线/蒸汽/心源相位](../assets/native-client-ui/emotion-props-motion-v1/references/phase-source-contact-gas-steam-hearts.png) · '
                  '[手势源相位](../assets/native-client-ui/emotion-props-motion-v1/references/phase-source-contact-gestures.png)', '',
                  '预览以26×26检查坐标显示原始offset，此坐标框不是已证实的运行裁窗。'
                  '原fps、循环、相位时长和运行分支仍未知；用户视觉、运行、完整UI与整款美术不因此通过。'])
    save(ROOT / 'docs/NATIVE_EMOTION_PROPS_MOTION_20261116.md', ('\n'.join(lines) + '\n').encode('utf-8'), check)
    return data


def load_painted_cells(check):
    cells, origins, audits = {}, {}, []
    loaded = []
    selection_path = HERE / 'master-selection.json'
    selection = json.loads(selection_path.read_bytes())['selection'] if selection_path.is_file() else {}
    if selection and set(selection) != set(SHEETS):
        raise ValueError('Explicit master selection must cover exactly the five planned sheets')
    for name, sheet in SHEETS.items():
        chosen = selection.get(name)
        master_path = ROOT / chosen['file'] if chosen else HERE / f'mother-{name}-v1.png'
        if not master_path.resolve(strict=True).is_relative_to(HERE.resolve()) or master_path.suffix != '.png':
            raise ValueError('Selected phase master escapes this isolated batch')
        generation_path = Path(str(master_path) + '.generation.json')
        generation = json.loads(generation_path.read_bytes())
        if generation['file'] != master_path.relative_to(ROOT).as_posix():
            raise ValueError('Actual generation master filename differs from this sheet')
        master = ref(master_path, generation['sha256'])
        if chosen and master['sha256'] != chosen['sha256']:
            raise ValueError('Explicit selected master identity changed')
        generation_record = ref(generation_path)
        verified = base.evidence({'generationRecord': generation_record, 'actualPrompt': generation.get('prompt')})
        with Image.open(master_path) as image:
            if image.mode != 'RGBA' or image.getchannel('A').getextrema()[0] != 0:
                raise ValueError('Painted phase master must retain actual RGBA transparency')
            if generation.get('nativeSize', list(image.size)) != list(image.size):
                raise ValueError('Master native dimensions differ from generation record')
            columns, rows = sheet['grid']
            cuts_x = [image.width * index // columns for index in range(columns + 1)]
            cuts_y = [image.height * index // rows for index in range(rows + 1)]
            alpha = image.getchannel('A')
            gutters = []
            for axis, cuts in (('x', cuts_x), ('y', cuts_y)):
                extent = image.width if axis == 'x' else image.height
                for boundary in cuts:
                    low, high = max(0, boundary - 1), min(extent, boundary + 2)
                    rect = (low, 0, high, image.height) if axis == 'x' else (0, low, image.width, high)
                    band = alpha.crop(rect)
                    histogram = band.histogram()
                    result = {'axis': axis, 'boundary': boundary, 'rectLTRB': list(rect),
                              'maximumAlpha': band.getextrema()[1], 'visibleThreshold': 8,
                              'visiblePixelCount': sum(histogram[8:])}
                    gutters.append(result)
                    if result['visiblePixelCount']:
                        raise ValueError(f'{name}: visible art crosses {axis}={boundary} ownership gutter: {result}')
            for index, (symbol, phase) in enumerate(sheet['slots']):
                column, row = index % columns, index // columns
                rect = (cuts_x[column], cuts_y[row], cuts_x[column + 1], cuts_y[row + 1])
                cell = image.crop(rect)
                extrema = cell.getchannel('A').getextrema()
                if extrema[0] != 0 or extrema[1] < 128:
                    raise ValueError('An expected distinct painted phase has no visible complete subject')
                cells[(symbol, phase)] = cell.copy()
                loaded.append((name, symbol, phase, cell.copy(), master, generation_record, rect, index))
            audits.append({'schemaVersion': 1, 'sheet': name, 'master': master,
                           'generationRecord': generation_record, 'actualMasterSize': list(image.size),
                           'grid': sheet['grid'], 'ownershipCutsX': cuts_x, 'ownershipCutsY': cuts_y,
                           'rowMajorSlots': [{'sourceId': symbol, 'sourceFrameIndex': phase} for symbol, phase in sheet['slots']],
                           'gutterChecks': gutters, 'allVisibleOwnershipGuttersPassed': True,
                           'allRawMasterPixelsRetained': True, 'largestComponentSelection': False,
                           'verifiedGenerationEvidenceFiles': verified,
                           'reportedGenerationCount': generation.get('generationCount'),
                           'visualAccepted': False, 'nativeRuntimeVerified': False})
    if len(cells) != 32:
        raise ValueError('Expected exactly32 unique painted phase slots')
    # No painted cell or native output is published until all five masters have
    # passed the ownership-gutter gate. Retain the whole cell including tails.
    for name, symbol, phase, cell, master, generation_record, rect, index in loaded:
        path = HERE / 'painted-cells' / symbol / f'{phase:02}.png'
        save_png(path, cell, check)
        sidecar = Path(str(path) + '.provenance.json')
        operation = {'type': 'complete declared ownership cell from actual phase master',
                     'sheet': name, 'sourceRectLTRB': list(rect), 'slotIndex': index,
                     'largestComponentSelection': False, 'allComponentsRetained': True,
                     'rawCellPixelsEdited': False, 'resampled': False, 'newModelGeneration': False}
        save_json(sidecar, {'schemaVersion': 1, **ref(path), 'sourceId': symbol,
                           'sourceFrameIndex': phase, 'derivedFrom': master,
                           'generationRecord': generation_record, 'operation': operation,
                           'visualAccepted': False, 'nativeRuntimeVerified': False}, check)
        origins[(symbol, phase)] = {**ref(path), 'provenance': ref(sidecar),
                                    'master': master, 'generationRecord': generation_record,
                                    'operation': operation}
    for audit in audits:
        save_json(HERE / 'grid-audits' / f"{audit['sheet']}.json", audit, check)
    return cells, origins, audits


def verify_superseded_audit():
    path = HERE / 'superseded-original-master-audit.json'
    if not path.is_file():
        return None
    audit = json.loads(path.read_bytes())
    if audit['thresholdUnchanged'] != 8:
        raise ValueError('Historical rejected-master audit threshold changed')
    for item in audit['items']:
        original = item['originalRawMaster']
        image_path = ROOT / original['file']
        ref(image_path, original['sha256'])
        expected_generation = item['originalGenerationRecord']
        ref(ROOT / expected_generation['file'], expected_generation['sha256'])
        with Image.open(image_path) as image:
            alpha = image.getchannel('A')
            histogram = alpha.histogram()
            if (list(image.size), list(alpha.getextrema()), sum(histogram[1:]), sum(histogram[8:])) != (
                    item['actualSize'], item['alphaExtrema'], item['nonzeroAlphaPixelCount'], item['alpha8VisiblePixelCount']):
                raise ValueError('Historical original-master alpha evidence differs')
            for record in item['gutterChecks']:
                band = alpha.crop(record['rectLTRB'])
                counts = band.histogram()
                if (band.getextrema()[1], sum(counts[8:]), sum(counts[8:]) == 0) != (
                        record['maximumAlpha'], record['visiblePixelCount'], record['passed']):
                    raise ValueError('Historical original-master gutter evidence differs')
    return ref(path)


def shared_registration(source, cells):
    symbol = source['sourceId']
    phases = [frame for frame in source['frames'] if frame['sameSourceRasterAsFrame'] is None]
    if set(phase['index'] for phase in phases) != {phase for item, phase in cells if item == symbol}:
        raise ValueError('Independent painted phases do not match confirmed unique source rasters')
    # For124 the raw-frame offset carries a one-pixel bob, while the stored
    # raster extent remains15x16. Keep local hand registration so the bob is not
    # cancelled. Other changing crop extents use the source raw-offset windows.
    local_registration = symbol == '124'
    canvas_size = (max(cells[(symbol, phase['index'])].width for phase in phases),
                   max(cells[(symbol, phase['index'])].height for phase in phases))
    normalized, windows, normalization = {}, {}, {}
    ideal_scales = {}
    for phase in phases:
        index = phase['index']
        cell = cells[(symbol, index)]
        padding = ((canvas_size[0] - cell.width) // 2, (canvas_size[1] - cell.height) // 2)
        padded = Image.new('RGBA', canvas_size)
        padded.alpha_composite(cell, padding)
        normalized[index] = padded
        normalization[index] = {'sourceCellSize': list(cell.size), 'registeredCellCanvas': list(canvas_size),
                                'transparentPaddingPlacement': list(padding), 'sourceCellPixelsEdited': False}
        bounds = padded.getchannel('A').point(lambda value: 255 if value >= 8 else 0).getbbox()
        if bounds is None:
            raise ValueError('Painted phase has no visible subject')
        x, y = (0, 0) if local_registration else phase['frameOffset']
        windows[index] = (x, y, x + phase['width'], y + phase['height'])
        ideal_scales[index] = min(phase['width'] / (bounds[2] - bounds[0]),
                                 phase['height'] / (bounds[3] - bounds[1]))
    first_scale = ideal_scales[phases[0]['index']]
    scale = min(ideal_scales.values())
    target_union = (min(window[0] for window in windows.values()), min(window[1] for window in windows.values()),
                    max(window[2] for window in windows.values()), max(window[3] for window in windows.values()))
    for attempt in range(200):
        extent = (max(1, math.ceil(canvas_size[0] * scale)), max(1, math.ceil(canvas_size[1] * scale)))
        transformed, bounds_by_index = {}, {}
        for index, cell in normalized.items():
            picture = cell.convert('RGBa').transform(extent, Image.Transform.AFFINE,
                        (1 / scale, 0, 0, 0, 1 / scale, 0), Image.Resampling.BICUBIC).convert('RGBA')
            bounds = picture.getchannel('A').point(lambda value: 255 if value >= 8 else 0).getbbox()
            if bounds is None:
                raise ValueError('Shared transform lost a visible phase')
            transformed[index], bounds_by_index[index] = picture, bounds
        x_min = max(windows[index][0] - bounds[0] for index, bounds in bounds_by_index.items())
        x_max = min(windows[index][2] - bounds[2] for index, bounds in bounds_by_index.items())
        y_min = max(windows[index][1] - bounds[1] for index, bounds in bounds_by_index.items())
        y_max = min(windows[index][3] - bounds[3] for index, bounds in bounds_by_index.items())
        if x_min <= x_max and y_min <= y_max:
            break
        scale *= 0.98
    else:
        raise ValueError('No shared registration can retain every visible phase inside original native windows')
    ratio = scale / first_scale
    if ratio < 0.60:
        raise ValueError(f'{symbol}: shared scale shrank to{ratio:.4f} of first-phase fit; repaint phase placement instead of tiny placeholders')
    position = ((x_min + x_max) // 2, (y_min + y_max) // 2)
    replacements, operations = {}, {}
    for phase in phases:
        index = phase['index']
        picture = transformed[index]
        alpha = picture.getchannel('A')
        window = windows[index]
        visible_clipped, low_clipped = 0, 0
        for y in range(picture.height):
            for x in range(picture.width):
                if not (window[0] <= x + position[0] < window[2] and window[1] <= y + position[1] < window[3]):
                    value = alpha.getpixel((x, y))
                    visible_clipped += value >= 8
                    low_clipped += 0 < value < 8
        if visible_clipped:
            raise ValueError('Native frame would clip alpha>=8 paint')
        crop = (window[0] - position[0], window[1] - position[1],
                window[2] - position[0], window[3] - position[1])
        fitted = picture.crop(crop)
        if fitted.size != (phase['width'], phase['height']):
            raise ValueError('Native phase extent changed')
        replacements[index] = fitted
        operations[index] = {
            'type': 'complete phase cell, one common family scale and registration, original native window crop',
            'registrationMode': 'raw-frame-local; source offset bob retained' if local_registration else 'shared source raw-offset coordinate system',
            'cellNormalization': normalization[index], 'uniformScale': scale,
            'firstPhaseIndividualFitScale': first_scale, 'sharedScaleToFirstPhaseFitRatio': ratio,
            'sharedRegistrationPlacement': list(position), 'sharedTransformedCellExtent': list(extent),
            'originalNativeWindowLTRB': list(window), 'transformedVisibleAlpha8BBox': list(bounds_by_index[index]),
            'nativeCropRectInTransformedCell': list(crop), 'resampler': 'premultiplied-alpha uniform AFFINE BICUBIC',
            'visibleAlpha8PixelsClipped': visible_clipped, 'lowAlpha1To7PixelsClipped': low_clipped,
            'largestComponentSelection': False, 'allOriginalCellPixelsRetainedSeparately': True,
            'allVisibleComponentsRetained': True, 'sourceAlphaReused': False, 'sourcePixelsReused': False,
            'newModelGeneration': False}
    for phase in source['frames']:
        repeated = phase['sameSourceRasterAsFrame']
        if repeated is not None:
            if replacements[repeated].size != (phase['width'], phase['height']):
                raise ValueError('Confirmed source raster reuse has mismatched dimensions')
            replacements[phase['index']] = replacements[repeated].copy()
            operations[phase['index']] = {'type': 'exact own-raster reuse for confirmed identical within-resource source raster',
                                         'sameOwnRasterAsFrame': repeated,
                                         'sourceDecodedRgbaSha256': phase['decodedRgbaSha256'],
                                         'originalRawFrameOffsetRetained': phase['frameOffset'],
                                         'sourceOffsetBobCancelled': False, 'newModelGeneration': False}
    registration = {'sourceId': symbol, 'independentPhases': [phase['index'] for phase in phases],
                    'registeredCellCanvas': list(canvas_size), 'sourceTargetUnionLTRB': list(target_union),
                    'uniformScale': scale, 'sharedScaleToFirstPhaseFitRatio': ratio,
                    'sharedRegistrationPlacement': list(position),
                    'registrationMode': 'raw-frame-local; source offset bob retained' if local_registration else 'shared source raw-offset coordinate system',
                    'scaleReductionAttempts': attempt, 'visibleAlpha8PixelsClipped': 0,
                    'nativeTimingVerified': False, 'nativeRuntimeVerified': False, 'visualAccepted': False}
    return replacements, operations, registration


def native_contacts(items, check):
    by_id = {item['sourceId']: item for item in items}
    outputs = []
    for name, symbols in CONTACT_GROUPS:
        width, row_height = 250, 280
        sheet = Image.new('RGB', (width * 6, row_height * len(symbols)), '#eee6d4')
        draw = ImageDraw.Draw(sheet)
        for row, symbol in enumerate(symbols):
            item = by_id[symbol]
            for frame in item['frames']:
                index = frame['index']
                x, y = index * width, row * row_height
                draw.rectangle((x, y + 140, x + width - 1, y + 279), fill='#173e36')
                with Image.open(ROOT / frame['file']) as picture:
                    canvas = Image.new('RGBA', (26, 26))
                    canvas.alpha_composite(picture.convert('RGBA'), tuple(frame['frameOffset']))
                for top, color in ((y, '#244e40'), (y + 140, '#fff4df')):
                    draw.text((x + 8, top + 6), f'{symbol}/{index} native1x +4x / pending', fill=color)
                    sheet.paste(canvas, (x + 12, top + 36), canvas)
                    enlarged = canvas.resize((104, 104), Image.Resampling.NEAREST)
                    sheet.paste(enlarged, (x + 72, top + 22), enlarged)
                    draw.text((x + 8, top + 122), f"{frame['width']}x{frame['height']} off={frame['frameOffset']}", fill=color)
        path = HERE / f'contact-native-light-dark-{name}.png'
        save_png(path, sheet, check)
        outputs.append({**ref(path), 'sourceIds': list(symbols),
                        'sourceRawOffsetsAppliedToInspectionCanvas': True,
                        'inspectionCanvasIsRuntimeClippingWindow': False})
    return outputs


def export(sources, originals, contract, contacts, painting_plan, check):
    superseded_audit = verify_superseded_audit()
    cells, origins, audits = load_painted_cells(check)
    prepared = []
    for source in sources:
        symbol = source['sourceId']
        replacements, operations, registration = shared_registration(source, cells)
        output, _, decoded = codec.replace_frames(originals[symbol], replacements)
        # All header bytes, table offsets, raw frame offsets, modes and intervening
        # container bytes are kept verbatim. Only each exact pixel span changes.
        cursor = 0
        for native in source['metadata']['frames']:
            start = native['pixelDataOffset']
            if originals[symbol][cursor:start] != output[cursor:start]:
                raise ValueError('Native nonpixel bytes changed')
            cursor = start + native['pixelByteLength']
        if (len(output) != len(originals[symbol]) or originals[symbol][cursor:] != output[cursor:]
                or sha(output) == source['sourceSha256']
                or zlib.decompress(zlib.compress(output)) != output):
            raise ValueError('Native container extent, replacement identity or compression roundtrip differs')
        metadata, _ = codec.reader.inspect_dimg(output, metadata_only=True)
        if (not metadata['strictDeclaredStructureAccepted'] or metadata['trailingByteLength']
                or (metadata['frameCount'], metadata['directions'], metadata['version'], metadata['declaredCanvas']) !=
                   (source['metadata']['frameCount'], source['metadata']['directions'],
                    source['metadata']['version'], source['metadata']['declaredCanvas'])):
            raise ValueError('Native resource declaration or complete phase count changed')
        if len(decoded) != len(source['frames']):
            raise ValueError('Not every source position was decoded')
        own_keys, source_keys = {}, {}
        for native, picture in decoded:
            index = native['index']
            phase = source['frames'][index]
            if (picture.size, native['frameOffset'], native['pixelMode']) != (
                    (phase['width'], phase['height']), phase['frameOffset'], 3):
                raise ValueError('Native phase geometry or raw offset changed')
            if picture.getchannel('A').getextrema()[1] < 8:
                raise ValueError('Native pixel quantization lost the complete visible phase')
            own_keys[index] = (picture.size, sha(picture.tobytes()))
            source_keys[index] = (phase['width'], phase['height'], phase['decodedRgbaSha256'])
        for first in source_keys:
            for second in source_keys:
                if (source_keys[first] == source_keys[second]) != (own_keys[first] == own_keys[second]):
                    raise ValueError(f'{symbol}: replacement repeat classes differ from source phase evidence')
        prepared.append((source, output, decoded, operations, registration))
    # All11 resource encodings and all32 distinct phase registrations have passed
    # before any native patch or final manifest is published.
    items, registrations = [], []
    generation_evidence = {audit['generationRecord']['file']: audit['verifiedGenerationEvidenceFiles'] for audit in audits}
    for source, output, decoded, operations, registration in prepared:
        symbol = source['sourceId']
        patch = HERE / 'patch' / source['nativePath']
        save(patch, output, check)
        frames = []
        for native, picture in decoded:
            index = native['index']
            source_frame = source['frames'][index]
            reference_index = source_frame['sameSourceRasterAsFrame']
            if reference_index is None:
                reference_index = index
            origin = origins[(symbol, reference_index)]
            path = HERE / 'decoded' / symbol / f'{index:02}.png'
            save_png(path, picture, check)
            visible = picture.getchannel('A').point(lambda value: 255 if value >= 8 else 0).getbbox()
            frame = {**ref(path), 'index': index, 'sourceFrameIndex': index, 'empty': False,
                     'width': native['width'], 'height': native['height'], 'pixelMode': 3,
                     'frameOffset': native['frameOffset'], 'decodedRgbaSha256': sha(picture.tobytes()),
                     'decodedAlpha8BBox': list(visible), 'alphaExtrema': list(picture.getchannel('A').getextrema()),
                     'derivedFrom': origin, 'operation': operations[index],
                     'sourceOriginalFrame': source_frame, 'sourceFrameDurationMs': None,
                     'sameOwnRasterAsFrame': source_frame['sameSourceRasterAsFrame']}
            frames.append(frame)
        involved_generations = {frame['derivedFrom']['generationRecord']['file'] for frame in frames}
        verified = {entry['file']: entry for filename in involved_generations for entry in generation_evidence[filename]}
        for frame in frames:
            for entry in base.evidence({'provenance': frame['derivedFrom']['provenance']}):
                previous = verified.setdefault(entry['file'], entry)
                if previous != entry:
                    raise ValueError('Conflicting phase generation evidence')
        items.append({**ref(patch), 'nativePath': source['nativePath'], 'sourceId': symbol,
                      'sourceSha256': source['sourceSha256'], 'sourceLoose': True, 'sourcePacked': False,
                      'sourceDeclaredCanvas': source['metadata']['declaredCanvas'], 'frames': frames,
                      'sourceFrameOrder': [frame['index'] for frame in frames],
                      'sourcePositions': len(frames), 'uniqueSourceRasters': source['uniqueSourceRasters'],
                      'verifiedPaintEvidenceFiles': [verified[key] for key in sorted(verified)],
                      'registration': registration, 'technicalFormatVerified': True,
                      'nonpixelSourceBytesPreserved': True, 'sourceFrameOrderPreserved': True,
                      'sourceRepeatClassesPreserved': True, 'sourceAlphaReused': False,
                      'sourcePixelsReused': False, 'nativeFrameTimingKnown': False,
                      'sourceFrameDurationMs': None, 'nativeTimingVerified': False,
                      'nativeRuntimeVerified': False, 'visualAccepted': False, 'accepted': False})
        registrations.append(registration)
    if sum(len(item['frames']) for item in items) != 35 or len(items) != 11:
        raise ValueError('Complete35-slot scope changed')
    save_json(HERE / 'registration-audit.json', {'schemaVersion': 1, 'items': registrations,
                'sharedScalePerFamily': True, 'allVisibleAlpha8ClipCounts': 0,
                'lowAlpha1To7PixelsClipped': sum(operation.get('lowAlpha1To7PixelsClipped', 0)
                    for _, _, _, operations, _ in prepared for operation in operations.values()),
                'sourceRepeatClassesPreserved': True, 'sourceTimingVerified': False,
                'visualAccepted': False, 'nativeRuntimeVerified': False}, check)
    previews = native_contacts(items, check)
    generation_records = {}
    for item in items:
        for entry in item['verifiedPaintEvidenceFiles']:
            path = ROOT / entry['file']
            if path.parent == HERE and path.name.startswith('mother-') and path.name.endswith('.png.generation.json'):
                generation_records[entry['file']] = json.loads(path.read_bytes()).get('generationCount')
    reported_calls = sum(generation_records.values()) if all(isinstance(value, int) for value in generation_records.values()) else None
    manifest = {'schemaVersion': 1, 'scope': 'Eleven original painted prop/emote resources, complete35 source positions',
                'sourceContract': contract, 'sourceContacts': contacts, 'items': items,
                'convertedNativeResourceCount': len(items), 'sourcePositions': 35,
                'independentPaintedPhaseCells': 32, 'confirmedReusedWithinResourcePositions': 3,
                'sourceIds': list(IDS), 'paintedPhasePlan': ref(HERE / 'phase-painting-plan.json'),
                'masterGridAudits': [ref(HERE / 'grid-audits' / f"{audit['sheet']}.json") for audit in audits],
                'explicitMasterSelection': ref(HERE / 'master-selection.json') if (HERE / 'master-selection.json').is_file() else None,
                'supersededOriginalMasterAudit': superseded_audit,
                'registrationAudit': ref(HERE / 'registration-audit.json'), 'previews': previews,
                'converterSources': [ref(Path(__file__).resolve()), ref(ROOT / 'scripts/build-native-emotion-symbols.py'),
                                     ref(ROOT / 'scripts/native-ui-format.py'), ref(ROOT / 'scripts/inspect-reference-dimg.py')],
                'pillowVersion': PILLOW_VERSION, 'art_source': 'host_image', 'newModelGeneration': False,
                'nativeBuildInvokesImageModel': False, 'selectedMasterAtlasCount': len(audits),
                'upstreamReportedGenerationCounts': {audit['sheet']: audit['reportedGenerationCount'] for audit in audits},
                'recordedBatchGenerationCountsByFile': generation_records,
                'recordedBatchImageModelCalls': reported_calls,
                'sourceFrameStructurePreserved': True, 'sourceRepeatClassesPreserved': True,
                'nonpixelSourceBytesPreserved': True, 'sourceAlphaReused': False,
                'sourcePixelsReused': False, 'sourceTimingVerified': False,
                'sourceFrameDurationMs': None, 'nativeRuntimeVerified': False,
                'visualAccepted': False, 'accepted': False, 'installedToClient': False,
                'providedClientMutated': False, 'allEmotionArtComplete': False,
                'allUiArtComplete': False, 'fullGameArtComplete': False}
    manifest_path = HERE / 'manifest.json'
    save_json(manifest_path, manifest, check)
    delivery = dict(painting_plan)
    actual_by_name = {audit['sheet']: audit for audit in audits}
    delivery['plannedSheets'] = [{**planned, 'actualReturnedDimensions': actual_by_name[planned['name']]['actualMasterSize'],
                                  'generationRecord': actual_by_name[planned['name']]['generationRecord'],
                                  'actualMaster': actual_by_name[planned['name']]['master'], 'paintedMasterExists': True}
                                 for planned in painting_plan['plannedSheets']]
    delivery.update({'scope': manifest['scope'], 'manifest': ref(manifest_path),
                     'nativeCandidatesExported': 11, 'nativeCandidatePositionsExported': 35,
                     'paintedCellsActuallyPrepared': 32, 'selectedMasterAtlasCount': len(audits),
                     'registrationAudit': manifest['registrationAudit'], 'previews': previews,
                     'recordedBatchGenerationCountsByFile': generation_records,
                     'recordedBatchImageModelCalls': reported_calls,
                     'summary': {'allFirstSymbolsCandidateResources': 39, 'allFirstSymbolsCandidatePositions': 63,
                                 'remainingEmoteResources': 129, 'remainingEmoteSourcePositions': 529,
                                 'firstSymbolsCandidateCoverageIsVisualAcceptance': False}})
    save_json(ROOT / 'docs/NATIVE_EMOTION_PROPS_MOTION_20261116.json', delivery, check)
    lines = ['# 道家 Q 版道具表情原生候选（11件/35位）', '',
             '11件资源的35个原位均已导出；32个独立绘制相位来自五张实际生成母图。'
             '104位1复用位0，125/126位1各复用本件位0，保留原offset摆动。'
             '其他独立源像素状态在原生解码后仍独立，未用同一静图充数。', '',
             '转换每个动作家族使用共同等比scale和共同注册，保留完整RGBA切片与所有分离附件。'
             '所有实际Alpha≥8沟槽通过；源frame尺寸/偏移/模式/顺序和全部非像素字节保留。'
             '任何Alpha≥8像素裁切都拒绝导出；低Alpha1–7外围裁切按每位operation记录。', '',
             '115末位保留18×5原尺寸、offset[2,14]，只显示下降后的两组小碎片。'
             '124使用raw-frame局部注册，125/126直接复用原生像素，保留源offset的1px上下摆动。', '',
             '本批加入前28件/28位后，第一组39个符号/63位已具原生候选；'
             '全部聊天表情仍余129件/529位。该覆盖统计不是用户视觉、时序、运行或整款美术验收。', '',
             '| 编号 | 原位 | 自有独立像素 |', '| --- | ---: | ---: |']
    lines.extend(f"| {item['sourceId']} | {len(item['frames'])} | {item['uniqueSourceRasters']} |" for item in items)
    lines.extend(['', '浅深底原生1倍/4倍预览：', ''])
    lines.extend(f"- [{record['sourceIds']}]({('../' + record['file'])})" for record in previews)
    clipping_audit = json.loads((HERE / 'registration-audit.json').read_bytes())
    lines.extend(['', f"裁切统计：Alpha≥8裁切0像素；低Alpha1–7外围裁切{clipping_audit['lowAlpha1To7PixelsClipped']}像素。"
                  '原始母图及完整RGBA格均保留，未抬高8阈值或删除离散附件。', '',
                  f'本批来源记录包含{len(generation_records)}份真实生成/编辑记录，所报告调用数合计{reported_calls}；'
                  '转换器本身不调用模型。实际型号与质量未披露时保持null。'])
    if superseded_audit:
        rejected = json.loads((ROOT / superseded_audit['file']).read_bytes())
        lines.extend(['', '原始v1两图失败记录保留；后续通过内置图像工具实际修图，选用v2，未用代码抠背景。'
                      '原始失败沟槽逐项如下，阈值仍为Alpha≥8：', '',
                      '| 原始文件 | 轴/边界 | 最大Alpha | Alpha≥8像素 |', '| --- | --- | ---: | ---: |'])
        for item in rejected['items']:
            for gutter in item['gutterChecks']:
                if not gutter['passed']:
                    lines.append(f"| {item['originalRawMaster']['file']} | {gutter['axis']}={gutter['boundary']} | {gutter['maximumAlpha']} | {gutter['visiblePixelCount']} |")
        lines.extend(['', '选择后的light-cake/gas-steam v2所有名义沟槽最大Alpha≤1；其余三张v1最大Alpha≤2。'])
    lines.extend(['', '原帧时长、fps、循环和运行分支仍未知；sourceFrameDurationMs为null。'
                  '预览的26×26检查坐标不是已证实的运行裁窗。'
                  '实际安装以交付回执为准，用户视觉、运行、完整UI与整款美术标记仍为false。', '',
                  '重放：`scripts/build-native-emotion-props-motion.py --check`，不写文件。'])
    save(ROOT / 'docs/NATIVE_EMOTION_PROPS_MOTION_20261116.md', ('\n'.join(lines) + '\n').encode('utf-8'), check)
    save(HERE / 'README.md', (
        '# 道家 Q 版11件道具表情动作候选\n\n'
        '包含五张实际生成母图、真实生成元数据、32个完整RGBA相位切片、35位原生解码与11件IMG替换候选。'
        '保持全部原frame几何/原offset/模式/顺序/非像素字节及来源确证的重复关系。'
        '时序、运行、用户视觉及整款美术尚未验收。\n\n'
        '[交付说明](../../../docs/NATIVE_EMOTION_PROPS_MOTION_20261116.md)\n').encode('utf-8'), check)
    print(json.dumps({'nativeResources': len(items), 'sourcePositions': 35, 'independentPaintedCells': 32,
                      'sharedScalePerFamily': True, 'sourceRepeatClassesPreserved': True,
                      'visibleAlpha8PixelsClipped': 0, 'replay': check, 'installed': False}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prepare', action='store_true')
    parser.add_argument('--check', action='store_true', help='Replay all existing outputs without writing')
    args = parser.parse_args()
    sources, pictures, originals = prepare_sources(args.check)
    contract, contacts = source_contacts(sources, pictures, args.check)
    painting_plan = prepare_plan(sources, contract, contacts, args.check, publish_docs=args.prepare)
    if args.prepare:
        print(json.dumps({'sourceResources': len(sources), 'sourcePositions': 35,
                          'uniqueSourceRasters': 32, 'sourceContract': contract,
                          'sourceContacts': contacts, 'replay': args.check}))
        return
    export(sources, originals, contract, contacts, painting_plan, args.check)


if __name__ == '__main__':
    main()
