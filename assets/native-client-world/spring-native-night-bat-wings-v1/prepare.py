"""Rebuild the original night bat wing in its paired native standing and walking slots."""

import argparse
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
WING = runpy.run_path(str(HERE.parent / 'spring-native-crane-orchid-wings-v1/prepare.py'))
M, SOURCE, CODEC = (WING[key] for key in ('MOTION', 'SOURCE', 'CODEC'))
GEOMETRY = HERE / 'source-geometry.json'
NATIVE_PATHS = ('object/fpack/fpack2_stand.img', 'object/fpack/fpack2_walk.img')
POSES = (0, 1, 2, 4, 5, 6)
MIRRORS = {8: 0, 9: 1, 10: 2}
SEQUENCE = (0, 1, 2, 1, 4, 5, 6, 5, 8, 9, 10, 9, 4, 5, 6, 5)
ATLAS_CROPS = {0: (0, 0, 512, 512), 1: (512, 0, 1024, 512),
               4: (0, 512, 575, 1024), 5: (575, 512, 1024, 1024), 6: (1024, 512, 1536, 1024)}


def capture():
    rows = M['load'](WING['CATALOG'])['items']
    item, = [row for row in rows if row['item_id'] == 26]
    if (item['category'], item['resource_id']) != ('fpack', 2) or not set(NATIVE_PATHS) <= set(item['installed_files']):
        raise ValueError('Original equipment catalog registration changed')
    with ZipFile(SOURCE / 'QQTang-Local-v1.3.4.zip') as archive:
        standing, walking = (archive.read(WING['ARCHIVE_PREFIX'] + name) for name in NATIVE_PATHS)
    if standing != walking:
        raise ValueError('The native stand and walk no longer use byte-identical sprites')
    head, _ = CODEC['inspect_native'](standing, metadata_only=True)
    if (not head['strictDeclaredStructureAccepted'] or head['directions'] != 4 or head['trailingByteLength']
            or len(head['frames']) != len(SEQUENCE)):
        raise ValueError('The native four-direction container changed')
    headers, frames = [], []
    seen, raster = {}, {}
    cursor = 0
    for i, frame in enumerate(head['frames']):
        if frame['empty'] or frame['pixelMode'] != 3 or frame['index'] != i:
            raise ValueError('Native slot is empty, reordered or encoded in an unsupported format')
        start = frame['pixelDataOffset']
        headers.append({'offset': cursor, 'hex': standing[cursor:start].hex()})
        cursor = start + frame['pixelByteLength']
        decoded = CODEC['decode_native_frame'](standing, frame)
        canonical = seen.setdefault(M['hash_bytes'](decoded.tobytes()), i)
        if canonical != SEQUENCE[i]:
            raise ValueError(f'The native repeated pose sequence changed at slot {i}')
        raster[i] = decoded
        frames.append({'index': i, 'canonical': canonical, 'offset': frame['frameOffset'],
                       'size': list(decoded.size), 'alpha': M['coverage'](decoded.getchannel('A'))})
    for opposite, orig in MIRRORS.items():
        if raster[orig].transpose(Image.Transpose.FLIP_LEFT_RIGHT).tobytes() != raster[opposite].tobytes():
            raise ValueError(f'The original mirrored raster contract changed at slot {opposite}')
    if cursor != len(standing):
        raise ValueError('Uncaptured bytes at the end of the native container')
    return {'schemaVersion': 1, 'itemId': 26, 'resourceId': 2, 'nativePaths': list(NATIVE_PATHS),
            'sourceSha256': M['hash_bytes'](standing), 'sourceLength': len(standing), 'headers': headers,
            'actorCanvas': head['declaredCanvas'], 'positionsPerDirection': 4, 'frames': frames,
            'sourceMirroredPairs': [[orig, opposite] for opposite, orig in MIRRORS.items()],
            'atlasGeneration': M['evidence'](HERE / 'wing-atlas.png.generation.json'),
            'foldedGeneration': M['evidence'](HERE / 'folded-wing.png.generation.json')}


def source_poses(geometry):
    with Image.open(WING['generated_master'](geometry['atlasGeneration'])) as atlas:
        if atlas.mode != 'RGBA' or atlas.size != (1536, 1024):
            raise ValueError('Expected the original transparent six-pose sheet')
        poses = {slot: WING['trim'](atlas.crop(crop), 'night-bat', slot) for slot, crop in ATLAS_CROPS.items()}
    with Image.open(WING['generated_master'](geometry['foldedGeneration'])) as narrow:
        if narrow.mode != 'RGBA' or narrow.size != (887, 1774):
            raise ValueError('The edge-on image is not the pinned transparent original')
        poses[2] = WING['trim'](narrow, 'night-bat', 2)
    return poses


def check_geometry(picture, frame):
    now = M['coverage'](picture.getchannel('A'))
    for old, revised in zip(frame['alpha'], now, strict=True):
        bounds = max(abs(a - b) for a, b in zip(old['box'], revised['box'], strict=True))
        if bounds > 1 or abs(revised['pixels'] / old['pixels'] - 1) > .12:
            raise ValueError(f'Encoded transparency exceeds native limits at position {frame["index"]}')
    return now


def render(geometry, check):
    blank = bytearray(geometry['sourceLength'])
    for header in geometry['headers']:
        raw = bytes.fromhex(header['hex'])
        start = header['offset']
        blank[start:start + len(raw)] = raw
    poses = source_poses(geometry)
    frames = geometry['frames']
    art, mattes = {}, {}
    for i in POSES:
        art[i], mattes[i] = WING['fit'](poses[i], frames[i], 1)
    for opposite, orig in MIRRORS.items():
        art[opposite] = art[orig].transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        mattes[opposite] = {**mattes[orig], 'mirroredFrom': orig}
    pictures = {i: art[frame['canonical']] for i, frame in enumerate(frames)}
    native, _, encoded = CODEC['replace_frames'](bytes(blank), pictures)
    if len(native) != len(blank):
        raise ValueError('Native wing output changed length')
    for header in geometry['headers']:
        expected = bytes.fromhex(header['hex'])
        start = header['offset']
        if native[start:start + len(expected)] != expected:
            raise ValueError('Native wing output changed a frame header')
    saved = M['persist'](HERE / 'fpack2.img', native, check)
    files, rendered, revisions = [], {}, []
    seen = {}
    contact = Image.new('RGB', (432, 432), '#263d37')
    labels = ImageDraw.Draw(contact)
    for slot, picture in encoded:
        i = slot['index']
        target = frames[i]
        canonical = target['canonical']
        actual = seen.setdefault(M['hash_bytes'](picture.tobytes()), i)
        if actual != canonical or slot['frameOffset'] != target['offset'] or list(picture.size) != target['size']:
            raise ValueError(f'Encoded repetition, offset or dimensions changed at position {i}')
        revised = check_geometry(picture, target)
        x, y = (i % 4) * 108, (i // 4) * 108
        ox, oy = target['offset']
        contact.paste(picture, (x + 4 + ox, y + 4 + oy), picture)
        labels.text((x + 5, y + 3), str(i), fill='#f3e7cd')
        rendered[i] = picture
        files.append({'index': i, **M['persist_png'](HERE / f'frame-{i:02}.png', picture, check)})
        revisions.append({'index': i, 'canonical': canonical, 'nativeAlpha': revised, **mattes[canonical]})
    for opposite, orig in MIRRORS.items():
        if rendered[orig].transpose(Image.Transpose.FLIP_LEFT_RIGHT).tobytes() != rendered[opposite].tobytes():
            raise ValueError('Original side-facing wings lost exact symmetry in native encoding')
    sheet = M['persist_png'](HERE / 'native-contact.png', contact, check)
    evidence = M['persist_json'](HERE / 'render-evidence.json', {'schemaVersion': 1, 'frames': revisions, 'preview': sheet}, check)
    M['persist_json'](HERE / 'manifest.json', {'schemaVersion': 1, 'sourceGeometry': M['evidence'](GEOMETRY),
                      'renderEvidence': evidence, 'items': [
                          {'nativePath':name, 'sourceSha256':geometry['sourceSha256'], **saved, 'frames':files}
                          for name in geometry['nativePaths']]}, check)
    print('Verified both original night bat wing paths and all 32 native frame positions.')


def verify_client(root, geometry):
    package = root / 'data/object.pkg'
    packed = {item['path'].replace('\\', '/').lower() for item in CODEC['reader'].parse_index(
              (root / 'data/object.idx').read_bytes(), package.stat().st_size)['entries']}
    original = geometry['sourceSha256']
    authored = M['hash_bytes']((HERE / 'fpack2.img').read_bytes())
    for path in geometry['nativePaths']:
        if path.lower() in packed or M['hash_bytes']((root / path).read_bytes()) not in (original, authored):
            raise ValueError(f'Actual unshadowed wearable path differs: {path}')
    print('Verified actual unshadowed loose paths for both stand and walk.')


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
        raise ValueError('Pinned equipment source evidence changed')
    render(geometry, args.check)
    if args.verify_client:
        verify_client(args.verify_client, geometry)
