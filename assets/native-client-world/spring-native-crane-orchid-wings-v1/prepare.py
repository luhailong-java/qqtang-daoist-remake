"""Rebuild the original crane and orchid wings on the exact native equipment positions."""

import argparse
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageFilter


HERE = Path(__file__).resolve().parent
MOTION = runpy.run_path(str(HERE.parents[1] / 'maps/spring-native-production-motion-v1/prepare.py'))
ROOT, SOURCE, CODEC = (MOTION[key] for key in ('ROOT', 'SOURCE', 'CODEC'))
CATALOG = ROOT / 'references/qqtang-item-data/catalog.json'
GEOMETRY = HERE / 'source-geometry.json'
ARCHIVE_PREFIX = 'QQTang-Local/runtime/client-patched/'
WINGS = {'crane': (27, 3), 'butterfly': (25, 1)}
POSES = {
    'crane': {0: (0, False, 1), 1: (1, False, 1), 2: (2, False, 1),
              4: (3, False, 1), 5: (4, False, 1), 6: (5, False, 1),
              8: (0, True, 1), 9: (1, True, 1), 10: (2, True, 1)},
    'butterfly': {0: (0, False, 1), 1: (1, False, 1), 2: (2, False, 1),
                  6: (3, False, 1), 7: (4, False, 1), 8: (5, False, 1),
                  12: (0, True, 1), 13: (1, True, 1), 14: (2, True, 1),
                  18: (3, False, 0.92), 19: (4, False, 0.92), 20: (5, False, 0.92), 23: (4, False, 0.86)},
}


def capture(names):
    catalog = MOTION['load'](CATALOG)['items']
    result = []
    with ZipFile(SOURCE / 'QQTang-Local-v1.3.4.zip') as archive:
        for name in names:
            item_id, ident = WINGS[name]
            paths = [f'object/fpack/fpack{ident}_{state}.img' for state in ('stand', 'walk')]
            row, = [entry for entry in catalog if entry['item_id'] == item_id]
            if (row['category'], row['resource_id']) != ('fpack', ident) or not set(paths) <= set(row['installed_files']):
                raise ValueError(f'{name} world equipment catalog binding changed')
            raw, walk = (archive.read(ARCHIVE_PREFIX + path) for path in paths)
            if raw != walk:
                raise ValueError(f'{name} cannot share stand and walk rasters')
            meta, _ = CODEC['inspect_native'](raw, metadata_only=True)
            if not meta['strictDeclaredStructureAccepted'] or meta['directions'] != 4 or meta['trailingByteLength']:
                raise ValueError(f'{name} is not a supported strict native sequence')
            headers, frames, rasters, seen = [], [], {}, {}
            cursor = 0
            for frame in meta['frames']:
                if frame['empty'] or frame['pixelMode'] != 3:
                    raise ValueError(f'{name} has an unsupported source frame')
                start = frame['pixelDataOffset']
                headers.append({'offset': cursor, 'hex': raw[cursor:start].hex()})
                cursor = start + frame['pixelByteLength']
                decoded = CODEC['decode_native_frame'](raw, frame)
                i = frame['index']
                rasters[i] = decoded
                group = seen.setdefault(MOTION['hash_bytes'](decoded.tobytes()), i)
                frames.append({'index': i, 'canonical': group, 'offset': frame['frameOffset'],
                               'size': list(decoded.size), 'alpha': MOTION['coverage'](decoded.getchannel('A'))})
            plan = POSES[name]
            if set(plan) != set(seen.values()):
                raise ValueError(f'{name} retained native raster classes changed')
            side_pairs = [[j, i] for i, (cell, flip, light) in plan.items() if flip
                          for j, p in plan.items() if p == (cell, False, light)]
            for j, i in side_pairs:
                if rasters[j].transpose(Image.Transpose.FLIP_LEFT_RIGHT).tobytes() != rasters[i].tobytes():
                    raise ValueError(f'{name} source side positions are no longer exact mirror pairs')
            if cursor != len(raw):
                raise ValueError('Unsupported bytes after authored frames')
            wing = {'name': name, 'itemId': item_id, 'resourceId': ident, 'nativePaths': paths,
                    'sourceSha256': MOTION['hash_bytes'](raw), 'sourceLength': len(raw), 'headers': headers,
                    'actorCanvas': meta['declaredCanvas'], 'positionsPerDirection': len(frames) // 4,
                    'generation': MOTION['evidence'](HERE / f'{name}-master.png.generation.json'),
                    'sourceMirroredPairs': side_pairs, 'frames': frames}
            if name == 'crane':
                wing['foldedGeneration'] = MOTION['evidence'](HERE / 'crane-open-master.png.generation.json')
            result.append(wing)
    return {'schemaVersion': 1, 'items': result}


def petals(atlas, index, name):
    col, row = index % 3, index // 3
    left, right = col * 512, (col + 1) * 512
    if name == 'crane' and row:
        left, right = (0, 530, 1024, 1536)[col:col + 2]
    return trim(atlas.crop((left, row * 512, right, (row + 1) * 512)), name, index)


def trim(sprite, name, index):
    mask = sprite.getchannel('A')
    crop = mask.point(lambda value: 255 if value >= 24 else 0).getbbox()
    if not crop or crop[0] <= 3 or crop[1] <= 3 or crop[2] >= sprite.width - 3 or crop[3] >= sprite.height - 3:
        raise ValueError(f'{name} panel {index} is clipped or touches another pose')
    cropped = sprite.crop(crop)
    cropped.putalpha(cropped.getchannel('A').point(lambda value: value if value >= 18 else 0))
    return cropped


def fit(pose, frame, shade):
    width, height = frame['size']
    high = pose.convert('RGBa').resize((width * 4, height * 4), Image.Resampling.LANCZOS).convert('RGBA')
    original_alpha = high.getchannel('A')
    best = None
    for radius in (0, -1, 1, -2, 2, -3, 3, -4, 4):
        filter_ = ImageFilter.MinFilter if radius < 0 else ImageFilter.MaxFilter
        alpha = original_alpha if radius == 0 else original_alpha.filter(filter_(2 * abs(radius) + 1))
        # Extend existing colored edges by at most one native pixel when the paint is too thin.
        picture = high.copy()
        if radius > 0:
            strength = original_alpha.point(lambda value: 255 if value >= 16 else 0)
            extended = high.convert('RGB').filter(ImageFilter.MaxFilter(2 * radius + 1))
            picture = Image.composite(high.convert('RGB'), extended, strength).convert('RGBA')
        if shade != 1:
            picture = picture.convert('RGB').point(lambda value: round(value * shade)).convert('RGBA')
        picture.putalpha(alpha)
        raster = picture.convert('RGBa').resize((width, height), Image.Resampling.LANCZOS).convert('RGBA')
        for floor in (0, 24, 32, 40):
            native = raster.copy()
            final_alpha = raster.getchannel('A').point(lambda value: value if value >= floor else 0)
            native.putalpha(final_alpha)
            matte = MOTION['coverage'](final_alpha.point(MOTION['ALPHA_LUT']))
            if not all(row['box'] for row in matte):
                continue
            bound = max(abs(a-b) for old, new in zip(frame['alpha'], matte, strict=True)
                        for a, b in zip(old['box'], new['box'], strict=True))
            area = max(abs(new['pixels']/old['pixels']-1) for old, new in zip(frame['alpha'], matte, strict=True))
            score = (bound > 1, area > 0.12, abs(radius), floor, bound, area)
            if best is None or score < best[0]:
                best = score, native, {'rimAdjustmentQuarterPixels': radius, 'matteFloor': floor}
    if not best or best[0][0] or best[0][1]:
        raise ValueError(f'Pose {frame["index"]} outside native transparency limits: {best[0] if best else None}')
    return best[1], best[2]


def generated_master(record):
    receipt = MOTION['load'](MOTION['checked'](record))
    master = MOTION['checked'](receipt['output'])
    MOTION['checked'](receipt['request'])
    for reference in receipt['references']:
        MOTION['checked'](reference)
    return master


def build(entry, check):
    name = entry['name']
    master = generated_master(entry['generation'])
    with Image.open(master) as atlas:
        if atlas.mode != 'RGBA' or atlas.size != (1536, 1024):
            raise ValueError(f'Unexpected original atlas layout for {name}')
        art = [petals(atlas, i, name) for i in range(6)]
    if name == 'crane':
        with Image.open(generated_master(entry['foldedGeneration'])) as atlas:
            art[0] = trim(atlas.crop((0, 0, 680, 1024)), name, 0)
            art[5] = trim(atlas.crop((680, 0, 1536, 1024)), name, 5)
    blank = bytearray(entry['sourceLength'])
    for header in entry['headers']:
        content = bytes.fromhex(header['hex'])
        start = header['offset']
        blank[start:start + len(content)] = content
    artwork, edits, pictures = {}, {}, {}
    for frame in entry['frames']:
        base = frame['canonical']
        if base not in artwork:
            cell, flip, shade = POSES[name][base]
            pose = art[cell].transpose(Image.Transpose.FLIP_LEFT_RIGHT) if flip else art[cell]
            artwork[base], matte = fit(pose, frame, shade)
            edits[base] = {'atlasCell': cell, 'mirrored': flip, 'luminance': shade, **matte}
        pictures[frame['index']] = artwork[base]
    output, _, decoded = CODEC['replace_frames'](bytes(blank), pictures)
    result = MOTION['persist'](HERE / name / f'fpack{entry["resourceId"]}.img', output, check)
    files, previews, metrics, hashes = [], [], [], {}
    for slot, picture in decoded:
        i = slot['index']
        frame = entry['frames'][i]
        original_class = frame['canonical']
        digest = MOTION['hash_bytes'](picture.tobytes())
        if hashes.setdefault(digest, original_class) != original_class or slot['frameOffset'] != frame['offset']:
            raise ValueError(f'{name} encoded geometry or raster classes changed')
        files.append({'index': i, **MOTION['persist_png'](HERE / name / f'frame-{i:02}.png', picture, check)})
        now = MOTION['coverage'](picture.getchannel('A'))
        for old, new in zip(frame['alpha'], now, strict=True):
            if max(abs(a-b) for a,b in zip(old['box'],new['box'],strict=True)) > 1 or abs(new['pixels']/old['pixels']-1) > 0.12:
                raise ValueError(f'{name} encoded alpha differs at {i}')
        previews.append(picture)
        metrics.append({'index': i, 'nativeAlpha': now, **edits[original_class]})
    for left, right in entry['sourceMirroredPairs']:
        reflected = previews[left].transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        if reflected.tobytes() != previews[right].tobytes():
            raise ValueError(f'{name} stored side-wing rasters no longer reflect exactly')
    paths = [{'nativePath': path, 'sourceSha256':entry['sourceSha256'], **result, 'frames': files}
             for path in entry['nativePaths']]
    return paths, previews, metrics


def render(geometry, check):
    resources, evidence = [], []
    for entry in geometry['items']:
        paths, pictures, metrics = build(entry, check)
        resources.extend(paths)
        columns = entry['positionsPerDirection']
        contact = Image.new('RGB', (108 * columns, 4 * 108), '#26433d')
        labels = ImageDraw.Draw(contact)
        for i, picture in enumerate(pictures):
            ox, oy = (i % columns) * 108, (i // columns) * 108
            x, y = entry['frames'][i]['offset']
            contact.paste(picture, (ox + 4 + x, oy + 4 + y), picture)
            labels.text((ox + 5, oy + 3), str(i), fill='#f5ecd2')
        sheet = MOTION['persist_png'](HERE / entry['name'] / 'native-contact.png', contact, check)
        evidence.append({'name': entry['name'], 'frames': metrics, 'actorCanvasContact': sheet})
    MOTION['persist_json'](HERE / 'manifest.json', {'schemaVersion': 1, 'sourceGeometry': MOTION['evidence'](GEOMETRY),
                           'items': resources, 'nativeRuntimeVerified': False, 'userVisualAccepted': False}, check)
    MOTION['persist_json'](HERE / 'render-evidence.json', {'items': evidence}, check)
    print(f'Verified {len(resources)} original wearable wing sequences and {sum(len(row["frames"]) for row in resources)} native positions.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture', nargs='+', choices=tuple(WINGS))
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--verify-source', action='store_true')
    args = parser.parse_args()
    if args.capture:
        MOTION['persist_json'](GEOMETRY, capture(args.capture), args.check)
    geometry = MOTION['load'](GEOMETRY)
    if args.verify_source and capture([row['name'] for row in geometry['items']]) != geometry:
        raise ValueError('Native wing source contracts changed')
    render(geometry, args.check)
