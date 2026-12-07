"""Render two original identities using the fixed Role71 native sprite geometry."""

import argparse
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageFilter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = runpy.run_path(str(HERE.parent / 'spring-native-silk-doll-role28-v1/prepare.py'))
AUDIT, FIT, IO, NATIVE, READER, STOCK = (
    BASE[key] for key in ('AUDIT', 'FIT', 'IO', 'NATIVE', 'READER', 'ORIGINAL'))
ACTORS = {
    'teacup': {'mapId': 1604, 'npcId': 30008, 'targetRole': 87, 'placements': 9, 'identity': '青瓷盏灵'},
    'bell': {'mapId': 1605, 'npcId': 30011, 'targetRole': 88, 'placements': 10, 'identity': '青铜铃精'},
}
DONOR = 71
DONOR_ROLE = 'object/player/player71.ini'
SLOTS = {'stand': (1, 6), 'walk': (4, 24), 'die': (1, 9)}
EXPECTED_ALIASES = {
    'stand': [0, 1, 2, 0, 4, 5],
    'walk': [0, 1, 2, 0, 4, 5, 6, 7, 8, 6, 10, 11, 12, 13, 14, 12, 16, 17, 18, 19, 20, 18, 22, 23],
    'die': [0, 1, 0, 1, 4, 5, 6, 7, None],
}
SHAPES = {'movement': (4, 3), 'effects': (3, 2)}
WALK_ROWS = (0, 1, 1, 0, 2, 2)
WALK_LEAN = (0, 0, 3, 0, 0, -3)
ORIENTATIONS = ('right', 'up', 'left', 'down')
DIE_CELLS = (0, 1, 0, 1, 2, 3, 4, 5)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def aliases(frames):
    leaders = {}
    return [None if frame['empty'] else leaders.setdefault(
        (frame['width'], frame['height'], frame['encodedPixelSha256']), frame['index']) for frame in frames]


def source(data):
    audit_path = BASE['AUDIT_DIR'] / 'evidence.json'
    audit = AUDIT['capture']()
    require(audit_path.read_bytes() == AUDIT['serialize'](audit).encode(),
            'Pinned adventure placement evidence differs')
    expected = [[actor['mapId'], actor['npcId'], DONOR, actor['placements'], 0] for actor in ACTORS.values()]
    matches = [row for row in audit['placements'] if row[2] == DONOR or any(
        row[1] == actor['npcId'] for actor in ACTORS.values())]
    require(matches == expected, 'Role71 is no longer exclusive to these native map placements')
    with ZipFile(AUDIT['ARCHIVE']) as archive:
        members = {name.removeprefix(AUDIT['PREFIX']).casefold(): name for name in archive.namelist()
                   if name.startswith(AUDIT['PREFIX'])}
        paths = [DONOR_ROLE, *(f'config/battlefield_map{a["mapId"]}.dat' for a in ACTORS.values())]
        route = {path: IO['digest'](archive.read(members[path])) for path in paths}
    resources = {entry['nativePath']: entry for entry in audit['resources'] if DONOR in entry['roles']}
    require(set(resources) == {f'object/cloth/cloth17101_{action}.img' for action in SLOTS},
            'Role71 donor bank inventory changed')
    package, index, entries = FIT['package'](data)
    fixed, _, original = FIT['package'](STOCK)
    live, stock = (BASE['entries_by_path'](rows) for rows in (entries, original))
    records = {}
    for path, expected in resources.items():
        action = Path(path).stem.removeprefix('cloth17101_')
        entry = stock[path]
        before, compressed = READER.unpack_resource(fixed, entry)
        require(live[path] == entry and READER.unpack_resource(package, entry) == (before, compressed),
                f'Donor has already changed: {path}')
        meta, _ = NATIVE['inspect_native'](before, metadata_only=True)
        frames = meta['frames']
        require(expected['route'] == 'placed-role-ini' and expected['archiveLocation'] == 'object.pkg'
                and expected['roles'] == [DONOR] and not expected['otherIniRoles']
                and meta['version'] == 65536 and meta['declaredCanvas'] == [100, 100]
                and not meta['trailingByteLength'] and (meta['directions'], meta['frameCount']) == SLOTS[action]
                and IO['digest'](before) == expected['sha256']
                and aliases(frames) == EXPECTED_ALIASES[action]
                and all(frame['empty'] or frame['pixelMode'] == 3 for frame in frames),
                f'Donor resources differ from the native frame contract: {path}')
        records[action] = {'before': before, 'metadata': meta, 'contract': {
            'nativePath': path, 'sourceSha256': expected['sha256'], 'sourcePacked': True, 'sourceLoose': False,
            'sourcePackageEntry': entry, 'sourceCompressedSha256': compressed, 'metadata': meta,
        }}
    return records, route, package, index


def read_atlas(name, label, npc, columns, rows):
    file = HERE / f'{name}-{label}-master.png'
    receipt_path = file.with_suffix('.png.generation.json')
    receipt = IO['read'](receipt_path)
    exact = f'assets/maps/exploration/creatures/{npc}-master-v1.png'
    require(receipt['route'] == 'builtin' and any(ref['file'] == exact for ref in receipt['references']),
            f'Atlas has no exact project identity submitted in built-in generation: {file}')
    for record in (receipt, receipt['prompt'], *receipt['references']):
        require(IO['digest']((ROOT / record['file']).read_bytes()) == record['sha256'],
                f'Image or style reference digest changed: {record["file"]}')
    image = IO['load_image'](file)
    cels = []
    for row in range(rows):
        for col in range(columns):
            x, y = image.width * col // columns, image.height * row // rows
            cel = image.crop((x, y, image.width * (col + 1) // columns, image.height * (row + 1) // rows))
            bounds = IO['alpha'](cel, 48)['bounds']
            require(bounds and min(bounds[0], bounds[1], cel.width - bounds[2], cel.height - bounds[3]) >= 2,
                    f'Atlas cel is empty or overlaps another cel: {file.name} {row}/{col}')
            cel = cel.crop(bounds)
            cel.putalpha(cel.getchannel('A').point(lambda value: value if value >= 18 else 0))
            cels.append((cel, [x + bounds[0], y + bounds[1], x + bounds[2], y + bounds[3]]))
    return cels, {'art': IO['record'](file), 'generation': IO['record'](receipt_path)}


def picture(art, action, index):
    angle = 0
    if action == 'die':
        atlas, cell = 'effects', DIE_CELLS[index]
    else:
        direction, phase = (3, index) if action == 'stand' else divmod(index, 6)
        atlas, cell = 'movement', WALK_ROWS[phase] * 4 + direction
        angle = WALK_LEAN[phase] * (-1 if direction == 2 else 1)
        correction = f'opposite-{ORIENTATIONS[direction]}'
        if WALK_ROWS[phase] == 2 and correction in art:
            atlas, cell = correction, 0
    image, crop = art[atlas][cell]
    if angle:
        image = image.rotate(angle, expand=True, resample=Image.Resampling.BICUBIC)
        image = image.crop(IO['alpha'](image, 36)['bounds'])
    return image, {'atlas': atlas, 'cellIndex': cell, 'cropLTRB': crop, 'rotationDegrees': angle}


def fit_profile(picture, native):
    """Keep the handle and prop intact in the wider, low-coverage profile slot."""
    alpha = native.getchannel('A')
    histogram = alpha.histogram()
    require(not any(histogram[1:255]), 'Role71 profile is no longer a binary matte')
    count = histogram[255]
    left, top, right, bottom = alpha.getbbox()
    width = right - left
    height = bottom - top
    premultiplied = picture.convert('RGBa')

    def scale(columns):
        return premultiplied.resize((columns, height), Image.Resampling.LANCZOS).convert('RGBA')

    coverage = sum(scale(width).getchannel('A').histogram()[128:])
    target_width = min(width, round(width * count / coverage))
    cel = scale(target_width)
    field = Image.new('RGBA', native.size)
    field.paste(cel, (left + (width - target_width) // 2, top))
    matte = field.getchannel('A')
    smooth = matte.filter(ImageFilter.GaussianBlur(.55))
    priorities = [8 * value + near for value, near in zip(matte.tobytes(), smooth.tobytes(), strict=True)]
    solid = set(sorted(range(len(priorities)), key=priorities.__getitem__, reverse=True)[:count])
    require(min(priorities[i] for i in solid) >= 240, 'Profile does not contain enough connected paint')
    colors = BASE['color_extension'](field)
    field.putdata([(*color[:3], 255) if i in solid else (0, 0, 0, 0) for i, color in enumerate(colors)])
    return field


def board_for_actor():
    board = Image.new('RGBA', (950, 6 * 113), '#24413d')
    board.paste('#e9dfc6', (0, 5 * 113, board.width, board.height))
    return board


def render_actor(name, actor, geometries, check):
    folder = HERE / name
    art, provenance = {}, {}
    active = dict(SHAPES)
    for direction in ORIENTATIONS:
        label = f'opposite-{direction}'
        if (HERE / f'{name}-{label}-master.png').is_file():
            active[label] = (1, 1)
    for label, (columns, rows) in active.items():
        art[label], provenance[label] = read_atlas(name, label, actor['npcId'], columns, rows)
    board = board_for_actor()
    draw = ImageDraw.Draw(board)
    screen_y = 0
    items, traces, metadata = [], {}, {}
    target = actor['targetRole']
    for action in SLOTS:
        native = geometries[action]
        before, contract, original = (native[key] for key in ('before', 'contract', 'metadata'))
        frames = original['frames']
        repeated = EXPECTED_ALIASES[action]
        authored, inputs, sources = {}, {}, {}
        for frame in frames:
            index = frame['index']
            if frame['empty']:
                continue
            baseline = NATIVE['decode_native_frame'](before, frame)
            sources[index] = baseline
            if repeated[index] == index:
                painting, inputs[index] = picture(art, action, index)
                if action == 'walk' and index // 6 in (0, 2):
                    authored[index] = fit_profile(painting, baseline)
                else:
                    authored[index] = BASE['alpha_budget'](BASE['place_art'](painting, baseline), baseline)
        replacement, _, decoded = NATIVE['replace_frames'](before, {
            index: authored[seed] for index, seed in enumerate(repeated) if seed is not None})
        observed, _ = NATIVE['inspect_native'](replacement, metadata_only=True)
        rendered = observed['frames']
        metadata[action] = rendered
        source_structure = IO['framing'](before, [frame for frame in frames if not frame['empty']])
        final_structure = IO['framing'](replacement, [frame for frame in rendered if not frame['empty']])
        require(source_structure == final_structure
                and len(before) == len(replacement) and aliases(rendered) == repeated,
                f'Native index, aliases or frame windows changed: {name}/{action}')
        track = [frame for _, frame in decoded]
        track_index = 0
        columns = 9 if action == 'die' else 6
        previews, traces[action] = [], []
        for frame in rendered:
            index = frame['index']
            x, y = index % columns * 105, screen_y + index // columns * 113
            if frame['empty']:
                traces[action].append({'index': index, 'empty': True})
            else:
                image = track[track_index]
                track_index += 1
                require(frame['encodedPixelSha256'] != frames[index]['encodedPixelSha256'],
                        f'Stock artwork is still present: {name}/{action}/{index}')
                if action == 'walk' and index // 6 in (0, 2):
                    profile = image.getchannel('A')
                    original_alpha = sources[index].getchannel('A')
                    require(profile.histogram() == original_alpha.histogram() and
                            abs(profile.getbbox()[3] - original_alpha.getbbox()[3]) <= 1,
                            f'Role71 profile opacity or ground registration changed: {name}/{index}')
                    alpha = IO['measure'](image)
                else:
                    alpha = BASE['check_alpha'](contract['nativePath'], index, sources[index], image)
                saved = IO['png_write'](folder / 'frames' / action / f'frame-{index:02d}.png', image, check)
                previews.append({'index': index, **saved})
                dx, dy = frame['frameOffset']
                board.alpha_composite(image, (x + dx, y + dy))
                traces[action].append({'index': index, 'sourceAlias': repeated[index], **inputs[repeated[index]],
                                       'nativeOffset': frame['frameOffset'], 'nativeSize': list(image.size),
                                       'alpha': alpha, 'decoded': saved})
            draw.text((x + 4, y + 97), f'{action} {index:02d}', fill='#253a31' if action == 'die' else '#f3e3c7')
        screen_y += (len(frames) + columns - 1) // columns * 113
        destination = f'object/cloth/cloth{20000 + 100 * target + 1}_{action}.img'
        native_file = IO['write'](folder / 'native' / Path(destination).name, replacement, check)
        items.append({'nativePath': contract['nativePath'], 'destinationNativePath': destination,
                      'sourceSha256': contract['sourceSha256'], 'sourcePacked': True, 'sourceLoose': False,
                      **native_file, 'frames': previews})
    require([frame['encodedPixelSha256'] for frame in metadata['stand']] == [
        frame['encodedPixelSha256'] for frame in metadata['walk'][18:]],
        f'The stand and front walk animation must match frame for frame: {name}')
    contact = IO['png_write'](folder / 'native-contact.png', board, check)
    render = IO['json_write'](folder / 'render-evidence.json', {
        'schemaVersion': 1, 'nativePreview': contact, 'atlases': provenance, 'actions': traces,
        'directionOrder': list(ORIENTATIONS), 'nativeRuntimeVerified': False,
    }, check)
    return items, render


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-data', type=Path, default=STOCK)
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--check', action='store_true')
    options = parser.parse_args()
    geometries, route, data, index = source(options.base_data)
    contract = {'schemaVersion': 1, 'sourceArchiveSha256': AUDIT['ARCHIVE_SHA256'],
                'sourcePackage': {'sha256': IO['digest'](data)}, 'sourceIndex': {'sha256': IO['digest'](index)},
                'items': [geometries[action]['contract'] for action in SLOTS]}
    deliveries, appearances = [], []
    for name, actor in ACTORS.items():
        items, render = render_actor(name, actor, geometries, options.check)
        fixture = HERE / name / 'donor-fixture'
        source_ref = IO['json_write'](fixture / 'source-contract.json', contract, options.check)
        manifest = fixture / 'manifest.json'
        IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': f'Offline Role71 donor fixture for {actor["identity"]}',
                                   'items': items, 'sourceContract': source_ref}, options.check)
        if options.fixture:
            FIT['UTIL']['fixture'](options.base_data, manifest, contract, options.check)
        deliveries.append({**actor, 'targetRoleIni': f'object/player/player{actor["targetRole"]}.ini',
                           'donorFixtureManifest': IO['record'](manifest), 'renderEvidence': render, 'items': items})
        private_role = actor['targetRole']
        appearances.append({'npcId': actor['npcId'], 'sourceImageId': DONOR, 'privateImageId': private_role,
                            'privateCloth': 20000 + 100 * private_role + 1,
                            'maps': {str(actor['mapId']): actor['placements']},
                            'frames': {action: {key: item[key] for key in ('file', 'sha256', 'frames')}
                                       for action, item in zip(SLOTS, items, strict=True)}})
    IO['json_write'](HERE / 'manifest.json', {'schemaVersion': 1, 'donorRole': DONOR, 'fixedInputRoute': route,
                     'roles': deliveries, 'nativeRuntimeVerified': False}, options.check)
    IO['json_write'](HERE / 'appearance-manifest.json', {'nativeAdventureAppearanceVersion': 1,
                     'appearances': appearances}, options.check)
    print('Role71 donor: 39 native slots and 38 decoded artwork frames per original identity.')


if __name__ == '__main__':
    main()
