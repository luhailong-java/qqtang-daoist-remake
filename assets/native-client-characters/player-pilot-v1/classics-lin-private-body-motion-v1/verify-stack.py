"""Measure stock visibility after each proposed Role15 layer combination."""

import argparse
from pathlib import Path
import runpy
import struct
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageDraw


HERE = Path(__file__).resolve().parent
BUILD = runpy.run_path(str(HERE / 'prepare.py'))
IO, NATIVE = BUILD['IO'], BUILD['NATIVE']
PILOTS, ARCHIVE, PREFIX = BUILD['PILOTS'], BUILD['ARCHIVE'], BUILD['PREFIX']
FACINGS = BUILD['FACINGS']
Z_NAMES = ('right', 'up', 'left', 'down')
Z_GROUPS = {'up': 0, 'down': 1, 'left': 2, 'right': 2}
Z_INI, Z_CFG = 'object/player/player_z.ini', 'object/player/player_z.cfg'
PRIMARY = ('head', 'body', 'foot')
OVERLAYS = ('hair', 'face', 'mouth', 'cloth', 'leg')
LAYERS = PRIMARY + OVERLAYS


def visible_alpha(stack, ordered):
    visibility = Image.new('L', (100, 100), 255)
    remaining = Image.new('L', (100, 100))
    sources = {}
    for layer in reversed(ordered):
        pixels, offset, owned = stack[layer]
        alpha = Image.new('L', (100, 100))
        alpha.paste(pixels.getchannel('A'), tuple(offset))
        drawn = ImageChops.multiply(visibility, alpha)
        sources[layer] = sum(drawn.histogram()[32:])
        if not owned:
            remaining = ImageChops.add(remaining, drawn)
        visibility = ImageChops.multiply(visibility, ImageChops.invert(alpha))
    return {'stockVisibleAlpha32': sum(remaining.histogram()[32:]), 'perLayerVisibleAlpha32': sources}


def image_stack(stack, z):
    actor = Image.new('RGBA', (100, 100))
    for layer in z:
        pixels, offset, owned = stack[layer]
        if not owned:
            raise ValueError(f'Review output requires owned artwork in every visible layer: {layer}')
        actor.alpha_composite(pixels, tuple(offset))
    return actor


def frames(payload, owned):
    rasters, metadata = BUILD['read_frames'](payload)
    return [(image, spec['frameOffset'], owned) for image, spec in zip(rasters, metadata, strict=True)]


def checked(path, item):
    payload = path.read_bytes()
    if IO['digest'](payload) != item['sha256']:
        raise ValueError(f'Artwork bytes changed: {path}')
    return payload


def extract_group(name):
    manifest = IO['read'](PILOTS / name / 'manifest.json')
    result = {}
    for item in manifest['items']:
        if item['nativePath'].rsplit('/', 1)[-1].endswith(('_stand.img', '_walk.img')):
            parts = item['nativePath'].split('/')
            layer, action = parts[1], parts[-1].split('_')[-1].split('.')[0]
            result[layer, action] = frames(checked(BUILD['ROOT'] / item['file'], item), True)
    return result


def layering(exe, ini, cfg):
    names, _ = BUILD['static_routes'](exe)
    reader = BUILD['BINARY']['pe_reader'](exe)
    if (reader(0x799588, 29).split(b'\0')[0] != b'./object/player/player_z.cfg'
            or any(reader(va, 4) != b'\x6a\x72\x6a\x04' for va in (0x4533F5, 0x45340D, 0x45342B))
            or reader(0x4533E2, 2) != b'\x75\x0a'):
        raise ValueError('Pinned Z-table direct CFG load or INI fallback changed')
    numbers = struct.unpack('<342I', cfg)
    ini_z = BUILD['COMPOSITE']['parse_ini'](ini)
    results = {}
    for action, slot in (('stand', 0), ('walk', 1)):
        results[action] = {}
        for facing, z_facing in zip(FACINGS, Z_NAMES, strict=True):
            order = {}
            for layer in LAYERS:
                value = numbers[Z_GROUPS[z_facing] * 114 + names.index(layer) * 6 + slot]
                if value != ini_z.getint(action, f'{layer}_z_{z_facing}'):
                    raise ValueError(f'Z CFG and fallback INI disagree for {layer}, {action}, {facing}')
                order[layer] = value
            if len(set(order.values())) != len(LAYERS):
                raise ValueError('The eight active Z layers must have an unambiguous order')
            results[action][facing] = sorted(order, key=order.__getitem__)
    return results


def capture(archive, registration):
    code = archive.read(PREFIX + 'Client.exe')
    z_ini, z_cfg = (archive.read(PREFIX + path) for path in (Z_INI, Z_CFG))
    z_order = layering(code, z_ini, z_cfg)
    idx = archive.read(PREFIX + 'data/object.idx')
    package = archive.read(PREFIX + 'data/object.pkg')
    index = BUILD['indexed_paths'](idx, len(package))
    if IO['digest'](idx) != registration['sourceIndexSha256']:
        raise ValueError('Original index does not match candidate registration')
    if any(path in index for path in (BUILD['ROLE_INI'], BUILD['ROLE_CFG'], Z_INI, Z_CFG)):
        raise ValueError('Unexpected source package shadow of a direct local player config')
    sources = {}
    for layer in LAYERS:
        bank = BUILD['LAYERS'].get(layer, (None, None, 11501))[2]
        for action in BUILD['LOCOMOTION']:
            source = BUILD['native_path'](layer, action, bank)
            native = NATIVE['reader'].unpack_resource(package, index[source])[0]
            sources[layer, action] = frames(native, False)
    return z_order, sources, {Z_INI: IO['digest'](z_ini), Z_CFG: IO['digest'](z_cfg)}


def candidate_layers(manifest):
    result = {}
    for resource in manifest['resources']:
        item = resource['candidate']
        result[resource['layer'], resource['action']] = frames(checked(BUILD['ROOT'] / item['file'], item), True)
    return result


def supplemental_layers():
    crown = extract_group('classics-lin-private-crown-motion-v1')
    face = extract_group('classics-lin-private-face-matte-v1')
    native_stand, _ = BUILD['COMPOSITE']['load_private']()
    costumes = {(layer, 'stand'): frames(native_stand[layer][0].read_bytes(), True) for layer in ('cloth', 'leg')}
    return crown | face, costumes


def compose_check(order, stock, base, head_overlays, standing_costumes, walking_overlays):
    evidence, reviews = [], {}
    for action, stride in (('stand', 1), ('walk', 6)):
        for facing_index, facing in enumerate(FACINGS):
            positions = range(facing_index * stride, (facing_index + 1) * stride)
            z = order[action][facing]
            for position in positions:
                original = {layer: stock[layer, action][position] for layer in LAYERS}
                bare = original | {layer: base[layer, action][position] for layer in PRIMARY}
                held = bare | {layer: head_overlays[layer, action][position] for layer in OVERLAYS
                               if (layer, action) in head_overlays}
                row = {'action': action, 'facing': facing, 'position': position,
                       'baseOnly': visible_alpha(bare, z), 'baseAndOwnedHeadOverlays': visible_alpha(held, z)}
                if action == 'stand':
                    full = held | {layer: standing_costumes[layer, action][position] for layer in ('cloth', 'leg')}
                else:
                    full = held | {layer: walking_overlays[layer, action][position] for layer in ('face', 'mouth', 'cloth', 'leg')}
                row['allOwned'] = visible_alpha(full, z)
                actor = image_stack(full, z)
                boot, boot_offset, _ = full['foot']
                solid_sole_y = boot_offset[1] + IO['alpha'](boot, 128)['bounds'][3] - 1
                row['solidSoleY'] = solid_sole_y
                row['ownedBodyToBoots'] = 79 <= solid_sole_y <= 81 and BUILD['COMPOSITE']['alpha_contact'](
                    actor, (69, solid_sole_y), (40, 62))
                row['ownedHeadToBody'] = BUILD['COMPOSITE']['alpha_contact'](actor, (56, 65), (44, 56))
                reviews[action, position] = actor
                evidence.append(row)
    return evidence, reviews


def standing_board(reviews):
    result = Image.new('RGB', (4 * 180, 238), '#23332e')
    labels = ImageDraw.Draw(result)
    for index, facing in enumerate(FACINGS):
        actor = reviews['stand', index]
        zoomed = actor.crop((25, 22, 75, 84)).resize((150, 186), Image.Resampling.NEAREST)
        result.paste(zoomed, (index * 180 + 15, 20), zoomed)
        labels.text((index * 180 + 19, 212), facing, fill='#eadbbb')
    return result


def locomotion_board(reviews):
    result = Image.new('RGB', (7 * 130, 4 * 162), '#23332e')
    labels = ImageDraw.Draw(result)
    for index, facing in enumerate(FACINGS):
        for phase in range(7):
            key = ('walk', index * 6 + phase - 1) if phase else ('stand', index)
            actor = reviews[key]
            zoomed = actor.crop((25, 21, 75, 87)).resize((100, 132), Image.Resampling.NEAREST)
            x, y = phase * 130, index * 162
            labels.line((x + 6, y + 125, x + 124, y + 125), fill='#41574b')
            result.paste(zoomed, (x + 15, y + 5), zoomed)
            labels.text((x + 9, y + 143), f'{facing} {phase or "stand"}', fill='#eadbbb')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--verify-client', type=Path)
    args = parser.parse_args()
    manifest = IO['read'](HERE / 'manifest.json')
    source = IO['read'](BUILD['REGISTRATION'])
    with ZipFile(ARCHIVE) as archive:
        order, stock, z_files = capture(archive, source)
    if args.verify_client:
        for path, sha in z_files.items():
            if IO['digest']((args.verify_client / path).read_bytes()) != sha:
                raise ValueError(f'Live sort configuration differs: {path}')
    head_overlays, standing_costumes = supplemental_layers()
    walk_dirs = ('classics-lin-private-costume-motion-v1', 'classics-lin-private-face-motion-v1')
    walking_overlays = {key: value for name in walk_dirs for key, value in extract_group(name).items()}
    evidence, reviews = compose_check(order, stock, candidate_layers(manifest), head_overlays, standing_costumes,
                                      walking_overlays)
    gaps = [(row['action'], row['facing'], row['position'], row['ownedHeadToBody'], row['ownedBodyToBoots'])
            for row in evidence if row['allOwned']['stockVisibleAlpha32'] or not row['ownedBodyToBoots']
            or not row['ownedHeadToBody']]
    if gaps:
        raise ValueError(f'The composed owned silhouette has an anatomy gap or a stock overlay: {gaps}')
    proof = {'scope': 'Static pixels and masks composited in the original eight slot order',
             'runtimeVerified': False, 'sourceLayeringFiles': z_files, 'layerOrder': order, 'entries': evidence,
             'ownedStandingPreview': IO['png_write'](HERE / 'owned-role15-standing-preview.png', standing_board(reviews), args.check),
             'ownedLocomotionPreview': IO['png_write'](HERE / 'owned-role15-locomotion-preview.png', locomotion_board(reviews), args.check)}
    IO['json_write'](HERE / 'composition-evidence.json', proof, args.check)
    for action in BUILD['LOCOMOTION']:
        rows = [row for row in evidence if row['action'] == action]
        for key in ('baseOnly', 'baseAndOwnedHeadOverlays'):
            pixels = [row[key]['stockVisibleAlpha32'] for row in rows]
            print(f'{action} {key} stock A32 pixels per frame: {min(pixels)}–{max(pixels)}')
    print('All 28 composed owned positions: zero stock contribution and continuous anatomy.')


if __name__ == '__main__':
    main()
