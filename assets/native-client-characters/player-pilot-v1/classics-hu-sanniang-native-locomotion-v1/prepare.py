"""Build Hu Sanniang's five private native stand and walk layers for Role18."""

import argparse
from io import BytesIO
from pathlib import Path
import re
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
PILOT = HERE.parent
WU = runpy.run_path(str(PILOT / 'classics-wu-song-native-locomotion-v1/prepare.py'))
SONG = runpy.run_path(str(PILOT / 'classics-song-jiang-native-locomotion-v1/prepare.py'))
PAINT = runpy.run_path(str(HERE / 'paint.py'))
IO, FIT, NATIVE, READER, GUAN, WALK, XIAO = (WU[key] for key in ('IO', 'FIT', 'NATIVE', 'READER', 'GUAN', 'WALK', 'XIAO'))
ROOT, ORIGINAL, PRISTINE, PREFIX, ACTIONS, PARTS, SHARED, DIRECTIONS = (
    WU[key] for key in ('ROOT', 'ORIGINAL', 'PRISTINE', 'PREFIX', 'ACTIONS', 'PARTS', 'SHARED', 'DIRECTIONS'))
ROLE = 18
ROLE_INI = 'object/player/player18.ini'
ROLE_SHA = '094584db30d732235361531ff001d06b7d57fa23cafc1d977095e46e288ae7c3'
PART_NUMBER = '11801'
LAYERS = dict.fromkeys(PARTS, PART_NUMBER) | SHARED
PATHS = {(action, part): f'object/{part}/{part}{PART_NUMBER}_{action}.img' for action in ACTIONS for part in PARTS}
MASTER = ROOT / 'assets/characters/classics-masters-v1/hu-sanniang/master.json'
RESULTS = PILOT / 'classics-hu-sanniang-native-results-v1/stock-overlay/manifest.json'
FOOT = PILOT / 'classics-native-shared-foot-locomotion-v1/shared-foot-stock-v1/manifest.json'


def capture(client, package, index, verify_active):
    assignment, = [row for row in IO['read'](GUAN['PLAN'])['roster'] if row['sourceRoleId'] == ROLE]
    if assignment['slug'] != 'hu-sanniang' or not assignment['newDirectionProductionAuthorized']:
        raise ValueError('Role18 is not assigned to the Hu Sanniang project design')
    with ZipFile(PRISTINE) as archive:
        names = {member.casefold() for member in archive.namelist()}
        profiles = [member for member in archive.namelist() if GUAN['INI_RE'].fullmatch(member)]
        member = PREFIX + ROLE_INI
        role = archive.read(member)
        fields = GUAN['ini'](role)
        if len(profiles) != 109 or IO['digest'](role) != ROLE_SHA or any(dict(fields[a]) != LAYERS for a in ACTIONS):
            raise ValueError('The original Role18 locomotion descriptors differ')
        for name in profiles:
            if name == member:
                continue
            other = GUAN['ini'](archive.read(name))
            if any(other.get(action, part, fallback='0') == PART_NUMBER for action in ACTIONS for part in PARTS):
                raise ValueError(f'Another fixed Role uses private Role18 artwork: {name}')
        compiled = re.compile(re.escape(PREFIX) + r'object/player/player\d+\.cfg', re.I)
        for name in archive.namelist():
            if compiled.fullmatch(name):
                table = SONG['compiled_route'](archive.read(name))
                if any(int(PART_NUMBER) in table[part] for part in PARTS):
                    raise ValueError(f'Another fixed player CFG consumes private Role18 artwork: {name}')
        for path in (Path(ROLE_INI).with_suffix('.cfg').as_posix(), *PATHS.values()):
            if (PREFIX + path).casefold() in names or client and (client / path).exists():
                raise ValueError(f'Unexpected loose override for {path}')
        files = {path: archive.read(PREFIX + path) for path in
                 (ROLE_INI, 'object/player/player_z.ini', 'object/player/player_z.cfg', 'Client.exe')}
    if client:
        if any((client / path).read_bytes() != content for path, content in files.items()):
            raise ValueError('Active Role18 configuration or layer order differs')
        for path in (client / 'object/player').glob('player*.cfg'):
            if not re.fullmatch(r'player\d+\.cfg', path.name, flags=re.I):
                continue
            table = SONG['compiled_route'](path.read_bytes())
            if any(int(PART_NUMBER) in table[part] for part in PARTS):
                raise ValueError(f'Another live CFG consumes the private Role18 artwork: {path.name}')
    config = GUAN['ini'](files['object/player/player_z.ini'])
    depths = {a: [{part: config.getint(a, f'{part}_z_{direction}') for part in LAYERS}
                  for direction in DIRECTIONS] for a in ACTIONS}
    swatches = IO['read'](MASTER)
    master = swatches['packagedMaster']
    proof, = [{k: row[k] for k in ('file', 'sha256')} for row in swatches['diagnostics'] if row['size'] == 128]
    if any(IO['record'](ROOT / row['file']) != row for row in (master, proof)):
        raise ValueError('Hu Sanniang original master or palette proof differs')
    result_art = []
    for row in IO['read'](RESULTS)['items']:
        path = row['nativePath']
        if verify_active and IO['digest'](READER.unpack_resource(package, index[path])[0]) != row['sha256']:
            raise ValueError(f'Installed project result art differs at {path}')
        reference = {k: row['frames'][0][k] for k in ('file', 'sha256')}
        if IO['record'](ROOT / reference['file']) != reference:
            raise ValueError(f'Original result frame differs at {path}')
        result_art.append({'nativePath': path, 'originalImgSha256': row['sha256'], 'visualReference': reference})
    return {'roleId': ROLE, 'roleMap': LAYERS, 'profileCount': len(profiles), 'depths': depths,
            'fixedFiles': {key: IO['digest'](data) for key, data in files.items()}, 'master': master, 'paletteProof': proof,
            'paletteSamples': PAINT['SWATCHES'], 'drawings': IO['record'](HERE / 'paint.py'),
            'resultManifest': IO['record'](RESULTS), 'resultReferences': result_art}, PAINT['palette'](IO['load_image'](ROOT / proof['file']))


def shoe_attachments():
    shared, _ = XIAO['load_underlays'](ORIGINAL)
    authored = {}
    for row in IO['read'](FOOT)['items']:
        for action in ACTIONS:
            if row['nativePath'] != f'object/foot/foot2_{action}.img':
                continue
            payload = (ROOT / row['file']).read_bytes()
            if IO['digest'](payload) != row['sha256']:
                raise ValueError('The project shared shoe fixture has changed')
            metadata, _ = NATIVE['inspect_native'](payload, metadata_only=True)
            if metadata['frameCount'] != ACTIONS[action]:
                raise ValueError('Unexpected project shared shoe fixture')
            for slot in metadata['frames']:
                shared[action, 'foot', slot['index']] = (NATIVE['decode_native_frame'](payload, slot), slot['frameOffset'])
            authored[row['nativePath']] = row['sha256']
    if len(authored) != len(ACTIONS):
        raise ValueError('Required project shared shoe references are missing')
    return shared, authored


def fit(part, direction, phase, palette, frame, original, backing):
    painting = PAINT['draw'](part, direction, phase, palette)
    content = painting.crop(painting.getchannel('A').getbbox())
    left, top, right, bottom = frame['alpha']['8']['bounds']
    registered = Image.new('RGBA', tuple(frame['size']))
    foreground = content.convert('RGBa').resize((right-left, bottom-top), Image.Resampling.LANCZOS).convert('RGBA')
    registered.paste(foreground, (left, top))
    if backing is not None:
        registered = WU['blend_seam_coverage'](registered, backing, frame, part)
    ranked = WALK['budget_alpha'](registered, original)
    output = XIAO['polish_edge'](ranked, registered, fade=part in ('hair', 'cloth', 'cap'))
    if part == 'face' and direction in ('right', 'left'):
        SONG['seal_profile_edge'](output, direction, palette['hair'])
    return output


def encode(action, part, raw, geometry, palette, shared):
    metadata, _ = NATIVE['inspect_native'](raw, metadata_only=True)
    signature = tuple(metadata[k] for k in ('version', 'directions', 'declaredCanvas', 'frameCount',
                                            'trailingByteLength', 'strictDeclaredStructureAccepted'))
    if signature != (65536, 4, [100, 100], ACTIONS[action], 0, True):
        raise ValueError(f'Unexpected original Role18 framing at {action}/{part}')
    frames = metadata['frames']
    if any(slot['empty'] or slot['pixelMode'] != 3 for slot in frames):
        raise ValueError(f'Unexpected original pixel format at {action}/{part}')
    baseline = [NATIVE['decode_native_frame'](raw, slot) for slot in frames]
    aliases = GUAN['alias_groups'](frames)
    span = ACTIONS[action] // 4
    mirrors = {i + 2*span: i for i in range(span) if baseline[i].size == baseline[i + 2*span].size
               and ImageOps.mirror(baseline[i]).tobytes() == baseline[i + 2*span].tobytes()}
    sprites, distinct, shades = {}, set(), {}
    for index in sorted(set(aliases)):
        direction, phase = divmod(index, span)
        label = DIRECTIONS[direction]
        frame = geometry['frames'][index]
        if index in mirrors:
            reflected = aliases[mirrors[index]]
            picture = ImageOps.mirror(sprites[reflected])
            key = (picture.size, IO['digest'](NATIVE['encode_pixels'](picture, 3)))
            if key in distinct:
                raise ValueError(f'A mirrored bank merged different phases at {action}/{part}/{index}')
            distinct.add(key)
            sprites[index], shades[index] = picture, shades[reflected]
            continue
        backing = shared.get((action, {'face': 'head', 'leg': 'foot'}.get(part), index))
        picture = fit(part, label, phase, palette, frame, baseline[index], backing)
        sprites[index], shades[index] = XIAO['separate_aliases'](picture, distinct, part, label, phase, frame)
    binary, decoded = IO['encode'](geometry, {i: sprites[phase] for i, phase in enumerate(aliases)})
    result, _ = NATIVE['inspect_native'](binary, metadata_only=True)
    if (GUAN['alias_groups'](result['frames']) != aliases or any(
            ImageOps.mirror(decoded[right]).tobytes() != decoded[left].tobytes() for left, right in mirrors.items())):
        raise ValueError(f'Original native duplicate or mirror groups changed at {action}/{part}')
    receipt = []
    for index, picture in enumerate(decoded):
        frame = geometry['frames'][index]
        if result['frames'][index]['encodedPixelSha256'] == frame['payloadSha256']:
            raise ValueError(f'Original pixel payload survives at {action}/{part}/{index}')
        alpha = GUAN['registered_alpha'](PATHS[action, part], index, frame, picture)
        receipt.append({'index': index, 'window': frame['size'], 'offset': frame['offset'], 'alias': aliases[index],
                        'shadeAdjustment': shades[aliases[index]], 'registeredAlpha': alpha})
    return binary, metadata, baseline, decoded, receipt, mirrors


def render_review(clips, depths, base, index_bytes, before, after):
    # Local technical aids are intentionally outside the deliverable asset directory.
    out = ROOT / '.artifacts' / 'online-art-20261206' / f'hu-sanniang-role18-review-{IO["digest"](index_bytes)[:10]}'
    order = {action: [sorted(LAYERS, key=depth.get) for depth in depths[action]] for action in ACTIONS}
    contact(clips, order, out / 'original-only.png')
    active, hashes = XIAO['load_underlays'](base)
    full = dict(clips)
    for (action, part, _), (image, offset) in active.items():
        full.setdefault((action, part), []).append(({'frameOffset': offset}, image))
    contact(full, order, out / 'technical-composite.png')
    IO['json_write'](out / 'shared-coverage.json', XIAO['remaining_underlays'](active, hashes, before, after, depths), False)
    for facing, direction in enumerate(DIRECTIONS):
        frames = []
        for index in range(facing*6, facing*6+6):
            tile = Image.new('RGBA', (100, 100))
            for part in order['walk'][facing]:
                if part in SHARED:
                    continue
                slot, picture = clips['walk', part][index]
                tile.alpha_composite(picture, tuple(slot['frameOffset']))
            frames.append(tile.crop((10, 7, 90, 87)).resize((160, 160), Image.Resampling.NEAREST))
        stream = BytesIO()
        frames[0].save(stream, 'PNG', save_all=True, append_images=frames[1:], duration=90, loop=0, disposal=0, blend=0)
        IO['write'](out / f'{direction}.apng', stream.getvalue(), False)
    print(f'Local technical review: {out}')


def contact(clips, order, destination):
    sheet = Image.new('RGBA', (7*119, 4*133), '#35463d')
    captions = ImageDraw.Draw(sheet)
    for facing, direction in enumerate(DIRECTIONS):
        for column in range(7):
            action = 'stand' if not column else 'walk'
            index = facing if not column else facing*6+column-1
            tile = Image.new('RGBA', (100, 100))
            for part in order[action][facing]:
                if (action, part) in clips:
                    slot, picture = clips[action, part][index]
                    tile.alpha_composite(picture, tuple(slot['frameOffset']))
            x, y = column*119, facing*133
            view = tile.crop((10, 7, 90, 87)).resize((116, 116), Image.Resampling.NEAREST)
            sheet.alpha_composite(view, (x + 1, y))
            captions.text((x+6, y+117), f'{direction} {action} {max(0,column-1)}', fill='#f0dbac')
    IO['png_write'](destination, sheet, False)


def build(base, client, check, review):
    package, index_bytes, rows = FIT['package'](base)
    stock, _, stock_rows = FIT['package'](ORIGINAL)
    entries, original = GUAN['record_index'](rows), GUAN['record_index'](stock_rows)
    role, palette = capture(client, package, entries, base != ORIGINAL)
    shared, shoe_hashes = shoe_attachments()
    geometry = IO['capture'](PATHS.values())['resources']
    items, sources, traces, clips, before, after = [], [], [], {}, {}, {}
    for (action, part), path in PATHS.items():
        entry = entries[path]
        source, compressed = READER.unpack_resource(package, entry)
        if entry != original[path] or READER.unpack_resource(stock, original[path]) != (source, compressed):
            raise ValueError(f'Another overlay already changes {path}')
        output, metadata, previous, rendered, receipt, mirrors = encode(action, part, source, geometry[path], palette, shared)
        folder = HERE / 'frames' / action / part
        pngs = []
        for slot, old, new in zip(metadata['frames'], previous, rendered, strict=True):
            index, offset = slot['index'], slot['frameOffset']
            before[action, part, index], after[action, part, index] = (old, offset), (new, offset)
            clips.setdefault((action, part), []).append((slot, new))
            pngs.append({'index': index, **IO['png_write'](folder / f'{index:02}.png', new, check)})
        common = {'nativePath': path, 'sourcePacked': True, 'sourceLoose': False, 'sourceSha256': IO['digest'](source)}
        items.append({**common, **IO['write'](HERE / 'native' / Path(path).name, output, check), 'frames': pngs})
        sources.append({**common, 'sourcePackageEntry': entry, 'sourceCompressedSha256': compressed, 'metadata': metadata})
        traces.append({'nativePath': path, 'frames': receipt,
                       'nativeMirrorPairs': [[right, left] for left, right in mirrors.items()]})
    if (len(items), sum(len(item['frames']) for item in items)) != (10, 140):
        raise ValueError('Unexpected private Role18 locomotion census')
    proof = IO['json_write'](HERE / 'routing-evidence.json', {**role, 'frameRegisters': traces,
                            'authoredSharedShoeReference': shoe_hashes, 'sharedShoeManifest': IO['record'](FOOT)}, check)
    directory = HERE / ('hu-sanniang-role18-stock-v1' if base == ORIGINAL else 'hu-sanniang-role18-live-v1')
    contract = {'schemaVersion': 1, 'sourceArchiveSha256': READER.ARCHIVE_SHA256,
                'sourcePackage': {'sha256': IO['digest'](package)}, 'sourceIndex': {'sha256': IO['digest'](index_bytes)},
                'items': sources}
    manifest = directory / 'manifest.json'
    IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': __doc__, 'items': items, 'routing': proof,
                               'sourceContract': IO['json_write'](directory / 'source-contract.json', contract, check),
                               'nativeRuntimeVerified': False}, check)
    if review:
        render_review(clips, role['depths'], base, index_bytes, before, after)
    return manifest, contract


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-data', type=Path, default=ORIGINAL)
    parser.add_argument('--client-root', type=Path)
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--review', action='store_true', help='Write both local contact sheets and walk APNGs under .artifacts')
    args = parser.parse_args()
    base = args.base_data.resolve(strict=True)
    manifest, contract = build(base, args.client_root, args.check, args.review)
    if args.fixture:
        FIT['UTIL']['fixture'](base, manifest, contract, args.check)
    print('Hu Sanniang Role18: ten private resources and 140 native locomotion positions.')


if __name__ == '__main__':
    main()
