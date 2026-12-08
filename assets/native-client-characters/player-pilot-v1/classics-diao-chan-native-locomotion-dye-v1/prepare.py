"""Build the native Role2 dye planes from installed Diao Chan artwork."""

import argparse
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageColor, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
PILOT = HERE.parent
ROOT = HERE.parents[3]
COLOR_HOME = PILOT / 'classics-diao-chan-native-locomotion-v1'
COLOR_MANIFEST = COLOR_HOME / 'diao-role2-stock-v1/manifest.json'
COLOR = runpy.run_path(str(COLOR_HOME / 'prepare.py'))
WUKONG = runpy.run_path(str(ROOT / 'assets/characters/classics-xiao-wukong-locomotion-dye-v1/prepare.py'))
GZ, DYE, FINAL, SOURCE, PREFIX, INDEXED, NATIVE, IO, READER, FIXTURE, LAYERS, ACTIONS = (
    WUKONG[key] for key in ('GZ', 'DYE', 'FINAL', 'SOURCE', 'PREFIX', 'INDEXED', 'NATIVE', 'IO', 'READER',
                            'FIXTURE', 'LAYERS', 'ACTIONS'))
PALETTE = {name: ImageColor.getrgb(color) for name, color in COLOR['PAINT']['COLORS'].items()}
MATERIALS = {'cap': ('red', 'peach'), 'cloth': ('rose', 'red', 'apricot', 'peach'),
             'leg': ('apricot', 'red')}
PROTECTED = {'cap': ('ink', 'gold', 'pearl', 'rose', 'skin', 'skinLight', 'white'),
             'cloth': ('ink', 'gold', 'pearl', 'shade', 'skin', 'skinLight', 'white'),
             'leg': ('ink', 'gold', 'pearl', 'shade', 'skin', 'skinLight', 'white')}


def registration(pristine, active, client):
    registration = COLOR['capture'](client)
    donors = {item['nativePath']: item for item in IO['read'](COLOR_MANIFEST)['items']}
    with ZipFile(SOURCE / 'QQTang-Local-v1.3.4.zip') as archive:
        renderer = GZ['registered_art'](archive.read(PREFIX + 'Client.exe'), client)
        loose = {name.removeprefix(PREFIX).casefold() for name in archive.namelist() if name.startswith(PREFIX)}
    routes, absent = [], []
    for action, (action_code, _) in ACTIONS.items():
        for layer, (_, category) in LAYERS.items():
            normal = COLOR['asset_path'](action, layer)
            native = normal.removesuffix('.img') + '_m.img'
            if native in loose or client and (client / native).exists():
                raise ValueError(f'Unexpected loose override for {native}')
            if (native in pristine[2], native in active[2]) != ((layer in MATERIALS),) * 2:
                raise ValueError(f'Native dye inventory changed for {native}')
            number = int(registration['layers'][layer])
            if number != 10201 or normal not in donors or normal not in pristine[2] or normal not in active[2]:
                raise ValueError(f'Role2 no longer resolves the expected color layer at {normal}')
            key = (category << 24) | (number << 8) | action_code
            route = {'roleId': 2, 'identity': 'diao-chan', 'layer': layer, 'action': action, 'nativePath': native,
                     'normalPath': normal, 'normalArtwork': {k: donors[normal][k] for k in ('file', 'sha256', 'nativePath')},
                     'resourceKey': key, 'dyeKey': key | 128}
            if layer in MATERIALS:
                routes.append(route)
            else:
                absent.append({**route, 'fixedArchiveLoose': False, 'fixedArchivePacked': False,
                               'activePackageEntry': False, 'activeLoose': False})
    return registration, renderer, routes, absent, donors


def distance(color, name):
    return sum((a - b) ** 2 for a, b in zip(color, PALETTE[name], strict=True))


def paint_material(donor, layer):
    pixels, protected = [], 0
    for index, (red, green, blue, alpha) in enumerate(donor.get_flattened_data()):
        color = (red, green, blue)
        textile = min(distance(color, name) for name in MATERIALS[layer])
        reserved = min(distance(color, name) for name in PROTECTED[layer])
        # The central red lacquer and the gem settings belong to the gilded
        # crown. Only the ribbons hanging past its sides accept a dye.
        x = index % donor.width + .5
        tassel = x < donor.width * .27 or x > donor.width * .73
        allowed = alpha >= 8 and textile + 25 < reserved and (layer != 'cap' or tassel)
        if allowed:
            luma = round(.2126 * red + .7152 * green + .0722 * blue)
            pixels.append((luma, luma, luma, alpha))
        else:
            protected += alpha >= 32
            pixels.append((0, 0, 0, 0))
    picture = Image.new('RGBA', donor.size)
    picture.putdata(pixels)
    return picture, protected


def encode_masks(mattes, native_images, aliases, span):
    support, phase_pixels = {}, {}
    for matte, phase in zip(mattes, aliases, strict=True):
        alpha = matte.getchannel('A')
        if phase in support:
            support[phase] = ImageChops.darker(support[phase], alpha)
        else:
            support[phase] = alpha
            phase_pixels[phase] = matte

    mirrors, pairs = {}, []
    for right in range(span):
        left = right + 2 * span
        mirrored = ImageOps.mirror(native_images[right])
        if mirrored.size == native_images[left].size and mirrored.tobytes() == native_images[left].tobytes():
            lead, follow = aliases[right], aliases[left]
            if lead == follow or (follow in mirrors and mirrors[follow] != lead):
                raise ValueError('The known Role2 side mirror has an unexpected alias')
            mirrors[follow] = lead
            pairs.append((right, left))
    for follow, lead in mirrors.items():
        support[lead] = ImageChops.darker(support[lead], ImageOps.mirror(support[follow]))

    pictures, adjustments, seen = {}, {}, set()
    partners = {lead: follow for follow, lead in mirrors.items()}
    for phase, artwork in phase_pixels.items():
        if phase in mirrors:
            continue
        artwork.putalpha(support[phase])
        pictures[phase], adjustments[phase] = FINAL['distinguish'](artwork, seen)
        if phase in partners:
            follow = partners[phase]
            flipped = ImageOps.mirror(pictures[phase])
            signature = IO['digest'](NATIVE['encode_pixels'](flipped, 3))
            if signature in seen:
                raise ValueError(f'A mirrored dye frame merged with a distinct phase: {phase}')
            seen.add(signature)
            pictures[follow], adjustments[follow] = flipped, adjustments[phase]
    return {index: pictures[phase] for index, phase in enumerate(aliases)}, adjustments, pairs


def support(image):
    return image.getchannel('A').point(lambda opacity: 255 if opacity >= 8 else 0)


def encode(route, stock, color, check):
    source, aliases, framing = DYE['signature'](stock)
    donor, _, _ = DYE['signature'](color)
    count = ACTIONS[route['action']][1]
    frames, color_frames = source['frames'], donor['frames']
    layer = route['layer']
    for metadata in (source, donor):
        if ((metadata['version'], metadata['declaredCanvas'], metadata['directions'], metadata['frameCount'],
             metadata['trailingByteLength']) != (65536, [100, 100], 4, count, 0)
                or any(frame['empty'] or frame['pixelMode'] != 3 for frame in metadata['frames'])):
            raise ValueError(f'Native canvas or slots changed at {route["nativePath"]}')
    window = ('frameOffset', 'width', 'height')
    if any(any(original[k] != authored[k] for k in window)
           for original, authored in zip(frames, color_frames, strict=True)):
        raise ValueError(f'Original dye and color windows disagree: {route["nativePath"]}')

    native_images = [NATIVE['decode_native_frame'](stock, frame) for frame in frames]
    donors = [NATIVE['decode_native_frame'](color, frame) for frame in color_frames]
    painted = [paint_material(image, layer) for image in donors]
    permitted = [support(matte) for matte, _ in painted]
    masks, shade, mirrors = encode_masks([matte for matte, _ in painted], native_images, aliases, count // 4)
    binary, _, decoded = NATIVE['replace_frames'](stock, masks)
    _, output_aliases, output_framing = DYE['signature'](binary)
    if (len(binary), output_aliases, output_framing) != (len(stock), aliases, framing):
        raise ValueError(f'DIMG framing or native repeated phases changed: {route["nativePath"]}')
    if any(ImageOps.mirror(decoded[a][1]).tobytes() != decoded[b][1].tobytes() for a, b in mirrors):
        raise ValueError(f'Side mirrors changed: {route["nativePath"]}')

    folder = HERE / 'planes' / layer / route['action']
    records, samples = [], []
    for index, (slot, image) in enumerate(decoded):
        covered, original = GZ['area'](image), GZ['area'](native_images[index])
        leaks = ImageChops.subtract(support(image), permitted[index]).histogram()[255]
        chroma = max((max(pixel[:3]) - min(pixel[:3]) for pixel in image.get_flattened_data()
                      if pixel[3] >= 8), default=0)
        if covered < 3 or covered > original * 1.30 or leaks or chroma > 8:
            raise ValueError(f'{route["nativePath"]}/{index}: area {covered}/{original}, leak {leaks}, chroma {chroma}')
        if NATIVE['encode_pixels'](image, 3) == NATIVE['encode_pixels'](native_images[index], 3):
            raise ValueError(f'Original dye pixels remain at {route["nativePath"]}/{index}')
        frame = IO['png_write'](folder / f'frame-{index:02}.png', image, check)
        records.append({'index': index, **frame, 'phase': aliases[index], 'offset': slot['frameOffset'],
                        'sourceVisibleA32': original, 'dyeVisibleA32': covered, 'protectedColorA32': painted[index][1],
                        'outsideSelectedMaterialA8': leaks, 'maximumChroma': chroma, 'phaseShade': shade[aliases[index]]})
        samples.append((image, tuple(slot['frameOffset'])))
    return binary, source, records, samples, mirrors


def preview(registry, donors, samples, check):
    paths = {(action, part): COLOR['asset_path'](action, part)
             for action in ACTIONS for part in COLOR['PARTS']}
    colors = {}
    for entry, path in paths.items():
        artwork = DYE['checked'](donors[path]).read_bytes()
        metadata, _, _ = DYE['signature'](artwork)
        colors[entry] = [(NATIVE['decode_native_frame'](artwork, frame), tuple(frame['frameOffset']))
                         for frame in metadata['frames']]
    board = Image.new('RGBA', (6 * 118, 4 * 249), '#283b34')
    draw = ImageDraw.Draw(board)
    for direction, name in enumerate(COLOR['DIRECTIONS']):
        for column, (action, phase) in enumerate((('stand', 0), *(('walk', i) for i in (0, 1, 2, 4, 5)))):
            index = direction if action == 'stand' else direction * 6 + phase
            for dyed in (False, True):
                tile = Image.new('RGBA', (100, 100))
                for layer in registry['depthOrder'][action][direction]:
                    if layer not in COLOR['PARTS']:
                        continue
                    artwork, position = colors[action, layer][index]
                    tile.alpha_composite(artwork, position)
                    if dyed and layer in MATERIALS:
                        plane, offset = samples[action, layer][index]
                        tile.alpha_composite(GZ['sample_tint'](plane), offset)
                x, y = 118 * column, 249 * direction + 122 * dyed
                image = tile.crop((21, 17, 79, 85)).resize((100, 113), Image.Resampling.NEAREST)
                board.alpha_composite(image, (x + 9, y))
                draw.text((x + 10, y + 113), f'{name} {action} {phase} {"dye" if dyed else "base"}', fill='#e6d4a9')
    return IO['png_write'](HERE / 'native-contact.png', board, check)


def build(base, client, check):
    pristine = INDEXED(SOURCE)
    active = pristine if base == SOURCE else INDEXED(base)
    if not active[0].startswith(pristine[0]):
        raise ValueError('The chosen base lacks the original package prefix')
    registry, renderer, routes, absent, donors = registration(pristine, active, client)
    items, source_rows, evidence, samples = [], [], [], {}
    for route in routes:
        path, normal = route['nativePath'], route['normalPath']
        entry = pristine[2][path]
        source, stream = READER.unpack_resource(pristine[0], entry)
        if active[2][path] != entry or READER.unpack_resource(active[0], active[2][path]) != (source, stream):
            raise ValueError(f'The chosen base already replaces {path}')
        color = DYE['checked'](route['normalArtwork']).read_bytes()
        if color == READER.unpack_resource(pristine[0], pristine[2][normal])[0]:
            raise ValueError(f'Expected original artwork at {normal}')
        if active is not pristine and color != READER.unpack_resource(active[0], active[2][normal])[0]:
            raise ValueError(f'The approved color artwork is absent at {normal}')
        binary, metadata, frames, examples, mirrors = encode(route, source, color, check)
        folder = HERE / 'planes' / route['layer'] / route['action']
        common = {'nativePath': path, 'sourcePacked': True, 'sourceLoose': False, 'sourceSha256': IO['digest'](source)}
        items.append({**common, **IO['write'](folder / Path(path).name, binary, check), 'frames': frames})
        source_rows.append({**common, 'sourcePackageEntry': entry, 'sourceCompressedSha256': stream, 'metadata': metadata})
        evidence.append({**route, 'mirrorFramePairs': mirrors})
        samples[route['action'], route['layer']] = examples
    if (len(items), sum(len(item['frames']) for item in items), len(absent)) != (6, 84, 2):
        raise ValueError('The Role2 material path or frame census changed')
    folder = HERE / f'diao-role2-dye-{"stock" if base == SOURCE else "active"}-v1'
    contract = {'schemaVersion': 1, 'sourceArchiveSha256': READER.ARCHIVE_SHA256,
                'sourcePackage': {'sha256': IO['digest'](active[0])}, 'sourceIndex': {'sha256': IO['digest'](active[1])},
                'items': source_rows}
    route = IO['json_write'](HERE / 'routing-evidence.json', {'schemaVersion': 1, 'roleRegistration': registry,
                            'colorManifest': IO['record'](COLOR_MANIFEST), 'nativeRenderer': renderer,
                            'reservedMaterials': PROTECTED, 'dyeMaterials': MATERIALS,
                            'present': evidence, 'absentDyeResources': absent}, check)
    manifest = folder / 'manifest.json'
    IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': __doc__, 'items': items,
                               'sourceContract': IO['json_write'](folder / 'source-contract.json', contract, check),
                               'route': route, 'preview': preview(registry, donors, samples, check),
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
    print('Diao Chan: 6 native dye resources, 84 occupied positions; 2 base hair dye paths absent.')


if __name__ == '__main__':
    main()
