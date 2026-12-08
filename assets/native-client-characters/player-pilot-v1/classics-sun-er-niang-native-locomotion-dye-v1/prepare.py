"""Build Sun Er Niang's native head wrap, hair and robe dye planes."""

import argparse
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageDraw


HERE = Path(__file__).resolve().parent
PILOT = HERE.parent
COLOR_HOME = PILOT / 'classics-sun-er-niang-native-locomotion-v1'
COLOR = runpy.run_path(str(COLOR_HOME / 'prepare.py'))
GZ = runpy.run_path(str(PILOT / 'classics-guan-zhao-locomotion-dye-v1/prepare.py'))
SOURCE, PREFIX, INDEXED, NATIVE, IO, READER, FIXTURE, LAYERS, ACTIONS, DYE, FINAL = (
    GZ[name] for name in ('SOURCE', 'PREFIX', 'INDEXED', 'NATIVE', 'IO', 'READER', 'FIXTURE', 'LAYERS',
                         'ACTIONS', 'DYE', 'FINAL'))
MOTION = COLOR['SUN_ER_NIANG']
MATERIALS = ('hair', 'cap', 'cloth')


def routes(stock, client):
    evidence = COLOR['registration'](MOTION, client)
    manifest = COLOR_HOME / 'sun-er-niang-stock-v1/manifest.json'
    donors = {item['nativePath']: item for item in IO['read'](manifest)['items']}
    result = []
    with ZipFile(SOURCE / 'QQTang-Local-v1.3.4.zip') as archive:
        renderer = GZ['registered_art'](archive.read(PREFIX + 'Client.exe'), client)
        members = {name.casefold() for name in archive.namelist()}
    for action, (code, _) in ACTIONS.items():
        for part in MOTION.private:
            normal = MOTION.native_path(action, part)
            native = normal.removesuffix('.img') + '_m.img'
            if part not in MATERIALS:
                if native in stock:
                    raise ValueError(f'Additional material registration at {native}')
                continue
            if ((PREFIX + native).casefold() in members or (client and (client / native).exists())
                    or native not in stock or evidence['partRegistry'][part] != '11401'):
                raise ValueError(f'Native Sun Er Niang route changed at {native}')
            _, category = LAYERS[part]
            key = (category << 24) | (11401 << 8) | code
            result.append({'roleId': 14, 'identity': 'sun-er-niang', 'action': action, 'part': part,
                           'nativePath': native, 'normalPath': normal, 'resourceKey': key, 'dyeKey': key | 0x80,
                           'roleIniSha256': MOTION.role_hash, 'normalManifest': IO['record'](manifest),
                           'normalArtwork': {name: donors[normal][name] for name in ('file', 'sha256', 'nativePath')}})
    return renderer, result


def selected(art, part):
    values = []
    for r, g, b, a in art.get_flattened_data():
        hair = 30 <= r <= 112 and r >= g - 2 and r - g <= 36 and abs(g - b) < 22
        wrap = r >= 90 and r - g >= 34 and g - b < (r - g) * .48
        silk = g >= 51 and g - r >= 9 and g - b >= 4
        use = {'hair': hair and not wrap, 'cap': wrap, 'cloth': silk}[part]
        opacity = round(a * .89) if part == 'cloth' else a
        if not use or opacity < 32:
            values.append((0, 0, 0, 0))
        else:
            luma = round(.2126 * r + .7152 * g + .0722 * b)
            values.append((luma, luma, luma, opacity))
    image = Image.new('RGBA', art.size)
    image.putdata(values)
    return image


def convert(raw, normal, route, check):
    fixed, aliases, framing = DYE['signature'](raw)
    art, _, _ = DYE['signature'](normal)
    slots, bases = fixed['frames'], art['frames']
    _, count = ACTIONS[route['action']]
    shape = ([100, 100], 4, count)
    if ((fixed['declaredCanvas'], fixed['directions'], len(slots)) != shape
            or (art['declaredCanvas'], art['directions'], len(bases)) != shape
            or any(x['empty'] or y['empty'] or x['pixelMode'] != 3 for x, y in zip(slots, bases, strict=True))):
        raise ValueError(f'Color and native dye frames disagree at {route["nativePath"]}')
    original = [NATIVE['decode_native_frame'](normal, slot) for slot in bases]
    supports = [selected(GZ['at_coordinates'](im, base, slot), route['part'])
                for im, base, slot in zip(original, bases, slots, strict=True)]
    planes, shade, seen = {}, {}, set()
    for alias in dict.fromkeys(aliases):
        members = [i for i, key in enumerate(aliases) if key == alias]
        candidate = supports[members[0]].copy()
        alpha = candidate.getchannel('A')
        for i in members[1:]:
            alpha = ImageChops.darker(alpha, supports[i].getchannel('A'))
        candidate.putalpha(alpha)
        if GZ['area'](candidate) < 4:
            raise ValueError(f'Insufficient common material at {route["nativePath"]}/{members}')
        planes[alias], shade[alias] = FINAL['distinguish'](candidate, seen)
    data, _, decoded = NATIVE['replace_frames'](raw, {i: planes[key] for i, key in enumerate(aliases)})
    _, after, new_frame = DYE['signature'](data)
    if (len(data), after, new_frame) != (len(raw), aliases, framing):
        raise ValueError(f'Dye registration windows or frame reuse changed at {route["nativePath"]}')
    folder = HERE / route['part'] / route['action']
    receipts, samples = [], []
    for i, (slot, plane) in enumerate(decoded):
        visible = GZ['bright_support'](plane)
        outside = ImageChops.subtract(visible, GZ['bright_support'](supports[i])).histogram()[255]
        count = visible.histogram()[255]
        max_delta = max((max(pixel[:3]) - min(pixel[:3]) for pixel in plane.get_flattened_data()
                         if pixel[3] >= 32), default=0)
        if outside or count < 4 or max_delta > 8:
            raise ValueError(f'Dye coverage differs at {route["nativePath"]}/{i}: {count} visible, {outside} outside')
        receipts.append({'index': i, 'nativeOffset': slot['frameOffset'], 'normalOffset': bases[i]['frameOffset'],
                         'authoredDyeAlpha32': count, 'outsidePaintedMaterialAlpha32': outside,
                         'maximumChannelDelta': max_delta, 'nativeAlias': aliases[i], 'luminanceDisambiguation': shade[aliases[i]],
                         **IO['png_write'](folder / f'frame-{i:02}.png', plane, check)})
        samples.append((slot, plane, bases[i], original[i]))
    return data, fixed, receipts, samples, aliases


def preview(rows, check):
    panel = Image.new('RGBA', (948, 111 * len(rows)), '#293d34')
    label = ImageDraw.Draw(panel)
    regions = {'hair': (23, 19, 77, 68), 'cap': (19, 18, 81, 59), 'cloth': (34, 58, 67, 77)}
    for row, (route, samples) in enumerate(rows):
        y = row * 111
        label.text((7, y + 4), f'{route["part"]} / {route["action"]}', fill='#f1dfbd')
        for facing, (slot, dye, base, art) in enumerate(samples[::len(samples) // 4]):
            for column in range(3):
                tile = Image.new('RGBA', (100, 100))
                if column != 1:
                    tile.alpha_composite(art, tuple(base['frameOffset']))
                if column:
                    tile.alpha_composite(dye if column == 1 else GZ['sample_tint'](dye), tuple(slot['frameOffset']))
                cut = tile.crop(regions[route['part']])
                height = round(70 * cut.height / cut.width)
                x = (facing * 3 + column) * 78 + 4
                panel.alpha_composite(cut.resize((70, height), Image.Resampling.NEAREST), (x, y + 21 + (64 - height) // 2))
                label.text((x + 2, y + 90), (COLOR['DIRECTIONS'][facing], 'Dye plane', 'Tint sample')[column], fill='#c3d3b2')
    return IO['png_write'](HERE / 'native-contact.png', panel, check)


def build(base, client, check):
    fixed = INDEXED(SOURCE)
    active = fixed if base == SOURCE else INDEXED(base)
    if not active[0].startswith(fixed[0]):
        raise ValueError('The target package no longer contains the exact pinned prefix')
    renderer, selected_routes = routes(fixed[2], client)
    manifest_items, sources, review, registry = [], [], [], []
    for route in selected_routes:
        native, normal = route['nativePath'], route['normalPath']
        part, action = route['part'], route['action']
        row = active[2][native]
        raw, stream = READER.unpack_resource(fixed[0], fixed[2][native])
        donor = DYE['checked'](route['normalArtwork']).read_bytes()
        if donor == READER.unpack_resource(fixed[0], fixed[2][normal])[0]:
            raise ValueError(f'The ordinary donor is stock at {normal}')
        if active is not fixed and READER.unpack_resource(active[0], active[2][normal])[0] != donor:
            raise ValueError(f'The installed color donor differs at {normal}')
        if READER.unpack_resource(active[0], row) != (raw, stream):
            raise ValueError(f'Dye layer has changed at {native}')
        result, meta, export, media, aliases = convert(raw, donor, route, check)
        context = {'nativePath': native, 'sourcePacked': True, 'sourceLoose': False, 'sourceSha256': IO['digest'](raw)}
        path = HERE / part / action / Path(native).name
        manifest_items.append({**context, **IO['write'](path, result, check), 'frames': export})
        sources.append({**context, 'sourcePackageEntry': row, 'sourceCompressedSha256': stream, 'metadata': meta})
        review.append((route, media))
        registry.append({**route, 'nativeAliases': aliases})
    if len(manifest_items) != 6 or sum(len(item['frames']) for item in manifest_items) != 84:
        raise ValueError('Role14 must expose six native dye resources and 84 frame positions')
    directory = HERE / ('sun-er-niang-locomotion-dye-stock-v1' if base == SOURCE else 'sun-er-niang-locomotion-dye-live-v1')
    source = {'schemaVersion': 1, 'sourceArchiveSha256': READER.ARCHIVE_SHA256, 'items': sources,
              'sourcePackage': {'sha256': IO['digest'](active[0])}, 'sourceIndex': {'sha256': IO['digest'](active[1])}}
    record = IO['json_write'](HERE / 'routing-evidence.json', {
        'schemaVersion': 1, 'nativeRenderer': renderer, 'items': registry,
        'nativeRuntimeVerified': False, 'userVisualAccepted': False}, check)
    manifest = directory / 'manifest.json'
    IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': __doc__, 'items': manifest_items, 'routing': record,
                               'sourceContract': IO['json_write'](directory / 'source-contract.json', source, check),
                               'preview': preview(review, check), 'nativeRuntimeVerified': False, 'userVisualAccepted': False}, check)
    return manifest, source


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-data', type=Path, default=SOURCE)
    parser.add_argument('--client-root', type=Path)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    args = parser.parse_args()
    base = args.base_data.resolve(strict=True)
    manifest, source = build(base, args.client_root, args.check)
    if args.fixture:
        FIXTURE['fixture'](base, manifest, source, args.check)
    print('6 Sun Er Niang native dye planes, 84 covered cels')


if __name__ == '__main__':
    main()
