"""Register original Iron Fan Princess artwork in the five ordinary native action banks."""

import argparse
from configparser import RawConfigParser
from pathlib import Path
import re
import runpy
import struct
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
SUPPORT = runpy.run_path(str(HERE.parent / 'classics-hu-sanniang-native-results-v1/prepare.py'))
ROOT, SOURCE, PREFIX, IO, NATIVE, READER, FIXTURE, SHARED = (
    SUPPORT[key] for key in ('ROOT', 'SOURCE', 'PREFIX', 'IO', 'NATIVE', 'READER', 'FIXTURE', 'SHARED')
)
ROLE, CLOTH = 22, 12201
SLUG = 'tie-shan-gong-zhu'
IDENTITY = ROOT / f'assets/characters/classics-masters-v1/{SLUG}/master-rgba.png'
STYLES = {'win': 'classics-tang-seng-native-results-v1/win-master.png',
          'die': 'classics-hu-sanniang-native-results-v1/die-master.png',
          'lose': 'classics-hu-sanniang-native-results-v1/lose-master.png',
          'wait': 'classics-guan-yu-native-wait-trigger-v1/wait-master.png',
          'trigger': 'classics-guan-yu-native-wait-trigger-v1/trigger-master.png'}
GRIDS = {'win': (3, 1, 3), 'die': (3, 1, 3), 'lose': (2, 1, 2), 'wait': (3, 2, 6), 'trigger': (4, 3, 11)}
ACTIONS = {'win': (4, 10, 12204), 'die': (3, 6, 12205), 'lose': (5, 8, 12205),
           'wait': (6, 11, 12206), 'trigger': (2, 2, 12202)}
PHASES = {'win': (0, 1, 2), 'die': (1, 0, 0, 1, 1, 2, 2, 2, 2), 'lose': (0, 1),
          'wait': (0, 1, 2, 3, 4, 5, 3, 4, 5),
          'trigger': (0, 0, 1, 2, 3, 4, 4, 0, 5, 0, 6, 0, 5, 0, 6, 0, 5, 0, 5, 7, 8, 9, 10)}
HASHES = {'win': '5ba0cdad93f9dc707054229342fc459a162f6250aed93754636ed78899c1d99a',
          'die': 'e427bec148d9c7601d700d41947b98283028a2e44afc45ded5fd2c87a571d6bd',
          'lose': 'abbf06ff0d439799b1d51f897e4995e2035f759b3e10c4b40eff436c2cbd846e',
          'wait': '47f31853ae412c553e30de2e4c84824d2d09b3e1567b497655fce96bbf68ec68',
          'trigger': 'eee08fe2de16bd1ed69c7edddf1831d3dffe30336ef6007db8f2d0f8bb78771c'}
EXPECTED_DEPARTURE_ALPHA = (72, 183, 167, 135, 128, 104, 72, 48, 24)


def route(package, index, entries):
    routing_path = SHARED['VICTORY']['ROUTING']
    loader = IO['read'](routing_path)
    roster = IO['read'](SHARED['VICTORY']['ROSTER'])['characters']
    if not any(row['plannedNativeRoleId'] == ROLE and row['slug'] == SLUG for row in roster):
        raise ValueError('The roster no longer maps Role22 to the Iron Fan Princess')
    codes = {item['slot']: item['id'] for item in loader['items'][0]['enabledSlots']}
    configs, compiled, loose = {}, {}, set()
    ini_sha = None
    numbered = re.compile(r'object/player/player(\d+)\.(ini|cfg)')
    with ZipFile(SOURCE / 'QQTang-Local-v1.3.4.zip') as archive:
        exe = IO['digest'](archive.read(PREFIX + 'Client.exe'))
        src_idx = IO['digest'](archive.read(PREFIX + 'data/object.idx'))
        src_pkg = IO['digest'](archive.read(PREFIX + 'data/object.pkg'))
        if ((exe, src_idx) != (loader['sourceClientSha256'], loader['sourcePackageIndexSha256'])
                or (IO['digest'](index), IO['digest'](package)) != (src_idx, src_pkg)):
            raise ValueError('The original client, index or package differs')
        for member in archive.namelist():
            if not member.startswith(PREFIX):
                continue
            path = member.removeprefix(PREFIX).casefold()
            loose.add(path)
            parsed = numbered.fullmatch(path)
            if parsed is None:
                continue
            role = int(parsed[1])
            raw = archive.read(member)
            if parsed[2] == 'cfg':
                if len(raw) != 532:
                    raise ValueError(f'Unexpected compiled character config length: {path}')
                values = struct.unpack_from('<7I', raw, 13 * 28)
                compiled[role] = (values[0], *(values[spec[0]] for spec in ACTIONS.values()))
            else:
                parser = RawConfigParser()
                parser.read_string(raw.decode('gb18030'))
                configs[role] = tuple(parser.getint(key, 'cloth', fallback=0) for key in ('stand', *ACTIONS))
                if role == ROLE:
                    ini_sha = IO['digest'](raw)
    expected = (CLOTH, *(spec[-1] for spec in ACTIONS.values()))
    if ROLE in compiled or configs[ROLE] != expected or not ini_sha:
        raise ValueError('The Role22 native gate slots or cloth ID changed')
    owners = configs | compiled
    routes = []
    for i, (action, (_, code, gate)) in enumerate(ACTIONS.items(), 1):
        path = f'object/cloth/cloth{CLOTH}_{action}.img'
        gate_path = f'object/cloth/cloth{gate}_{action}.img'
        consumers = sorted(role for role, values in owners.items() if values[0] == CLOTH and values[i] > 0)
        if codes[action] != code or consumers != [ROLE] or path not in entries or path in loose or gate_path in entries.keys() | loose:
            raise ValueError(f'Ordinary action ownership or registered key differs: {path}')
        routes.append({'action': action, 'nativePath': path, 'configuredGate': gate, 'nativeActionCode': code,
                       'nativeResourceId': 22 << 24 | CLOTH << 8 | code, 'defaultConsumers': consumers})
    return {'roleId': ROLE, 'identity': SLUG, 'defaultClothId': CLOTH, 'iniSha256': ini_sha,
            'sourceClientSha256': exe, 'sourceIndexSha256': src_idx, 'sourcePackageSha256': src_pkg,
            'loaderEvidence': IO['record'](routing_path), 'routes': routes}


def halo_parts(tile, pose):
    alpha = tile.getchannel('A')
    solid = alpha.point(lambda value: 1 if value >= 128 else 0)
    left, top, right, bottom = solid.getbbox()
    height, width = bottom-top, right-left
    band = range(top + height//24, top + height//7)
    seam = min(band, key=lambda y: sum(solid.crop((left, y, right, y+1)).get_flattened_data()))
    occupied = sum(solid.crop((left, seam, right, seam+1)).get_flattened_data())
    if occupied > width//25:
        raise ValueError(f'Departure halo is not separated from the tiara in cel {pose}')
    halo = tile.crop((0, 0, tile.width, seam))
    body = tile.crop((0, seam, tile.width, tile.height))
    return tuple(part.crop(SUPPORT['bounds_at'](part, 32)) for part in (body, halo))


def slices(action):
    master = HERE / f'{action}-master.png'
    proof_path = master.with_suffix('.png.generation.json')
    proof = IO['read'](proof_path)
    if [ROOT / item['file'] for item in proof['references']] != [IDENTITY, HERE.parent / STYLES[action]]:
        raise ValueError(f'Original reference order changed for {action}')
    for item in [proof, proof['prompt'], *proof['references']]:
        if IO['record'](ROOT / item['file'])['sha256'] != item['sha256']:
            raise ValueError(f'Changed original input: {item["file"]}')
    columns, rows, count = GRIDS[action]
    cels = []
    with Image.open(master) as sheet:
        if (sheet.mode != 'RGBA' or sheet.getchannel('A').getextrema()[0] != 0
                or sheet.size != (proof['width'], proof['height'])):
            raise ValueError(f'{action}: the reviewed alpha or source dimensions changed')
        for i in range(count):
            row, col = divmod(i, columns)
            box = (col*sheet.width//columns, row*sheet.height//rows,
                   (col+1)*sheet.width//columns, (row+1)*sheet.height//rows)
            tile = sheet.crop(box)
            bounds = SUPPORT['bounds_at'](tile, 32)
            if not bounds or min(*bounds[:2], tile.width-bounds[2], tile.height-bounds[3]) < 3:
                raise ValueError(f'{action} cel {i} crosses its gutter')
            tile.putalpha(tile.getchannel('A').point(lambda value: value if value >= 18 else 0))
            art = halo_parts(tile, i) if action == 'die' else (tile.crop(bounds),)
            cels.append((art, list(box)))
    return cels, IO['record'](proof_path)


def phase_order(slots):
    hashes = [slot['encodedPixelSha256'] for slot in slots if not slot['empty']]
    seen = list(dict.fromkeys(hashes))
    return tuple(seen.index(digest) for digest in hashes)


def place(art, slot, native, action):
    if action == 'die':
        return SUPPORT['float_art'](art, NATIVE['decode_native_frame'](native, slot), slot['index'])
    width, height = slot['width'], slot['height']
    sprite = SUPPORT['resize'](art[0], width-1, height-1)
    result = Image.new('RGBA', (width, height))
    result.alpha_composite(sprite, ((width-sprite.width)//2, height-sprite.height))
    return result, {'nativeSoleY': slot['frameOffset'][1]+height}


def build_bank(action, native, cels, check):
    info, _ = NATIVE['inspect_native'](native, metadata_only=True)
    slots = info['frames']
    draw_slots = IO['frame_data'](info)
    order = PHASES[action]
    expected_aliases = tuple(range(9)) if action == 'die' else order
    expected_empty = [9] if action == 'die' else []
    expected_canvas = [85, 142] if action == 'die' else [100, 100]
    if (info['declaredCanvas'] != expected_canvas or info['directions'] != 1
            or [slot['index'] for slot in slots if slot['empty']] != expected_empty
            or phase_order(draw_slots) != expected_aliases or any(slot['pixelMode'] != 3 for slot in draw_slots)):
        raise ValueError(f'{action}: original canvas, frame aliases or terminal vacancy changed')
    replacement, trace = {}, {}
    for slot, pose in zip(draw_slots, order, strict=True):
        index = slot['index']
        art, crop = cels[pose]
        replacement[index], placement = place(art, slot, native, action)
        trace[index] = {**placement, 'sourceCel': pose, 'sourceCellLTRB': crop}
    encoded, after, decoded = NATIVE['replace_frames'](native, replacement)
    if (phase_order(after['frames']) != expected_aliases
            or IO['framing'](native, draw_slots) != IO['framing'](encoded, IO['frame_data'](after))):
        raise ValueError(f'{action}: origin or native frame alias changed during encoding')
    if action == 'die' and tuple(trace[i]['stockBodyAlpha'] for i in range(9)) != EXPECTED_DEPARTURE_ALPHA:
        raise ValueError('The native high faint first frame and subsequent departure fade changed')
    records, raster_frames = [], []
    for slot, sprite in decoded:
        i = slot['index']
        if slot['empty']:
            continue
        alpha = IO['measure'](sprite)
        bounds = alpha['8']['bounds']
        if not bounds or bounds[3] < sprite.height-2 or bounds[3]-bounds[1] < min(35, sprite.height-4):
            raise ValueError(f'{action} frame {i}: rendered actor floats or disappears')
        if action == 'die' and trace[i]['renderedHaloGapPixels'] < 2:
            raise ValueError(f'{action} frame {i}: moved halo overlaps the tiara')
        records.append({**IO['png_write'](HERE/action/f'frame-{i:02}.png',sprite,check),
                        'index': i, 'nativeOffset': slot['frameOffset'], 'decodedAlpha': alpha, **trace[i]})
        raster_frames.append((slot, sprite))
    return encoded, info, records, raster_frames


def contact(action, frames):
    cols = 9 if len(frames) >= 9 else len(frames)
    height = 155 if action == 'die' else 108
    board = Image.new('RGBA', (cols*106, height*((len(frames)+cols-1)//cols)), '#29463d')
    labels = ImageDraw.Draw(board)
    for slot, image in frames:
        i = slot['index']
        row, col = divmod(i, cols)
        x, y = col*106, row*height
        dx, dy = slot['frameOffset']
        board.alpha_composite(image,(x+dx,y+dy+5))
        labels.text((x+5,y+2),f'{action} {i:02}',fill='#f0e6cb')
    return board


def build(check, results_only, base, base_receipt):
    stock_package, stock_index, stock_entries = SHARED['indexed'](SOURCE)
    audited = route(stock_package,stock_index,stock_entries)
    package, index, entries = SHARED['indexed'](base)
    verified = None
    tag = 'stock' if base == SOURCE else 'patched'
    if base_receipt:
        verified = IO['read'](base_receipt)
        if (IO['digest'](package), IO['digest'](index)) != (
                verified['installedPackageSha256'], verified['installedIndexSha256']):
            raise ValueError('The isolated package snapshot does not match its installed readback receipt')
    output = HERE / (('results-' if results_only else '') + f'{tag}-overlay')
    items, witnesses, proofs, previews = [], [], [], []
    for row in audited['routes']:
        action, path = row['action'], row['nativePath']
        if results_only and action in ('wait', 'trigger'):
            continue
        entry = entries[path]
        raw, compressed = READER.unpack_resource(stock_package,stock_entries[path])
        if IO['digest'](raw) != HASHES[action] or READER.unpack_resource(package,entry) != (raw,compressed):
            raise ValueError(f'Original native animation differs or already has installed artwork: {path}')
        cels, proof = slices(action)
        packed, geometry, frames, decoded = build_bank(action, raw, cels, check)
        base = {'nativePath':path,'sourceSha256':HASHES[action],'sourcePacked':True,'sourceLoose':False}
        witnesses.append({**base,'sourcePackageEntry':entry,'sourceCompressedSha256':compressed,'metadata':geometry})
        items.append({**base,**IO['write'](HERE/Path(path).name,packed,check),'frames':frames})
        proofs.append(proof)
        previews.append(IO['png_write'](HERE/f'{action}-native-contact.png',contact(action,decoded),check))
    contract = {'schemaVersion':1,'sourceArchiveSha256':READER.ARCHIVE_SHA256,
                'sourcePackage':{'sha256':IO['digest'](package)},'sourceIndex':{'sha256':IO['digest'](index)},'items':witnesses}
    manifest = output/'manifest.json'
    installation_scope = {'baselineNativeResources': verified['nativeResources'],
                          'baselineReceiptSha256': IO['digest'](base_receipt.read_bytes())} if verified else {}
    IO['json_write'](manifest,{'schemaVersion':1,'purpose':__doc__,'items':items,'generation':proofs,'previews':previews,
                               'sourceContract':IO['json_write'](output/'source-contract.json',contract,check),
                               'routingEvidence':IO['json_write'](HERE/'routing-evidence.json',audited,check),
                               **installation_scope,'emptyDepartureSlot':9,
                               'nativeRuntimeVerified':False,'userVisualAccepted':False},check)
    print(f'{len(items)} registered paths and {sum(len(item["frames"]) for item in items)} nonempty native positions.')
    return manifest, contract


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--results-only', action='store_true', help='Verify the three result actions in isolation')
    parser.add_argument('--base-data', type=Path, default=SOURCE, help='Use a boxed copy of a prior packed installation')
    parser.add_argument('--base-receipt', type=Path, help='Verify object package and index hashes against this receipt')
    args = parser.parse_args()
    base = args.base_data.resolve(strict=True)
    manifest, contract = build(args.check,args.results_only,base,args.base_receipt)
    if args.fixture:
        FIXTURE['fixture'](base,manifest,contract,args.check)
