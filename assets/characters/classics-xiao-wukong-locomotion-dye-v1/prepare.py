"""Compile locally registered dye planes for Sun Wukong and Xiao Qiao."""

import argparse
from configparser import RawConfigParser
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageDraw, ImageFilter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PILOT = ROOT / 'assets/native-client-characters/player-pilot-v1'
GZ = runpy.run_path(str(PILOT / 'classics-guan-zhao-locomotion-dye-v1/prepare.py'))
SOURCE, PREFIX, INDEXED, NATIVE, IO, READER, FIXTURE, LAYERS, ACTIONS = (
    GZ[key] for key in ('SOURCE', 'PREFIX', 'INDEXED', 'NATIVE', 'IO', 'READER', 'FIXTURE', 'LAYERS', 'ACTIONS'))
DYE = GZ['DYE']
FINAL = GZ['FINAL']
SLUG = 'xiao-wukong-locomotion-dye'
SUBJECTS = {
    3: ('sun-wukong', ('cap', 'hair', 'cloth'), 'classics-wukong-native-locomotion-v1/wukong-locomotion-stock-v1'),
    5: ('xiao-qiao', ('cap', 'hair', 'cloth', 'leg'), 'classics-xiao-qiao-native-locomotion-v1/xiao-role5-stock-v1'),
}


def route_evidence(stock, client):
    definitions = {row['roleId']: row for row in IO['read'](PILOT / 'source-evidence.json')['players']}
    routes, absent = [], []
    with ZipFile(SOURCE / 'QQTang-Local-v1.3.4.zip') as archive:
        renderer = GZ['registered_art'](archive.read(PREFIX + 'Client.exe'), client)
        loose = {name.removeprefix(PREFIX).casefold() for name in archive.namelist() if name.startswith(PREFIX)}
        for role, (identity, layers, source) in SUBJECTS.items():
            info = definitions[role]
            original = archive.read(info['archiveMember'])
            relative = Path(info['archiveMember'].removeprefix(PREFIX))
            compiled = relative.with_suffix('.cfg')
            if (IO['digest'](original) != info['sha256'] or compiled.as_posix().casefold() in loose
                    or client and ((client / relative).read_bytes() != original or (client / compiled).exists())):
                raise ValueError(f'The effective default role descriptor changed at Role{role}')
            cfg = RawConfigParser()
            cfg.read_string(original.decode(info['encoding']))
            manifest = PILOT / source / 'manifest.json'
            all_art = {item['nativePath']: item for item in IO['read'](manifest)['items']}
            for action, (action_id, _) in ACTIONS.items():
                for layer, (_, category) in LAYERS.items():
                    number = cfg.getint(action, layer, fallback=None)
                    if layer not in layers:
                        if number:
                            raise ValueError(f'Unexpected registration for Role{role} {action} {layer}')
                        absent.append({'roleId': role, 'action': action, 'layer': layer})
                        continue
                    normal = f'object/{layer}/{layer}{number}_{action}.img'
                    native = normal.removesuffix('.img') + '_m.img'
                    if (number != 10001 + 100 * role or not {normal, native} <= stock.keys()
                            or any(path in loose or client and (client / path).exists() for path in (normal, native))):
                        raise ValueError(f'The normal or dyed art does not use the verified packed paths at {native}')
                    authored = all_art[normal]
                    routes.append({'roleId': role, 'identity': identity, 'action': action, 'layer': layer,
                                   'nativePath': native, 'normalPath': normal, 'roleIniSha256': info['sha256'],
                                   'resourceKey': category << 24 | number << 8 | action_id,
                                   'dyeKey': category << 24 | number << 8 | action_id | 128,
                                   'normalManifest': IO['record'](manifest),
                                   'normalArtwork': {key: authored[key] for key in ('file', 'sha256', 'nativePath')}})
    if (len(routes), len(absent)) != (14, 2):
        raise ValueError('The inventory no longer comprises fourteen registered and two disabled paths')
    return renderer, routes, absent


def material_mask(image, role, layer):
    colors = []
    for red, green, blue, alpha in image.get_flattened_data():
        skin = (role == 3 and layer == 'hair' and red >= 135 and red > green >= blue
                and red - green <= 69 and green >= red * .56 and blue >= red * .39)
        crown_inlay = role == 3 and layer == 'cap' and red >= 187 and green >= 130 and blue <= red * .69
        if not alpha or skin or crown_inlay:
            colors.append((0, 0, 0, 0))
        else:
            luminance = round(.2126 * red + .7152 * green + .0722 * blue)
            colors.append((luminance, luminance, luminance, alpha))
    output = Image.new('RGBA', image.size)
    output.putdata(colors)
    return output


def density(plane, target):
    """Favor the new material's solid interior when the original window is very small."""
    matte = plane.getchannel('A')
    retained = GZ['area'](plane)
    if retained <= target * 1.25:
        return plane
    narrow = matte.filter(ImageFilter.MinFilter(3))
    count = narrow.point(lambda value: 255 if value >= 32 else 0).histogram()[255]
    if count >= target * .50 and count <= target * 1.25:
        plane.putalpha(narrow)
    return plane


def register_frames(pristine, color, route, check):
    source, repeat, framing = DYE['signature'](pristine)
    normal, _, _ = DYE['signature'](color)
    slots, donors = source['frames'], normal['frames']
    count = ACTIONS[route['action']][1]
    shape = ([100, 100], 4, count)
    if ((source['declaredCanvas'], source['directions'], len(slots)) != shape
            or (normal['declaredCanvas'], normal['directions'], len(donors)) != shape
            or any(slot['pixelMode'] != 3 for slot in slots)
            or any(slot['empty'] or donor['empty'] for slot, donor in zip(slots, donors, strict=True))):
        raise ValueError(f'The pinned native or color geometry differs at {route["nativePath"]}')
    decode = NATIVE['decode_native_frame']
    role, layer = route['roleId'], route['layer']
    ordinary = [decode(color, slot) for slot in donors]
    active = [material_mask(GZ['at_coordinates'](image, donor, slot), role, layer)
              for image, donor, slot in zip(ordinary, donors, slots, strict=True)]
    masks, adjustments, seen = {}, {}, set()
    for phase in dict.fromkeys(repeat):
        index = repeat.index(phase)
        painted = active[index].copy()
        alpha = painted.getchannel('A')
        for i, value in enumerate(repeat):
            if i != index and value == phase:
                alpha = ImageChops.darker(alpha, active[i].getchannel('A'))
        painted.putalpha(alpha)
        fixed = decode(pristine, slots[index])
        masks[phase], adjustments[phase] = FINAL['distinguish'](density(painted, GZ['area'](fixed)), seen)
    data, _, decoded = NATIVE['replace_frames'](pristine, {i: masks[value] for i, value in enumerate(repeat)})
    _, new_aliases, new_framing = DYE['signature'](data)
    if (len(data), new_aliases, new_framing) != (len(pristine), repeat, framing):
        raise ValueError(f'The native header, frame offsets or phase aliases changed for {route["nativePath"]}')
    folder = HERE / route['identity'] / layer / route['action']
    receipts, samples = [], []
    for slot, image in decoded:
        i = slot['index']
        visible = GZ['area'](image)
        original = GZ['area'](decode(pristine, slot))
        maximum = max((max(pixel[:3]) - min(pixel[:3]) for pixel in image.get_flattened_data()
                       if pixel[3] >= 32), default=0)
        leak = ImageChops.subtract(GZ['bright_support'](image), GZ['bright_support'](active[i])).histogram()[255]
        if leak or maximum > 8 or not max(5, original * .38) <= visible <= original * 1.38:
            raise ValueError(f'The material or opacity differs at {route["nativePath"]}/{i}: {visible}/{original}, leak {leak}')
        receipts.append({'index': i, 'phase': repeat[i], 'sourceDyeVisibleA32': original, 'authoredDyeVisibleA32': visible,
                         'outsideAuthoredMaterialA32': leak, 'shadeAdjustment': adjustments[repeat[i]],
                         'dyeOffset': slot['frameOffset'], 'colorOffset': donors[i]['frameOffset'],
                         'maximumChannelDelta': maximum,
                         **IO['png_write'](folder / f'frame-{i:02}.png', image, check)})
        samples.append((slot, image, donors[i], ordinary[i]))
    return data, source, receipts, samples, repeat


def comparison(routes_and_samples, check):
    canvas = Image.new('RGBA', (970, 124 * len(routes_and_samples)), '#293d33')
    draw = ImageDraw.Draw(canvas)
    for row, (route, samples) in enumerate(routes_and_samples):
        draw.text((10, row * 124 + 5), f'{route["identity"]} / {route["action"]} / {route["layer"]}', fill='#f4e8c8')
        for direction, (slot, plane, donor, original) in enumerate(samples[::len(samples) // 4]):
            for column in range(3):
                tile = Image.new('RGBA', (100, 100))
                if column != 1:
                    tile.alpha_composite(original, tuple(donor['frameOffset']))
                if column:
                    tile.alpha_composite(plane if column == 1 else GZ['sample_tint'](plane), tuple(slot['frameOffset']))
                x, y = 6 + (3 * direction + column) * 80, row * 124 + 20
                canvas.alpha_composite(tile.resize((80, 80), Image.Resampling.NEAREST), (x, y))
                draw.text((x + 6, y + 82), ('Color', 'Dye plane', 'Tint sample')[column], fill='#b6cbb4')
    return IO['png_write'](HERE / 'native-contact.png', canvas, check)


def build(base, client, check):
    pristine = INDEXED(SOURCE)
    active = pristine if base == SOURCE else INDEXED(base)
    if not active[0].startswith(pristine[0]):
        raise ValueError('The chosen base lacks the pinned native package prefix')
    renderer, routes, absent = route_evidence(pristine[2], client)
    items, sources, visuals, proof = [], [], [], []
    for route in routes:
        native, normal = route['nativePath'], route['normalPath']
        entry = pristine[2][native]
        original, compressed = READER.unpack_resource(pristine[0], entry)
        if (active[2][native] != entry or READER.unpack_resource(active[0], active[2][native]) != (original, compressed)):
            raise ValueError(f'The active base already includes a replacement at {native}')
        color = DYE['checked'](route['normalArtwork']).read_bytes()
        if color == READER.unpack_resource(pristine[0], pristine[2][normal])[0]:
            raise ValueError(f'The nominated color layer is still original at {normal}')
        if active is not pristine and color != READER.unpack_resource(active[0], active[2][normal])[0]:
            raise ValueError(f'The nominated color artwork is not installed at {normal}')
        output, metadata, frames, samples, aliases = register_frames(original, color, route, check)
        folder = HERE / route['identity'] / route['layer'] / route['action']
        common = {'nativePath': native, 'sourcePacked': True, 'sourceLoose': False, 'sourceSha256': IO['digest'](original)}
        items.append({**common, **IO['write'](folder / Path(native).name, output, check), 'frames': frames})
        sources.append({**common, 'sourcePackageEntry': entry, 'sourceCompressedSha256': compressed, 'metadata': metadata})
        visuals.append((route, samples))
        proof.append({**route, 'nativeAliases': aliases})
    count = sum(len(item['frames']) for item in items)
    if count != 196:
        raise ValueError('The 14 native dye resources should cover exactly 196 populated positions')
    folder = HERE / f'{SLUG}-{"stock" if base == SOURCE else "active"}-v1'
    manifest = folder / 'manifest.json'
    contract = {'schemaVersion': 1, 'sourceArchiveSha256': READER.ARCHIVE_SHA256,
                'sourcePackage': {'sha256': IO['digest'](active[0])}, 'sourceIndex': {'sha256': IO['digest'](active[1])},
                'items': sources}
    evidence = IO['json_write'](HERE / 'routing-evidence.json', {
        'schemaVersion': 1, 'nativeRenderer': renderer, 'unregisteredSlots': absent, 'items': proof,
        'nativeRuntimeVerified': False, 'userVisualAccepted': False}, check)
    IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': __doc__, 'items': items,
                               'sourceContract': IO['json_write'](folder / 'source-contract.json', contract, check),
                               'route': evidence, 'preview': comparison(visuals, check), 'nativeRuntimeVerified': False},
                     check)
    return manifest, contract, count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-data', default=SOURCE, type=Path)
    parser.add_argument('--client-root', type=Path)
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    base = args.base_data.resolve(strict=True)
    manifest, contract, count = build(base, args.client_root, args.check)
    if args.fixture:
        FIXTURE['fixture'](base, manifest, contract, args.check)
    print(f'{len(contract["items"])} native locomotion dye planes, {count} occupied positions')


if __name__ == '__main__':
    main()
