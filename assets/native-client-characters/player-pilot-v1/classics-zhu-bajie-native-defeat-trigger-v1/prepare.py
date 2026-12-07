"""Build the last three ordinary native cloth actions for the original Zhu Bajie."""

import argparse
from pathlib import Path
import runpy

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
MOVEMENT = HERE.parent / 'classics-zhu-bajie-native-locomotion-v1'
ROUTE = HERE.parent / 'classics-native-cloth-action-routing-v1' / 'routing-evidence.json'
BASE = runpy.run_path(str(MOVEMENT / 'prepare.py'))
IO, NATIVE = BASE['IO'], BASE['NATIVE']
SOURCE = HERE / 'source-registration.json'
ART = HERE / 'art-registration.json'
PATHS = {name: f'object/cloth/cloth11001_{name}.img' for name in ('die', 'lose', 'trigger')}
REPEATS = {'die': [0, 1, 0, 1], 'lose': [0, 1, 0, 1],
           'trigger': [0, 0, 2, 3, 4, 2, 6, 0, 8, 0, 10, 0, 8, 0, 10, 0, 8, 0, 18, 19, 20, 21, 21]}
# Gentle differences in the materials on the face distinguish the original timing classes.
# Body motion remains in the original frame offsets and the authored recovery poses.
TRIGGER_RECIPES = {
    0: (2, 0), 2: (3, 0), 3: (3, 4), 4: (2, 4), 6: (3, -3), 8: (3, 7),
    10: (2, -3), 18: (3, 10), 19: (3, -6), 20: (2, 9), 21: (3, -5),
}


def route_slots():
    evidence = IO['read'](ROUTE)
    role, = [item for item in evidence['items'] if item['roleId'] == 10]
    if role['baseIdFromStand'] != 11001:
        raise ValueError('The audited original role10 cloth bank changed')
    return role, {slot['slot']: slot for slot in role['enabledSlots'] if slot['slot'] in PATHS}


def capture():
    packed, _, entries = BASE['package'](BASE['STOCK'])
    evidence = IO['capture'](list(PATHS.values()))
    raws = []
    for name, path in PATHS.items():
        raw = BASE['extract'](packed, entries, path)
        metadata, _ = NATIVE['inspect_native'](raw, metadata_only=True)
        frames = metadata['frames']
        if ((metadata['version'], metadata['directions'], metadata['declaredCanvas'],
             metadata['frameCount'], metadata['trailingByteLength'])
                != (65536, 1, [85, 85] if name == 'trigger' else [100, 100], len(REPEATS[name]), 0)
                or any(frame['empty'] or frame['pixelMode'] != 3 for frame in frames)):
            raise ValueError(f'{name}: original action framing changed')
        decoded = [NATIVE['decode_native_frame'](raw, frame) for frame in frames]
        if BASE['aliases'](decoded) != REPEATS[name]:
            raise ValueError(f'{name}: original frame classes changed')
        evidence['resources'][path]['rgbaAliases'] = REPEATS[name]
        raws.append(raw)
    if raws[0] != raws[1]:
        raise ValueError('The audited die and lose slots no longer share the exact source bytes')
    return {**evidence, 'schemaVersion': 1, 'roleId': 10, 'facing': 'front',
            'dieAndLoseByteIdentical': True}


def atlas_panels(art):
    if BASE['verified_file'](art['ownedIdentity']) != BASE['ORIGINAL']:
        raise ValueError('Expected the project-owned Zhu Bajie identity')
    if BASE['verified_file'](art['ownedPoseGuide']) != MOVEMENT / 'front-master.png':
        raise ValueError('Expected the project-owned forward motion art')
    BASE['verified_file'](art['prompt'])
    master = IO['load_image'](BASE['verified_file'](art['master']))
    panels = []
    for box in art['crops']:
        image = master.crop(tuple(box))
        matte = image.getchannel('A').point(lambda value: value if value >= 20 else 0)
        if not matte.getbbox():
            raise ValueError('No authored silhouette in action tile')
        image.putalpha(matte)
        panels.append(image.crop(matte.getbbox()))
    if len(panels) != 4:
        raise ValueError('Expected two defeated and two trigger drawings')
    return panels


def resize(image, size):
    return image.convert('RGBa').resize(size, Image.Resampling.LANCZOS).convert('RGBA')


def bezier(control):
    for index in range(65):
        t = index / 64
        p = 1 - t
        weights = (p ** 3, 3 * p * p * t, 3 * p * t * t, t ** 3)
        yield tuple(sum(weight * point[axis] for weight, point in zip(weights, control, strict=True))
                    for axis in (0, 1))


def tears(high, phase, size):
    width, height = size
    pen = ImageDraw.Draw(high)
    # Original pale-jade ribbons flow above the ears and break into small falling droplets.
    curves = (
        ((26, 22), (16, -10), (7, -6), (10, height - 7)),
        ((27, 22), (15, -12), (8, -2), (11, height - 10)),
    )
    points = list(bezier(curves[phase]))
    for mirror in (False, True):
        def position(x, y):
            return ((width - 1 - x if mirror else x) * 4, y * 4)

        track = [position(x, y) for x, y in points]
        pen.line(track, width=(20 if phase == 0 else 24), fill=(143, 201, 200, 247), joint='curve')
        shine = [position(x - 1.2, y - 0.8) for x, y in points[3:-4]]
        pen.line(shine, width=8, fill=(224, 245, 229, 246), joint='curve')
        for x, y, radius in ((9, height-8, 3.5), (6, height-5, 2.5), (2.1, height-2.6, 1.8),
                             (13.8, height-3.2, 2.2), (17, height-5, 1.1), (5, height-12, 1.1)):
            px, py = position(x, y)
            r = radius*4
            pen.ellipse((px-r, py-r, px+r, py+r), fill=(188, 232, 220, 229))


def defeated(panels, slot, phase):
    width, height = slot['size']
    high = Image.new('RGBA', (width * 4, height * 4))
    tears(high, phase, (width, height))
    body_width = 42 if phase == 0 else 44
    body_height = height - 5
    body = resize(panels[phase], (body_width * 4, body_height * 4))
    high.alpha_composite(body, ((width - body_width) * 2, 5 * 4))
    return resize(high, (width, height))


def tint_phase(image, shift):
    if shift == 0:
        return image
    r, g, b, a = image.split()
    # A restrained terracotta blush varies across the recoil beats without moving the matte.
    return Image.merge('RGBA', (
        r.point(lambda value: min(255, max(0, value + shift))),
        g.point(lambda value: min(255, max(0, value - shift // 3))),
        b.point(lambda value: min(255, max(0, value - shift // 2))),
        a,
    ))


def trigger_pose(panels, slot):
    index = slot['index']
    panel, shift = TRIGGER_RECIPES[index]
    width, height = slot['size']
    if index == 21:
        # Last compressed beat has the original narrow solid window with loose floor flecks.
        image = Image.new('RGBA', (width, height))
        image.alpha_composite(resize(panels[panel], (width-5, height)), (3, 0))
    else:
        image = resize(panels[panel], (width, height))
    if panel == 3:
        image.putalpha(image.getchannel('A').point(lambda value: round(255 * (value / 255) ** .58)))
    if index == 21:
        pen = ImageDraw.Draw(image)
        pen.point([(0, 33), (1, 34), (39, 33), (40, 34), (38, 35)], fill=(189, 156, 111, 24))
    return tint_phase(image, shift)


def preview(poses, resources):
    board = Image.new('RGB', (7 * 108, 5 * 107), '#293d38')
    pen = ImageDraw.Draw(board)
    for name, start_row in (('die', 0), ('trigger', 1)):
        for index, art in enumerate(poses[name]):
            row, column = start_row + index // 7, index % 7
            x, y = column * 108, row * 107
            dx, dy = resources[PATHS[name]]['frames'][index]['offset']
            pen.line((x + 5, y + 100, x + 104, y + 100), fill='#557268')
            pen.text((x + 4, y + 3), f'{name} {index:02}', fill='#f5e0ad')
            board.paste(art, (x + dx, y + 12 + dy), art)
    return board


def export(frozen, check):
    art = IO['read'](ART)
    panels = atlas_panels(art)
    resources = frozen['resources']
    role, routes = route_slots()
    die_slots = resources[PATHS['die']]['frames']
    trigger_slots = resources[PATHS['trigger']]['frames']
    die_poses = {phase: defeated(panels, die_slots[phase], phase) for phase in (0, 1)}
    trigger_poses = {index: trigger_pose(panels, trigger_slots[index]) for index in TRIGGER_RECIPES}
    items, poses, metrics = [], {}, {}
    for name, path in PATHS.items():
        source = resources[path]
        route = routes[name]
        if (route['nativePath'] != path or route['stockSha256'] != source['sourceSha256']
                or route['framePositions'] != len(REPEATS[name])):
            raise ValueError(f'{name}: renderer proof differs from the original frame contract')
        canonical = trigger_poses if name == 'trigger' else die_poses
        chosen = {index: canonical[alias] for index, alias in enumerate(REPEATS[name])}
        payload, decoded = IO['encode'](source, chosen)
        if BASE['aliases'](decoded) != REPEATS[name]:
            raise ValueError(f'{name}: authored DIMG changed the original frame classes')
        metrics[name] = BASE['audit_alpha'](name, source['frames'], decoded)
        poses[name] = decoded
        folder = HERE / name
        frames = [{'index': index, **IO['png_write'](folder / f'native-{index:02}.png', image, check)}
                  for index, image in enumerate(decoded)]
        items.append({'nativePath': path, 'sourceSha256': source['sourceSha256'],
                      'typedResource': f'0x{route["typedAssetId"]:08x}', 'configuredGate': route['configuredGate'],
                      **IO['write'](folder / Path(path).name, payload, check), 'frames': frames})
    if items[0]['sha256'] != items[1]['sha256']:
        raise ValueError('The original die/lose aliases diverged')
    board = IO['png_write'](HERE / 'native-action-review.png', preview(poses, resources), check)
    report = IO['json_write'](HERE / 'frame-readback.json',
                             {'schemaVersion': 1, 'metrics': metrics, 'exactFrameClasses': REPEATS,
                              'dieAndLoseByteIdentical': True}, check)
    IO['json_write'](HERE / 'manifest.json',
                     {'schemaVersion': 1, 'roleId': role['roleId'], 'sourceRegistration': IO['record'](SOURCE),
                      'nativeRouteEvidence': IO['record'](ROUTE), 'artRegistration': IO['record'](ART),
                      'frameReadback': report, 'preview': board, 'items': items,
                      'nativeRuntimeVerified': False, 'userVisualAccepted': False}, check)
    print('Verified original Zhu Bajie defeat and trigger artwork for all 31 native frame positions.')
    return items


def verify_client(client, items):
    active = BASE['live_role_routing'](client)
    role, routes = route_slots()
    if active['role10ActiveCfg']['sha256'] != role['expectedCfgSha256']:
        raise ValueError('Live role10 configuration differs from the audited native route')
    columns = active['nativeCfgLayout']['actionColumns']
    values = active['role10ActiveCfg']['nativeClothRow']
    if any(values[columns.index(name)] != routes[name]['configuredGate'] for name in PATHS):
        raise ValueError('An expected native defeat or trigger slot is disabled')
    packed, _, entries = BASE['package'](client / 'data')
    for item in items:
        path = item['nativePath']
        active_sha = IO['digest'](BASE['extract'](packed, entries, path))
        if (client / path).exists() or active_sha not in (item['sourceSha256'], item['sha256']):
            raise ValueError(f'An unexpected packed version or loose shadow was present for {path}')
    print('Verified the active Role10 gates and the three unshadowed packed paths.')


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--capture', action='store_true')
    cli.add_argument('--verify-source', action='store_true')
    cli.add_argument('--verify-client', type=Path)
    cli.add_argument('--check', action='store_true')
    args = cli.parse_args()
    if args.capture:
        IO['json_write'](SOURCE, capture(), args.check)
    frozen = IO['read'](SOURCE)
    if args.verify_source and capture() != frozen:
        raise ValueError('Frozen source contracts changed')
    items = export(frozen, args.check)
    if args.verify_client:
        verify_client(args.verify_client.resolve(), items)
