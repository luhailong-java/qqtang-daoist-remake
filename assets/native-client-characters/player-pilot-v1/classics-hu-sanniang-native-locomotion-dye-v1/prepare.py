"""Register the six original native hair, sash and coat dye planes for Hu Sanniang."""

import argparse
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
PILOT = HERE.parent
ROOT = HERE.parents[3]
COLOR_HOME = PILOT / 'classics-hu-sanniang-native-locomotion-v1'
COLOR_MANIFEST = COLOR_HOME / 'hu-sanniang-role18-stock-v1/manifest.json'
COLOR = runpy.run_path(str(COLOR_HOME / 'prepare.py'))
WU = runpy.run_path(str(PILOT / 'classics-wu-song-native-locomotion-dye-v1/prepare.py'))
GZ, DIAO, DYE, SOURCE, PREFIX, INDEXED, NATIVE, IO, READER, FIXTURE, ACTIONS, LAYERS = (
    WU[k] for k in ('GZ', 'DIAO', 'DYE', 'SOURCE', 'PREFIX', 'INDEXED', 'NATIVE', 'IO', 'READER', 'FIXTURE',
                    'ACTIONS', 'LAYERS'))
MATERIALS = {'cap': ('redDark', 'red', 'redLight'), 'hair': ('hair', 'hairLight'), 'cloth': ('jade', 'jadeDark')}


def routes(pristine, target, client):
    role, palette = COLOR['capture'](client, target[0], target[2], target is not pristine)
    drafts = {row['nativePath']: row for row in IO['read'](COLOR_MANIFEST)['items']}
    with ZipFile(SOURCE / 'QQTang-Local-v1.3.4.zip') as archive:
        renderer = GZ['registered_art'](archive.read(PREFIX + 'Client.exe'), client)
        names = {name.removeprefix(PREFIX).casefold() for name in archive.namelist() if name.startswith(PREFIX)}
    present, absent = [], []
    for (action, layer), normal in COLOR['PATHS'].items():
        path = normal.removesuffix('.img') + '_m.img'
        expected = layer in MATERIALS
        if path in names or client and (client / path).exists():
            raise ValueError(f'Unexpected loose original dye override at {path}')
        if (path in pristine[2], path in target[2]) != (expected, expected):
            raise ValueError(f'The original dye inventory changed for {path}')
        if not expected:
            absent.append(path)
            continue
        number = int(role['roleMap'][layer])
        if number != 11801 or normal not in drafts or normal not in target[2]:
            raise ValueError(f'Hu Sanniang color bank resolution changed at {normal}')
        key = LAYERS[layer][1] << 24 | number << 8 | ACTIONS[action][0]
        art = {name: drafts[normal][name] for name in ('file', 'sha256')}
        present.append({'roleId': 18, 'layer': layer, 'action': action, 'nativePath': path, 'normalPath': normal,
                        'resourceKey': key, 'dyeKey': key | 128, 'normalArtwork': art})
    return role, palette, renderer, drafts, present, absent


def paint_material(image, layer, palette):
    eligible = [palette[key] for key in MATERIALS[layer]]
    protected = [value for key, value in palette.items() if key not in MATERIALS[layer]]
    pixels, excluded = [], 0
    for index, pixel in enumerate(image.get_flattened_data()):
        red, green, blue, alpha = pixel
        color = (red, green, blue)
        y = (index // image.width + .5) / image.height
        if layer == 'cap':
            chroma = red >= green + 48 and green >= blue + 7
        elif layer == 'cloth':
            # The green chest plate is part of the armor. Only the material
            # below the sash is dyed, including its two swinging cloth panels.
            chroma = .62 <= y and green >= red + 4 and green >= blue + 3
        else:
            chroma = green < red + 1 and blue < green + 3 and max(color) < 149
        if (alpha >= 8 and chroma and min(WU['separation'](color, value) for value in eligible) + 44
                < min(WU['separation'](color, value) for value in protected)):
            level = round(.2126 * red + .7152 * green + .0722 * blue)
            opacity = round(alpha * (.77 if layer == 'hair' else 1))
            pixels.append((level, level, level, opacity))
        else:
            pixels.append((0, 0, 0, 0))
            excluded += alpha >= 32
    mask = Image.new('RGBA', image.size)
    mask.putdata(pixels)
    return mask, excluded


def align_dye(mask, color, dye, layer):
    placed = GZ['at_coordinates'](mask, color, dye)
    if layer != 'cap':
        return placed
    ox, oy = tuple(d - c for d, c in zip(dye['frameOffset'], color['frameOffset'], strict=True))
    alpha = placed.getchannel('A')
    matrix = bytearray(alpha.tobytes())
    for row in range(placed.height):
        for column in range(placed.width):
            distances = []
            if ox > 0:
                distances.append(column)
            if ox + placed.width < mask.width:
                distances.append(placed.width - column - 1)
            if oy > 0:
                distances.append(row)
            if oy + placed.height < mask.height:
                distances.append(placed.height - row - 1)
            if distances and min(distances) < 2:
                offset = row * placed.width + column
                matrix[offset] = round(matrix[offset] * (.50 if min(distances) == 0 else .77))
    placed.putalpha(Image.frombytes('L', placed.size, bytes(matrix)))
    return placed


def encode(route, raw, color, palette, check):
    action, layer, path = (route[k] for k in ('action', 'layer', 'nativePath'))
    source, aliases, framing, baseline = WU['load_frames'](raw, action)
    original, _, _, pictures = WU['load_frames'](color, action)
    source_slots, color_slots = source['frames'], original['frames']
    files, previews, registered = [], [], []
    for source_slot, color_slot, picture in zip(source_slots, color_slots, pictures, strict=True):
        mask, excluded = paint_material(picture, layer, palette)
        registered.append((align_dye(mask, color_slot, source_slot, layer), excluded))
    permitted = [DIAO['support'](matte) for matte, _ in registered]
    compiled, shades, reflect = DIAO['encode_masks']([matte for matte, _ in registered], baseline, aliases,
                                                    ACTIONS[action][1] // 4)
    binary, _, decoded = NATIVE['replace_frames'](raw, compiled)
    _, output_aliases, output_headers = DYE['signature'](binary)
    if (len(binary), output_aliases, output_headers) != (len(raw), aliases, framing):
        raise ValueError(f'Original native dye aliases or geometry changed at {path}')
    if any(ImageOps.mirror(decoded[a][1]).tobytes() != decoded[b][1].tobytes() for a, b in reflect):
        raise ValueError(f'Left/right native mirror failed for {path}')
    for (slot, image), normal in zip(decoded, color_slots, strict=True):
        index = slot['index']
        area = GZ['area'](image)
        overpaint = ImageChops.subtract(DIAO['support'](image), permitted[index]).histogram()[255]
        chroma = max((max(pixel[:3]) - min(pixel[:3]) for pixel in image.get_flattened_data() if pixel[3] >= 8), default=0)
        minimum = 3 if layer == 'cloth' else 12
        if area < minimum or overpaint or chroma > 8:
            raise ValueError(f'Dye material mismatch at {path}/{index}: area {area}, outside {overpaint}, chroma {chroma}')
        if NATIVE['encode_pixels'](image, 3) == NATIVE['encode_pixels'](baseline[index], 3):
            raise ValueError(f'Original native dye pixels remained at {path}/{index}')
        png = IO['png_write'](HERE / 'planes' / layer / action / f'{index:02}.png', image, check)
        files.append({'index': index, **png, 'dyeOffset': slot['frameOffset'], 'colorOffset': normal['frameOffset'],
                      'dyeWindow': [slot['width'], slot['height']], 'colorWindow': [normal['width'], normal['height']],
                      'fixedCoverageA32': GZ['area'](baseline[index]), 'authoredCoverageA32': area,
                      'protectedBaseA32': registered[index][1], 'outsideMaterialA8': overpaint, 'maximumChroma': chroma,
                      'originalAlias': aliases[index], 'phaseShade': shades[aliases[index]]})
        previews.append((image, tuple(slot['frameOffset'])))
    return binary, source, files, previews, reflect


def review(role, donors, footage, check):
    board = Image.new('RGBA', (6*120, 4*260), '#2e4036')
    label = ImageDraw.Draw(board)
    original = {}
    for key, path in COLOR['PATHS'].items():
        data = DYE['checked'](donors[path]).read_bytes()
        meta, _, _, tiles = WU['load_frames'](data, key[0])
        original[key] = [(sprite, tuple(slot['frameOffset'])) for sprite, slot in zip(tiles, meta['frames'], strict=True)]
    phases = (('stand', 0), *(('walk', phase) for phase in (0, 1, 2, 4, 5)))
    for facing, direction in enumerate(COLOR['DIRECTIONS']):
        for column, (action, phase) in enumerate(phases):
            index = facing if action == 'stand' else facing * 6 + phase
            layers = sorted(COLOR['PARTS'], key=role['depths'][action][facing].get)
            for dyed in (False, True):
                tile = Image.new('RGBA', (100, 100))
                for layer in layers:
                    image, offset = original[action, layer][index]
                    tile.alpha_composite(image, offset)
                    if dyed and layer in MATERIALS:
                        mask, position = footage[action, layer][index]
                        tile.alpha_composite(GZ['sample_tint'](mask), position)
                x, y = column * 120, facing * 260 + int(dyed) * 128
                display = tile.crop((10, 7, 90, 87)).resize((114, 114), Image.Resampling.NEAREST)
                board.alpha_composite(display, (x + 2, y + 1))
                label.text((x + 5, y + 115), f'{direction} {action} {phase} {"dye" if dyed else "base"}', fill='#f4dfb3')
    return IO['png_write'](HERE / 'native-contact.png', board, check)


def build(base, client, check):
    pristine = INDEXED(SOURCE)
    target = pristine if base == SOURCE else INDEXED(base)
    if not target[0].startswith(pristine[0]):
        raise ValueError('The selected package does not retain the locked native prefix')
    role, palette, renderer, donors, present, absent = routes(pristine, target, client)
    manifest_items, sources, traces, previews = [], [], [], {}
    for route in present:
        path, normal = route['nativePath'], route['normalPath']
        pointer = pristine[2][path]
        raw, compressed = READER.unpack_resource(pristine[0], pointer)
        if target[2][path] != pointer or READER.unpack_resource(target[0], target[2][path]) != (raw, compressed):
            raise ValueError(f'A competing overlay already changes the native dye payload at {path}')
        color = DYE['checked'](route['normalArtwork']).read_bytes()
        if color == READER.unpack_resource(pristine[0], pristine[2][normal])[0]:
            raise ValueError(f'Expected project artwork at {normal}')
        if target is not pristine and color != READER.unpack_resource(target[0], target[2][normal])[0]:
            raise ValueError(f'The selected base lacks the verified original Hu Sanniang color route at {normal}')
        binary, metadata, frames, cards, mirrors = encode(route, raw, color, palette, check)
        common = {'nativePath': path, 'sourceSha256': IO['digest'](raw), 'sourcePacked': True, 'sourceLoose': False}
        output = HERE / 'planes' / route['layer'] / route['action'] / Path(path).name
        manifest_items.append({**common, **IO['write'](output, binary, check), 'frames': frames})
        sources.append({**common, 'sourcePackageEntry': pointer, 'sourceCompressedSha256': compressed, 'metadata': metadata})
        traces.append({**route, 'sourceSideMirrorPairs': mirrors})
        previews[route['action'], route['layer']] = cards
    if (len(manifest_items), sum(len(item['frames']) for item in manifest_items), len(absent)) != (6, 84, 4):
        raise ValueError('Hu Sanniang native dye census changed')
    directory = HERE / ('hu-sanniang-role18-dye-stock-v1' if base == SOURCE else 'hu-sanniang-role18-dye-live-v1')
    contract = {'schemaVersion': 1, 'sourceArchiveSha256': READER.ARCHIVE_SHA256,
                'sourcePackage': {'sha256': IO['digest'](target[0])}, 'sourceIndex': {'sha256': IO['digest'](target[1])},
                'items': sources}
    evidence = IO['json_write'](HERE / 'routing-evidence.json', {'schemaVersion': 1, 'role': role,
                               'fixedColorBank': IO['record'](COLOR_MANIFEST), 'nativeRenderer': renderer,
                               'dyeMaterials': MATERIALS, 'registeredResources': traces, 'absentDyeResources': absent}, check)
    manifest = directory / 'manifest.json'
    IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': __doc__, 'items': manifest_items, 'routes': evidence,
                               'sourceContract': IO['json_write'](directory / 'source-contract.json', contract, check),
                               'review': review(role, donors, previews, check), 'nativeRuntimeVerified': False}, check)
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
    print('Hu Sanniang: six native dye paths and 84 occupied frame slots.')


if __name__ == '__main__':
    main()
