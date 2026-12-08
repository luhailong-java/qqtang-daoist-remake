"""Compile the separate dye planes from Sha Seng's native directional paintings."""

import argparse
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageDraw


HERE = Path(__file__).resolve().parent
PILOT = HERE.parent
COLOR_HOME = PILOT / 'classics-sha-seng-native-locomotion-v1'
COLOR = runpy.run_path(str(COLOR_HOME / 'prepare.py'))
GZ = runpy.run_path(str(PILOT / 'classics-guan-zhao-locomotion-dye-v1/prepare.py'))
SOURCE, PREFIX, INDEXED, NATIVE, IO, READER, FIXTURE, LAYERS, ACTIONS, DYE, FINAL = (
    GZ[key] for key in ('SOURCE', 'PREFIX', 'INDEXED', 'NATIVE', 'IO', 'READER', 'FIXTURE', 'LAYERS',
                        'ACTIONS', 'DYE', 'FINAL'))
PAINT = COLOR['PAINT']
PINS = ('hair', 'cloth')
TRANSPARENT_CLOTH = {'stand': (0, 2), 'walk': (0, 3, 12, 15)}


def routes(stock, client):
    _, role = COLOR['capture'](client)
    manifest = COLOR_HOME / 'sha-seng-locomotion-stock-v1/manifest.json'
    donors = {item['nativePath']: item for item in IO['read'](manifest)['items']}
    items = []
    with ZipFile(SOURCE / 'QQTang-Local-v1.3.4.zip') as archive:
        renderer = GZ['registered_art'](archive.read(PREFIX + 'Client.exe'), client)
        loose = {name.casefold() for name in archive.namelist()}
    for action, (code, _) in ACTIONS.items():
        for part in COLOR['PRIVATE']:
            normal = COLOR['resource'](action, part)
            path = normal.removesuffix('.img') + '_m.img'
            if part not in PINS:
                if path in stock:
                    raise ValueError(f'Newly exposed dye route at {path}')
                continue
            if (role['partIds'][part] != '12101' or path not in stock
                    or (PREFIX + path).casefold() in loose or (client and (client / path).is_file())):
                raise ValueError(f'Sha Seng dye lane is shadowed or changed at {path}')
            _, layer = LAYERS[part]
            key = (layer << 24) | (12101 << 8) | code
            items.append({'roleId': 21, 'identity': 'sha-seng', 'action': action, 'part': part,
                          'nativePath': path, 'normalPath': normal, 'resourceKey': key, 'dyeKey': key | 0x80,
                          'roleIniSha256': role['registrySha256'][COLOR['ROLE']],
                          'normalManifest': IO['record'](manifest),
                          'normalArtwork': {k: donors[normal][k] for k in ('file', 'sha256', 'nativePath')}})
    return renderer, items


def protected(part, base, stand, direction, phase, shared_foot):
    x, y = (a - b for a, b in zip(base['frameOffset'], stand['frameOffset'], strict=True))
    side = direction in ('right', 'left')
    back = direction == 'up'
    if part == 'hair':
        pen = PAINT['Canvas'](phase, direction, (x, y + PAINT['STEP'][phase] * .28))
        PAINT['circlet'](pen, side, back)
        return {'circlet': pen.at_window(base)}
    pen = PAINT['Canvas'](phase, direction, (x, y))
    staff_x = (59.1 - 2.6) if side else (63.0 - 3.6) if back else (36.9 + 3.25)
    staff_y = (63.45 if side else 65.15) + .2
    PAINT['staff'](pen, staff_x, staff_y, PAINT['STEP'][phase] * .28)
    shoe, shoe_slot = shared_foot
    return {'staff': pen.at_window(base), 'shoe': COLOR['boot_ink'](base, shoe, shoe_slot, phase)}


def material(art, part, reserved):
    gates = [value.getchannel('A').tobytes() for value in reserved.values()]
    result = []
    for i, (r, g, b, a) in enumerate(art.get_flattened_data()):
        hair = 31 <= r <= 120 and r >= g >= b and r - g <= 37 and g - b <= 22
        blue = b >= 45 and b - r >= 10 and g - r >= 7 and b >= g - 3
        selected = hair if part == 'hair' else blue
        opacity = a if part == 'hair' else round(a * .84)
        if opacity < 32 or not selected or any(mask[i] >= 12 for mask in gates):
            result.append((0, 0, 0, 0))
        else:
            luma = round(.2126 * r + .7152 * g + .0722 * b)
            result.append((luma, luma, luma, opacity))
    dye = Image.new('RGBA', art.size)
    dye.putdata(result)
    return dye


def convert(raw, color, standing, foot, route, check):
    source, aliases, framing = DYE['signature'](raw)
    authored, base_aliases, _ = DYE['signature'](color)
    slots, bases = source['frames'], authored['frames']
    _, count = ACTIONS[route['action']]
    shape = ([100, 100], 4, count)
    if ((source['declaredCanvas'], source['directions'], len(slots)) != shape
            or (authored['declaredCanvas'], authored['directions'], len(bases)) != shape
            or any(a['empty'] or b['empty'] or a['pixelMode'] != 3 for a, b in zip(slots, bases, strict=True))):
        raise ValueError(f'Sha Seng dye geometry differs at {route["nativePath"]}')
    clips, accepted, mask_proofs = [], [], []
    span = count // 4
    for i, (slot, base) in enumerate(zip(slots, bases, strict=True)):
        anchor = base_aliases[i]
        direction, phase = divmod(anchor, span)
        original = NATIVE['decode_native_frame'](color, base)
        shapes = protected(route['part'], bases[anchor], standing[direction], COLOR['DIRECTIONS'][direction],
                           phase, foot[anchor])
        reserved = {part: GZ['at_coordinates'](image, base, slot) for part, image in shapes.items()}
        matched = GZ['at_coordinates'](original, base, slot)
        accepted.append(material(matched, route['part'], reserved))
        clips.append(original)
        mask_proofs.append(reserved)
    output, tones, earlier = {}, {}, set()
    transparent = TRANSPARENT_CLOTH[route['action']] if route['part'] == 'cloth' else ()
    for alias in dict.fromkeys(aliases):
        group = [i for i, key in enumerate(aliases) if key == alias]
        art = accepted[group[0]].copy()
        alpha = art.getchannel('A')
        for i in group[1:]:
            alpha = ImageChops.darker(alpha, accepted[i].getchannel('A'))
        art.putalpha(alpha)
        if all(i in transparent for i in group):
            if alpha.getbbox() is not None:
                raise ValueError(f'A registered transparent slot now contains material at {route["nativePath"]}/{group}')
            # Preserve distinct packed alias groups without producing a visible pixel or an empty frame record.
            for value in (16, 32, 48, 64):
                empty_plane = Image.new('RGBA', art.size, (value, value, value, 0))
                stamp = IO['digest'](NATIVE['encode_pixels'](empty_plane, 3))
                if stamp not in earlier:
                    earlier.add(stamp)
                    output[alias], tones[alias] = empty_plane, 0
                    break
            if alias not in output:
                raise ValueError('No distinct transparent native phase remains')
            continue
        if any(i in transparent for i in group) or GZ['area'](art) < 4:
            raise ValueError(f'Unexpected material overlap at {route["nativePath"]}/{group}')
        output[alias], tones[alias] = FINAL['distinguish'](art, earlier)
    result, _, decoded = NATIVE['replace_frames'](raw, {i: output[alias] for i, alias in enumerate(aliases)})
    _, new_aliases, new_framing = DYE['signature'](result)
    current, _ = NATIVE['inspect_native'](result, metadata_only=True)
    if ((len(result), new_aliases, new_framing) != (len(raw), aliases, framing)
            or any(a['empty'] != b['empty'] for a, b in zip(slots, current['frames'], strict=True))):
        raise ValueError(f'Native dye frame positions or aliases changed at {route["nativePath"]}')
    receipts, samples = [], []
    folder = HERE / route['part'] / route['action']
    for i, (slot, dye) in enumerate(decoded):
        bright = GZ['bright_support'](dye)
        area = GZ['area'](dye)
        outside = ImageChops.subtract(bright, GZ['bright_support'](accepted[i])).histogram()[255]
        over = {part: ImageChops.multiply(bright, GZ['bright_support'](mask)).histogram()[255]
                for part, mask in mask_proofs[i].items()}
        delta = max((max(pixel[:3]) - min(pixel[:3]) for pixel in dye.get_flattened_data()
                     if pixel[3] >= 32), default=0)
        wrong_alpha = (dye.getchannel('A').getbbox() is not None) if i in transparent else (area < 4)
        if wrong_alpha or outside or any(over.values()) or delta > 8:
            raise ValueError(f'Sha Seng dye qualification failed for {route["nativePath"]}[{i}]: '
                             f'area {area}, outside {outside}, protected {over}')
        receipts.append({'index': i, 'nativeOffset': slot['frameOffset'], 'normalOffset': bases[i]['frameOffset'],
                         'authoredDyeAlpha32': area, 'fullyTransparentForMissingMaterial': i in transparent,
                         'nativeEmptyFlagPreserved': current['frames'][i]['empty'] == slots[i]['empty'],
                         'outsidePaintedMaterialAlpha32': outside, 'protectedOverlapsAlpha32': over,
                         'maximumChannelDelta': delta, 'alias': aliases[i], 'luminanceDisambiguation': tones[aliases[i]],
                         **IO['png_write'](folder / f'frame-{i:02}.png', dye, check)})
        samples.append((slot, dye, bases[i], clips[i]))
    return result, source, receipts, samples, aliases


def preview(rows, check):
    panel = Image.new('RGBA', (948, 110 * len(rows)), '#293e35')
    label = ImageDraw.Draw(panel)
    for row, (route, frames) in enumerate(rows):
        y = row * 110
        label.text((7, y + 3), f'{route["part"]} / {route["action"]}', fill='#efdfbd')
        region = (24, 22, 76, 70) if route['part'] == 'hair' else (34, 61, 66, 83)
        for d, (slot, dye, donor, original) in enumerate(frames[::len(frames) // 4]):
            for c in range(3):
                canvas = Image.new('RGBA', (100, 100))
                if c != 1:
                    canvas.alpha_composite(original, tuple(donor['frameOffset']))
                if c:
                    canvas.alpha_composite(dye if c == 1 else GZ['sample_tint'](dye), tuple(slot['frameOffset']))
                art = canvas.crop(region)
                height = round(70 * art.height / art.width)
                x = (d * 3 + c) * 78 + 4
                panel.alpha_composite(art.resize((70, height), Image.Resampling.NEAREST),
                                      (x, y + 20 + (65 - height) // 2))
                label.text((x + 1, y + 89), (COLOR['DIRECTIONS'][d], 'Dye plane', 'Tint sample')[c], fill='#bcccac')
    return IO['png_write'](HERE / 'native-contact.png', panel, check)


def build(base, client, check):
    stock = INDEXED(SOURCE)
    active = stock if base == SOURCE else INDEXED(base)
    if not active[0].startswith(stock[0]):
        raise ValueError('The selected package lacks the fixed source prefix')
    renderer, subjects = routes(stock[2], client)
    rows, sources, totals, records, standing = [], [], [], [], {}
    foot = {}
    for action in ACTIONS:
        name = COLOR['resource'](action, 'foot')
        raw, _ = READER.unpack_resource(stock[0], stock[2][name])
        meta, _ = NATIVE['inspect_native'](raw, metadata_only=True)
        foot[action] = [(NATIVE['decode_native_frame'](raw, slot), slot) for slot in meta['frames']]
    for route in subjects:
        native, color = route['nativePath'], route['normalPath']
        action, part = route['action'], route['part']
        entry = active[2][native]
        raw, stream = READER.unpack_resource(stock[0], stock[2][native])
        donor = DYE['checked'](route['normalArtwork']).read_bytes()
        if action == 'stand':
            standing[part] = DYE['signature'](donor)[0]['frames']
        if donor == READER.unpack_resource(stock[0], stock[2][color])[0]:
            raise ValueError(f'The nominated donor still matches stock at {color}')
        if active is not stock and donor != READER.unpack_resource(active[0], active[2][color])[0]:
            raise ValueError(f'The installed color painting differs at {color}')
        if READER.unpack_resource(active[0], entry) != (raw, stream):
            raise ValueError(f'The native dye source changed before installation at {native}')
        result, meta, frames, samples, reuse = convert(raw, donor, standing[part], foot[action], route, check)
        common = {'nativePath': native, 'sourcePacked': True, 'sourceLoose': False, 'sourceSha256': IO['digest'](raw)}
        rows.append({**common, **IO['write'](HERE / part / action / Path(native).name, result, check), 'frames': frames})
        sources.append({**common, 'sourcePackageEntry': entry, 'metadata': meta, 'sourceCompressedSha256': stream})
        records.append({**route, 'nativeAliases': reuse, 'fullyTransparentPositions': [
            frame['index'] for frame in frames if frame['fullyTransparentForMissingMaterial']]})
        totals.append((route, samples))
    if len(rows) != 4 or sum(len(item['frames']) for item in rows) != 56:
        raise ValueError('Sha Seng dye registration must contain four populated resources and 56 frames')
    directory = HERE / ('sha-seng-locomotion-dye-stock-v1' if base == SOURCE else 'sha-seng-locomotion-dye-live-v1')
    contract = {'schemaVersion': 1, 'sourceArchiveSha256': READER.ARCHIVE_SHA256, 'items': sources,
                'sourcePackage': {'sha256': IO['digest'](active[0])}, 'sourceIndex': {'sha256': IO['digest'](active[1])}}
    routing = IO['json_write'](HERE / 'routing-evidence.json', {'schemaVersion': 1, 'nativeRenderer': renderer,
        'items': records, 'nativeRuntimeVerified': False, 'userVisualAccepted': False}, check)
    manifest = directory / 'manifest.json'
    IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': __doc__, 'items': rows, 'routing': routing,
                               'sourceContract': IO['json_write'](directory / 'source-contract.json', contract, check),
                               'preview': preview(totals, check), 'nativeRuntimeVerified': False,
                               'userVisualAccepted': False}, check)
    return manifest, contract


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-data', type=Path, default=SOURCE)
    parser.add_argument('--client-root', type=Path)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    args = parser.parse_args()
    base = args.base_data.resolve(strict=True)
    manifest, contract = build(base, args.client_root, args.check)
    if args.fixture:
        FIXTURE['fixture'](base, manifest, contract, args.check)
    print('4 Sha Seng native material layers, 56 occupied positions')


if __name__ == '__main__':
    main()
