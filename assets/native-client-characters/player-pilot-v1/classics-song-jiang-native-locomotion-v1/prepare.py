"""Build Song Jiang's four private native locomotion layers for Role9."""

import argparse
from io import BytesIO
from pathlib import Path
import re
import runpy
import struct
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageOps


HERE = Path(__file__).resolve().parent
PILOT = HERE.parent
WU = runpy.run_path(str(PILOT / 'classics-wu-song-native-locomotion-v1/prepare.py'))
PAINT = runpy.run_path(str(HERE / 'paint.py'))
IO, FIT, XIAO, DIAO, GUAN, NATIVE, READER, WALK = (WU[key] for key in ('IO', 'FIT', 'XIAO', 'DIAO', 'GUAN',
                                                                   'NATIVE', 'READER', 'WALK'))
ROOT, ORIGINAL, PRISTINE, PREFIX, DIRECTIONS, ACTIONS = (WU[key] for key in ('ROOT', 'ORIGINAL', 'PRISTINE', 'PREFIX',
                                                                          'DIRECTIONS', 'ACTIONS'))
ROLE = 9
ROLE_INI = 'object/player/player9.ini'
ROLE_CFG = 'object/player/player9.cfg'
INI_SHA = '54e609aec636603ad02e9449dff0baf011ad3c614659796c8446549f895e5c44'
CFG_SHA = '8f98c6521b30dd659d48632d67ecd5336d54a02f230f42ce83b10ec9cc975f41'
PARTS = ('leg', 'cloth', 'face', 'hair')
SHARED = {'head': '1', 'body': '1', 'foot': '1'}
LAYERS = dict.fromkeys(PARTS, '10901') | SHARED
CFG_ROWS = {'cap': 0, 'head': 4, 'hair': 5, 'face': 6, 'body': 12, 'cloth': 13, 'leg': 17, 'foot': 18}
AUXILIARY = ('classics-song-jiang-native-results-v1/win/stock-overlay/manifest.json',
             'classics-song-zhuge-native-idle-trigger-v1/song-wait/stock-overlay/manifest.json')
MASTER = ROOT / 'assets/characters/classics-masters-v1/song-jiang/master.json'
PATHS = {(action, part): f'object/{part}/{part}10901_{action}.img' for action in ACTIONS for part in PARTS}


def compiled_route(data):
    if len(data) != 532:
        raise ValueError('Unexpected compiled player descriptor length')
    return {part: [struct.unpack_from('<7I', data, row * 28)[index] for index in range(len(ACTIONS))]
            for part, row in CFG_ROWS.items()}


def capture(client, package, entries, verify_installed):
    selected, = [row for row in IO['read'](GUAN['PLAN'])['roster'] if row['sourceRoleId'] == ROLE]
    if selected['slug'] != 'song-jiang' or not selected['newDirectionProductionAuthorized']:
        raise ValueError('Role9 no longer belongs to the Song Jiang design in the roster')
    expected = {part: [int(LAYERS.get(part, 0))] * len(ACTIONS) for part in CFG_ROWS}
    with ZipFile(PRISTINE) as archive:
        names = {member.casefold() for member in archive.namelist()}
        ini_profiles = [member for member in archive.namelist() if GUAN['INI_RE'].fullmatch(member)]
        raw = archive.read(PREFIX + ROLE_INI)
        role = GUAN['ini'](raw)
        if (len(ini_profiles) != 109 or IO['digest'](raw) != INI_SHA or (PREFIX + ROLE_CFG).casefold() in names
                or any(dict(role[action]) != LAYERS for action in ACTIONS)):
            raise ValueError('Pinned Role9 stand and walk bindings changed')
        for name in ini_profiles:
            if name == PREFIX + ROLE_INI:
                continue
            other = GUAN['ini'](archive.read(name))
            if any(other.get(action, part, fallback='0') == '10901' for action in ACTIONS for part in PARTS):
                raise ValueError(f'Song Jiang private art has another original INI consumer: {name}')
        packed_profile = re.compile(re.escape(PREFIX) + r'object/player/player\d+\.cfg', re.I)
        for name in archive.namelist():
            if packed_profile.fullmatch(name):
                other = compiled_route(archive.read(name))
                if any(10901 in other[part] for part in PARTS):
                    raise ValueError(f'Song Jiang private art has another original CFG consumer: {name}')
        files = {path: archive.read(PREFIX + path) for path in
                 (ROLE_INI, 'object/player/player_z.ini', 'object/player/player_z.cfg', 'Client.exe')}
        for path in (*PATHS.values(), *(f'object/cap/cap10901_{action}.img' for action in ACTIONS)):
            if (PREFIX + path).casefold() in names or (client and (client / path).exists()):
                raise ValueError(f'A loose file shadows the known Role9 route at {path}')
    if client:
        if any((client / path).read_bytes() != content for path, content in files.items()):
            raise ValueError('The live text or layer ordering differs from the reference')
        compiled = (client / ROLE_CFG).read_bytes()
        if IO['digest'](compiled) != CFG_SHA or compiled_route(compiled) != expected:
            raise ValueError('Active Player9.cfg does not match its verified Role9 layer IDs')
        for path in (client / 'object/player').glob('player*.cfg'):
            if path.name.casefold() == 'player9.cfg' or not re.fullmatch(r'player\d+\.cfg', path.name, re.I):
                continue
            other = compiled_route(path.read_bytes())
            if any(10901 in other[part] for part in PARTS):
                raise ValueError(f'Another active CFG consumes the Role9 artwork: {path.name}')
    layer = GUAN['ini'](files['object/player/player_z.ini'])
    depths = {action: [{part: layer.getint(action, f'{part}_z_{direction}') for part in LAYERS}
                       for direction in DIRECTIONS] for action in ACTIONS}
    reference = IO['read'](MASTER)
    master = reference['packagedMaster']
    shade, = [{k: row[k] for k in ('file', 'sha256')} for row in reference['diagnostics'] if row['size'] == 128]
    for evidence in (master, shade):
        if IO['record'](ROOT / evidence['file']) != evidence:
            raise ValueError('Song Jiang owned master proof changed')
    previews = []
    for path in AUXILIARY:
        file = PILOT / path
        art, = IO['read'](file)['items']
        main = art['frames'][0]
        image = {k: main[k] for k in ('file', 'sha256')}
        if IO['record'](ROOT / image['file']) != image:
            raise ValueError(f'Song Jiang owned action preview changed at {path}')
        if verify_installed and IO['digest'](READER.unpack_resource(package, entries[art['nativePath']])[0]) != art['sha256']:
            raise ValueError(f'The active project result or wait artwork differs at {art["nativePath"]}')
        previews.append({'nativePath': art['nativePath'], 'installedArtworkSha256': art['sha256'],
                         'manifest': IO['record'](file), 'poseReference': image})
    registry = {'roleId': ROLE, 'roleMap': LAYERS, 'profileCount': len(ini_profiles), 'depths': depths,
                'fixedFiles': {path: IO['digest'](content) for path, content in files.items()},
                'activeCompiledProfile': {'file': ROLE_CFG, 'sha256': CFG_SHA, 'width': 532,
                                          'layerOffsets': {part: row * 28 for part, row in CFG_ROWS.items()},
                                          'standAndWalk': expected},
                'roleEvidence': IO['record'](GUAN['PLAN']), 'master': master, 'paletteProof': shade,
                'relatedOriginalActions': previews, 'swatches': PAINT['SWATCHES'], 'paint': IO['record'](HERE / 'paint.py')}
    return registry, PAINT['palette'](IO['load_image'](ROOT / shade['file']))


def load_shared(package, entries):
    shared, hashes = {}, {}
    for action in ACTIONS:
        for part, number in SHARED.items():
            path = f'object/{part}/{part}{number}_{action}.img'
            raw, _ = READER.unpack_resource(package, entries[path])
            metadata, _ = NATIVE['inspect_native'](raw, metadata_only=True)
            if metadata['frameCount'] != ACTIONS[action]:
                raise ValueError(f'Unexpected shared attachment frame count at {path}')
            hashes[path] = IO['digest'](raw)
            for slot in metadata['frames']:
                key = (action, part, slot['index'])
                shared[key] = (NATIVE['decode_native_frame'](raw, slot), slot['frameOffset'])
    return shared, hashes


def register_art(part, direction, phase, palette, frame, source, attachment):
    cel = PAINT['draw'](part, direction, phase, palette)
    ink = cel.crop(cel.getchannel('A').getbbox())
    left, top, right, bottom = frame['alpha']['8']['bounds']
    paint = Image.new('RGBA', tuple(frame['size']))
    fit = ink.convert('RGBa').resize((right-left, bottom-top), Image.Resampling.LANCZOS).convert('RGBA')
    paint.paste(fit, (left, top))
    if attachment is not None:
        paint = WU['blend_seam_coverage'](paint, attachment, frame, part)
    ranked = WALK['budget_alpha'](paint, source)
    registered = XIAO['polish_edge'](ranked, paint, fade=part in ('hair', 'cloth'))
    if part == 'face' and direction in ('right', 'left'):
        seal_profile_edge(registered, direction, palette['hair'])
    return registered


def seal_profile_edge(picture, direction, hair):
    """Fill the upper face matte with its authored scalp tone under the cap."""
    pixels = list(picture.get_flattened_data())
    for index, (red, green, blue, alpha) in enumerate(pixels):
        x = (index % picture.width + .5) / picture.width
        y = (index // picture.width + .5) / picture.height
        if direction == 'left':
            x = 1 - x
        above_forehead = y < .34 or (x > .83 and y < .40) or (x < .18 and y < .51)
        if alpha and above_forehead and red >= 132 and red > green + 12:
            pixels[index] = (*hair, alpha)
    picture.putdata(pixels)


def render(action, part, raw, geometry, palette, shared):
    metadata, _ = NATIVE['inspect_native'](raw, metadata_only=True)
    if ((metadata['version'], metadata['declaredCanvas'], metadata['directions'], metadata['frameCount'],
         metadata['trailingByteLength'], metadata['strictDeclaredStructureAccepted']) != (65536, [100, 100], 4,
                                                                                         ACTIONS[action], 0, True)
            or any(slot['empty'] or slot['pixelMode'] != 3 for slot in metadata['frames'])):
        raise ValueError(f'Unexpected original DIMG envelope in {action}/{part}')
    baseline = [NATIVE['decode_native_frame'](raw, slot) for slot in metadata['frames']]
    aliases = GUAN['alias_groups'](metadata['frames'])
    span = ACTIONS[action] // 4
    mirrors = {i + 2*span: i for i in range(span)
               if baseline[i].size == baseline[i + 2*span].size
               and ImageOps.mirror(baseline[i]).tobytes() == baseline[i + 2*span].tobytes()}
    pictures, hashes, shade = {}, set(), {}
    for index in sorted(set(aliases)):
        facing, phase = divmod(index, span)
        direction = DIRECTIONS[facing]
        frame = geometry['frames'][index]
        if index in mirrors:
            sibling = aliases[mirrors[index]]
            picture = ImageOps.mirror(pictures[sibling])
            key = (picture.size, IO['digest'](NATIVE['encode_pixels'](picture, 3)))
            if key in hashes:
                raise ValueError(f'A mirrored view merged an independent cel in {action}/{part}/{index}')
            hashes.add(key)
            pictures[index], shade[index] = picture, shade[sibling]
            continue
        attachment = shared.get((action, {'face': 'head', 'leg': 'foot'}.get(part), index))
        picture = register_art(part, direction, phase, palette, frame, baseline[index], attachment)
        pictures[index], shade[index] = XIAO['separate_aliases'](picture, hashes, part, direction, phase, frame)
    binary, decoded = IO['encode'](geometry, {index: pictures[phase] for index, phase in enumerate(aliases)})
    new, _ = NATIVE['inspect_native'](binary, metadata_only=True)
    if GUAN['alias_groups'](new['frames']) != aliases:
        raise ValueError(f'Source repetition changed at {action}/{part}')
    for left, right in mirrors.items():
        if ImageOps.mirror(decoded[right]).tobytes() != decoded[left].tobytes():
            raise ValueError(f'Source mirrors changed at {action}/{part}/{left}')
    receipts = []
    for index, picture in enumerate(decoded):
        frame = geometry['frames'][index]
        if new['frames'][index]['encodedPixelSha256'] == frame['payloadSha256']:
            raise ValueError(f'Old pixel payload survived at {action}/{part}/{index}')
        alpha = GUAN['registered_alpha'](PATHS[action, part], index, frame, picture)
        receipts.append({'index': index, 'alpha': alpha, 'offset': frame['offset'], 'sourceAlias': aliases[index],
                         'shade': shade[aliases[index]]})
    return binary, metadata, baseline, decoded, receipts, mirrors


def measurable_underlay(shared, depths, original, candidate):
    result = {}
    for action, count in ACTIONS.items():
        result[action] = []
        for index in range(count):
            facing = index // (count // 4)
            layers = sorted(LAYERS, key=depths[action][facing].get, reverse=True)
            cases = {}
            for label, private in (('original', original), ('candidate', candidate)):
                combined = Image.new('L', (100, 100))
                uncovered = {}
                for part in layers:
                    data = shared if part in SHARED else private
                    image, position = data[action, part, index]
                    mask = Image.new('L', (100, 100))
                    mask.paste(image.getchannel('A'), tuple(position))
                    if part in SHARED:
                        visible = ImageChops.multiply(mask, ImageOps.invert(combined))
                        uncovered[part] = sum(visible.histogram()[32:])
                    combined = ImageChops.screen(combined, mask)
                cases[label] = uncovered
            result[action].append({'index': index, 'facing': DIRECTIONS[facing], **cases})
    return result


def preview(clips, depths, check):
    out = HERE / 'review'
    order = {action: [sorted(LAYERS, key=layer.get) for layer in depths[action]] for action in ACTIONS}
    previews = {'contact': DIAO['contact'](clips, order, out / 'native-contact.png', check)}
    for facing, label in enumerate(DIRECTIONS):
        images = []
        for index in range(facing*6, facing*6+6):
            tile = Image.new('RGBA', (100, 100))
            for part in order['walk'][facing]:
                if part not in PARTS:
                    continue
                slot, sprite = clips['walk', part][index]
                tile.alpha_composite(sprite, tuple(slot['frameOffset']))
            images.append(tile.crop((19, 18, 82, 87)).resize((126, 138), Image.Resampling.NEAREST))
        stream = BytesIO()
        images[0].save(stream, 'PNG', save_all=True, append_images=images[1:], duration=90, loop=0, disposal=0, blend=0)
        previews[label] = IO['write'](out / f'{label}.apng', stream.getvalue(), check)
    return previews


def build(base, client, check):
    package, index, rows = FIT['package'](base)
    fixed, _, original_rows = FIT['package'](ORIGINAL)
    entries, originals = GUAN['record_index'](rows), GUAN['record_index'](original_rows)
    route, palette = capture(client, package, entries, base != ORIGINAL)
    shared, shared_hashes = load_shared(package, entries)
    geometry = IO['capture'](PATHS.values())['resources']
    items, sources, traces, clips, old_layers, new_layers = [], [], [], {}, {}, {}
    for (action, part), path in PATHS.items():
        entry = entries[path]
        raw, compressed = READER.unpack_resource(package, entry)
        if entry != originals[path] or READER.unpack_resource(fixed, originals[path]) != (raw, compressed):
            raise ValueError(f'Another overlay already replaces {path}')
        output, metadata, before, after, receipts, mirrors = render(action, part, raw, geometry[path], palette, shared)
        frames = []
        for slot, old, new in zip(metadata['frames'], before, after, strict=True):
            index_num = slot['index']
            key = (action, part, index_num)
            offset = slot['frameOffset']
            old_layers[key], new_layers[key] = (old, offset), (new, offset)
            clips.setdefault((action, part), []).append((slot, new))
            png = IO['png_write'](HERE / 'frames' / action / part / f'{index_num:02}.png', new, check)
            frames.append({'index': index_num, **png})
        common = {'nativePath': path, 'sourcePacked': True, 'sourceLoose': False, 'sourceSha256': IO['digest'](raw)}
        items.append({**common, **IO['write'](HERE / 'native' / Path(path).name, output, check), 'frames': frames})
        sources.append({**common, 'sourcePackageEntry': entry, 'sourceCompressedSha256': compressed, 'metadata': metadata})
        traces.append({'nativePath': path, 'frames': receipts,
                       'nativeSideMirrorPairs': [[right, left] for left, right in mirrors.items()]})
    if (len(items), sum(len(item['frames']) for item in items)) != (8, 112):
        raise ValueError('Role9 stand and walk private path census changed')
    route.update({'frames': traces, 'preview': preview(clips, route['depths'], check), 'sharedSourceSha256': shared_hashes,
                  'sharedVisibleA32': measurable_underlay(shared, route['depths'], old_layers, new_layers)})
    evidence = IO['json_write'](HERE / 'routing-evidence.json', route, check)
    out = HERE / ('song-jiang-role9-stock-v1' if base == ORIGINAL else 'song-jiang-role9-live-v1')
    contract = {'schemaVersion': 1, 'sourceArchiveSha256': READER.ARCHIVE_SHA256,
                'sourcePackage': {'sha256': IO['digest'](package)}, 'sourceIndex': {'sha256': IO['digest'](index)},
                'items': sources}
    source = IO['json_write'](out / 'source-contract.json', contract, check)
    manifest = out / 'manifest.json'
    IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': __doc__, 'sourceContract': source,
                               'routing': evidence, 'items': items, 'nativeRuntimeVerified': False}, check)
    return manifest, contract


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-data', type=Path, default=ORIGINAL)
    parser.add_argument('--client-root', type=Path)
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    base = args.base_data.resolve(strict=True)
    manifest, source = build(base, args.client_root, args.check)
    if args.fixture:
        FIT['UTIL']['fixture'](base, manifest, source, args.check)
    print('Song Jiang Role9: 8 private native resources and 112 occupied positions.')


if __name__ == '__main__':
    main()
