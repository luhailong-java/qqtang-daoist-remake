"""Fit Sun Shangxiang's textile dye lanes to the installed native stand and walk paintings."""

import argparse
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageDraw


HERE = Path(__file__).resolve().parent
PILOT = HERE.parent
COLOR_HOME = PILOT / 'classics-sun-shangxiang-native-locomotion-v1'
COLOR = runpy.run_path(str(COLOR_HOME / 'prepare.py'))
GZ = runpy.run_path(str(PILOT / 'classics-guan-zhao-locomotion-dye-v1/prepare.py'))
SOURCE, PREFIX, INDEXED, NATIVE, IO, READER, FIXTURE, LAYERS, ACTIONS, DYE, FINAL = (
    GZ[key] for key in ('SOURCE', 'PREFIX', 'INDEXED', 'NATIVE', 'IO', 'READER', 'FIXTURE', 'LAYERS',
                        'ACTIONS', 'DYE', 'FINAL'))
PAINT = COLOR['PAINT']
CATEGORIES = ('cap', 'cloth', 'leg')
CAMERA = ('right', 'back', 'left', 'front')


def routes(pristine, client):
    _, role = COLOR['capture'](client)
    ordinary_manifest = COLOR_HOME / 'sun-shangxiang-locomotion-stock-v1/manifest.json'
    ordinary = {item['nativePath']: item for item in IO['read'](ordinary_manifest)['items']}
    found = []
    with ZipFile(SOURCE / 'QQTang-Local-v1.3.4.zip') as archive:
        renderer = GZ['registered_art'](archive.read(PREFIX + 'Client.exe'), client)
        members = {name.casefold() for name in archive.namelist()}
    for action, (code, _) in ACTIONS.items():
        for layer in COLOR['PRIVATE']:
            color = COLOR['path_for'](action, layer)
            native = color.removesuffix('.img') + '_m.img'
            if layer not in CATEGORIES:
                if native in pristine:
                    raise ValueError(f'Additional dye resource now exists at {native}')
                continue
            if (role['compiledBindings'][action][layer] != 10801 or native not in pristine
                    or (PREFIX + native).casefold() in members or (client and (client / native).is_file())):
                raise ValueError(f'Invalid or shadowed Role8 dye route at {native}')
            _, type_id = LAYERS[layer]
            resource_key = type_id << 24 | 10801 << 8 | code
            donor = {key: ordinary[color][key] for key in ('file', 'sha256', 'nativePath')}
            found.append({'roleId': 8, 'identity': 'sun-shangxiang', 'layer': layer, 'action': action,
                          'nativePath': native, 'normalPath': color, 'resourceKey': resource_key,
                          'dyeKey': resource_key | 0x80, 'roleCfgSha256': role['registrySha256'][COLOR['ROLE_CFG']],
                          'normalArtwork': donor, 'normalManifest': IO['record'](ordinary_manifest)})
    return renderer, found


def bow_keepout(slot, standing, direction, phase):
    """Repeat the source drawing's exact bow transform for the original-art material mask."""
    x = {'right': 54.9, 'up': 39.65, 'left': 54.9, 'down': 60.7}[direction]
    shift = tuple(a - b for a, b in zip(slot['frameOffset'], standing['frameOffset'], strict=True))
    pen = PAINT['Canvas'](phase, direction, shift)
    PAINT['bow'](pen, x, 67.9, PAINT['STEP'][phase] * .26)
    return pen.at_window(slot)


def fabric_material(art, layer, keepout):
    protected = keepout.getchannel('A').tobytes() if keepout is not None else bytes(art.width * art.height)
    pixels = []
    for index, (r, g, b, a) in enumerate(art.get_flattened_data()):
        silk = g >= 62 and g - r >= 12 and g >= b + 3
        ribbon = r >= 86 and r - g >= 31 and g - b <= (r - g) * .43
        leather = layer == 'leg' and 96 <= r <= 135 and 61 <= g <= 95 and 40 <= b <= 69 and r - g >= 20
        dye = ribbon if layer == 'cap' else silk or ribbon or leather
        opacity = round(a * .67) if leather else a
        if opacity < 32 or protected[index] >= 14 or not dye:
            pixels.append((0, 0, 0, 0))
        else:
            light = round(.2126 * r + .7152 * g + .0722 * b)
            pixels.append((light, light, light, opacity))
    layer_art = Image.new('RGBA', art.size)
    layer_art.putdata(pixels)
    return layer_art


def convert(pristine, color, standing, route, check):
    stock, aliases, signature = DYE['signature'](pristine)
    donor, normal_aliases, _ = DYE['signature'](color)
    _, count = ACTIONS[route['action']]
    expected = ([100, 100], 4, count)
    slots, normal_slots = stock['frames'], donor['frames']
    if ((stock['declaredCanvas'], stock['directions'], len(slots)) != expected
            or (donor['declaredCanvas'], donor['directions'], len(normal_slots)) != expected
            or any(slot['empty'] or base['empty'] or slot['pixelMode'] != 3
                   for slot, base in zip(slots, normal_slots, strict=True))):
        raise ValueError(f'Native frame bank or donor differs at {route["nativePath"]}')
    directions = COLOR['DIRECTIONS']
    span = count // 4
    color_drawings, material, keepout = [], [], []
    for index, (slot, base) in enumerate(zip(slots, normal_slots, strict=True)):
        art = NATIVE['decode_native_frame'](color, base)
        colored = GZ['at_coordinates'](art, base, slot)
        bow = None
        if route['layer'] == 'cloth':
            first = normal_aliases[index]
            facing, phase = divmod(first, span)
            original = bow_keepout(normal_slots[first], standing[facing], directions[facing], phase)
            bow = GZ['at_coordinates'](original, base, slot)
        color_drawings.append(art)
        material.append(fabric_material(colored, route['layer'], bow))
        keepout.append(bow)
    new_art, light, seen = {}, {}, set()
    for alias in dict.fromkeys(aliases):
        members = [index for index, value in enumerate(aliases) if value == alias]
        source = material[members[0]].copy()
        alpha = source.getchannel('A')
        for index in members[1:]:
            alpha = ImageChops.darker(alpha, material[index].getchannel('A'))
        source.putalpha(alpha)
        new_art[alias], light[alias] = FINAL['distinguish'](source, seen)
    data, _, decoded = NATIVE['replace_frames'](pristine, {i: new_art[alias] for i, alias in enumerate(aliases)})
    _, fresh_aliases, fresh_signature = DYE['signature'](data)
    if (len(data), fresh_aliases, fresh_signature) != (len(pristine), aliases, signature):
        raise ValueError(f'Slot dimensions, aliases or frame offsets changed at {route["nativePath"]}')
    samples, frames = [], []
    folder = HERE / route['layer'] / route['action']
    for i, (slot, art) in enumerate(decoded):
        allowed = GZ['bright_support'](material[i])
        current = GZ['bright_support'](art)
        leaked = ImageChops.subtract(current, allowed).histogram()[255]
        touched_bow = ImageChops.multiply(current, GZ['bright_support'](keepout[i])).histogram()[255] if keepout[i] else 0
        area = GZ['area'](art)
        max_rgb_delta = max((max(pixel[:3]) - min(pixel[:3]) for pixel in art.get_flattened_data()
                             if pixel[3] >= 32), default=0)
        if area < 4 or leaked or touched_bow or max_rgb_delta > 8:
            raise ValueError(f'Dye qualification failed at {route["nativePath"]}[{i}]: '
                             f'area {area}, outside material {leaked}, on bow {touched_bow}')
        frames.append({'index': i, 'authoredDyeAlpha32': area, 'outsidePaintedMaterialAlpha32': leaked,
                       'overBowAlpha32': touched_bow, 'maximumChannelDelta': max_rgb_delta,
                       'nativeOffset': slot['frameOffset'], 'normalOffset': normal_slots[i]['frameOffset'],
                       'originalAlias': aliases[i], 'luminanceDisambiguation': light[aliases[i]],
                       **IO['png_write'](folder / f'frame-{i:02}.png', art, check)})
        samples.append((slot, art, normal_slots[i], color_drawings[i]))
    return data, stock, frames, samples, aliases


def preview(rows, check):
    board = Image.new('RGBA', (12 * 78 + 8, 110 * len(rows)), '#283d37')
    label = ImageDraw.Draw(board)
    for row, (route, cels) in enumerate(rows):
        top = row * 110
        label.text((6, top + 2), f'{route["layer"]} / {route["action"]}', fill='#f0e0c7')
        for facing, (slot, mask, donor, art) in enumerate(cels[::len(cels) // 4]):
            region = {'cap': (21, 24, 79, 57), 'cloth': (34, 59, 67, 77), 'leg': (37, 70, 64, 84)}[route['layer']]
            for column in range(3):
                tile = Image.new('RGBA', (100, 100))
                if column != 1:
                    tile.alpha_composite(art, tuple(donor['frameOffset']))
                if column:
                    tile.alpha_composite(mask if column == 1 else GZ['sample_tint'](mask), tuple(slot['frameOffset']))
                cut = tile.crop(region)
                height = round(cut.height * 70 / cut.width)
                x = (facing * 3 + column) * 78 + 4
                board.alpha_composite(cut.resize((70, height), Image.Resampling.NEAREST),
                                      (x, top + 25 + (57 - height) // 2))
                label.text((x + 2, top + 83), (CAMERA[facing], 'Dye plane', 'Tint sample')[column], fill='#c5d6b6')
    return IO['png_write'](HERE / 'native-contact.png', board, check)


def build(base, client, check):
    stock = INDEXED(SOURCE)
    active = stock if base == SOURCE else INDEXED(base)
    if not active[0].startswith(stock[0]):
        raise ValueError('Chosen data pack lacks the original native prefix')
    renderer, routed = routes(stock[2], client)
    items, sources, rows, routes_proof, stand = [], [], [], [], {}
    for route in routed:
        native, normal = route['nativePath'], route['normalPath']
        layer = route['layer']
        row = active[2][native]
        pristine, stream = READER.unpack_resource(stock[0], stock[2][native])
        art = DYE['checked'](route['normalArtwork']).read_bytes()
        if route['action'] == 'stand':
            stand[layer] = DYE['signature'](art)[0]['frames']
        if art == READER.unpack_resource(stock[0], stock[2][normal])[0]:
            raise ValueError(f'The color donor still contains stock art at {normal}')
        if active is not stock and READER.unpack_resource(active[0], active[2][normal])[0] != art:
            raise ValueError(f'The installed color donor differs at {normal}')
        if READER.unpack_resource(active[0], row) != (pristine, stream):
            raise ValueError(f'Another overlay already modifies {native}')
        result, meta, frames, samples, aliases = convert(pristine, art, stand[layer], route, check)
        common = {'nativePath': native, 'sourcePacked': True, 'sourceLoose': False, 'sourceSha256': IO['digest'](pristine)}
        folder = HERE / layer / route['action']
        items.append({**common, **IO['write'](folder / Path(native).name, result, check), 'frames': frames})
        sources.append({**common, 'sourcePackageEntry': row, 'sourceCompressedSha256': stream, 'metadata': meta})
        routes_proof.append({**route, 'nativeAliases': aliases})
        rows.append((route, samples))
    if len(items) != 6 or sum(len(item['frames']) for item in items) != 84:
        raise ValueError('Role8 should expose six native dye paths and 84 populated frames')
    plan = {'schemaVersion': 1, 'sourceArchiveSha256': READER.ARCHIVE_SHA256, 'items': sources,
            'sourcePackage': {'sha256': IO['digest'](active[0])}, 'sourceIndex': {'sha256': IO['digest'](active[1])}}
    directory = HERE / ('sun-shangxiang-locomotion-dye-stock-v1' if base == SOURCE else 'sun-shangxiang-locomotion-dye-live-v1')
    evidence = IO['json_write'](HERE / 'routing-evidence.json', {
        'schemaVersion': 1, 'nativeRenderer': renderer, 'items': routes_proof,
        'nativeRuntimeVerified': False, 'userVisualAccepted': False}, check)
    manifest = directory / 'manifest.json'
    IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': __doc__, 'items': items,
                               'sourceContract': IO['json_write'](directory / 'source-contract.json', plan, check),
                               'preview': preview(rows, check), 'routing': evidence,
                               'nativeRuntimeVerified': False, 'userVisualAccepted': False}, check)
    return manifest, plan


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-data', type=Path, default=SOURCE)
    parser.add_argument('--client-root', type=Path)
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    base = args.base_data.resolve(strict=True)
    manifest, plan = build(base, args.client_root, args.check)
    if args.fixture:
        FIXTURE['fixture'](base, manifest, plan, args.check)
    print('6 Role8 native dye planes, 84 occupied cels')


if __name__ == '__main__':
    main()
