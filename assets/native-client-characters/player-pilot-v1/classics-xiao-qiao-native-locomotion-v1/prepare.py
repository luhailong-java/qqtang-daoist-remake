"""Build isolated, Role5-only native Xiao Qiao stand and walk overlays."""

import argparse
from io import BytesIO
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
GUAN = runpy.run_path(str(HERE.parent / 'classics-guan-yu-native-head-motion-v1/prepare.py'))
WALK = runpy.run_path(str(HERE.parent / 'classics-zhao-yun-native-default-walk-v1/prepare.py'))
PAINT = runpy.run_path(str(HERE / 'paint.py'))
IO, FIT, NATIVE, READER = (GUAN[key] for key in ('IO', 'FIT', 'NATIVE', 'READER'))
ORIGINAL, PRISTINE, PREFIX = (GUAN[key] for key in ('ORIGINAL', 'PRISTINE', 'PREFIX'))
ROLE_ID, PART_ID = 5, '10501'
ROLE_SHA = 'aa3c59cb445c08408b642c72d8a83b0fab0cd873aedbf3d1974093ed57ac7384'
LAYER_CFG_SHA = 'de5faf2143bd9b2657985872c3f91313368932aef6798868a9ad90e099a5bcb8'
MASTER = ROOT / 'assets/characters/classics-masters-v1/xiao-qiao/master.json'
PARTS = ('leg', 'cloth', 'face', 'hair', 'cap')
SHARED = {'head': '1', 'body': '1', 'foot': '2'}
BACKING = {'face': 'head', 'leg': 'foot'}
ACTIONS, DIRECTIONS = GUAN['ACTIONS'], GUAN['DIRECTIONS']
PATHS = {(action, part): f'object/{part}/{part}{PART_ID}_{action}.img' for action in ACTIONS for part in PARTS}


def check_config(client):
    with ZipFile(PRISTINE) as archive:
        names = {name.casefold() for name in archive.namelist()}
        consumers = {binding: [] for binding in PATHS}
        role = None
        players = 0
        for member in archive.namelist():
            match = GUAN['INI_RE'].fullmatch(member)
            if not match:
                continue
            players += 1
            role_id = int(match[1])
            raw = archive.read(member)
            settings = GUAN['ini'](raw)
            if role_id == ROLE_ID:
                role = member[len(PREFIX):]
                if IO['digest'](raw) != ROLE_SHA or (client and (client / role).read_bytes() != raw):
                    raise ValueError('Role5 INI changed')
                for action in ACTIONS:
                    if {part: settings[action].get(part) for part in SHARED} != SHARED:
                        raise ValueError(f'Changed Role5 shared layers: {action}')
            for (action, part), roles in consumers.items():
                if settings.has_section(action) and settings[action].get(part) == PART_ID:
                    roles.append(role_id)
        if players != 109 or not role or any(roles != [ROLE_ID] for roles in consumers.values()):
            raise ValueError('A Xiao Qiao asset no longer has exactly one original consumer')
        role_cfg = Path(role).with_suffix('.cfg')
        if (PREFIX + role_cfg.as_posix()).casefold() in names or (client and (client / role_cfg).exists()):
            raise ValueError('A compiled Role5 file shadows the original defaults')
        for path in PATHS.values():
            if (PREFIX + path).casefold() in names or (client and (client / path).exists()):
                raise ValueError(f'A loose asset shadows {path}')
        layer_ini = 'object/player/player_z.ini'
        layer_cfg = 'object/player/player_z.cfg'
        order = archive.read(PREFIX + layer_ini)
        compiled = archive.read(PREFIX + layer_cfg)
        if IO['digest'](order) != GUAN['LAYER_SHA'] or IO['digest'](compiled) != LAYER_CFG_SHA:
            raise ValueError('Pinned layer order changed')
        if client and ((client / layer_ini).read_bytes() != order or (client / layer_cfg).read_bytes() != compiled):
            raise ValueError('Live layer order differs')
        layers = GUAN['ini'](order)
        depths = {action: [{part: layers.getint(action, f'{part}_z_{direction}') for part in (*PARTS, *SHARED)}
                           for direction in DIRECTIONS] for action in ACTIONS}
        return {'roleIni': {'file': role, 'sha256': ROLE_SHA}, 'playerIniCount': players,
                'consumers': {PATHS[key]: roles for key, roles in consumers.items()},
                'layerIni': {'file': layer_ini, 'sha256': GUAN['LAYER_SHA']},
                'layerCfg': {'file': layer_cfg, 'sha256': LAYER_CFG_SHA}, 'layerDepths': depths,
                'sharedLayerIds': SHARED, 'directionOrder': DIRECTIONS}


def capture(client):
    geometry = IO['capture'](PATHS.values())
    geometry.update(check_config(client))
    package, index, rows = FIT['package'](ORIGINAL)
    with ZipFile(PRISTINE) as archive:
        if archive.read(PREFIX + 'data/object.idx') != index:
            raise ValueError('Pinned archive and index disagree')
    entries = GUAN['record_index'](rows)
    stock = {}
    for (action, part), path in PATHS.items():
        entry = entries[path]
        raw, stream = READER.unpack_resource(package, entry)
        metadata, _ = NATIVE['inspect_native'](raw, metadata_only=True)
        envelope = (metadata['version'], metadata['directions'], metadata['declaredCanvas'],
                    metadata['frameCount'], metadata['trailingByteLength'], metadata['strictDeclaredStructureAccepted'])
        if envelope != (65536, 4, [100, 100], ACTIONS[action], 0, True):
            raise ValueError(f'Source framing changed: {path}')
        if any(frame['empty'] or frame['pixelMode'] != 3 for frame in metadata['frames']):
            raise ValueError(f'Unexpected source pixel mode: {path}')
        frames = [NATIVE['decode_native_frame'](raw, frame) for frame in metadata['frames']]
        span = ACTIONS[action] // 4
        mirrors = {left + 2 * span: left for left in range(span)
                   if ImageOps.mirror(frames[left]).size == frames[left + 2 * span].size
                   and ImageOps.mirror(frames[left]).tobytes() == frames[left + 2 * span].tobytes()}
        geometry['resources'][path].update(sourceAliasGroups=GUAN['alias_groups'](metadata['frames']),
                                            exactMirrorPairs=[[right, left] for left, right in mirrors.items()])
        stock[path] = (entry, stream, metadata, frames, mirrors)
    return geometry, stock


def master_colors():
    inputs = IO['read'](MASTER)
    proof = MASTER.with_name('diagnostic-128.png')
    proof_record = IO['record'](proof)
    proof_entry, = [item for item in inputs['diagnostics'] if item['size'] == 128]
    if proof_record != {key: proof_entry[key] for key in ('file', 'sha256')}:
        raise ValueError('Xiao Qiao approved palette proof changed')
    if IO['record'](ROOT / inputs['packagedMaster']['file']) != inputs['packagedMaster']:
        raise ValueError('Xiao Qiao approved master changed')
    return PAINT['palette'](IO['load_image'](proof)), {
        'master': inputs['packagedMaster'], 'proof': proof_record, 'masterReceipt': IO['record'](MASTER),
        'layerDrawings': IO['record'](HERE / 'paint.py'), 'swatchCoordinates': PAINT['SWATCHES'],
    }


def frame_pose(part, direction, phase, colors, frame, baseline, backing):
    art = PAINT['draw_part'](part, direction, phase, colors)
    ink = art.crop(art.getchannel('A').getbbox())
    left, top, right, bottom = frame['alpha']['8']['bounds']
    drawing = Image.new('RGBA', tuple(frame['size']))
    scaled = ink.convert('RGBa').resize((right - left, bottom - top), Image.Resampling.LANCZOS)
    drawing.paste(scaled.convert('RGBA'), (left, top))
    if backing is None:
        picture = WALK['register'](ink, baseline, part, frame, 0.0, part)[0]
        if part in ('hair', 'cap'):
            return polish_edge(picture, drawing, fade=True)
        return picture

    own = drawing.getchannel('A')
    target = Image.new('L', drawing.size)
    backing_image, offset = backing
    target.paste(backing_image.getchannel('A'), tuple(a - b for a, b in zip(offset, frame['offset'], strict=True)))
    # The lower shared geometry influences ranking at the seam. The added
    # coverage stays within the painted edge feather and uses its own colors.
    spread, bias = (7, .95) if part == 'leg' else (5, .65)
    feather = ImageChops.subtract(own.filter(ImageFilter.MaxFilter(spread)), own)
    weights = ImageChops.multiply(target, feather).point(lambda value: round(value * bias))
    pixels = list(drawing.get_flattened_data())
    rank = weights.tobytes()
    width = drawing.width
    colored = [index for index, cell in enumerate(pixels) if cell[3] >= 48]
    for index, gain in enumerate(rank):
        if not gain:
            continue
        red, green, blue, alpha = pixels[index]
        if alpha < 16:
            x, y = index % width, index // width
            nearest = min(colored, key=lambda point: (point % width - x) ** 2 + (point // width - y) ** 2)
            red, green, blue = pixels[nearest][:3]
        pixels[index] = (red, green, blue, min(255, alpha + gain))
    drawing.putdata(pixels)
    picture = WALK['budget_alpha'](drawing, baseline)
    return polish_edge(picture, drawing, fade=False) if part == 'face' else picture


def polish_edge(picture, drawing, fade):
    """Keep the painted contour softly antialiased through native registration."""
    width = picture.width
    source = list(drawing.get_flattened_data())
    painted = [index for index, (r, g, b, alpha) in enumerate(source) if alpha >= 80 and max(r, g, b) >= 36]
    repaired = []
    for index, (red, green, blue, alpha) in enumerate(picture.get_flattened_data()):
        coverage = source[index][3]
        if alpha and (max(red, green, blue) < 33 or (fade and coverage < 24)):
            x, y = index % width, index // width
            nearest = min(painted, key=lambda point: (point % width - x) ** 2 + (point // width - y) ** 2)
            red, green, blue = source[nearest][:3]
        if fade and alpha >= 32 and coverage < 72:
            alpha = min(alpha, max(40, 2 * coverage))
        repaired.append((red, green, blue, alpha))
    corrected = Image.new('RGBA', picture.size)
    corrected.putdata(repaired)
    return corrected


def separate_aliases(art, previous, part, direction, phase, frame):
    """Retain different source cels with a small authored lighting change."""
    width, height = art.size
    for amount in (0, 1, -1, 2, -2, 3, -3, 4, -4):
        picture = art
        if amount:
            # A single painted ramp rises toward the leading side of the layer.
            # Alpha and the existing registered silhouette never change.
            pixels = []
            for index, (red, green, blue, alpha) in enumerate(art.get_flattened_data()):
                position = index % width / max(1, width - 1)
                if direction == 'left':
                    position = 1 - position
                gain = round(amount * (3 + 5 * position))
                pixels.append(tuple(max(0, min(255, channel + gain)) for channel in (red, green, blue)) + (alpha,))
            picture = Image.new('RGBA', (width, height))
            picture.putdata(pixels)
        payload = NATIVE['encode_pixels'](picture, frame['pixelMode'])
        key = (picture.size, IO['digest'](payload))
        if key not in previous:
            previous.add(key)
            return picture, amount
    raise ValueError(f'Painted {part} {direction} phase {phase} shares a distinct native cel')


def encode(geometry, stock, shared, check):
    colors, nameplates = master_colors()
    manifest, sources, composed, traces = [], [], {}, []
    for (action, part), path in PATHS.items():
        contract = geometry['resources'][path]
        entry, stream, original, baselines, mirrors = stock[path]
        aliases = contract['sourceAliasGroups']
        span = ACTIONS[action] // 4
        pictures, shading, distinct = {}, {}, set()
        for index in sorted(set(aliases)):
            direction, phase = divmod(index, span)
            if index in mirrors:
                pictures[index] = ImageOps.mirror(pictures[aliases[mirrors[index]]])
                key = (pictures[index].size, IO['digest'](NATIVE['encode_pixels'](pictures[index], 3)))
                if key in distinct:
                    raise ValueError(f'Mirrored register unexpectedly merged a cel: {path}[{index}]')
                distinct.add(key)
                shading[index] = shading[aliases[mirrors[index]]]
                continue
            frame = contract['frames'][index]
            backing = shared.get((action, BACKING.get(part), index))
            pose = frame_pose(part, DIRECTIONS[direction], phase, colors, frame, baselines[index], backing)
            pictures[index], shading[index] = separate_aliases(
                pose, distinct, part, DIRECTIONS[direction], phase, frame)
        binary, decoded = IO['encode'](contract, {index: pictures[alias] for index, alias in enumerate(aliases)})
        rebuilt, _ = NATIVE['inspect_native'](binary, metadata_only=True)
        if GUAN['alias_groups'](rebuilt['frames']) != aliases:
            raise ValueError(f'Native alias groups changed in {path}')
        for left, right in mirrors.items():
            if ImageOps.mirror(decoded[right]).tobytes() != decoded[left].tobytes():
                raise ValueError(f'Native facing mirror changed in {path}[{left}]')
        files, evidence = [], []
        for index, picture in enumerate(decoded):
            frame = contract['frames'][index]
            if rebuilt['frames'][index]['encodedPixelSha256'] == frame['payloadSha256']:
                raise ValueError(f'Old native pixels remain in {path}[{index}]')
            direction, phase = divmod(index, span)
            file = IO['png_write'](HERE / 'frames' / action / part / f'{DIRECTIONS[direction]}-{phase}.png', picture, check)
            files.append({'index': index, **file})
            evidence.append({'index': index, 'alias': aliases[index], 'direction': DIRECTIONS[direction],
                             'phase': phase, 'offset': frame['offset'], 'size': frame['size'],
                             'registeredAlpha': GUAN['registered_alpha'](path, index, frame, picture),
                             'phaseLightRamp': shading[aliases[index]]})
            composed[action, part, index] = (picture, frame['offset'])
        common = {'nativePath': path, 'sourceSha256': contract['sourceSha256'], 'sourcePacked': True, 'sourceLoose': False}
        item = IO['write'](HERE / 'native' / Path(path).name, binary, check)
        manifest.append({**common, **item, 'frames': files})
        sources.append({**common, 'sourcePackageEntry': entry, 'sourceCompressedSha256': stream, 'metadata': original})
        traces.append({'nativePath': path, 'frames': evidence})
    return manifest, sources, composed, {'paletteSource': nameplates, 'resources': traces}


def composite(composed, depths, action, index):
    span = ACTIONS[action] // 4
    layers = [part for part in sorted(PARTS, key=depths[action][index // span].get)]
    tile = Image.new('RGBA', (100, 100))
    for part in layers:
        layer, offset = composed[action, part, index]
        tile.alpha_composite(layer, tuple(offset))
    return tile


def load_underlays(base):
    package, _, rows = FIT['package'](base)
    entries = GUAN['record_index'](rows)
    hashes = {}
    shared = {}
    for action in ACTIONS:
        for part, ident in SHARED.items():
            path = f'object/{part}/{part}{ident}_{action}.img'
            raw, _ = READER.unpack_resource(package, entries[path])
            metadata, _ = NATIVE['inspect_native'](raw, metadata_only=True)
            hashes[path] = IO['digest'](raw)
            if metadata['frameCount'] != ACTIONS[action]:
                raise ValueError(f'Unexpected shared layer frame count: {path}')
            for frame in metadata['frames']:
                key = (action, part, frame['index'])
                shared[key] = (NATIVE['decode_native_frame'](raw, frame), frame['frameOffset'])
    return shared, hashes


def remaining_underlays(shared, hashes, previous, changed, depths):
    result = {'sharedResources': hashes, 'positions': {}}
    for action in ACTIONS:
        span = ACTIONS[action] // 4
        result['positions'][action] = []
        for index in range(ACTIONS[action]):
            direction, phase = divmod(index, span)
            ordered = sorted((*PARTS, *SHARED), key=depths[action][direction].get, reverse=True)
            samples = {}
            for label, private in (('original', previous), ('candidate', changed)):
                used = Image.new('L', (100, 100))
                count = {}
                for part in ordered:
                    key = (action, part, index)
                    image, offset = (shared if part in SHARED else private)[key]
                    mask = Image.new('L', (100, 100))
                    mask.paste(image.getchannel('A'), tuple(offset))
                    if part in SHARED:
                        uncovered = ImageChops.multiply(mask, ImageOps.invert(used))
                        count[part] = sum(uncovered.histogram()[32:])
                    used = ImageChops.screen(used, mask)
                samples[label] = count
            result['positions'][action].append({'index': index, 'direction': DIRECTIONS[direction],
                                                'phase': phase, **samples})
    return result


def preview(geometry, composed, check):
    tiles = {action: [composite(composed, geometry['layerDepths'], action, index) for index in range(count)]
             for action, count in ACTIONS.items()}
    board = Image.new('RGBA', (7 * 108, 4 * 132), '#253c39')
    draw = ImageDraw.Draw(board)
    box = (22, 22, 78, 84)
    dimensions = (100, 111)
    for direction, name in enumerate(DIRECTIONS):
        stand = tiles['stand'][direction]
        walk = tiles['walk'][6 * direction:6 * (direction + 1)]
        for column, tile in enumerate([stand, *walk]):
            x, y = column * 108, direction * 132
            board.alpha_composite(tile.crop(box).resize(dimensions, Image.Resampling.NEAREST), (x + 4, y + 3))
            label = 'stand' if column == 0 else f'walk {column - 1}'
            draw.text((x + 8, y + 116), f'{name} {label}', fill='#f2dfc5')
    result = {'contact': IO['png_write'](HERE / 'review' / 'contact.png', board, check), 'walk': {}}
    for index, direction in enumerate(DIRECTIONS):
        frames = [tile.crop(box).resize((112, 124), Image.Resampling.NEAREST)
                  for tile in tiles['walk'][6 * index:6 * (index + 1)]]
        buffer = BytesIO()
        frames[0].save(buffer, 'PNG', save_all=True, append_images=frames[1:], duration=90, loop=0, disposal=0, blend=0)
        result['walk'][direction] = IO['write'](HERE / 'review' / f'{direction}.apng', buffer.getvalue(), check)
    return result


def overlay(base, folder, items, sources, check):
    package, index, rows = FIT['package'](base)
    entries = GUAN['record_index'](rows)
    for source in sources:
        path = source['nativePath']
        entry = entries[path]
        raw, stream = READER.unpack_resource(package, entry)
        if (entry != source['sourcePackageEntry'] or IO['digest'](raw) != source['sourceSha256']
                or stream != source['sourceCompressedSha256']):
            raise ValueError(f'Base archive no longer contains the fixed Xiao Qiao source {path}')
    contract = {'schemaVersion': 1, 'sourceArchiveSha256': READER.ARCHIVE_SHA256,
                'sourcePackage': {'sha256': IO['digest'](package)}, 'sourceIndex': {'sha256': IO['digest'](index)},
                'items': sources}
    directory = HERE / folder
    source = IO['json_write'](directory / 'source-contract.json', contract, check)
    manifest = directory / 'manifest.json'
    IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': 'Original Xiao Qiao Role5 stand and walk',
                               'sourceContract': source, 'items': items}, check)
    return manifest, contract


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify-client', type=Path)
    parser.add_argument('--base-data', type=Path, default=ORIGINAL)
    parser.add_argument('--overlay', choices=('xiao-role5-stock-v1', 'xiao-role5-live-v1'), default='xiao-role5-stock-v1')
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    geometry, stock = capture(args.verify_client)
    geometry_path = IO['json_write'](HERE / 'source-geometry.json', geometry, args.check)
    shared, hashes = load_underlays(args.base_data)
    items, sources, composed, traces = encode(geometry, stock, shared, args.check)
    source_composite = {(action, part, index): (picture, frame['offset'])
                        for (action, part), path in PATHS.items()
                        for index, (picture, frame) in enumerate(zip(stock[path][3], geometry['resources'][path]['frames'], strict=True))}
    traces['sharedVisibilityA32'] = remaining_underlays(shared, hashes, source_composite, composed, geometry['layerDepths'])
    art = IO['json_write'](HERE / 'render-evidence.json', traces, args.check)
    proofs = preview(geometry, composed, args.check)
    manifest, contract = overlay(args.base_data, args.overlay, items, sources, args.check)
    IO['json_write'](HERE / 'manifest.json', {'schemaVersion': 1, 'roleId': ROLE_ID, 'sourceGeometry': geometry_path,
                     'artEvidence': art, 'review': proofs, 'items': items, 'nativeRuntimeVerified': False}, args.check)
    if args.fixture:
        FIT['UTIL']['fixture'](args.base_data, manifest, contract, args.check)
    print('Xiao Qiao Role5: 10 original native resources across 140 frame slots.')


if __name__ == '__main__':
    main()
