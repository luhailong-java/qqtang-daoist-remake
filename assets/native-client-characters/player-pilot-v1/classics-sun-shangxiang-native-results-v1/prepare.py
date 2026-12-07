"""Register the original Sun Shangxiang native victory, defeat and loss artwork."""

import argparse
from configparser import RawConfigParser
from pathlib import Path
import re
import runpy
import struct
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
SHARED = runpy.run_path(str(HERE.parent / 'classics-native-defeats-v1/prepare.py'))
VICTORY, ROOT, SOURCE, IO, NATIVE, READER, FIXTURE, PREFIX, INDEXED = (
    SHARED[key] for key in ('VICTORY', 'ROOT', 'SOURCE', 'IO', 'NATIVE', 'READER', 'FIXTURE', 'PREFIX', 'indexed')
)
IDENTITY = ROOT / 'assets/characters/classics-masters-v1/sun-shangxiang/master-rgba.png'
STYLEREF = HERE.parent / 'classics-diao-xiao-native-results-v1/xiao-qiao/master.png'
CANVAS = (100, 100)
ACTIONS = {'win': (4, 10, 3), 'die': (3, 6, 4), 'lose': (5, 8, 4)}
WIN = (*range(13), 10)
DEFEAT = (13, 14, 13, 14)
ROOTS_X = (180, 494, 808, 1122, 181, 494, 808, 1121, 181, 494, 808, 1122, 180, 490, 804)
TARGET_BASE = 10801
ROLE = 8
PINNED = {
    'win': 'e247c3d09826799144a63cf5c7d6f5ee4bae99bd79eaedac476022a46e05fc4b',
    'die': '430812af98aa9f32dcd3efc87ba8a466f50f2254c3066e24e7f5288683106a32',
    'lose': '430812af98aa9f32dcd3efc87ba8a466f50f2254c3066e24e7f5288683106a32',
}


def source_route(archive, entries):
    route = IO['read'](VICTORY['ROUTING'])
    exe_hash = IO['digest'](archive.read(PREFIX + 'Client.exe'))
    index_hash = IO['digest'](archive.read(PREFIX + 'data/object.idx'))
    codes = {slot['slot']: slot['id'] for slot in route['items'][0]['enabledSlots']}
    if ((exe_hash, index_hash) != (route['sourceClientSha256'], route['sourcePackageIndexSha256'])
            or any(codes[name] != action[1] for name, action in ACTIONS.items())
            or route['scriptCryAlias']['rendererSuffix'] != 'lose'):
        raise ValueError('Pinned native action routing changed')
    role_file = re.compile(re.escape(PREFIX) + r'object/player/player(\d+)\.(ini|cfg)', re.I)
    ini, compiled, bindings, textual_roles = {}, {}, {}, {}
    loose = {name.casefold().removeprefix(PREFIX.casefold()) for name in archive.namelist()}
    for name in sorted(archive.namelist(), key=lambda item: item.casefold().endswith('.cfg')):
        match = role_file.fullmatch(name)
        if match is None:
            continue
        role, suffix = int(match[1]), match[2].casefold()
        raw = archive.read(name)
        if suffix == 'cfg':
            if len(raw) != 532:
                raise ValueError(f'Unexpected character CFG for Role{role}')
            slots = struct.unpack_from('<7I', raw, 13 * 28)
            bindings[role] = (slots[0], *(slots[slot] for slot, _, _ in ACTIONS.values()))
            compiled[role] = {'archiveMember': name, 'sha256': IO['digest'](raw)}
        else:
            cfg = RawConfigParser()
            cfg.read_string(raw.decode('gb18030'))
            ini[role] = {'archiveMember': name, 'sha256': IO['digest'](raw)}
            textual_roles[role] = tuple(cfg.getint(key, 'cloth', fallback=0) for key in ('stand', *ACTIONS))
            bindings[role] = textual_roles[role]
    identity, = [row for row in IO['read'](VICTORY['ROSTER'])['characters'] if row['plannedNativeRoleId'] == ROLE]
    if identity['slug'] != 'sun-shangxiang' or bindings[ROLE] != textual_roles[ROLE] or ROLE not in compiled or bindings[ROLE][0] != TARGET_BASE:
        raise ValueError('Role8 identity or default cloth changed')
    proofs = []
    for i, (action, (_slot, code, delta)) in enumerate(ACTIONS.items(), 1):
        gate = TARGET_BASE + delta
        path = f'object/cloth/cloth{TARGET_BASE}_{action}.img'
        gated = f'object/cloth/cloth{gate}_{action}.img'
        alternate = f'object/cloth/cloth{TARGET_BASE}_{action}_m.img'
        owners = sorted(role for role, slots in bindings.items() if slots[0] == TARGET_BASE and slots[i] > 0)
        if bindings[ROLE][i] != gate or owners != [ROLE] or path not in entries or path in loose or gated in (entries.keys() | loose):
            raise ValueError(f'Expected unique native standard cloth route for Role8 {action}')
        proofs.append({'action': action, 'code': code, 'configuredGate': gate,
                       'nativeResourceId': 22 << 24 | TARGET_BASE << 8 | code,
                       'nativePath': path, 'defaultConsumers': owners, 'absentGatePath': gated,
                       'unverifiedOptionalVariant': alternate if alternate in entries or alternate in loose else None})
    return {'schemaVersion': 1, 'roleId': ROLE, 'identity': identity['slug'], 'playerIni': ini[ROLE], 'playerCfg': compiled[ROLE],
            'defaultClothId': TARGET_BASE, 'pinnedClientExeSha256': exe_hash, 'pinnedPackageIndexSha256': index_hash,
            'iniConsumersScanned': len(ini), 'cfgConsumersScanned': len(compiled), 'actions': proofs,
            'routingSource': IO['record'](VICTORY['ROUTING']), 'standaloneCryPathVerified': False}


def source_art(check):
    atlas_path = HERE / 'master.png'
    tool_receipt = HERE / 'tool-output.txt'
    tool_file = tool_receipt.read_text(encoding='ascii').strip()
    packed_master = IO['read'](IDENTITY.with_name('master.json'))['packagedMaster']
    if IO['record'](IDENTITY) != packed_master or not re.fullmatch(r'exec-[a-f0-9-]{36}\.png', tool_file):
        raise ValueError('The original Sun Shangxiang references or generation receipt changed')
    generated = re.search(rb'c2pa\.created[^\d]{1,16}(20[\d:T.Z-]+Z)', atlas_path.read_bytes())
    if generated is None:
        raise ValueError('Generated PNG is missing its original provider timestamp')
    crops, cels = [], []
    with Image.open(atlas_path) as atlas:
        if atlas.mode != 'RGBA' or atlas.size != (1254, 1254) or atlas.getchannel('A').getextrema() != (0, 255):
            raise ValueError('The source artwork no longer matches the reviewed transparent 4 × 4 atlas')
        width, height = atlas.size
        for cell, root_x in enumerate(ROOTS_X):
            row, col = divmod(cell, 4)
            x, y = col * width // 4, row * height // 4
            tile = atlas.crop((x, y, (col + 1) * width // 4, (row + 1) * height // 4))
            painted = tile.getchannel('A').point(lambda value: max(0, min(255, round((value - 99) * 255 / 148))))
            silhouette = painted.point(lambda a: 255 if a >= 36 else 0).getbbox()
            if silhouette is None or min(*silhouette[:2], tile.width - silhouette[2], tile.height - silhouette[3]) < 2:
                raise ValueError(f'Sun Shangxiang atlas pose {cell} crosses its visible cell edge')
            tile.putalpha(painted)
            crops.append([x + silhouette[0], y + silhouette[1], x + silhouette[2], y + silhouette[3]])
            cels.append((tile.crop(silhouette), root_x - x - silhouette[0]))
    receipt = IO['json_write'](HERE/'master.png.generation.json', {
        **IO['record'](atlas_path), 'provider': 'built-in image_gen', 'actualModel': None, 'actualQuality': None,
        'submitted': {'transparentBackground': True}, 'toolOutput': tool_file,
        'generatedAt': generated[1].decode('ascii'), 'sourceCanvasWH': [width, height],
        'prompt': IO['record'](HERE/'prompt.txt'), 'receipt': IO['record'](tool_receipt),
        'references': [packed_master, IO['record'](STYLEREF)], 'cellArtworkCropsLTRB': crops,
        'contactCentersX': list(ROOTS_X), 'sourceAlphaTaper': {'zeroThrough': 99, 'opaqueFrom': 247},
    }, check)
    return cels, receipt


def register(cel, slot, target_height):
    ink, foot_x = cel
    factor = target_height / ink.height
    width = round(ink.width * factor)
    composited = ink.convert('RGBa').resize((width, target_height), Image.Resampling.LANCZOS).convert('RGBA')
    x, y = slot['frameOffset']
    bounds = (x, y, x + slot['width'], y + slot['height'])
    foot_y = bounds[3]
    origin = (49 - round(foot_x * factor), foot_y - composited.height)
    actor = Image.new('RGBA', CANVAS)
    actor.alpha_composite(composited, origin)
    visible = IO['alpha'](actor, 8)['bounds']
    if (visible is None or visible[0] < x or visible[1] < y or visible[2] > bounds[2]
            or visible[3] > foot_y or visible[3] < foot_y - 1 or visible[3] - visible[1] < 46):
        raise ValueError(f'Visible artwork clips at native frame {slot["index"]}: {visible} outside {bounds}')
    return actor.crop(bounds), {'actorOriginXY': list(origin), 'actorBoundsAtAlpha8': visible, 'soleY': foot_y,
                                'fitArtSizeWH': [width, target_height]}


def alias_indices(frames):
    aliases = {}
    return tuple(aliases.setdefault(frame['encodedPixelSha256'], i) for i, frame in enumerate(frames))


def preview(rows):
    board = Image.new('RGBA', (7 * 136, 3 * 150), '#29443c')
    draw = ImageDraw.Draw(board)
    for action, frames in rows:
        for slot, picture in frames:
            i = slot['index']
            x, y = i % 7 * 136, (i // 7 if action == 'win' else 2) * 150
            board.alpha_composite(picture, (x + 18 + slot['frameOffset'][0], y + 14 + slot['frameOffset'][1]))
            floor = 14 + slot['frameOffset'][1] + slot['height']
            draw.line((x + 22, y + floor, x + 114, y + floor), fill='#688375')
            draw.text((x + 21, y + 119), f'{action} {i:02}', fill='#f6e1b4')
    return board


def build(base, output, check):
    stock_package, _, stock_entries = INDEXED(SOURCE)
    base_package, base_index, base_entries = INDEXED(base)
    with ZipFile(SOURCE/'QQTang-Local-v1.3.4.zip') as archive:
        route = source_route(archive, stock_entries)
        if IO['digest'](stock_package) != IO['digest'](archive.read(PREFIX+'data/object.pkg')):
            raise ValueError('The extracted source package differs from the pinned archive')
    cels, source = source_art(check)
    rows, packed, contracts, reviews = [], {}, [], []
    for proof in route['actions']:
        action, name = proof['action'], proof['nativePath']
        native, compressed = READER.unpack_resource(stock_package, stock_entries[name])
        if IO['digest'](native) != PINNED[action] or READER.unpack_resource(base_package, base_entries[name]) != (native, compressed):
            raise ValueError(f'{name} differs from the pinned and unchanged bank')
        original, _ = NATIVE['inspect_native'](native, metadata_only=True)
        frames = original['frames']
        order = WIN if action == 'win' else DEFEAT
        alias_refs = (*range(13), 10) if action == 'win' else (0, 1, 0, 1)
        if original['declaredCanvas'] != list(CANVAS) or original['directions'] != 1 or alias_indices(frames) != alias_refs:
            raise ValueError(f'{name} native canvas or pose repetition changed')
        action_height = 53 if action == 'win' else 56
        art = {i: register(cels[cell], slot, min(slot['height'] - 1, action_height))
               for i, (cell, slot) in enumerate(zip(order, frames, strict=True))}
        replacement, shape, out = NATIVE['replace_frames'](native, {i: pair[0] for i, pair in art.items()})
        if IO['framing'](native, frames) != IO['framing'](replacement, shape['frames']) or alias_indices(shape['frames']) != alias_refs:
            raise ValueError(f'{name} encoded geometry, metadata or aliases changed')
        packed[action] = replacement
        if action != 'lose':
            reviews.append((action, out))
        individual = []
        for slot, picture in out:
            i = slot['index']
            visible = IO['measure'](picture)
            if visible['8']['bounds'][3] < picture.height - 1:
                raise ValueError(f'{name} encoded sprite floats at frame {i}')
            individual.append({**IO['png_write'](HERE/action/f'{i:02}.png', picture, check), 'index': i,
                               'originalArtworkCell': order[i], 'nativeOffset': slot['frameOffset'],
                               'nativeFrameSizeWH': list(picture.size), 'decodedAlpha': visible, **art[i][1]})
        definition = {'nativePath': name, 'sourcePacked': True, 'sourceLoose': False, 'sourceSha256': PINNED[action]}
        rows.append({**definition, **IO['write'](HERE/Path(name).name, replacement, check), 'frames': individual})
        contracts.append({**definition, 'sourcePackageEntry': base_entries[name], 'sourceCompressedSha256': compressed,
                          'metadata': original})
    if packed['die'] != packed['lose']:
        raise ValueError('Original identical die and lose banks no longer match')
    contract = {'schemaVersion': 1, 'sourceArchiveSha256': READER.ARCHIVE_SHA256,
                'sourcePackage': {'sha256': IO['digest'](base_package)}, 'sourceIndex': {'sha256': IO['digest'](base_index)},
                'items': contracts}
    manifest = output/'manifest.json'
    IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': __doc__, 'items': rows,
        'sourceContract': IO['json_write'](output/'source-contract.json', contract, check),
        'route': IO['json_write'](HERE/'routing-evidence.json', route, check),
        'originalAtlas': source, 'preview': IO['png_write'](HERE/'preview.png', preview(reviews), check),
        'nativeRuntimeVerified': False, 'userVisualAccepted': False}, check)
    return manifest, contract


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('--check', action='store_true')
    args.add_argument('--fixture', action='store_true')
    args.add_argument('--base-data', type=Path, default=SOURCE)
    flags = args.parse_args()
    base = flags.base_data.resolve()
    output = HERE / ('stock-overlay' if base == SOURCE else 'patched-overlay')
    manifest, data = build(base, output, flags.check)
    if flags.fixture:
        FIXTURE['fixture'](base, manifest, data, flags.check)
    print('Verified Role8 victory, defeat and loss: 3 native files, 22 source frame positions.')


if __name__ == '__main__':
    main()
