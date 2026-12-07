"""Fit the original Lingzhi Cap Elder into the exclusive native Role68 slots."""

import argparse
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SILK = runpy.run_path(str(HERE.parent / 'spring-native-silk-doll-role28-v1/prepare.py'))
AUDIT, FIT, IO = (SILK[key] for key in ('AUDIT', 'FIT', 'IO'))
NATIVE, READER, ORIGINAL = (SILK[key] for key in ('NATIVE', 'READER', 'ORIGINAL'))
ROLE, NPC, MAP = 68, 30006, 1603
ROLE_FILE = 'object/player/player68.ini'
MAP_FILE = 'config/battlefield_map1603.dat'
DIRECTION_ORDER = SILK['DIRECTIONS']
MOTION = {'stand': (1, 6), 'walk': (4, 24)}
PATHS = {action: f'object/cloth/cloth16801_{action}.img' for action in MOTION}
ATLAS_REFERENCES = {
    'frontal-gait': 'assets/creatures/spring-native-jade-book-chest-role73-v1/movement-master.png',
    'profile-gait': 'assets/creatures/spring-native-jade-book-chest-role73-v1/side-opposite-master.png',
    'left-gait': 'assets/creatures/spring-native-jade-book-chest-role73-v1/side-opposite-master.png',
    'idle': 'assets/creatures/spring-native-jade-book-chest-role73-v1/movement-master.png',
}
IDENTITY = 'assets/maps/exploration/creatures/boss-extension/30006-master-v1.png'
ATLAS_COUNTS = {'frontal-gait': 6, 'profile-gait': 6, 'left-gait': 3, 'idle': 3}
WALK_VIEWS = {'right': ('profile-gait', 0), 'up': ('frontal-gait', 1),
              'left': ('left-gait', 0), 'down': ('frontal-gait', 0)}
WALK_ROWS = (0, 1, 1, 0, 2, 2)
REAR_ROWS = (0, 1, 2)
WALK_ROLL = (0, 0, 2, -1, 0, -2)
IDLE_CELS = (0, 2, 1, 0, 2, 1)
IDLE_ROLL = (0, 0, 0, -1, 1, 2)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify_client(client, pinned, map_size):
    require(IO['digest']((client / ROLE_FILE).read_bytes()) == pinned[ROLE_FILE],
            f'Client route differs: {ROLE_FILE}')
    jar = IO['read'](HERE.parent / 'spring-native-jar-map-binding-v1/binding.json')
    require(jar['mapId'] == MAP and jar['originalMapSha256'] == pinned[MAP_FILE]
            and jar['gameCfgSize'] == map_size, 'The known Jar binding no longer matches fixed map 1603')
    raw_map = (client / MAP_FILE).read_bytes()
    require(IO['digest'](raw_map) in {pinned[MAP_FILE], jar['authoredBindingSha256']},
            f'Client route differs: {MAP_FILE}')
    config = AUDIT['read_ini']((client / 'config/GameCFG.ini').read_bytes())
    require(config.getint(f'battlefield_map{MAP}', 'mapCfgSize') == map_size,
            f'Client map size differs: {MAP_FILE}')
    target = [row for row in AUDIT['map_records'](raw_map, map_size) if row[0] == NPC or row[1] == ROLE]
    require(target == [(NPC, ROLE, True)], 'Client role is no longer the map 1603 boss NPC30006')
    for key in (*PATHS.values(), ROLE_FILE.removesuffix('.ini') + '.cfg'):
        require(not (client / key).exists(), f'Client has a loose shadow: {key}')


def capture(client):
    audit_path = SILK['AUDIT_DIR'] / 'evidence.json'
    audit = AUDIT['capture']()
    require(audit_path.read_bytes() == AUDIT['serialize'](audit).encode(), 'Fixed NPC audit differs')
    target = [row for row in audit['placements'] if row[1] == NPC or row[2] == ROLE]
    require(target == [[MAP, NPC, ROLE, 1, 1]], 'Role68 is no longer exclusive to NPC30006')
    sources = {row['nativePath']: row for row in audit['resources'] if ROLE in row['roles']}
    require(set(sources) == set(PATHS.values()) and
            all(row['roles'] == [ROLE] and not row['otherIniRoles'] and row['archiveLocation'] == 'object.pkg'
                and row['route'] == 'placed-role-ini' and row['bossPlacementsUnderBoundRoles'] == 1
                for row in sources.values()), 'Native action route is shared or changed')
    with ZipFile(AUDIT['ARCHIVE']) as archive:
        members = {name[len(AUDIT['PREFIX']):].casefold(): name for name in archive.namelist()
                   if name.startswith(AUDIT['PREFIX'])}
        pinned = {key: IO['digest'](archive.read(members[key])) for key in (ROLE_FILE, MAP_FILE)}
    if client:
        map_size = next(item['declaredBytes'] for item in audit['maps'] if item['mapId'] == MAP)
        verify_client(client, pinned, map_size)
    geometry = IO['capture'](PATHS.values())
    data, _, rows = FIT['package'](ORIGINAL)
    entries = SILK['entries_by_path'](rows)
    fixed = {}
    for action, path in PATHS.items():
        entry = entries[path]
        raw, compressed = READER.unpack_resource(data, entry)
        metadata, _ = NATIVE['inspect_native'](raw, metadata_only=True)
        source = sources[path]
        require(IO['digest'](raw) == source['sha256'] and
                (metadata['directions'], metadata['frameCount']) == MOTION[action] and
                metadata['declaredCanvas'] == source['canvas'] and metadata['version'] == 65536 and
                not metadata['trailingByteLength'] and
                all(not frame['empty'] and frame['pixelMode'] == 3 for frame in metadata['frames']),
                f'Native frame contract differs: {path}')
        geometry['resources'][path]['sourcePixelAlias'] = SILK['aliases'](metadata)
        fixed[action] = entry, raw, compressed, metadata
    geometry.update({'schemaVersion': 1, 'mapId': MAP, 'npcId': NPC, 'imageId': ROLE, 'placements': 1,
                     'fixedFiles': pinned, 'routeEvidence': IO['record'](audit_path),
                     'directionOrder': DIRECTION_ORDER, 'trueBossPlacements': 1, 'runtimeFrameDelayMs': None})
    return geometry, fixed


def read_art():
    spec = IO['read'](HERE / 'source-cells.json')
    art = {}
    for name, count in ATLAS_COUNTS.items():
        path = HERE / f'{name}-master.png'
        generation = path.with_name(f'{path.name}.generation.json')
        sheet, receipt = IO['load_image'](path), IO['read'](generation)
        source = IO['record'](path)
        lowest_alpha, peak_alpha = sheet.getchannel('A').getextrema()
        require(source['sha256'] == receipt['sha256'] and len(spec[name]) == count and
                lowest_alpha == 0 and peak_alpha >= 250 and
                [lowest_alpha, peak_alpha] == receipt['alphaExtrema'],
                f'Original atlas or crop count differs: {path}')
        inputs = {ref['file'] for ref in receipt['references']}
        require({IDENTITY, ATLAS_REFERENCES[name]} <= inputs and
                all(ref['actuallyAttached'] and IO['record'](ROOT / ref['file'])['sha256'] == ref['sha256']
                    for ref in receipt['references']) and
                IO['record'](ROOT / receipt['prompt'])['sha256'] == receipt['promptSHA256'],
                f'The exact identity or style input changed: {path}')
        cells = []
        for region in spec[name]:
            cel = sheet.crop(region)
            bounds = IO['alpha'](cel, 32)['bounds']
            require(bounds and min(bounds[0], bounds[1], cel.width - bounds[2], cel.height - bounds[3]) >= 1,
                    f'Atlas cell crosses a boundary: {path} region {region}')
            cells.append((cel.crop(bounds), {'art': source, 'generation': IO['record'](generation),
                                          'sourceCell': region, 'trimInCell': bounds}))
        art[name] = cells
    return art


def source_cel(art, action, index):
    if action == 'stand':
        name, cell, roll = 'idle', IDLE_CELS[index], IDLE_ROLL[index]
    else:
        facing, phase = divmod(index, 6)
        direction = DIRECTION_ORDER[facing]
        name, column = WALK_VIEWS[direction]
        if direction == 'up':
            # The stock rear cycle repeats the same three encoded cels.
            cell, roll = 2 * REAR_ROWS[phase % 3] + column, 0
        elif direction == 'left':
            cell, roll = WALK_ROWS[phase], WALK_ROLL[phase]
        else:
            cell, roll = 2 * WALK_ROWS[phase] + column, WALK_ROLL[phase]
    painted, trace = art[name][cell]
    if roll:
        rotation = painted.rotate(roll, expand=True, resample=Image.Resampling.BICUBIC)
        painted = rotation.crop(IO['alpha'](rotation, 32)['bounds'])
    return painted, {'atlas': name, 'cellIndex': cell, 'rollDegrees': roll, **trace}


def render_review(composed):
    groups = (('stand', range(6)), *(('walk', range(start, start + 6)) for start in range(0, 24, 6)))
    step_x, step_y = 100, 110
    canvas = Image.new('RGBA', (6 * step_x, len(groups) * step_y), '#263b35')
    labels = ImageDraw.Draw(canvas)
    for row, (action, indices) in enumerate(groups):
        for col, index in enumerate(indices):
            picture, offset = composed[action, index]
            x, y = col * step_x, row * step_y
            canvas.alpha_composite(picture, (x + offset[0], y + offset[1]))
            labels.text((x + 8, y + 94), f'{action} {index:02d}', fill='#f2debf')
    return canvas


def build(geometry, fixed, check):
    art = read_art()
    items, sources, evidence, composed = [], [], [], {}
    for action, path in PATHS.items():
        entry, original, stream, metadata = fixed[action]
        window = geometry['resources'][path]
        aliases = window['sourcePixelAlias']
        samples = [NATIVE['decode_native_frame'](original, frame) for frame in metadata['frames']]
        drafts, traces = {}, {}
        for index in sorted(set(aliases)):
            cel, traces[index] = source_cel(art, action, index)
            placed = SILK['place_art'](cel, samples[index])
            drafts[index] = SILK['alpha_budget'](placed, samples[index])
        packed, preview = IO['encode'](window, {index: drafts[alias] for index, alias in enumerate(aliases)})
        decoded, _ = NATIVE['inspect_native'](packed, metadata_only=True)
        require(SILK['aliases'](decoded) == aliases, f'Repeated phase structure differs: {path}')
        files, frames = [], []
        for index, picture in enumerate(preview):
            frame = window['frames'][index]
            require(decoded['frames'][index]['encodedPixelSha256'] != frame['payloadSha256'],
                    f'Original graphics remain: {path} frame {index}')
            alpha = SILK['check_alpha'](path, index, samples[index], picture)
            png = IO['png_write'](HERE / 'frames' / action / f'frame-{index:02d}.png', picture, check)
            files.append({'index': index, **png})
            composed[action, index] = picture, frame['offset']
            frames.append({'index': index, 'offset': frame['offset'], 'size': frame['size'],
                           'sourceAlias': aliases[index], 'registeredAlpha': alpha, **traces[aliases[index]]})
        info = {'nativePath': path, 'sourceSha256': IO['digest'](original), 'sourcePacked': True, 'sourceLoose': False}
        payload = IO['write'](HERE / 'native' / Path(path).name, packed, check)
        items.append({**info, **payload, 'frames': files})
        sources.append({**info, 'sourcePackageEntry': entry, 'sourceCompressedSha256': stream, 'metadata': metadata})
        evidence.append({'nativePath': path, 'frames': frames})
    review = IO['png_write'](HERE / 'native-contact.png', render_review(composed), check)
    derivations = IO['json_write'](HERE / 'render-evidence.json', {'schemaVersion': 1, 'items': evidence}, check)
    IO['json_write'](HERE / 'manifest.json',
                     {'schemaVersion': 1, 'mapId': MAP, 'npcId': NPC, 'imageId': ROLE, 'items': items,
                      'geometry': IO['record'](HERE / 'source-geometry.json'), 'review': review,
                      'renderEvidence': derivations, 'nativeRuntimeVerified': False, 'userVisualAccepted': False},
                     check)
    return items, sources


def overlay(base, folder, items, sources, check, *, purpose='Original Lingzhi Cap Elder NPC30006'):
    data, index, rows = FIT['package'](base)
    entries = SILK['entries_by_path'](rows)
    for source in sources:
        path = source['nativePath']
        entry = entries[path]
        raw, stream = READER.unpack_resource(data, entry)
        require(entry == source['sourcePackageEntry'] and IO['digest'](raw) == source['sourceSha256'] and
                stream == source['sourceCompressedSha256'], f'Selected original slot differs: {path}')
    contract = {'schemaVersion': 1, 'sourceArchiveSha256': AUDIT['ARCHIVE_SHA256'],
                'sourcePackage': {'sha256': IO['digest'](data)}, 'sourceIndex': {'sha256': IO['digest'](index)},
                'items': sources}
    proof = IO['json_write'](folder / 'source-contract.json', contract, check)
    manifest = folder / 'manifest.json'
    IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': purpose,
                               'sourceContract': proof, 'items': items}, check)
    return manifest, contract


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify-client', type=Path)
    parser.add_argument('--base-data', type=Path, default=ORIGINAL)
    parser.add_argument('--overlay', choices=('lingzhi-elder-role68-fixture-v1', 'lingzhi-elder-role68-live-v1'),
                        default='lingzhi-elder-role68-fixture-v1')
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    geometry, fixed = capture(args.verify_client)
    IO['json_write'](HERE / 'source-geometry.json', geometry, args.check)
    items, sources = build(geometry, fixed, args.check)
    manifest, contract = overlay(args.base_data, HERE / args.overlay, items, sources, args.check)
    if args.fixture:
        FIT['UTIL']['fixture'](args.base_data, manifest, contract, args.check)
    print('Lingzhi Cap Elder NPC30006 verified across two packed resources and 30 native positions.')


if __name__ == '__main__':
    main()
