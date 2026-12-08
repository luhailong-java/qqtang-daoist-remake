"""Build Wu Song's private Role7 layers for native standing and walking."""

import argparse
from io import BytesIO
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageFilter, ImageOps


HERE = Path(__file__).resolve().parent
XIAO = runpy.run_path(str(HERE.parent / 'classics-xiao-qiao-native-locomotion-v1/prepare.py'))
DIAO = runpy.run_path(str(HERE.parent / 'classics-diao-chan-native-locomotion-v1/prepare.py'))
PAINT = runpy.run_path(str(HERE / 'paint.py'))
IO, FIT, NATIVE, READER, GUAN, WALK = (XIAO[key] for key in ('IO', 'FIT', 'NATIVE', 'READER', 'GUAN', 'WALK'))
ROOT, ORIGINAL, PRISTINE, PREFIX = (XIAO[key] for key in ('ROOT', 'ORIGINAL', 'PRISTINE', 'PREFIX'))
ACTIONS, DIRECTIONS, PARTS, SHARED = (XIAO[key] for key in ('ACTIONS', 'DIRECTIONS', 'PARTS', 'SHARED'))
ROLE_PATH = 'object/player/Player7.ini'
ROLE_SHA = 'cffcc302c2a4fd4ad2880241bdf25ed0fdb158a0951a7dbdf54c8c823a691092'
LAYERS = dict.fromkeys(PARTS, '10701') | SHARED
MASTER = ROOT / 'assets/characters/classics-masters-v1/wu-song/master.json'
PATHS = {(action, part): f'object/{part}/{part}10701_{action}.img' for action in ACTIONS for part in PARTS}


def capture(client):
    assigned, = [row for row in IO['read'](GUAN['PLAN'])['roster'] if row['sourceRoleId'] == 7]
    if assigned['slug'] != 'wu-song' or not assigned['newDirectionProductionAuthorized']:
        raise ValueError('Role7 no longer designates Wu Song in the original art roster')
    with ZipFile(PRISTINE) as archive:
        names = {name.casefold() for name in archive.namelist()}
        profiles = [name for name in archive.namelist() if GUAN['INI_RE'].fullmatch(name)]
        role_member = PREFIX + ROLE_PATH
        raw = archive.read(role_member)
        config = GUAN['ini'](raw)
        if (len(profiles) != 109 or IO['digest'](raw) != ROLE_SHA
                or any(dict(config[action]) != LAYERS for action in ACTIONS)):
            raise ValueError('Role7 defaults differ from the fixed source')
        for member in profiles:
            if member == role_member:
                continue
            other = GUAN['ini'](archive.read(member))
            if any(other.get(action, part, fallback='0') == '10701' for action in ACTIONS for part in PARTS):
                raise ValueError(f'Unexpected second consumer of Wu Song art: {member}')
        for path in (str(Path(ROLE_PATH).with_suffix('.cfg').as_posix()), *PATHS.values()):
            if (PREFIX + path).casefold() in names or client and (client / path).exists():
                raise ValueError(f'A loose file shadows the fixed source at {path}')
        pinned = {p: archive.read(PREFIX + p) for p in
                  (ROLE_PATH, 'object/player/player_z.ini', 'object/player/player_z.cfg', 'Client.exe')}
        if client and any((client / path).read_bytes() != content for path, content in pinned.items()):
            raise ValueError('Installed Role7, layer order or client binary differs from the fixed archive')
    order = GUAN['ini'](pinned['object/player/player_z.ini'])
    depths = {action: [{part: order.getint(action, f'{part}_z_{direction}') for part in LAYERS}
                       for direction in DIRECTIONS] for action in ACTIONS}
    assets = IO['read'](MASTER)
    canvas = assets['packagedMaster']
    proof, = [{k: row[k] for k in ('file', 'sha256')} for row in assets['diagnostics'] if row['size'] == 128]
    for record in (canvas, proof):
        if IO['record'](ROOT / record['file']) != record:
            raise ValueError('Original project Wu Song master or palette proof changed')
    palette = PAINT['master_palette'](IO['load_image'](ROOT / proof['file']))
    return {'roleId': 7, 'profileCount': len(profiles), 'roleMap': LAYERS, 'plannedRole': IO['record'](GUAN['PLAN']),
            'registeredFiles': {path: IO['digest'](data) for path, data in pinned.items()},
            'master': canvas, 'paletteProof': proof, 'masterReceipt': IO['record'](MASTER),
            'colorCoordinates': PAINT['SWATCHES'], 'drawings': IO['record'](HERE / 'paint.py'),
            'depths': depths, 'style': 'Water Margin Wu Song, as designed in the project master'}, palette


def align_art(part, direction, phase, palette, frame, baseline, backing):
    own = PAINT['draw'](part, direction, phase, palette)
    own = own.crop(own.getchannel('A').getbbox())
    left, top, right, bottom = frame['alpha']['8']['bounds']
    art = Image.new('RGBA', tuple(frame['size']))
    scaled = own.convert('RGBa').resize((right - left, bottom - top), Image.Resampling.LANCZOS).convert('RGBA')
    art.paste(scaled, (left, top))
    if part in ('face', 'leg'):
        art = blend_seam_coverage(art, backing, frame, part)
    registered = WALK['budget_alpha'](art, baseline)
    return XIAO['polish_edge'](registered, art, fade=part in ('hair', 'cap', 'cloth'))


def blend_seam_coverage(own, backing, frame, part):
    """Rank the painted edge around the existing shared attachment geometry."""
    target = Image.new('L', own.size)
    image, offset = backing
    target.paste(image.getchannel('A'), tuple(a - b for a, b in zip(offset, frame['offset'], strict=True)))
    alpha = own.getchannel('A')
    spread, strength = (7, .92) if part == 'leg' else (5, .63)
    feather = ImageChops.subtract(alpha.filter(ImageFilter.MaxFilter(spread)), alpha)
    weight = ImageChops.multiply(target, feather).point(lambda value: round(value * strength))
    pixels = list(own.get_flattened_data())
    donor = [index for index, pixel in enumerate(pixels) if pixel[3] >= 48]
    width = own.width
    for index, gain in enumerate(weight.tobytes()):
        if not gain:
            continue
        red, green, blue, opacity = pixels[index]
        if opacity < 24:
            x, y = index % width, index // width
            edge = min(donor, key=lambda point: (point % width - x) ** 2 + (point // width - y) ** 2)
            red, green, blue = pixels[edge][:3]
        pixels[index] = (red, green, blue, min(255, opacity + gain))
    own.putdata(pixels)
    return own


def render(action, part, raw, frames, palette, shared):
    metadata, _ = NATIVE['inspect_native'](raw, metadata_only=True)
    envelope = (metadata['version'], metadata['declaredCanvas'], metadata['directions'], metadata['frameCount'],
                metadata['trailingByteLength'], metadata['strictDeclaredStructureAccepted'])
    if envelope != (65536, [100, 100], 4, ACTIONS[action], 0, True):
        raise ValueError(f'Unexpected original frame envelope: {action}/{part}')
    slots = metadata['frames']
    if any(slot['empty'] or slot['pixelMode'] != 3 for slot in slots):
        raise ValueError(f'Unexpected native pixel mode: {action}/{part}')
    baseline = [NATIVE['decode_native_frame'](raw, slot) for slot in slots]
    aliases = GUAN['alias_groups'](slots)
    span = ACTIONS[action] // 4
    mirrors = {index + 2 * span: index for index in range(span)
               if baseline[index].size == baseline[index + 2 * span].size
               and ImageOps.mirror(baseline[index]).tobytes() == baseline[index + 2 * span].tobytes()}
    pieces, signatures, shades = {}, set(), {}
    for index in sorted(set(aliases)):
        facing, phase = divmod(index, span)
        direction = DIRECTIONS[facing]
        frame = frames['frames'][index]
        if index in mirrors:
            other = aliases[mirrors[index]]
            picture = ImageOps.mirror(pieces[other])
            key = (picture.size, IO['digest'](NATIVE['encode_pixels'](picture, 3)))
            if key in signatures:
                raise ValueError(f'Mirrored cel merged unexpectedly: {action}/{part}/{index}')
            signatures.add(key)
            pieces[index], shades[index] = picture, shades[other]
            continue
        backing = shared.get((action, {'face': 'head', 'leg': 'foot'}.get(part), index))
        picture = align_art(part, direction, phase, palette, frame, baseline[index], backing)
        pieces[index], shades[index] = XIAO['separate_aliases'](picture, signatures, part, direction, phase, frame)
    binary, decoded = IO['encode'](frames, {index: pieces[alias] for index, alias in enumerate(aliases)})
    output, _ = NATIVE['inspect_native'](binary, metadata_only=True)
    if (GUAN['alias_groups'](output['frames']) != aliases
            or any(before['encodedPixelSha256'] == after['encodedPixelSha256']
                   for before, after in zip(slots, output['frames'], strict=True))
            or any(ImageOps.mirror(decoded[right]).tobytes() != decoded[left].tobytes()
                   for left, right in mirrors.items())):
        raise ValueError(f'Original pixels, native duplicate phases or side mirrors changed: {action}/{part}')
    verified = []
    for index, picture in enumerate(decoded):
        alpha = GUAN['registered_alpha'](PATHS[action, part], index, frames['frames'][index], picture)
        verified.append({'index': index, 'offset': slots[index]['frameOffset'], 'occupiedAlpha': alpha,
                         'sourceAlias': aliases[index], 'paintShade': shades[aliases[index]]})
    return binary, metadata, baseline, decoded, verified, mirrors


def playback(clips, depths, check):
    result = {}
    output = HERE / 'review'
    plain_order = {action: [sorted(LAYERS, key=depth.get) for depth in depths[action]] for action in ACTIONS}
    result['contact'] = DIAO['contact'](clips, plain_order, output / 'native-contact.png', check)
    for facing, direction in enumerate(DIRECTIONS):
        frames = []
        for index in range(facing * 6, facing * 6 + 6):
            tile = Image.new('RGBA', (100, 100))
            for part in plain_order['walk'][facing]:
                if part not in PARTS:
                    continue
                slot, picture = clips['walk', part][index]
                tile.alpha_composite(picture, tuple(slot['frameOffset']))
            frames.append(tile.crop((19, 18, 82, 87)).resize((126, 138), Image.Resampling.NEAREST))
        data = BytesIO()
        frames[0].save(data, 'PNG', save_all=True, append_images=frames[1:], duration=90, loop=0, disposal=0, blend=0)
        result[direction] = IO['write'](output / f'{direction}.apng', data.getvalue(), check)
    return result


def build(base, client, check):
    evidence, palette = capture(client)
    geometry = IO['capture'](PATHS.values())['resources']
    package, index, rows = FIT['package'](base)
    fixed_package, fixed_index, fixed_rows = FIT['package'](ORIGINAL)
    current, fixed = GUAN['record_index'](rows), GUAN['record_index'](fixed_rows)
    with ZipFile(PRISTINE) as archive:
        if archive.read(PREFIX + 'data/object.idx') != fixed_index:
            raise ValueError('Fixed pack index disagrees with the archived source')
    shared, hashes = XIAO['load_underlays'](base)
    items, sources, traces, clips, stock_art, rendered_art = [], [], [], {}, {}, {}
    for (action, part), path in PATHS.items():
        entry = current[path]
        raw, stream = READER.unpack_resource(package, entry)
        if entry != fixed[path] or READER.unpack_resource(fixed_package, fixed[path]) != (raw, stream):
            raise ValueError(f'The input already replaces original authoring geometry at {path}')
        binary, metadata, baseline, decoded, registered, mirrors = render(action, part, raw, geometry[path], palette, shared)
        frame_data = metadata['frames']
        folder = HERE / 'frames' / action / part
        pngs = []
        for slot, old, new in zip(frame_data, baseline, decoded, strict=True):
            frame_index = slot['index']
            key = (action, part, frame_index)
            clips.setdefault((action, part), []).append((slot, new))
            stock_art[key], rendered_art[key] = (old, slot['frameOffset']), (new, slot['frameOffset'])
            pngs.append({'index': frame_index, **IO['png_write'](folder / f'{frame_index:02}.png', new, check)})
        common = {'nativePath': path, 'sourceSha256': IO['digest'](raw), 'sourcePacked': True, 'sourceLoose': False}
        items.append({**common, **IO['write'](HERE / 'native' / Path(path).name, binary, check), 'frames': pngs})
        sources.append({**common, 'sourcePackageEntry': entry, 'sourceCompressedSha256': stream, 'metadata': metadata})
        traces.append({'nativePath': path, 'frames': registered,
                       'nativeSideMirrors': [[right, left] for left, right in mirrors.items()]})
    if (len(items), sum(len(row['frames']) for row in items)) != (10, 140):
        raise ValueError('Unexpected Wu Song path or slot count')
    evidence['composites'] = playback(clips, evidence['depths'], check)
    evidence['individualLayers'] = traces
    evidence['sharedVisibilityA32'] = XIAO['remaining_underlays'](shared, hashes, stock_art, rendered_art, evidence['depths'])
    record = IO['json_write'](HERE / 'routing-evidence.json', evidence, check)
    output = HERE / ('wu-song-role7-stock-v1' if base == ORIGINAL else 'wu-song-role7-live-v1')
    contract = {'schemaVersion': 1, 'sourceArchiveSha256': READER.ARCHIVE_SHA256,
                'sourcePackage': {'sha256': IO['digest'](package)}, 'sourceIndex': {'sha256': IO['digest'](index)},
                'items': sources}
    source = IO['json_write'](output / 'source-contract.json', contract, check)
    manifest = output / 'manifest.json'
    IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': __doc__, 'sourceContract': source,
                               'routing': record, 'items': items, 'nativeRuntimeVerified': False}, check)
    return manifest, contract


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-data', type=Path, default=ORIGINAL)
    parser.add_argument('--client-root', type=Path)
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    base = args.base_data.resolve(strict=True)
    manifest, contract = build(base, args.client_root, args.check)
    if args.fixture:
        FIT['UTIL']['fixture'](base, manifest, contract, args.check)
    print('Wu Song: 10 private original native paths, 140 occupied frames.')


if __name__ == '__main__':
    main()
