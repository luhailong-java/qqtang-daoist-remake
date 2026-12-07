"""Build the original Zhu Bajie wait and win artwork in the native cloth bank."""

import argparse
from pathlib import Path
import runpy

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
MOVEMENT = HERE.parent / 'classics-zhu-bajie-native-locomotion-v1'
ROUTE = HERE.parent / 'classics-native-cloth-action-routing-v1' / 'routing-evidence.json'
BASE = runpy.run_path(str(MOVEMENT / 'prepare.py'))
IO, NATIVE = BASE['IO'], BASE['NATIVE']
SOURCE = HERE / 'source-registration.json'
ART = HERE / 'art-registration.json'
NEUTRAL = MOVEMENT / 'stand/native-03.png'
PATHS = {name: f'object/cloth/cloth11001_{name}.img' for name in ('wait', 'win')}
STAND = 'object/cloth/cloth11001_stand.img'
COUNTS = {'wait': 12, 'win': 3}
REPEATS = {'wait': [0, 1, 2, 1, 2, 1, 6, 7, 8, 9, 10, 11], 'win': [0, 1, 2]}


def capture():
    packed, _, entries = BASE['package'](BASE['STOCK'])
    evidence = IO['capture'](list(PATHS.values()))
    stand = BASE['extract'](packed, entries, STAND)
    stand_info, _ = NATIVE['inspect_native'](stand, metadata_only=True)
    front = NATIVE['decode_native_frame'](stand, stand_info['frames'][3])
    for name, path in PATHS.items():
        raw = BASE['extract'](packed, entries, path)
        metadata, _ = NATIVE['inspect_native'](raw, metadata_only=True)
        frames = metadata['frames']
        if ((metadata['version'], metadata['directions'], metadata['declaredCanvas'],
                metadata['frameCount'], metadata['trailingByteLength'])
                != (65536, 1, [100, 100], COUNTS[name], 0)
                or any(frame['empty'] or frame['pixelMode'] != 3 for frame in frames)):
            raise ValueError(f'{name}: the native action container changed')
        original = [NATIVE['decode_native_frame'](raw, frame) for frame in frames]
        if BASE['aliases'](original) != REPEATS[name] or BASE['raster_key'](original[0]) != BASE['raster_key'](front):
            raise ValueError(f'{name}: source action repeat or neutral changed')
        evidence['resources'][path]['rgbaAliases'] = REPEATS[name]
    return {**evidence, 'schemaVersion': 1, 'roleId': 10, 'facing': 'front',
            'sourceNeutral': {'nativePath': STAND, 'index': 3, 'sharedActionIndex': 0}}


def verified(entry):
    return BASE['verified_file'](entry)


def fit(image, size, bounds=None):
    if bounds:
        image = image.crop(tuple(bounds))
    return image.convert('RGBa').resize(size, Image.Resampling.LANCZOS).convert('RGBA')


def register(image, recipe, size):
    cut = image.crop(tuple(recipe['crop']))
    floor = recipe.get('matteFloor', 8)
    cut.putalpha(cut.getchannel('A').point(lambda value: value if value >= floor else 0))
    if slices := recipe.get('fit'):
        source_head, native_head, shoulder_width = slices
        high = BASE['section_fit'](cut, size, source_head, native_head * 4, shoulder_width)
        return high.resize(size, Image.Resampling.LANCZOS).convert('RGBA')
    return fit(cut, size)


def pearl_tiles(art):
    pearls = art['pearls']
    master = IO['load_image'](verified(pearls['art']))
    verified(pearls['prompt'])
    tiles = []
    for box in pearls['crops']:
        tile = master.crop(tuple(box))
        matte = tile.getchannel('A').point(lambda value: value if value >= 96 else 0)
        tile.putalpha(matte)
        tiles.append(tile.crop(matte.getbbox()))
    return tiles


def idle(art, resources, front):
    tiles = pearl_tiles(art)
    slots = resources[PATHS['wait']]['frames']
    body = art['waitBody']
    master = IO['load_image'](verified(body['art']))
    verified(body['prompt'])
    if len(body['recipes']) != 2:
        raise ValueError('Expected the two unique breathing faces in the native wait loop')
    sequence = {0: front}
    for index, recipe in enumerate(body['recipes'], 1):
        sequence[index] = register(master, recipe, tuple(slots[index]['size']))
    for index in range(3,6):
        sequence[index] = sequence[REPEATS['wait'][index]]
    for index, recipe in enumerate(art['pearlPhases'], 6):
        window = slots[index]
        picture = Image.new('RGBA', tuple(window['size']))
        dx, dy = window['offset']
        picture.alpha_composite(sequence[recipe['bodyPose']], (28 - dx, 25 - dy))
        for tile, x, y, width, height, opacity in recipe['pearls']:
            pearl = fit(tiles[tile], (width, height))
            pearl.putalpha(pearl.getchannel('A').point(lambda value: round(value * opacity)))
            picture.alpha_composite(pearl, (x, y))
        sequence[index] = picture
    if len(sequence) != COUNTS['wait']:
        raise ValueError('Expected one artwork entry for every native wait position')
    return sequence


def win(art, resources, front):
    stride = art['win']
    master = IO['load_image'](verified(stride['art']))
    verified(stride['prompt'])
    slots = resources[PATHS['win']]['frames']
    if len(stride['recipes']) != 2:
        raise ValueError('Expected moment of anticipation and airborne win pose')
    return {0: front, **{index: register(master, recipe, tuple(slots[index]['size']))
                         for index, recipe in enumerate(stride['recipes'], 1)}}


def preview(poses, contract):
    board = Image.new('RGB', (6 * 112, 3 * 112), '#283936')
    pen = ImageDraw.Draw(board)
    for name, sequence in poses.items():
        for index, art in enumerate(sequence):
            row, column = (index // 6, index % 6) if name == 'wait' else (2, index)
            x, y = column * 112, row * 112
            dx, dy = contract[PATHS[name]]['frames'][index]['offset']
            pen.line((x + 10, y + 99, x + 102, y + 99), fill='#547365')
            pen.text((x + 7, y + 5), f'{name} {index:02}', fill='#f4e5c4')
            board.paste(art, (x + 6 + dx, y + 18 + dy), art)
    return board


def route_slots():
    evidence = IO['read'](ROUTE)
    role10, = [entry for entry in evidence['items'] if entry['roleId'] == 10]
    if role10['baseIdFromStand'] != 11001:
        raise ValueError('Verified native role base bank changed')
    return role10, {entry['slot']: entry for entry in role10['enabledSlots'] if entry['slot'] in PATHS}


def export(frozen, check):
    art = IO['read'](ART)
    if (verified(art['ownedNeutral']) != NEUTRAL or verified(art['ownedIdentity']) != BASE['ORIGINAL']
            or verified(art['ownedPoseGuide']) != MOVEMENT / 'front-master.png'):
        raise ValueError('Expected the project-owned neutral and art references')
    front = IO['load_image'](NEUTRAL)
    contract = frozen['resources']
    selection = {'wait': idle(art, contract, front), 'win': win(art, contract, front)}
    _, routes = route_slots()
    items, poses, metrics = [], {}, {}
    for name, path in PATHS.items():
        source = contract[path]
        route = routes[name]
        if (route['nativePath'] != path or route['stockSha256'] != source['sourceSha256']
                or route['framePositions'] != COUNTS[name]):
            raise ValueError(f'{name}: route differs from the captured native action')
        payload, decoded = IO['encode'](source, selection[name])
        if BASE['aliases'](decoded) != REPEATS[name] or BASE['raster_key'](decoded[0]) != BASE['raster_key'](front):
            raise ValueError(f'{name}: authored action changed the documented repeat or neutral class')
        poses[name] = decoded
        metrics[name] = BASE['audit_alpha'](name, source['frames'], decoded)
        folder = HERE / name
        frame_files = [{'index': i, **IO['png_write'](folder / f'native-{i:02}.png', frame, check)}
                       for i, frame in enumerate(decoded)]
        items.append({'nativePath': path, 'sourceSha256': source['sourceSha256'],
                      'typedResource': f"0x{route['typedAssetId']:08x}", 'configuredGate': route['configuredGate'],
                      **IO['write'](folder / Path(path).name, payload, check), 'frames': frame_files})
    image_record = IO['png_write'](HERE / 'native-action-review.png', preview(poses, contract), check)
    report = IO['json_write'](HERE / 'frame-readback.json',
                              {'schemaVersion': 1, 'metrics': metrics, 'sharedFrontNeutralPreserved': True,
                               'sourceFrameRepeatsPreserved': True}, check)
    IO['json_write'](HERE / 'manifest.json', {'schemaVersion': 1, 'roleId': 10,
                      'sourceRegistration': IO['record'](SOURCE), 'artRegistration': IO['record'](ART),
                      'nativeRouteEvidence': IO['record'](ROUTE), 'frameReadback': report, 'preview': image_record,
                      'items': items, 'nativeRuntimeVerified': False, 'userVisualAccepted': False}, check)
    print('Verified original Zhu Bajie wait and win native cloth: 15 positions, one shared front neutral.')
    return items


def verify_client(client, items):
    active = BASE['live_role_routing'](client)
    role10, routes = route_slots()
    if active['role10ActiveCfg']['sha256'] != role10['expectedCfgSha256']:
        raise ValueError('Live role10 binary configuration differs from the native action route')
    columns = active['nativeCfgLayout']['actionColumns']
    values = active['role10ActiveCfg']['nativeClothRow']
    if any(values[columns.index(name)] != routes[name]['configuredGate'] for name in PATHS):
        raise ValueError('Active role10 does not enable the expected wait and win slots')
    packed, _, entries = BASE['package'](client / 'data')
    for item in items:
        path = item['nativePath']
        if ((client / path).exists() or
                IO['digest'](BASE['extract'](packed, entries, path)) not in (item['sourceSha256'], item['sha256'])):
            raise ValueError(f'Unexpected resolve source or loose graphic shadow at {path}')
    print('Verified active Role10 gates, packed resources and absence of loose shadows.')


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--capture', action='store_true')
    cli.add_argument('--verify-source', action='store_true')
    cli.add_argument('--verify-client', type=Path)
    cli.add_argument('--source-only', action='store_true')
    cli.add_argument('--check', action='store_true')
    args = cli.parse_args()
    if args.capture:
        IO['json_write'](SOURCE, capture(), args.check)
    frozen = IO['read'](SOURCE)
    if args.verify_source and capture() != frozen:
        raise ValueError('Frozen native wait and win source contracts changed')
    if not args.source_only:
        results = export(frozen, args.check)
        if args.verify_client:
            verify_client(args.verify_client.resolve(), results)
