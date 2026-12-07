"""Prepare original travel backpack artwork for the six verified native wear slots."""

import argparse
from configparser import ConfigParser
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
SHARED = runpy.run_path(str(HERE.parent / 'spring-native-crane-orchid-wings-v1/prepare.py'))
M, CODEC = SHARED['MOTION'], SHARED['CODEC']
ROOT, READER = M['ROOT'], M['READER']
ART = ROOT / 'assets/items/back-adornments/travel-backpacks/art.json'
GEOMETRY = HERE / 'source-geometry.json'
ARCHIVE = SHARED['SOURCE'] / 'QQTang-Local-v1.3.4.zip'
PREFIX = SHARED['ARCHIVE_PREFIX']
LAYER_PATH = 'object/player/player_z.ini'
STATES = ('stand', 'walk')
DIRECTIONS = ('up', 'down', 'left', 'right')
SLOTS = {1169: 82, 1329: 94, 1330: 95, 1331: 96, 1553: 107, 3027: 224}
SWAY = {
    1169: (0, 3, 5, 1, -3, -5),
    1329: (0, 1.5, 2.5, 0, -2, -1),
    1330: (0, 2, 3.5, 1, -2, -3),
    1331: (0, 1, 2.5, 0, -1.5, -2.5),
    1553: (0, 1, 2, 0, -1, -2),
    3027: (0, 2, 4, 0, -3, -5),
}
SOURCE_FACING_FLIPS = {1330: (0,), 3027: (0, 3)}
PHASE_LIGHT = (0, 3, 6, -3, -6, -9)


def coverage(image):
    return M['coverage'](image.getchannel('A'))


def draw_order(raw):
    config = ConfigParser(strict=False)
    config.read_string(raw.decode('ascii', errors='replace'))
    order = {state: {d: config.getint(state, f'npack_z_{d}') for d in DIRECTIONS} for state in STATES}
    expected = dict(zip(DIRECTIONS, (95, 0, 85, 85), strict=True))
    if any(keys != expected for keys in order.values()):
        raise ValueError('Travel backpack draw order changed')
    return {'path': LAYER_PATH, 'sha256': M['hash_bytes'](raw), 'actions': order}


def source_contract(raw, ident):
    meta, _ = CODEC['inspect_native'](raw, metadata_only=True)
    if (len(meta['frames']) != 24 or meta['directions'] != 4 or meta['declaredCanvas'] != [100, 100]
            or not meta['strictDeclaredStructureAccepted'] or meta['trailingByteLength']):
        raise ValueError(f'Expected 24 declared positions on a four-direction native backpack at {ident}')
    cursor = 0
    headers, positions, seen, images = [], [], {}, {}
    for frame in meta['frames']:
        i = frame['index']
        if frame['empty'] or frame['pixelMode'] != 3:
            raise ValueError(f'Expected RGB565 + alpha in the native backpack at {ident}/{i}')
        start = frame['pixelDataOffset']
        headers.append({'offset': cursor, 'hex': raw[cursor:start].hex()})
        cursor = start + frame['pixelByteLength']
        image = CODEC['decode_native_frame'](raw, frame)
        images[i] = image
        canonical = seen.setdefault(M['hash_bytes'](image.tobytes()), i)
        positions.append({'index': i, 'canonical': canonical, 'size': list(image.size),
                          'offset': frame['frameOffset'], 'alpha': coverage(image)})
    if cursor != len(raw):
        raise ValueError(f'Unexpected bytes after the last backpack position at {ident}')
    mirrors = []
    for i in range(6):
        pair = [positions[i]['canonical'], positions[i + 12]['canonical']]
        lhs, rhs = (images[key] for key in pair)
        if lhs.transpose(Image.Transpose.FLIP_LEFT_RIGHT).tobytes() != rhs.tobytes():
            raise ValueError(f'Native backpack side mirror changed at {ident}/{i}')
        if pair not in mirrors:
            mirrors.append(pair)
    return {'sourceSha256': M['hash_bytes'](raw), 'sourceLength': len(raw), 'headers': headers,
            'sourceMirroredPairs': mirrors, 'frames': positions}


def capture():
    catalog = M['load'](SHARED['CATALOG'])
    registered = {row['item_id']: row for row in catalog['items']}
    owned = {row['itemId']: row for row in M['load'](ART)['items']}
    if set(SLOTS) != owned.keys():
        raise ValueError('Travel backpack art inventory changed')
    items = []
    with ZipFile(ARCHIVE) as archive:
        member = catalog['sourceMember']
        archived_catalog = archive.read(member)
        if M['hash_bytes'](archived_catalog) != catalog['sourceMemberSha256']:
            raise ValueError('Fixed native equipment catalog changed')
        layer = draw_order(archive.read(PREFIX + LAYER_PATH))
        for ident, resource in SLOTS.items():
            original = registered[ident]
            paths = [f'object/npack/npack{resource}_{state}.img' for state in STATES]
            if (original['category'] != 'npack' or original['resource_id'] != resource
                    or not set(paths) <= set(original['installed_files'])):
                raise ValueError(f'Native backpack item registration changed at {ident}')
            stand, walk = (archive.read(PREFIX + path) for path in paths)
            if stand != walk:
                raise ValueError(f'The original backpack no longer shares stand and walk at {ident}')
            art = owned[ident]
            own_art = {'file': art['file'], 'sha256': art['sha256']}
            provenance = M['evidence'](M['checked'](own_art).with_suffix('.png.provenance.json'))
            items.append({'itemId': ident, 'resourceId': resource, 'label': art['projectDisplayName'],
                          'nativePaths': paths, 'originalArtwork': own_art, 'originalProvenance': provenance,
                          **source_contract(stand, ident)})
    return {'schemaVersion': 1, 'items': items, 'nativeBackpackDrawOrder': layer,
            'nativeItemRegistration': {'archiveMember': member, 'sha256': catalog['sourceMemberSha256']}}


def trim(picture):
    matte = picture.getchannel('A')
    cropped = matte.point(lambda opacity: 255 if opacity >= 24 else 0).getbbox()
    if cropped is None:
        raise ValueError('Found empty backpack artwork')
    result = picture.crop(cropped)
    result.putalpha(matte.crop(cropped).point(lambda opacity: opacity if opacity >= 18 else 0))
    return result


def light(picture, phase, direction):
    # Slight light changes follow the swing across the lacquer, textile and gold trim.
    band = PHASE_LIGHT[phase]
    ambient = -8 if direction == 3 else (3 if direction == 1 else 0)
    amount = (band + ambient, round(band * .6) + ambient, round(band * .4) + ambient)
    color = [channel.point(lambda value: min(255, max(0, value + delta)))
             for channel, delta in zip(picture.split()[:3], amount, strict=True)]
    return Image.merge('RGBA', (*color, picture.getchannel('A')))


def pose_for(master, ident, slot):
    direction, phase = divmod(slot['index'], 6)
    flipped = direction in SOURCE_FACING_FLIPS.get(ident, ())
    profile = master.transpose(Image.Transpose.FLIP_LEFT_RIGHT) if flipped else master
    angle = SWAY[ident][phase] * (-1 if flipped else 1)
    for tilt in dict.fromkeys((angle, angle / 2, 0)):
        posed = trim(profile.rotate(tilt, expand=True, resample=Image.Resampling.BICUBIC)) if tilt else profile
        try:
            fitted, detail = SHARED['fit'](posed, slot, 1)
        except ValueError as error:
            fitting_error = error
            continue
        return light(fitted, phase, direction), {'artAngleDegrees': tilt, 'artFacingFlipped': flipped, **detail}
    raise ValueError(f'Cannot fit the original backpack artwork at {ident}/{slot["index"]}') from fitting_error


def alpha_difference(original, actual):
    if not all(row['box'] for row in actual):
        raise ValueError('Encoded backpack position has an empty matte')
    edge = max(abs(a - b) for before, after in zip(original, actual, strict=True)
               for a, b in zip(before['box'], after['box'], strict=True))
    area = max(abs(after['pixels'] / before['pixels'] - 1) for before, after in zip(original, actual, strict=True))
    return edge, area


def render_backpack(entry, check):
    ident = entry['itemId']
    M['checked'](entry['originalProvenance'])
    with Image.open(M['checked'](entry['originalArtwork'])) as source:
        master = trim(source.convert('RGBA'))
    mirrors = {right: left for left, right in entry['sourceMirroredPairs']}
    artwork, edits = {}, {}
    for frame in entry['frames']:
        i = frame['index']
        if i != frame['canonical']:
            continue
        if i in mirrors:
            base = mirrors[i]
            artwork[i] = artwork[base].transpose(Image.Transpose.FLIP_LEFT_RIGHT)
            edits[i] = {**edits[base], 'mirroredFrom': base}
        else:
            artwork[i], edits[i] = pose_for(master, ident, frame)

    structure = bytearray(entry['sourceLength'])
    for header in entry['headers']:
        offset = header['offset']
        data = bytes.fromhex(header['hex'])
        structure[offset:offset + len(data)] = data
    output, _, encoded = CODEC['replace_frames'](
        bytes(structure), {frame['index']: artwork[frame['canonical']] for frame in entry['frames']})
    for header in entry['headers']:
        offset, data = header['offset'], bytes.fromhex(header['hex'])
        if output[offset:offset + len(data)] != data:
            raise ValueError(f'Non-pixel backpack structure changed at {ident}')

    folder = HERE / str(ident)
    readback, aliases, positions, metrics = {}, {}, [], []
    board = Image.new('RGBA', (648, 432), '#283936')
    labels = ImageDraw.Draw(board)
    for slot, image in encoded:
        i = slot['index']
        before = entry['frames'][i]
        canon = aliases.setdefault(M['hash_bytes'](image.tobytes()), i)
        if canon != before['canonical'] or slot['frameOffset'] != before['offset'] or list(image.size) != before['size']:
            raise ValueError(f'Backpack motion alias or native position changed at {ident}/{i}: found alias {canon}')
        alpha = coverage(image)
        edges, area = alpha_difference(before['alpha'], alpha)
        if edges > 1 or area > .12:
            raise ValueError(f'Backpack alpha fit changed at {ident}/{i}: edge {edges}, area {area:.6f}')
        readback[i] = image
        positions.append({'index': i, **M['persist_png'](folder / f'frame-{i:02}.png', image, check)})
        metrics.append({'index': i, 'alpha': alpha, 'maximumAlphaBoundError': edges,
                        'maximumAlphaCoverageDifference': area, **edits[canon]})
        x, y = (i % 6) * 108, (i // 6) * 108
        ox, oy = before['offset']
        board.alpha_composite(image, (x + 4 + ox, y + 4 + oy))
        labels.text((x + 6, y + 4), str(i), fill='#f0dcb7')
    for side, reflect in entry['sourceMirroredPairs']:
        if readback[side].transpose(Image.Transpose.FLIP_LEFT_RIGHT).tobytes() != readback[reflect].tobytes():
            raise ValueError(f'Encoded backpack side mirror changed at {ident}/{side}/{reflect}')
    binary = M['persist'](folder / f'npack{entry["resourceId"]}.img', output, check)
    contact = M['persist_png'](folder / 'native-contact.png', board, check)
    paths = [{'nativePath': path, 'sourceSha256': entry['sourceSha256'], **binary, 'frames': positions}
             for path in entry['nativePaths']]
    return paths, {'itemId': ident, 'frames': metrics, 'actorCanvasContact': contact}, readback


def deliver(spec, check):
    resources, evidence = [], []
    board = Image.new('RGBA', (720, 150 * len(spec['items'])), '#253532')
    labels = ImageDraw.Draw(board)
    for row, entry in enumerate(spec['items']):
        paths, proof, frames = render_backpack(entry, check)
        resources.extend(paths)
        evidence.append(proof)
        y = row * 150
        labels.text((10, y + 8), str(entry['itemId']), fill='#f0dcb7')
        for direction in range(4):
            frame = frames[direction * 6]
            preview = frame.resize((frame.width * 2, frame.height * 2), Image.Resampling.NEAREST)
            board.alpha_composite(preview, (140 + 150 * direction - preview.width // 2, y + 26))
    contact = M['persist_png'](HERE / 'native-contact.png', board, check)
    manifest = {'schemaVersion': 1, 'sourceGeometry': M['evidence'](GEOMETRY), 'items': resources,
                'nativeRuntimeVerified': False, 'userVisualAccepted': False}
    M['persist_json'](HERE / 'manifest.json', manifest, check)
    M['persist_json'](HERE / 'render-evidence.json', {'schemaVersion': 1, 'contact': contact, 'items': evidence}, check)
    print(f'Verified {len(resources)} backpack paths and {len(resources) * 24} decoded positions.')
    return manifest


def verify_live(spec, manifest, client):
    if draw_order((client / LAYER_PATH).read_bytes()) != spec['nativeBackpackDrawOrder']:
        raise ValueError('Client travel backpack draw-order evidence changed')
    package_size = (client / 'data/object.pkg').stat().st_size
    index = (client / 'data/object.idx').read_bytes()
    packed = {row['path'].replace('\\', '/').lower() for row in READER.parse_index(index, package_size)['entries']}
    for candidate in manifest['items']:
        name = candidate['nativePath']
        digest = M['hash_bytes']((client / name).read_bytes())
        if name in packed or digest not in (candidate['sourceSha256'], candidate['sha256']):
            raise ValueError(f'Unexpected active backpack resource: {name}')
    print(f'Verified draw order, loose files and package shadowing for {len(manifest["items"])} registered paths.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture', action='store_true')
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--verify-source', action='store_true')
    parser.add_argument('--verify-client', type=Path)
    args = parser.parse_args()
    if args.capture:
        M['persist_json'](GEOMETRY, capture(), args.check)
    spec = M['load'](GEOMETRY)
    if args.verify_source and capture() != spec:
        raise ValueError('Fixed backpack source contract changed')
    result = deliver(spec, args.check)
    if args.verify_client:
        verify_live(spec, result, args.verify_client)
