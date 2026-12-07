"""Fit original Dew Jade Slime art into the four exclusive Role33 DIMG banks."""

import argparse
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageEnhance


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SILK = runpy.run_path(str(HERE.parent / 'spring-native-silk-doll-role28-v1/prepare.py'))
AUDIT, FIT, IO, NATIVE, READER, STOCK = (SILK[key] for key in ('AUDIT', 'FIT', 'IO', 'NATIVE', 'READER', 'ORIGINAL'))
ROLE, NPC, MAP = 33, 30036, 1601
ROLE_PATH = 'object/player/player33.ini'
MAP_PATH = 'config/battlefield_map1601.dat'
IDENTITY = 'assets/maps/exploration/creatures/30036-master-v1.png'
ACTION_SPECS = {'stand': (4, 4), 'walk': (4, 24), 'birth': (1, 8), 'die': (1, 10)}
PATHS = {action: f'object/cloth/cloth13301_{action}.img' for action in ACTION_SPECS}
WALK_ROWS = (0, 1, 1, 0, 2, 2)
WALK_LEAN = (0, 0, 3, -2, 0, -3)
OPPOSITE_CONTACTS = {0: ('right-opposite', 0), 2: ('opposite', 1)}
BIRTH_PHASES = ((0, -8), (0, 4), (0, -2), (1, 0), (1, 3), (2, 0), (2, -2), (3, 0))
DIE_PHASES = ((4, 0), (4, 2), (4, -2), (4, 1), (4, -1), (5, 0), (6, 0), (0, 0), (1, 0), (2, 0))
DIE_LIGHT = (1, 1.13, 1.02, 1.11, 1.04, 1, 1, 1, 1, 1)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def routes(client):
    audit_path = SILK['AUDIT_DIR'] / 'evidence.json'
    audit = AUDIT['capture']()
    require(audit_path.read_bytes() == AUDIT['serialize'](audit).encode(), 'Pinned adventure placement evidence differs')
    matches = [entry for entry in audit['placements'] if entry[1] == NPC or entry[2] == ROLE]
    require(matches == [[MAP, NPC, ROLE, 1, 0]], 'Role33 is no longer exclusive to NPC30036')
    binding = {entry['nativePath']: entry for entry in audit['resources'] if ROLE in entry['roles']}
    require(set(binding) == set(PATHS.values()) and all(
        entry['roles'] == [ROLE] and not entry['otherIniRoles'] and entry['archiveLocation'] == 'object.pkg'
        for entry in binding.values()), 'A requested native bank is shared or missing')
    require(binding[PATHS['birth']]['route'] == 'same-layer-filename-only' and all(
        binding[PATHS[action]]['route'] == 'placed-role-ini' for action in ('stand', 'walk', 'die')),
        'Role33 action route evidence changed')
    with ZipFile(AUDIT['ARCHIVE']) as archive:
        members = {name.removeprefix(AUDIT['PREFIX']).casefold(): name for name in archive.namelist()
                   if name.startswith(AUDIT['PREFIX'])}
        pins = {path: IO['digest'](archive.read(members[path])) for path in (ROLE_PATH, MAP_PATH)}
    if client:
        require(all(IO['digest']((client / path).read_bytes()) == sha for path, sha in pins.items()),
                'Candidate client map or role no longer matches the fixed route')
        require(all(not (client / path).exists() for path in (*PATHS.values(), ROLE_PATH.replace('.ini', '.cfg'))),
                'Candidate client contains loose layer or role shadows')
    return binding, {'mapId': MAP, 'npcId': NPC, 'imageId': ROLE, 'placements': 1,
                     'fixedRouteSha256': pins, 'audit': IO['record'](audit_path),
                     'directionOrder': SILK['DIRECTIONS'], 'birthDispatchVerified': False, 'runtimeFrameDelayMs': None}


def read_atlas(name, columns, rows):
    output = HERE / f'{name}-master.png'
    receipt_path = output.with_suffix('.png.generation.json')
    receipt = IO['read'](receipt_path)
    require(receipt['route'] == 'builtin' and any(ref['file'] == IDENTITY for ref in receipt['references']),
            f'The exact Role33 reference is absent from the recorded built-in inputs: {name}')
    for record in (receipt, receipt['prompt'], *receipt['references']):
        require(IO['digest']((ROOT / record['file']).read_bytes()) == record['sha256'],
                f'Source or reference changed: {record["file"]}')
    image = IO['load_image'](output)
    cells = []
    for row in range(rows):
        for col in range(columns):
            x, y = image.width * col // columns, image.height * row // rows
            right, bottom = image.width * (col + 1) // columns, image.height * (row + 1) // rows
            cel = image.crop((x, y, right, bottom))
            bounds = IO['alpha'](cel, 48)['bounds']
            require(bounds and min(bounds[0], bounds[1], cel.width - bounds[2], cel.height - bounds[3]) >= 2,
                    f'Atlas cel is empty or overlaps a boundary: {name} {row}/{col}')
            cel = cel.crop(bounds)
            cel.putalpha(cel.getchannel('A').point(lambda value: value if value >= 18 else 0))
            cells.append((cel, [x + bounds[0], y + bounds[1], x + bounds[2], y + bounds[3]]))
    return cells, {'art': IO['record'](output), 'generation': IO['record'](receipt_path)}


def picture(art, action, index):
    rotation, light = 0, 1
    if action == 'stand':
        name, cell = 'movement', index
    elif action == 'walk':
        direction, phase = divmod(index, 6)
        name, cell = 'movement', WALK_ROWS[phase] * 4 + direction
        if WALK_ROWS[phase] == 2 and direction in OPPOSITE_CONTACTS:
            name, cell = OPPOSITE_CONTACTS[direction]
        rotation = WALK_LEAN[phase] * (-1 if direction == 2 else 1)
    else:
        name = 'last-drops' if action == 'die' and index >= 7 else 'effects'
        cell, rotation = (BIRTH_PHASES if action == 'birth' else DIE_PHASES)[index]
        if action == 'die':
            light = DIE_LIGHT[index]
    result, crop = art[name][cell]
    if rotation:
        result = result.rotate(rotation, expand=True, resample=Image.Resampling.BICUBIC)
        result = result.crop(IO['alpha'](result, 36)['bounds'])
    if light != 1:
        result = ImageEnhance.Brightness(result).enhance(light)
    return result, {'atlas': name, 'cellIndex': cell, 'cropLTRB': crop, 'rotationDegrees': rotation, 'exposureGain': light}


def fit_matte(picture, native, atlas):
    """Keep rounded silhouettes away from the native window's vertical edges."""
    source = SILK['place_art'](picture, native)
    if atlas == 'right-opposite':
        # Register the offset head in the centre of the clipped DIMG window
        # while keeping the bucket and planted foot on their contact lines.
        width, height = source.size
        shoulder, chest = round(height * .52), round(height * .69)
        inset = round(width * .12)
        source = source.transform(source.size, Image.Transform.MESH, [
            ((0, 0, width, shoulder), (inset, 0, inset, shoulder, width + inset, shoulder, width + inset, 0)),
            ((0, shoulder, width, chest), (inset, shoulder, 0, chest, width, chest, width + inset, shoulder)),
            ((0, chest, width, height), (0, chest, 0, height, width, height, width, chest)),
        ], resample=Image.Resampling.BICUBIC)
    if atlas != 'last-drops':
        alpha = source.getchannel('A')
        width = source.width
        gains = (.58, .78, .92)
        edges = [gains[distance] if distance < len(gains) else 1
                 for distance in (min(x, width - x - 1) for x in range(width))]
        alpha.putdata([round(value * edges[index % width]) for index, value in enumerate(alpha.tobytes())])
        source.putalpha(alpha)
    return SILK['alpha_budget'](source, native)


def render(base, client, check):
    binding, route = routes(client)
    original, _, original_rows = FIT['package'](STOCK)
    data, index, current_rows = FIT['package'](base)
    fixed, live = (SILK['entries_by_path'](rows) for rows in (original_rows, current_rows))
    art, provenance = {}, {}
    for name, columns, rows in (('movement', 4, 3), ('effects', 4, 2),
                                ('opposite', 2, 1), ('right-opposite', 1, 1), ('last-drops', 3, 1)):
        art[name], provenance[name] = read_atlas(name, columns, rows)
    board = Image.new('RGBA', (1050, 5 * 115 + 2 * 116), '#24413d')
    board.paste('#e9dfc6', (0, 5 * 115, board.width, board.height))
    labels = ImageDraw.Draw(board)
    items, source_records, unpacked = [], [], []
    screen_y = 0
    for action, path in PATHS.items():
        entry = fixed[path]
        before, compressed = READER.unpack_resource(original, entry)
        require(live[path] == entry and READER.unpack_resource(data, entry) == (before, compressed),
                f'Selected stock source already changed: {path}')
        metadata, _ = NATIVE['inspect_native'](before, metadata_only=True)
        frames = metadata['frames']
        require((metadata['directions'], metadata['frameCount']) == ACTION_SPECS[action]
                and metadata['version'] == 65536 and metadata['declaredCanvas'] == [100, 100]
                and not metadata['trailingByteLength'] and IO['digest'](before) == binding[path]['sha256']
                and all(not frame['empty'] and frame['pixelMode'] == 3 for frame in frames),
                f'Native shape or pixel wire contract changed: {path}')
        require(SILK['aliases'](metadata) == list(range(len(frames))), f'Unique native source ordering changed: {path}')
        drafts, traces, stock = {}, [], []
        for frame in frames:
            phase = frame['index']
            native = NATIVE['decode_native_frame'](before, frame)
            painted, trace = picture(art, action, phase)
            drafts[phase] = fit_matte(painted, native, trace['atlas'])
            stock.append(native)
            traces.append(trace)
        output, _, decoded = NATIVE['replace_frames'](before, drafts)
        observed, _ = NATIVE['inspect_native'](output, metadata_only=True)
        require(IO['framing'](before, frames) == IO['framing'](output, observed['frames']) and len(output) == len(before),
                f'Native header, windows or suffix changed: {path}')
        require(SILK['aliases'](observed) == list(range(len(frames))), f'Encoded cels stopped being unique: {path}')
        preview, evidence = [], []
        columns = 6 if action == 'walk' else 10
        for (frame, surface), old, trace in zip(decoded, stock, traces, strict=True):
            ordinal = frame['index']
            require(observed['frames'][ordinal]['encodedPixelSha256'] != frames[ordinal]['encodedPixelSha256'],
                    f'Selected original bitmap still present: {path} {ordinal}')
            coverage = SILK['check_alpha'](path, ordinal, old, surface)
            saved = IO['png_write'](HERE / 'frames' / action / f'frame-{ordinal:02d}.png', surface, check)
            preview.append({'index': ordinal, **saved})
            evidence.append({'index': ordinal, **trace, 'nativeOffset': frame['frameOffset'],
                             'nativeSize': list(surface.size), 'alpha': coverage, 'decoded': saved})
            x, y = ordinal % columns * 105, screen_y + ordinal // columns * 115
            dx, dy = frame['frameOffset']
            board.alpha_composite(surface, (x + dx, y + dy))
            labels.text((x + 4, y + 96), f'{action} {ordinal:02d}', fill='#f3e3c7' if y < 575 else '#253a31')
        screen_y += ((len(frames) + columns - 1) // columns) * 115
        common = {'nativePath': path, 'sourceSha256': IO['digest'](before), 'sourcePacked': True, 'sourceLoose': False}
        new_file = IO['write'](HERE / 'native' / Path(path).name, output, check)
        items.append({**common, **new_file, 'frames': preview})
        source_records.append({**common, 'sourcePackageEntry': entry, 'sourceCompressedSha256': compressed,
                               'metadata': metadata})
        unpacked.append({'nativePath': path, 'frames': evidence})
    contact = IO['png_write'](HERE / 'native-contact.png', board.crop((0, 0, board.width, screen_y)), check)
    review = IO['json_write'](HERE / 'render-evidence.json', {'schemaVersion': 1, 'roles': route,
                              'atlases': provenance, 'actions': unpacked, 'nativePreview': contact}, check)
    IO['json_write'](HERE / 'manifest.json', {'schemaVersion': 1, 'mapId': MAP, 'npcId': NPC, 'imageId': ROLE,
                     'items': items, 'renderEvidence': review, 'nativeRuntimeVerified': False}, check)
    return items, source_records, data, index


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-data', type=Path, default=STOCK)
    parser.add_argument('--verify-client', type=Path)
    parser.add_argument('--overlay', choices=('dew-jade-role33-fixture-v1', 'dew-jade-role33-live-v1'),
                        default='dew-jade-role33-fixture-v1')
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--check', action='store_true')
    options = parser.parse_args()
    items, sources, data, index = render(options.base_data, options.verify_client, options.check)
    folder = HERE / options.overlay
    contract = {'schemaVersion': 1, 'sourceArchiveSha256': AUDIT['ARCHIVE_SHA256'],
                'sourcePackage': {'sha256': IO['digest'](data)}, 'sourceIndex': {'sha256': IO['digest'](index)},
                'items': sources}
    evidence = IO['json_write'](folder / 'source-contract.json', contract, options.check)
    manifest = folder / 'manifest.json'
    IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': 'Original Dew Jade Slime NPC30036',
                               'sourceContract': evidence, 'items': items}, options.check)
    if options.fixture:
        FIT['UTIL']['fixture'](options.base_data, manifest, contract, options.check)
    print('Dew Jade Slime NPC30036: four verified native banks and 46 unique frame positions.')


if __name__ == '__main__':
    main()
