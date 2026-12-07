"""Install the original Sun Wukong and Zhao Yun defeat art in the native action bank."""

import argparse
from configparser import RawConfigParser
from pathlib import Path
import re
import runpy
import struct
from zipfile import ZipFile

from PIL import Image


HERE = Path(__file__).resolve().parent
VICTORY = runpy.run_path(str(HERE.parent / 'classics-native-victories-v1/prepare.py'))
ROOT = VICTORY['ROOT']
SOURCE = VICTORY['SOURCE']
PREFIX = VICTORY['PREFIX']
IO = VICTORY['IO']
NATIVE = VICTORY['NATIVE']
READER = VICTORY['READER']
FIXTURE = VICTORY['FIXTURE']
CANVAS = VICTORY['CANVAS']
ROLES = {3: ('sun-wukong', 73, (80, 80, 80, 80)),
         4: ('zhao-yun', 76, (81, 82, 81, 82))}
GUAN_ONLY = {1: ('guan-yu', 71, (81, 81, 81, 81))}
ACTIONS = {'die': (3, 6), 'lose': (5, 8)}
REPEAT = (0, 1, 0, 1)


def indexed(root):
    package, index, entries = FIXTURE['package'](root)
    return package, index, {item['path'].replace('\\', '/').lower(): item for item in entries}


def confirmed_routes(archive, entries, target_roles):
    verified = IO['read'](HERE.parent / 'classics-native-victories-v1/routing-evidence.json')
    routes = IO['read'](VICTORY['ROUTING'])
    exe_sha = IO['digest'](archive.read(PREFIX + 'Client.exe'))
    index_sha = IO['digest'](archive.read(PREFIX + 'data/object.idx'))
    if (exe_sha, index_sha) != (routes['sourceClientSha256'], routes['sourcePackageIndexSha256']):
        raise ValueError('The audited native action route changed')
    sample = {slot['slot']: slot['id'] for slot in routes['items'][0]['enabledSlots']}
    if any(sample[action] != code for action, (_, code) in ACTIONS.items()):
        raise ValueError('The audited action codes changed')

    loose = {path.casefold().removeprefix(PREFIX.casefold()) for path in archive.namelist()
             if path.startswith(PREFIX)}
    numbers = re.compile(re.escape(PREFIX) + r'object/player/player(\d+)\.(ini|cfg)', re.I)
    numbered_ini, numbered_cfg, bindings = {}, {}, {}
    for path in archive.namelist():
        match = numbers.fullmatch(path)
        if match is None:
            continue
        role = int(match[1])
        raw = archive.read(path)
        if match[2].lower() == 'ini':
            cfg = RawConfigParser()
            cfg.read_string(raw.decode('gb18030'))
            numbered_ini[role] = (path, raw)
            bindings[role] = tuple(cfg.getint(slot, 'cloth', fallback=0) for slot in ('stand', *ACTIONS))
        else:
            if len(raw) != 532:
                raise ValueError(f'Unexpected compiled role length at {path}')
            numbered_cfg[role] = struct.unpack_from('<7I', raw, 13 * 28)

    bindings.update({role: (slots[0], *(slots[index] for index, _ in ACTIONS.values()))
                     for role, slots in numbered_cfg.items()})
    if (len(numbered_ini), len(numbered_cfg)) != (verified['numberedIniConsumersScanned'],
                                                 verified['numberedCfgConsumersScanned']):
        raise ValueError('The audited numbered role inventory changed')
    identity_cloths = {row['roleId']: (row['identity'], row['baseClothIdFromStand'], row['iniSha256'])
                       for row in verified['actions']}
    if 1 in target_roles:
        guan = IO['read'](HERE.parent / 'classics-guan-yu-native-victory-v1/routing-evidence.json')
        identity_cloths[1] = ('guan-yu', guan['baseClothIdFromStand'], guan['roleIni']['sha256'])
    confirmed = []
    for role, (identity, _, _) in target_roles.items():
        cloth, *gates = bindings[role]
        ini_path, ini_data = numbered_ini[role]
        ini_sha = IO['digest'](ini_data)
        if (identity, cloth, ini_sha) != identity_cloths[role] or role in numbered_cfg:
            raise ValueError(f'Original identity and base cloth differ for Role{role}')
        for slot, ((action, (_, code)), gate) in enumerate(zip(ACTIONS.items(), gates, strict=True), start=1):
            owners = sorted(owner for owner, values in bindings.items() if values[0] == cloth and values[slot] > 0)
            path = f'object/cloth/cloth{cloth}_{action}.img'
            gate_path = f'object/cloth/cloth{gate}_{action}.img'
            if gate != cloth + 4 or owners != [role] or path not in entries or path in loose or gate_path in entries or gate_path in loose:
                raise ValueError(f'Unconfirmed single-role action path {path}')
            confirmed.append({'roleId': role, 'identity': identity, 'iniPath': ini_path.removeprefix(PREFIX),
                              'iniSha256': ini_sha, 'baseClothId': cloth, 'configuredGate': gate,
                              'action': action, 'actionCode': code, 'resourceKey': 22 << 24 | cloth << 8 | code,
                              'nativePath': path, 'defaultConsumers': owners, 'absentGateNumberPath': gate_path})
    return {'schemaVersion': 1, 'sourceClientSha256': exe_sha, 'sourcePackageIndexSha256': index_sha,
            'sourcePackageSha256': IO['digest'](archive.read(PREFIX + 'data/object.pkg')),
            'numberedIniConsumersScanned': len(numbered_ini), 'numberedCfgConsumersScanned': len(numbered_cfg),
            'confirmedRoutes': confirmed}


def registered_picture(art, frame, floor, side):
    picture = IO['load_image'](ROOT / art['file'])
    if (picture.size != VICTORY['ART_SIZE'] or art['anchorTopLeftPx'] != list(VICTORY['ART_ROOT'])
            or IO['record'](ROOT / art['file'])['sha256'] != art['sha256']):
        raise ValueError(f'The original result artwork or root changed at {art["file"]}')
    ratio = side / picture.width
    ax, ay = (round(coordinate * ratio) for coordinate in art['anchorTopLeftPx'])
    origin = (VICTORY['NATIVE_ROOT_X'] - ax, floor - 1 - ay)
    sprite = picture.convert('RGBa').resize((side, side), Image.Resampling.LANCZOS).convert('RGBA')
    canvas = Image.new('RGBA', CANVAS)
    canvas.alpha_composite(sprite, origin)
    x, y = frame['frameOffset']
    window = (x, y, x + frame['width'], floor)
    visible = IO['alpha'](canvas, 8)['bounds']
    if (visible is None or visible[0] < x or visible[1] < y or visible[2] > window[2]
            or not floor - 2 <= visible[3] <= floor or visible[3] - visible[1] < 48):
        raise ValueError(f'Visible defeat pose clips, shrinks or floats at {art["file"]}: {visible}, {window}')
    return canvas.crop(window), {'originalPose': {key: art[key] for key in ('file', 'sha256')},
                                 'resampledOriginalCanvasWH': [side, side], 'nativeArtworkOriginXY': list(origin),
                                 'originalVisibleBoundsOnActorCanvas': visible, 'nominalFloorY': floor}


def prepare(base, output, check, live, target_roles=ROLES, art_folder=HERE):
    stock_package, stock_index, stock_entries = indexed(SOURCE)
    base_package, base_index, base_entries = indexed(base)
    with ZipFile(SOURCE / 'QQTang-Local-v1.3.4.zip') as archive:
        routes = confirmed_routes(archive, stock_entries, target_roles)
    if (IO['digest'](stock_index), IO['digest'](stock_package)) != (routes['sourcePackageIndexSha256'], routes['sourcePackageSha256']):
        raise ValueError('The extracted stock package and pinned archive differ')
    if live and IO['digest']((live / 'Client.exe').read_bytes()) != routes['sourceClientSha256']:
        raise ValueError('The target executable differs from the route evidence')
    result_art = {row['identity']: [frame for frame in row['frames'] if frame['outcome'] == 'defeat']
                  for row in IO['read'](VICTORY['RESULTS'])['characters']}
    manifests, contracts, previews, installed_payloads = [], [], [], {}
    for route in routes['confirmedRoutes']:
        role, identity, action, path = (route[k] for k in ('roleId', 'identity', 'action', 'nativePath'))
        if live:
            live_ini = live / route['iniPath']
            if (IO['digest'](live_ini.read_bytes()) != route['iniSha256'] or live_ini.with_suffix('.cfg').exists()
                    or (live / path).exists()):
                raise ValueError(f'The target role config or loose override diverged for {path}')
        _, side, floors = target_roles[role]
        original, original_compressed = READER.unpack_resource(stock_package, stock_entries[path])
        if READER.unpack_resource(base_package, base_entries[path]) != (original, original_compressed):
            raise ValueError(f'The candidate baseline unexpectedly changed {path}')
        metadata, _ = NATIVE['inspect_native'](original, metadata_only=True)
        frames = metadata['frames']
        sources = [row['encodedPixelSha256'] for row in frames]
        unique = list(dict.fromkeys(sources))
        order = tuple(unique.index(source) for source in sources)
        observed_floors = tuple(row['frameOffset'][1] + row['height'] for row in frames)
        if (metadata['directions'], metadata['declaredCanvas'], order, observed_floors) != (1, list(CANVAS), REPEAT, floors):
            raise ValueError(f'The original frame contract changed for {path}')
        poses = result_art[identity]
        if len(poses) != 2:
            raise ValueError(f'{identity} needs precisely two original defeat poses')
        prepared = {i: registered_picture(poses[phase], frame, floor, side)
                    for i, (phase, frame, floor) in enumerate(zip(REPEAT, frames, floors, strict=True))}
        payload, _, decoded = NATIVE['replace_frames'](original, {i: pair[0] for i, pair in prepared.items()})
        layout, _ = NATIVE['inspect_native'](payload, metadata_only=True)
        if IO['framing'](original, frames) != IO['framing'](payload, layout['frames']):
            raise ValueError(f'Non-pixel frame bytes changed for {path}')
        encoded = [row['encodedPixelSha256'] for row in layout['frames']]
        unique = list(dict.fromkeys(encoded))
        if tuple(unique.index(item) for item in encoded) != REPEAT:
            raise ValueError(f'Defeat phases lost their native repeat sequence at {path}')

        if action == 'die':
            installed_payloads[role] = payload
            previews.append((identity, decoded))
        elif payload != installed_payloads[role]:
            raise ValueError(f'The native defeat and loss images should remain identical for Role{role}')
        frame_rows = []
        for row, image in decoded:
            i = row['index']
            alpha = IO['measure'](image)
            decoded_bounds = alpha['8']['bounds']
            if decoded_bounds is None or decoded_bounds[3] - decoded_bounds[1] < 48:
                raise ValueError(f'Decoded artwork lost its silhouette at {path} frame {i}')
            frame_rows.append({**IO['png_write'](art_folder / identity / f'frame-{i:02}.png', image, check),
                               'index': i, **prepared[i][1], 'nativeFrameOffset': row['frameOffset'],
                               'canvasWH': list(image.size), 'decodedAlpha': alpha})
        manifests.append({**IO['write'](art_folder / Path(path).name, payload, check), 'nativePath': path,
                          'sourceSha256': IO['digest'](original), 'sourcePacked': True,
                          'sourceLoose': False, 'frames': frame_rows})
        contracts.append({'nativePath': path, 'sourceSha256': IO['digest'](original),
                          'sourcePacked': True, 'sourceLoose': False, 'sourcePackageEntry': base_entries[path],
                          'sourceCompressedSha256': original_compressed, 'metadata': metadata})

    contract = {'schemaVersion': 1, 'sourceArchiveSha256': READER.ARCHIVE_SHA256,
                'sourcePackage': {'sha256': IO['digest'](base_package)}, 'sourceIndex': {'sha256': IO['digest'](base_index)},
                'items': contracts}
    manifest = output / 'manifest.json'
    purpose = 'Install the original Guan Yu defeat art in the native action bank.' if 1 in target_roles else __doc__
    IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': purpose,
                                'sourceContract': IO['json_write'](output / 'source-contract.json', contract, check),
                                'routing': IO['json_write'](art_folder / 'routing-evidence.json', routes, check),
                                'preview': IO['png_write'](art_folder / 'preview.png',
                                                           VICTORY['preview'](previews).crop((0, 0, 808, 244 * len(previews))), check),
                                'originalArtworkManifest': IO['record'](VICTORY['RESULTS']),
                                'nativeRuntimeVerified': False, 'userVisualAccepted': False, 'items': manifests}, check)
    return manifest, contract


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--base-data', type=Path, default=SOURCE)
    parser.add_argument('--verify-client', type=Path)
    parser.add_argument('--guan-yu', action='store_true', help='prepare the separate Guan Yu art batch')
    args = parser.parse_args()
    base = args.base_data.resolve(strict=True)
    tag = 'guan-yu-defeat' if args.guan_yu else 'sun-zhao-defeat'
    art_folder = HERE.parent / 'classics-guan-yu-native-defeats-v1' if args.guan_yu else HERE
    output = art_folder / (f'{tag}-stock-v1' if base == SOURCE else f'{tag}-overlay-v1')
    roles = GUAN_ONLY if args.guan_yu else ROLES
    manifest, contract = prepare(base, output, args.check, args.verify_client, roles, art_folder)
    if args.fixture:
        FIXTURE['fixture'](base, manifest, contract, args.check)
    print(f'Defeat art: {2 * len(roles)} native resources and {8 * len(roles)} native frame positions.')


if __name__ == '__main__':
    main()
