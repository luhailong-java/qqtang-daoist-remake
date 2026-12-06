"""Register original breaking rock, flame charm and electric charm atlas frames."""

import argparse
import re
import runpy
from pathlib import Path
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
M = runpy.run_path(str(HERE.parent / 'spring-native-production-motion-v1/prepare.py'))
ROOT, DATA, CODEC, READER = (M[key] for key in ('ROOT', 'SOURCE', 'CODEC', 'READER'))
GEOMETRY = HERE / 'source-geometry.json'
ATLAS = HERE / 'master.png'
PROVENANCE = HERE / 'master.png.generation.json'
PROMPT = HERE / 'prompt-v1.txt'
ROCK = HERE.parent / 'spring-exploration-boulder-16005-v1/00-boulder.png'
ATLAS_INPUTS = (ROCK, HERE.parent / 'spring-flame-ritual-skull-v1/03-crest.png',
                HERE.parent / 'spring-electric-ritual-skull-v1/00-paired.png')
ITEMS = (16005, 17027, 17028)
ATLAS_ROWS = {16005: (0, 290), 17027: (290, 628), 17028: (628, 1024)}
ANCHORS = {17027: (271, 239, 207), 17028: (264, 232, 200)}
SOURCE_BANDS = {17027: (119, 244), 17028: (117, 236)}
# Native rows allotted to the crown and handle. The copper body holds the rest of the frame.
STANCES = {17027: [(16, 11), (18, 15), (15, 11)], 17028: [(14, 12), (19, 12), (24, 13)]}
CHARM_SCALES = {17027: [(0.24, 0.23), (0.26, 0.24), (0.26, 0.225)],
                17028: [(0.21, 0.235), (0.18, 0.191), (0.14, 0.155)]}


def capture():
    p = (DATA / 'object.pkg').read_bytes()
    q = (DATA / 'object.idx').read_bytes()
    entries = {row['path'].lower(): row for row in READER.parse_index(q, len(p))['entries']}
    table = {row['elementId']: row for row in M['load'](M['INDEX'])['elements']}
    with ZipFile(DATA / 'QQTang-Local-v1.3.4.zip') as zip_file:
        registry = zip_file.read(M['ARCHIVE_MEMBER'])
    parts = re.split(rb'(?m)^class\s+(QQTMapElem\d+)\b[^\r\n]*', registry)
    classes = dict(zip(parts[1::2], parts[2::2], strict=True))
    items = []
    for element in ITEMS:
        row = table[element]
        entry = entries[row['candidatePath'].lower()]
        path = entry['path'].replace('\\', '/')
        image_id = re.findall(rb'(?m)^\s*imageID\s*=\s*(\d+)', classes[f'QQTMapElem{element}'.encode()])
        raw, compressed = READER.unpack_resource(p, entry)
        metadata, _ = CODEC['inspect_native'](raw, metadata_only=True)
        if (image_id != [str(element).encode()] or row['usedByMapCount'] != 0 or row['usedByMaps']
                or row['referenceOnly'] is not True or row['dimgSha256'] != M['hash_bytes'](raw)
                or row['compressedStreamSha256'] != compressed or metadata['trailingByteLength']
                or metadata['directions'] != 1 or metadata['frameCount'] != (4 if element == 16005 else 3)):
            raise ValueError(f'Incorrect native source or registry at map element {element}')
        start, headers, shapes, fingerprints = 0, [], [], set()
        for slot in metadata['frames']:
            end = slot['pixelDataOffset']
            if slot['empty'] or slot['pixelMode'] != 3 or end <= start:
                raise ValueError('Unexpected source frame or pixel format')
            headers.append({'offset': start, 'hex': raw[start:end].hex()})
            start = end + slot['pixelByteLength']
            decoded = CODEC['decode_native_frame'](raw, slot)
            fingerprints.add((decoded.size, M['hash_bytes'](decoded.tobytes())))
            shapes.append({'index': slot['index'], 'nativeSize': list(decoded.size),
                           'nativeOffset': slot['frameOffset'], 'sourceAlpha': M['coverage'](decoded.getchannel('A'))})
        if start != len(raw) or len(fingerprints) != len(shapes):
            raise ValueError('Unexpected trailing payload or duplicate frame')
        items.append({'elementId': element, 'nativePath': path, 'registryImageId': element,
                      'sourceSha256': M['hash_bytes'](raw), 'sourceLength': len(raw), 'headers': headers,
                      'originalPlacementCount': 0, 'mapElementOffset': row['mapElemOffsetRaw'], 'frames': shapes})
    return {'schemaVersion': 1, 'sourceIndexSha256': M['hash_bytes'](q),
            'registry': {'archiveMember': M['ARCHIVE_MEMBER'], 'sha256': M['hash_bytes'](registry)},
            'atlas': M['evidence'](ATLAS), 'generationRecord': M['evidence'](PROVENANCE),
            'prompt': M['evidence'](PROMPT), 'intactRock': M['evidence'](ROCK),
            'atlasInputs': [M['evidence'](art) for art in ATLAS_INPUTS], 'items': items}


def alpha_bounds(image, threshold):
    return image.getchannel('A').point(lambda value: 255 if value >= threshold else 0).getbbox()


def sprite(atlas, element, index):
    top, bottom = ATLAS_ROWS[element]
    column = index - 1 if element == 16005 else index
    return atlas.crop((512 * column, top, 512 * (column + 1), bottom))


def paint_rock(source, shape):
    index = shape['index']
    native_size = tuple(shape['nativeSize'])
    original = source.copy()
    if index < 2:
        alpha = original.getchannel('A').point(lambda a: max(0, min(255, (a - 8) * 255 // 6)))
        original.putalpha(alpha)
        return original.crop(alpha_bounds(original, 8)).convert('RGBa').resize(
            native_size, Image.Resampling.LANCZOS).convert('RGBA')
    bounds = alpha_bounds(original, 16)
    if index == 2:
        # The small outside piece breaks farther outward, keeping the six original pieces separate.
        fragment_window = (315, 183, 389, 256)
        fragment = original.crop(fragment_window)
        original.paste((0, 0, 0, 0), fragment_window)
    raster = original.crop(bounds).convert('RGBa').resize(native_size, Image.Resampling.LANCZOS).convert('RGBA')
    drop = 155 if index == 2 else 25
    raster.putalpha(raster.getchannel('A').point(lambda a: max(0, min(255, (a - drop) * 12))))
    if index == 2:
        fragment = fragment.crop(alpha_bounds(fragment, 145)).convert('RGBa').resize(
            (9, 8), Image.Resampling.LANCZOS).convert('RGBA')
        fragment.putalpha(fragment.getchannel('A').point(lambda a: max(0, min(255, (a - 108) * 12))))
        raster.alpha_composite(fragment, (50, 29))
    return raster


def bend_charm(image, element, shape):
    index = shape['index']
    width, height = shape['nativeSize']
    source_box = alpha_bounds(image, 24)
    body_x = ANCHORS[element][index]
    native_x = 22 - shape['nativeOffset'][0]
    top_height, foot_height = STANCES[element][index]
    upper, lower = SOURCE_BANDS[element]
    bands = zip((source_box[1], upper, lower), (upper, lower, source_box[3]),
                (0, top_height, height - foot_height), (top_height, height - foot_height, height), strict=True)
    vertical = Image.new('RGBa', (512, height * 4))
    original = image.convert('RGBa')
    for start, end, first, last in bands:
        art = original.crop((0, start, 512, end))
        vertical.paste(art.resize((512, 4 * (last - first)), Image.Resampling.LANCZOS), (0, 4 * first))
    # Warp around the original post. A broad copper body holds its position while long flames and arcs roll past it.
    target_x = 4 * native_x
    pixels = vertical.getchannel(3)
    left_strength, right_strength = (4 * v for v in CHARM_SCALES[element][index])
    mesh = []
    for y in range(vertical.height):
        vicinity = pixels.crop((0, max(0, y - 3), 512, min(vertical.height, y + 4)))
        bounds = vicinity.point(lambda value: 255 if value >= 24 else 0).getbbox()
        a, b = (body_x - 1, body_x + 1) if not bounds else (bounds[0], bounds[2])
        # Keep both edges inside the native frame without clipping the painted extremities.
        left_scale = min(left_strength, target_x / max(1, body_x - a))
        right_scale = min(right_strength, (4 * width - target_x) / max(1, b - body_x))
        left = body_x - target_x / left_scale
        right = body_x + (4 * width - target_x) / right_scale
        for x0, x1, u0, u1 in ((0, target_x, left, body_x), (target_x, 4 * width, body_x, right)):
            mesh.append(((x0, y, x1, y + 1), (u0, y, u0, y + 1, u1, y + 1, u1, y)))
    shaped = vertical.transform((4 * width, 4 * height), Image.Transform.MESH, mesh, Image.Resampling.BICUBIC)
    native = shaped.resize((width, height), Image.Resampling.LANCZOS).convert('RGBA')
    if element == 17028 or index == 2:
        # Remove low-alpha fringe outside the painted flame or arc. Keep the sharp colored core.
        native.putalpha(native.getchannel('A').point(lambda a: 0 if a < 19 else a))
    return native


def build(entry, atlas, rock, check):
    element = entry['elementId']
    original = bytearray(entry['sourceLength'])
    for span in entry['headers']:
        offset, data = span['offset'], bytes.fromhex(span['hex'])
        original[offset:offset + len(data)] = data
    pictures = {}
    for shape in entry['frames']:
        i = shape['index']
        glyph = rock if (element, i) == (16005, 0) else sprite(atlas, element, i)
        pictures[i] = paint_rock(glyph, shape) if element == 16005 else bend_charm(glyph, element, shape)
    converted, _, decoded = CODEC['replace_frames'](bytes(original), pictures)
    out = HERE / str(element)
    dimg = M['persist'](out / Path(entry['nativePath']).name, converted, check)
    frames, evidence, fingerprints = [], [], set()
    for slot, picture in decoded:
        i = slot['index']
        shape = entry['frames'][i]
        if (list(picture.size), slot['frameOffset']) != (shape['nativeSize'], shape['nativeOffset']):
            raise ValueError(f'Native anchor changed at {element}/{i}')
        fingerprints.add((picture.size, M['hash_bytes'](picture.tobytes())))
        coverage = M['coverage'](picture.getchannel('A'))
        for expected, observed in zip(shape['sourceAlpha'], coverage, strict=True):
            edge = max(abs(a - b) for a, b in zip(expected['box'], observed['box'], strict=True))
            area = abs(observed['pixels'] / expected['pixels'] - 1)
            if edge > 1 or area > 0.12:
                raise ValueError(f'{element}/{i}: footprint differs by {edge}px and {area:.2%}; {observed}')
        evidence.append({'index': i, 'originalArtworkAlpha': coverage, 'nativeOffset': shape['nativeOffset']})
        frames.append({'index': i, **M['persist_png'](out / f'native-{i:02}.png', picture, check)})
    if len(fingerprints) != len(decoded):
        raise ValueError(f'Original poses were lost in {element}')
    return {'elementId': element, 'nativePath': entry['nativePath'], 'sourceSha256': entry['sourceSha256'],
            **dimg, 'frames': frames}, evidence, decoded


def export(source, check):
    receipt = M['load'](M['checked'](source['generationRecord']))
    if (not receipt['ok'] or receipt['sha256'] != source['atlas']['sha256']
            or receipt['output_path'] != source['atlas']['file']
            or receipt['references'] != [entry['file'] for entry in source['atlasInputs']]):
        raise ValueError('Image generation record and artwork differ')
    M['checked'](source['prompt'])
    for entry in source['atlasInputs']:
        M['checked'](entry)
    with Image.open(M['checked'](source['atlas'])) as raw_atlas, Image.open(M['checked'](source['intactRock'])) as raw_rock:
        atlas, rock = raw_atlas.copy(), raw_rock.copy()
    if (atlas.mode, atlas.size, atlas.getchannel('A').getextrema()[0]) != ('RGBA', (1536, 1024), 0):
        raise ValueError('Expected a 1536×1024 atlas with transparent separations')
    contact = Image.new('RGBA', (470, 282), '#2a403e')
    draw = ImageDraw.Draw(contact)
    items, measurements = [], []
    for row, entry in enumerate(source['items']):
        item, evidence, decoded = build(entry, atlas, rock, check)
        y = row * 94
        draw.text((8, y + 8), str(entry['elementId']), fill='#ffe5ad')
        for slot, picture in decoded:
            left, top = slot['frameOffset']
            contact.alpha_composite(picture, (64 + slot['index'] * 96 + left, y + top))
        items.append(item)
        measurements.append({'elementId': item['elementId'], 'frames': evidence})
    preview = M['persist_png'](HERE / 'native-contact.png', contact.convert('RGB'), check)
    M['persist_json'](HERE / 'render-evidence.json', {'nativeScaleContact': preview, 'items': measurements}, check)
    M['persist_json'](HERE / 'manifest.json', {'schemaVersion': 1, 'sourceGeometry': M['evidence'](GEOMETRY),
                      'items': items, 'nativeRuntimeVerified': False, 'userVisualAccepted': False}, check)
    print('Three original map animation resources with ten distinct native frames verified.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture', action='store_true')
    parser.add_argument('--verify-source', action='store_true')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    if args.capture:
        M['persist_json'](GEOMETRY, capture(), GEOMETRY.exists())
    data = M['load'](GEOMETRY)
    if args.verify_source and capture() != data:
        raise ValueError('Archived native frame windows differ')
    export(data, args.check)
