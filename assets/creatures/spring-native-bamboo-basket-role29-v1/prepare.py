"""Fit the original Bamboo Basket Spirit into the exclusive native Role29 slots."""

import argparse
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SILK = runpy.run_path(str(HERE.parent / 'spring-native-silk-doll-role28-v1/prepare.py'))
AUDIT, FIT, IO = (SILK[key] for key in ('AUDIT', 'FIT', 'IO'))
NATIVE, READER, ORIGINAL = (SILK[key] for key in ('NATIVE', 'READER', 'ORIGINAL'))
ROLE, NPC, MAP = 29, 30034, 1601
ROLE_FILE = 'object/player/player29.ini'
MAP_FILE = 'config/battlefield_map1601.dat'
DIRECTION_ORDER = SILK['DIRECTIONS']
MOTION = {'stand': (4, 4), 'walk': (4, 24), 'die': (1, 9), 'birth': (1, 10)}
PATHS = {action: f'object/cloth/cloth12901_{action}.img' for action in MOTION}
ATLAS_COUNTS = {
    'rest-and-first-step': 12,
    'birth-and-fade': 8,
    'front-opposite': 2,
    'rear-opposite': 2,
    'side-high-step': 2,
    'side-low-opposite': 2,
}
LIFT_CELS = {
    (0, 4): ('side-low-opposite', 0),
    (0, 5): ('side-high-step', 0),
    (1, 4): ('rear-opposite', 0),
    (1, 5): ('rear-opposite', 1),
    (2, 2): ('side-high-step', 1),
    (2, 4): ('side-low-opposite', 1),
    (2, 5): ('rest-and-first-step', 10),
    (3, 4): ('front-opposite', 0),
    (3, 5): ('front-opposite', 1),
}
BIRTH_POSES = (0, 0, 1, 1, 1, 2, 3, 3, 3, 3)
FADE_POSES = (4, 4, 5, 5, 6, 6, 7, 7, 7)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def capture(client):
    audit_path = SILK['AUDIT_DIR'] / 'evidence.json'
    audit = AUDIT['capture']()
    require(audit_path.read_bytes() == AUDIT['serialize'](audit).encode(), 'Fixed NPC audit differs')
    target = [row for row in audit['placements'] if row[1] == NPC or row[2] == ROLE]
    require(target == [[MAP, NPC, ROLE, 1, 0]], 'Role29 is no longer exclusive to NPC30034')
    sources = {row['nativePath']: row for row in audit['resources'] if ROLE in row['roles']}
    require(set(sources) == set(PATHS.values()) and
            all(row['roles'] == [ROLE] and not row['otherIniRoles'] and row['archiveLocation'] == 'object.pkg'
                for row in sources.values()), 'Native action route is shared or changed')
    require(sources[PATHS['birth']]['route'] == 'same-layer-filename-only',
            'The birth action route no longer matches its pinned evidence')
    with ZipFile(AUDIT['ARCHIVE']) as archive:
        members = {name[len(AUDIT['PREFIX']):].casefold(): name for name in archive.namelist()
                   if name.startswith(AUDIT['PREFIX'])}
        pinned = {key: IO['digest'](archive.read(members[key])) for key in (ROLE_FILE, MAP_FILE)}
    if client:
        for key, digest in pinned.items():
            require(IO['digest']((client / key).read_bytes()) == digest, f'Client route differs: {key}')
        for key in (*PATHS.values(), ROLE_FILE.removesuffix('.ini') + '.cfg'):
            require(not (client / key).exists(), f'Client has a loose shadow: {key}')
    geometry = IO['capture'](PATHS.values())
    data, _, rows = FIT['package'](ORIGINAL)
    entries = SILK['entries_by_path'](rows)
    fixed = {}
    for action, path in PATHS.items():
        entry = entries[path]
        raw, compressed = READER.unpack_resource(data, entry)
        metadata, _ = NATIVE['inspect_native'](raw, metadata_only=True)
        source = sources[path]
        require(IO['digest'](raw) == source['sha256'] and
                (metadata['directions'], metadata['frameCount']) == MOTION[action] and
                metadata['declaredCanvas'] == source['canvas'] and metadata['version'] == 65536 and
                not metadata['trailingByteLength'] and
                all(not frame['empty'] and frame['pixelMode'] == 3 for frame in metadata['frames']),
                f'Native frame contract differs: {path}')
        geometry['resources'][path]['sourcePixelAlias'] = SILK['aliases'](metadata)
        fixed[action] = entry, raw, compressed, metadata
    geometry.update({'schemaVersion': 1, 'mapId': MAP, 'npcId': NPC, 'imageId': ROLE, 'placements': 1,
                     'fixedFiles': pinned, 'routeEvidence': IO['record'](audit_path),
                     'directionOrder': DIRECTION_ORDER, 'birthDispatchVerified': False, 'runtimeFrameDelayMs': None})
    return geometry, fixed


def read_art():
    spec = IO['read'](HERE / 'source-cells.json')
    art = {}
    for name, count in ATLAS_COUNTS.items():
        path = HERE / f'{name}-master.png'
        generation = path.with_name(f'{path.name}.generation.json')
        sheet, receipt = IO['load_image'](path), IO['read'](generation)
        source = IO['record'](path)
        require(source['sha256'] == receipt['sha256'] and len(spec[name]) == count and
                sheet.getchannel('A').getextrema() == (0, 255),
                f'Original atlas or crop count differs: {path}')
        inputs = {ref['file'] for ref in receipt['references']}
        require({'assets/maps/exploration/creatures/30034-master-v1.png',
                 'assets/creatures/spring-festival-v1/normal.png'} <= inputs and
                all(ref['actuallyAttached'] and IO['record'](ROOT / ref['file'])['sha256'] == ref['sha256']
                    for ref in receipt['references']) and
                IO['record'](ROOT / receipt['prompt'])['sha256'] == receipt['promptSHA256'],
                f'The exact identity or style input changed: {path}')
        cells = []
        for region in spec[name]:
            cel = sheet.crop(region)
            bounds = IO['alpha'](cel, 32)['bounds']
            require(bounds and min(bounds[0], bounds[1], cel.width - bounds[2], cel.height - bounds[3]) >= 1,
                    f'Atlas cell crosses a boundary: {path} region {region}')
            cells.append((cel.crop(bounds), {'art': source, 'generation': IO['record'](generation),
                                          'sourceCell': region, 'trimInCell': bounds}))
        art[name] = cells
    return art


def source_cel(art, action, index):
    name = 'rest-and-first-step'
    if action == 'stand':
        cell = index
    elif action == 'walk':
        facing, phase = divmod(index, 6)
        # The original slot repeats phase 0 at phase 3. The facing-specific
        # lift cels keep the planted and raised boots consistent across a step.
        name, cell = LIFT_CELS.get((facing, phase), (name, 4 * phase + facing))
    elif action == 'die':
        name, cell = 'birth-and-fade', FADE_POSES[index]
    else:
        name, cell = 'birth-and-fade', BIRTH_POSES[index]
        if index == 9:
            name, cell = 'rest-and-first-step', 3
    painted, trace = art[name][cell]
    if action == 'birth' and index == 1:
        # Three small bound-bamboo descent cels share a size and alpha budget.
        # A slight roll distinguishes the middle one before touching the ground.
        angle = -6
        turning = painted.rotate(angle, expand=True, resample=Image.Resampling.BICUBIC)
        painted = turning.crop(IO['alpha'](turning, 32)['bounds'])
        trace = {**trace, 'descentRollDegrees': angle}
    return painted, {'atlas': name, 'cellIndex': cell, **trace}


def render_review(composed):
    groups = (('stand', tuple(range(4))), ('walk', (0, 1, 2, 4, 5, 6, 7, 8, 10, 11)),
              ('walk', (12, 13, 14, 16, 17, 18, 19, 20, 22, 23)), ('birth', tuple(range(10))),
              ('die', tuple(range(9))))
    canvas = Image.new('RGBA', (1070, 5 * 151), '#263b35')
    labels = ImageDraw.Draw(canvas)
    for row, (action, indices) in enumerate(groups):
        for col, index in enumerate(indices):
            image, offset = composed[action, index]
            x, y = col * 107, row * 151
            canvas.alpha_composite(image, (x + offset[0], y + offset[1]))
            labels.text((x + 7, y + 138), f'{action} {index:02d}', fill='#f2debf')
    return canvas


def build(geometry, fixed, check):
    art = read_art()
    items, sources, evidence, composed = [], [], [], {}
    for action, path in PATHS.items():
        entry, original, stream, metadata = fixed[action]
        window = geometry['resources'][path]
        aliases = window['sourcePixelAlias']
        samples = [NATIVE['decode_native_frame'](original, frame) for frame in metadata['frames']]
        drafts, traces = {}, {}
        for index in sorted(set(aliases)):
            cel, traces[index] = source_cel(art, action, index)
            placed = SILK['place_art'](cel, samples[index])
            drafts[index] = SILK['alpha_budget'](placed, samples[index])
        packed, preview = IO['encode'](window, {index: drafts[alias] for index, alias in enumerate(aliases)})
        decoded, _ = NATIVE['inspect_native'](packed, metadata_only=True)
        require(SILK['aliases'](decoded) == aliases, f'Repeated phase structure differs: {path}')
        files, frames = [], []
        for index, picture in enumerate(preview):
            frame = window['frames'][index]
            require(decoded['frames'][index]['encodedPixelSha256'] != frame['payloadSha256'],
                    f'Original graphics remain: {path} frame {index}')
            alpha = SILK['check_alpha'](path, index, samples[index], picture)
            png = IO['png_write'](HERE / 'frames' / action / f'frame-{index:02d}.png', picture, check)
            files.append({'index': index, **png})
            composed[action, index] = picture, frame['offset']
            frames.append({'index': index, 'offset': frame['offset'], 'size': frame['size'],
                           'sourceAlias': aliases[index], 'registeredAlpha': alpha, **traces[aliases[index]]})
        info = {'nativePath': path, 'sourceSha256': IO['digest'](original), 'sourcePacked': True, 'sourceLoose': False}
        payload = IO['write'](HERE / 'native' / Path(path).name, packed, check)
        items.append({**info, **payload, 'frames': files})
        sources.append({**info, 'sourcePackageEntry': entry, 'sourceCompressedSha256': stream, 'metadata': metadata})
        evidence.append({'nativePath': path, 'frames': frames})
    review = IO['png_write'](HERE / 'native-contact.png', render_review(composed), check)
    derivations = IO['json_write'](HERE / 'render-evidence.json', {'schemaVersion': 1, 'items': evidence}, check)
    IO['json_write'](HERE / 'manifest.json',
                     {'schemaVersion': 1, 'mapId': MAP, 'npcId': NPC, 'imageId': ROLE, 'items': items,
                      'geometry': IO['record'](HERE / 'source-geometry.json'), 'review': review,
                      'renderEvidence': derivations, 'nativeRuntimeVerified': False, 'userVisualAccepted': False},
                     check)
    return items, sources


def overlay(base, folder, items, sources, check):
    data, index, rows = FIT['package'](base)
    entries = SILK['entries_by_path'](rows)
    for source in sources:
        path = source['nativePath']
        entry = entries[path]
        raw, stream = READER.unpack_resource(data, entry)
        require(entry == source['sourcePackageEntry'] and IO['digest'](raw) == source['sourceSha256'] and
                stream == source['sourceCompressedSha256'], f'Selected original slot differs: {path}')
    contract = {'schemaVersion': 1, 'sourceArchiveSha256': AUDIT['ARCHIVE_SHA256'],
                'sourcePackage': {'sha256': IO['digest'](data)}, 'sourceIndex': {'sha256': IO['digest'](index)},
                'items': sources}
    proof = IO['json_write'](folder / 'source-contract.json', contract, check)
    manifest = folder / 'manifest.json'
    IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': 'Original Bamboo Basket Spirit NPC30034',
                               'sourceContract': proof, 'items': items}, check)
    return manifest, contract


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify-client', type=Path)
    parser.add_argument('--base-data', type=Path, default=ORIGINAL)
    parser.add_argument('--overlay', choices=('bamboo-basket-role29-fixture-v1', 'bamboo-basket-role29-live-v1'),
                        default='bamboo-basket-role29-fixture-v1')
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    geometry, fixed = capture(args.verify_client)
    IO['json_write'](HERE / 'source-geometry.json', geometry, args.check)
    items, sources = build(geometry, fixed, args.check)
    manifest, contract = overlay(args.base_data, HERE / args.overlay, items, sources, args.check)
    if args.fixture:
        FIT['UTIL']['fixture'](args.base_data, manifest, contract, args.check)
    print('Bamboo Basket Spirit NPC30034 verified across four packed resources and 47 native positions.')


if __name__ == '__main__':
    main()
