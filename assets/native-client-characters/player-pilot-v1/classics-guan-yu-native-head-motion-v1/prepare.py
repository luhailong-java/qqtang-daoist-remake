"""Build Guan Yu's original private native standing and walking head layers."""

import argparse
from configparser import ConfigParser
from pathlib import Path
import re
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
IO = runpy.run_path(str(ROOT / 'assets/maps/spring-native-tutorial-bun-completion-v1/standing/native_frame_codec.py'))
FIT = runpy.run_path(str(ROOT / 'assets/maps/spring-native-treasure-break-props-v1/prepare.py'))
NATIVE, READER = IO['NATIVE'], IO['NATIVE']['reader']
ORIGINAL = FIT['ORIGINAL']
PRISTINE = ORIGINAL / 'QQTang-Local-v1.3.4.zip'
PLAN = HERE.parent / 'classics-production-plan-20261129/production-plan-v1.json'
PREFIX = 'QQTang-Local/runtime/client-patched/'
ROLE_ID = 1
PART_ID = '10101'
DIRECTIONS = ('right', 'up', 'left', 'down')
ACTIONS = {'stand': 4, 'walk': 24}
PARTS = ('hair', 'face')
PATHS = [(action, part, f'object/{part}/{part}{PART_ID}_{action}.img')
         for action in ACTIONS for part in PARTS]
INI_RE = re.compile(re.escape(PREFIX) + r'object/player/player(\d+)\.ini', re.I)
ROLE_SHA = 'cc8a4fdccebe3ef6b84a4eec10343c68f6ad31aad55a8ff209d8f4445932956d'
LAYER_SHA = '17e6ba5775cadb8ae57cfb341587acefedbaefdb22b396b598036e5e97496276'
# The loose fabric and beard move slightly at six stride phases. The painted
# pixels around the top of each piece stay still, tied to the native frame origin.
TIP_SWAY = (0.0, -.32, -.72, 0.0, .34, .73)


def ini(payload):
    result = ConfigParser(interpolation=None)
    result.read_string(payload.decode('gb18030'))
    return result


def record_index(rows):
    return {row['path'].replace('\\', '/').casefold(): row for row in rows}


def alias_groups(frames):
    first = {}
    return [first.setdefault((frame['width'], frame['height'], frame['encodedPixelSha256']), frame['index'])
            for frame in frames]


def capture(client):
    assignment, = [record for record in IO['read'](PLAN)['roster'] if record['sourceRoleId'] == ROLE_ID]
    if assignment['slug'] != 'guan-yu' or not assignment['newDirectionProductionAuthorized']:
        raise ValueError('Current roster does not assign original Guan Yu to Role1')
    contracts = IO['capture']([path for _, _, path in PATHS])
    package, index, rows = FIT['package'](ORIGINAL)
    entries = record_index(rows)
    bindings = {(action, part): [] for action, part, _ in PATHS}
    with ZipFile(PRISTINE) as archive:
        stock_names = {name.casefold(): name for name in archive.namelist()}
        if archive.read(PREFIX + 'data/object.idx') != index:
            raise ValueError('Native archive and fixed package index differ')
        player_count = 0
        role_member = None
        for member_name in archive.namelist():
            match = INI_RE.fullmatch(member_name)
            if not match:
                continue
            role_id = int(match[1])
            payload = archive.read(member_name)
            action_ini = ini(payload)
            player_count += 1
            if role_id == ROLE_ID:
                role_member = member_name
                if IO['digest'](payload) != ROLE_SHA:
                    raise ValueError('Pinned Role1 defaults changed')
                if client and IO['digest']((client / member_name[len(PREFIX):]).read_bytes()) != ROLE_SHA:
                    raise ValueError('Client Role1 defaults differ from fixed archive')
            for (action, part), consumers in bindings.items():
                if action_ini.has_section(action) and action_ini[action].get(part) == PART_ID:
                    consumers.append(role_id)
        if player_count != 109 or not role_member or any(ids != [ROLE_ID] for ids in bindings.values()):
            raise ValueError('A Role1 private head layer has an unexpected consumer')
        layer_file = PREFIX + 'object/player/player_z.ini'
        layer_raw = archive.read(layer_file)
        if IO['digest'](layer_raw) != LAYER_SHA:
            raise ValueError('Fixed layer order changed')
        if client and IO['digest']((client / layer_file[len(PREFIX):]).read_bytes()) != LAYER_SHA:
            raise ValueError('Client layering differs from fixed archive')
        layer_config = ini(layer_raw)
        layer_depth = {action: [{part: layer_config.getint(action, f'{part}_z_{direction}') for part in PARTS}
                                for direction in DIRECTIONS] for action in ACTIONS}

    stock = {}
    for action, part, path in PATHS:
        entry = entries[path]
        raw, stream = READER.unpack_resource(package, entry)
        metadata, _ = NATIVE['inspect_native'](raw, metadata_only=True)
        if (metadata['version'], metadata['directions'], metadata['declaredCanvas'], metadata['frameCount'],
                metadata['trailingByteLength']) != (65536, 4, [100, 100], ACTIONS[action], 0):
            raise ValueError(f'Unexpected DIMG frame contract: {path}')
        if (any(frame['empty'] or frame['pixelMode'] != 3 for frame in metadata['frames'])
                or (PREFIX + path).casefold() in stock_names or (client and (client / path).exists())):
            raise ValueError(f'Unexpected empty frame, pixel mode, or loose shadow: {path}')
        stock[path] = (entry, raw, stream, metadata)
        contracts['resources'][path]['sourceAliasGroups'] = alias_groups(metadata['frames'])
    contracts.update({'schemaVersion': 1, 'roleId': ROLE_ID, 'assignment': IO['record'](PLAN),
                      'playerIni': {'member': role_member, 'sha256': ROLE_SHA,
                                    'playerFilesExamined': player_count,
                                    'exactConsumers': {f'{action}.{part}': roles
                                                       for (action, part), roles in bindings.items()}},
                      'layerIni': {'member': layer_file, 'sha256': LAYER_SHA, **layer_depth},
                      'directionOrder': DIRECTIONS})
    return contracts, stock


def source_cells(master):
    width, height = master.size
    return {(part, direction): (width * direction // 4, height * row // 2,
                               width * (direction + 1) // 4, height * (row + 1) // 2)
            for row, part in enumerate(PARTS) for direction in range(4)}


def stride(art, amount):
    if not amount:
        return art
    width, height = art.size
    upscale = art.convert('RGBa').resize((width * 4, height * 4), Image.Resampling.LANCZOS)
    animated = Image.new('RGBa', upscale.size)
    for y in range(upscale.height):
        end_weight = max(0.0, (y / (upscale.height - 1) - .45) / .55) ** 2
        strip = upscale.crop((0, y, upscale.width, y + 1))
        strip = strip.transform(strip.size, Image.Transform.AFFINE, (1, 0, -4 * amount * end_weight, 0, 1, 0),
                                resample=Image.Resampling.BICUBIC)
        animated.paste(strip, (0, y))
    return animated.resize(art.size, Image.Resampling.LANCZOS).convert('RGBA')


def registered_alpha(path, index, expected, portrait):
    actual = IO['measure'](portrait)
    for level in ('8', '32'):
        source, output = expected['alpha'][level], actual[level]
        if (not output['bounds']
                or max(abs(a - b) for a, b in zip(source['bounds'], output['bounds'], strict=True)) > 1
                or abs(output['visiblePixels'] / source['visiblePixels'] - 1) > .12):
            raise ValueError(f'Native alpha shifted in {path} frame {index}: {source} vs {output}')
    return actual


def native_roundtrip(picture, mode):
    raw = NATIVE['encode_pixels'](picture, mode)
    rgba = READER.decode_frame_pixels(raw, mode, *picture.size)
    return Image.frombytes('RGBA', picture.size, rgba)


def move_tail_folds(layer, amount):
    """Shift the cloth sheen inside its opaque silhouette at a narrow step."""
    width, height = layer.size
    base = layer.load()
    result = layer.copy()
    pixels = result.load()
    for y in range(height // 2, height):
        weight = abs(amount) * (y - height / 2) / (height / 2)
        for x in range(1, width - 1):
            red, green, blue, alpha = base[x, y]
            moved = base[x + (1 if amount > 0 else -1), y]
            if alpha >= 224 and moved[3] >= 224:
                values = (round(a + weight * (b - a)) for a, b in zip((red, green, blue), moved[:3], strict=True))
                pixels[x, y] = (*values, alpha)
    return result


def fit_stride(layer, amount, path, frame, used):
    for sway in (amount, 0.0, .16, -.16, .27, -.27, .38, -.38, .5, -.5):
        animated = stride(layer, sway)
        measured = native_roundtrip(animated, frame['pixelMode'])
        identity = (measured.size, IO['digest'](measured.tobytes()))
        if identity in used:
            continue
        try:
            registered_alpha(path, frame['index'], frame, measured)
        except ValueError:
            continue
        used.add(identity)
        return animated, {'tipSwayPx': sway}
    for folds in (.35, -.35, .6, -.6):
        animated = move_tail_folds(layer, folds)
        measured = native_roundtrip(animated, frame['pixelMode'])
        identity = (measured.size, IO['digest'](measured.tobytes()))
        if identity not in used:
            registered_alpha(path, frame['index'], frame, measured)
            used.add(identity)
            return animated, {'tipSwayPx': 0.0, 'tailFoldShiftPx': folds}
    raise ValueError(f"Distinct native step could not be kept in {path} frame {frame['index']}")


def tapered_rear_tail(master, region, path, frame):
    """Tuck the broad rear ribbon inward in the last rising rear stride."""
    piece = master.crop(region)
    boundary = piece.getchannel('A').point(lambda opacity: 255 if opacity >= 8 else 0).getbbox()
    width, height = frame['size']
    w, h = width * 4, height * 4
    portrait = piece.crop(boundary).convert('RGBa').resize((w, h), Image.Resampling.LANCZOS)
    for taper in (.22, .28, .34, .40):
        laid_out = Image.new('RGBa', (w, h))
        for y in range(h):
            amount = max(0, (y / (h - 1) - .38) / .62)
            span = round(w * (1 - amount * taper))
            strip = portrait.crop((0, y, w, y + 1)).resize((span, 1), Image.Resampling.LANCZOS)
            laid_out.paste(strip, ((w - span) // 2, y))
        result = laid_out.resize((width, height), Image.Resampling.LANCZOS).convert('RGBA')
        try:
            registered_alpha(path, frame['index'], frame, native_roundtrip(result, frame['pixelMode']))
        except ValueError:
            continue
        return result, {'atlasCell': region, 'cropInRegion': boundary, 'rearRibbonTaper': taper}
    raise ValueError('The painted rear ribbon cannot fit its final stride window')


def encode(geometry, stock, check):
    master_path = HERE / 'head-layers-master.png'
    receipt = HERE / 'head-layers-master.png.generation.json'
    master_art = IO['load_image'](master_path)
    master_record = IO['record'](master_path)
    if master_record['sha256'] != IO['read'](receipt)['sha256']:
        raise ValueError('Head sprite atlas differs from its original generation receipt')
    cells = source_cells(master_art)
    items, source_items, composed, evidence = [], [], {}, []
    for action, part, path in PATHS:
        contract = geometry['resources'][path]
        entry, raw, stream, metadata = stock[path]
        aliases = contract['sourceAliasGroups']
        distinct, used = {}, set()
        frames = contract['frames']
        for position in sorted(set(aliases)):
            direction, phase = (position, 0) if action == 'stand' else divmod(position, 6)
            box = cells[part, direction]
            baseline = NATIVE['decode_native_frame'](raw, metadata['frames'][position])
            # Register existing painted layers in each native geometry. Pixel
            # data from the source only supplies alpha measurements and dimensions.
            if (action, part, position) == ('walk', 'hair', 11):
                layer, matched = tapered_rear_tail(master_art, box, path, frames[position])
            else:
                layer, matched = FIT['authored_window']((master_path, box), baseline)
            amount = TIP_SWAY[phase] * (1 if part == 'hair' else .55)
            swayed, motion = fit_stride(layer, amount, path, frames[position], used)
            distinct[position] = (swayed, {**matched, **motion})
        binary, decoded = IO['encode'](contract, {i: distinct[alias][0] for i, alias in enumerate(aliases)})
        encoded_meta, _ = NATIVE['inspect_native'](binary, metadata_only=True)
        if alias_groups(encoded_meta['frames']) != aliases:
            raise ValueError(f'The original distinct and repeated frame groups changed in {path}')
        traces, files = [], []
        for position, portrait in enumerate(decoded):
            frame, alias = frames[position], aliases[position]
            actual_alpha = registered_alpha(path, position, frame, portrait)
            file = IO['png_write'](HERE / action / part / f'frame-{position:02d}.png', portrait, check)
            files.append({'index': position, **file})
            traces.append({'index': position, 'sourceAlias': alias, 'offset': frame['offset'], 'size': frame['size'],
                           'registeredAlpha': actual_alpha, **distinct[alias][1]})
            if portrait.tobytes() != decoded[alias].tobytes():
                raise ValueError(f'Alias changed in {path} frame {position}')
            composed[action, part, position] = (portrait, frame['offset'])
        common = {'nativePath': path, 'sourceSha256': contract['sourceSha256'], 'sourcePacked': True, 'sourceLoose': False}
        item = {**common, **IO['write'](HERE / action / Path(path).name, binary, check), 'frames': files}
        items.append(item)
        source_items.append({**common, 'sourcePackageEntry': entry, 'sourceCompressedSha256': stream, 'metadata': metadata})
        evidence.append({'nativePath': path, 'frames': traces, 'master': master_record, 'generation': IO['record'](receipt)})
    preview = IO['png_write'](HERE / 'native-review.png', render_review(composed, geometry['layerIni']), check)
    metrics = IO['json_write'](HERE / 'render-evidence.json', {'schemaVersion': 1, 'items': evidence}, check)
    IO['json_write'](HERE / 'manifest.json', {'schemaVersion': 1, 'roleId': ROLE_ID, 'items': items,
                     'sourceGeometry': IO['record'](HERE / 'source-geometry.json'), 'preview': preview,
                     'renderEvidence': metrics, 'nativeRuntimeVerified': False, 'userVisualAccepted': False}, check)
    return items, source_items


def render_review(composed, layers):
    positions = 7
    board = Image.new('RGBA', (positions * 101, len(DIRECTIONS) * 105), '#263b35')
    labels = ImageDraw.Draw(board)
    for direction, facing in enumerate(DIRECTIONS):
        for column in range(positions):
            action, index = ('stand', direction) if column == 0 else ('walk', direction * 6 + column - 1)
            tile = Image.new('RGBA', (100, 100))
            depth = layers[action][direction]
            for part in sorted(PARTS, key=depth.get):
                picture, position = composed[action, part, index]
                tile.alpha_composite(picture, tuple(position))
            x, y = column * 101, direction * 105
            board.alpha_composite(tile, (x, y))
            labels.text((x + 6, y + 78), f'{facing}  {"stand" if column == 0 else column}', fill='#f2debf')
    return board


def overlay(base, name, items, sources, check):
    package, index, rows = FIT['package'](base)
    entries = record_index(rows)
    for pinned in sources:
        current = entries[pinned['nativePath']]
        raw, stream = READER.unpack_resource(package, current)
        if (current != pinned['sourcePackageEntry'] or IO['digest'](raw) != pinned['sourceSha256']
                or stream != pinned['sourceCompressedSha256']):
            raise ValueError(f"Proposed package does not contain the original {pinned['nativePath']}")
    directory = HERE / name
    contract = {'schemaVersion': 1, 'sourceArchiveSha256': 'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7',
                'sourcePackage': {'sha256': IO['digest'](package)}, 'sourceIndex': {'sha256': IO['digest'](index)},
                'items': sources}
    source = IO['json_write'](directory / 'source-contract.json', contract, check)
    manifest = directory / 'manifest.json'
    IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': 'Original Guan Yu standing and walking head layers',
                               'sourceContract': source, 'items': items}, check)
    return manifest, contract


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify-client', type=Path)
    parser.add_argument('--base-data', type=Path, default=ORIGINAL)
    parser.add_argument('--overlay', choices=('guan-head-fixture-v1', 'guan-head-live-v1'), default='guan-head-fixture-v1')
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    geometry, stock = capture(args.verify_client)
    IO['json_write'](HERE / 'source-geometry.json', geometry, args.check)
    items, sources = encode(geometry, stock, args.check)
    manifest, contract = overlay(args.base_data, args.overlay, items, sources, args.check)
    if args.fixture:
        FIT['UTIL']['fixture'](args.base_data, manifest, contract, args.check)
    print('Four original Guan Yu native head sequences verified across 56 positions.')


if __name__ == '__main__':
    main()
