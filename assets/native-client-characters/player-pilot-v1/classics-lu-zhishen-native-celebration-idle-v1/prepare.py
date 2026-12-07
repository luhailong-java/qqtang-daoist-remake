"""Rebuild role 11's original gestures for the verified full-body cloth actions."""

import argparse
from pathlib import Path
import runpy
import struct
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageFilter


HERE = Path(__file__).resolve().parent
ROLE = runpy.run_path(str(HERE.parent / 'classics-lu-zhishen-native-locomotion-v1/prepare.py'))
WING, M, CODEC, SOURCE, READER = (ROLE[key] for key in ('WING', 'M', 'CODEC', 'SOURCE', 'READER'))
GEOMETRY = HERE / 'source-geometry.json'
ACTIONS = {
    'wait': ((2, 2), (0, 1, 2, 3, 2, 3)),
    'win': ((4, 2), (0, 1, 2, 3, 4, 5, 6, 3, 4, 5, 6)),
}
CFG = 'object/player/player11.cfg'


def capture(actions):
    raw_pkg = (SOURCE / 'object.pkg').read_bytes()
    raw_idx = (SOURCE / 'object.idx').read_bytes()
    packed = {ROLE['path_key'](row['path']): row for row in READER.parse_index(raw_idx, len(raw_pkg))['entries']}
    with ZipFile(SOURCE / 'QQTang-Local-v1.3.4.zip') as archive:
        if archive.read(ROLE['PREFIX'] + 'data/object.idx') != raw_idx:
            raise ValueError('Pinned original source index differs')
        executable = archive.read(ROLE['PREFIX'] + 'Client.exe')
        binding = ROLE['cfg_route'](executable, None)
        role_ini = archive.read(ROLE['PREFIX'] + ROLE['ROLE'])
        config = ROLE['config'](role_ini)
        names = set(archive.namelist())
    if dict(config['stand']) != {'cloth': '11101'} or any(not config[a].getint('cloth') for a in actions):
        raise ValueError('The native role 11 action gate or neutral cloth identity differs')
    entries = []
    for action in actions:
        _, sequence = ACTIONS[action]
        path = f'object/cloth/cloth11101_{action}.img'
        if ROLE['PREFIX'] + path in names:
            raise ValueError('A loose source resource unexpectedly shadows the original bank')
        index_entry = packed[path]
        source, compressed = READER.unpack_resource(raw_pkg, index_entry)
        metadata, _ = CODEC['inspect_native'](source, metadata_only=True)
        if (metadata['frameCount'], metadata['directions'], metadata['declaredCanvas'],
                metadata['trailingByteLength'], metadata['strictDeclaredStructureAccepted']) != (
                len(sequence), 1, [100, 100], 0, True):
            raise ValueError(f'{action}: wrong role 11 native frame count or container envelope')
        cursor = 0
        seen, headers, frames = {}, [], []
        for i, frame in enumerate(metadata['frames']):
            if frame['index'] != i or frame['empty'] or frame['pixelMode'] != 3:
                raise ValueError(f'{action}: unsupported or missing role 11 native frame')
            offset = frame['pixelDataOffset']
            headers.append({'offset': cursor, 'hex': source[cursor:offset].hex()})
            cursor = offset + frame['pixelByteLength']
            raster = CODEC['decode_native_frame'](source, frame)
            canonical = seen.setdefault(M['hash_bytes'](raster.tobytes()), i)
            if canonical != sequence[i]:
                raise ValueError(f'{action}: original frame alias differs at position {i}')
            frames.append({'index': i, 'canonical': canonical, 'offset': frame['frameOffset'],
                           'size': list(raster.size), 'alpha': M['coverage'](raster.getchannel('A'))})
        if cursor != len(source):
            raise ValueError(f'{action}: source payload has unclassified bytes')
        entries.append({'action': action, 'nativePath': path, 'sourceSha256': M['hash_bytes'](source),
                        'sourceLength': len(source), 'headers': headers, 'frames': frames,
                        'sourcePackageEntry': index_entry, 'sourceCompressedSha256': compressed,
                        'sourceIniActionClothGate': config[action].getint('cloth'),
                        'generation': M['evidence'](HERE / f'{action}-master.png.generation.json')})
    return {'schemaVersion': 1, 'roleId': 11, 'sourceIniSha256': M['hash_bytes'](role_ini),
            'fullBodyBaseCloth': 11101, 'binaryRoleBinding': binding, 'items': entries}


def key_pose(atlas, cols, rows, i):
    x, y = i % cols, i // cols
    cell = atlas.crop((x * atlas.width // cols, y * atlas.height // rows,
                       (x + 1) * atlas.width // cols, (y + 1) * atlas.height // rows))
    alpha = cell.getchannel('A')
    main = alpha.point(lambda value: 255 if value >= 72 else 0).filter(ImageFilter.MinFilter(5))
    box = main.getbbox()
    if not box or min(box[0], box[1], cell.width - box[2], cell.height - box[3]) <= 4:
        raise ValueError(f'Artwork cell {i} is missing, cropped or touching a neighboring key pose')
    result = cell.crop((box[0] - 3, box[1] - 3, box[2] + 3, box[3] + 3))
    result.putalpha(result.getchannel('A').point(lambda value: value if value >= 12 else 0))
    return result


def face_slice(picture):
    y = round(.21 * picture.height)
    line = picture.getchannel('A').crop((0, y, picture.width, y + 1))
    return line.point(lambda value: 255 if value >= 72 else 0).getbbox()


def victory_registration(pose, frame):
    # Keep the face at the same scale and actor center as idle. Reserve the varying outer
    # part of each native window for the extended sleeves and the painted gesture accents.
    width, height = frame['size']
    silhouette = face_slice(pose)
    left, right = silhouette[0], silhouette[2]
    center = 49.5 - frame['offset'][0]
    destination = (0, round((center - 15) * 4), round((center + 15) * 4), width * 4)
    source = (0, left, right, pose.width)
    solid = pose.convert('RGBa')
    fitted = Image.new('RGBa', (width * 4, height * 4))
    for i in range(3):
        a, b = source[i:i + 2]
        x, x2 = destination[i:i + 2]
        stripe = solid.crop((a, 0, b, pose.height)).resize((x2 - x, height * 4), Image.Resampling.LANCZOS)
        fitted.paste(stripe, (x, 0))
    return fitted.convert('RGBA')


def export_action(entry, check):
    action = entry['action']
    grid, sequence = ACTIONS[action]
    generated = WING['generated_master'](entry['generation'])
    frames = entry['frames']
    drawings = {}
    with Image.open(generated) as atlas:
        if atlas.mode != 'RGBA':
            raise ValueError('Expected true transparency in original action drawings')
        for i in sorted(set(sequence)):
            pose = key_pose(atlas, *grid, i)
            if action == 'win':
                pose = victory_registration(pose, frames[i])
            drawings[i], _ = WING['fit'](pose, frames[i], 1)
    source = bytearray(entry['sourceLength'])
    for part in entry['headers']:
        at = part['offset']
        header = bytes.fromhex(part['hex'])
        source[at:at + len(header)] = header
    compiled, _, decoded = CODEC['replace_frames'](bytes(source), {i: drawings[s] for i, s in enumerate(sequence)})
    if len(compiled) != len(source):
        raise ValueError('Encoded length differs from verified original role bank')
    for part in entry['headers']:
        at = part['offset']
        header = bytes.fromhex(part['hex'])
        if compiled[at:at + len(header)] != header:
            raise ValueError('Encoded non-pixel part differs from verified original role bank')
    output = HERE / action
    resource = M['persist'](output / Path(entry['nativePath']).name, compiled, check)
    contact = Image.new('RGB', (624, ((len(sequence) + 5) // 6) * 105), '#263d37')
    legend = ImageDraw.Draw(contact)
    seen, delivered, proof = {}, [], []
    for slot, raster in decoded:
        i = slot['index']
        expected = frames[i]
        canonical = seen.setdefault(M['hash_bytes'](raster.tobytes()), i)
        if (canonical != sequence[i] or slot['frameOffset'] != expected['offset']
                or list(raster.size) != expected['size']):
            raise ValueError(f'{action} {i}: lost alias, window, or offset')
        metrics = []
        for wanted, actual in zip(expected['alpha'], M['coverage'](raster.getchannel('A')), strict=True):
            bound = max(abs(a - b) for a, b in zip(wanted['box'], actual['box'], strict=True))
            area = abs(actual['pixels'] / wanted['pixels'] - 1)
            if bound > 1 or area > .12:
                raise ValueError(f'{action} {i}: changed native silhouette limits')
            metrics.append({'boundsDifference': bound, 'relativeAreaDifference': area, **actual})
        face = face_slice(raster)
        face_width = face[2] - face[0]
        if not 28 <= face_width <= 32:
            raise ValueError(f'{action} {i}: face scale drifted outside the original idle registration')
        x, y = 104 * (i % 6), 105 * (i // 6)
        ox, oy = expected['offset']
        contact.paste(raster, (x + ox, y + oy), raster)
        legend.text((x + 4, y + 4), str(i), fill='#f3e7c8')
        delivered.append({'index': i, **M['persist_png'](output / f'frame-{i:02}.png', raster, check)})
        proof.append({'index': i, 'canonical': canonical, 'nativeOffset': expected['offset'], 'faceWidthAtActorLine': face_width, 'alpha': metrics})
    preview = M['persist_png'](output / 'native-contact.png', contact, check)
    record = {'nativePath': entry['nativePath'], 'sourceSha256': entry['sourceSha256'], **resource,
              'frames': delivered, 'nativeContact': preview}
    return record, {'action': action, 'frames': proof, 'preview': preview}


def export(data, check):
    records, proof = [], []
    for action in data['items']:
        row, evidence = export_action(action, check)
        records.append(row)
        proof.append(evidence)
    readback = M['persist_json'](HERE / 'render-evidence.json', {'schemaVersion': 1, 'items': proof}, check)
    M['persist_json'](HERE / 'manifest.json', {'schemaVersion': 1, 'sourceGeometry': M['evidence'](GEOMETRY),
                          'renderEvidence': readback, 'items': records}, check)
    print(f'Verified exclusive role 11 actions and {sum(len(row["frames"]) for row in records)} native positions.')


def verify_client(path, geometry):
    native_ini = (path / ROLE['ROLE']).read_bytes()
    if M['hash_bytes'](native_ini) != geometry['sourceIniSha256']:
        raise ValueError('Original role 11 INI differs in the target client')
    ROLE['cfg_route']((path / 'Client.exe').read_bytes(), path)
    gates = struct.unpack_from('<7I', (path / CFG).read_bytes(), 13 * 28)
    pkg = (path / 'data/object.pkg').read_bytes()
    idx = (path / 'data/object.idx').read_bytes()
    entries = {ROLE['path_key'](row['path']): row for row in READER.parse_index(idx, len(pkg))['entries']}
    for item in geometry['items']:
        native = item['nativePath']
        if gates[ROLE['CFG_COLUMNS'].index(item['action'])] != item['sourceIniActionClothGate']:
            raise ValueError(f'Native binary action gate changed: {native}')
        payload, _ = READER.unpack_resource(pkg, entries[native])
        authored = HERE / item['action'] / Path(native).name
        if (path / native).exists() or M['hash_bytes'](payload) not in (
                item['sourceSha256'], M['hash_bytes'](authored.read_bytes())):
            raise ValueError(f'Active packed bank path has an unknown payload or loose shadow: {native}')
    print('Verified the role 11 client CFG and original or authored packed paths.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture', nargs='+', choices=tuple(ACTIONS))
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--verify-source', action='store_true')
    parser.add_argument('--verify-client', type=Path)
    args = parser.parse_args()
    if args.capture:
        M['persist_json'](GEOMETRY, capture(args.capture), args.check)
    data = M['load'](GEOMETRY)
    if args.verify_source and capture([entry['action'] for entry in data['items']]) != data:
        raise ValueError('Original role 11 action evidence differs')
    export(data, args.check)
    if args.verify_client:
        verify_client(args.verify_client, data)
