"""Build Lin Chong's role-exclusive standing and six-beat walking banks."""

import argparse
from collections import defaultdict
import json
from pathlib import Path
import re
import runpy
import struct
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageEnhance


HERE = Path(__file__).resolve().parent
PILOTS = HERE.parent
ROOT = HERE.parents[3]
COMPOSITE = runpy.run_path(str(PILOTS / 'classics-lin-composite-v4/prepare.py'))
BINARY = runpy.run_path(str(PILOTS / 'classics-native-cloth-action-routing-v1/prepare.py'))
IO = COMPOSITE['io']
NATIVE = IO['NATIVE']
PREFIX, ARCHIVE = BINARY['PREFIX'], BINARY['ARCHIVE']
ROLE, BASE_ID = 15, 11501
PLAYER_DIR = 'object/player'
ROLE_INI, ROLE_CFG = f'{PLAYER_DIR}/player15.ini', f'{PLAYER_DIR}/player15.cfg'
REGISTRATION = HERE / 'source-registration.json'
LAYERS = {'head': (4, 12, 1), 'body': (12, 21, 1), 'foot': (18, 29, 2)}
LOCOMOTION = ('stand', 'walk')
ACTIONS = BINARY['ACTIONS']
ACTION_IDS = BINARY['ACTION_IDS']
FACINGS = ('right', 'back', 'left', 'front')
SOURCE_FACINGS = ('e', 'n', 'w', 's')
ORIGINAL_RUN = ROOT / 'assets/characters/classics-independent-run-v2/lin-chong'
STAND_MANIFEST = PILOTS / 'classics-lin-composite-v4/manifest.json'
SCALE = 6

# Samples isolate the toepiece and gilded seams from the original planted foot.
# A second independently posed boot shares this texture within each heading.
BOOT_EDGE = {
    'e': ((148, 200), (151, 192), (171, 185), (176, 190), (179, 199),
          (190, 203), (193, 211), (187, 220), (156, 221), (149, 215)),
    'n': ((131, 193), (151, 189), (154, 205), (154, 224),
          (146, 225), (127, 224), (128, 213)),
    'w': ((87, 191), (104, 187), (110, 194), (106, 206), (104, 215),
          (96, 219), (72, 219), (70, 211), (74, 204), (82, 200)),
    's': ((137, 190), (156, 187), (160, 193), (165, 216),
          (162, 224), (147, 225), (136, 222), (135, 215)),
}
# In each of the two steps, compression gives way to a push and a pass.
# Slot 0/3 uses a central plant and 1/4 extends ahead of the body.
SIDE_STRIDE = ((2.5, 0.5), (6.0, 3.4), (4.0, 5.4))
FRONT_LIFT = ((0.0, 1.8), (0.0, 3.0), (1.3, 0.0))
BODY_SWAY = (0, 0.55, 1.22, 0, -0.55, -1.22)
BODY_LIFT = (0, 0.18, -0.52, 0, 0.18, -0.52)


def native_path(layer, action, bank=BASE_ID):
    return f'object/{layer}/{layer}{bank}_{action}.img'


def indexed_paths(index, package_size):
    entries = NATIVE['reader'].parse_index(index, package_size)['entries']
    return {entry['path'].replace('\\', '/').lower(): entry for entry in entries}


def config_cells(ini, names):
    data = COMPOSITE['parse_ini'](ini)
    cells = [data.getint(action, name, fallback=0) for name in names for action in ACTIONS]
    if data['cry'] != data['lose'] or len(cells) != 133:
        raise ValueError('Role15 action aliases or dimensions changed')
    return cells


def config_delta(cells):
    revised = cells.copy()
    change = []
    for layer, (layer_index, _, old) in LAYERS.items():
        for action in LOCOMOTION:
            slot = ACTIONS.index(action)
            offset = layer_index * len(ACTIONS) + slot
            if cells[offset] != old:
                raise ValueError(f'Role15 changed its original {layer} {action} binding')
            revised[offset] = BASE_ID
            change.append({'layer': layer, 'action': action, 'wordIndex': offset, 'byteOffset': offset * 4,
                           'before': old, 'after': BASE_ID})
    return revised, change


def static_routes(exe):
    BINARY['check_binary'](exe)
    read, value = BINARY['pe_reader'](exe), BINARY['u32']

    def pointer(address):
        return value(read(address, 4))

    def label(address):
        if read(address, 1) != b'\xb8':
            raise ValueError('Compiled label dispatch changed')
        return read(pointer(address + 1), 20).split(b'\0')[0].decode('ascii')

    if read(0x44894C, 7) != bytes.fromhex('ff248dfb894400') or read(0x447784, 7) != bytes.fromhex('ff2485c9784400'):
        raise ValueError('Compiled player layers or typed path names changed')
    if read(0x424597, 4) != bytes.fromhex('837dec13') or read(0x4245E4, 4) != bytes.fromhex('837dec14'):
        raise ValueError('Ordinary actor layer registration no longer covers indices 0–18')
    if read(0x425417, 6) != bytes.fromhex('81e1ffff0000') or read(0x425425, 3) != bytes.fromhex('83e27f'):
        raise ValueError('Native item or ordinary action encoding changed')
    names = [label(pointer(0x4489FB + slot * 4)) for slot in range(19)]
    ini_actions = struct.unpack('<7I', read(0x7DB120, 28))
    if ini_actions != ACTION_IDS:
        raise ValueError('Compiled text CFG actions differ from runtime actions')
    routes = []
    for layer, (layer_index, resource_type, shared_id) in LAYERS.items():
        dispatch = pointer(0x426BC1 + layer_index * 4)
        variant = read(0x447FCE + resource_type - 1, 1)[0]
        typed_label = label(pointer(0x4478C9 + (resource_type - 1) * 4))
        if (names[layer_index] != layer or read(dispatch + 8, 2) != bytes((0x6A, resource_type))
                or typed_label != layer or pointer(0x447FAA + variant * 4) != 0x447CFC):
            raise ValueError(f'Typed layer bank changed: {layer}')
        for action in LOCOMOTION:
            action_id = ACTION_IDS[ACTIONS.index(action)]
            routes.append({'layer': layer, 'layerIndex': layer_index, 'dispatchAddress': hex(dispatch),
                           'resourceType': resource_type, 'action': action, 'actionId': action_id,
                           'typedAssetId': resource_type << 24 | BASE_ID << 8 | action_id,
                           'frameTemplateOnly': native_path(layer, action, shared_id),
                           'candidateNativePath': native_path(layer, action)})
    return names, routes


def capture():
    with ZipFile(ARCHIVE) as archive:
        program = archive.read(PREFIX + 'Client.exe')
        names, routes = static_routes(program)
        source_index = archive.read(PREFIX + 'data/object.idx')
        source_size = archive.getinfo(PREFIX + 'data/object.pkg').file_size
        paths = indexed_paths(source_index, source_size)
        members = {name[len(PREFIX):].lower(): name for name in archive.namelist() if name.startswith(PREFIX)}
        consumers = defaultdict(list)
        roles = set()
        for name, member in members.items():
            match = re.fullmatch(f'{PLAYER_DIR}/player(\\d+)\\.(ini|cfg)', name)
            if not match:
                continue
            role, kind = int(match[1]), match[2]
            if kind == 'ini':
                data = COMPOSITE['parse_ini'](archive.read(member))
                roles.add(role)
                configs = ((layer, mode, data.getint(mode, layer, fallback=0)) for layer in LAYERS for mode in LOCOMOTION)
            else:
                raw = archive.read(member)
                values = struct.unpack('<133I', raw)
                configs = ((layer, mode, values[index * 7 + ACTIONS.index(mode)])
                           for layer, (index, _, _) in LAYERS.items() for mode in LOCOMOTION)
            for layer, action, value in configs:
                if value:
                    consumers[(layer, action, value)].append({'role': role, 'kind': kind})
        source_ini = archive.read(PREFIX + ROLE_INI)
    if (IO['digest'](source_ini) != COMPOSITE['ROLE_SHA'] or len(roles) != 109
            or IO['digest'](source_index) != BINARY['SOURCE_INDEX_SHA'] or ROLE_CFG in members):
        raise ValueError('Pinned original role, CFG precedence or package changed')
    shared = []
    for route in routes:
        path = route['candidateNativePath']
        layer, action = route['layer'], route['action']
        if any(key in paths or key in members for key in (path, path.removesuffix('.img') + '_m.img')):
            raise ValueError(f'Candidate path conflicts with a stock asset: {path}')
        if (layer, action, BASE_ID) in consumers or route['frameTemplateOnly'] not in paths:
            raise ValueError(f'Candidate already used or native frame template missing: {path}')
        shared.append({'layer': layer, 'action': action,
                       'originalConsumers': consumers[(layer, action, LAYERS[layer][2])]})
    cells = config_cells(source_ini, names)
    revised, changes = config_delta(cells)
    frames = IO['capture']([route['frameTemplateOnly'] for route in routes])
    if frames['sourceIndexSha256'] != IO['digest'](source_index):
        raise ValueError('Extracted object index differs from the pinned archive')
    if any((frames['resources'][row['frameTemplateOnly']]['directionCount'],
            frames['resources'][row['frameTemplateOnly']]['frameCount']) !=
           (4, 4 if row['action'] == 'stand' else 24) for row in routes):
        raise ValueError('Native direction or walking slot count changed')
    return {**frames, 'routes': routes, 'sourceClientSha256': BINARY['EXE_SHA'],
            'roleIniSha256': IO['digest'](source_ini), 'stockRoleIniCount': len(roles), 'sharedConsumers': shared,
            'sourceRoleCells': cells, 'changedCells': changes, 'candidateRoleCells': revised}


def boot_texture(facing):
    source = ORIGINAL_RUN / f'{facing}.png'
    boot = IO['load_image'](source)
    mask = Image.new('L', boot.size)
    ImageDraw.Draw(mask).polygon(BOOT_EDGE[facing], fill=255)
    boot.putalpha(Image.composite(boot.getchannel('A'), Image.new('L', boot.size), mask))
    art = boot.crop(boot.getbbox())
    return art.convert('RGBa'), IO['record'](source)


def crop_placed(art, source, target, sway, lift):
    x, y = source['offset']
    width, height = source['size']
    layer = Image.new('RGBa', (100 * SCALE, 100 * SCALE))
    layer.paste(art.convert('RGBa').resize((width * SCALE, height * SCALE), Image.Resampling.LANCZOS),
                (x * SCALE, y * SCALE))
    altered = layer.transform(layer.size, Image.Transform.AFFINE,
                              (1, -sway / height, (sway * y / height) * SCALE, 0, 1, -lift * SCALE),
                              resample=Image.Resampling.BICUBIC)
    x, y = target['offset']
    width, height = target['size']
    return altered.crop((x * SCALE, y * SCALE, (x + width) * SCALE, (y + height) * SCALE)).resize(
        (width, height), Image.Resampling.LANCZOS).convert('RGBA')


def place_boot(scene, texture, center, floor, width, height, angle, shade):
    # RGBa keeps clean transparent fringes across the subpixel pose.
    boot = texture.resize((round(width * SCALE), round(height * SCALE)), Image.Resampling.LANCZOS)
    if angle:
        boot = boot.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)
    boot = boot.crop(boot.getbbox())
    art = boot.convert('RGBA')
    if shade < 1:
        art = ImageEnhance.Brightness(art).enhance(shade)
    x = round(center * SCALE - art.width / 2)
    y = round(floor * SCALE - art.height)
    scene.alpha_composite(art, (x, y))


def boot_placements(facing, phase, frame):
    width, height = frame['size']
    left, top = frame['offset']
    center = min(left + width - 6, max(left + 6, 50))
    side = facing in ('e', 'w')
    step = phase % 3
    first_plant = phase < 3
    if side:
        direction = 1 if facing == 'e' else -1
        lead, follow = SIDE_STRIDE[step]
        if not first_plant:
            follow += 0.6
            lead -= 0.15
        lift = (1.35, 2.25, 2.8)[step]
        floor = min(top + height - 0.3, 81)
        rear = (center - follow * direction, floor - lift, 5.8, 6.0, -direction * (8 + 6 * step), 0.66)
        front = (center + lead * direction, floor, 6.7, 6.9, direction * (0, 3, 7)[step], 1)
    else:
        base = -1 if first_plant else 1
        lead_lift, follow_lift = FRONT_LIFT[step]
        floor = min(top + height - 0.3, 81.6 if facing == 's' else 81.2)
        spread = (3.4, 3.6, 2.9)[step]
        rear = (center - spread * base, floor - follow_lift, 4.9, 6.4, -base * 9, 0.70)
        front = (center + spread * base, floor - lead_lift, 5.8, 7.1, base * 5, 1)
    return rear, front


def gait_trousers(placements):
    canvas = Image.new('RGBA', (100 * SCALE, 100 * SCALE))
    ink = ImageDraw.Draw(canvas)
    for (x, floor, _, height, _, shade) in placements:
        hip = 50 + (x - 50) * 0.38
        ankle = floor - height * 0.44
        knee = (hip + x) / 2
        points = tuple((round(vx * SCALE), round(vy * SCALE))
                       for vx, vy in ((hip, 71.25), (knee, min(ankle, 73.9)), (x, ankle)))
        base = (25, 26, 38, 235) if shade < 1 else (34, 34, 49, 247)
        ink.line(points, fill=base, width=round((2.9 + shade) * SCALE), joint='curve')
        ink.line(tuple((vx - SCALE // 2, vy) for vx, vy in points), fill=(54, 51, 65, 202), width=SCALE)
    return canvas


def extract_window(scene, frame):
    left, top = frame['offset']
    width, height = frame['size']
    return scene.crop((left * SCALE, top * SCALE, (left + width) * SCALE, (top + height) * SCALE)).resize(
        (width, height), Image.Resampling.LANCZOS)


def walking_feet(texture, facing, phase, frame):
    placements = boot_placements(facing, phase, frame)
    scene = gait_trousers(placements)
    for placement in placements:
        place_boot(scene, texture, *placement)
    return extract_window(scene, frame)


def standing_art(path):
    groups = IO['read'](STAND_MANIFEST)['unboundResources']
    entry, = [item for item in groups if item['layer'] == path['layer']]
    if entry['frameTemplateOnly'] != path['frameTemplateOnly'] or entry['nativePath'] is not None:
        raise ValueError('Standing source did not remain the existing registered original')
    return entry


def read_frames(raw):
    metadata, _ = NATIVE['inspect_native'](raw, metadata_only=True)
    frames = IO['frame_data'](metadata)
    return [NATIVE['decode_native_frame'](raw, frame) for frame in frames], frames


def render_all(registration, check):
    images, metadata, items = {}, {}, []
    sources = {layer: standing_art(route) for route in registration['routes']
               if route['action'] == 'stand' for layer in (route['layer'],)}
    for route in registration['routes']:
        layer, action = route['layer'], route['action']
        entry = sources[layer]
        original = COMPOSITE['checked_file'](entry['native']).read_bytes()
        standing, _ = read_frames(original)
        template = registration['resources'][route['frameTemplateOnly']]
        frames = template['frames']
        inputs = []
        if action == 'stand':
            native, decoded = original, standing
            sources_for_frames = frames
        else:
            stand_template = registration['resources'][entry['frameTemplateOnly']]
            raw_images = {}
            for direction, facing in enumerate(SOURCE_FACINGS):
                if layer == 'foot':
                    texture, file = boot_texture(facing)
                    inputs.append(file)
                for phase in range(6):
                    index = direction * 6 + phase
                    target = frames[index]
                    if layer == 'foot':
                        raw_images[index] = walking_feet(texture, facing, phase, target)
                    else:
                        factor = 0.24 if layer == 'head' else 1
                        raw_images[index] = crop_placed(standing[direction], stand_template['frames'][direction],
                                                        target, factor * BODY_SWAY[phase], factor * BODY_LIFT[phase])
            native, decoded = IO['encode'](template, raw_images)
            sources_for_frames = frames
        decoded_again, packed = read_frames(native)
        if (IO['framing'](native, packed) != template['framing'] or
                [image.tobytes() for image in decoded_again] != [image.tobytes() for image in decoded]):
            raise ValueError(f'Native framing or walked pixel readback changed for {layer} {action}')
        pixels = [IO['measure'](image) for image in decoded]
        if any(value['32']['visiblePixels'] < 12 for value in pixels):
            raise ValueError(f'An original motion frame loses its read at native size: {layer} {action}')
        if action == 'walk':
            for facing, index in zip(FACINGS, range(0, 24, 6), strict=True):
                if len({IO['digest'](image.tobytes()) for image in decoded[index:index + 6]}) < 4:
                    raise ValueError(f'Motion is not distinct for {layer} {facing}')
        if layer == 'foot' and action == 'walk':
            for image, frame in zip(decoded, frames, strict=True):
                bounds = IO['alpha'](image, 32)['bounds']
                if not 79 <= frame['offset'][1] + bounds[3] <= 82:
                    raise ValueError(f'Lost planted contact in boot slot {frame["index"]}')
        destination = HERE / 'candidate' / route['candidateNativePath']
        item = IO['write'](destination, native, check)
        items.append({**route, 'candidate': item, 'originalStandingArt': entry['native'], 'paintedBootSamples': inputs,
                      'frameStats': pixels})
        images[layer, action] = decoded
        metadata[layer, action] = sources_for_frames
    return items, images, metadata


def draw_review(images, metadata):
    review = Image.new('RGB', (7 * 148, 4 * 120), '#23332e')
    labels = ImageDraw.Draw(review)
    for direction, facing in enumerate(FACINGS):
        for position in range(7):
            action = 'stand' if position == 0 else 'walk'
            index = direction if position == 0 else direction * 6 + position - 1
            actor = Image.new('RGBA', (100, 100))
            for layer in ('foot', 'body', 'head'):
                actor.alpha_composite(images[layer, action][index], tuple(metadata[layer, action][index]['offset']))
            tile = actor.crop((25, 23, 75, 87)).resize((75, 96), Image.Resampling.NEAREST)
            x, y = position * 148, direction * 120
            review.paste(tile, (x + 33, y + 4), tile)
            labels.line((x + 34, y + 93, x + 106, y + 93), fill='#52675c')
            labels.text((x + 10, y + 101), f'{facing} {action if position == 0 else position}', fill='#eadbbb')
    return review


def verify_client(client, registration):
    if (IO['digest']((client / 'Client.exe').read_bytes()) != registration['sourceClientSha256']
            or IO['digest']((client / ROLE_INI).read_bytes()) != registration['roleIniSha256']
            or (client / ROLE_CFG).exists()):
        raise ValueError('Active platform executable or Role15 config is not the audited pre-install state')
    idx = (client / 'data/object.idx').read_bytes()
    package = (client / 'data/object.pkg').read_bytes()
    paths = indexed_paths(idx, len(package))
    for row in registration['routes']:
        candidate, shared = row['candidateNativePath'], row['frameTemplateOnly']
        if any(path in paths or (client / path).exists() for path in (candidate, candidate.removesuffix('.img') + '_m.img')):
            raise ValueError(f'Active client already resolves candidate art: {candidate}')
        old = NATIVE['reader'].unpack_resource(package, paths[shared])[0]
        if (client / shared).exists() or IO['digest'](old) != registration['resources'][shared]['sourceSha256']:
            raise ValueError(f'Active shared art differs for {shared}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--verify-source', action='store_true')
    parser.add_argument('--verify-client', type=Path)
    args = parser.parse_args()
    if args.verify_source or not args.check:
        source = capture()
        IO['json_write'](REGISTRATION, source, args.check)
    else:
        source = IO['read'](REGISTRATION)
    cells, delta = config_delta(source['sourceRoleCells'])
    if cells != source['candidateRoleCells'] or delta != source['changedCells']:
        raise ValueError('Role15 binding differs from the declared six role-exclusive cells')
    if args.verify_client:
        verify_client(args.verify_client, source)
    resources, images, metadata = render_all(source, args.check)
    role_cfg = IO['write'](HERE / 'candidate' / ROLE_CFG, struct.pack('<133I', *cells), args.check)
    preview = IO['png_write'](HERE / 'native-body-motion-preview.png', draw_review(images, metadata), args.check)
    manifest = {'schemaVersion': 1, 'roleId': ROLE, 'bodyBankId': BASE_ID, 'artScope': 'private base layers',
                'releaseState': 'offline-candidate', 'runtimeVerified': False, 'source': IO['record'](REGISTRATION),
                'config': role_cfg, 'changedCells': delta, 'resources': resources, 'preview': preview}
    IO['json_write'](HERE / 'manifest.json', manifest, args.check)
    print('Role15 private base layers: 6 banks, 84 decoded original frame positions, 6 role-local CFG changes.')


if __name__ == '__main__':
    main()
