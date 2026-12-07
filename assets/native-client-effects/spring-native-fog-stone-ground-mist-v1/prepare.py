"""Build original ground mist for the fixed native Fog Stone effect slot."""

import argparse
from ast import literal_eval
import json
import os
from pathlib import Path
import runpy
import struct
from tempfile import NamedTemporaryFile, TemporaryDirectory
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
M = runpy.run_path(str(ROOT/'assets/maps/spring-native-production-motion-v1/prepare.py'))
ROUTE = runpy.run_path(str(ROOT/'assets/native-client-characters/player-pilot-v1/classics-native-cloth-action-routing-v1/prepare.py'))
CODEC, READER = (M[key] for key in ('CODEC', 'READER'))
PREFIX = 'QQTang-Local/runtime/client-patched/'
ARCHIVE = M['SOURCE']/'QQTang-Local-v1.3.4.zip'
PIN = HERE/'source-registration.json'
EFFECT = 'effect/Stone_Fog.eff'
STONE = ROOT/'assets/maps/exploration/pieces/16222-upright-cracked-stone-block.png'
SPRITES = (
    ('object/magic/magic0007.img', HERE.parent/'spring-native-forge-bubble-secondary-v1/magic0007.img', (110, 100)),
    ('object/magic/magic0096.img', HERE.parent/'spring-native-qi-and-scythe-v1/magic0096.img', (166, 64)),
)
TRACKS = ((7, ('magic7', 0, 55, 0), (1,), (0,), 1, (0, 0)),
          (96, ('magic96', 0, 50, 0), (0,), (0,), 1, (0, 0)))
LAYERS = (
    (
        (0, ((-6, 20, 0), (0.52, 0.23), 0, (199, 221, 248), 0.16)),
        (220, ((-4, 20, 0), (0.67, 0.24), 0, (225, 247, 255), 0.76)),
        (430, ((-2, 22, 0), (0.77, 0.24), 0, (232, 254, 255), 0.82)),
        (620, ((2, 22, 0), (0.79, 0.23), 0, (223, 245, 255), 0.48)),
        (800, ((5, 22, 0), (0.81, 0.23), 0, (207, 231, 250), 0.00)),
    ),
    (
        (110, ((7, 28, 0), (0.36, 0.17), 0, (199, 224, 237), 0.06)),
        (300, ((5, 27, 0), (0.40, 0.18), 0, (209, 235, 245), 0.46)),
        (510, ((0, 26, 0), (0.45, 0.18), 0, (217, 242, 250), 0.57)),
        (660, ((-5, 25, 0), (0.46, 0.19), 0, (207, 230, 242), 0.31)),
        (800, ((-8, 24, 0), (0.47, 0.19), 0, (194, 221, 239), 0.00)),
    ),
)
WINDOWS = {
    'classRegistration': (0x61A3E0, 16), 'effectInitializer': (0x61A4E9, 32),
    'stateUpdate': (0x61A509, 38), 'stateRender': (0x61A531, 68),
    'stateEntry': (0x61A58A, 30),
}


def need(condition, message):
    if not condition:
        raise ValueError(message)


def describe(exe):
    digest = M['hash_bytes']
    need(digest(exe) == ROUTE['EXE_SHA'], 'The client is outside the audited Fog Stone branch')
    read = ROUTE['pe_reader'](exe)

    def call(site, destination):
        return read(site, 5) == struct.pack('<Bi', 0xE8, destination-site-5)

    need(read(0x7F7FBC, 12) == b'CMEFogStone\0' and read(0x7F7FC8, 21) == EFFECT.encode() + b'\0'
         and struct.unpack('<4I', read(0x7A4F48, 16)) == (0x61A47F, 0x61A4E9, 0x5C45DD, 0x61A531)
         and read(0x61A4F0, 5) == struct.pack('<BI', 0x68, 0x7F7FC8)
         and call(0x61A4F5, 0x405489), 'The native Fog Stone factory or loader differs')
    need(read(0x61A50C, 4) == bytes.fromhex('837e0c02') and call(0x61A51D, 0x40F376)
         and read(0x61A534, 4) == bytes.fromhex('837e0c02')
         and read(0x61A548, 7) == read(0x61A557, 7) == bytes.fromhex('8d04c514000000')
         and call(0x61A55F, 0x40C900) and call(0x61A567, 0x4053A8)
         and call(0x61A56E, 0x5EF003) and call(0x61A59A, 0x40F416),
         'The native Fog Stone update, draw position or layer order differs')
    return {'clientExeSha256': digest(exe), 'mapElementClass': 'CMEFogStone', 'nativePath': EFFECT,
            'displayStateValue': 2, 'displayTileCenter': [20, 20], 'tileStridePx': 40,
            'drawOrder': ['effect', 'base map element'],
            'windows': {key: {'address': hex(address), 'size': size, 'sha256': digest(read(address, size))}
                        for key, (address, size) in WINDOWS.items()}}


def packed_paths(index, package_size):
    paths = {row['path'].replace('\\', '/').lower(): row
             for row in READER.parse_index(index, package_size)['entries']}
    need(EFFECT.lower() not in paths, 'A packed resource shadows the original loose fog recipe')
    return paths


def capture():
    with ZipFile(ARCHIVE) as archive:
        scope = describe(archive.read(PREFIX+'Client.exe'))
        references = []
        for path, track, expected_flags, expected_keys in (
            ('effect/heiweicao.eff', TRACKS[0], [0, 0], [0, 300, 500, 800]),
            ('effect/siwangliandao_RIGHT.eff', TRACKS[1], [1, 0], [0, 740]),
        ):
            comparator = archive.read(PREFIX+path)
            version, tracks, flags = literal_eval(comparator.decode('ascii'))
            example = [keys for row, keys in tracks if row == track]
            need((version, len(example), flags) == (9, 1, expected_flags)
                 and [key[0] for key in example[0]] == expected_keys,
                 'A fixed format example for the original mist layers changed')
            references.append({'nativePath': path, 'sha256': M['hash_bytes'](comparator),
                               'version': 9, 'spriteIntervalMs': track[1][2], 'referenceEndMs': expected_keys[-1]})
        packed_paths(archive.read(PREFIX+'data/object.idx'), archive.getinfo(PREFIX+'data/object.pkg').file_size)
        need((PREFIX+EFFECT).casefold() not in {name.casefold() for name in archive.namelist()},
             'The fixed archive contains a Fog Stone asset')
    return {'schemaVersion': 1, **scope, 'fixedRecipeAbsent': True,
            'formatReferences': references,
            'installedOriginalSprites': [{'nativePath': native, 'canvasPx': list(canvas), **M['evidence'](art)}
                                         for native, art, canvas in SPRITES],
            'diagnosticStone': M['evidence'](STONE)}


def build_effect():
    tracks = [[track, [list(key) for key in keys]] for track, keys in zip(TRACKS, LAYERS, strict=True)]
    lines = ['(9,', '[']
    for track, keys in tracks:
        lines.extend([f'  [ {track!r},', '    ['])
        lines.extend(f'      {key!r},' for key in keys)
        lines.extend(('    ]', '  ],'))
    lines.extend(('],', '[0,0,]', ')'))
    encoded = '\r\n'.join(lines).encode('ascii')
    need(literal_eval(encoded.decode('ascii')) == (9, tracks, [0, 0]), 'The new fog recipe does not read back')
    return encoded


def layer_at(source, frames, keys, interval, time):
    if not keys[0][0] <= time < keys[-1][0]:
        return None
    first, second = next((a, b) for a, b in zip(keys, keys[1:]) if a[0] <= time <= b[0])
    weight = (time-first[0])/(second[0]-first[0])

    def blend(a, b):
        return a + (b-a)*weight

    start, end = first[1], second[1]
    xy = tuple(blend(a, b) for a, b in zip(start[0][:2], end[0][:2], strict=True))
    scale = tuple(blend(a, b) for a, b in zip(start[1], end[1], strict=True))
    tint = tuple(blend(a, b)/255 for a, b in zip(start[3], end[3], strict=True))
    alpha = blend(start[4], end[4])
    frame = frames[(time-keys[0][0])//interval]
    picture = CODEC['decode_native_frame'](source, frame)
    adjusted = tuple(band.point(lambda value: round(value*amount))
                     for band, amount in zip(picture.split(), (*tint, alpha), strict=True))
    size = tuple(max(1, round(pixels*factor)) for pixels, factor in zip(picture.size, scale, strict=True))
    picture = Image.merge('RGBA', adjusted).convert('RGBa').resize(size, Image.Resampling.LANCZOS).convert('RGBA')
    shift = tuple(round(n*factor+offset) for n, factor, offset in zip(frame['frameOffset'], scale, xy, strict=True))
    return picture, shift


def preview(source):
    layers = []
    for item, track, keys in zip(source['installedOriginalSprites'], TRACKS, LAYERS, strict=True):
        raw = M['checked'](item).read_bytes()
        info, _ = CODEC['inspect_native'](raw, metadata_only=True)
        need((info['frameCount'], info['directions'], info['declaredCanvas']) == (15, 1, item['canvasPx']),
             'An installed original mist sprite canvas changed')
        layers.append((raw, info['frames'], keys, track[1][2]))
    with Image.open(M['checked'](source['diagnosticStone'])) as file:
        stone = ImageOps.contain(file.convert('RGBA'), (35, 51), Image.Resampling.LANCZOS)
    contact = Image.new('RGB', (765, 259), '#273932')
    draw = ImageDraw.Draw(contact)
    for row, ground in enumerate(('#415950', '#70674f')):
        for index, time in enumerate((0, 220, 400, 540, 680, 800)):
            cloud = Image.new('RGBA', (123, 96))
            for props in layers:
                if layer := layer_at(*props, time):
                    picture, (x, y) = layer
                    cloud.alpha_composite(picture, (61+x, 58+y))
            if time == 400:
                bounds = cloud.getchannel('A').point(lambda alpha: 255 if alpha >= 18 else 0).getbbox()
                need(bounds and 52 <= bounds[2]-bounds[0] <= 89 and bounds[3]-bounds[1] <= 49,
                     'The central mist drifts outside its intended ground footprint')
            field = Image.new('RGBA', cloud.size, ground)
            ground_draw = ImageDraw.Draw(field)
            ground_draw.rectangle((41, 39, 80, 78), outline='#798474', width=1)
            background = field.copy()
            field.alpha_composite(cloud)
            stone_position = ((field.width-stone.width)//2, 74-stone.height)
            field.alpha_composite(stone, stone_position)
            if time in (400, 540):
                background.alpha_composite(stone, stone_position)
                difference = ImageChops.difference(field.convert('RGB'), background.convert('RGB')).convert('L')
                need(sum(difference.histogram()[8:]) >= 42,
                     'The foreground prop obscures too much of the mist at this color and phase')
            x, y = 3+index*127, 5+row*127
            contact.paste(field, (x, y))
            draw.text((x+5, y+103), f'{time:03d} ms', fill='#efe4c8')
    return contact


def deliver(source, check):
    payload = build_effect()
    effect = M['persist'](HERE/Path(EFFECT).name, payload, check)
    contact = M['persist_png'](HERE/'native-contact.png', preview(source), check)
    M['persist_json'](HERE/'manifest.json', {'schemaVersion': 1, 'sourceGeometry': M['evidence'](PIN),
                     'effect': {'nativePath': EFFECT, **effect}, 'review': contact,
                     'authoredEndMs': 800, 'nativeRuntimeVerified': False, 'userVisualAccepted': False}, check)
    return payload


def update_target(destination, payload, mode):
    need(not destination.is_symlink(), 'The fog recipe path is an external link')
    if destination.exists():
        need(destination.is_file() and destination.read_bytes() == payload,
             'An unrelated file already occupies the fog recipe path')
        if mode == 'restore':
            destination.unlink()
            return True
        return False
    if mode == 'apply':
        with NamedTemporaryFile(suffix='.eff', prefix='.linghu-', dir=destination.parent, delete=False) as stream:
            temporary = Path(stream.name)
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        try:
            os.link(temporary, destination)
        finally:
            temporary.unlink()
        need(destination.read_bytes() == payload, 'The fog recipe did not round-trip')
        return True
    return False


def fixture(payload):
    with TemporaryDirectory(prefix='linghu-fog-stone-') as directory:
        path = Path(directory)/Path(EFFECT).name
        applied = [update_target(path, payload, mode) for mode in ('apply', 'apply', 'restore', 'restore')]
        need(applied == [True, False, True, False] and not path.exists(), 'Fog recipe fixture lifecycle differs')
        unrelated = b'Independent fixture recipe bytes'
        path.write_bytes(unrelated)
        for mode in ('apply', 'restore'):
            try:
                update_target(path, payload, mode)
            except ValueError:
                need(path.read_bytes() == unrelated, 'The unrelated fixture recipe changed')
            else:
                raise ValueError('Fog recipe fixture accepted an unrelated file')
    return {'applied': True, 'repeatIdempotent': True, 'restoredOriginalAbsence': True,'unrelatedFileRetained': True}


def operate(root, source, payload, mode):
    root = root.resolve(strict=True)
    scope = describe((root/'Client.exe').read_bytes())
    need(all(source[key] == value for key, value in scope.items()), 'The native Fog Stone renderer changed')
    package = (root/'data/object.pkg').read_bytes()
    paths = packed_paths((root/'data/object.idx').read_bytes(), len(package))
    verified_sprites = {}
    for item in source['installedOriginalSprites']:
        name = item['nativePath']
        installed, _ = READER.unpack_resource(package, paths[name])
        verified_sprites[name] = M['hash_bytes'](installed)
        need(verified_sprites[name] == item['sha256'] and not (root/name).exists(),
             'An installed mist sprite differs from the original art or is shadowed')
    destination = root/EFFECT
    need(destination.parent.resolve(strict=True) == destination.parent, 'The target effect directory is redirected')
    changed = update_target(destination, payload, mode)
    present = destination.is_file()
    need((mode != 'apply' or present) and (mode != 'restore' or not present), 'Unexpected fog install state')
    return {'nativePath': EFFECT, 'authoredEffectSha256': M['hash_bytes'](payload), 'installed': present,
            'changed': changed, 'existingOriginalSprites': verified_sprites,
            'clientExeSha256': scope['clientExeSha256'], 'nativeRuntimeVerified': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture', action='store_true')
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--verify-source', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--client-root', type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--apply', action='store_const', const='apply', dest='mode')
    mode.add_argument('--restore', action='store_const', const='restore', dest='mode')
    args = parser.parse_args()
    if args.mode and args.client_root is None:
        parser.error('A native installation or restore requires --client-root')
    if args.capture or args.verify_source:
        M['persist_json'](PIN, capture(), args.verify_source)
    source = M['load'](PIN)
    payload = deliver(source, args.check)
    if args.fixture:
        M['persist_json'](HERE/'fixture-receipt.json', fixture(payload), args.check)
    if args.client_root:
        print(json.dumps(operate(args.client_root, source, payload, args.mode or 'verify'), ensure_ascii=False))
    else:
        print('Verified Fog Stone v9 recipe, two 15-frame original sprite banks and the exact native state-2 route.')


if __name__ == '__main__':
    main()
