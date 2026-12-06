"""Register original countdown plates and a shared sweep under the existing native effect tracks."""

import argparse
import ast
from pathlib import Path
import re
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageFilter, ImageFont


HERE = Path(__file__).resolve().parent
MOTION = runpy.run_path(str(HERE.parents[1] / 'maps/spring-native-production-motion-v1/prepare.py'))
CODEC = MOTION['CODEC']
GEOMETRY = HERE / 'source-geometry.json'
MASTER = HERE / 'master.png'
RECEIPT = HERE / 'master.png.generation.json'
PREFIX = 'QQTang-Local/runtime/client-patched/'
EFFECT = 'effect/ready.eff'
RESOURCE_IDS = (135, 136, 137)
TEXT = {135: '准备', 136: '开战'}
REFERENCES = ['assets/ui/jade-parchment-v1/jade-title.png',
              'assets/ui/spring-wave-banner-motion-v1/03-settled.png']
TYPE_HEIGHT = {135: 40, 136: 53}
LANCZOS = Image.Resampling.LANCZOS


def capture_geometry():
    inputs = MOTION['SOURCE']
    index = (inputs / 'object.idx').read_bytes()
    package = (inputs / 'object.pkg').read_bytes()
    by_path = {entry['path'].lower(): entry for entry in MOTION['READER'].parse_index(index, len(package))['entries']}
    with ZipFile(inputs / 'QQTang-Local-v1.3.4.zip') as archive:
        exe = archive.read(PREFIX + 'Client.exe')
        effect = archive.read(PREFIX + EFFECT)
        literal = rb"['\"]magic(135|136|137)['\"]"
        consumers = [name.removeprefix(PREFIX) for name in archive.namelist()
                     if name.startswith(PREFIX) and name.endswith('.eff') and re.search(literal, archive.read(name))]
    version, tracks, _ = ast.literal_eval(effect.decode('ascii'))
    if (version != 9 or b'effect\\ready.eff\0' not in exe or consumers != [EFFECT]
            or [(track[0], track[1][0]) for track, _ in tracks]
            != [(137, 'magic137'), (135, 'magic135'), (136, 'magic136'), (137, 'magic137')]):
        raise ValueError('Pinned countdown effect, native caller or exclusive resource names changed')
    plays = [{'resourceId': part[0], 'firstConfigTime': keys[0][0], 'lastConfigTime': keys[-1][0]}
             for part, keys in tracks]
    items = []
    for resource in RESOURCE_IDS:
        path = f'object/magic/magic{resource:04d}.img'
        raw, compressed = MOTION['READER'].unpack_resource(package, by_path[path.replace('/', '\\')])
        header, _ = CODEC['inspect_native'](raw, metadata_only=True)
        row, = header['frames']
        if (header['version'] != 65536 or header['directions'] != 1 or header['trailingByteLength']
                or row['empty'] or row['pixelMode'] != 3 or row['index'] != 0
                or row['pixelDataOffset'] + row['pixelByteLength'] != len(raw)):
            raise ValueError(f'Unverified native framing for countdown resource {resource}')
        native = CODEC['decode_native_frame'](raw, row)
        items.append({'resourceId': resource, 'nativePath': path, 'sourceSha256': MOTION['hash_bytes'](raw),
                      'sourceCompressedSha256': compressed, 'sourceLength': len(raw),
                      'headerHex': raw[:row['pixelDataOffset']].hex(), 'nativeSize': list(native.size),
                      'nativeOffset': row['frameOffset'],
                      'sourceAlpha': MOTION['coverage'](native.getchannel('A'))})
    return {'sourceIndexSha256': MOTION['hash_bytes'](index), 'sourceClientExeSha256': MOTION['hash_bytes'](exe),
            'effect': {'nativePath': EFFECT, 'sha256': MOTION['hash_bytes'](effect), 'tracks': plays},
            'items': items}


def capture_typography(font_path, check):
    font = ImageFont.truetype(str(font_path), 240)
    if font.getname()[0] != 'Noto Sans SC':
        raise ValueError('Expected the local Noto Sans SC variable font for the original title lettering')
    font.set_variation_by_axes([900])
    images = []
    for resource, text in TEXT.items():
        mask = Image.new('L', (540, 300))
        draw = ImageDraw.Draw(mask)
        for index, char in enumerate(text):
            left, top, _, _ = font.getbbox(char)
            draw.text((10 + index * 266 - left, 18 - top), char, font=font, fill=255)
        cropped = mask.crop(mask.getbbox())
        images.append({'resourceId': resource, 'text': text,
                       **MOTION['persist_png'](HERE / f'type-{resource}.png', cropped, check)})
    MOTION['persist_json'](HERE / 'lettering.json', {
        'font': 'Noto Sans SC', 'fontFileSha256': MOTION['hash_bytes'](font_path.read_bytes()),
        'weight': 900, 'license': 'SIL Open Font License 1.1', 'glyphRasters': images,
    }, check)


def generations():
    receipt = MOTION['load'](RECEIPT)
    evidence = MOTION['evidence'](MASTER)
    if (receipt['sha256'] != evidence['sha256'] or receipt['output_path'] != evidence['file']
            or receipt['references'] != REFERENCES or receipt['bytes'] != MASTER.stat().st_size
            or receipt['ok'] is not True or receipt['used_openai_api_key'] is not True
            or receipt['model_requested'] != 'gpt-image-2.6-sunburst' or receipt['quality_requested'] != 'max'
            or receipt['background_requested'] != 'transparent'):
        raise ValueError('The countdown master no longer matches its real generation receipt')
    return {'master': evidence, 'receipt': MOTION['evidence'](RECEIPT), 'prompt': MOTION['evidence'](HERE / 'prompt-v1.txt'),
            'references': [MOTION['evidence'](MOTION['ROOT'] / name) for name in REFERENCES]}


def master_paints():
    with Image.open(MASTER) as master:
        if master.mode != 'RGBA' or master.size != (1536, 1024):
            raise ValueError('Expected three isolated original transition paintings')
        paints = []
        for y, end in ((0, 341), (341, 682), (682, 1024)):
            strip = master.crop((0, y, 1536, end))
            alpha = strip.getchannel('A').point([0 if a < 12 else a for a in range(256)])
            box = alpha.getbbox()
            if not box or min(box[0], 1536 - box[2], box[1], strip.height - box[3]) < 5:
                raise ValueError('The original paintings need isolated alpha padding in all three strips')
            strip.putalpha(alpha)
            paints.append(strip.crop(box).convert('RGBa'))
    return paints


def caption(board, resource, letters):
    expected = next(row for row in letters['glyphRasters'] if row['resourceId'] == resource)
    if expected['text'] != TEXT[resource]:
        raise ValueError('Stored lettering no longer matches the intended action')
    with Image.open(MOTION['checked'](expected)) as image:
        if image.mode != 'L' or image.getextrema() != (0, 255):
            raise ValueError('Expected genuine black-and-white lettering masks')
        height = TYPE_HEIGHT[resource]
        glyph = image.resize((round(height * image.width / image.height), height), LANCZOS)
    x = (board.width - glyph.width) // 2
    y = (board.height - glyph.height) // 2
    text = Image.new('L', board.size)
    text.paste(glyph, (x, y))
    ink = text.filter(ImageFilter.MaxFilter(7))
    region = board.getchannel('A').point(lambda a: 255 if a >= 192 else 0)
    if any(alpha >= 32 and background == 0 for alpha, background in zip(ink.tobytes(), region.tobytes(), strict=True)):
        raise ValueError('The countdown lettering must stay fully within the opaque center of its plate')
    # Paint a dark keyed edge, warm cream face and slightly brighter illuminated tops.
    board.paste((32, 21, 14, 255), (0, 0, board.width, board.height), ink)
    light = Image.new('RGBA', board.size)
    draw = ImageDraw.Draw(light)
    for row in range(board.height):
        warmth = max(0, min(1, (row - y) / height))
        draw.line((0, row, board.width, row), fill=(255, round(243 - 31 * warmth), round(198 - 79 * warmth), 255))
    board.paste(light, (0, 0), text)
    return board


def register(paint, entry):
    width, height = entry['nativeSize']
    if entry['resourceId'] == 135:
        # Adjust only the central lacquer to the shallower native footprint. Keep the painted cloud ends tall.
        large = paint.resize((2 * width, 2 * height), LANCZOS)
        canvas = Image.new('RGBa', large.size)
        for x in range(large.width):
            distance = min(x, large.width - 1 - x) / large.width
            blend = max(0, min(1, (distance - 0.10) / 0.12))
            scale = 1 - 0.38 * blend * blend * (3 - 2 * blend)
            band_height = round(large.height * scale)
            band = large.crop((x, 0, x + 1, large.height)).resize((1, band_height), LANCZOS)
            canvas.paste(band, (x, (large.height - band_height) // 2))
        return canvas.resize((width, height), LANCZOS).convert('RGBA')
    if entry['resourceId'] == 137:
        # Use the new master for both the luminous brushstroke and its faint, slightly wider glow.
        full = paint.resize((width, height), LANCZOS).convert('RGBA')
        alpha = full.getchannel('A').filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(0.85))
        glow = Image.new('RGBA', (width, height), (215, 94, 22))
        glow.putalpha(alpha.point([round(24 * opacity / 255) for opacity in range(256)]))
        solid = paint.resize((width - 6, height - 8), LANCZOS).convert('RGBA')
        glow.alpha_composite(solid, (2, 2))
        return glow
    return paint.resize((width, height), LANCZOS).convert('RGBA')


def export(data, check):
    generation = generations()
    paints = master_paints()
    letters = MOTION['load'](HERE / 'lettering.json')
    items, measurements = [], []
    contact = Image.new('RGBA', (882, 386), '#253936')
    draw = ImageDraw.Draw(contact)
    for line, (row, art) in enumerate(zip(data['items'], paints, strict=True)):
        resource = row['resourceId']
        template = bytearray(row['sourceLength'])
        header = bytes.fromhex(row['headerHex'])
        template[:len(header)] = header
        own = register(art, row)
        if resource in TEXT:
            own = caption(own, resource, letters)
        payload, _, decoded = CODEC['replace_frames'](bytes(template), {0: own})
        (stored, picture), = decoded
        status = MOTION['coverage'](picture.getchannel('A'))
        if stored['frameOffset'] != row['nativeOffset'] or list(picture.size) != row['nativeSize']:
            raise ValueError('Countdown native output changed the source signed pivot or dimensions')
        for old, new in zip(row['sourceAlpha'], status, strict=True):
            if (not new['box'] or max(abs(a - b) for a, b in zip(old['box'], new['box'], strict=True)) > 2
                    or abs(new['pixels'] / old['pixels'] - 1) > 0.12):
                raise ValueError(f'Retail size and alpha coverage error at {resource}: {status}')
        base = HERE / str(resource)
        file = MOTION['persist'](base / Path(row['nativePath']).name, payload, check)
        frame = {'index': 0, **MOTION['persist_png'](base / 'frame.png', picture, check)}
        items.append({'resourceId': resource, 'nativePath': row['nativePath'], 'sourceSha256': row['sourceSha256'],
                      **file, 'frames': [frame]})
        measurements.append({'resourceId': resource, 'sourceAlpha': row['sourceAlpha'], 'nativeAlpha': status})
        y = 6 + 126 * line
        draw.text((14, y + 12), str(resource), fill='#f3ddb8')
        contact.alpha_composite(picture, (60 + (386 - picture.width) // 2, y))
        small = picture.resize((picture.width // 2, picture.height // 2), LANCZOS)
        contact.alpha_composite(small, (510 + (300 - small.width) // 2, y + 27))
    preview = MOTION['persist_png'](HERE / 'native-contact.png', contact.convert('RGB'), check)
    evidence = MOTION['persist_json'](HERE / 'render-evidence.json', {'items': measurements, 'preview': preview}, check)
    MOTION['persist_json'](HERE / 'manifest.json', {'schemaVersion': 1, 'sourceGeometry': MOTION['evidence'](GEOMETRY),
                          'generation': generation, 'lettering': MOTION['evidence'](HERE / 'lettering.json'),
                          'renderEvidence': evidence, 'items': items, 'userVisualAccepted': False}, check)
    print('Three original native countdown resources verified against the exact existing effect track contract.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture', action='store_true')
    parser.add_argument('--font', type=Path)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--verify-source', action='store_true')
    options = parser.parse_args()
    if options.capture:
        MOTION['persist_json'](GEOMETRY, capture_geometry(), GEOMETRY.exists())
    if options.font:
        capture_typography(options.font, options.check)
    geometry = MOTION['load'](GEOMETRY)
    if options.verify_source and geometry != capture_geometry():
        raise ValueError('Pinned countdown framing and effect records differ')
    export(geometry, options.check)
