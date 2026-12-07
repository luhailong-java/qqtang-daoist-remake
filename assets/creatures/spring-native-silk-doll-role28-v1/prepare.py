"""Fit the original Silk Doll's motions into the private Role28 native layer slots."""

import argparse
from collections import deque
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageFilter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
AUDIT_DIR = HERE.parent / 'spring-native-adventure-npc-placement-audit-v1'
AUDIT = runpy.run_path(str(AUDIT_DIR / 'audit.py'))
FIT = runpy.run_path(str(ROOT / 'assets/maps/spring-native-treasure-break-props-v1/prepare.py'))
IO = runpy.run_path(str(ROOT / 'assets/maps/spring-native-tutorial-bun-completion-v1/standing/native_frame_codec.py'))
NATIVE, READER = IO['NATIVE'], IO['NATIVE']['reader']
ORIGINAL = FIT['ORIGINAL']
ROLE, NPC, MAP = 28, 30033, 1601
ROLE_PATH = f'object/player/player{ROLE}.ini'
MAP_PATH = f'config/battlefield_map{MAP}.dat'
DEPTH_PATH = 'object/player/player_z.ini'
DIRECTIONS = ('right', 'up', 'left', 'down')
HEADINGS = {'stand': (4, 4), 'walk': (4, 24), 'trigger': (1, 23), 'die': (1, 9),
            'cry': (1, 9), 'lose': (1, 9), 'birth': (1, 8)}
PARTS = {'cloth': tuple(HEADINGS), 'cladorn': ('stand', 'walk')}
PATHS = {(part, action): f'object/{part}/{part}12801_{action}.img'
         for part, actions in PARTS.items() for action in actions}
SHAPES = {'locomotion': (4, 5), 'rattle': (3, 2), 'birth-and-fade': (4, 2),
          'gait-counterside': (2, 2), 'rear-opposite-step': (2, 1)}
WALK_ROW = (0, 1, 2, 0, 3, 4)
RATTLE_CELS = (0, 2, 1, 3, 1, 0, 0, 0, 2, 0, 3, 0, 2, 0, 3, 0, 2, 0, 2, 4, 4, 5, 5)
FADE_CELS = (4, 4, 5, 5, 6, 6, 7, 7, 7)
BIRTH_CELS = (0, 1, 0, 2, 3, 3, 3, 3)
LANCZOS = Image.Resampling.LANCZOS


def entries_by_path(rows):
    return {row['path'].replace(chr(92), '/').casefold(): row for row in rows}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def aliases(metadata):
    leaders = {}
    return [leaders.setdefault((frame['width'], frame['height'], frame['encodedPixelSha256']), frame['index'])
            for frame in metadata['frames']]


def capture(client):
    audit_path = AUDIT_DIR / 'evidence.json'
    audit = AUDIT['capture']()
    require(audit_path.read_bytes() == AUDIT['serialize'](audit).encode('utf-8'),
            'Placement evidence differs from the fixed release')
    target = [row for row in audit['placements'] if row[1] == NPC or row[2] == ROLE]
    require(target == [[MAP, NPC, ROLE, 1, 0]], 'Role28 is no longer exclusive to the fixed NPC placement')
    routed = {row['nativePath']: row for row in audit['resources'] if ROLE in row['roles']}
    require(set(routed) == set(PATHS.values()), 'Role28 motion registry changed')
    require(all(row['roles'] == [ROLE] and not row['otherIniRoles'] and row['archiveLocation'] == 'object.pkg'
                for row in routed.values()), 'Role28 original layer is shared or shadowed')
    require(routed[PATHS['cloth', 'birth']]['route'] == 'same-layer-filename-only',
            'Fixed birth resource evidence changed')
    with ZipFile(AUDIT['ARCHIVE']) as archive:
        members = {name[len(AUDIT['PREFIX']):].casefold(): name for name in archive.namelist()
                   if name.startswith(AUDIT['PREFIX'])}
        pinned = {key: IO['digest'](archive.read(members[key])) for key in (ROLE_PATH, MAP_PATH, DEPTH_PATH)}
        order = AUDIT['read_ini'](archive.read(members[DEPTH_PATH]))
    depth = {action: [{part: order.getint(action, f'{part}_z_{direction}') for part in PARTS}
                      for direction in DIRECTIONS] for action in ('stand', 'walk')}
    require(all(layer['cloth'] < layer['cladorn'] for layers in depth.values() for layer in layers),
            'Native cladorn core no longer overlays the body')
    if client:
        for key, expected in pinned.items():
            require(IO['digest']((client / key).read_bytes()) == expected, f'Client route differs: {key}')
        for path in (*PATHS.values(), ROLE_PATH.removesuffix('.ini') + '.cfg'):
            require(not (client / path).exists(), f'Client has a loose shadow: {path}')

    geometry = IO['capture'](PATHS.values())
    stock, _, rows = FIT['package'](ORIGINAL)
    entries = entries_by_path(rows)
    records = {}
    for (part, action), path in PATHS.items():
        entry = entries[path]
        raw, stream = READER.unpack_resource(stock, entry)
        metadata, _ = NATIVE['inspect_native'](raw, metadata_only=True)
        actual = (metadata['directions'], metadata['frameCount'])
        require(actual == HEADINGS[action] and metadata['declaredCanvas'] == routed[path]['canvas']
                and metadata['version'] == 65536 and not metadata['trailingByteLength']
                and all(not frame['empty'] and frame['pixelMode'] == 3 for frame in metadata['frames']),
                f'Unexpected native frame envelope: {path}')
        require(routed[path]['sha256'] == IO['digest'](raw), f'Unexpected packed source: {path}')
        geometry['resources'][path]['sourcePixelAlias'] = aliases(metadata)
        records[part, action] = entry, raw, stream, metadata
    require(records['cloth', 'die'][1] == records['cloth', 'cry'][1] == records['cloth', 'lose'][1],
            'Native die, cry and lose alias changed')
    geometry.update({'schemaVersion': 1, 'mapId': MAP, 'npcId': NPC, 'imageId': ROLE, 'placements': 1,
                     'routeEvidence': IO['record'](audit_path), 'fixedFiles': pinned, 'depth': depth,
                     'directionOrder': DIRECTIONS, 'runtimeFrameDelayMs': None, 'birthDispatchVerified': False})
    return geometry, records


def read_art():
    specs = IO['read'](HERE / 'source-cells.json')
    art = {}
    for name, (cols, rows) in SHAPES.items():
        path = HERE / f'{name}-master.png'
        receipt = path.with_name(f'{path.name}.generation.json')
        resolved = IO['record'](path)
        returned = IO['read'](receipt)
        require(returned['sha256'] == resolved['sha256'], f'Master no longer matches its receipt: {path}')
        require(all(IO['record'](ROOT / ref['file'])['sha256'] == ref['sha256'] for ref in returned['references']),
                f'An actual image reference changed: {path}')
        atlas = IO['load_image'](path)
        rectangles = specs[name]
        require(len(rectangles) == cols * rows, f'Unexpected crop inventory: {name}')
        cells = []
        for rect in rectangles:
            cel = atlas.crop(rect)
            bounds = IO['alpha'](cel, 32)['bounds']
            require(bounds and min(bounds[0], bounds[1], cel.width - bounds[2], cel.height - bounds[3]) >= 1,
                    f'Incomplete painted cel at {rect}, {name}')
            cells.append((cel.crop(bounds), {'art': resolved, 'generation': IO['record'](receipt),
                                          'cellRect': rect, 'trimInCell': bounds}))
        art[name] = cells
    return art


def place_art(picture, old):
    width, height = picture.size
    require(width > 1 and height > 1, 'Degenerate source drawing')
    native_alpha = old.getchannel('A')
    support = native_alpha.point(lambda value: 255 if value >= 8 else 0).getbbox()
    require(support, 'Unexpected empty native image support')
    left, top, right, bottom = support
    fitted = picture.convert('RGBa').resize((right - left, bottom - top), LANCZOS).convert('RGBA')
    field = Image.new('RGBA', old.size)
    field.paste(fitted, (left, top))
    return field


def color_extension(picture):
    """Continue neighboring painted silk colors into the final authored matte."""
    width, height = picture.size
    colors = list(picture.get_flattened_data())
    nearest = [color if color[3] >= 32 else None for color in colors]
    queue = deque(i for i, color in enumerate(nearest) if color)
    require(queue, 'No solid painted material to extend')
    while queue:
        i = queue.popleft()
        x, y = i % width, i // width
        near = ((i - 1 if x else i), (i + 1 if x < width - 1 else i),
                (i - width if y else i), (i + width if y < height - 1 else i))
        for nxt in near:
            if nearest[nxt] is None:
                nearest[nxt] = nearest[i]
                queue.append(nxt)
    return nearest


def alpha_budget(picture, old, *, inner=False):
    """Preserve aggregate A5 coverage and windows using only painted placement choices."""
    width, height = picture.size
    alpha = picture.getchannel('A')
    blur = alpha.filter(ImageFilter.GaussianBlur(1.3 if inner else .8))
    secondary = alpha.filter(ImageFilter.GaussianBlur(3.0 if inner else 1.55))
    ranking = [4 * a + 3 * b + 2 * c for a, b, c in zip(alpha.tobytes(), blur.tobytes(),
                                                            secondary.tobytes(), strict=True)]
    if inner:
        # The stock inner layer is entirely nested in the base at the native
        # screen coordinates. Stay inside the new painted shell as well.
        admissible = [value >= 32 for value in alpha.tobytes()]
    else:
        admissible = [True] * (width * height)
    destination = bytearray(width * height)
    old_alpha = old.getchannel('A')
    histogram = old_alpha.histogram()
    for low, high in ((32, 256), (8, 32), (1, 8)):
        levels = [value for value in range(low, high) for _ in range(histogram[value])]
        if not levels:
            continue
        left, top, right, bottom = IO['alpha'](old, low)['bounds']
        sides = ([y * width + left for y in range(top, bottom)], [y * width + right - 1 for y in range(top, bottom)],
                 [top * width + x for x in range(left, right)], [(bottom - 1) * width + x for x in range(left, right)])
        anchors = set()
        for edge in sides:
            valid = [i for i in edge if admissible[i]]
            if valid and not any(destination[i] >= low for i in valid):
                anchors.add(max(valid, key=ranking.__getitem__))
        require(len(anchors) <= len(levels), 'Native alpha budget cannot fill its window edges')
        for index, value in zip(sorted(anchors), levels):
            destination[index] = value
        eligible = [y * width + x for y in range(top, bottom) for x in range(left, right)
                    if admissible[y * width + x] and not destination[y * width + x]]
        require(len(eligible) + len(anchors) >= len(levels), 'Painted core is too small for the upper layer')
        ranked = sorted(eligible, key=ranking.__getitem__, reverse=True)
        for index, value in zip(ranked, reversed(levels[len(anchors):])):
            destination[index] = value
    source = list(picture.get_flattened_data())
    nearest = color_extension(picture)
    output = Image.new('RGBA', picture.size)
    output.putdata([(*(source[i][:3] if source[i][3] >= 32 else nearest[i][:3]), opacity)
                    if opacity else (0, 0, 0, 0) for i, opacity in enumerate(destination)])
    return output


def body_cel(art, action, index):
    if action in ('stand', 'walk'):
        cell = index if action == 'stand' else (4 * WALK_ROW[index % 6] + index // 6)
        name = 'locomotion'
        if action == 'walk':
            direction, phase = divmod(index, 6)
            if phase in (4, 5):
                if direction == 1:
                    cell, name = phase - 4, 'rear-opposite-step'
                elif direction == 3:
                    cell, name = 2 * (phase - 4) + 1, 'gait-counterside'
    elif action == 'trigger':
        cell, name = RATTLE_CELS[index], 'rattle'
    elif action == 'birth':
        cell, name = BIRTH_CELS[index], 'birth-and-fade'
        if index == 7:
            cell, name = 3, 'locomotion'
    else:
        cell, name = FADE_CELS[index], 'birth-and-fade'
    painted, trace = art[name][cell]
    if action == 'trigger' and index == 22:
        # Preserve the original distinct release and settled contact cels.
        angle = -3
        tilted = painted.rotate(angle, expand=True, resample=Image.Resampling.BICUBIC)
        painted = tilted.crop(IO['alpha'](tilted, 32)['bounds'])
        trace = {**trace, 'settleRotationDegrees': angle}
    return painted, {'atlas': name, 'cellIndex': cell, **trace}


def layer_cel(original, base_frame, base_picture, target_frame):
    dx = target_frame['offset'][0] - base_frame['offset'][0]
    dy = target_frame['offset'][1] - base_frame['offset'][1]
    overlay = base_picture.crop((dx, dy, dx + original.width, dy + original.height))
    return alpha_budget(overlay, original, inner=True), {'derivedFrom': 'same registered cloth RGB',
                                                        'sourceViewport': [dx, dy, dx + original.width,
                                                                           dy + original.height]}


def check_layer(path, index, base_picture, base_offset, overlay, offset):
    x, y = offset[0] - base_offset[0], offset[1] - base_offset[1]
    backing = base_picture.crop((x, y, x + overlay.width, y + overlay.height))
    for bottom, top in zip(backing.get_flattened_data(), overlay.get_flattened_data(), strict=True):
        require(top[3] == 0 or (bottom[3] >= 32 and top[:3] == bottom[:3]),
                f'Overlaid silk detail leaks or shifts color: {path} frame {index}')


def check_alpha(path, index, source, painted):
    baseline = IO['measure'](source)
    measured = IO['measure'](painted)
    for level, wanted in baseline.items():
        actual = measured[level]
        require(actual['visiblePixels'] == wanted['visiblePixels'], f'A{level} coverage differs: {path} {index}')
        if wanted['bounds'] is not None:
            require(actual['bounds'] is not None and
                    max(abs(a - b) for a, b in zip(wanted['bounds'], actual['bounds'], strict=True)) <= 1,
                    f'A{level} visible window differs: {path} {index}')
    require(source.getchannel('A').histogram() == painted.getchannel('A').histogram(),
            f'Native A5 fade curve differs: {path} {index}')
    return measured


def native_review(composed, depth):
    board = Image.new('RGBA', (1080, 6 * 147), '#263b35')
    labels = ImageDraw.Draw(board)
    for row, action in enumerate(('stand', 'walk', 'walk', 'trigger', 'birth', 'die')):
        if row == 1:
            positions = [0, 1, 2, 4, 5, 6, 7, 8, 10, 11]
        elif row == 2:
            positions = [12, 13, 14, 16, 17, 18, 19, 20, 22, 23]
        elif action == 'trigger':
            positions = [0, 1, 2, 3, 5, 8, 10, 19, 20, 22]
        else:
            positions = list(range(HEADINGS[action][1]))
        for column, index in enumerate(positions):
            tile = Image.new('RGBA', (100, 138))
            parts = ('cloth',)
            if action in depth:
                direction = index if action == 'stand' else index // 6
                parts = sorted(PARTS, key=depth[action][direction].get)
            for part in parts:
                picture, offset = composed[part, action, index]
                tile.alpha_composite(picture, tuple(offset))
            x, y = 108 * column, 147 * row
            board.alpha_composite(tile, (x, y))
            labels.text((x + 8, y + 134), f'{action} {index:02d}', fill='#f2debf')
    return board


def build(geometry, records, check):
    art = read_art()
    manifest, sources, evidence, composed = [], [], [], {}
    for (part, action), path in PATHS.items():
        entry, raw, stream, metadata = records[part, action]
        contract = geometry['resources'][path]
        source_alias = contract['sourcePixelAlias']
        drafts, traces = {}, {}
        native_frames = [NATIVE['decode_native_frame'](raw, frame) for frame in metadata['frames']]
        for index in sorted(set(source_alias)):
            baseline = native_frames[index]
            if part == 'cladorn':
                base_frame = geometry['resources'][PATHS['cloth', action]]['frames'][index]
                base, _ = composed['cloth', action, index]
                draft, trace = layer_cel(baseline, base_frame, base, contract['frames'][index])
                trace['bodySource'] = IO['record'](HERE / 'frames' / 'cloth' / action / f'frame-{index:02d}.png')
            else:
                picture, trace = body_cel(art, action, index)
                draft = alpha_budget(place_art(picture, baseline), baseline)
            drafts[index], traces[index] = draft, trace
        binary, decoded = IO['encode'](contract, {index: drafts[seed] for index, seed in enumerate(source_alias)})
        rebuilt, _ = NATIVE['inspect_native'](binary, metadata_only=True)
        require(aliases(rebuilt) == source_alias, f'Native repeated pixel payload sequence changed: {path}')
        files, frame_evidence = [], []
        for index, picture in enumerate(decoded):
            expected = contract['frames'][index]
            require(rebuilt['frames'][index]['encodedPixelSha256'] != expected['payloadSha256'],
                    f'Original encoded pixels survived: {path} frame {index}')
            alpha = check_alpha(path, index, native_frames[index], picture)
            if part == 'cladorn':
                base, base_offset = composed['cloth', action, index]
                check_layer(path, index, base, base_offset, picture, expected['offset'])
            name = f'frame-{index:02d}.png'
            file = IO['png_write'](HERE / 'frames' / part / action / name, picture, check)
            composed[part, action, index] = picture, expected['offset']
            files.append({'index': index, **file})
            frame_evidence.append({'index': index, 'offset': expected['offset'], 'size': expected['size'],
                                   'sourceAlias': source_alias[index], 'registeredAlpha': alpha,
                                   **traces[source_alias[index]]})
        common = {'nativePath': path, 'sourceSha256': IO['digest'](raw), 'sourceLoose': False, 'sourcePacked': True}
        output = IO['write'](HERE / 'native' / Path(path).name, binary, check)
        manifest.append({**common, **output, 'frames': files})
        sources.append({**common, 'sourcePackageEntry': entry, 'sourceCompressedSha256': stream, 'metadata': metadata})
        evidence.append({'nativePath': path, 'frames': frame_evidence})
    original_aliases = [row['sha256'] for row in manifest if row['nativePath'] in
                        {PATHS['cloth', action] for action in ('die', 'cry', 'lose')}]
    require(len(set(original_aliases)) == 1, 'Equivalent native fade action files diverged')
    review = IO['png_write'](HERE / 'native-contact.png', native_review(composed, geometry['depth']), check)
    render = IO['json_write'](HERE / 'render-evidence.json', {'schemaVersion': 1, 'items': evidence}, check)
    IO['json_write'](HERE / 'manifest.json',
                     {'schemaVersion': 1, 'mapId': MAP, 'npcId': NPC, 'imageId': ROLE, 'items': manifest,
                      'geometry': IO['record'](HERE / 'source-geometry.json'), 'review': review,
                      'renderEvidence': render, 'nativeRuntimeVerified': False, 'userVisualAccepted': False}, check)
    return manifest, sources


def overlay(base, name, items, sources, check):
    package, index, rows = FIT['package'](base)
    entries = entries_by_path(rows)
    for source in sources:
        path = source['nativePath']
        entry = entries[path]
        raw, compressed = READER.unpack_resource(package, entry)
        require(entry == source['sourcePackageEntry'] and IO['digest'](raw) == source['sourceSha256']
                and compressed == source['sourceCompressedSha256'], f'Base archive target differs: {path}')
    contract = {'schemaVersion': 1, 'sourceArchiveSha256': AUDIT['ARCHIVE_SHA256'],
                'sourcePackage': {'sha256': IO['digest'](package)}, 'sourceIndex': {'sha256': IO['digest'](index)},
                'items': sources}
    folder = HERE / name
    source = IO['json_write'](folder / 'source-contract.json', contract, check)
    manifest = folder / 'manifest.json'
    IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': 'Original Silk Doll NPC30033 art',
                               'sourceContract': source, 'items': items}, check)
    return manifest, contract


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify-client', type=Path)
    parser.add_argument('--base-data', type=Path, default=ORIGINAL)
    parser.add_argument('--overlay', choices=('silk-doll-role28-fixture-v1', 'silk-doll-role28-live-v1'),
                        default='silk-doll-role28-fixture-v1')
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    geometry, records = capture(args.verify_client)
    IO['json_write'](HERE / 'source-geometry.json', geometry, args.check)
    items, sources = build(geometry, records, args.check)
    manifest, contract = overlay(args.base_data, args.overlay, items, sources, args.check)
    if args.fixture:
        FIT['UTIL']['fixture'](args.base_data, manifest, contract, args.check)
    print('Silk Doll NPC30033 verified across nine packed resources and 114 native positions.')


if __name__ == '__main__':
    main()
