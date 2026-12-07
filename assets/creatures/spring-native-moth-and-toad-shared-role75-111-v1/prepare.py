"""Author two private native appearances from the shared 17501 motion geometry."""

import argparse
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = runpy.run_path(str(HERE.parent / 'spring-native-silk-doll-role28-v1/prepare.py'))
AUDIT, FIT, IO, NATIVE, READER, STOCK = (
    BASE[key] for key in ('AUDIT', 'FIT', 'IO', 'NATIVE', 'READER', 'ORIGINAL'))
ACTORS = {
    30045: {'map': 1607, 'donor': 75, 'role': 89, 'cloth': 28901, 'count': 11, 'title': '碧羽绒蛾'},
    30063: {'map': 1617, 'donor': 111, 'role': 154, 'cloth': 35401, 'count': 4, 'title': '墨苔蟾童'},
}
DONOR_ROLES = sorted(actor['donor'] for actor in ACTORS.values())
SLOTS = {'stand': (1, 6), 'walk': (4, 24)}
EXPECTED_ALIASES = {
    'stand': [0, 1, 2, 3, 4, 5],
    'walk': [0, 1, 2, 3, 0, 5, 6, 7, 8, 8, 10, 11, 12, 13, 14, 15, 12, 17, 18, 19, 20, 21, 22, 23],
}
VIEWS = ('east', 'north', 'west', 'south')
STEP_ROWS = (
    (0, 1, 1, 2, 0, 2),
    (0, 1, 1, 1, 2, 2),
    (0, 1, 1, 2, 0, 2),
    (0, 1, 1, 0, 2, 2),
)
LEAN = (
    (0, -1, 2, 2, 0, -1),
    (0, 0, 2, 2, 0, -2),
    (0, 1, -2, -2, 0, 1),
    (0, 0, -2, 2, 0, 2),
)
ATLAS_ROW_CUTS = {
    (30045, 'frontal'): (0, 482, 979, 1536),
    (30045, 'profile'): (0, 506, 1007, 1536),
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def aliases(frames):
    leaders = {}
    return [leaders.setdefault((frame['width'], frame['height'], frame['encodedPixelSha256']), frame['index'])
            for frame in frames]


def source():
    audit_path = BASE['AUDIT_DIR'] / 'evidence.json'
    audit = AUDIT['capture']()
    require(audit_path.read_bytes() == AUDIT['serialize'](audit).encode(), 'Adventure placement fingerprint differs')
    placed = [row for row in audit['placements'] if row[1] in ACTORS or row[2] in DONOR_ROLES]
    expected = [[actor['map'], npc, actor['donor'], actor['count'], 0] for npc, actor in ACTORS.items()]
    require(placed == expected, 'The two native NPC map routes have changed')
    roles = {row['imageId']: row for row in audit['imageRoles']}
    required = [f'object/cloth/cloth17501_{action}.img' for action in SLOTS]
    require(all(sorted(roles[role]['presentRecipeResources']) == sorted(required) for role in DONOR_ROLES),
            'These NPCs no longer share only the two existing donor banks')
    resources = {row['nativePath']: row for row in audit['resources'] if row['nativePath'] in required}
    package, index, entries = FIT['package'](STOCK)
    indexed = BASE['entries_by_path'](entries)
    geometries = {}
    for action, path in zip(SLOTS, required, strict=True):
        row, entry = resources[path], indexed[path]
        original, compressed = READER.unpack_resource(package, entry)
        metadata, _ = NATIVE['inspect_native'](original, metadata_only=True)
        frames = metadata['frames']
        require(row['roles'] == DONOR_ROLES and not row['otherIniRoles'] and IO['digest'](original) == row['sha256']
                and metadata['version'] == 65536 and metadata['declaredCanvas'] == [100, 100]
                and not metadata['trailingByteLength'] and (metadata['directions'], metadata['frameCount']) == SLOTS[action]
                and all(not frame['empty'] and frame['pixelMode'] == 3 for frame in frames)
                and aliases(frames) == EXPECTED_ALIASES[action], f'Unexpected original frame structure: {path}')
        geometries[action] = (original, metadata, {
            'nativePath': path, 'sourceSha256': row['sha256'], 'sourcePacked': True, 'sourceLoose': False,
            'sourcePackageEntry': entry, 'sourceCompressedSha256': compressed, 'metadata': metadata,
        })
    with ZipFile(AUDIT['ARCHIVE']) as archive:
        paths = {name.removeprefix(AUDIT['PREFIX']).casefold(): name for name in archive.namelist()
                 if name.startswith(AUDIT['PREFIX'])}
        route = {}
        for actor in ACTORS.values():
            for key in (f'object/player/player{actor["donor"]}.ini', f'config/battlefield_map{actor["map"]}.dat'):
                route[key] = IO['digest'](archive.read(paths[key]))
    return geometries, route, package, index


def read_art(folder, npc, label, columns, rows):
    art_path = folder / f'{label}-master.png'
    generation = art_path.with_suffix('.png.generation.json')
    receipt = IO['read'](generation)
    identity = f'assets/maps/exploration/creatures/{npc}-master-v1.png'
    require(receipt['route'] == 'builtin' and receipt['transparentBackgroundRequested']
            and receipt['references'][0]['file'] == identity, f'Unexpected image provenance: {art_path}')
    for item in (receipt, receipt['prompt'], *receipt['references']):
        require(IO['digest']((ROOT / item['file']).read_bytes()) == item['sha256'],
                f'Artwork input bytes differ: {item["file"]}')
    image = IO['load_image'](art_path)
    cuts = ATLAS_ROW_CUTS.get((npc, label), tuple(image.height * i // rows for i in range(rows + 1)))
    require(cuts[-1] == image.height, f'Art atlas dimensions differ: {npc}/{label}')
    cels = []
    for row in range(rows):
        for col in range(columns):
            x, y = image.width * col // columns, cuts[row]
            cel = image.crop((x, y, image.width * (col + 1) // columns, cuts[row + 1]))
            bounds = IO['alpha'](cel, 48)['bounds']
            require(bounds and min(bounds[0], bounds[1], cel.width - bounds[2], cel.height - bounds[3]) >= 2,
                    f'Incomplete sprite or overlapping atlas cells: {npc}/{label}/{row}/{col}')
            cut = cel.crop(bounds)
            cut.putalpha(cut.getchannel('A').point(lambda opacity: opacity if opacity >= 18 else 0))
            cels.append((cut, (x + bounds[0], y + bounds[1], x + bounds[2], y + bounds[3])))
    return cels, {'art': IO['record'](art_path), 'generation': IO['record'](generation)}


def select_pose(atlases, action, index):
    direction, phase = (3, index) if action == 'stand' else divmod(index, 6)
    side = direction in (0, 2)
    atlas = 'profile' if side else 'frontal'
    col = int(direction in (1, 2))
    row = STEP_ROWS[direction][phase]
    cel = 2 * row + col
    override = f'{VIEWS[direction]}-step{row}'
    if override in atlases:
        atlas, cel = override, 0
    painting, crop = atlases[atlas][cel]
    angle = LEAN[direction][phase]
    if angle:
        painting = painting.rotate(angle, expand=True, resample=Image.Resampling.BICUBIC)
        painting = painting.crop(IO['alpha'](painting, 40)['bounds'])
    return painting, {'view': VIEWS[direction], 'phase': phase, 'atlas': atlas, 'cellIndex': cel,
                      'cropLTRB': crop, 'rotationDegrees': angle}


def fit_picture(picture, native):
    """Preserve the drawn silhouette while locking the original footprint and feet."""
    left, top, right, bottom = native.getchannel('A').getbbox()
    width, height = right - left, bottom - top
    scale = min(width / picture.width, height / picture.height)
    target_width = min(width, round(picture.width * scale * 1.10))
    target_height = min(height, round(picture.height * scale * 1.18))
    fit = picture.convert('RGBa').resize((target_width, target_height), Image.Resampling.LANCZOS).convert('RGBA')
    blended = Image.new('RGBA', native.size)
    blended.paste(fit, (left + (width - target_width) // 2, bottom - target_height))
    return blended


def render_actor(npc, actor, geometries, check):
    folder = HERE / str(npc)
    atlas_shapes = {'frontal': (2, 3), 'profile': (2, 3)}
    for view in VIEWS:
        for phase in (1, 2):
            label = f'{view}-step{phase}'
            if (folder / f'{label}-master.png').is_file():
                atlas_shapes[label] = (1, 1)
    art, provenance = {}, {}
    for label, (columns, rows) in atlas_shapes.items():
        art[label], provenance[label] = read_art(folder, npc, label, columns, rows)
    contact = Image.new('RGBA', (624, 540), '#263f35')
    label = ImageDraw.Draw(contact)
    items, steps, hashes = {}, {}, {}
    for action, (directions, count) in SLOTS.items():
        original, structure, contract = geometries[action]
        stock = structure['frames']
        repeated = EXPECTED_ALIASES[action]
        paintings, pose = {}, {}
        for index in sorted(set(repeated)):
            selected, pose[index] = select_pose(art, action, index)
            native = NATIVE['decode_native_frame'](original, stock[index])
            paintings[index] = fit_picture(selected, native)
        payload, _, decoded = NATIVE['replace_frames'](original, {i: paintings[seed] for i, seed in enumerate(repeated)})
        observed, _ = NATIVE['inspect_native'](payload, metadata_only=True)
        frames = observed['frames']
        require(IO['framing'](original, stock) == IO['framing'](payload, frames)
                and len(original) == len(payload) and aliases(frames) == repeated,
                f'Native animation frames or aliases changed: {npc}/{action}')
        exported, steps[action] = [], []
        hashes[action] = [frame['encodedPixelSha256'] for frame in frames]
        for index, ((_, painted), frame) in enumerate(zip(decoded, frames, strict=True)):
            opaque = painted.getchannel('A')
            bounds = opaque.getbbox()
            floor = NATIVE['decode_native_frame'](original, stock[index]).getchannel('A').getbbox()[3]
            require(bounds and abs(bounds[3] - floor) <= 2 and frame['encodedPixelSha256'] != stock[index]['encodedPixelSha256'],
                    f'Native floor position or artwork is invalid: {npc}/{action}/{index}')
            saved = IO['png_write'](folder / 'frames' / action / f'frame-{index:02d}.png', painted, check)
            exported.append({'index': index, **saved})
            steps[action].append({'index': index, 'nativeAlias': repeated[index], **pose[repeated[index]],
                                  'nativeOffset': frame['frameOffset'], 'size': list(painted.size),
                                  'paintedBounds': bounds, 'registeredFootBaseline': floor, 'decoded': saved})
            x = (index % 6) * 104
            y = (index // 6 + int(action == 'walk')) * 108
            dx, dy = frame['frameOffset']
            contact.alpha_composite(painted, (x + dx, y + dy))
            label.text((x + 3, y + 96), f'{action} {index:02d}', fill='#f6e7cc')
        require(len(exported) == count and observed['directions'] == directions, 'Native frame count differs')
        native_name = f'cloth{actor["cloth"]}_{action}.img'
        items[action] = {**IO['write'](folder / 'native' / native_name, payload, check), 'frames': exported}
        if check:
            require(contract['sourceSha256'] == IO['digest'](original), 'Donor pin changed during verification')
    require(hashes['stand'] == hashes['walk'][18:], f'Native stand and south correspondence changed: {npc}')
    evidence = IO['json_write'](folder / 'render-evidence.json', {'schemaVersion': 1,
        'nativeContact': IO['png_write'](folder / 'native-contact.png', contact, check),
        'atlases': provenance, 'actions': steps, 'directions': list(VIEWS),
        'nativeRuntimeVerified': False}, check)
    return items, evidence


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    check = parser.parse_args().check
    geometries, route, stock, index = source()
    appearances, description = [], {}
    for npc, actor in ACTORS.items():
        frames, evidence = render_actor(npc, actor, geometries, check)
        appearances.append({'npcId': npc, 'sourceImageId': actor['donor'], 'privateImageId': actor['role'],
                            'privateCloth': actor['cloth'], 'maps': {str(actor['map']): actor['count']},
                            'frames': frames})
        description[str(npc)] = {'title': actor['title'], 'renderEvidence': evidence}
    IO['json_write'](HERE / 'appearance-manifest.json',
                    {'nativeAdventureAppearanceVersion': 1, 'appearances': appearances}, check)
    IO['json_write'](HERE / 'donor-evidence.json', {
        'schemaVersion': 1, 'prototype': 'cloth17501',
        'stockObjectPackageSha256': IO['digest'](stock), 'stockObjectIndexSha256': IO['digest'](index),
        'stockMapAndRoleFiles': route, 'bankContract': [pin for _, _, pin in geometries.values()],
        'roles': description, 'nativeRuntimeVerified': False,
    }, check)
    print('The 1607 and 1617 appearances both contain 30 decoded frame positions.')


if __name__ == '__main__':
    main()
