"""Register the original Wu Song result art in three audited native action paths."""

import argparse
from configparser import RawConfigParser
from pathlib import Path
import re
import runpy
import struct
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
TOOL = runpy.run_path(str(HERE.parent / 'classics-native-defeats-v1/prepare.py'))
ROOT, SOURCE, PREFIX, IO, NATIVE, READER, FIXTURE = (
    TOOL[key] for key in ('ROOT', 'SOURCE', 'PREFIX', 'IO', 'NATIVE', 'READER', 'FIXTURE')
)
ROLE = 7
CLOTH = 10701
WIN_ORDER = (0, 1, 0, 1, 0, 2, 3, 4, 5)
LOSS_ORDER = (0, 1, 0, 1)
WIN_WINDOWS = ((31, 20, 38, 61),) * 3 + ((29, 20, 42, 61), (24, 20, 51, 61), (21, 20, 58, 61))
LOSS_WINDOWS = ((19, 26, 62, 56), (22, 24, 56, 57))
WIN_HASH = 'e1631ca375de9205a81e8074ec7678c98c62012533ec9d65ede5bec97de822e4'
LOSS_HASH = '5cb334f7584a0d671b2a5766f1d634f4f42db16c6d98e7d4becbd2e1b33e00af'
ROUTES = {'win': (4, 10, 10704, WIN_ORDER, WIN_WINDOWS, WIN_HASH),
          'die': (3, 6, 10705, LOSS_ORDER, LOSS_WINDOWS, LOSS_HASH),
          'lose': (5, 8, 10705, LOSS_ORDER, LOSS_WINDOWS, LOSS_HASH)}
# Crop boxes are measured in the sixth win cell, before tight cropping. The
# matching native windows leave isolated space for both lifted jade hearts.
FINAL_HEARTS = (((84, 77, 124, 113), (1, 12, 9, 19)),
                ((321, 77, 361, 113), (49, 12, 57, 19)))
IDENTITY = ROOT / 'assets/characters/classics-masters-v1/wu-song/master-rgba.png'


def registration(entries, package, index):
    loader = IO['read'](TOOL['VICTORY']['ROUTING'])
    roster = IO['read'](TOOL['VICTORY']['ROSTER'])['characters']
    if not any(row['plannedNativeRoleId'] == ROLE and row['slug'] == 'wu-song' for row in roster):
        raise ValueError('Role7 no longer selects Wu Song')
    expected_codes = {slot['slot']: slot['id'] for slot in loader['items'][0]['enabledSlots']}
    bindings, compiled, enumerable = {}, {}, set()
    ini_sha = None
    with ZipFile(SOURCE / 'QQTang-Local-v1.3.4.zip') as archive:
        exe_sha = IO['digest'](archive.read(PREFIX + 'Client.exe'))
        index_sha = IO['digest'](archive.read(PREFIX + 'data/object.idx'))
        package_sha = IO['digest'](archive.read(PREFIX + 'data/object.pkg'))
        if ((exe_sha, index_sha) != (loader['sourceClientSha256'], loader['sourcePackageIndexSha256'])
                or (IO['digest'](index), IO['digest'](package)) != (index_sha, package_sha)):
            raise ValueError('The audited loader or fixed object package differs')
        pattern = re.compile(r'object/player/player(\d+)\.(ini|cfg)')
        for member in archive.namelist():
            if not member.startswith(PREFIX):
                continue
            path = member.removeprefix(PREFIX).casefold()
            enumerable.add(path)
            match = pattern.fullmatch(path)
            if not match:
                continue
            role = int(match[1])
            raw = archive.read(member)
            if match[2] == 'cfg':
                if len(raw) != 532:
                    raise ValueError(f'Invalid CFG size at {path}')
                values = struct.unpack_from('<7I', raw, 13 * 28)
                compiled[role] = (values[0], *(values[route[0]] for route in ROUTES.values()))
                continue
            ini = RawConfigParser()
            ini.read_string(raw.decode('gb18030'))
            bindings[role] = tuple(ini.getint(action, 'cloth', fallback=0) for action in ('stand', *ROUTES))
            if role == ROLE:
                ini_sha = IO['digest'](raw)
    bindings.update(compiled)
    if ROLE in compiled or bindings[ROLE] != (CLOTH, 10704, 10705, 10705) or not ini_sha:
        raise ValueError('The verified Role7 gates changed')
    route_rows = []
    for slot, (action, (_, code, gate, *_)) in enumerate(ROUTES.items(), 1):
        target = f'object/cloth/cloth{CLOTH}_{action}.img'
        gate_path = f'object/cloth/cloth{gate}_{action}.img'
        owners = sorted(role for role, values in bindings.items() if values[0] == CLOTH and values[slot] > 0)
        if (owners != [ROLE] or expected_codes[action] != code or target not in entries or target in enumerable
                or gate_path in entries or gate_path in enumerable):
            raise ValueError(f'Role7 path is no longer uniquely and explicitly routed: {target}')
        route_rows.append({'action': action, 'nativePath': target, 'configuredGate': gate, 'actionCode': code,
                           'resourceKey': 22 << 24 | CLOTH << 8 | code, 'defaultConsumers': owners})
    return {'roleId': ROLE, 'identity': 'wu-song', 'iniSha256': ini_sha, 'sourceClientSha256': exe_sha,
            'sourceIndexSha256': index_sha, 'sourcePackageSha256': package_sha, 'routes': route_rows}


def source_cells(kind, columns, rows):
    master = HERE / f'{kind}-master.png'
    style = HERE.parent / f'classics-tang-seng-native-results-v1/{kind}-master.png'
    proof_path = master.with_suffix('.png.generation.json')
    proof = IO['read'](proof_path)
    if [ROOT / item['file'] for item in proof['references']] != [IDENTITY, style]:
        raise ValueError(f'Unexpected original generation images for {kind}')
    for item in [proof, proof['prompt'], *proof['references']]:
        if IO['record'](ROOT / item['file'])['sha256'] != item['sha256']:
            raise ValueError(f'Generated source or reference differs: {item["file"]}')
    with Image.open(master) as atlas:
        if (atlas.mode != 'RGBA' or atlas.getchannel('A').getextrema()[0] != 0
                or atlas.size != (proof['width'], proof['height'])):
            raise ValueError(f'{kind}: genuine transparency and recorded geometry required')
        frames = []
        for row in range(rows):
            for col in range(columns):
                l, t = col * atlas.width // columns, row * atlas.height // rows
                r, b = (col + 1) * atlas.width // columns, (row + 1) * atlas.height // rows
                cell = atlas.crop((l, t, r, b))
                matte = cell.getchannel('A').point(lambda value: value if value >= 18 else 0)
                cell.putalpha(matte)
                left, top, right, bottom = matte.getbbox()
                if min(left, top, cell.width - right, cell.height - bottom) < 10:
                    raise ValueError(f'{kind} cel {len(frames)} crosses its clear gutter')
                frames.append((cell, [l, t, r, b]))
    return frames, IO['record'](proof_path)


def fitted_sprite(source, bounds, width, height):
    """Retain painted proportions while placing a cel inside the native window."""
    box = bounds if bounds is not None else source.getchannel('A').getbbox()
    cel = source.crop(box)
    scale = min(width / cel.width, height / cel.height)
    size = (round(cel.width * scale), round(cel.height * scale))
    return cel.convert('RGBa').resize(size, Image.Resampling.LANCZOS).convert('RGBA')


def build_frame(source, frame, kind, phase):
    width, height = frame['width'], frame['height']
    placed = Image.new('RGBA', (width, height))
    body = source
    if kind == 'win' and phase == 5:
        body = source.copy()
        for crop, (x, y, right, bottom) in FINAL_HEARTS:
            heart = fitted_sprite(source.crop(crop), None, right - x, bottom - y)
            placed.alpha_composite(heart, (x, y))
            body.paste((0, 0, 0, 0), crop)
    sprite = fitted_sprite(body, None, width - 2, 55 if kind == 'win' else height - 1)
    placed.alpha_composite(sprite, ((width - sprite.width) // 2, height - sprite.height))
    return placed


def phase_order(frames):
    hashes = [frame['encodedPixelSha256'] for frame in frames]
    unique = list(dict.fromkeys(hashes))
    return tuple(unique.index(digest) for digest in hashes)


def tears_visible(image):
    counts = [0, 0]
    for y in range(11, image.height):
        for x in range(image.width):
            red, green, blue, alpha = image.getpixel((x, y))
            if alpha >= 96 and green - red >= 27 and blue - red >= 25 and green > 135:
                counts[x >= image.width // 2] += 1
    if min(counts) < 22:
        raise ValueError(f'Native painting lost one visible tear: {counts}')
    return counts


def build(check):
    package, index, entries = TOOL['indexed'](SOURCE)
    audited = registration(entries, package, index)
    win, win_proof = source_cells('win', 3, 2)
    loss, loss_proof = source_cells('loss', 2, 1)
    board = Image.new('RGBA', (942, 351), '#29463d')
    labels = ImageDraw.Draw(board)
    items, contracts = [], []
    for line, route in enumerate(audited['routes']):
        action, path = route['action'], route['nativePath']
        *_, order, boxes, expected = ROUTES[action]
        entry = entries[path]
        native, compressed = READER.unpack_resource(package, entry)
        meta, _ = NATIVE['inspect_native'](native, metadata_only=True)
        slots = meta['frames']
        windows = tuple((*frame['frameOffset'], frame['width'], frame['height']) for frame in slots)
        if (IO['digest'](native) != expected or meta['declaredCanvas'] != [100, 100]
                or meta['directions'] != 1 or phase_order(slots) != order
                or windows != tuple(boxes[i] for i in order)):
            raise ValueError(f'Fixed source frame geometry or repetition changed: {path}')
        art = win if action == 'win' else loss
        replacements = {slot['index']: build_frame(art[phase][0], slot, action, phase)
                        for slot, phase in zip(slots, order, strict=True)}
        packed, after, decoded = NATIVE['replace_frames'](native, replacements)
        if IO['framing'](native, slots) != IO['framing'](packed, after['frames']) or phase_order(after['frames']) != order:
            raise ValueError(f'Frame container or repeated pose changed: {path}')
        records = []
        for frame, raster in decoded:
            i = frame['index']
            alpha = IO['measure'](raster)
            bounds = alpha['32']['bounds']
            if not bounds or bounds[3] != frame['height'] or bounds[3] - bounds[1] < 50:
                raise ValueError(f'Painted head or baseline changed at {path}:{i}')
            result = {**IO['png_write'](HERE / action / f'frame-{i:02}.png', raster, check),
                      'index': i, 'sourceCel': order[i], 'sourceCellLTRB': art[order[i]][1],
                      'nativeOffset': frame['frameOffset'], 'decodedAlpha': alpha}
            if action != 'win':
                result['tearColorPixelsLeftRight'] = tears_visible(raster)
            x, y = i * 104, line * 117
            dx, dy = frame['frameOffset']
            board.alpha_composite(raster, (x + dx, y + dy + 9))
            labels.text((x + 4, y + 4), f'{action} {i:02}', fill='#f0e6cb')
            records.append(result)
        contract_item = {'nativePath': path, 'sourceSha256': expected, 'sourcePacked': True, 'sourceLoose': False}
        contracts.append({**contract_item, 'sourcePackageEntry': entry,
                          'sourceCompressedSha256': compressed, 'metadata': meta})
        items.append({**contract_item, **IO['write'](HERE / Path(path).name, packed, check), 'frames': records})
    if items[1]['sha256'] != items[2]['sha256']:
        raise ValueError('The two routed reactions lost their native byte-sharing relation')
    output = HERE / 'stock-overlay'
    contract = {'schemaVersion': 1, 'sourceArchiveSha256': READER.ARCHIVE_SHA256,
                'sourcePackage': {'sha256': IO['digest'](package)}, 'sourceIndex': {'sha256': IO['digest'](index)},
                'items': contracts}
    manifest = output / 'manifest.json'
    IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': __doc__, 'items': items,
                                'sourceContract': IO['json_write'](output / 'source-contract.json', contract, check),
                                'routingEvidence': IO['json_write'](HERE / 'routing-evidence.json', audited, check),
                                'preview': IO['png_write'](HERE / 'preview.png', board, check),
                                'generation': [win_proof, loss_proof], 'nativeRuntimeVerified': False,
                                'userVisualAccepted': False}, check)
    return manifest, contract


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    args = parser.parse_args()
    manifest, contract = build(args.check)
    if args.fixture:
        FIXTURE['fixture'](SOURCE, manifest, contract, args.check)
    print('Wu Song: three native result banks and 17 nonempty draw positions.')
