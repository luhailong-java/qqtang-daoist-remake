"""Register Zhao Yun's four native standing directions in Role4's five private layers."""

import argparse
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
GUAN = runpy.run_path(str(HERE.parent / 'classics-guan-yu-native-head-motion-v1/prepare.py'))
IO, FIT = GUAN['IO'], GUAN['FIT']
NATIVE, READER = GUAN['NATIVE'], GUAN['READER']
ORIGINAL, PRISTINE, PREFIX = GUAN['ORIGINAL'], GUAN['PRISTINE'], GUAN['PREFIX']
DIRECTIONS = GUAN['DIRECTIONS']
ROLE_SHA = 'c9037e5dc9cd8b0d102a09e6ddb5a4207c9b97d7d075dddca05aebc59a5ae57c'
ROLE_ID, PART_ID = 4, '10401'
ATLAS_CELLS = {
    'cap': ('head-layers', 362, 35, 395),
    'hair': ('head-layers', 362, 410, 719),
    'face': ('head-layers', 362, 749, 1050),
    'cloth': ('armor-layers', 424, 103, 495),
    'leg': ('armor-layers', 424, 595, 832),
}
PATHS = {part: f'object/{part}/{part}{PART_ID}_stand.img' for part in ATLAS_CELLS}
SHARED = {'head': '1', 'body': '1', 'foot': '2'}


def capture(client):
    assignment, = [row for row in IO['read'](GUAN['PLAN'])['roster'] if row['sourceRoleId'] == ROLE_ID]
    if assignment['slug'] != 'zhao-yun' or not assignment['newDirectionProductionAuthorized']:
        raise ValueError('Production roster no longer assigns original Zhao Yun to Role4')
    actions = ('stand', 'walk')
    package, index, rows = FIT['package'](ORIGINAL)
    entries = GUAN['record_index'](rows)
    bindings = {(action, part): [] for action in actions for part in PATHS}
    with ZipFile(PRISTINE) as archive:
        names = {name.casefold() for name in archive.namelist()}
        if archive.read(PREFIX + 'data/object.idx') != index:
            raise ValueError('Fixed archive and original object index differ')
        player_count = 0
        role_member = None
        for member in archive.namelist():
            match = GUAN['INI_RE'].fullmatch(member)
            if not match:
                continue
            role_id = int(match[1])
            payload = archive.read(member)
            config = GUAN['ini'](payload)
            player_count += 1
            if role_id == ROLE_ID:
                role_member = member
                if IO['digest'](payload) != ROLE_SHA:
                    raise ValueError('Pinned Role4 defaults changed')
                if client and IO['digest']((client / member[len(PREFIX):]).read_bytes()) != ROLE_SHA:
                    raise ValueError('Client Role4 defaults differ from fixed archive')
                for action in actions:
                    if {part: config[action].get(part) for part in SHARED} != SHARED:
                        raise ValueError(f'Unexpected shared {action} layers in Role4')
            for (action, part), consumers in bindings.items():
                if config.has_section(action) and config[action].get(part) == PART_ID:
                    consumers.append(role_id)
        if player_count != 109 or not role_member or any(roles != [ROLE_ID] for roles in bindings.values()):
            raise ValueError('A private Role4 layer has an unexpected consumer')
        layer_file = PREFIX + 'object/player/player_z.ini'
        order = archive.read(layer_file)
        if IO['digest'](order) != GUAN['LAYER_SHA']:
            raise ValueError('Fixed layer order changed')
        if client and IO['digest']((client / layer_file[len(PREFIX):]).read_bytes()) != GUAN['LAYER_SHA']:
            raise ValueError('Client layer order differs from fixed archive')
        layer_config = GUAN['ini'](order)
        depth = [{part: layer_config.getint('stand', f'{part}_z_{direction}') for part in (*PATHS, *SHARED)}
                 for direction in DIRECTIONS]

    contracts = IO['capture'](PATHS.values())
    stock = {}
    for path in PATHS.values():
        entry = entries[path]
        raw, stream = READER.unpack_resource(package, entry)
        metadata, _ = NATIVE['inspect_native'](raw, metadata_only=True)
        contract = (metadata['version'], metadata['directions'], metadata['declaredCanvas'],
                    metadata['frameCount'], metadata['trailingByteLength'])
        if contract != (65536, 4, [100, 100], 4, 0):
            raise ValueError(f'Unexpected native standing frame contract: {path}')
        if (any(frame['empty'] or frame['pixelMode'] != 3 for frame in metadata['frames'])
                or GUAN['alias_groups'](metadata['frames']) != list(range(4))
                or (PREFIX + path).casefold() in names or (client and (client / path).exists())):
            raise ValueError(f'Unexpected frame type, duplicate, or loose shadow: {path}')
        stock[path] = (entry, raw, stream, metadata)
    contracts.update({
        'schemaVersion': 1, 'roleId': ROLE_ID, 'assignment': IO['record'](GUAN['PLAN']),
        'playerIni': {'member': role_member, 'sha256': ROLE_SHA, 'playerFilesExamined': player_count,
                      'exactConsumers': {f'{action}.{part}': roles for (action, part), roles in bindings.items()}},
        'layerIni': {'member': layer_file, 'sha256': GUAN['LAYER_SHA'], 'stand': depth},
        'sharedLayerIds': SHARED, 'directionOrder': DIRECTIONS,
    })
    return contracts, stock


def source_art(part, direction, baseline):
    name, cell_width, top, bottom = ATLAS_CELLS[part]
    sheet = HERE / f'{name}-master.png'
    receipt = sheet.with_name(f'{sheet.name}.generation.json')
    if IO['record'](sheet)['sha256'] != IO['read'](receipt)['sha256']:
        raise ValueError(f'Painted source differs from its generation receipt: {sheet}')
    box = [cell_width * direction, top, cell_width * (direction + 1), bottom]
    if part != 'leg' or direction not in (0, 2):
        image, registration = FIT['authored_window']((sheet, box), baseline, alpha_gamma=.85)
        return image, {'generation': IO['record'](receipt), **registration}

    # The two profile boots overlap in an 11 × 6 window. Rank the small
    # painted shape into the aggregate native alpha budget, without copying
    # the old alpha positions. Keep the opposing boot angles in their own cells.
    fit = runpy.run_path(str(ROOT / 'assets/native-client-effects/spring-native-qi-and-scythe-v1/prepare.py'))
    clipped = IO['load_image'](sheet).crop(box)
    bounds = IO['alpha'](clipped, 32)['bounds']
    art = clipped.crop(bounds).convert('RGBa').resize(baseline.size, Image.Resampling.LANCZOS).convert('RGBA')
    output = fit['fit_opacity'](art, baseline.getchannel('A'), (111, 84, 58), qi_hand=False)
    return output, {'source': IO['record'](sheet), 'generation': IO['record'](receipt),
                    'sourceRegion': box, 'cropInRegion': bounds, 'opacityMethod': 'painted-profile-rank'}


def render_review(composed, depths):
    board = Image.new('RGBA', (608, 350), '#263b35')
    labels = ImageDraw.Draw(board)
    for index, name in enumerate(DIRECTIONS):
        canvas = Image.new('RGBA', (100, 100))
        for part in sorted(PATHS, key=depths[index].get):
            image, offset = composed[part, index]
            canvas.alpha_composite(image, tuple(offset))
        board.alpha_composite(canvas.crop((16, 23, 84, 82)).resize((136, 118), Image.Resampling.NEAREST),
                              (8 + 152 * index, 12))
        labels.text((58 + 152 * index, 138), name, fill='#f2debf')
        for row, part in enumerate(PATHS):
            image, _ = composed[part, index]
            width, height = image.size
            pos = (68 + index * 152 - width // 2, 160 + row * 38)
            board.alpha_composite(image, pos)
            labels.text((112 + index * 152, pos[1] + 12), part, fill='#f2debf')
    return board


def encode(geometry, stock, check):
    items, sources, evidence, composed = [], [], [], {}
    for part, path in PATHS.items():
        contract = geometry['resources'][path]
        entry, raw, stream, metadata = stock[path]
        sprites, registrations = {}, {}
        for index, frame in enumerate(metadata['frames']):
            original = NATIVE['decode_native_frame'](raw, frame)
            sprites[index], registrations[index] = source_art(part, index, original)
        binary, decoded = IO['encode'](contract, sprites)
        rebuilt, _ = NATIVE['inspect_native'](binary, metadata_only=True)
        if GUAN['alias_groups'](rebuilt['frames']) != list(range(4)):
            raise ValueError(f'Two directions collapse to one after encoding: {path}')
        traces, files = [], []
        for index, picture in enumerate(decoded):
            frame = contract['frames'][index]
            if rebuilt['frames'][index]['encodedPixelSha256'] == frame['payloadSha256']:
                raise ValueError(f'Stock artwork survived in {path} frame {index}')
            actual_alpha = GUAN['registered_alpha'](path, index, frame, picture)
            name = DIRECTIONS[index]
            png = IO['png_write'](HERE / 'stand' / part / f'{name}.png', picture, check)
            files.append({'index': index, 'direction': name, **png})
            traces.append({'index': index, 'direction': name, 'offset': frame['offset'], 'size': frame['size'],
                           'registeredAlpha': actual_alpha, **registrations[index]})
            composed[part, index] = (picture, frame['offset'])
        info = {'nativePath': path, 'sourceSha256': contract['sourceSha256'], 'sourcePacked': True, 'sourceLoose': False}
        items.append({**info, **IO['write'](HERE / 'stand' / Path(path).name, binary, check), 'frames': files})
        sources.append({**info, 'sourcePackageEntry': entry, 'sourceCompressedSha256': stream, 'metadata': metadata})
        evidence.append({'nativePath': path, 'frames': traces})
    preview = IO['png_write'](HERE / 'native-contact.png', render_review(composed, geometry['layerIni']['stand']), check)
    metrics = IO['json_write'](HERE / 'render-evidence.json', {'schemaVersion': 1, 'items': evidence}, check)
    IO['json_write'](HERE / 'manifest.json', {
        'schemaVersion': 1, 'roleId': ROLE_ID, 'items': items,
        'sourceGeometry': IO['record'](HERE / 'source-geometry.json'), 'preview': preview, 'renderEvidence': metrics,
        'nativeRuntimeVerified': False, 'userVisualAccepted': False,
    }, check)
    return items, sources


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify-client', type=Path)
    parser.add_argument('--base-data', type=Path, default=ORIGINAL)
    parser.add_argument('--overlay', choices=('zhao-role4-stand-fixture-v1', 'zhao-role4-stand-live-v1'),
                        default='zhao-role4-stand-fixture-v1')
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    geometry, stock = capture(args.verify_client)
    IO['json_write'](HERE / 'source-geometry.json', geometry, args.check)
    items, sources = encode(geometry, stock, args.check)
    package, index, rows = FIT['package'](args.base_data)
    entries = GUAN['record_index'](rows)
    for source in sources:
        path = source['nativePath']
        entry = entries[path]
        raw, stream = READER.unpack_resource(package, entry)
        if (entry != source['sourcePackageEntry'] or IO['digest'](raw) != source['sourceSha256']
                or stream != source['sourceCompressedSha256']):
            raise ValueError(f'Base archive no longer contains the fixed source {path}')
    contract = {'schemaVersion': 1, 'sourceArchiveSha256': 'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7',
                'sourcePackage': {'sha256': IO['digest'](package)}, 'sourceIndex': {'sha256': IO['digest'](index)},
                'items': sources}
    directory = HERE / args.overlay
    source = IO['json_write'](directory / 'source-contract.json', contract, args.check)
    manifest = directory / 'manifest.json'
    IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': 'Original Zhao Yun Role4 standing layers',
                               'sourceContract': source, 'items': items}, args.check)
    if args.fixture:
        FIT['UTIL']['fixture'](args.base_data, manifest, contract, args.check)
    print('Role4 Zhao Yun native standing verified across five layers and twenty directional positions.')


if __name__ == '__main__':
    main()
