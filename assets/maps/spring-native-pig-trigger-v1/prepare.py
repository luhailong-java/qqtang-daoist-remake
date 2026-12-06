"""Build original rear-pig reactions in the exact twelve native trigger windows."""

import argparse
from pathlib import Path
import re
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageFilter, ImageOps


HERE = Path(__file__).resolve().parent
MOTION = runpy.run_path(str(HERE.parent / 'spring-native-production-motion-v1/prepare.py'))
CODEC = MOTION['CODEC']
GEOMETRY = HERE / 'source-geometry.json'
STAND = HERE.parent / 'spring-native-production-motion-v1/manifest.json'
MASTER = HERE / 'master.png'
PEN = HERE / 'pen.png'
WIDTH, HEIGHT, STAND_TOP = 80, 76, 12
FRONT_TOP = 37
STILL_POSITIONS = {0: 0, 3: 1}
POSES = {
    1: (2, 23, 44, 32),
    2: (5, 23, 47, 28),
    4: (1, 23, 48, 24),
    5: (2, 22, 46, 35),
    6: (3, 21, 49, 36),
    7: (4, 22, 49, 35),
    8: (2, 23, 46, 35),
    9: (4, 22, 48, 32),
    10: (4, 22, 49, 36),
    11: (5, 23, 47, 33),
}
REAR_MASK = ((27, 3), (37, 10), (44, 7), (52, 7), (65, 10), (72, 14), (73, 22),
             (67, 24), (66, 29), (60, 27), (55, 26), (47, 26), (41, 27), (34, 29),
             (30, 30), (26, 34), (22, 30), (21, 22), (24, 15), (24, 8))
LANCZOS = Image.Resampling.LANCZOS


def capture_source():
    source = MOTION['SOURCE']
    raw_index = (source / 'object.idx').read_bytes()
    package = (source / 'object.pkg').read_bytes()
    index = {entry['path'].lower(): entry for entry in MOTION['READER'].parse_index(raw_index, len(package))['entries']}
    layout = {entry['elementId']: entry for entry in MOTION['load'](MOTION['INDEX'])['elements']}
    with ZipFile(source / 'QQTang-Local-v1.3.4.zip') as archive:
        registry = archive.read(MOTION['ARCHIVE_MEMBER'])
    parts = re.split(rb'(?m)^class\s+(QQTMapElem\d+)\b[^\r\n]*', registry)
    classes = dict(zip(parts[1::2], parts[2::2], strict=True))
    resources = []
    for element in (9007, 9008):
        name = f'object/mapElem/pig/elem{element % 10}_trigger.img'
        details = layout[element]
        body = classes[details['className'].encode()]
        if (re.findall(rb'(?m)^\s*imageID\s*=\s*(\d+)', body) != [str(element).encode()]
                or re.findall(rb'(?m)^\s*canDoSpecial\s*=\s*(\d+)', body) != [b'3']
                or details['candidatePath'].replace('\\', '/').replace('_stand', '_trigger') != name
                or not details['usedByMapCount']):
            raise ValueError(f'Unverified pig pen action at {element}')
        raw, compressed_sha = MOTION['READER'].unpack_resource(package, index[name.lower().replace('/', '\\')])
        metadata, _ = CODEC['inspect_native'](raw, metadata_only=True)
        if (metadata['declaredCanvas'] != [WIDTH, HEIGHT] or metadata['frameCount'] != 12
                or metadata['directions'] != 1 or metadata['version'] != 65536 or metadata['trailingByteLength']):
            raise ValueError(f'Unverified native trigger framing at {element}')
        headers, frames, cursor = [], [], 0
        source_pixels = set()
        for row in metadata['frames']:
            y = row['frameOffset'][1]
            if (row['pixelMode'] != 3 or row['empty'] or row['frameOffset'][0] != 0
                    or row['width'] != WIDTH or y + row['height'] != HEIGHT):
                raise ValueError(f'Trigger frame anchor changed at {element}:{row["index"]}')
            start = row['pixelDataOffset']
            headers.append({'offset': cursor, 'hex': raw[cursor:start].hex()})
            cursor = start + row['pixelByteLength']
            image = CODEC['decode_native_frame'](raw, row)
            digest = MOTION['hash_bytes'](image.tobytes())
            source_pixels.add(digest)
            frames.append({'index': row['index'], 'nativeSize': list(image.size), 'nativeOffset': row['frameOffset'],
                           'sourceAlpha': MOTION['coverage'](image.getchannel('A')), 'sourceRgbaSha256': digest})
        if cursor != len(raw) or len(source_pixels) != len(frames):
            raise ValueError('Expected 12 independent source rasters and strictly bounded headers')
        resources.append({'elementId': element, 'nativePath': name, 'sourceSha256': MOTION['hash_bytes'](raw),
                          'compressedSha256': compressed_sha, 'sourceLength': len(raw), 'registration': 3,
                          'mapElementOffset': details['mapElemOffsetRaw'], 'usedByMaps': details['usedByMaps'],
                          'headers': headers, 'frames': frames})
    return {'sourceIndexSha256': MOTION['hash_bytes'](raw_index),
            'registrySha256': MOTION['hash_bytes'](registry), 'items': resources}


def receipt(master, prompt, expected_references):
    path = master.with_suffix('.png.generation.json')
    data = MOTION['load'](path)
    evidence = MOTION['evidence'](master)
    if (data['sha256'] != evidence['sha256'] or data['output_path'] != evidence['file']
            or data['bytes'] != master.stat().st_size or data['references'] != expected_references
            or data['ok'] is not True or data['used_openai_api_key'] is not True
            or data['model_requested'] != 'gpt-image-2.6-sunburst' or data['quality_requested'] != 'max'
            or data['background_requested'] != 'transparent'):
        raise ValueError(f'Generation receipt differs for {master.name}')
    return {'master': evidence, 'prompt': MOTION['evidence'](prompt), 'receipt': MOTION['evidence'](path),
            'references': [MOTION['evidence'](MOTION['ROOT'] / name) for name in expected_references]}


def isolate(path, columns, rows):
    with Image.open(path) as picture:
        if picture.mode != 'RGBA' or picture.size != (1536, 1024):
            raise ValueError(f'Expected a 1536×1024 transparent master for {path.name}')
        cells = []
        width, height = picture.width // columns, picture.height // rows
        for i in range(columns * rows):
            x, y = width * (i % columns), height * (i // columns)
            tile = picture.crop((x, y, x + width, y + height))
            alpha = tile.getchannel('A').point([0 if a < 12 else a for a in range(256)])
            box = alpha.getbbox()
            if not box or min(box[0], box[1], width - box[2], height - box[3]) < 6:
                raise ValueError(f'{path.name} cell {i} must contain one complete, isolated original sprite')
            tile.putalpha(alpha)
            cells.append(tile.crop(box).convert('RGBa'))
    return cells


def load_still(element):
    resource = next(row for row in MOTION['load'](STAND)['items'] if row['elementId'] == element)
    still = {}
    for row in resource['frames'][:2]:
        with Image.open(MOTION['checked'](row)) as file:
            if file.mode != 'RGBA' or file.size != (WIDTH, HEIGHT - STAND_TOP):
                raise ValueError('Original standing frame must be at native scale')
            still[row['index']] = file.copy()
    return still


def empty_chamber(still, pen, mirror):
    # Select only the rear pig area. The flower trough, rear posts, front pig and front gate use installed art.
    factor = 4
    mask = Image.new('L', (WIDTH * factor, still.height * factor))
    polygon = [(x * factor, y * factor) for x, y in REAR_MASK]
    ImageDraw.Draw(mask).polygon(polygon, fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(1.4)).resize(still.size, LANCZOS)
    if mirror:
        mask = ImageOps.mirror(mask)
    rest = still.copy()
    wood = pen.resize(still.size, LANCZOS).convert('RGBA')
    rest.paste(wood, (0, 0), mask)
    return rest


def trigger_picture(entry, poses, chamber, still, mirror):
    index = entry['index']
    y = entry['nativeOffset'][1]
    whole = Image.new('RGBA', (WIDTH, HEIGHT))
    if index in STILL_POSITIONS:
        whole.paste(still[STILL_POSITIONS[index]], (0, STAND_TOP))
    else:
        whole.paste(chamber, (0, STAND_TOP))
        pose, x, width, height = POSES[index]
        pig = poses[pose].resize((width, height), LANCZOS).convert('RGBA')
        if mirror:
            x = WIDTH - x - width
            pig = ImageOps.mirror(pig)
        whole.alpha_composite(pig, (x, y))
    # Keep the lower face and all four front posts fixed, including when the rear pig lands.
    original_front = still[0].crop((0, FRONT_TOP, WIDTH, HEIGHT - STAND_TOP))
    whole.paste(original_front, (0, FRONT_TOP + STAND_TOP))
    return whole.crop((0, y, WIDTH, HEIGHT))


def build(row, poses, pen, check):
    template = bytearray(row['sourceLength'])
    for part in row['headers']:
        start, data = part['offset'], bytes.fromhex(part['hex'])
        template[start:start + len(data)] = data
    still = load_still(row['elementId'])
    mirror = row['elementId'] == 9008
    chamber = empty_chamber(still[0], pen, mirror)
    pictures = {entry['index']: trigger_picture(entry, poses, chamber, still, mirror) for entry in row['frames']}
    resource, _, decoded = CODEC['replace_frames'](bytes(template), pictures)
    if len({MOTION['hash_bytes'](pic.tobytes()) for _, pic in decoded}) != len(row['frames']):
        raise ValueError('Native trigger encoding lost a distinct original reaction')
    directory = HERE / str(row['elementId'])
    previews, measurements = [], []
    for (stored, picture), source in zip(decoded, row['frames'], strict=True):
        n = stored['index']
        if (n, stored['frameOffset'], list(picture.size)) != (source['index'], source['nativeOffset'], source['nativeSize']):
            raise ValueError('Native frame changed its original dimensions or signed pivot')
        if n == 0 and picture.tobytes() != still[0].tobytes():
            raise ValueError('The opening trigger pose must match the installed standing sprite exactly')
        coverage = MOTION['coverage'](picture.getchannel('A'))
        for old, actual in zip(source['sourceAlpha'], coverage, strict=True):
            if (not actual['box'] or max(abs(a - b) for a, b in zip(old['box'], actual['box'], strict=True)) > 1
                    or abs(actual['pixels'] / old['pixels'] - 1) > 0.12):
                raise ValueError(f'Trigger frame alpha outside tolerance at {row["elementId"]}:{n}: {coverage}')
        y = source['nativeOffset'][1]
        stable_rows = HEIGHT - STAND_TOP - FRONT_TOP
        patch = (0, picture.height - stable_rows, WIDTH, picture.height)
        expected = still[0].crop((0, FRONT_TOP, WIDTH, HEIGHT - STAND_TOP))
        if expected.tobytes() != picture.crop(patch).tobytes() or y + picture.height != HEIGHT:
            raise ValueError('Native encoding altered the fixed front gate and base')
        previews.append({'index': n, **MOTION['persist_png'](directory / f'frame-{n:02d}.png', picture, check)})
        measurements.append({'index': n, 'nativeOffset': stored['frameOffset'], 'sourceAlpha': source['sourceAlpha'],
                             'nativeAlpha': coverage})
    file = MOTION['persist'](directory / Path(row['nativePath']).name, resource, check)
    return {'elementId': row['elementId'], 'nativePath': row['nativePath'], 'sourceSha256': row['sourceSha256'],
            **file, 'frames': previews}, measurements, decoded


def export(data, check):
    references = [f'assets/maps/pig/animation-candidates/{element}/frames-compatible-x4/frame-000.png'
                  for element in (9007, 9008)]
    generation = [receipt(MASTER, HERE / 'prompt-v1.txt', references),
                  receipt(PEN, HERE / 'pen-prompt-v1.txt', references)]
    poses, pens = isolate(MASTER, 3, 2), isolate(PEN, 2, 1)
    contact = Image.new('RGBA', (1176, 768), '#253936')
    draw = ImageDraw.Draw(contact)
    items, metrics = [], []
    for line, (row, wood) in enumerate(zip(data['items'], pens, strict=True)):
        item, frames, decoded = build(row, poses, wood, check)
        items.append(item)
        metrics.append({'elementId': item['elementId'], 'frames': frames})
        draw.text((12, line * 384 + 8), str(item['elementId']), fill='#f3ddb8')
        for i, (_, picture) in enumerate(decoded):
            x, bottom = 23 + (i % 6) * 192, 178 + (i // 6) * 176 + line * 384
            scaled = picture.resize((2 * picture.width, 2 * picture.height), Image.Resampling.NEAREST)
            contact.alpha_composite(scaled, (x, bottom - scaled.height))
            draw.text((x + 72, bottom + 6), str(i + 1), fill='#f3ddb8')
    preview = MOTION['persist_png'](HERE / 'native-contact.png', contact.convert('RGB'), check)
    evidence = MOTION['persist_json'](HERE / 'render-evidence.json', {'items': metrics, 'preview': preview}, check)
    MOTION['persist_json'](HERE / 'manifest.json', {'schemaVersion': 1, 'sourceGeometry': MOTION['evidence'](GEOMETRY),
                          'generation': generation, 'standingAssets': MOTION['evidence'](STAND),
                          'renderEvidence': evidence, 'items': items, 'userVisualAccepted': False}, check)
    print('Two original pig pen triggers, 24 distinct native frames, fixed front gate and exact stored frame metadata verified.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture', action='store_true')
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--verify-source', action='store_true')
    options = parser.parse_args()
    if options.capture:
        MOTION['persist_json'](GEOMETRY, capture_source(), GEOMETRY.exists())
    data = MOTION['load'](GEOMETRY)
    if options.verify_source and data != capture_source():
        raise ValueError('Frozen native source evidence has changed')
    export(data, options.check)
