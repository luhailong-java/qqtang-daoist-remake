"""Compile Liu Bei's separate native stand and walk dye materials."""

import argparse
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageDraw


HERE = Path(__file__).resolve().parent
PILOT = HERE.parent
COLOR_HOME = PILOT / 'classics-liu-bei-native-locomotion-v1'
COLOR = runpy.run_path(str(COLOR_HOME / 'prepare.py'))
GZ = runpy.run_path(str(PILOT / 'classics-guan-zhao-locomotion-dye-v1/prepare.py'))
SOURCE, PREFIX, INDEXED, NATIVE, IO, READER, FIXTURE, LAYERS, ACTIONS, DYE, FINAL = (
    GZ[key] for key in ('SOURCE', 'PREFIX', 'INDEXED', 'NATIVE', 'IO', 'READER', 'FIXTURE', 'LAYERS',
                        'ACTIONS', 'DYE', 'FINAL'))
PAINT = COLOR['PAINT']
CATEGORIES = ('hair', 'cloth', 'leg')


def routes(fixed, client):
    _, profile = COLOR['capture'](client)
    manifest = COLOR_HOME / 'liu-bei-locomotion-stock-v1/manifest.json'
    normal_items = {item['nativePath']: item for item in IO['read'](manifest)['items']}
    subjects = []
    with ZipFile(SOURCE / 'QQTang-Local-v1.3.4.zip') as archive:
        renderer = GZ['registered_art'](archive.read(PREFIX + 'Client.exe'), client)
        members = {name.casefold() for name in archive.namelist()}
    for action, (code, _) in ACTIONS.items():
        for layer in COLOR['PRIVATE']:
            normal = COLOR['resource'](action, layer)
            native = normal.removesuffix('.img') + '_m.img'
            if layer not in CATEGORIES:
                if native in fixed:
                    raise ValueError(f'Unexpected new dye material at {native}')
                continue
            if (native not in fixed or profile['partIds'][layer] != '11301'
                    or (PREFIX + native).casefold() in members or (client and (client / native).is_file())):
                raise ValueError(f'Shadowed or mismatched Role13 dye lane at {native}')
            _, category = LAYERS[layer]
            key = (category << 24) | (11301 << 8) | code
            donor = {name: normal_items[normal][name] for name in ('file', 'sha256', 'nativePath')}
            subjects.append({'roleId': 13, 'identity': 'liu-bei', 'action': action, 'layer': layer,
                             'nativePath': native, 'normalPath': normal, 'resourceKey': key, 'dyeKey': key | 0x80,
                             'roleIniSha256': profile['registrySha256'][COLOR['ROLE']],
                             'normalArtwork': donor, 'normalManifest': IO['record'](manifest)})
    return renderer, subjects


def crown_keepout(slot, standing, direction, phase):
    side = direction in ('right', 'left')
    x, y = (a - b for a, b in zip(slot['frameOffset'], standing['frameOffset'], strict=True))
    pen = PAINT['Canvas'](phase, direction, (x, y + PAINT['STEP'][phase] * .34))
    PAINT['crown'](pen, 47 if side else 50, side)
    return pen.at_window(slot)


def material(art, layer, crown):
    protect = crown.getchannel('A').tobytes() if crown else bytes(art.width * art.height)
    shade = []
    for index, (r, g, b, opacity) in enumerate(art.get_flattened_data()):
        hair = 32 <= r <= 122 and g >= 24 and r >= g >= b and r - g <= 48 and g - b <= 25
        silk = g >= 49 and g - r >= 9 and g - b >= 5
        leather = layer == 'leg' and 73 <= r <= 112 and 51 <= g <= 75 and 29 <= b <= 48 and r - g >= 15
        use = hair if layer == 'hair' else silk or leather
        alpha = round(opacity * .59) if leather else opacity
        if alpha < 32 or not use or protect[index] >= 12:
            shade.append((0, 0, 0, 0))
        else:
            light = round(.2126 * r + .7152 * g + .0722 * b)
            shade.append((light, light, light, alpha))
    plane = Image.new('RGBA', art.size)
    plane.putdata(shade)
    return plane


def convert(pristine, colored, standing, route, check):
    stock, aliases, framing = DYE['signature'](pristine)
    source, normal_aliases, _ = DYE['signature'](colored)
    slots, normal_slots = stock['frames'], source['frames']
    _, count = ACTIONS[route['action']]
    shape = ([100, 100], 4, count)
    if ((stock['declaredCanvas'], stock['directions'], len(slots)) != shape
            or (source['declaredCanvas'], source['directions'], len(normal_slots)) != shape
            or any(x['empty'] or y['empty'] or x['pixelMode'] != 3
                   for x, y in zip(slots, normal_slots, strict=True))):
        raise ValueError(f'Unexpected format or empty source at {route["nativePath"]}')
    authored, allowed, keepout = [], [], []
    span = count // 4
    for i, (slot, base) in enumerate(zip(slots, normal_slots, strict=True)):
        art = NATIVE['decode_native_frame'](colored, base)
        matched = GZ['at_coordinates'](art, base, slot)
        crown = None
        if route['layer'] == 'hair':
            first = normal_aliases[i]
            facing, phase = divmod(first, span)
            painted_crown = crown_keepout(normal_slots[first], standing[facing], COLOR['DIRECTIONS'][facing], phase)
            crown = GZ['at_coordinates'](painted_crown, base, slot)
        authored.append(art)
        allowed.append(material(matched, route['layer'], crown))
        keepout.append(crown)
    phases, offsets, seen = {}, {}, set()
    for alias in dict.fromkeys(aliases):
        group = [i for i, value in enumerate(aliases) if value == alias]
        plane = allowed[group[0]].copy()
        alpha = plane.getchannel('A')
        for i in group[1:]:
            alpha = ImageChops.darker(alpha, allowed[i].getchannel('A'))
        plane.putalpha(alpha)
        phases[alias], offsets[alias] = FINAL['distinguish'](plane, seen)
    rebuilt, _, decoded = NATIVE['replace_frames'](pristine, {index: phases[alias] for index, alias in enumerate(aliases)})
    _, new_aliases, new_framing = DYE['signature'](rebuilt)
    if (len(rebuilt), new_aliases, new_framing) != (len(pristine), aliases, framing):
        raise ValueError(f'Dye positions or original frame reuse shifted at {route["nativePath"]}')
    examples, frames = [], []
    folder = HERE / route['layer'] / route['action']
    for i, (slot, ink) in enumerate(decoded):
        bright = GZ['bright_support'](ink)
        outside = ImageChops.subtract(bright, GZ['bright_support'](allowed[i])).histogram()[255]
        over_crown = ImageChops.multiply(bright, GZ['bright_support'](keepout[i])).histogram()[255] if keepout[i] else 0
        rgb_delta = max((max(pixel[:3]) - min(pixel[:3]) for pixel in ink.get_flattened_data()
                         if pixel[3] >= 32), default=0)
        area = GZ['area'](ink)
        if outside or over_crown or rgb_delta > 8 or area < 4:
            raise ValueError(f'Unexpected dye area at {route["nativePath"]}[{i}]: '
                             f'area {area}, outside {outside}, over crown {over_crown}')
        frames.append({'index': i, 'nativeOffset': slot['frameOffset'], 'normalOffset': normal_slots[i]['frameOffset'],
                       'authoredDyeAlpha32': area, 'outsidePaintedMaterialAlpha32': outside,
                       'overCrownAlpha32': over_crown, 'maximumChannelDelta': rgb_delta, 'originalAlias': aliases[i],
                       'luminanceDisambiguation': offsets[aliases[i]], **IO['png_write'](folder / f'frame-{i:02}.png', ink, check)})
        examples.append((slot, ink, normal_slots[i], authored[i]))
    return rebuilt, stock, frames, examples, aliases


def preview(rows, check):
    panel = Image.new('RGBA', (948, 110 * len(rows)), '#293e35')
    label = ImageDraw.Draw(panel)
    for row, (route, cels) in enumerate(rows):
        top = row * 110
        label.text((6, top + 4), f'{route["layer"]} / {route["action"]}', fill='#f0e0c7')
        region = {'hair': (27, 21, 74, 63), 'cloth': (34, 59, 67, 77), 'leg': (37, 69, 64, 84)}[route['layer']]
        for direction, (slot, dye, donor, art) in enumerate(cels[::len(cels) // 4]):
            for col in range(3):
                tile = Image.new('RGBA', (100, 100))
                if col != 1:
                    tile.alpha_composite(art, tuple(donor['frameOffset']))
                if col:
                    tile.alpha_composite(dye if col == 1 else GZ['sample_tint'](dye), tuple(slot['frameOffset']))
                picture = tile.crop(region)
                height = round(picture.height * 70 / picture.width)
                x = (3 * direction + col) * 78 + 4
                panel.alpha_composite(picture.resize((70, height), Image.Resampling.NEAREST),
                                      (x, top + 19 + (67 - height) // 2))
                label.text((x + 2, top + 88), (COLOR['DIRECTIONS'][direction], 'Dye plane', 'Tint sample')[col], fill='#cad7b7')
    return IO['png_write'](HERE / 'native-contact.png', panel, check)


def build(base, client, check):
    original = INDEXED(SOURCE)
    active = original if base == SOURCE else INDEXED(base)
    if not active[0].startswith(original[0]):
        raise ValueError('The chosen package lost the pinned source prefix')
    renderer, subjects = routes(original[2], client)
    items, sources, panels, info, standing = [], [], [], [], {}
    for route in subjects:
        path, ordinary = route['nativePath'], route['normalPath']
        layer = route['layer']
        entry = active[2][path]
        raw, compressed = READER.unpack_resource(original[0], original[2][path])
        donor = DYE['checked'](route['normalArtwork']).read_bytes()
        if route['action'] == 'stand':
            standing[layer] = DYE['signature'](donor)[0]['frames']
        if donor == READER.unpack_resource(original[0], original[2][ordinary])[0]:
            raise ValueError(f'The designated donor is still stock art at {ordinary}')
        if active is not original and READER.unpack_resource(active[0], active[2][ordinary])[0] != donor:
            raise ValueError(f'The designated authored art is missing at {ordinary}')
        if READER.unpack_resource(active[0], entry) != (raw, compressed):
            raise ValueError(f'The dye path changed before this overlay at {path}')
        data, metadata, frames, examples, aliases = convert(raw, donor, standing[layer], route, check)
        common = {'nativePath': path, 'sourcePacked': True, 'sourceLoose': False, 'sourceSha256': IO['digest'](raw)}
        output = HERE / layer / route['action'] / Path(path).name
        items.append({**common, **IO['write'](output, data, check), 'frames': frames})
        sources.append({**common, 'sourcePackageEntry': entry, 'sourceCompressedSha256': compressed, 'metadata': metadata})
        info.append({**route, 'nativeAliases': aliases})
        panels.append((route, examples))
    if len(items) != 6 or sum(len(item['frames']) for item in items) != 84:
        raise ValueError('Liu Bei native dye routing should cover six paths and 84 occupied positions')
    folder = HERE / ('liu-bei-locomotion-dye-stock-v1' if base == SOURCE else 'liu-bei-locomotion-dye-live-v1')
    contract = {'schemaVersion': 1, 'sourceArchiveSha256': READER.ARCHIVE_SHA256, 'items': sources,
                'sourcePackage': {'sha256': IO['digest'](active[0])}, 'sourceIndex': {'sha256': IO['digest'](active[1])}}
    route = IO['json_write'](HERE / 'routing-evidence.json', {
        'schemaVersion': 1, 'nativeRenderer': renderer, 'items': info,
        'nativeRuntimeVerified': False, 'userVisualAccepted': False}, check)
    manifest = folder / 'manifest.json'
    IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': __doc__, 'items': items,
                               'sourceContract': IO['json_write'](folder / 'source-contract.json', contract, check),
                               'routing': route, 'preview': preview(panels, check),
                               'nativeRuntimeVerified': False, 'userVisualAccepted': False}, check)
    return manifest, contract


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-data', type=Path, default=SOURCE)
    parser.add_argument('--client-root', type=Path)
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    base = args.base_data.resolve(strict=True)
    manifest, contract = build(base, args.client_root, args.check)
    if args.fixture:
        FIXTURE['fixture'](base, manifest, contract, args.check)
    print('6 Liu Bei native dye planes, 84 occupied cels')


if __name__ == '__main__':
    main()
