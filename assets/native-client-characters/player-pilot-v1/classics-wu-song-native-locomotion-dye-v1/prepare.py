"""Build the four native dye planes registered for Wu Song's Role7 locomotion."""

import argparse
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
PILOT = HERE.parent
ROOT = HERE.parents[3]
COLOR_HOME = PILOT / 'classics-wu-song-native-locomotion-v1'
COLOR_MANIFEST = COLOR_HOME / 'wu-song-role7-stock-v1/manifest.json'
COLOR = runpy.run_path(str(COLOR_HOME / 'prepare.py'))
DIAO = runpy.run_path(str(PILOT / 'classics-diao-chan-native-locomotion-dye-v1/prepare.py'))
GZ, DYE, SOURCE, PREFIX, INDEXED, NATIVE, IO, READER, FIXTURE, LAYERS, ACTIONS = (
    DIAO[key] for key in ('GZ', 'DYE', 'SOURCE', 'PREFIX', 'INDEXED', 'NATIVE', 'IO', 'READER', 'FIXTURE', 'LAYERS',
                          'ACTIONS'))
MATERIALS = {'hair': ('hair', 'hairLight'), 'cloth': ('navy', 'navyLight', 'navyShadow')}


def capture(pristine, active, client):
    registry, palette = COLOR['capture'](client)
    color_art = {item['nativePath']: item for item in IO['read'](COLOR_MANIFEST)['items']}
    with ZipFile(SOURCE / 'QQTang-Local-v1.3.4.zip') as archive:
        native = GZ['registered_art'](archive.read(PREFIX + 'Client.exe'), client)
        loose = {name.removeprefix(PREFIX).casefold() for name in archive.namelist() if name.startswith(PREFIX)}
    routes, absent = [], []
    for (action, layer), normal in COLOR['PATHS'].items():
        path = normal.removesuffix('.img') + '_m.img'
        if normal not in color_art or normal not in pristine[2] or normal not in active[2]:
            raise ValueError(f'Original color donor is absent at {normal}')
        if path in loose or (client and (client / path).exists()):
            raise ValueError(f'Unexpected loose native dye at {path}')
        expected = layer in MATERIALS
        if (path in pristine[2], path in active[2]) != (expected, expected):
            raise ValueError(f'Original dye inventory changed at {path}')
        route = {'roleId': 7, 'layer': layer, 'action': action, 'nativePath': path, 'normalPath': normal}
        if not expected:
            absent.append({**route, 'fixedLoose': False, 'fixedPacked': False, 'activeLoose': False, 'activePacked': False})
            continue
        number = int(registry['roleMap'][layer])
        if number != 10701:
            raise ValueError(f'Unexpected role material index: {path}')
        key = LAYERS[layer][1] << 24 | number << 8 | ACTIONS[action][0]
        donor = {k: color_art[normal][k] for k in ('nativePath', 'file', 'sha256')}
        routes.append({**route, 'normalArtwork': donor, 'resourceKey': key, 'dyeKey': key | 128})
    return registry, palette, native, color_art, routes, absent


def separation(color, reference):
    return sum((a - b) ** 2 for a, b in zip(color, reference, strict=True))


def hair_opacity(x, y, direction):
    # The top sweep can take a dressing tint. The undercut, temples and nape
    # keep their base brown color even at the end of a walk frame.
    if direction == 'left':
        x = 1 - x
    edge = x > .62 if direction in ('right', 'left') else x < .22 or x > .78
    limit = .47 if edge else .61
    return min(.84, max(0, (limit - y) * 5.2))


def material(donor, layer, direction, palette):
    selected = [palette[name] for name in MATERIALS[layer]]
    reserved = [color for name, color in palette.items() if name not in MATERIALS[layer]]
    rows, protected = [], 0
    for index, (red, green, blue, alpha) in enumerate(donor.get_flattened_data()):
        if alpha < 8:
            rows.append((0, 0, 0, 0))
            continue
        rgb = (red, green, blue)
        if layer == 'hair':
            x = (index % donor.width + .5) / donor.width
            y = (index // donor.width + .5) / donor.height
            opacity = hair_opacity(x, y, direction)
        else:
            # Blue wool is the only material here that may take a dye. Its
            # cream layers, vermilion tie, jade and tiger markings stay painted.
            opacity = 1.0 if blue >= red + 6 and blue >= green + 5 else 0.0
        if (not opacity or (min(separation(rgb, swatch) for swatch in selected) + 25
                            >= min(separation(rgb, swatch) for swatch in reserved))):
            rows.append((0, 0, 0, 0))
            protected += alpha >= 32
            continue
        value = round(.2126 * red + .7152 * green + .0722 * blue)
        rows.append((value, value, value, round(alpha * opacity)))
    image = Image.new('RGBA', donor.size)
    image.putdata(rows)
    return image, protected


def load_frames(data, action):
    metadata, aliases, framing = DYE['signature'](data)
    envelope = (metadata['version'], metadata['declaredCanvas'], metadata['directions'], metadata['frameCount'],
                metadata['trailingByteLength'])
    if envelope != (65536, [100, 100], 4, ACTIONS[action][1], 0):
        raise ValueError('Unexpected Wu Song four-way DIMG envelope')
    if any(slot['empty'] or slot['pixelMode'] != 3 for slot in metadata['frames']):
        raise ValueError('Unexpected Wu Song frame encoding')
    return metadata, aliases, framing, [NATIVE['decode_native_frame'](data, slot) for slot in metadata['frames']]


def encode(route, source, normal, palette, check):
    action, layer, path = (route[key] for key in ('action', 'layer', 'nativePath'))
    metadata, aliases, framing, baseline = load_frames(source, action)
    donor, _, _, original = load_frames(normal, action)
    span = ACTIONS[action][1] // 4
    registered = []
    for index, (artwork, old, new) in enumerate(zip(original, donor['frames'], metadata['frames'], strict=True)):
        matte, protected = material(artwork, layer, COLOR['DIRECTIONS'][index // span], palette)
        registered.append((GZ['at_coordinates'](matte, old, new), protected))
    allowed = [DIAO['support'](matte) for matte, _ in registered]
    masks, shades, mirrors = DIAO['encode_masks']([matte for matte, _ in registered], baseline, aliases, span)
    payload, _, decoded = NATIVE['replace_frames'](source, masks)
    _, output_aliases, output_framing = DYE['signature'](payload)
    if (len(payload), output_aliases, output_framing) != (len(source), aliases, framing):
        raise ValueError(f'Original native timing or frame windows changed at {path}')
    if any(ImageOps.mirror(decoded[a][1]).tobytes() != decoded[b][1].tobytes() for a, b in mirrors):
        raise ValueError(f'Original left/right mirror groups changed at {path}')

    frames, preview = [], []
    folder = HERE / 'planes' / layer / action
    for index, (slot, image) in enumerate(decoded):
        before, covered = GZ['area'](baseline[index]), GZ['area'](image)
        leaked = ImageChops.subtract(DIAO['support'](image), allowed[index]).histogram()[255]
        chroma = max((max(pixel[:3]) - min(pixel[:3]) for pixel in image.get_flattened_data() if pixel[3] >= 8), default=0)
        if leaked or chroma > 8 or not 5 <= covered <= before * 1.25:
            raise ValueError(f'{path}/{index}: painted coverage {covered}/{before}, outside {leaked}, chroma {chroma}')
        if NATIVE['encode_pixels'](image, 3) == NATIVE['encode_pixels'](baseline[index], 3):
            raise ValueError(f'Old dye pixels survive at {path}/{index}')
        color_slot = donor['frames'][index]
        frames.append({'index': index, **IO['png_write'](folder / f'{index:02}.png', image, check),
                       'dyeOffset': slot['frameOffset'], 'colorOffset': color_slot['frameOffset'],
                       'dyeWindow': [slot['width'], slot['height']],
                       'colorWindow': [color_slot['width'], color_slot['height']],
                       'sourceVisibleA32': before, 'dyeVisibleA32': covered, 'protectedColorA32': registered[index][1],
                       'outsideMaterialA8': leaked, 'phase': aliases[index], 'phaseShade': shades[aliases[index]],
                       'maximumChroma': chroma})
        preview.append((image, tuple(slot['frameOffset'])))
    return payload, metadata, frames, preview, mirrors


def contact(registry, donors, masks, check):
    clips = {}
    for key, normal in COLOR['PATHS'].items():
        data = DYE['checked'](donors[normal]).read_bytes()
        meta, _, _, pictures = load_frames(data, key[0])
        clips[key] = [(sprite, tuple(slot['frameOffset'])) for sprite, slot in zip(pictures, meta['frames'], strict=True)]
    board = Image.new('RGBA', (6 * 118, 4 * 250), '#283b34')
    draw = ImageDraw.Draw(board)
    for facing, name in enumerate(COLOR['DIRECTIONS']):
        for column, (action, step) in enumerate((('stand', 0), *(('walk', phase) for phase in (0, 1, 2, 4, 5)))):
            index = facing if action == 'stand' else facing * 6 + step
            parts = sorted(COLOR['PARTS'], key=registry['depths'][action][facing].get)
            for tinted in (False, True):
                tile = Image.new('RGBA', (100, 100))
                for part in parts:
                    image, offset = clips[action, part][index]
                    tile.alpha_composite(image, offset)
                    if tinted and part in MATERIALS:
                        plane, dye_offset = masks[action, part][index]
                        tile.alpha_composite(GZ['sample_tint'](plane), dye_offset)
                x, y = column * 118, 250 * facing + 124 * tinted
                fit = tile.crop((20, 17, 80, 88)).resize((100, 114), Image.Resampling.NEAREST)
                board.alpha_composite(fit, (x + 8, y))
                draw.text((x + 7, y + 114), f'{name} {action} {step} {"tint" if tinted else "base"}', fill='#f0ddad')
    return IO['png_write'](HERE / 'native-contact.png', board, check)


def build(base, client, check):
    pristine = INDEXED(SOURCE)
    active = pristine if base == SOURCE else INDEXED(base)
    if not active[0].startswith(pristine[0]):
        raise ValueError('Selected base lacks the fixed native package prefix')
    registry, palette, native, donors, routes, absent = capture(pristine, active, client)
    items, sources, traces, samples = [], [], [], {}
    for route in routes:
        path, normal = route['nativePath'], route['normalPath']
        entry = pristine[2][path]
        raw, compressed = READER.unpack_resource(pristine[0], entry)
        if active[2][path] != entry or READER.unpack_resource(active[0], active[2][path]) != (raw, compressed):
            raise ValueError(f'The active pack already changes {path}')
        color = DYE['checked'](route['normalArtwork']).read_bytes()
        if color == READER.unpack_resource(pristine[0], pristine[2][normal])[0]:
            raise ValueError(f'Expected the project original color artwork at {normal}')
        if active is not pristine and color != READER.unpack_resource(active[0], active[2][normal])[0]:
            raise ValueError(f'Project original color artwork is absent at {normal}')
        binary, metadata, frames, preview, mirrors = encode(route, raw, color, palette, check)
        common = {'nativePath': path, 'sourcePacked': True, 'sourceLoose': False, 'sourceSha256': IO['digest'](raw)}
        output = HERE / 'planes' / route['layer'] / route['action'] / Path(path).name
        items.append({**common, **IO['write'](output, binary, check), 'frames': frames})
        sources.append({**common, 'sourcePackageEntry': entry, 'sourceCompressedSha256': compressed, 'metadata': metadata})
        samples[route['action'], route['layer']] = preview
        traces.append({**route, 'nativeMirrorPairs': mirrors})
    if (len(items), sum(len(item['frames']) for item in items), len(absent)) != (4, 56, 6):
        raise ValueError('Role7 registered dye resource census differs')
    directory = HERE / ('wu-song-role7-dye-stock-v1' if base == SOURCE else 'wu-song-role7-dye-live-v1')
    contract = {'schemaVersion': 1, 'sourceArchiveSha256': READER.ARCHIVE_SHA256,
                'sourcePackage': {'sha256': IO['digest'](active[0])}, 'sourceIndex': {'sha256': IO['digest'](active[1])},
                'items': sources}
    route = IO['json_write'](HERE / 'routing-evidence.json', {'schemaVersion': 1, 'role': registry,
                            'normalManifest': IO['record'](COLOR_MANIFEST), 'nativeRenderer': native,
                            'dyeMaterials': MATERIALS, 'routes': traces, 'absentDyePaths': absent}, check)
    manifest = directory / 'manifest.json'
    IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': __doc__, 'items': items,
                               'sourceContract': IO['json_write'](directory / 'source-contract.json', contract, check),
                               'route': route, 'preview': contact(registry, donors, samples, check),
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
    print('Wu Song Role7: 4 archived native dye resources, 56 verified frame slots.')


if __name__ == '__main__':
    main()
