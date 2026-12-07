"""Register Guan Yu's three existing original victory poses to native Role1."""

import argparse
from configparser import RawConfigParser
from pathlib import Path
import re
import runpy
import struct
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
ART = ROOT / 'assets/characters'
SOURCE = ROOT / '.artifacts/reference-inputs'
ARCHIVE_PREFIX = 'QQTang-Local/runtime/client-patched/'
ROLE_PREFIX = f'{ARCHIVE_PREFIX}object/player/'
ROLE_INI = f'{ROLE_PREFIX}player1.ini'
TARGET = 'object/cloth/cloth10101_win.img'
GATE_LOOKALIKE = 'object/cloth/cloth10104_win.img'
GRAY = 'object/cloth/cloth10101_win_m.img'
IO = runpy.run_path(str(ROOT / 'assets/maps/spring-native-tutorial-bun-completion-v1/standing/native_frame_codec.py'))
FIXTURE = runpy.run_path(str(ROOT / 'assets/maps/spring-native-exploration-jade-tree-16110-v1/prepare.py'))
NATIVE = IO['NATIVE']
READER = NATIVE['reader']
RESULTS = ART / 'classics-result-poses-v1/manifest.json'
TRANSITION = ART / 'classics-guan-yu-result-transitions-v1/manifest.json'
ROSTER = ART / 'classics-masters-v1/roster.json'
CLOTH_ROUTING = HERE.parent / 'classics-native-cloth-action-routing-v1/routing-evidence.json'


def source_route():
    identity, = [row for row in IO['read'](ROSTER)['characters'] if row['plannedNativeRoleId'] == 1]
    if identity['slug'] != 'guan-yu':
        raise ValueError('Original Role1 identity assignment changed')
    pattern = re.compile(re.escape(ROLE_PREFIX) + r'player(\d+)\.(ini|cfg)', re.I)
    with ZipFile(SOURCE / 'QQTang-Local-v1.3.4.zip') as archive:
        locked_index = archive.read(f'{ARCHIVE_PREFIX}data/object.idx')
        locked_package = archive.read(f'{ARCHIVE_PREFIX}data/object.pkg')
        locked_exe = archive.read(f'{ARCHIVE_PREFIX}Client.exe')
        binding = IO['read'](CLOTH_ROUTING)
        if (IO['digest'](locked_exe) != binding['sourceClientSha256']
                or IO['digest'](locked_index) != binding['sourcePackageIndexSha256']
                or binding['clothType'] != 22
                or binding['filenameFormat'] != 'object/cloth/cloth<standClothId>_<nativeAction>.img'):
            raise ValueError('Pinned native cloth routing evidence changed')
        locked_entries = READER.parse_index(locked_index, len(locked_package))['entries']
        packed = {row['path'].replace('\\', '/').casefold() for row in locked_entries}
        loose = {member.casefold().removeprefix(ARCHIVE_PREFIX.casefold()) for member in archive.namelist()}
        if TARGET not in packed or TARGET in loose or GATE_LOOKALIKE in (packed | loose) or GRAY not in packed:
            raise ValueError('Role1 victory path, unused gate-number lookalike or gray variant changed')
        ini, cfg = {}, {}
        for member in archive.namelist():
            match = pattern.fullmatch(member)
            if match is None:
                continue
            role, extension = int(match[1]), match[2].lower()
            raw = archive.read(member)
            if extension == 'cfg':
                if len(raw) != 532:
                    raise ValueError(f'Unexpected archived CFG size for Role{role}')
                actions = struct.unpack_from('<7I', raw, 13 * 7 * 4)
                cfg[role] = actions[0], actions[4]
                continue
            config = RawConfigParser()
            config.read_string(raw.decode('gb18030'))
            ini[role] = (config.getint('stand', 'cloth', fallback=0), config.getint('win', 'cloth', fallback=0))
        role_ini = archive.read(ROLE_INI)
    consumers = [role for role, (base, win) in sorted((ini | cfg).items()) if base == 10101 and win > 0]
    config = RawConfigParser()
    config.read_string(role_ini.decode('gb18030'))
    if 1 in cfg or consumers != [1] or dict(config['win']) != {'cloth': '10104'}:
        raise ValueError('Role1 victory is no longer an exclusive standalone cloth action')
    return {
        'schemaVersion': 1, 'roster': IO['record'](ROSTER), 'clothRouting': IO['record'](CLOTH_ROUTING),
        'sourceClientSha256': IO['digest'](locked_exe), 'sourcePackageIndexSha256': IO['digest'](locked_index),
        'sourcePackageSha256': IO['digest'](locked_package),
        'roleIni': {'archiveMember': ROLE_INI, 'sha256': IO['digest'](role_ini)},
        'numberedIniConsumersScanned': len(ini), 'numberedCfgConsumersScanned': len(cfg),
        'configuredWinLayers': dict(config['win']), 'baseClothIdFromStand': 10101, 'nativeActionCode': 10,
        'nativeResourceId': (22 << 24) | (10101 << 8) | 10, 'nativePath': TARGET, 'defaultConsumers': consumers,
        'absentGateNumberPath': GATE_LOOKALIKE, 'unverifiedOptionalVariant': GRAY,
    }


def original_frames():
    pose, = [row for row in IO['read'](RESULTS)['characters'] if row['identity'] == 'guan-yu']
    first, last = [row for row in pose['frames'] if row['outcome'] == 'victory']
    transition = IO['read'](TRANSITION)
    middle, = [row for row in transition['frames'] if row['state'] == 'victory']
    for source in (first, middle, last):
        if IO['record'](ROOT / source['file'])['sha256'] != source['sha256']:
            raise ValueError(f'Original result frame changed: {source["file"]}')
    return first, middle, last


def fit(source, frame):
    image = IO['load_image'](ROOT / source['file'])
    bounds = image.getchannel('A').getbbox()
    if image.size != (256, 256) or bounds is None:
        raise ValueError('The original victory artwork must be a visible 256 px RGBA pose')
    width, height = frame['width'], frame['height']
    painted_width, painted_height = bounds[2] - bounds[0], bounds[3] - bounds[1]
    aspect_scale = (width * painted_height) / (height * painted_width)
    if aspect_scale < .92 or aspect_scale > 1.09:
        raise ValueError('Native frame requires too much aspect distortion')
    picture = image.crop(bounds).convert('RGBa').resize((width, height), Image.Resampling.LANCZOS).convert('RGBA')
    return picture, {'originalPose': {key: source[key] for key in ('file', 'sha256')},
                     'cropLTRB': list(bounds), 'independentWidthOverHeightScale': round(aspect_scale, 6)}


def preview(frames):
    board = Image.new('RGBA', (612, 254), '#25443a')
    draw = ImageDraw.Draw(board)
    for i, (frame, picture) in enumerate(frames):
        x = i * 204
        logical = Image.new('RGBA', (100, 100))
        logical.alpha_composite(picture, tuple(frame['frameOffset']))
        board.alpha_composite(logical.resize((200, 200), Image.Resampling.NEAREST), (x + 2, 24))
        draw.line((x + 20, 186, x + 185, 186), fill='#748075')
        draw.text((x + 14, 12), ('Raise fist', 'Relax fist', 'Apex')[i], fill='#f0e2bf')
        draw.text((x + 14, 228), f'{picture.width}x{picture.height} at {tuple(frame["frameOffset"])}', fill='#f0e2bf')
    return board


def build(base, directory, check):
    routing = source_route()
    raw_package, index, entries = FIXTURE['package'](SOURCE)
    if (IO['digest'](raw_package), IO['digest'](index)) != (routing['sourcePackageSha256'], routing['sourcePackageIndexSha256']):
        raise ValueError('Extracted reference package and fixed archive differ')
    route = IO['json_write'](HERE / 'routing-evidence.json', routing, check)
    entry, = [row for row in entries if row['path'].replace('\\', '/').lower() == TARGET]
    original, compressed_sha = READER.unpack_resource(raw_package, entry)
    source, _ = NATIVE['inspect_native'](original, metadata_only=True)
    frames = source['frames']
    floor = [row['frameOffset'][1] + row['height'] for row in frames]
    if (source['directions'], source['declaredCanvas'], floor) != (1, [100, 100], [81, 81, 74]):
        raise ValueError('Expected three native victory frames with a seven-pixel jump apex')
    if len({row['encodedPixelSha256'] for row in frames}) != 3:
        raise ValueError('Expected three distinct original native victory positions')
    material = {row['index']: fit(own, row) for row, own in zip(frames, original_frames(), strict=True)}
    replacement, layout, decoded = NATIVE['replace_frames'](original, {i: pair[0] for i, pair in material.items()})
    if IO['framing'](original, frames) != IO['framing'](replacement, layout['frames']):
        raise ValueError('Encoded image changed a byte outside the pixel data')
    if len({IO['digest'](image.tobytes()) for _, image in decoded}) != 3:
        raise ValueError('Encoding collapsed distinct original poses')
    frame_assets = []
    for row, image in decoded:
        i = row['index']
        before = IO['measure'](NATIVE['decode_native_frame'](original, frames[i]))
        after = IO['measure'](image)
        for threshold, measured in after.items():
            expected = before[threshold]
            if (max(abs(a - b) for a, b in zip(expected['bounds'], measured['bounds'], strict=True)) > 1
                    or abs(measured['visiblePixels'] / expected['visiblePixels'] - 1) > .12):
                raise ValueError(f'Native alpha {threshold} does not fit frame {i}: {before[threshold]} -> {measured}')
        frame_assets.append({**IO['png_write'](HERE / 'frames' / f'frame-{i:02}.png', image, check),
                             'index': i, **material[i][1], 'nativeOffset': row['frameOffset'],
                             'nativeSize': list(image.size), 'nominalBottomY': floor[i], 'ownAlpha': after,
                             'nativeReferenceAlpha': before})
    resource = {**IO['write'](HERE / 'cloth10101_win.img', replacement, check), 'nativePath': TARGET,
                'sourceSha256': IO['digest'](original), 'sourcePacked': True, 'sourceLoose': False,
                'frames': frame_assets}
    review = IO['png_write'](HERE / 'native-preview.png', preview(decoded), check)
    if base == SOURCE:
        package, package_index, base_entries = raw_package, index, entries
    else:
        package, package_index, base_entries = FIXTURE['package'](base)
    base_entry, = [row for row in base_entries if row['path'].replace('\\', '/').lower() == TARGET]
    if entry != base_entry or READER.unpack_resource(package, base_entry) != (original, compressed_sha):
        raise ValueError('Proposed baseline already changed the victory path')
    contract = {'schemaVersion': 1, 'sourceArchiveSha256': READER.ARCHIVE_SHA256,
                'sourcePackage': {'sha256': IO['digest'](package)}, 'sourceIndex': {'sha256': IO['digest'](package_index)},
                'items': [{'nativePath': TARGET, 'sourceSha256': resource['sourceSha256'], 'sourcePacked': True,
                           'sourceLoose': False, 'sourcePackageEntry': base_entry, 'sourceCompressedSha256': compressed_sha,
                           'metadata': source}]}
    proof = IO['json_write'](directory / 'source-contract.json', contract, check)
    manifest = directory / 'manifest.json'
    IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': 'Original Guan Yu native victory',
                                'sourceContract': proof, 'route': route, 'preview': review,
                                'originalArtworkManifests': [IO['record'](path) for path in (RESULTS, TRANSITION)],
                                'items': [resource], 'nativeRuntimeVerified': False, 'userVisualAccepted': False}, check)
    return manifest, contract


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--base-data', type=Path, default=SOURCE)
    parser.add_argument('--overlay', choices=('victory-fixture-v1', 'victory-candidate-v1'), default='victory-fixture-v1')
    args = parser.parse_args()
    path, contract = build(args.base_data.resolve(), HERE / args.overlay, args.check)
    if args.fixture:
        FIXTURE['fixture'](args.base_data.resolve(), path, contract, args.check)
    print('Guan Yu Role1 victory verified: three original poses, exact native framing and seven-pixel apex.')


if __name__ == '__main__':
    main()
