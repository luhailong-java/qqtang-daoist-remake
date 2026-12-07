"""Rebuild Lin Chong's private native standing and walking crown layers."""

import argparse
from collections import defaultdict
from configparser import ConfigParser
from pathlib import Path
import re
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
IO = runpy.run_path(str(ROOT / 'assets/maps/spring-native-tutorial-bun-completion-v1/standing/native_frame_codec.py'))
NATIVE = IO['NATIVE']
SOURCE = ROOT / '.artifacts/reference-inputs'
REGISTRATION = HERE / 'source-registration.json'
OWNED = HERE.parent / 'classics-lin-hair-registration-v3/manifest.json'
PREFIX = 'QQTang-Local/runtime/client-patched/'
POSITIONS = ('right', 'back', 'left', 'front')
PATHS = tuple(f'object/hair/hair11501_{action}.img' for action in ('stand', 'walk'))
# Displacement stays below one pixel. The crown is fixed in its top two thirds,
# while the loose tie follows the stride inside each native frame window.
TAIL_SWAY = (
    (0, -0.42, -0.78, 0, 0.43, 0.78),
    (0, -0.48, -0.8, 0, 0.48, 0.8),
    (0, 0.42, 0.78, 0, -0.43, -0.78),
    (0, -0.48, -0.8, 0, 0.48, 0.8),
)


def catalog_members(data):
    rows = NATIVE['reader'].parse_index(data['index'], len(data['package']))['entries']
    return {row['path'].replace('\\', '/').casefold(): row for row in rows}


def extract(data, entries, path):
    return NATIVE['reader'].unpack_resource(data['package'], entries[path])[0]


def package(directory):
    return {'package': (directory / 'object.pkg').read_bytes(), 'index': (directory / 'object.idx').read_bytes()}


def group_rasters(raw, frames):
    first_index = {}
    result = []
    for frame in frames:
        decoded = NATIVE['decode_native_frame'](raw, frame)
        identity = (decoded.size, IO['digest'](decoded.tobytes()))
        result.append(first_index.setdefault(identity, frame['index']))
    return result


def capture():
    image_contract = IO['capture'](PATHS)
    stock = package(SOURCE)
    entries = catalog_members(stock)
    bindings = defaultdict(list)
    ini_count = 0
    with ZipFile(SOURCE / 'QQTang-Local-v1.3.4.zip') as archive:
        if archive.read(PREFIX + 'data/object.idx') != stock['index']:
            raise ValueError('Pinned original archive index differs from the extracted stock index')
        for member in archive.namelist():
            if not (match := re.fullmatch(re.escape(PREFIX) + r'object/player/player(\d+)\.ini', member, re.IGNORECASE)):
                continue
            payload = archive.read(member)
            role = ConfigParser(interpolation=None)
            role.read_string(payload.decode('gb18030'))
            ini_count += 1
            for action in ('stand', 'walk'):
                if role.has_section(action) and role[action].get('hair') == '11501':
                    bindings[action].append({'nativeIni': member[len(PREFIX):], 'sourceSha256': IO['digest'](payload),
                                             'roleId': int(match[1]), 'action': action, 'hairId': 11501})
        if any(PREFIX + path in archive.namelist() for path in PATHS):
            raise ValueError('Expected private packed world resources with no loose source shadow')
    for action in ('stand', 'walk'):
        if [record['roleId'] for record in bindings[action]] != [15]:
            raise ValueError(f'Role15 is not the sole original default hair consumer for {action}')
    for path, contract in image_contract['resources'].items():
        raw = extract(stock, entries, path)
        meta, _ = NATIVE['inspect_native'](raw, metadata_only=True)
        count = 4 if path.endswith('_stand.img') else 24
        if (meta['version'], meta['directions'], meta['declaredCanvas'], meta['frameCount'],
                meta['trailingByteLength']) != (65536, 4, [100, 100], count, 0):
            raise ValueError(f'Unexpected private hair container at {path}')
        if any(frame['empty'] or frame['pixelMode'] != 3 for frame in meta['frames']):
            raise ValueError(f'Unexpected empty position or alternate pixel mode at {path}')
        contract['rgbaAliases'] = group_rasters(raw, meta['frames'])
    return {**image_contract, 'role': 15, 'inspectedPlayerIniFiles': ini_count,
            'defaultBindingConsumers': dict(bindings)}


def verify_client(client, document):
    live = package(client / 'data')
    entries = catalog_members(live)
    for mode in ('stand', 'walk'):
        record, = document['defaultBindingConsumers'][mode]
        if IO['digest']((client / record['nativeIni']).read_bytes()) != record['sourceSha256']:
            raise ValueError(f'Live Role15 default {mode} binding differs from the source')
    for path, contract in document['resources'].items():
        if (client / path).exists() or IO['digest'](extract(live, entries, path)) != contract['sourceSha256']:
            raise ValueError(f'Live private crown is already patched or shadowed: {path}')


def owned_images():
    man = IO['read'](OWNED)
    item, = man['items']
    if item['nativePath'] != PATHS[0] or len(item['frames']) != 4:
        raise ValueError('Unexpected owned directional standing layer')
    for frame in item['frames']:
        path = ROOT / frame['file']
        if IO['record'](path) != {'file': frame['file'], 'sha256': frame['sha256']}:
            raise ValueError('A registered original crown frame changed')
        yield IO['load_image'](path), frame


def at_native_walk(image, size, sway):
    # Normalize stable crown to the direction's original frame dimensions.
    # Only lower rows move laterally, as a smooth curve around the crown root.
    w, h = size
    if image.size == tuple(size) and not sway:
        return image.copy()
    rgba = image.convert('RGBa').resize((w * 4, h * 4), Image.Resampling.LANCZOS)
    if sway:
        result = Image.new('RGBa', rgba.size)
        for y in range(rgba.height):
            overlap = max(0, (y - rgba.height * 0.55) / (rgba.height * 0.45))
            movement = 4 * sway * overlap * overlap
            strip = rgba.crop((0, y, rgba.width, y + 1))
            strip = strip.transform(strip.size, Image.Transform.AFFINE, (1, 0, -movement, 0, 1, 0),
                                    resample=Image.Resampling.BICUBIC)
            result.paste(strip, (0, y))
        rgba = result
    return rgba.resize((w, h), Image.Resampling.LANCZOS).convert('RGBA')


def draw_review(decoded, positions):
    board = Image.new('RGB', (7 * 104, 4 * 108), '#263931')
    labels = ImageDraw.Draw(board)
    for direction, facing in enumerate(POSITIONS):
        for column in range(7):
            mode, index = ('stand', direction) if not column else ('walk', direction * 6 + column - 1)
            art = decoded[mode][index]
            x, y = positions[mode][index]['offset']
            tile = Image.new('RGBA', (100, 100))
            tile.paste(art, (x, y))
            left, top = column * 104, direction * 108
            board.paste(tile, (left, top + 4), tile)
            labels.text((left + 4, top + 4), f'{facing} {"S" if not column else column}', fill='#f5e9d2')
    return board


def encode(document, check):
    original = list(owned_images())
    applied, positions, items, receipt = {}, {}, [], []
    for action, path in zip(('stand', 'walk'), PATHS, strict=True):
        contract = document['resources'][path]
        pictures, classes = {}, {}
        slots = contract['frames']
        for frame, alias in zip(slots, contract['rgbaAliases'], strict=True):
            index = frame['index']
            direction, phase = (index, 0) if action == 'stand' else divmod(index, 6)
            if alias not in classes:
                art = original[direction][0]
                classes[alias] = at_native_walk(art, frame['size'], TAIL_SWAY[direction][phase])
            pictures[index] = classes[alias]
        encoded, decoded = IO['encode'](contract, pictures)
        meta, _ = NATIVE['inspect_native'](encoded, metadata_only=True)
        if group_rasters(encoded, meta['frames']) != contract['rgbaAliases']:
            raise ValueError(f'{action} does not preserve source distinct frames and repeats')
        if any(not IO['alpha'](art, 32)['visiblePixels'] for art in decoded):
            raise ValueError(f'{action} has a missing crown pose')
        output = HERE / action
        frames = [{'index': i, **IO['png_write'](output / f'native-{i:02}.png', art, check)}
                  for i, art in enumerate(decoded)]
        items.append({'nativePath': path, 'sourceSha256': contract['sourceSha256'],
                      **IO['write'](output / Path(path).name, encoded, check), 'frames': frames})
        applied[action], positions[action] = decoded, slots
        receipt.append({'action': action, 'fourDirections': True, 'sourceAliasGroups': contract['rgbaAliases'],
                        'registeredAlpha': [{'index': frame['index'], 'source': frame['alpha'],
                                             'originalArt': IO['measure'](decoded[i])} for i, frame in enumerate(slots)]})
    proof = IO['json_write'](HERE / 'render-evidence.json', {'schemaVersion': 1, 'actions': receipt}, check)
    preview = IO['png_write'](HERE / 'native-motion-review.png', draw_review(applied, positions), check)
    IO['json_write'](HERE / 'manifest.json', {'schemaVersion': 1, 'roleId': 15, 'sourceGeometry': IO['record'](REGISTRATION),
                     'ownedStandingManifest': IO['record'](OWNED), 'ownedFrameInputs': [item for _, item in original],
                     'preview': preview, 'renderEvidence': proof, 'items': items, 'nativeRuntimeVerified': False,
                     'userVisualAccepted': False}, check)
    print('Verified two original Role15 private crown sequences: 4 standing and 24 walking positions.')


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--capture', action='store_true')
    cli.add_argument('--verify-source', action='store_true')
    cli.add_argument('--verify-client', type=Path)
    cli.add_argument('--check', action='store_true')
    args = cli.parse_args()
    if args.capture:
        IO['json_write'](REGISTRATION, capture(), args.check)
    document = IO['read'](REGISTRATION)
    if args.verify_source and capture() != document:
        raise ValueError('Native private crown source evidence changed')
    if args.verify_client:
        verify_client(args.verify_client, document)
    encode(document, args.check)
