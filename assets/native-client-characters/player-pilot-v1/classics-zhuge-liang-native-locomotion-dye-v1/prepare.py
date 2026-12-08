"""Fit Zhuge Liang's dye planes to the native stand and walk art."""

import argparse
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageDraw, ImageFilter


HERE = Path(__file__).resolve().parent
PILOT = HERE.parent
COLOR = runpy.run_path(str(PILOT / 'classics-zhuge-liang-native-locomotion-v1/prepare.py'))
GZ = runpy.run_path(str(PILOT / 'classics-guan-zhao-locomotion-dye-v1/prepare.py'))
SOURCE, PREFIX, INDEXED, NATIVE, IO, READER, FIXTURE, LAYERS, ACTIONS, DYE, FINAL = (
    GZ[key] for key in ('SOURCE', 'PREFIX', 'INDEXED', 'NATIVE', 'IO', 'READER', 'FIXTURE', 'LAYERS',
                        'ACTIONS', 'DYE', 'FINAL'))
CATEGORIES = ('hair', 'cloth')


def routes(pristine, client):
    role, _, _ = COLOR['capture'](client)
    color_manifest = PILOT / 'classics-zhuge-liang-native-locomotion-v1/zhuge-locomotion-stock-v1/manifest.json'
    artworks = {item['nativePath']: item for item in IO['read'](color_manifest)['items']}
    contracts = []
    with ZipFile(SOURCE / 'QQTang-Local-v1.3.4.zip') as archive:
        renderer = GZ['registered_art'](archive.read(PREFIX + 'Client.exe'), client)
        members = {entry.casefold() for entry in archive.namelist()}
    for action, (action_code, _) in ACTIONS.items():
        for category in COLOR['PARTS']:
            normal = COLOR['resource'](action, category)
            dye = normal.removesuffix('.img') + '_m.img'
            if category not in CATEGORIES:
                if dye in pristine:
                    raise ValueError(f'Additional dye path discovered at {dye}')
                continue
            if dye not in pristine or (PREFIX + dye).casefold() in members or (client and (client / dye).exists()):
                raise ValueError(f'Registered dye plane is unavailable or shadowed at {dye}')
            _, kind = LAYERS[category]
            key = kind << 24 | 12001 << 8 | action_code
            donor = {name: artworks[normal][name] for name in ('file', 'sha256', 'nativePath')}
            contracts.append({'roleId': 20, 'identity': 'zhuge-liang', 'action': action, 'layer': category,
                              'nativePath': dye, 'normalPath': normal, 'iniSha256': role['sha256'],
                              'resourceKey': key, 'dyeKey': key | 0x80, 'normalArtwork': donor,
                              'normalManifest': IO['record'](color_manifest)})
    return renderer, contracts


def material(art, layer, direction, donor, slot):
    offset_x, offset_y = (new - old for new, old in zip(slot['frameOffset'], donor['frameOffset'], strict=True))
    values = []
    for index, (r, g, b, a) in enumerate(art.get_flattened_data()):
        x = (index % art.width + offset_x) / donor['width']
        y = (index // art.width + offset_y) / donor['height']
        luma = round(.2126 * r + .7152 * g + .0722 * b)
        embroidery = r >= 116 and r > g * 1.13 and b < g * .73 and g - b >= 20
        skin = r >= 140 and r - g >= 18 and 6 <= g - b <= 35 and r - b <= 110
        fan_side = x <= .36 if direction in (1, 2) else x >= .64
        feather = (layer == 'hair' or (fan_side and y < .70)) and min(r, g, b) >= 132 and r - b < 77
        red_sash = r >= 58 and r > g * 1.40 and r > b * 1.50 and g <= 112
        green_silk = g > r * 1.06 and g > b * 1.10
        neutral_fold = 24 < luma <= 228 and max(r, g, b) - min(r, g, b) <= 75
        fabric = luma >= 12 if layer == 'hair' else red_sash or green_silk or neutral_fold
        if a < 16 or embroidery or skin or feather or not fabric:
            values.append((0, 0, 0, 0))
        else:
            values.append((luma, luma, luma, a))
    plane = Image.new('RGBA', art.size)
    plane.putdata(values)
    return plane


def convert(original, color, route, check):
    fixed, repeat, framing = DYE['signature'](original)
    base, _, _ = DYE['signature'](color)
    slots, authors = fixed['frames'], base['frames']
    _, frame_count = ACTIONS[route['action']]
    shape = ([100, 100], 4, frame_count)
    if ((fixed['declaredCanvas'], fixed['directions'], len(slots)) != shape
            or (base['declaredCanvas'], base['directions'], len(authors)) != shape
            or any(a['empty'] or b['empty'] or a['pixelMode'] != 3 for a, b in zip(slots, authors, strict=True))):
        raise ValueError(f'The donor and native dye frame banks disagree at {route["nativePath"]}')
    decode = NATIVE['decode_native_frame']
    normal = [decode(color, x) for x in authors]
    matched = [material(GZ['at_coordinates'](art, donor, slot), route['layer'], index // (frame_count // 4), donor, slot)
               for index, (art, donor, slot) in enumerate(zip(normal, authors, slots, strict=True))]
    seen, masks, shades = set(), {}, {}
    for phase in dict.fromkeys(repeat):
        frames = [index for index, key in enumerate(repeat) if phase == key]
        candidate = matched[frames[0]].copy()
        native = decode(original, slots[frames[0]])
        alpha = candidate.getchannel('A')
        for index in frames[1:]:
            alpha = ImageChops.darker(alpha, matched[index].getchannel('A'))
        candidate.putalpha(alpha)
        target = round(GZ['area'](native) * 1.34)
        if route['layer'] == 'cloth' and GZ['area'](candidate) > target:
            # Keep the interior coverage and fade thinner edges first.
            matte = alpha.filter(ImageFilter.GaussianBlur(.65)).tobytes()
            values = bytearray(alpha.tobytes())
            keep = sorted(range(len(matte)), key=lambda index: (min(values[index], matte[index]), values[index]),
                          reverse=True)[:target]
            retained = set(keep)
            for index in range(len(values)):
                if index not in retained:
                    values[index] = min(28, values[index])
            candidate.putalpha(Image.frombytes('L', alpha.size, bytes(values)))
        masks[phase], shades[phase] = FINAL['distinguish'](candidate, seen)
    rebuilt, _, expected = NATIVE['replace_frames'](original, {i: masks[key] for i, key in enumerate(repeat)})
    _, aliases, rebuilt_framing = DYE['signature'](rebuilt)
    if (len(rebuilt), aliases, rebuilt_framing) != (len(original), repeat, framing):
        raise ValueError(f'Dye frame offsets, format or reused poses changed at {route["nativePath"]}')
    exports, preview = [], []
    folder = HERE / route['layer'] / route['action']
    for index, (slot, plane) in enumerate(expected):
        area = GZ['area'](plane)
        target = GZ['area'](decode(original, slot))
        leaks = ImageChops.subtract(GZ['bright_support'](plane), GZ['bright_support'](matched[index])).histogram()[255]
        delta = max((max(pixel[:3]) - min(pixel[:3]) for pixel in plane.get_flattened_data()
                     if pixel[3] >= 32), default=0)
        coverage = .14 if route['layer'] == 'cloth' else .45
        if leaks or delta > 8 or area < max(7, round(target * coverage)) or area > round(target * 1.58):
            raise ValueError(f'Unexpected coverage in {route["nativePath"]}[{index}]: {area}/{target}, off-material {leaks}')
        exports.append({'index': index, 'sourceDyeAlpha32': target, 'authoredDyeAlpha32': area,
                        'outsideAuthoredMaterialAlpha32': leaks, 'maximumChannelDelta': delta,
                        'nativeOffset': slot['frameOffset'], 'normalOffset': authors[index]['frameOffset'],
                        'shadeAdjustment': shades[repeat[index]],
                        **IO['png_write'](folder / f'frame-{index:02}.png', plane, check)})
        preview.append((slot, plane, authors[index], normal[index]))
    return rebuilt, fixed, exports, preview, repeat


def color_preview(panels, check):
    canvas = Image.new('RGBA', (976, 124 * len(panels)), '#283d37')
    draw = ImageDraw.Draw(canvas)
    for row, (route, frames) in enumerate(panels):
        y = row * 124
        draw.text((8, y + 5), f'{route["layer"]} / {route["action"]}', fill='#f1e2c5')
        region = (22, 18, 78, 66) if route['layer'] == 'hair' else (34, 58, 66, 80)
        for direction, (slot, plane, donor, base) in enumerate(frames[::len(frames) // 4]):
            for column in range(3):
                cell = Image.new('RGBA', (100, 100))
                if column != 1:
                    cell.alpha_composite(base, tuple(donor['frameOffset']))
                if column:
                    cell.alpha_composite(plane if column == 1 else GZ['sample_tint'](plane), tuple(slot['frameOffset']))
                x = (direction * 3 + column) * 80 + 5
                cut = cell.crop(region)
                width, height = 74, round(cut.height * 74 / cut.width)
                canvas.alpha_composite(cut.resize((width, height), Image.Resampling.NEAREST),
                                       (x, y + 22 + (74 - height) // 2))
                draw.text((x + 3, y + 101), ('Base', 'Dye plane', 'Tint sample')[column], fill='#c8d9b7')
    return IO['png_write'](HERE / 'native-contact.png', canvas, check)


def build(base, client, check):
    pristine = INDEXED(SOURCE)
    live = pristine if base == SOURCE else INDEXED(base)
    if not live[0].startswith(pristine[0]):
        raise ValueError('The chosen package lacks the exact original native prefix')
    renderer, subjects = routes(pristine[2], client)
    items, sources, panels, routed = [], [], [], []
    for route in subjects:
        path, donor = route['nativePath'], route['normalPath']
        row = live[2][path]
        original, compressed = READER.unpack_resource(pristine[0], pristine[2][path])
        color = DYE['checked'](route['normalArtwork']).read_bytes()
        old_donor, _ = READER.unpack_resource(pristine[0], pristine[2][donor])
        if color == old_donor or (live is not pristine and READER.unpack_resource(live[0], live[2][donor])[0] != color):
            raise ValueError(f'The exact authored base is required at {donor}')
        if READER.unpack_resource(live[0], row) != (original, compressed):
            raise ValueError(f'The original dye plane is already replaced at {path}')
        output, metadata, frames, examples, repeat = convert(original, color, route, check)
        common = {'nativePath': path, 'sourcePacked': True, 'sourceLoose': False, 'sourceSha256': IO['digest'](original)}
        folder = HERE / route['layer'] / route['action']
        items.append({**common, **IO['write'](folder / Path(path).name, output, check), 'frames': frames})
        sources.append({**common, 'metadata': metadata, 'sourcePackageEntry': row, 'sourceCompressedSha256': compressed})
        panels.append((route, examples))
        routed.append({**route, 'nativeAliases': repeat})
    positions = sum(len(item['frames']) for item in items)
    if len(items) != 4 or positions != 56:
        raise ValueError('The native Role20 dye registration no longer contains four banks and 56 cels')
    layout = 'zhuge-locomotion-dye-stock-v1' if base == SOURCE else 'zhuge-locomotion-dye-live-v1'
    directory = HERE / layout
    proof = {'schemaVersion': 1, 'sourceArchiveSha256': READER.ARCHIVE_SHA256, 'items': sources,
             'sourcePackage': {'sha256': IO['digest'](live[0])}, 'sourceIndex': {'sha256': IO['digest'](live[1])}}
    evidence = IO['json_write'](HERE / 'routing-evidence.json', {
        'schemaVersion': 1, 'nativeRenderer': renderer, 'items': routed,
        'nativeRuntimeVerified': False, 'userVisualAccepted': False}, check)
    preview = color_preview(panels, check)
    manifest = directory / 'manifest.json'
    IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': __doc__, 'items': items, 'routing': evidence,
                               'preview': preview, 'nativeRuntimeVerified': False, 'userVisualAccepted': False,
                               'sourceContract': IO['json_write'](directory / 'source-contract.json', proof, check)},
                     check)
    return manifest, proof


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-data', type=Path, default=SOURCE)
    parser.add_argument('--client-root', type=Path)
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    base = args.base_data.resolve(strict=True)
    manifest, proof = build(base, args.client_root, args.check)
    if args.fixture:
        FIXTURE['fixture'](base, manifest, proof, args.check)
    print('4 Role20 native dye planes, 56 painted cels')


if __name__ == '__main__':
    main()
