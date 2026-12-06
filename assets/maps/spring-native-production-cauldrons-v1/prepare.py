"""Register two previously painted cauldron sequences and retain native framing."""

import argparse
from io import BytesIO
from itertools import product
from pathlib import Path
import runpy

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
MOTION = runpy.run_path(str(HERE.parent / 'spring-native-production-motion-v1/prepare.py'))
GEOMETRY = HERE / 'source-geometry.json'
BODY_DEPTH = {17039: 57, 17046: 28}


def register(original, shape, body_depth):
    width, height = shape['nativeSize']
    crop = original.getchannel('A').point(lambda a: 255 if a >= 8 else 0).getbbox()
    if original.mode != 'RGBA' or original.size != (4 * width, 4 * height) or not crop:
        raise ValueError('Expected one complete 4× original sprite')
    art = original.crop(crop).convert('RGBa')
    left, top, right, bottom = shape['sourceAlpha'][0]['box']
    best = None
    options = product((0, -1, 1), (0, -1, 1), (0, -1, 1), (0, -1, 1), (0, -2, 2, -4, 4))
    for dw, dh, dx, dy, depth_adjustment in options:
        w, h, x, y = right - left + dw, bottom - top + dh, left + dx, top + dy
        protected_rows = body_depth + depth_adjustment
        cut = art.height - 4 * protected_rows
        split = h - protected_rows
        if not (0 < cut < art.height and 0 < split < h and 0 <= x <= width - w and 0 <= y <= height - h):
            continue
        if not (0.92 <= 4 * w / art.width <= 1.10 and 0.65 <= 4 * split / cut <= 1.90):
            continue
        premultiplied = Image.new('RGBa', (w, h))
        bands = ((0, cut, 0, split), (cut, art.height, split, h))
        for begin, end, target_top, target_bottom in bands:
            band = art.crop((0, begin, art.width, end))
            resized = band.resize((w, target_bottom - target_top), Image.Resampling.LANCZOS)
            premultiplied.paste(resized, (0, target_top))
        picture = Image.new('RGBA', (width, height))
        picture.paste(premultiplied.convert('RGBA'), (x, y))
        actual = MOTION['coverage'](picture.getchannel('A').point(MOTION['ALPHA_LUT']))
        if not all(row['box'] for row in actual):
            continue
        edge = [abs(a - b) for source, row in zip(shape['sourceAlpha'], actual, strict=True)
                for a, b in zip(source['box'], row['box'], strict=True)]
        area = [abs(row['pixels'] / source['pixels'] - 1)
                for source, row in zip(shape['sourceAlpha'], actual, strict=True)]
        error = (max(edge), max(area), sum(edge), abs(depth_adjustment),
                 abs(dx) + abs(dy) + abs(dw) + abs(dh))
        if best is None or error < best[0]:
            best = (error, picture, {'authoredCrop4x': crop, 'targetNativeXYWH': [x, y, w, h],
                                     'protectedBodyHeightNative': protected_rows,
                                     'effectBodyBoundaryNative': y + split})
    if not best or best[0][0] > 1 or best[0][1] > 0.12:
        raise ValueError(f'The owned body and effect cannot fit unchanged frame {shape["index"]}')
    return best[1], best[2]


def build(entry, check):
    MOTION['checked'](entry['originalSequence'])
    original = bytearray(entry['sourceLength'])
    for row in entry['headers']:
        start, data = row['offset'], bytes.fromhex(row['hex'])
        original[start:start + len(data)] = data
    meta, _ = MOTION['CODEC']['inspect_native'](bytes(original), metadata_only=True)
    pictures, registration = {}, {}
    for slot, shape in zip(meta['frames'], entry['frames'], strict=True):
        index = shape['index']
        if (slot['index'], slot['frameOffset'], [slot['width'], slot['height']]) != (
                index, shape['nativeOffset'], shape['nativeSize']) or shape['aliasOf'] is not None:
            raise ValueError('The two source objects require distinct, explicitly registered native positions')
        with Image.open(MOTION['checked'](shape['art'])) as art:
            pictures[index], registration[index] = register(art, shape, BODY_DEPTH[entry['elementId']])
    output, _, decoded = MOTION['CODEC']['replace_frames'](bytes(original), pictures)
    if len({MOTION['hash_bytes'](p.tobytes()) for _, p in decoded}) != len(entry['frames']):
        raise ValueError('An authored flame or ladle pose was lost while encoding')
    base = HERE / str(entry['elementId'])
    wrapper = MOTION['persist'](base / Path(entry['nativePath']).name, output, check)
    frames, measurements = [], []
    for row, picture in decoded:
        i = row['index']
        actual = MOTION['coverage'](picture.getchannel('A'))
        for x, y in zip(entry['frames'][i]['sourceAlpha'], actual, strict=True):
            if max(abs(a - b) for a, b in zip(x['box'], y['box'], strict=True)) > 1 or abs(y['pixels'] / x['pixels'] - 1) > 0.12:
                raise ValueError('Readback failed source occupancy review')
        frames.append({'index': i, **MOTION['persist_png'](base / f'native-{i:02}.png', picture, check)})
        measurements.append({'frame': i, 'registered': registration[i], 'actualAlpha': actual})
    return {'nativePath': entry['nativePath'], 'sourceSha256': entry['sourceSha256'], **wrapper,
            'frames': frames, 'elementId': entry['elementId']}, measurements, decoded


def export(geometry, check):
    items, rows = [], []
    contact = Image.new('RGBA', (840, 250), '#253936')
    draw = ImageDraw.Draw(contact)
    for y, entry in zip((0, 123), geometry['items'], strict=True):
        obj, measurements, decoded = build(entry, check)
        items.append(obj)
        rows.append({'elementId': entry['elementId'], 'frames': measurements})
        draw.text((8, y + 4), str(entry['elementId']), fill='#f3ddb8')
        for i, (_, pic) in enumerate(decoded):
            contact.alpha_composite(pic, (62 + i * 128 + (128 - pic.width) // 2, y + 112 - pic.height))
    preview = MOTION['persist_png'](HERE / 'native-contact.png', contact.convert('RGB'), check)
    MOTION['persist_json'](HERE / 'render-evidence.json', {'items': rows, 'preview': preview}, check)
    MOTION['persist_json'](HERE / 'manifest.json', {'schemaVersion': 1, 'sourceGeometry': MOTION['evidence'](GEOMETRY),
                           'items': items, 'nativeRuntimeVerified': False, 'userVisualAccepted': False}, check)
    print('Two original cauldron sequences, 11 distinct native frames and stable vessel registration verified.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture', action='store_true')
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--verify-source', action='store_true')
    options = parser.parse_args()
    if options.capture:
        MOTION['persist_json'](GEOMETRY, MOTION['source_geometry'](list(BODY_DEPTH)), GEOMETRY.exists())
    source = MOTION['load'](GEOMETRY)
    if options.verify_source and MOTION['source_geometry'](list(BODY_DEPTH)) != source:
        raise ValueError('The frozen original frame evidence changed')
    export(source, options.check)
