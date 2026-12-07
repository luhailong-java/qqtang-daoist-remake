"""Register the original Sun Wukong and Zhao Yun victory poses in the native action bank."""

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
PREFIX = 'QQTang-Local/runtime/client-patched/'
RESULTS = ART / 'classics-result-poses-v1/manifest.json'
ROSTER = ART / 'classics-masters-v1/roster.json'
ROUTING = HERE.parent / 'classics-native-cloth-action-routing-v1/routing-evidence.json'
IO = runpy.run_path(str(ROOT / 'assets/maps/spring-native-tutorial-bun-completion-v1/standing/native_frame_codec.py'))
FIXTURE = runpy.run_path(str(ROOT / 'assets/maps/spring-native-exploration-jade-tree-16110-v1/prepare.py'))
NATIVE = IO['NATIVE']
READER = NATIVE['reader']
ROLES = {3: ('sun-wukong', (0, 1, 2, 1, 2), (80, 80, 80, 80, 80)),
         4: ('zhao-yun', (0, 1, 2), (81, 81, 77))}
CANVAS = (100, 100)
ART_SIZE = (256, 256)
ART_ROOT = (128, 224)
SCALED_SIZE = (76, 76)
NATIVE_ROOT_X = 49


def source_actions(archive, entries):
    route = IO['read'](ROUTING)
    exe = archive.read(f'{PREFIX}Client.exe')
    index = archive.read(f'{PREFIX}data/object.idx')
    if (IO['digest'](exe) != route['sourceClientSha256'] or IO['digest'](index) != route['sourcePackageIndexSha256']
            or route['clothType'] != 22 or route['filenameFormat'] != 'object/cloth/cloth<standClothId>_<nativeAction>.img'):
        raise ValueError('Pinned native cloth route changed')

    numbered = re.compile(re.escape(PREFIX) + r'object/player/player(\d+)\.(ini|cfg)', re.I)
    archive_paths = {path.casefold().removeprefix(PREFIX.casefold()) for path in archive.namelist()}
    configs, compiled, ini_sha = {}, {}, {}
    for member in archive.namelist():
        match = numbered.fullmatch(member)
        if match is None:
            continue
        role = int(match[1])
        raw = archive.read(member)
        if match[2].lower() == 'cfg':
            if len(raw) != 532:
                raise ValueError(f'Unexpected native CFG size for Role{role}')
            stand, _, _, _, win, _, _ = struct.unpack_from('<7I', raw, 13 * 28)
            compiled[role] = (stand, win)
        else:
            cfg = RawConfigParser()
            cfg.read_string(raw.decode('gb18030'))
            configs[role] = cfg
            ini_sha[role] = IO['digest'](raw)

    consumers = {role: (cfg.getint('stand', 'cloth', fallback=0), cfg.getint('win', 'cloth', fallback=0))
                 for role, cfg in configs.items()} | compiled
    identity_by_role = {row['plannedNativeRoleId']: row['slug'] for row in IO['read'](ROSTER)['characters']}
    actions = []
    for role, (identity, _, _) in ROLES.items():
        cloth, gate = consumers[role]
        path = f'object/cloth/cloth{cloth}_win.img'
        lookalike = f'object/cloth/cloth{gate}_win.img'
        alternate = f'object/cloth/cloth{cloth}_win_m.img'
        owners = sorted(r for r, (base, win) in consumers.items() if base == cloth and win > 0)
        if (identity_by_role[role] != identity or role in compiled or owners != [role] or cloth != 10001 + role * 100
                or gate != cloth + 3 or dict(configs[role]['win']) != {'cloth': str(gate)}
                or path not in entries or path in archive_paths or lookalike in (entries.keys() | archive_paths)
                or alternate not in entries):
            raise ValueError(f'Role{role} is not the sole confirmed consumer of {path}')
        actions.append({'roleId': role, 'identity': identity, 'iniSha256': ini_sha[role], 'baseClothIdFromStand': cloth,
                        'configuredWinGate': gate, 'nativeActionCode': 10, 'nativeResourceId': 22 << 24 | cloth << 8 | 10,
                        'nativePath': path, 'defaultConsumers': owners, 'absentGateNumberPath': lookalike,
                        'unverifiedOptionalVariant': alternate})
    return {'schemaVersion': 1, 'roster': IO['record'](ROSTER), 'clothRouting': IO['record'](ROUTING),
            'sourceClientSha256': IO['digest'](exe), 'sourcePackageIndexSha256': IO['digest'](index),
            'sourcePackageSha256': IO['digest'](archive.read(f'{PREFIX}data/object.pkg')),
            'numberedIniConsumersScanned': len(configs), 'numberedCfgConsumersScanned': len(compiled), 'actions': actions}


def original_poses(identity):
    transition = ART / f'classics-{identity}-result-transitions-v1/manifest.json'
    results, = [row for row in IO['read'](RESULTS)['characters'] if row['identity'] == identity]
    first, last = [row for row in results['frames'] if row['outcome'] == 'victory']
    mid, = [row for row in IO['read'](transition)['frames'] if row['outcome'] == 'victory']
    poses = (first, mid, last)
    for row in poses:
        if row['anchorTopLeftPx'] != list(ART_ROOT) or IO['record'](ROOT / row['file'])['sha256'] != row['sha256']:
            raise ValueError(f'Original artwork changed: {row["file"]}')
    return poses, transition


def register(art, frame, floor):
    picture = IO['load_image'](ROOT / art['file'])
    if picture.size != ART_SIZE:
        raise ValueError(f'Original artwork has unexpected geometry: {art["file"]}')
    x, y = frame['frameOffset']
    window = (x, y, x + frame['width'], y + frame['height'])
    scale = SCALED_SIZE[0] / ART_SIZE[0]
    origin = (NATIVE_ROOT_X - round(ART_ROOT[0] * scale), floor - 1 - round(ART_ROOT[1] * scale))
    scaled = picture.convert('RGBa').resize(SCALED_SIZE, Image.Resampling.LANCZOS).convert('RGBA')
    canvas = Image.new('RGBA', CANVAS)
    canvas.alpha_composite(scaled, origin)
    bbox = IO['alpha'](canvas, 8)['bounds']
    if bbox is None or bbox[0] < x or bbox[1] < y or bbox[2] > window[2] or bbox[3] > floor:
        raise ValueError(f'Native action window clips the artwork: {art["file"]}: {bbox}, {window}')
    return canvas.crop(window), {'originalPose': {key: art[key] for key in ('file', 'sha256')},
                                 'nativeArtworkOriginXY': list(origin), 'nominalBottomY': floor,
                                 'actorCanvasAlpha1Bounds': list(canvas.getchannel('A').getbbox()),
                                 'actorCanvasAlpha8Bounds': bbox}


def preview(rows):
    board = Image.new('RGBA', (1010, 488), '#29463d')
    draw = ImageDraw.Draw(board)
    for line, (identity, frames) in enumerate(rows):
        for index, (frame, image) in enumerate(frames):
            logical = Image.new('RGBA', CANVAS)
            logical.alpha_composite(image, tuple(frame['frameOffset']))
            x, y = index * 202, line * 244
            board.alpha_composite(logical.resize((200, 200), Image.Resampling.NEAREST), (x + 1, y + 17))
            floor = frame['frameOffset'][1] + frame['height']
            draw.line((x + 18, y + 17 + 2 * floor, x + 184, y + 17 + 2 * floor), fill='#708173')
            draw.text((x + 18, y + 12), f'{identity}  {index + 1}', fill='#faf0ce')
            draw.text((x + 18, y + 220), f'{image.width}x{image.height} at {tuple(frame["frameOffset"])}', fill='#faf0ce')
    return board


def build(base, output, check):
    source_package, source_index, source_entries = FIXTURE['package'](SOURCE)
    source_entries = {row['path'].replace('\\', '/').lower(): row for row in source_entries}
    with ZipFile(SOURCE / 'QQTang-Local-v1.3.4.zip') as archive:
        route = source_actions(archive, source_entries)
    if (IO['digest'](source_index), IO['digest'](source_package)) != (route['sourcePackageIndexSha256'], route['sourcePackageSha256']):
        raise ValueError('Extracted source package differs from the pinned archive')

    raw_pkg, package_index, entries = FIXTURE['package'](base)
    entries = {row['path'].replace('\\', '/').lower(): row for row in entries}
    manifest_items, contract_items, review = [], [], []
    source_art = [IO['record'](RESULTS)]
    for action in route['actions']:
        role, identity, path = action['roleId'], action['identity'], action['nativePath']
        _, order, floors = ROLES[role]
        poses, transition = original_poses(identity)
        source_art.append(IO['record'](transition))
        original, compressed = READER.unpack_resource(source_package, source_entries[path])
        if READER.unpack_resource(raw_pkg, entries[path]) != (original, compressed):
            raise ValueError(f'Proposed baseline already changed {path}')
        metadata, _ = NATIVE['inspect_native'](original, metadata_only=True)
        frames = metadata['frames']
        floor_observed = tuple(frame['frameOffset'][1] + frame['height'] for frame in frames)
        unique = list(dict.fromkeys(frame['encodedPixelSha256'] for frame in frames))
        source_order = tuple(unique.index(frame['encodedPixelSha256']) for frame in frames)
        if (metadata['directions'], metadata['declaredCanvas'], floor_observed, source_order) != (1, list(CANVAS), floors, order):
            raise ValueError(f'Unexpected victory geometry or repeat sequence for Role{role}')
        prepared = {i: register(poses[phase], frame, floor)
                    for i, (phase, frame, floor) in enumerate(zip(order, frames, floors, strict=True))}
        payload, layout, decoded = NATIVE['replace_frames'](original, {i: pair[0] for i, pair in prepared.items()})
        if IO['framing'](original, frames) != IO['framing'](payload, layout['frames']):
            raise ValueError(f'Non-pixel bytes changed for Role{role}')
        encoded = {row['index']: row['encodedPixelSha256'] for row in layout['frames']}
        if tuple(list(dict.fromkeys(encoded.values())).index(encoded[i]) for i in range(len(order))) != order:
            raise ValueError(f'Native encoding changed distinct or repeated phases for Role{role}')

        files = []
        for row, image in decoded:
            i = row['index']
            alpha = IO['measure'](image)
            visible = alpha['8']['bounds']
            if visible is None or visible[3] - visible[1] < 48 or row['frameOffset'][1] + visible[3] < floors[i] - 3:
                raise ValueError(f'Native art is unexpectedly short or floating: Role{role} frame {i}, {visible}')
            files.append({**IO['png_write'](HERE / identity / f'frame-{i:02}.png', image, check), 'index': i,
                          **prepared[i][1], 'nativeFrameOffset': row['frameOffset'], 'canvasWH': list(image.size),
                          'decodedAlpha': alpha})
        manifest_items.append({**IO['write'](HERE / Path(path).name, payload, check), 'nativePath': path,
                               'sourceSha256': IO['digest'](original), 'sourcePacked': True,
                               'sourceLoose': False, 'frames': files})
        contract_items.append({'nativePath': path, 'sourceSha256': IO['digest'](original), 'sourcePacked': True,
                               'sourceLoose': False, 'sourcePackageEntry': entries[path], 'sourceCompressedSha256': compressed,
                               'metadata': metadata})
        review.append((identity, decoded))

    contract = {'schemaVersion': 1, 'sourceArchiveSha256': READER.ARCHIVE_SHA256,
                'sourcePackage': {'sha256': IO['digest'](raw_pkg)}, 'sourceIndex': {'sha256': IO['digest'](package_index)},
                'items': contract_items}
    manifest = output / 'manifest.json'
    IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': __doc__,
                                'sourceContract': IO['json_write'](output / 'source-contract.json', contract, check),
                                'route': IO['json_write'](HERE / 'routing-evidence.json', route, check),
                                'preview': IO['png_write'](HERE / 'preview.png', preview(review), check),
                                'originalArtSource': 'existing', 'originalArtworkManifests': source_art,
                                'originalCanvasWH': list(ART_SIZE), 'resampledCanvasWH': list(SCALED_SIZE),
                                'nativeRuntimeVerified': False, 'userVisualAccepted': False, 'items': manifest_items}, check)
    return manifest, contract


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--base-data', type=Path, default=SOURCE)
    parser.add_argument('--overlay', choices=('stock-overlay', 'patched-overlay'), default='stock-overlay')
    args = parser.parse_args()
    if (args.base_data.resolve() == SOURCE) != (args.overlay == 'stock-overlay'):
        parser.error('Select --overlay patched-overlay with an explicit patched --base-data directory')
    manifest, contract = build(args.base_data.resolve(), HERE / args.overlay, args.check)
    if args.fixture:
        FIXTURE['fixture'](args.base_data.resolve(), manifest, contract, args.check)
    print('Sun Wukong and Zhao Yun victory verified: 2 action resources, 8 native frame positions.')


if __name__ == '__main__':
    main()
