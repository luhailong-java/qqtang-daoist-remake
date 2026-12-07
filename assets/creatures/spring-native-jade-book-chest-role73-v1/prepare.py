"""Fit the original Jade Book Chest Warden into the exclusive native Role73 slots."""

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
ROLE, NPC, MAP = 73, 30012, 1605
ROLE_FILE = 'object/player/player73.ini'
MAP_FILE = 'config/battlefield_map1605.dat'
DIRECTION_ORDER = SILK['DIRECTIONS']
MOTION = {'stand': (1, 6), 'walk': (4, 24), 'die': (1, 8)}
PATHS = {action: f'object/cloth/cloth17301_{action}.img' for action in MOTION}
ATLAS_REFERENCES = {
    'movement': 'assets/creatures/spring-native-jade-seal-role30-v1/movement-master.png',
    'retreat': 'assets/creatures/spring-native-jade-seal-role30-v1/effects-master.png',
    'side-opposite': 'assets/creatures/spring-native-jade-seal-role30-v1/movement-master.png',
    'front-opposite': 'assets/creatures/spring-native-jade-seal-role30-v1/movement-master.png',
}
IDENTITY = 'assets/maps/exploration/creatures/boss-extension/30012-master-v1.png'
ATLAS_COUNTS = {'movement': 12, 'retreat': 8, 'side-opposite': 2, 'front-opposite': 1}
COUNTERSTEP = {0: ('side-opposite', 0), 2: ('side-opposite', 1), 3: ('front-opposite', 0)}
WALK_ROWS = (0, 1, 1, 0, 2, 2)
IDLE_ROLL = (0, 1, 2, 0, -1, -2)
WALK_ROLL = (0, 0, 3, 1, 0, -3)
RETREAT_CELS = (0, 1, 2, 1, 3, 5, 6, 7)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def capture(client):
    audit_path = SILK['AUDIT_DIR'] / 'evidence.json'
    audit = AUDIT['capture']()
    require(audit_path.read_bytes() == AUDIT['serialize'](audit).encode(), 'Fixed NPC audit differs')
    target = [row for row in audit['placements'] if row[1] == NPC or row[2] == ROLE]
    require(target == [[MAP, NPC, ROLE, 1, 1]], 'Role73 is no longer exclusive to NPC30012')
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
        for key, digest in pinned.items():
            require(IO['digest']((client / key).read_bytes()) == digest, f'Client route differs: {key}')
        for key in (*PATHS.values(), ROLE_FILE.removesuffix('.ini') + '.cfg'):
            require(not (client / key).exists(), f'Client has a loose shadow: {key}')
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
        require(source['sha256'] == receipt['sha256'] and len(spec[name]) == count and
                sheet.getchannel('A').getextrema() == (0, 255),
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
    name = 'movement'
    roll = 0
    if action == 'stand':
        cell, roll = 3, IDLE_ROLL[index]
    elif action == 'walk':
        facing, phase = divmod(index, 6)
        cell, roll = 4 * WALK_ROWS[phase] + facing, WALK_ROLL[phase]
        if phase >= 4:
            name, cell = COUNTERSTEP.get(facing, (name, cell))
    else:
        name, cell = 'retreat', RETREAT_CELS[index]
    painted, trace = art[name][cell]
    if roll:
        rotation = painted.rotate(roll, expand=True, resample=Image.Resampling.BICUBIC)
        painted = rotation.crop(IO['alpha'](rotation, 32)['bounds'])
    return painted, {'atlas': name, 'cellIndex': cell, 'rollDegrees': roll, **trace}


def place_retreat(picture, frame_size, recoil_size, index):
    placed = Image.new('RGBA', frame_size)
    width, height = frame_size
    if index < 4:
        # Scale the three paintings as a group, retaining the crouch
        # and knee drop under a stable footline.
        size = tuple(min(limit, max(1, round(length * limit / recoil)))
                     for length, limit, recoil in zip(picture.size, frame_size, recoil_size, strict=True))
    else:
        # Jade fragments inherit the size of their original effect window.
        # Keep the painted gaps between fragments when encoding the pixels.
        scale = min(width / picture.width, height / picture.height)
        size = tuple(max(1, round(length * scale)) for length in picture.size)
    sprite = picture.convert('RGBa').resize(size, Image.Resampling.LANCZOS).convert('RGBA')
    top = height - size[1] if index < 5 else (height - size[1]) // 2
    placed.paste(sprite, ((width - size[0]) // 2, top))
    return placed


def render_review(composed):
    groups = (('stand', range(6)), ('walk', range(12)), ('walk', range(12, 24)), ('die', range(8)))
    step_x, step_y = 100, 125
    canvas = Image.new('RGBA', (12 * step_x, len(groups) * step_y), '#263b35')
    labels = ImageDraw.Draw(canvas)
    for row, (action, indices) in enumerate(groups):
        for col, index in enumerate(indices):
            picture, offset = composed[action, index]
            x, y = col * step_x, row * step_y
            canvas.alpha_composite(picture, (x + offset[0], y + offset[1]))
            labels.text((x + 8, y + 105), f'{action} {index:02d}', fill='#f2debf')
    return canvas


def build(geometry, fixed, check):
    art = read_art()
    items, sources, evidence, composed = [], [], [], {}
    recoil_size = art['retreat'][0][0].size
    for action, path in PATHS.items():
        entry, original, stream, metadata = fixed[action]
        window = geometry['resources'][path]
        aliases = window['sourcePixelAlias']
        samples = [NATIVE['decode_native_frame'](original, frame) for frame in metadata['frames']]
        drafts, traces = {}, {}
        for index in sorted(set(aliases)):
            cel, traces[index] = source_cel(art, action, index)
            if action == 'die':
                drafts[index] = place_retreat(cel, samples[index].size, recoil_size, index)
            else:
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
            if action == 'die':
                alpha = IO['measure'](picture)
                require(alpha['8']['visiblePixels'] > 0, f'Authored retreat effect is empty: {index}')
            else:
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


def overlay(base, folder, items, sources, check):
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
    IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': 'Original Jade Book Chest Warden NPC30012',
                               'sourceContract': proof, 'items': items}, check)
    return manifest, contract


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify-client', type=Path)
    parser.add_argument('--base-data', type=Path, default=ORIGINAL)
    parser.add_argument('--overlay', choices=('jade-book-chest-role73-fixture-v1', 'jade-book-chest-role73-live-v1'),
                        default='jade-book-chest-role73-fixture-v1')
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    geometry, fixed = capture(args.verify_client)
    IO['json_write'](HERE / 'source-geometry.json', geometry, args.check)
    items, sources = build(geometry, fixed, args.check)
    manifest, contract = overlay(args.base_data, HERE / args.overlay, items, sources, args.check)
    if args.fixture:
        FIT['UTIL']['fixture'](args.base_data, manifest, contract, args.check)
    print('Jade Book Chest Warden NPC30012 verified across three packed resources and 38 native positions.')


if __name__ == '__main__':
    main()
