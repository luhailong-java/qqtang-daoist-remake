"""Extend the original three snow figures with matching native eye flashes."""

import argparse
import runpy
from pathlib import Path

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
STANDING = HERE.parent / 'spring-native-production-static-props-v1'
S = runpy.run_path(str(STANDING / 'prepare.py'))
M, ROOT, CODEC, READER = (S[k] for k in ('M', 'ROOT', 'CODEC', 'READER'))
GEOMETRY = HERE / 'source-geometry.json'
EYE_CENTERS = {
    2004: ((24, 25), (33, 24)),
    2005: ((23, 26), (33, 24)),
    2011: ((23, 26), (33, 25)),
}


def capture():
    package, index, paths = S['indexed'](S['DATA'])
    geometry = {item['elementId']: item for item in M['load'](STANDING / 'source-geometry.json')['items']}
    standing = {item['elementId']: item for item in M['load'](STANDING / 'manifest.json')['items']}
    items = []
    for scene in EYE_CENTERS:
        parent = geometry[scene]
        trigger_path = parent['pendingState']['nativePath']
        stand, _ = READER.unpack_resource(package, paths[S['normalized'](parent['nativePath'])])
        trigger, compressed = READER.unpack_resource(package, paths[S['normalized'](trigger_path)])
        sm, _ = CODEC['inspect_native'](stand, metadata_only=True)
        tm, _ = CODEC['inspect_native'](trigger, metadata_only=True)
        if (len(tm['frames']) != 2 or tm['directions'] != 1 or tm['trailingByteLength']
                or any(frame['empty'] or frame['pixelMode'] != 3 for frame in tm['frames'])):
            raise ValueError(f'The snow eye flash native sequence differs for {scene}')
        first = CODEC['decode_native_frame'](stand, sm['frames'][0])
        before, after = (CODEC['decode_native_frame'](trigger, pos) for pos in tm['frames'])
        if (first.size != (44, 65) or first.tobytes() != before.tobytes() or before.size != after.size
                or before.getchannel('A').tobytes() != after.getchannel('A').tobytes()):
            raise ValueError('Native trigger must hold the stock stand silhouette and first raster')
        changed = [(i % first.width, i // first.width) for i, (a, b) in enumerate(
            zip(before.get_flattened_data(), after.get_flattened_data(), strict=True)) if a != b and a[3] > 0]
        if len(changed) != 20 or not all(23 <= x <= 32 and 21 <= y <= 24 for x, y in changed):
            raise ValueError('The source flash is not confined to twenty eye pixels')
        cursor, headers = 0, []
        for slot in tm['frames']:
            if slot['frameOffset'] != [0, 0]:
                raise ValueError('Unexpected snow flash motion offsets')
            end = slot['pixelDataOffset']
            headers.append({'offset': cursor, 'hex': trigger[cursor:end].hex()})
            cursor = end + slot['pixelByteLength']
        if cursor != len(trigger) or M['hash_bytes'](trigger) != parent['pendingState']['sourceSha256']:
            raise ValueError('The captured trigger bytes changed')
        owned = standing[scene]['frames'][0]
        items.append({'elementId': scene, 'nativePath': trigger_path, 'sourceSha256': M['hash_bytes'](trigger),
                      'compressedSourceSha256': compressed, 'sourceLength': len(trigger), 'headers': headers,
                      'changeCount': len(changed), 'changedArea': [23, 21, 33, 25],
                      'sourceAlpha': M['coverage'](before.getchannel('A')),
                      'ownedStandingFrame': {key: owned[key] for key in ('file', 'sha256')}})
    return {'schemaVersion': 1, 'sourceIndexSha256': M['hash_bytes'](index), 'items': items}


def flash(image, scene):
    output = image.copy()
    for cx, cy in EYE_CENTERS[scene]:
        candidates = []
        for y in range(cy - 2, cy + 3):
            for x in range(cx - 2, cx + 3):
                red, green, blue, alpha = image.getpixel((x, y))
                if alpha == 255 and max(red, green, blue) < 145:
                    distance = (x - cx) ** 2 + (y - cy) ** 2
                    candidates.append((distance, max(red, green, blue), x, y))
        if len(candidates) < 8:
            raise ValueError(f'Original portrait lacks a complete painted iris at {scene}/{cx}')
        for _, _, x, y in sorted(candidates)[:10]:
            high = y <= cy and x <= cx
            output.putpixel((x, y), (240, 255, 255, 255) if high else (153, 222, 230, 255))
    return output


def export(source, check):
    board = Image.new('RGBA', (550, 225), '#292f38')
    labels = ImageDraw.Draw(board)
    items, stats = [], []
    for row_id, row in enumerate(source['items']):
        scene = row['elementId']
        with Image.open(M['checked'](row['ownedStandingFrame'])) as image:
            if image.mode != 'RGBA' or image.size != (44, 65):
                raise ValueError('Expected decoded original stand art in the fixed native window')
            owned = image.copy()
        source_template = bytearray(row['sourceLength'])
        for header in row['headers']:
            start, raw = header['offset'], bytes.fromhex(header['hex'])
            source_template[start:start + len(raw)] = raw
        payload, _, decoded = CODEC['replace_frames'](bytes(source_template), {0: owned, 1: flash(owned, scene)})
        first, second = (picture for _, picture in decoded)
        if first.tobytes() != owned.tobytes() or first.getchannel('A').tobytes() != second.getchannel('A').tobytes():
            raise ValueError(f'Trigger no longer keeps the registered standing sprite for {scene}')
        coverage = M['coverage'](first.getchannel('A'))
        if any(a['box'] != b['box'] or abs(b['pixels'] / a['pixels'] - 1) > 0.12
               for a, b in zip(row['sourceAlpha'], coverage, strict=True)):
            raise ValueError(f'Original iris flash loses the native footprint for {scene}')
        changed = sum(a != b for a, b in zip(first.get_flattened_data(), second.get_flattened_data(), strict=True))
        if not 16 <= changed <= row['changeCount']:
            raise ValueError(f'Original eye flash changes an unexpected area for {scene}: {changed} pixels')
        labels.text((8, 6 + row_id * 74), str(scene), fill='#ffe5ad')
        output = HERE / str(scene)
        dimg = M['persist'](output / Path(row['nativePath']).name, payload, check)
        png = []
        for slot, picture in decoded:
            i = slot['index']
            png.append({'index': i, **M['persist_png'](output / f'native-{i:02}.png', picture, check)})
            x = 60 + 75 * i
            y = 5 + 74 * row_id
            board.alpha_composite(picture, (x, y))
            eyes = picture.crop((19, 19, 38, 31)).resize((95, 60), Image.Resampling.NEAREST)
            board.alpha_composite(eyes, (250 + 100 * i, y))
        items.append({'elementId': scene, 'nativePath': row['nativePath'], 'sourceSha256': row['sourceSha256'],
                      **dimg, 'frames': png})
        stats.append({'elementId': scene, 'visibleIrisChanges': changed, 'alpha': coverage})
    contact = M['persist_png'](HERE / 'native-contact.png', board.convert('RGB'), check)
    M['persist_json'](HERE / 'render-evidence.json', {'contact': contact, 'items': stats}, check)
    M['persist_json'](HERE / 'manifest.json', {'schemaVersion': 1, 'sourceGeometry': M['evidence'](GEOMETRY),
                      'items': items, 'nativeRuntimeVerified': False, 'userVisualAccepted': False}, check)
    print('Verified three snow figure triggers, six native positions and position-zero standing reuse.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture', action='store_true')
    parser.add_argument('--verify-source', action='store_true')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    if args.capture:
        M['persist_json'](GEOMETRY, capture(), GEOMETRY.exists())
    source = M['load'](GEOMETRY)
    if args.verify_source and capture() != source:
        raise ValueError('Source trigger framing differs from the reference')
    export(source, args.check)
