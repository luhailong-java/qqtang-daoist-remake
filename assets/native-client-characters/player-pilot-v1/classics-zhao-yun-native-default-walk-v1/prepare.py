"""Build the private native Zhao Yun walking layers from original gait drawings."""

import argparse
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageFilter, ImageOps


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
STAND_DIR = HERE.parent / 'classics-zhao-yun-native-default-stand-v1'
STAND = runpy.run_path(str(STAND_DIR / 'prepare.py'))
GUAN, IO, FIT = (STAND[key] for key in ('GUAN', 'IO', 'FIT'))
NATIVE, READER, ORIGINAL = (STAND[key] for key in ('NATIVE', 'READER', 'ORIGINAL'))
DIRECTIONS, SHARED = STAND['DIRECTIONS'], STAND['SHARED']
PARTS = tuple(STAND['PATHS'])
PATHS = {part: f'object/{part}/{part}10401_walk.img' for part in PARTS}
DRAWN = {'cloth': 'walking-armor', 'leg': 'walking-boots'}
PHASES = ('center', 'contact-a', 'lift-a', 'center-b', 'contact-b', 'lift-b')
ROWS = {1: 0, 2: 1, 4: 2, 5: 3}
# Stride sway, in native output pixels. The shell follows the actor while
# the top of the plume and the hanging hair move progressively at each lift.
SWAYS = {'cap': (0.0, .30, .70, 0.0, -.33, -.68),
         'hair': (0.0, -.26, -.66, 0.0, .31, .72),
         'face': (0.0, .24, .46, -.22, -.37, -.55)}


def capture(client):
    standing, _ = STAND['capture'](None)
    package, index, rows = FIT['package'](ORIGINAL)
    entries = GUAN['record_index'](rows)
    contracts = IO['capture'](PATHS.values())
    if client:
        for binding in ('playerIni', 'layerIni'):
            origin = standing[binding]
            path = client / origin['member'][len(STAND['PREFIX']):]
            if IO['digest'](path.read_bytes()) != origin['sha256']:
                raise ValueError(f'Client file differs from the fixed native route: {path}')
    with GUAN['ZipFile'](STAND['PRISTINE']) as archive:
        names = {name.casefold() for name in archive.namelist()}
        layer_config = GUAN['ini'](archive.read(standing['layerIni']['member']))
    depths = [{part: layer_config.getint('walk', f'{part}_z_{direction}') for part in (*PARTS, *SHARED)}
              for direction in DIRECTIONS]
    stock = {}
    for part, path in PATHS.items():
        entry = entries[path]
        raw, stream = READER.unpack_resource(package, entry)
        metadata, _ = NATIVE['inspect_native'](raw, metadata_only=True)
        key = (metadata['version'], metadata['directions'], metadata['declaredCanvas'],
               metadata['frameCount'], metadata['trailingByteLength'])
        aliases = GUAN['alias_groups'](metadata['frames'])
        if (key != (65536, 4, [100, 100], 24, 0) or len(set(aliases)) != (23 if part == 'face' else 20)
                or any(frame['empty'] or frame['pixelMode'] != 3 for frame in metadata['frames'])
                or (STAND['PREFIX'] + path).casefold() in names or (client and (client / path).exists())):
            raise ValueError(f'Native walking sequence or packed route changed: {path}')
        if any(aliases[position] // 6 != position // 6 for position in range(24)):
            raise ValueError(f'Unexpected direction sharing: {path}')
        contracts['resources'][path]['sourceAliasGroups'] = aliases
        stock[path] = (entry, raw, stream, metadata)
    contracts.update({'schemaVersion': 1, 'roleId': STAND['ROLE_ID'], 'assignment': standing['assignment'],
                      'playerIni': standing['playerIni'], 'layerIni': {**standing['layerIni'], 'walk': depths},
                      'sharedLayerIds': SHARED, 'directionOrder': DIRECTIONS, 'phaseOrder': PHASES})
    return contracts, stock


def from_sheet(part, direction, phase, layout):
    name = DRAWN[part]
    path = HERE / f'{name}-master.png'
    receipt = path.with_name(f'{path.name}.generation.json')
    source = IO['record'](path)
    if IO['read'](receipt)['sha256'] != source['sha256']:
        raise ValueError(f'Generation receipt mismatch: {path}')
    box = layout[part][ROWS[phase]][direction]
    cell = IO['load_image'](path).crop(box)
    bounds = IO['alpha'](cell, 32)['bounds']
    if not bounds or min(bounds[0], bounds[1], cell.width - bounds[2], cell.height - bounds[3]) < 1:
        raise ValueError(f'Incomplete source crop in {name} {DIRECTIONS[direction]} {PHASES[phase]}')
    return cell.crop(bounds), {'art': source, 'generation': IO['record'](receipt),
                              'sourceRegion': box, 'cropInRegion': bounds, 'action': PHASES[phase]}


def from_stand(part, direction, phase):
    path = STAND_DIR / 'stand' / part / f'{DIRECTIONS[direction]}.png'
    art = IO['load_image'](path)
    sway = SWAYS.get(part, (0.0,) * 6)[phase]
    # Profile-right and profile-left move in opposite screen directions.
    if direction == 2:
        sway = -sway
    return art, {'art': IO['record'](path), 'tipSwayPx': sway, 'action': PHASES[phase]}


def budget_alpha(art, native):
    """Fit aggregate native opacity using the painted silhouette as the spatial guide."""
    alpha = art.getchannel('A')
    base = list(alpha.tobytes())
    blur = alpha.filter(ImageFilter.GaussianBlur(.65))
    rank = [a * 7 + b * 3 for a, b in zip(base, blur.tobytes(), strict=True)]
    width, height = art.size
    result = bytearray(width * height)
    values = native.getchannel('A').histogram()
    for low, high in ((32, 256), (8, 32), (1, 8)):
        levels = [value for value in range(low, high) for _ in range(values[value])]
        if not levels:
            continue
        left, top, right, bottom = IO['alpha'](native, low)['bounds']
        sides = ((y * width + left for y in range(top, bottom)),
                 (y * width + right - 1 for y in range(top, bottom)),
                 (top * width + x for x in range(left, right)),
                 ((bottom - 1) * width + x for x in range(left, right)))
        required = {max(edge, key=rank.__getitem__) for edge in sides}
        anchors = sorted(point for point in required if not result[point])
        if len(anchors) > len(levels):
            raise ValueError('Native alpha does not support its required edges')
        for point, value in zip(anchors, levels):
            result[point] = value
        picks = sorted((y * width + x for y in range(top, bottom) for x in range(left, right)
                        if not result[y * width + x]), key=rank.__getitem__, reverse=True)
        for point, value in zip(picks, reversed(levels[len(anchors):])):
            result[point] = value
    pixels = bytearray(art.tobytes())
    colors = list(art.get_flattened_data())
    painted = [index for index, value in enumerate(base) if value >= 32]
    for index, opacity in enumerate(result):
        pixel = 4 * index
        pixels[pixel + 3] = opacity
        if not opacity or base[index] >= 8:
            continue
        x, y = index % width, index // width
        neighbor = min(painted, key=lambda point: (point % width - x) ** 2 + (point // width - y) ** 2)
        pixels[pixel:pixel + 3] = bytes(colors[neighbor][:3])
    return Image.frombytes('RGBA', (width, height), bytes(pixels))


def register(art, baseline, path, frame, sway, part):
    size = tuple(frame['size'])
    left, top, right, bottom = frame['alpha']['8']['bounds']
    bounds = IO['alpha'](art, 8)['bounds']
    laid_out = Image.new('RGBA', size)
    cropped = art.crop(bounds).convert('RGBa').resize((right - left, bottom - top), Image.Resampling.LANCZOS)
    laid_out.paste(cropped.convert('RGBA'), (left, top))
    if sway:
        # The helmet's loose white feather attaches at its base. The other
        # parts retain their upper attachment and move at their lower edges.
        if part == 'cap':
            laid_out = ImageOps.flip(GUAN['stride'](ImageOps.flip(laid_out), sway))
        else:
            laid_out = GUAN['stride'](laid_out, sway)
    try:
        GUAN['registered_alpha'](path, frame['index'], frame, GUAN['native_roundtrip'](laid_out, frame['pixelMode']))
    except ValueError:
        return budget_alpha(laid_out, baseline), 'painted-alpha-budget'
    return laid_out, 'painted-alpha'


def extend_hair_colors(picture):
    """Extend painted brown hair color into the expanded matte edge."""
    width, _ = picture.size
    pixels = list(picture.get_flattened_data())
    source = [(index, pixel) for index, pixel in enumerate(pixels)
              if pixel[3] >= 96 and pixel[0] >= 32 and pixel[0] - pixel[1] >= 4]
    for index, (red, green, blue, alpha) in enumerate(pixels):
        if alpha < 8 or max(red, green, blue) >= 24:
            continue
        x, y = index % width, index // width
        _, color = min(source, key=lambda sample: (sample[0] % width - x) ** 2 + (sample[0] // width - y) ** 2)
        pixels[index] = (*(round(component * .82) for component in color[:3]), alpha)
    cleaned = Image.new('RGBA', picture.size)
    cleaned.putdata(pixels)
    return cleaned


def render_review(composed, depths):
    cell_w, cell_h = 130, 132
    board = Image.new('RGBA', (6 * cell_w, 4 * cell_h), '#263b35')
    labels = ImageDraw.Draw(board)
    for index in range(24):
        direction, phase = divmod(index, 6)
        tile = Image.new('RGBA', (100, 100))
        for part in sorted(PARTS, key=depths[direction].get):
            image, offset = composed[part, index]
            tile.alpha_composite(image, tuple(offset))
        x, y = phase * cell_w, direction * cell_h
        visible = tile.crop((18, 24, 82, 82)).resize((128, 116), Image.Resampling.NEAREST)
        board.alpha_composite(visible, (x, y))
        labels.text((x + 6, y + 117), f'{DIRECTIONS[direction]}  {PHASES[phase]}', fill='#f2debf')
    return board


def encode(geometry, stock, check):
    layout = IO['read'](HERE / 'source-cells.json')
    items, sources, evidence, composed = [], [], [], {}
    for part, path in PATHS.items():
        contract = geometry['resources'][path]
        entry, raw, stream, metadata = stock[path]
        aliases = contract['sourceAliasGroups']
        sprites, registrations = {}, {}
        for index in sorted(set(aliases)):
            direction, phase = divmod(index, 6)
            use_drawing = part in DRAWN and phase in ROWS
            art, inputs = (from_sheet(part, direction, phase, layout) if use_drawing
                           else from_stand(part, direction, phase))
            baseline = NATIVE['decode_native_frame'](raw, metadata['frames'][index])
            frame = contract['frames'][index]
            picture, method = register(art, baseline, path, frame, inputs.get('tipSwayPx', 0.0), part)
            if part == 'hair':
                picture = extend_hair_colors(picture)
                inputs['chromaCleanup'] = 'extend-painted-hair-into-matte'
            sprites[index] = picture
            registrations[index] = {'registration': method, **inputs}
        binary, decoded = IO['encode'](contract, {index: sprites[alias] for index, alias in enumerate(aliases)})
        rebuilt, _ = NATIVE['inspect_native'](binary, metadata_only=True)
        if GUAN['alias_groups'](rebuilt['frames']) != aliases:
            raise ValueError(f'Original repeated phase contract changed: {path}')
        traces, files = [], []
        for index, picture in enumerate(decoded):
            frame = contract['frames'][index]
            if rebuilt['frames'][index]['encodedPixelSha256'] == frame['payloadSha256']:
                raise ValueError(f'Stock art survived in {path} frame {index}')
            alpha = GUAN['registered_alpha'](path, index, frame, picture)
            direction, phase = divmod(index, 6)
            name = DIRECTIONS[direction]
            png = IO['png_write'](HERE / 'walk' / part / f'{name}-{phase}.png', picture, check)
            files.append({'index': index, 'direction': name, 'phase': PHASES[phase], **png})
            traces.append({'index': index, 'direction': name, 'phase': PHASES[phase], 'sourceAlias': aliases[index],
                           'offset': frame['offset'], 'size': frame['size'], 'registeredAlpha': alpha,
                           **registrations[aliases[index]]})
            composed[part, index] = (picture, frame['offset'])
        info = {'nativePath': path, 'sourceSha256': contract['sourceSha256'], 'sourcePacked': True, 'sourceLoose': False}
        items.append({**info, **IO['write'](HERE / 'walk' / Path(path).name, binary, check), 'frames': files})
        sources.append({**info, 'sourcePackageEntry': entry, 'sourceCompressedSha256': stream, 'metadata': metadata})
        evidence.append({'nativePath': path, 'frames': traces})
    preview = IO['png_write'](HERE / 'native-contact.png', render_review(composed, geometry['layerIni']['walk']), check)
    metrics = IO['json_write'](HERE / 'render-evidence.json', {'schemaVersion': 1, 'items': evidence}, check)
    IO['json_write'](HERE / 'manifest.json', {'schemaVersion': 1, 'roleId': STAND['ROLE_ID'], 'items': items,
                     'sourceGeometry': IO['record'](HERE / 'source-geometry.json'), 'preview': preview,
                     'renderEvidence': metrics, 'nativeRuntimeVerified': False, 'userVisualAccepted': False}, check)
    return items, sources


def overlay(base, name, items, sources, check):
    package, index, rows = FIT['package'](base)
    entries = GUAN['record_index'](rows)
    for source in sources:
        path = source['nativePath']
        entry = entries[path]
        raw, stream = READER.unpack_resource(package, entry)
        if (entry != source['sourcePackageEntry'] or IO['digest'](raw) != source['sourceSha256']
                or stream != source['sourceCompressedSha256']):
            raise ValueError(f'Base archive no longer contains the fixed source {path}')
    contract = {'schemaVersion': 1, 'sourceArchiveSha256': 'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7',
                'sourcePackage': {'sha256': IO['digest'](package)}, 'sourceIndex': {'sha256': IO['digest'](index)},
                'items': sources}
    directory = HERE / name
    source = IO['json_write'](directory / 'source-contract.json', contract, check)
    manifest = directory / 'manifest.json'
    IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': 'Original Zhao Yun Role4 walking layers',
                               'sourceContract': source, 'items': items}, check)
    return manifest, contract


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify-client', type=Path)
    parser.add_argument('--base-data', type=Path, default=ORIGINAL)
    parser.add_argument('--overlay', choices=('zhao-role4-walk-fixture-v1', 'zhao-role4-walk-live-v1'),
                        default='zhao-role4-walk-fixture-v1')
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    geometry, stock = capture(args.verify_client)
    IO['json_write'](HERE / 'source-geometry.json', geometry, args.check)
    items, sources = encode(geometry, stock, args.check)
    manifest, contract = overlay(args.base_data, args.overlay, items, sources, args.check)
    if args.fixture:
        FIT['UTIL']['fixture'](args.base_data, manifest, contract, args.check)
    print('Role4 Zhao Yun native walking verified across five layers and 120 directional positions.')


if __name__ == '__main__':
    main()
