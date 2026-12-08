"""Register Song Jiang's authored gauze and robe hem on the four existing dye paths."""

import argparse
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
PILOT = HERE.parent
ROOT = HERE.parents[3]
COLOR_HOME = PILOT / 'classics-song-jiang-native-locomotion-v1'
COLOR_MANIFEST = COLOR_HOME / 'song-jiang-role9-stock-v1/manifest.json'
COLOR = runpy.run_path(str(COLOR_HOME / 'prepare.py'))
WU = runpy.run_path(str(PILOT / 'classics-wu-song-native-locomotion-dye-v1/prepare.py'))
DIAO, GZ, DYE, SOURCE, PREFIX, INDEXED, NATIVE, IO, READER, FIXTURE, ACTIONS, LAYERS = (
    WU[k] for k in ('DIAO', 'GZ', 'DYE', 'SOURCE', 'PREFIX', 'INDEXED', 'NATIVE', 'IO', 'READER', 'FIXTURE',
                    'ACTIONS', 'LAYERS'))
MATERIALS = {'hair': ('hat', 'hatLight'), 'cloth': ('jade', 'jadeDark', 'jadeLight')}


def routes(pristine, active, client):
    role, palette = COLOR['capture'](client, active[0], active[2], active is not pristine)
    drafts = {row['nativePath']: row for row in IO['read'](COLOR_MANIFEST)['items']}
    with ZipFile(SOURCE / 'QQTang-Local-v1.3.4.zip') as archive:
        renderer = GZ['registered_art'](archive.read(PREFIX + 'Client.exe'), client)
        loose = {name.removeprefix(PREFIX).casefold() for name in archive.namelist() if name.startswith(PREFIX)}
    present, absent = [], []
    for action, (action_id, _) in ACTIONS.items():
        for layer in ('hair', 'cloth', 'cap', 'face', 'leg'):
            normal = f'object/{layer}/{layer}10901_{action}.img'
            path = normal.removesuffix('.img') + '_m.img'
            expected = layer in MATERIALS
            if path in loose or client and (client / path).exists():
                raise ValueError(f'Unexpected loose override of the known dye route at {path}')
            if (path in pristine[2], path in active[2]) != (expected, expected):
                raise ValueError(f'Original registered dye inventory differs at {path}')
            if not expected:
                absent.append(path)
                continue
            number = int(role['roleMap'][layer])
            if number != 10901 or normal not in drafts or normal not in active[2]:
                raise ValueError(f'Original color route differs at {normal}')
            key = (LAYERS[layer][1] << 24) | (number << 8) | action_id
            present.append({'roleId': 9, 'layer': layer, 'action': action, 'nativePath': path,
                            'normalPath': normal, 'normalArtwork': {k: drafts[normal][k] for k in ('file', 'sha256')},
                            'resourceKey': key, 'dyeKey': key | 128})
    return role, palette, renderer, drafts, present, absent


def matte(image, layer, palette):
    dye_colors = [palette[name] for name in MATERIALS[layer]]
    keep_colors = [color for name, color in palette.items() if name not in MATERIALS[layer]]
    output, protected = [], 0
    for index, (red, green, blue, alpha) in enumerate(image.get_flattened_data()):
        y = (index // image.width + .5) / image.height
        rgb = (red, green, blue)
        # The metallic cloud clasp and skin tones remain on the base plane.
        # Only the cap crown and the green fabric at the robe hem accept dye.
        strength = min(.92, max(0, (.61 - y) * 6)) if layer == 'hair' else (1.0 if green >= red + 5 else 0)
        if (alpha >= 8 and strength and min(WU['separation'](rgb, hue) for hue in dye_colors) + 16
                < min(WU['separation'](rgb, hue) for hue in keep_colors)):
            luminance = round(.2126 * red + .7152 * green + .0722 * blue)
            output.append((luminance, luminance, luminance, round(alpha * strength)))
        else:
            output.append((0, 0, 0, 0))
            protected += alpha >= 32
    mask = Image.new('RGBA', image.size)
    mask.putdata(output)
    return mask, protected


def compile_plane(route, raw, color, palette, check):
    action, layer, path = (route[k] for k in ('action', 'layer', 'nativePath'))
    old, aliases, framing, baseline = WU['load_frames'](raw, action)
    original, _, _, pictures = WU['load_frames'](color, action)
    source, donor = old['frames'], original['frames']
    paint = []
    for picture, color_slot, dye_slot in zip(pictures, donor, source, strict=True):
        mask, protected = matte(picture, layer, palette)
        paint.append((GZ['at_coordinates'](mask, color_slot, dye_slot), protected))
    supports = [DIAO['support'](mask) for mask, _ in paint]
    masks, shades, mirrors = DIAO['encode_masks']([mask for mask, _ in paint], baseline, aliases, ACTIONS[action][1] // 4)
    binary, _, decoded = NATIVE['replace_frames'](raw, masks)
    _, new_aliases, new_framing = DYE['signature'](binary)
    if (len(binary), new_aliases, new_framing) != (len(raw), aliases, framing):
        raise ValueError(f'Song Jiang dye timing or raw frame framing differs for {path}')
    if any(ImageOps.mirror(decoded[right][1]).tobytes() != decoded[left][1].tobytes() for right, left in mirrors):
        raise ValueError(f'Song Jiang dye side mirror differs: {path}')
    proofs, preview = [], []
    for (slot, image), color_slot in zip(decoded, donor, strict=True):
        index = slot['index']
        area = GZ['area'](image)
        changed = ImageChops.subtract(DIAO['support'](image), supports[index]).histogram()[255]
        chroma = max((max(px[:3]) - min(px[:3]) for px in image.get_flattened_data() if px[3] >= 8), default=0)
        minimum = 3 if layer == 'cloth' else 12
        if area < minimum or changed or chroma > 8:
            raise ValueError(f'Authored dye proof differs for {path}/{index}: area={area}, outside={changed}, chroma={chroma}')
        if NATIVE['encode_pixels'](image, 3) == NATIVE['encode_pixels'](baseline[index], 3):
            raise ValueError(f'Original dye payload survives at {path}/{index}')
        png = IO['png_write'](HERE / 'planes' / layer / action / f'{index:02}.png', image, check)
        proofs.append({'index': index, **png, 'dyeOrigin': slot['frameOffset'], 'colorOrigin': color_slot['frameOffset'],
                       'dyeWindow': [slot['width'], slot['height']], 'colorWindow': [color_slot['width'], color_slot['height']],
                       'sourceVisibleA32': GZ['area'](baseline[index]), 'newVisibleA32': area,
                       'protectedBaseA32': paint[index][1], 'outsideMaterialA8': changed, 'maxChroma': chroma,
                       'sourceAlias': aliases[index], 'aliasShade': shades[aliases[index]]})
        preview.append((image, tuple(slot['frameOffset'])))
    return binary, old, proofs, preview, mirrors


def red_sample(plane):
    result = Image.new('RGBA', plane.size)
    result.putdata([(min(255, round(r * 1.25 + 20)), round(g * .5), round(b * .72), a)
                    for r, g, b, a in plane.get_flattened_data()])
    return result


def contact(role, donor, preview, check):
    art = {}
    for key, path in COLOR['PATHS'].items():
        payload = DYE['checked'](donor[path]).read_bytes()
        metadata, _, _, pictures = WU['load_frames'](payload, key[0])
        art[key] = [(picture, tuple(slot['frameOffset'])) for picture, slot in zip(pictures, metadata['frames'], strict=True)]
    sheet = Image.new('RGBA', (6 * 118, 4 * 248), '#2a3d34')
    captions = ImageDraw.Draw(sheet)
    phases = (('stand', 0), *(('walk', phase) for phase in (0, 1, 2, 4, 5)))
    for facing, label in enumerate(COLOR['DIRECTIONS']):
        for column, (action, phase) in enumerate(phases):
            index = facing if action == 'stand' else facing * 6 + phase
            order = sorted(COLOR['PARTS'], key=role['depths'][action][facing].get)
            for dyed in (False, True):
                actor = Image.new('RGBA', (100, 100))
                for part in order:
                    body, offset = art[action, part][index]
                    actor.alpha_composite(body, offset)
                    if dyed and part in MATERIALS:
                        mask, origin = preview[action, part][index]
                        actor.alpha_composite(red_sample(mask), origin)
                x, y = 118*column, 248*facing + int(dyed)*123
                fit = actor.crop((20, 17, 80, 88)).resize((100, 113), Image.Resampling.NEAREST)
                sheet.alpha_composite(fit, (x + 8, y))
                captions.text((x + 7, y + 113), f'{label} {action} {phase} {"dye" if dyed else "base"}', fill='#ebdcb9')
    return IO['png_write'](HERE / 'native-contact.png', sheet, check)


def build(base, client, check):
    pristine = INDEXED(SOURCE)
    active = pristine if base == SOURCE else INDEXED(base)
    if not active[0].startswith(pristine[0]):
        raise ValueError('Selected target lacks the original native package prefix')
    role, palette, renderer, donor, registered, absent = routes(pristine, active, client)
    items, sources, proof, all_previews = [], [], [], {}
    for route in registered:
        path, normal = route['nativePath'], route['normalPath']
        source = pristine[2][path]
        raw, compressed = READER.unpack_resource(pristine[0], source)
        if active[2][path] != source or READER.unpack_resource(active[0], active[2][path]) != (raw, compressed):
            raise ValueError(f'The target already overrides {path}')
        color = DYE['checked'](route['normalArtwork']).read_bytes()
        if color == READER.unpack_resource(pristine[0], pristine[2][normal])[0]:
            raise ValueError(f'Color donor is not original project artwork at {normal}')
        if active is not pristine and color != READER.unpack_resource(active[0], active[2][normal])[0]:
            raise ValueError(f'Color donor is absent from the selected package at {normal}')
        binary, metadata, frames, preview, mirrors = compile_plane(route, raw, color, palette, check)
        common = {'nativePath': path, 'sourceSha256': IO['digest'](raw), 'sourcePacked': True, 'sourceLoose': False}
        filename = HERE / 'planes' / route['layer'] / route['action'] / Path(path).name
        items.append({**common, **IO['write'](filename, binary, check), 'frames': frames})
        sources.append({**common, 'sourcePackageEntry': source, 'sourceCompressedSha256': compressed, 'metadata': metadata})
        all_previews[route['action'], route['layer']] = preview
        proof.append({**route, 'sideMirrorPairs': mirrors})
    if (len(items), sum(len(item['frames']) for item in items), len(absent)) != (4, 56, 6):
        raise ValueError('Song Jiang native dye census differs')
    folder = HERE / ('song-jiang-role9-dye-stock-v1' if base == SOURCE else 'song-jiang-role9-dye-live-v1')
    contract = {'schemaVersion': 1, 'sourceArchiveSha256': READER.ARCHIVE_SHA256,
                'sourcePackage': {'sha256': IO['digest'](active[0])}, 'sourceIndex': {'sha256': IO['digest'](active[1])},
                'items': sources}
    evidence = IO['json_write'](HERE / 'routing-evidence.json', {'schemaVersion': 1, 'role': role,
                               'originalColorManifest': IO['record'](COLOR_MANIFEST), 'runtimeRenderer': renderer,
                               'dyeMaterials': MATERIALS, 'verifiedRoutes': proof, 'absentDyePaths': absent}, check)
    manifest = folder / 'manifest.json'
    IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': __doc__, 'items': items, 'routing': evidence,
                               'preview': contact(role, donor, all_previews, check),
                               'sourceContract': IO['json_write'](folder / 'source-contract.json', contract, check),
                               'nativeRuntimeVerified': False}, check)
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
    print('Song Jiang: four native dye planes, 56 verified frames.')


if __name__ == '__main__':
    main()
