"""Replay the active Lin Chong layers and registered travel backpack hooks."""

import argparse
import json
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageDraw, ImageFilter


HERE = Path(__file__).resolve().parent
PILOTS = HERE.parent
STACK = runpy.run_path(str(PILOTS / 'classics-lin-private-body-motion-v1/verify-stack.py'))
BODY, IO, NATIVE = (STACK[key] for key in ('BUILD', 'IO', 'NATIVE'))
ROOT = BODY['ROOT']
ROLE_ART = PILOTS / 'classics-lin-native-locomotion-v1/manifest.json'
BAG_ART = ROOT / 'assets/native-client-world/spring-native-travel-backpack-motion-v1/manifest.json'
CATALOG = ROOT / 'references/qqtang-item-data/catalog.json'
REF = ROOT / '.artifacts/reference-inputs'
ACTOR_SIZE = (100, 100)
FACINGS = BODY['FACINGS']
LAYER = 'npack'
SIDE = {'right', 'left'}
TORSO = ('body', 'cloth')


def native_records(exe, cfg, layer_ini, layer_cfg):
    names, _ = BODY['static_routes'](exe)
    pointer = BODY['BINARY']['u32']
    read = BODY['BINARY']['pe_reader'](exe)
    layer_index = names.index(LAYER)
    dispatch = pointer(read(0x426BC1 + layer_index * 4, 4))
    if layer_index != 15 or read(dispatch + 8, 2) != b'\x6a\x19':
        raise ValueError('Expected the compiled npack layer and typed world resource')
    contents = IO['read'](ROLE_ART)
    data = BODY['COMPOSITE']['checked_file'](contents['configuration']).read_bytes()
    if cfg != data:
        raise ValueError('Active Role15 CFG does not equal the installed original binding')
    config = BODY['COMPOSITE']['parse_ini'](layer_ini)
    order = STACK['layering'](exe, layer_ini, layer_cfg)
    z = {}
    for action in ('stand', 'walk'):
        z[action] = {}
        for facing, section in zip(FACINGS, STACK['Z_NAMES'], strict=True):
            layers = order[action][facing] + [LAYER]
            source_z = {layer: config.getint(action, f'{layer}_z_{section}') for layer in layers}
            if len(set(source_z.values())) != len(layers):
                raise ValueError('Unexpected ambiguous layer order')
            z[action][facing] = sorted(source_z, key=source_z.__getitem__)
            binary_z = pointer(layer_cfg, (STACK['Z_GROUPS'][section] * 114 + layer_index * 6 + (action == 'walk')) * 4)
            if binary_z != source_z[LAYER]:
                raise ValueError('Backpack INI/CFG sort differs')
    return z


def checked_dimg(raw, count):
    metadata, _ = NATIVE['inspect_native'](raw, metadata_only=True)
    images, frames = BODY['read_frames'](raw)
    if (metadata['declaredCanvas'], metadata['directions'], len(images)) != ([100, 100], 4, count):
        raise ValueError('Unexpected original actor canvas or direction group')
    for image, frame in zip(images, frames, strict=True):
        x, y = frame['frameOffset']
        if not (0 <= x <= 100 - image.width and 0 <= y <= 100 - image.height):
            raise ValueError('Decoded imagery exceeds its native 100×100 actor canvas')
    return [(image, tuple(frame['frameOffset'])) for image, frame in zip(images, frames, strict=True)]


def unpack(package, index, path):
    return NATIVE['reader'].unpack_resource(package, index[path])[0]


def actor_layers(client, original_data):
    baseline_index, baseline_pack = original_data
    current_pack = (client / 'data/object.pkg').read_bytes()
    current_index = BODY['indexed_paths']((client / 'data/object.idx').read_bytes(), len(current_pack))
    frames = {}
    for item in IO['read'](ROLE_ART)['items']:
        path = item['nativePath']
        archived = unpack(baseline_pack, baseline_index, item['sourcePath'])
        live = unpack(current_pack, current_index, path)
        if (client / path).exists() or IO['digest'](live) != item['sha256'] or IO['digest'](archived) != item['sourceSha256']:
            raise ValueError(f'Active or original role layer differs: {path}')
        layer = path.split('/')[1]
        action = 'stand' if path.endswith('_stand.img') else 'walk'
        count = 4 if action == 'stand' else 24
        frames[layer, action] = {'stock': checked_dimg(archived, count), 'active': checked_dimg(live, count)}
    return frames, current_index


def bag_layers(archive, client, active_index):
    catalog = IO['read'](CATALOG)
    table = archive.read(catalog['sourceMember'])
    if IO['digest'](table) != catalog['sourceMemberSha256']:
        raise ValueError('Pinned wardrobe registration changed')
    registered = {item['item_id']: item for item in json.loads(table)['items']}
    planned = {item['nativePath']: item for item in IO['read'](BAG_ART)['items']}
    fit_manifest = HERE / 'fit-manifest.json'
    successors = {item['nativePath']: item['sha256'] for item in IO['read'](fit_manifest)['items']} if fit_manifest.is_file() else {}
    source = IO['read'](BAG_ART)['sourceGeometry']
    geometry = IO['read'](BODY['COMPOSITE']['checked_file'](source))
    for item in geometry['items']:
        ident, resource = item['itemId'], item['resourceId']
        actual = registered[ident]
        if (actual['category'], actual['resource_id']) != (LAYER, resource):
            raise ValueError(f'Wardrobe-to-world item registration differs at {ident}')
        frames, paths = {}, {}
        for action, path in zip(('stand', 'walk'), item['nativePaths'], strict=True):
            donor = planned[path]
            baseline = BODY['COMPOSITE']['checked_file'](donor).read_bytes()
            live = (client / path).read_bytes()
            archived = archive.read(BODY['PREFIX'] + path)
            if (path not in actual['installed_files'] or path in active_index
                    or IO['digest'](archived) != donor['sourceSha256']
                    or IO['digest'](live) not in {donor['sha256'], successors.get(path)}):
                raise ValueError(f'Active or original wardrobe registration differs: {path}')
            paths[action] = path
            frames[action] = {'stock': checked_dimg(archived, 24), 'active': checked_dimg(baseline, 24)}
        yield {'itemId': ident, 'resourceId': resource, 'label': item['label'],
               'catalogName': actual['name'], 'paths': paths}, frames


def mask(image, position, threshold):
    pixels = Image.new('L', ACTOR_SIZE)
    pixels.paste(image.getchannel('A').point(lambda value: 255 if value >= threshold else 0), position)
    return pixels


def overlap(a, b):
    return ImageChops.multiply(a, b).histogram()[255]


def distance(a, b):
    """Chebyshev pixel distance, with zero for an actual intersection."""
    if not a.getbbox() or not b.getbbox():
        raise ValueError('Anchor comparison needs nonempty masks')
    for step in range(101):
        if overlap(a, b):
            return step
        a = a.filter(ImageFilter.MaxFilter(3))
    raise AssertionError('Separated masks exceed actor canvas')


def measurements(layers, ordered):
    bag_image, bag_xy = layers[LAYER]
    window = Image.new('L', ACTOR_SIZE)
    left, top = bag_xy
    ImageDraw.Draw(window).rectangle((left, top, left + bag_image.width - 1, top + bag_image.height - 1), fill=255)
    measures = {}
    for alpha in (32, 128):
        masks = {layer: mask(*value, alpha) for layer, value in layers.items()}
        torso = ImageChops.lighter(*(masks[layer] for layer in TORSO))
        head = ImageChops.lighter(masks['face'], ImageChops.lighter(masks['hair'], masks['head']))
        bag = masks[LAYER]
        front_of_body = ordered.index(LAYER) > ordered.index('cloth')
        after = Image.new('L', ACTOR_SIZE)
        for layer in ordered[ordered.index(LAYER) + 1:]:
            after = ImageChops.lighter(after, masks[layer])
        measures[f'alpha{alpha}'] = {
            'torsoOverlapPixels': overlap(bag, torso),
            'torsoPixelDistance': distance(bag, torso),
            'nativeWindowTorsoPixelDistance': distance(window, torso),
            'backpackVisiblePixels': bag.histogram()[255] - overlap(bag, after),
            'backpackOccludedByHigherLayersPixels': overlap(bag, after),
            'headCoveredByBackpackPixels': overlap(bag, head) if ordered.index(LAYER) > ordered.index('hair') else 0,
            'torsoVisiblePixels': torso.histogram()[255] - (overlap(bag, torso) if front_of_body else 0),
        }
    return {'nativeBackpackOffset': list(bag_xy), 'nativeBackpackWindow': list(bag_image.size), **measures}


def compose(layers, order):
    output = Image.new('RGBA', ACTOR_SIZE)
    for layer in order:
        output.alpha_composite(*layers[layer])
    return output


def replay(actor, bag, order):
    positions, stills = [], {}
    for action in ('stand', 'walk'):
        for direction, facing in enumerate(FACINGS):
            z = order[action][facing]
            for phase in range(6):
                bag_index = direction * 6 + phase
                actor_index = direction if action == 'stand' else bag_index
                row = {'action': action, 'facing': facing, 'actorSlot': actor_index, 'backpackSlot': bag_index}
                for state in ('stock', 'active'):
                    layers = {layer: actor[layer, action][state][actor_index] for layer in STACK['LAYERS']}
                    layers[LAYER] = bag[action][state][bag_index]
                    row[state] = measurements(layers, z)
                if action == 'stand' and phase == 0:
                    stills[facing] = (compose(layers, z), row)
                positions.append(row)
    return positions, stills


def summary(rows):
    sides = [row for row in rows if row['facing'] in SIDE]
    result = {}
    for state in ('stock', 'active'):
        result[state] = {}
        for alpha in ('alpha32', 'alpha128'):
            m = [row[state][alpha] for row in sides]
            result[state][alpha] = {
                'detachedSidePositions': sum(point['torsoPixelDistance'] > 1 for point in m),
                'distances': sorted({point['torsoPixelDistance'] for point in m}),
                'nativeWindowsTooFarForContact': sum(point['nativeWindowTorsoPixelDistance'] > 1 for point in m),
            }
    return result


def contact_sheet(rows):
    width, height = 192, 172
    sheet = Image.new('RGB', (4 * width, len(rows) * height), '#26362f')
    lettering = ImageDraw.Draw(sheet)
    for row, (item, facings) in enumerate(rows):
        for direction, facing in enumerate(FACINGS):
            x, y = direction * width, row * height
            actor, details = facings[facing]
            source = actor.crop((4, 22, 96, 86)).resize((184, 128), Image.Resampling.NEAREST)
            sheet.paste(source, (x + 4, y + 4), source)
            a, b = (details['active'][key] for key in ('alpha32', 'alpha128'))
            grade = '#ffd19b' if a['torsoPixelDistance'] > 1 else '#d8e9cf'
            lettering.text((x + 8, y + 136), f'{item}  {facing}', fill='#f2e2bd')
            lettering.text((x + 8, y + 154), f'Torso distance A32/A128  {a["torsoPixelDistance"]}/{b["torsoPixelDistance"]} px',
                           fill=grade)
    return sheet


def capture(client):
    cfg = (client / BODY['ROLE_CFG']).read_bytes()
    z_ini = (client / STACK['Z_INI']).read_bytes()
    z_cfg = (client / STACK['Z_CFG']).read_bytes()
    exe = (client / 'Client.exe').read_bytes()
    order = native_records(exe, cfg, z_ini, z_cfg)
    stock_pack = (REF / 'object.pkg').read_bytes()
    stock_index = BODY['indexed_paths']((REF / 'object.idx').read_bytes(), len(stock_pack))
    actor, current_index = actor_layers(client, (stock_index, stock_pack))
    rows, gallery = [], []
    with ZipFile(BODY['ARCHIVE']) as archive:
        for data, bag in bag_layers(archive, client, current_index):
            checks, stills = replay(actor, bag, order)
            rows.append({**data, 'summary': summary(checks), 'poses': checks})
            gallery.append((data['itemId'], stills))
    audit = {'schemaVersion': 1, 'roleId': 15, 'nativeEquipmentSlot': 15, 'nativeResourceType': 25,
             'nativeClientSha256': IO['digest'](exe), 'roleCfgSha256': IO['digest'](cfg),
             'layerCfgSha256': IO['digest'](z_cfg), 'roleArt': IO['record'](ROLE_ART), 'equipmentArt': IO['record'](BAG_ART),
             'layerOrder': order, 'runtimeVerified': False, 'userVisualAccepted': False, 'items': rows}
    return audit, gallery


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--client', required=True, type=Path)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    audit, gallery = capture(args.client.resolve())
    audit['annotatedPreview'] = IO['png_write'](HERE / 'equipped-travel-anchor-review.png', contact_sheet(gallery), args.check)
    IO['json_write'](HERE / 'travel-anchor-evidence.json', audit, args.check)
    for row in audit['items']:
        print(row['itemId'], row['summary'])
    print('288 equipped Role15 positions replayed from active resources with aligned native stock comparisons.')


if __name__ == '__main__':
    main()
