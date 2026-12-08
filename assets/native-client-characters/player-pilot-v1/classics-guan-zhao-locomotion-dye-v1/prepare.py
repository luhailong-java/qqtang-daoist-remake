"""Register translucent dye materials for the approved Guan Yu and Zhao Yun locomotion art."""

import argparse
from configparser import RawConfigParser
from pathlib import Path
import runpy
import struct
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageDraw


HERE = Path(__file__).resolve().parent
PILOT = HERE.parent
DYE = runpy.run_path(str(PILOT / 'classics-cloth-dye-layer-refinement-v1/prepare.py'))
FINAL = DYE['FINAL']
ROOT, SOURCE, PREFIX, INDEXED, NATIVE, IO, READER, FIXTURE = (
    DYE[key] for key in ('ROOT', 'SOURCE', 'PREFIX', 'INDEXED', 'NATIVE', 'IO', 'READER', 'FIXTURE')
)
LAYERS = {'cap': (0, 8), 'hair': (5, 13), 'cloth': (13, 22), 'leg': (17, 27)}
SUBJECTS = {
    1: ('guan-yu', dict(hair='classics-guan-yu-native-head-motion-v1',
                        leg='classics-guan-yu-native-robe-motion-v1')),
    4: ('zhao-yun', dict(cloth='classics-zhao-yun-native-default-{action}-v1',
                         hair='classics-zhao-yun-native-default-{action}-v1',
                         cap='classics-zhao-yun-native-default-{action}-v1',
                         leg='classics-zhao-yun-native-default-{action}-v1')),
}
ACTIONS = {'stand': (1, 4), 'walk': (4, 24)}


def registered_art(executable, client):
    if IO['digest'](executable) != FINAL['GRAY']['EXE_SHA']:
        raise ValueError('Unexpected executable for the two-plane character renderer')
    if client and IO['digest']((client / 'Client.exe').read_bytes()) != IO['digest'](executable):
        raise ValueError('The installed character renderer differs from the fixed executable')

    def read(address, size):
        return DYE['native_window'](executable, address, size)

    windows = []
    for name, address, size, expected in DYE['DRAW']:
        if IO['digest'](read(address, size)) != expected:
            raise ValueError(f'The pinned two-plane instruction window differs at {address:#x}')
        windows.append({'scope': name, 'virtualAddress': address, 'byteLength': size, 'sha256': expected})
    for layer, (slot, kind) in LAYERS.items():
        dispatch, = struct.unpack('<I', read(0x426BC1 + slot * 4, 4))
        case = read(0x447FCE + kind - 1, 1)[0]
        if (read(dispatch + 8, 2) != bytes((0x6a, kind))
                or read(0x447FAA + case * 4, 4) != struct.pack('<I', 0x447CFC)):
            raise ValueError(f'The common native dye formatter no longer serves {layer}')
    return {'exeSha256': IO['digest'](executable), 'windows': windows,
            'baseKeyFlag': 0, 'baseColorArgument': -1, 'dyeKeyFlag': 128,
            'dyeColorArgument': 'effective nonnegative selected color',
            'drawOriginDirectionAndFrameShared': True}


def routes(stock_rows, client):
    definitions = {row['roleId']: row for row in IO['read'](PILOT / 'source-evidence.json')['players']}
    resolved = []
    with ZipFile(SOURCE / 'QQTang-Local-v1.3.4.zip') as archive:
        renderer = registered_art(archive.read(PREFIX + 'Client.exe'), client)
        members = {name.removeprefix(PREFIX).casefold(): name for name in archive.namelist() if name.startswith(PREFIX)}
        for role, (identity, groups) in SUBJECTS.items():
            row = definitions[role]
            ini = archive.read(row['archiveMember'])
            relative = row['archiveMember'].removeprefix(PREFIX)
            compiled = Path(relative).with_suffix('.cfg')
            settings = RawConfigParser()
            settings.read_string(ini.decode(row['encoding']))
            if (IO['digest'](ini) != row['sha256'] or compiled.as_posix().casefold() in members
                    or client and ((client / relative).read_bytes() != ini or (client / compiled).exists())):
                raise ValueError(f'The active Role{role} default appearance descriptor differs')
            for layer, group in groups.items():
                kind = LAYERS[layer][1]
                for action, (code, _) in ACTIONS.items():
                    number = settings.getint(action, layer)
                    color = f'object/{layer}/{layer}{number}_{action}.img'
                    native = color.removesuffix('.img') + '_m.img'
                    if (number != 10001 + 100 * role or not {color, native} <= stock_rows.keys()
                            or any(path in members or client and (client / path).exists()
                                   for path in (color, native))):
                        raise ValueError(f'Unexpected native locomotion bank at {native}')
                    manifest = PILOT / group.format(action=action) / 'manifest.json'
                    match, = [item for item in IO['read'](manifest)['items'] if item['nativePath'] == color]
                    original = {key: match[key] for key in ('file', 'sha256', 'nativePath')}
                    resolved.append({'roleId': role, 'identity': identity, 'layer': layer, 'action': action,
                                     'nativePath': native, 'normalPath': color, 'iniSha256': row['sha256'],
                                     'resourceKey': (kind << 24) | (number << 8) | code,
                                     'dyeKey': (kind << 24) | (number << 8) | code | 0x80,
                                     'normalManifest': IO['record'](manifest), 'normalArtwork': original})
    return renderer, resolved


def at_coordinates(image, base, window):
    x, y = (target - source for target, source in zip(window['frameOffset'], base['frameOffset'], strict=True))
    return image.crop((x, y, x + window['width'], y + window['height']))


def selected_material(pixel, role, layer):
    r, g, b, alpha = pixel
    if not alpha:
        return False
    metal = 85 < r < g * 1.48 and r >= b * 1.30 and g >= b * 1.13 and r >= g * 1.05
    if role == 4 and layer in ('hair', 'leg'):
        # The source tints each full layer, including Zhao Yun's dark locks and ankle wraps.
        return True
    if layer == 'cloth':
        # Colored silk, not the silver plates, buckle or neutral seam highlights.
        textile = (r > g * 1.45 and r > b * 1.20) or (max(g, b) > r + 10)
        shadow = max(r, g, b) < 145 and (max(r, g, b) - min(r, g, b)) < 35
        return not metal and (textile or shadow)
    return not metal


def material_plane(image, role, layer):
    def convert(pixel):
        r, g, b, alpha = pixel
        if not selected_material(pixel, role, layer):
            return 0, 0, 0, 0
        luminance = round(.2126 * r + .7152 * g + .0722 * b)
        return luminance, luminance, luminance, alpha

    plane = Image.new('RGBA', image.size)
    plane.putdata([convert(pixel) for pixel in image.get_flattened_data()])
    return plane


def bright_support(image):
    return image.getchannel('A').point(lambda opacity: 255 if opacity >= 32 else 0)


def area(image):
    return bright_support(image).histogram()[255]


def phase_art(pristine, normal, stock_meta, normal_meta, phases, route):
    stock_frames, normal_frames = stock_meta['frames'], normal_meta['frames']
    compiled, diagnostics, earlier = {}, {}, set()
    for phase in dict.fromkeys(value for value in phases if value is not None):
        members = [index for index, value in enumerate(phases) if value == phase]
        index = members[0]
        stock_window, donor_window = stock_frames[index], normal_frames[index]
        donor = NATIVE['decode_native_frame'](normal, donor_window)
        clip = at_coordinates(donor, donor_window, stock_window)
        role, layer = route['roleId'], route['layer']
        material = material_plane(clip, role, layer)
        common = material.getchannel('A')
        for other in members[1:]:
            base = normal_frames[other]
            visible = material_plane(
                at_coordinates(NATIVE['decode_native_frame'](normal, base), base, stock_frames[other]),
                role, layer).getchannel('A')
            common = ImageChops.darker(common, visible)
        material.putalpha(common)
        reference = NATIVE['decode_native_frame'](pristine, stock_window)
        registered = area(reference)
        compiled[phase], adjustment = FINAL['distinguish'](material, earlier)
        diagnostics[phase] = {'baseFrameUsed': index, 'fixedDyeAlpha32': registered, 'shadeAdjustment': adjustment}
    return compiled, diagnostics


def convert(pristine, normal, route, check):
    base, phases, framing = DYE['signature'](pristine)
    donor, _, _ = DYE['signature'](normal)
    _, positions = ACTIONS[route['action']]
    frames, donor_slots = base['frames'], donor['frames']
    dimensions = ([100, 100], 4, positions)
    if ((base['declaredCanvas'], base['directions'], len(frames)) != dimensions
            or (donor['declaredCanvas'], donor['directions'], len(donor_slots)) != dimensions
            or any(slot['pixelMode'] != 3 for slot in frames)
            or any(gray['empty'] != color['empty'] for gray, color in zip(frames, donor_slots, strict=True))):
        raise ValueError(f'The fixed native directions or artwork frame count differs at {route["nativePath"]}')
    art, measurements = phase_art(pristine, normal, base, donor, phases, route)
    data, _, decoded = NATIVE['replace_frames'](pristine, {
        index: art[phase] for index, phase in enumerate(phases) if phase is not None})
    _, decoded_phases, decoded_framing = DYE['signature'](data)
    if len(data) != len(pristine) or phases != decoded_phases or framing != decoded_framing:
        raise ValueError(f'Native movement headers, blank positions or repeated poses changed at {route["nativePath"]}')

    folder = HERE / route['identity'] / route['layer'] / route['action']
    occupied = []
    examples = []
    for slot, plane in decoded:
        index = slot['index']
        phase = phases[index]
        authored = NATIVE['decode_native_frame'](normal, donor_slots[index])
        matched = at_coordinates(authored, donor_slots[index], slot)
        original = NATIVE['decode_native_frame'](pristine, slot)
        metrics = measurements[phase]
        visible = bright_support(plane)
        count = visible.histogram()[255]
        allowed = bright_support(material_plane(matched, route['roleId'], route['layer']))
        leaks = ImageChops.subtract(visible, allowed).histogram()[255]
        maximum = max((max(pixel[:3]) - min(pixel[:3]) for pixel in plane.get_flattened_data()
                       if pixel[3] >= 32), default=0)
        if (leaks or maximum > 8 or count < max(5, round(area(original) * .26))
                or count > round(area(original) * 1.22)):
            raise ValueError(f'Unexpected dye selection at {route["nativePath"]}/{index}: '
                             f'{leaks} outside material, {count}/{area(original)} area, {maximum} channel delta')
        occupied.append({'index': index, 'phase': phase, 'dyeOffset': slot['frameOffset'],
                         'normalOffset': donor_slots[index]['frameOffset'], 'authoredDyeAlpha32': count,
                         'visibleOutsideRegisteredMaterial': leaks, 'maximumChannelDelta': maximum,
                         **metrics, **IO['png_write'](folder / f'frame-{index:02}.png', plane, check)})
        examples.append((slot, plane, donor_slots[index], authored))
    return data, base, occupied, examples, phases


def sample_tint(plane):
    colored = Image.new('RGBA', plane.size)
    colored.putdata([(round(r * .36), round(g * .9), min(255, round(b * 1.1)), a)
                     for r, g, b, a in plane.get_flattened_data()])
    return colored


def preview(routes_and_frames, check):
    canvas = Image.new('RGBA', (966, 124 * len(routes_and_frames)), '#263b31')
    draw = ImageDraw.Draw(canvas)
    for row, (route, examples) in enumerate(routes_and_frames):
        prefix = f'{route["identity"]} {route["layer"]} {route["action"]}'
        draw.text((8, row * 124 + 5), prefix, fill='#f2e9c8')
        step = len(examples) // 4
        for facing, (slot, dye, color_slot, color) in enumerate(examples[::step]):
            for i in range(3):
                sample = Image.new('RGBA', (100, 100))
                if i != 1:
                    sample.alpha_composite(color, tuple(color_slot['frameOffset']))
                if i:
                    sample.alpha_composite(dye if i == 1 else sample_tint(dye), tuple(slot['frameOffset']))
                x, y = 5 + (facing * 3 + i) * 80, row * 124 + 18
                canvas.alpha_composite(sample.resize((80, 80), Image.Resampling.NEAREST), (x, y))
                draw.text((x+5, y+82), ('Base', 'Plane', 'Tint sample')[i], fill='#a9c6ab')
    return IO['png_write'](HERE / 'native-contact.png', canvas, check)


def build(base, client, check):
    pristine = INDEXED(SOURCE)
    current = pristine if base == SOURCE else INDEXED(base)
    if not current[0].startswith(pristine[0]):
        raise ValueError('The target package does not retain its fixed original prefix')
    renderer, registration = routes(pristine[2], client)
    manifests, source_rows, review, proof = [], [], [], []
    for route in registration:
        path, normal = route['nativePath'], route['normalPath']
        original_row = pristine[2][path]
        raw, compressed = READER.unpack_resource(pristine[0], original_row)
        if (current[2][path] != original_row
                or READER.unpack_resource(current[0], current[2][path]) != (raw, compressed)):
            raise ValueError(f'A prior update already replaces this original dye bank at {path}')
        donor = DYE['checked'](route['normalArtwork']).read_bytes()
        if donor == READER.unpack_resource(pristine[0], pristine[2][normal])[0]:
            raise ValueError(f'The registered artwork is not an original project replacement at {normal}')
        if current is not pristine and donor != READER.unpack_resource(current[0], current[2][normal])[0]:
            raise ValueError(f'The approved normal artwork is not active at {normal}')
        output, meta, frames, samples, phases = convert(raw, donor, route, check)
        folder = HERE / route['identity'] / route['layer'] / route['action']
        row = {'nativePath': path, 'sourcePacked': True, 'sourceLoose': False, 'sourceSha256': IO['digest'](raw)}
        manifests.append({**row, **IO['write'](folder / Path(path).name, output, check), 'frames': frames})
        source_rows.append({**row, 'sourcePackageEntry': original_row,
                            'sourceCompressedSha256': compressed, 'metadata': meta})
        proof.append({**route, 'sourcePhaseAliases': phases})
        review.append((route, samples))
    edition = 'stock' if base == SOURCE else 'active'
    folder = HERE / f'guan-zhao-locomotion-dye-{edition}-v1'
    contract = {'schemaVersion': 1, 'sourceArchiveSha256': READER.ARCHIVE_SHA256,
                'sourcePackage': {'sha256': IO['digest'](current[0])},
                'sourceIndex': {'sha256': IO['digest'](current[1])}, 'items': source_rows}
    route_record = IO['json_write'](HERE / 'routing-evidence.json', {
        'schemaVersion': 1, 'nativeRenderer': renderer, 'items': proof,
        'nativeRuntimeVerified': False, 'userVisualAccepted': False}, check)
    path = folder / 'manifest.json'
    IO['json_write'](path, {'schemaVersion': 1, 'purpose': __doc__, 'items': manifests,
                           'sourceContract': IO['json_write'](folder / 'source-contract.json', contract, check),
                           'route': route_record, 'preview': preview(review, check),
                           'nativeRuntimeVerified': False}, check)
    return path, contract, sum(len(row['frames']) for row in manifests)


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
