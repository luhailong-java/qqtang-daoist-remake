"""Register Hu Sanniang's original victory, cloud departure and sobbing sprites."""

import argparse
from configparser import RawConfigParser
from pathlib import Path
import re
import runpy
import struct
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
SHARED = runpy.run_path(str(HERE.parent / 'classics-native-defeats-v1/prepare.py'))
SPIRIT = runpy.run_path(str(HERE.parent / 'classics-zhuge-liang-native-departure-v1/prepare.py'))
ROOT, SOURCE, PREFIX, IO, NATIVE, READER, FIXTURE = (
    SHARED[key] for key in ('ROOT', 'SOURCE', 'PREFIX', 'IO', 'NATIVE', 'READER', 'FIXTURE')
)
IDENTITY = ROOT / 'assets/characters/classics-masters-v1/hu-sanniang/master-rgba.png'
STYLES = {'win': 'classics-sun-shangxiang-native-results-v1/master.png',
          'die': 'classics-zhuge-liang-native-departure-v1/master-v1.png',
          'lose': 'classics-wu-song-native-results-v1/loss-master.png'}
GRIDS = {'win': (5, 2), 'die': (3, 1), 'lose': (2, 1)}
ACTIONS = {'win': (4, 10, 11804), 'die': (3, 6, 11805), 'lose': (5, 8, 11805)}
ORDER = {'win': (*range(10), 0), 'die': (0, 0, 1, 1, 1, 2, 2, 2, 2), 'lose': (0, 1)}
CANVAS = {'win': (100, 100), 'die': (85, 142), 'lose': (100, 100)}
WINDOWS = {'win': tuple((27, top, 46, height) for top, height in
                        ((13, 68), (17, 64), (18, 63), (17, 64), (16, 65), (8, 65), (8, 67), (7, 68),
                         (9, 69), (13, 68), (13, 68))),
           'die': ((25, 75, 36, 59), (25, 72, 36, 59), (22, 65, 42, 65), (21, 61, 43, 70),
                   *((20, top, 46, 72) for top in (58, 52, 47, 42, 37)), (0, 0, 0, 0)),
           'lose': ((23, 15, 54, 66), (20, 15, 60, 66))}
HASHES = {'win': 'a1f777b10fcbe43d98289876193836da104e1e2959429f2a0f4f8a1c6124b3da',
          'die': '1babe5b4018691a39b367305cab1ac222337aa26464df91f69c840e48ebcfaef',
          'lose': '9bb0d7758d47715cb0f726d4a919d4f741a111d08b89418fca34ca56a1559639'}
HALO_SEAM_Y = (83, 70, 57)
ROLE = 18
CLOTH = 11801


def registration(entries, package, index):
    loader = IO['read'](SHARED['VICTORY']['ROUTING'])
    roster = IO['read'](SHARED['VICTORY']['ROSTER'])['characters']
    if not any(item['plannedNativeRoleId'] == ROLE and item['slug'] == 'hu-sanniang' for item in roster):
        raise ValueError('Role18 no longer selects Hu Sanniang')
    expected_codes = {slot['slot']: slot['id'] for slot in loader['items'][0]['enabledSlots']}
    bindings, compiled, archive_paths = {}, {}, set()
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
            archive_paths.add(path)
            match = pattern.fullmatch(path)
            if not match:
                continue
            role = int(match[1])
            raw = archive.read(member)
            if match[2] == 'cfg':
                if len(raw) != 532:
                    raise ValueError(f'Invalid CFG at {path}')
                values = struct.unpack_from('<7I', raw, 13 * 28)
                compiled[role] = (values[0], *(values[spec[0]] for spec in ACTIONS.values()))
            else:
                ini = RawConfigParser()
                ini.read_string(raw.decode('gb18030'))
                bindings[role] = tuple(ini.getint(action, 'cloth', fallback=0) for action in ('stand', *ACTIONS))
                if role == ROLE:
                    ini_sha = IO['digest'](raw)
    bindings.update(compiled)
    if ROLE in compiled or bindings[ROLE] != (CLOTH, 11804, 11805, 11805) or not ini_sha:
        raise ValueError('The verified Role18 gates changed')
    routes = []
    for slot, (action, (_, code, gate)) in enumerate(ACTIONS.items(), 1):
        path = f'object/cloth/cloth{CLOTH}_{action}.img'
        gate_path = f'object/cloth/cloth{gate}_{action}.img'
        owners = sorted(role for role, values in bindings.items() if values[0] == CLOTH and values[slot] > 0)
        if (owners != [ROLE] or expected_codes[action] != code or path not in entries
                or path in archive_paths or gate_path in (entries.keys() | archive_paths)):
            raise ValueError(f'Role18 route differs at {path}')
        routes.append({'action': action, 'nativePath': path, 'configuredGate': gate, 'actionCode': code,
                       'typedAssetKey': 22 << 24 | CLOTH << 8 | code, 'defaultConsumers': owners})
    return {'roleId': ROLE, 'identity': 'hu-sanniang', 'iniSha256': ini_sha, 'sourceClientSha256': exe_sha,
            'sourceIndexSha256': index_sha, 'sourcePackageSha256': package_sha, 'routes': routes}


def bounds_at(image, opacity):
    return image.getchannel('A').point(lambda value: 255 if value >= opacity else 0).getbbox()


def sprites(action):
    master = HERE / f'{action}-master.png'
    proof_path = master.with_suffix('.png.generation.json')
    proof = IO['read'](proof_path)
    style = HERE.parent / STYLES[action]
    if [ROOT / item['file'] for item in proof['references']] != [IDENTITY, style]:
        raise ValueError(f'Unexpected generation references for {action}')
    for item in (proof, proof['prompt'], *proof['references']):
        if IO['record'](ROOT / item['file'])['sha256'] != item['sha256']:
            raise ValueError(f'Changed image or reference: {item["file"]}')
    with Image.open(master) as sheet:
        if (sheet.mode != 'RGBA' or sheet.getchannel('A').getextrema()[0] != 0
                or sheet.size != (proof['width'], proof['height'])):
            raise ValueError(f'Changed dimensions or alpha channel on {action} source sheet')
        columns, rows = GRIDS[action]
        cels = []
        for i in range(columns * rows):
            row, col = divmod(i, columns)
            x, y = col * sheet.width // columns, row * sheet.height // rows
            cell_box = (x, y, (col + 1) * sheet.width // columns, (row + 1) * sheet.height // rows)
            tile = sheet.crop(cell_box)
            bounds = bounds_at(tile, 32)
            if not bounds or min(*bounds[:2], tile.width-bounds[2], tile.height-bounds[3]) < 3:
                raise ValueError(f'{action} cel {i} touches its edge')
            tile.putalpha(tile.getchannel('A').point(lambda a: a if a >= 18 else 0))
            if action == 'die':
                cut = HALO_SEAM_Y[i]
                halo = tile.crop((0, 0, tile.width, cut))
                body = tile.crop((0, cut, tile.width, tile.height))
                art = [part.crop(bounds_at(part, 32)) for part in (body, halo)]
            else:
                art = [tile.crop(bounds)]
            cels.append((art, cell_box))
    return cels, IO['record'](proof_path)


def resize(ink, width_limit, height_limit, horizontal=1):
    scale = min(width_limit/(ink.width*horizontal), height_limit/ink.height)
    return ink.convert('RGBa').resize((round(ink.width*scale*horizontal), round(ink.height*scale)),
                                      Image.Resampling.LANCZOS).convert('RGBA')


def float_art(parts, stock, index):
    source_body, source_halo = parts
    body_alpha, halo_alpha = SPIRIT['alpha_profile'](stock)
    width, height = stock.size
    body = resize(source_body, width, height-7, 1.15)
    halo = resize(source_halo, round(width*.72), 5)
    result = Image.new('RGBA', stock.size)
    for part, y, opacity in ((body, height-body.height, body_alpha), (halo, 0, halo_alpha)):
        matte = part.getchannel('A').point(lambda value: round(value*opacity/255))
        neutral = ImageOps.colorize(ImageOps.grayscale(part), '#313b3e', '#f1fff4')
        tinted = Image.blend(part.convert('RGB'), neutral, .50 + .044*index)
        tinted.putalpha(matte)
        result.alpha_composite(tinted, ((width-tinted.width)//2, y))
    return result, {'stockBodyAlpha': body_alpha, 'stockHaloAlpha': halo_alpha,
                    'renderedHaloGapPixels': height-body.height-halo.height}


def grounded_art(ink, slot, action):
    width, height = slot['width'], slot['height']
    natural_height = 59 if action == 'win' else 61
    if action == 'win' and slot['index'] in (2, 3):
        natural_height -= 2
    drawing = resize(ink, width-2, min(height-1, natural_height))
    result = Image.new('RGBA', (width, height))
    result.alpha_composite(drawing, ((width-drawing.width)//2, height-drawing.height))
    return result, {'nativeSoleY': slot['frameOffset'][1]+height}


def alias_pattern(slots):
    seen = {}
    return tuple(seen.setdefault(slot['encodedPixelSha256'], slot['index']) for slot in slots if not slot['empty'])


def batch(action, native, cells, check):
    metadata, _ = NATIVE['inspect_native'](native, metadata_only=True)
    slots = metadata['frames']
    geometry = tuple((*slot['frameOffset'], slot['width'], slot['height']) for slot in slots)
    order = ORDER[action]
    expected_aliases = order if action != 'die' else tuple(range(len(order)))
    expected_empty = [9] if action == 'die' else []
    empties = [slot['index'] for slot in slots if slot['empty']]
    if (tuple(metadata['declaredCanvas']) != CANVAS[action] or metadata['directions'] != 1
            or geometry != WINDOWS[action] or empties != expected_empty or alias_pattern(slots) != expected_aliases
            or any(slot['pixelMode'] != 3 for slot in slots if not slot['empty'])):
        raise ValueError(f'Fixed {action} geometry, aliases or empty frame changed')
    replacements, trace = {}, {}
    for index, phase in enumerate(order):
        parts, crop = cells[phase]
        slot = slots[index]
        if action == 'die':
            stock = NATIVE['decode_native_frame'](native, slot)
            replacements[index], placement = float_art(parts, stock, index)
        else:
            replacements[index], placement = grounded_art(parts[0], slot, action)
        trace[index] = {**placement, 'sourceCel': phase, 'sourceCellLTRB': list(crop)}
    encoded, metadata_out, readback = NATIVE['replace_frames'](native, replacements)
    after = metadata_out['frames']
    before_draw = IO['frame_data'](metadata)
    after_draw = IO['frame_data'](metadata_out)
    if IO['framing'](native, before_draw) != IO['framing'](encoded, after_draw) or alias_pattern(after) != expected_aliases:
        raise ValueError(f'Encoded {action} native envelope or pose repeats changed')
    records, images = [], []
    for slot, sprite in readback:
        i = slot['index']
        if slot['empty']:
            continue
        alpha = IO['measure'](sprite)
        bounds = alpha['8']['bounds']
        if not bounds or bounds[3] < sprite.height - 2 or bounds[3] - bounds[1] < 48:
            raise ValueError(f'{action} frame {i} clipped, floated or lost its pose')
        if action == 'die' and trace[i]['renderedHaloGapPixels'] < 2:
            raise ValueError(f'{action} frame {i} merges its jade halo and crown')
        if action == 'lose':
            counts = []
            for half in (sprite.crop((0, 12, sprite.width//2, sprite.height)),
                         sprite.crop((sprite.width//2, 12, sprite.width, sprite.height))):
                counts.append(sum(1 for red, green, blue, opacity in half.get_flattened_data()
                                  if opacity > 90 and green - red > 24 and blue - red > 24 and green > 132))
            if min(counts) < (6, 26)[i]:
                raise ValueError(f'A sobbing strand disappeared in native frame {i}: {counts}')
            trace[i]['tearColorPixelsLeftRight'] = counts
        records.append({**IO['png_write'](HERE / action / f'frame-{i:02}.png', sprite, check),
                        'index': i, 'nativeOffset': slot['frameOffset'], 'decodedAlpha': alpha, **trace[i]})
        images.append((slot, sprite))
    if action == 'die':
        body_opacity = [row['stockBodyAlpha'] for row in records]
        if len(records) != 9 or not all(a >= b for a, b in zip(body_opacity, body_opacity[1:])):
            raise ValueError('The rise must fade through nine drawn positions and end blank')
    return encoded, metadata, records, images


def build(check):
    package, index, entries = SHARED['indexed'](SOURCE)
    routed = registration(entries, package, index)
    items, witnesses, proofs = [], [], []
    board = Image.new('RGBA', (1160, 405), '#29463d')
    labels = ImageDraw.Draw(board)
    for route, y in zip(routed['routes'], (0, 110, 288), strict=True):
        action, path = route['action'], route['nativePath']
        entry = entries[path]
        native, compressed = READER.unpack_resource(package, entry)
        if IO['digest'](native) != HASHES[action]:
            raise ValueError(f'The stock bytes differ at {path}')
        art, proof = sprites(action)
        proofs.append(proof)
        encoded, stock_meta, records, images = batch(action, native, art, check)
        for slot, sprite in images:
            x = 105 * slot['index']
            dx, dy = slot['frameOffset']
            board.alpha_composite(sprite, (x+dx, y+dy+10))
            labels.text((x+5, y+3), f'{action} {slot["index"]:02}', fill='#f0e6cb')
        if action == 'die':
            labels.text((9*105+5, y+3), 'die 09 blank', fill='#f0e6cb')
        fields = {'nativePath': path, 'sourceSha256': HASHES[action], 'sourcePacked': True, 'sourceLoose': False}
        items.append({**fields, **IO['write'](HERE / Path(path).name, encoded, check), 'frames': records})
        witnesses.append({**fields, 'sourcePackageEntry': entry, 'sourceCompressedSha256': compressed,
                          'metadata': stock_meta})
    output = HERE / 'stock-overlay'
    contract = {'schemaVersion': 1, 'sourceArchiveSha256': READER.ARCHIVE_SHA256,
                'sourcePackage': {'sha256': IO['digest'](package)}, 'sourceIndex': {'sha256': IO['digest'](index)},
                'items': witnesses}
    manifest = output / 'manifest.json'
    IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': __doc__, 'items': items, 'generation': proofs,
                                'sourceContract': IO['json_write'](output / 'source-contract.json', contract, check),
                                'routingEvidence': IO['json_write'](HERE / 'routing-evidence.json', routed, check),
                                'preview': IO['png_write'](HERE / 'preview.png', board, check),
                                'terminalDepartureSlot': {'index': 9, 'empty': True},
                                'nativeRuntimeVerified': False, 'userVisualAccepted': False}, check)
    return manifest, contract


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    args = parser.parse_args()
    manifest, contract = build(args.check)
    if args.fixture:
        FIXTURE['fixture'](SOURCE, manifest, contract, args.check)
    print('Hu Sanniang: three native banks, 22 nonempty positions and one original empty position.')
