"""Rebuild the original court coat and sun talisman mail in native garment slots."""

import argparse
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageFilter


HERE = Path(__file__).resolve().parent
WING = runpy.run_path(str(HERE.parent / 'spring-native-crane-orchid-wings-v1/prepare.py'))
M, SOURCE, CODEC = (WING[key] for key in ('MOTION', 'SOURCE', 'CODEC'))
GEOMETRY = HERE / 'source-geometry.json'
PIECES = {
    'coat': (1194, 35),
    'gold': (1453, 62),
}
PHASES = ((0, 0), (0, .045), (1, 0), (1, -.045), (2, 0), (2, .045))


def capture():
    catalog = {row['item_id']: row for row in M['load'](WING['CATALOG'])['items']}
    items = []
    with ZipFile(SOURCE / 'QQTang-Local-v1.3.4.zip') as archive:
        for name, (item_id, resource_id) in PIECES.items():
            paths = [f'object/cladorn/cladorn{resource_id}_{state}.img' for state in ('stand', 'walk')]
            item = catalog[item_id]
            if (item['category'], item['resource_id']) != ('cladorn', resource_id) or not set(paths) <= set(item['installed_files']):
                raise ValueError(f'Original equipped garment registration changed: {name}')
            standing, walking = (archive.read(WING['ARCHIVE_PREFIX'] + path) for path in paths)
            if standing != walking:
                raise ValueError(f'{name} no longer shares its original stand and walk frames')
            container, _ = CODEC['inspect_native'](standing, metadata_only=True)
            if (not container['strictDeclaredStructureAccepted'] or container['directions'] != 4
                    or container['trailingByteLength'] or len(container['frames']) != 24):
                raise ValueError(f'{name} native garment container changed')
            seen, raster, frames, headers = {}, {}, [], []
            cursor = 0
            for i, frame in enumerate(container['frames']):
                if frame['empty'] or frame['pixelMode'] != 3 or frame['index'] != i:
                    raise ValueError(f'{name} original frame is empty, reordered or unsupported')
                start = frame['pixelDataOffset']
                headers.append({'offset': cursor, 'hex': standing[cursor:start].hex()})
                cursor = start + frame['pixelByteLength']
                decoded = CODEC['decode_native_frame'](standing, frame)
                original = seen.setdefault(M['hash_bytes'](decoded.tobytes()), i)
                raster[i] = decoded
                frames.append({'index': i, 'canonical': original, 'offset': frame['frameOffset'],
                               'size': list(decoded.size), 'alpha': M['coverage'](decoded.getchannel('A'))})
            mirrors = []
            for i in range(6):
                left, right = frames[i]['canonical'], frames[i + 12]['canonical']
                if raster[left].transpose(Image.Transpose.FLIP_LEFT_RIGHT).tobytes() != raster[right].tobytes():
                    raise ValueError(f'{name} original side-facing frame has no exact counterpart at {i}')
                if [left, right] not in mirrors:
                    mirrors.append([left, right])
            if cursor != len(standing) or any(f['canonical'] != frames[i - 12]['canonical'] for i, f in enumerate(frames) if i >= 18):
                raise ValueError(f'{name} original forward/back repeated cycle has changed')
            items.append({'name': name, 'itemId': item_id, 'resourceId': resource_id, 'nativePaths': paths,
                          'sourceSha256': M['hash_bytes'](standing), 'sourceLength': len(standing),
                          'actorCanvas': container['declaredCanvas'], 'positionsPerDirection': 6, 'headers': headers,
                          'frames': frames, 'sourceMirroredPairs': mirrors,
                          'generation': M['evidence'](HERE / f'{name}-master.png.generation.json')})
    return {'schemaVersion': 1, 'items': items}


def source_poses(entry):
    with Image.open(WING['generated_master'](entry['generation'])) as atlas:
        if atlas.mode != 'RGBA' or atlas.size != (1536, 1024):
            raise ValueError(f'{entry["name"]} expected a transparent 3×2 master')
        cuts = (0, 512, 1024, 1536)
        pictures = []
        for row in range(2):
            for col in range(3):
                x, x2 = cuts[col:col + 2]
                sprite = atlas.crop((x, row * 512, x2, (row + 1) * 512))
                picture = WING['trim'](sprite, entry['name'], row * 3 + col)
                if not row and entry['name'] == 'coat':
                    picture = picture.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
                pictures.append(picture)
        return pictures


def articulate(pose, lean):
    if not lean:
        return pose
    margin = 20
    backed = Image.new('RGBA', (pose.width + margin * 2, pose.height + margin * 2))
    backed.paste(pose, (margin, margin))
    # Keep the torso's middle fixed while the attached shoulders and waist swing gently.
    swing = backed.convert('RGBa').transform(backed.size, Image.Transform.AFFINE,
            (1, lean, -lean * backed.height / 2, 0, 1, 0), resample=Image.Resampling.BICUBIC).convert('RGBA')
    return WING['trim'](swing, 'articulation', 0)


def tapered_coat(art):
    # Taper the lower garment while retaining the authored front shoulder silhouette.
    width, height = art.size
    own = art.convert('RGBa')
    fitted = Image.new('RGBa', own.size)
    for y in range(height):
        progress = max(0, min(1, (y / (height - 1) - .19) / .51))
        new_width = round(width * (1 - .36 * progress))
        row = own.crop((0, y, width, y + 1)).resize((new_width, 1), Image.Resampling.LANCZOS)
        fitted.paste(row, ((width - new_width) // 2, y))
    return fitted.convert('RGBA')


def geometry_score(frame, alpha):
    measurements = M['coverage'](alpha)
    if any(not item['box'] for item in measurements):
        return 100, 100
    bounds = max(abs(a - b) for old, new in zip(frame['alpha'], measurements, strict=True)
                 for a, b in zip(old['box'], new['box'], strict=True))
    area = max(abs(new['pixels'] / old['pixels'] - 1) for old, new in zip(frame['alpha'], measurements, strict=True))
    return bounds, area


def gold_registered(art, frame):
    width, height = frame['size']
    hi = (width * 4, height * 4)
    x, y, x2, y2 = frame['alpha'][1]['box']
    best = None
    for inset in (0, 2, 3, 4, 5, 6):
        # The plate is kept within the high-alpha window; its own emitted light fills the outer rim.
        ws, hs = (x2 - x) * 4 - inset * 2, (y2 - y) * 4 - inset * 2
        reduced = art.convert('RGBa').resize((ws, hs), Image.Resampling.LANCZOS).convert('RGBA')
        core = Image.new('RGBA', hi)
        core.paste(reduced, (x * 4 + inset, y * 4 + inset))
        base = core.getchannel('A')
        for radius in (8, 10, 12, 14, 16):
            spread = base.filter(ImageFilter.MaxFilter(radius * 2 + 1)).filter(ImageFilter.GaussianBlur(2.6))
            for brightness in (18, 21, 24, 27, 30, 35, 40):
                glow = Image.new('RGBA', hi, (230, 159, 48, 0))
                glow.putalpha(spread.point(lambda value: round(value * brightness / 255)))
                glow.alpha_composite(core)
                final = glow.convert('RGBa').resize((width, height), Image.Resampling.LANCZOS).convert('RGBA')
                bounds, area = geometry_score(frame, final.getchannel('A').point(M['ALPHA_LUT']))
                score = (bounds > 1, area > .12, brightness, bounds, area, radius, inset)
                if best is None or score < best[0]:
                    best = score, final, {'plateInsetQuarterPixels': inset, 'glowReachQuarterPixels': radius,
                                          'glowStrength': brightness}
    if best[0][0] or best[0][1]:
        raise ValueError(f'Gold mail did not fit native transparency frame {frame["index"]}: {best[0]}')
    return best[1:]


def encode(entry, check):
    blank = bytearray(entry['sourceLength'])
    for row in entry['headers']:
        header = bytes.fromhex(row['hex'])
        at = row['offset']
        blank[at:at + len(header)] = header
    art = source_poses(entry)
    targets = entry['frames']
    mates = {b: a for a, b in entry['sourceMirroredPairs']}
    assets, adjustments = {}, {}
    for row in targets:
        i = row['canonical']
        if i in assets:
            continue
        if i in mates:
            origin = mates[i]
            assets[i] = assets[origin].transpose(Image.Transpose.FLIP_LEFT_RIGHT)
            adjustments[i] = {'mirroredFrom': origin}
            continue
        page = int(i >= 6)
        pose, angle = PHASES[i % 6]
        cell = page * 3 + pose
        master = articulate(art[cell], angle)
        if entry['name'] == 'gold':
            assets[i], matte = gold_registered(master, row)
        else:
            if page:
                master = tapered_coat(master)
            assets[i], matte = WING['fit'](master, row, 1)
        adjustments[i] = {'atlasCell': cell, 'swing': angle, **matte}
    raw, _, images = CODEC['replace_frames'](bytes(blank), {i: assets[row['canonical']] for i, row in enumerate(targets)})
    if len(raw) != len(blank):
        raise ValueError('Native encoded length changed')
    for row in entry['headers']:
        header = bytes.fromhex(row['hex'])
        at = row['offset']
        if raw[at:at + len(header)] != header:
            raise ValueError('Original garment frame header changed')
    out = HERE / entry['name']
    resource = M['persist'](out / f'cladorn{entry["resourceId"]}.img', raw, check)
    seen, raster, files, evidence = {}, {}, [], []
    preview = Image.new('RGB', (648, 432), '#293d37')
    labels = ImageDraw.Draw(preview)
    for slot, picture in images:
        i = slot['index']
        row = targets[i]
        native_hash = M['hash_bytes'](picture.tobytes())
        canonical = seen.setdefault(native_hash, i)
        bounds, area = geometry_score(row, picture.getchannel('A'))
        if (canonical != row['canonical'] or slot['frameOffset'] != row['offset']
                or list(picture.size) != row['size'] or bounds > 1 or area > .12):
            raise ValueError(f'{entry["name"]} encoded registration or repeated pose failed at {i}')
        x, y = (i % 6) * 108, (i // 6) * 108
        dx, dy = row['offset']
        preview.paste(picture, (x + 4 + dx, y + 4 + dy), picture)
        labels.text((x + 5, y + 3), str(i), fill='#f7e9c8')
        raster[i] = picture
        files.append({'index': i, **M['persist_png'](out / f'frame-{i:02}.png', picture, check)})
        evidence.append({'index': i, 'canonical': canonical, 'boundsMaximumPixels': bounds,
                         'maximumRelativeAreaDifference': area, **adjustments[canonical]})
    for a, b in entry['sourceMirroredPairs']:
        if raster[a].transpose(Image.Transpose.FLIP_LEFT_RIGHT).tobytes() != raster[b].tobytes():
            raise ValueError(f'{entry["name"]} source side-facing symmetry changed')
    sheet = M['persist_png'](out / 'native-contact.png', preview, check)
    paths = [{'nativePath': path, 'sourceSha256': entry['sourceSha256'], **resource, 'frames': files}
             for path in entry['nativePaths']]
    return paths, {'itemId': entry['itemId'], 'actorCanvasContact': sheet, 'frames': evidence}


def render(geometry, check):
    paths, readback = [], []
    for entry in geometry['items']:
        found, evidence = encode(entry, check)
        paths.extend(found)
        readback.append(evidence)
    result = M['persist_json'](HERE / 'render-evidence.json', {'schemaVersion': 1, 'items': readback}, check)
    M['persist_json'](HERE / 'manifest.json', {'schemaVersion': 1, 'sourceGeometry': M['evidence'](GEOMETRY),
                                            'renderEvidence': result, 'items': paths}, check)
    print(f'Verified {len(paths)} equipped original garment paths with {sum(len(row["frames"]) for row in paths)} native frames.')


def verify_client(client, geometry):
    package = client / 'data/object.pkg'
    packed = {row['path'].replace('\\', '/').lower() for row in CODEC['reader'].parse_index(
              (client / 'data/object.idx').read_bytes(), package.stat().st_size)['entries']}
    for row in geometry['items']:
        authored = HERE / row['name'] / f'cladorn{row["resourceId"]}.img'
        for path in row['nativePaths']:
            if path.lower() in packed or M['hash_bytes']((client / path).read_bytes()) not in (
                    row['sourceSha256'], M['hash_bytes'](authored.read_bytes())):
                raise ValueError(f'Unexpected packed shadow or content: {path}')
    print('Verified actual client garment paths and loose-resource storage.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture', action='store_true')
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--verify-source', action='store_true')
    parser.add_argument('--verify-client', type=Path)
    args = parser.parse_args()
    if args.capture:
        M['persist_json'](GEOMETRY, capture(), args.check)
    geometry = M['load'](GEOMETRY)
    if args.verify_source and geometry != capture():
        raise ValueError('Original equipment evidence changed')
    render(geometry, args.check)
    if args.verify_client:
        verify_client(args.verify_client, geometry)
