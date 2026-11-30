"""Adapt our jade parchment and Spring ornaments to the native district picker."""

import argparse
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import struct

from PIL import Image, ImageDraw, ImageFont, ImageOps


ROOT = Path(__file__).resolve().parents[1]
BATCH = ROOT / 'assets/native-client-ui/spring-festival-server-picker-v1'
SKIN = ROOT / 'assets/ui/jade-parchment-v1'
SPRING = ROOT / 'assets/ui/spring-festival-v1'
BASE = ROOT / 'assets/native-client-ui/login-v1'
CODEC = ROOT / 'scripts/native-ui-format.py'
SLICE = ROOT / 'scripts/prepare-jade-parchment-skin.py'
FONT = Path('C:/Windows/Fonts/simkai.ttf')
NATIVE_PATH = 'object/ui/selSect/dlg_selserver.img'
SIZE = (229, 331)
HEADER = 68
EXPECTED_SOURCE = '2cbc7388c8bb10d508d0ea77c7c3948a8503c506a654ddb2fd7a9344e143a8df'
EXPECTED_PREVIOUS = 'c9360d9dc86d6aa33d4a90a8c000e6d7acf895fda10231f9df77c7a85f24a0f8'
CODEC_SHA = '44c2643eb25b28daaaa4c0f914072bf249b8bf22c4161a5ee4e4c1d46d138508'

TITLE = (51, 10, 178, 46)
LIST = (23, 49, 210, 274)
TEXT_SAMPLE = (28, 57, 204, 260)
JADE_SWATCH = (125, 37, 402, 100)
ORNAMENTS = {'plum-blossom': (13, 13, 46, 40), 'knot': (179, 278, 207, 316)}
CONTROL_RECTS = {'firstListRow': (28, 57, 170, 79), 'scroll': (178, 60, 204, 260),
                 'confirm': (90, 285, 133, 316), 'close': (200, 4, 222, 26)}
PAINT_PURPOSES = {'parchment-frame': '纸绢窗框和暖金转角', 'jade-title': '区域选择题牌',
                  'jade-primary': '名单底的低对比玉纹取样', 'plum-blossom': '左上框角春节梅花',
                  'knot': '右下边缘朱砂如意结'}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def record(path):
    path = path.resolve(strict=True)
    return {'file': path.relative_to(ROOT).as_posix() if path.is_relative_to(ROOT) else path.as_posix(),
            'absolutePath': path.as_posix(), 'sha256': sha(path.read_bytes())}


def checked(entry):
    path = ROOT / entry['file']
    require(path.resolve(strict=True).is_relative_to(ROOT), 'Input is outside the project')
    require(record(path)['sha256'] == entry['sha256'], f'Changed input: {path}')
    return path


def load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def save(path, data, check):
    require(path.resolve().is_relative_to(BATCH), 'Output is outside the server picker component')
    if check:
        require(path.read_bytes() == data, f'Replay differs: {path}')
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    return record(path)


def save_json(path, obj, check):
    return save(path, (json.dumps(obj, indent=2, ensure_ascii=False) + '\n').encode('utf-8'), check)


def save_png(path, image, check):
    stream = io.BytesIO()
    image.save(stream, format='PNG')
    return save(path, stream.getvalue(), check)


def dimensions(box):
    return box[2] - box[0], box[3] - box[1]


def disjoint(a, b):
    return a[2] <= b[0] or a[0] >= b[2] or a[3] <= b[1] or a[1] >= b[3]


def luminance(color):
    linear = []
    for value in color[:3]:
        v = value / 255
        linear.append(v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4)
    return sum(v * w for v, w in zip(linear, (.2126, .7152, .0722), strict=True))


def render(paints, nine_slice):
    result = nine_slice(paints['parchment-frame'], SIZE, (79, 96), (32, 27))
    plaque = nine_slice(paints['jade-title'], dimensions(TITLE), (25, 128), (8, 25))
    result.alpha_composite(plaque, TITLE[:2])
    font = ImageFont.truetype(str(FONT), 19)
    ImageDraw.Draw(result).text((114, 27), '区域选择', anchor='mm', font=font,
                                fill='#fff3d0', stroke_width=1, stroke_fill='#254535')

    recess = Image.new('RGBA', dimensions(LIST))
    trim = ImageDraw.Draw(recess)
    w, h = recess.size
    trim.rounded_rectangle((0, 0, w - 1, h - 1), radius=6, fill='#b3935b', outline='#997a44')
    trim.rounded_rectangle((1, 1, w - 2, h - 2), radius=5, fill='#f6e3b3')
    trim.rounded_rectangle((3, 3, w - 4, h - 4), radius=3, fill='#758265')
    material_size = (w - 8, h - 8)
    jade = ImageOps.fit(paints['jade-primary'].crop(JADE_SWATCH).convert('RGB'), material_size,
                        method=Image.Resampling.LANCZOS)
    jade = Image.blend(jade, Image.new('RGB', jade.size, '#193c34'), .47)
    recess.alpha_composite(jade.convert('RGBA'), (4, 4))
    result.alpha_composite(recess, LIST[:2])

    for key, box in ORNAMENTS.items():
        require(all(disjoint(box, protected) for protected in [TITLE, LIST, *CONTROL_RECTS.values()]),
                f'{key} overlaps a reserved position')
        ornament = ImageOps.contain(paints[key].convert('RGBa'), dimensions(box),
                                    method=Image.Resampling.LANCZOS).convert('RGBA')
        result.alpha_composite(ornament, (box[0] + (box[2] - box[0] - ornament.width) // 2, box[1]))

    text_area = result.crop(TEXT_SAMPLE)
    require(text_area.getchannel('A').getextrema() == (255, 255), 'Dynamic list backing must be opaque')
    text_value = (255, 250, 236)
    maximum = max(luminance(rgb) for _, rgb in text_area.getcolors(text_area.width * text_area.height))
    contrast = round((luminance(text_value) + .05) / (maximum + .05), 3)
    require(contrast >= 4.5, 'Pale dynamic text has insufficient contrast')
    return result, contrast


def independent_read(raw):
    require(raw[:8] == b'QQF\x1aDIMG' and len(raw) == HEADER + SIZE[0] * SIZE[1] * 4,
            'Unexpected DIMG frame boundary')
    require(struct.unpack_from('<15I', raw, 8) == (65537, 24, 1, 1, 0, 0, *SIZE, 0, 0, 0, 8, *SIZE, 920),
            'Unexpected original frame metadata')
    return Image.frombytes('RGBA', SIZE, raw[HEADER:], 'raw', 'BGRA')


def contact(before, after, theme):
    background, ink = ('#eee1c4', '#234232') if theme == 'light' else ('#214941', '#f6e9c7')
    board = Image.new('RGBA', (488, 369), background)
    labels = ImageDraw.Draw(board)
    font = ImageFont.truetype(str(FONT), 15)
    for x, title, image in [(10, '旧自有面板', before), (249, '新春节面板', after)]:
        board.alpha_composite(image, (x, 28))
        labels.text((x, 5), title, fill=ink, font=font)
    return board


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    require(record(CODEC)['sha256'] == CODEC_SHA, 'Frozen native UI codec changed')
    codec = load_module(CODEC, 'spring_picker_frozen_codec')
    nine_slice = load_module(SLICE, 'spring_picker_slice').nine_slice

    previous = json.loads((BASE / 'manifest.json').read_bytes())
    original_contract_file = checked(previous['sourceContract'])
    original_contract = json.loads(original_contract_file.read_bytes())
    (old,) = [item for item in previous['items'] if item['nativePath'] == NATIVE_PATH]
    (origin,) = [item for item in original_contract['items'] if item['nativePath'] == NATIVE_PATH]
    require(old['sha256'] == EXPECTED_PREVIOUS and old['sourceSha256'] == origin['sourceSha256'] == EXPECTED_SOURCE
            and not old['sourceLoose'] and old['sourcePacked'] and origin['sourceArchiveMember'] is None,
            'Unexpected original owner, asset, or source geometry')
    package = checked(original_contract['sourcePackage']).read_bytes()
    idx = checked(original_contract['sourceIndex']).read_bytes()
    entries = {row['path'].replace('\\', '/').casefold(): row
               for row in codec.reader.parse_index(idx, len(package))['entries']}
    entry = entries[NATIVE_PATH.casefold()]
    require(entry == origin['packedIndexEntry'], 'Original package index differs')
    original, _ = codec.reader.unpack_resource(package, entry)
    require(sha(original) == EXPECTED_SOURCE, 'Original embedded data differs')
    prior_native = checked(old).read_bytes()
    require(prior_native[:HEADER] == original[:HEADER], 'Previous artwork changed native framing')
    old_frame = checked(old['frames'][0])
    previous_pixels = independent_read(prior_native)
    with Image.open(old_frame) as prior_png:
        require(previous_pixels.tobytes() == prior_png.convert('RGBA').tobytes(), 'Previous PNG readback differs')

    skin_manifest = json.loads((SKIN / 'manifest.json').read_bytes())
    spring_manifest = json.loads((SPRING / 'manifest.json').read_bytes())
    materials = {Path(row['file']).stem: row for row in skin_manifest['slices']}
    derivatives = {Path(row['file']).stem: row for row in spring_manifest['exports']}
    materials.update(derivatives)
    paths = {key: checked(materials[key]) for key in PAINT_PURPOSES}
    paints = {}
    for key, path in paths.items():
        with Image.open(path) as image:
            paints[key] = image.convert('RGBA')
    artwork, contrast = render(paints, nine_slice)
    new_native, _, [(frame, decoded)] = codec.replace_frames(original, {0: artwork})
    rgba = independent_read(new_native)
    require(new_native[:HEADER] == original[:HEADER] and new_native != prior_native and new_native != original,
            'Nonpixel prefix or selected replacement check failed')
    require(sha(independent_read(original).tobytes()) == origin['metadata']['frames'][0]['decodedRgbaSha256'],
            'Independent original BGRA readback differs from its source contract')
    require(rgba.tobytes() == artwork.tobytes() == decoded.tobytes(), 'Independent export BGRA readback differs')
    require(rgba.getchannel('A').getextrema() == (0, 255), 'Expected transparent corners and opaque dialog interior')

    output = save(BATCH / 'patch' / NATIVE_PATH, new_native, args.check)
    png = save_png(BATCH / 'decoded' / 'dlg_selserver-00.png', rgba, args.check)
    png.update({key: frame[key] for key in ('index', 'width', 'height', 'pixelMode', 'frameOffset')})
    png['decodedRgbaSha256'] = sha(rgba.tobytes())
    sheets = []
    for theme in ('light', 'dark'):
        sheet = save_png(BATCH / 'contacts' / f'old-new-{theme}.png', contact(previous_pixels, rgba, theme), args.check)
        sheets.append({**sheet, 'members': [record(old_frame), png], 'scale': 1, 'theme': theme})

    source = save_json(BATCH / 'source-contract.json', {'schemaVersion': 1,
        'sourceArchiveSha256': original_contract['sourceArchiveSha256'], 'sourcePackage': original_contract['sourcePackage'],
        'sourceIndex': original_contract['sourceIndex'], 'inputSourceContracts': [record(original_contract_file)],
        'items': [{**origin, 'sourcePacked': True, 'sourceLoose': False}], 'sourceProgramsExecuted': False}, args.check)
    proof = save_json(BATCH / 'readback.json', {'schemaVersion': 1, 'nativePath': NATIVE_PATH,
        'canvas': SIZE, 'frameCount': 1, 'pixelMode': 8, 'frameOffset': [0, 0], 'nonPixelHeaderBytesEqual': HEADER,
        'independentDecodedRgbaSha256': png['decodedRgbaSha256'], 'exactRgbaRoundTrip': True,
        'titleLTRB': TITLE, 'listBackingLTRB': LIST, 'listTextContrastSampleLTRB': TEXT_SAMPLE,
        'listTextRgb': [255, 250, 236], 'minimumListContrast': contrast, 'contrastThreshold': 4.5,
        'protectedControlsLTRB': CONTROL_RECTS, 'ornamentLTRB': ORNAMENTS,
        'bindingEvidence': 'Pinned in-file dialog and child declarations, plus existing own art registration',
        'nativeRuntimeVerified': False}, args.check)
    reference_record = save_json(BATCH / 'reference-inputs.json', {'schemaVersion': 1, 'newImageModelCalls': 0,
        'perOutputReferences': [{'output': png, 'nativeOutput': output,
            'directPaintInputs': [{**record(path), 'purpose': PAINT_PURPOSES[key]} for key, path in paths.items()],
            'comparisonOnly': {**record(old_frame), 'purpose': '旧自有面板的容器位置、文字与空区对照'},
            'lookedAtStyleReferences': [record(SKIN / 'references/tooltip-paper.png'),
                record(SKIN / 'references/team-ui.png'), record(SPRING / 'courtyard/master-v1.png'),
                record(SPRING / 'references/spring-beast-ui-activity.png')],
            'upstreamJadeGenerationReferences': skin_manifest['actualImageInputs'],
            'upstreamOrnamentGenerationReferences': spring_manifest['ornaments']['references']}],
        'contacts': sheets, 'font': record(FONT)}, args.check)
    selected = {**output, 'nativePath': NATIVE_PATH, 'sourceSha256': EXPECTED_SOURCE, 'sourceLoose': False,
                'sourcePacked': True, 'frames': [png], 'purpose': 'spring-festival-server-picker',
                'supersededFile': old['file'], 'supersededSha256': EXPECTED_PREVIOUS,
                'visualAccepted': False, 'nativeRuntimeVerified': False}
    manifest = save_json(BATCH / 'manifest.json', {'schemaVersion': 1, 'scope': 'Single original Spring district picker',
        'sourceContract': source, 'items': [selected], 'referenceInputs': reference_record, 'readback': proof,
        'builder': record(Path(__file__)), 'newModelGeneration': False, 'sourceArtCopiedToReplacement': False,
        'nativeRuntimeVerified': False, 'visualAccepted': False, 'fullGameArtComplete': False}, args.check)
    print(json.dumps({'manifest': manifest, 'resource': selected['sha256'], 'minimumListContrast': contrast,
                      'sourceContract': source['sha256'], 'independentReadback': proof['sha256'],
                      'check': args.check}, ensure_ascii=False))


if __name__ == '__main__':
    main()
