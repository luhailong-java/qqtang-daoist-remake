"""Register Sun Shangxiang and Hu Sanniang in their normal native wait and trigger banks."""

import argparse
from configparser import RawConfigParser
from pathlib import Path
import re
import runpy
import struct
from zipfile import ZipFile

from PIL import Image


HERE = Path(__file__).resolve().parent
IRON = runpy.run_path(str(HERE.parent / 'classics-iron-fan-native-actions-v1/prepare.py'))
ROOT, SOURCE, PREFIX, IO, NATIVE, READER, FIXTURE, SHARED = (
    IRON[key] for key in ('ROOT', 'SOURCE', 'PREFIX', 'IO', 'NATIVE', 'READER', 'FIXTURE', 'SHARED')
)
STYLE = HERE.parent / 'classics-iron-fan-native-actions-v1'
ROLES = {8: 'sun-shangxiang', 18: 'hu-sanniang'}
ACTION = {'wait': (6, 11, 5), 'trigger': (2, 2, 1)}
GRIDS = {(8, 'wait'): (3, 3), (8, 'trigger'): (4, 4), (18, 'wait'): (4, 4), (18, 'trigger'): (4, 4)}
HASHES = {(8, 'wait'): 'efa9c27e00a161c0ece0f99154a0ea6628d99556575b131364a6e451b1252350',
          (8, 'trigger'): '5f6fc1a365a28d054a7612097a80356e40182b11ae5fd5a9cfa0681a02662457',
          (18, 'wait'): '9032e989a73a5fd78f53122a54c1a7340dab457b71a494088aaf54ffeef19668',
          (18, 'trigger'): '955205d8ac6275c1ca40186d38b869b676ad3504a36941b2f4460f9229ea5c35'}
PHASES = {(8, 'wait'): (0, 1, 2, 3, 4, 5, 6, 7, 4, 5),
          (8, 'trigger'): (0, 1, 2, 3, 4, 0, 5, 1, 6, 1, 7, 0, 6, 0, 8, 0, 6, 0, 6, 9, 10, 11, 12),
          (18, 'wait'): (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 8, 9, 8, 10, 8, 11, 12, 13, 14, 1),
          (18, 'trigger'): (0, 1, 2, 3, 4, 5, 2, 6, 7, 1, 8, 1, 9, 1, 10, 1, 9, 0, 9, 11, 12, 13, 14)}
SOURCE_CROP_ALPHA = 32
TRIGGER_ROWS = {8: (0, 271, 539, 813, 1086), 18: (0, 278, 545, 814, 1086)}


def registration(entries, roles):
    source_path = SHARED['VICTORY']['ROUTING']
    loader = IO['read'](source_path)
    roster = {row['plannedNativeRoleId']: row['slug']
              for row in IO['read'](SHARED['VICTORY']['ROSTER'])['characters']}
    ids = {slot['slot']: slot['id'] for slot in loader['items'][0]['enabledSlots']}
    inis, cfgs, ini_paths, cfg_paths, loose = {}, {}, {}, {}, set()
    numbered = re.compile(r'object/player/player(\d+)\.(ini|cfg)')
    with ZipFile(SOURCE / 'QQTang-Local-v1.3.4.zip') as archive:
        exe = IO['digest'](archive.read(PREFIX + 'Client.exe'))
        idx = IO['digest'](archive.read(PREFIX + 'data/object.idx'))
        pkg = IO['digest'](archive.read(PREFIX + 'data/object.pkg'))
        if (exe, idx) != (loader['sourceClientSha256'], loader['sourcePackageIndexSha256']):
            raise ValueError('The audited loader or fixed stock index differs')
        for name in archive.namelist():
            if not name.startswith(PREFIX):
                continue
            path = name.removeprefix(PREFIX).casefold()
            loose.add(path)
            match = numbered.fullmatch(path)
            if not match:
                continue
            role = int(match[1])
            raw = archive.read(name)
            proof = {'path': path, 'sha256': IO['digest'](raw)}
            if match[2] == 'cfg':
                if len(raw) != 532:
                    raise ValueError(f'Invalid compiled role data at {path}')
                values = struct.unpack_from('<7I', raw, 13*28)
                cfgs[role] = (values[0], *(values[slot] for slot, _, _ in ACTION.values()))
                cfg_paths[role] = proof
            else:
                ini = RawConfigParser()
                ini.read_string(raw.decode('gb18030'))
                inis[role] = tuple(ini.getint(section, 'cloth', fallback=0) for section in ('stand', *ACTION))
                ini_paths[role] = proof
    bindings = inis | cfgs
    routes = []
    for role in roles:
        cloth = 10001 + 100*role
        expected = (cloth, *(cloth+gate_offset for _, _, gate_offset in ACTION.values()))
        if (roster[role] != ROLES[role] or inis[role] != expected or bindings[role] != expected
                or (role in cfgs) != (role == 8)):
            raise ValueError(f'Role{role} identity, default cloth or gate differs')
        for i, (action, (_, code, gate_offset)) in enumerate(ACTION.items(), 1):
            native = f'object/cloth/cloth{cloth}_{action}.img'
            gate = cloth + gate_offset
            lookalike = f'object/cloth/cloth{gate}_{action}.img'
            consumers = sorted(owner for owner, row in bindings.items() if row[0] == cloth and row[i] > 0)
            if (consumers != [role] or ids[action] != code or native not in entries or native in loose
                    or lookalike in (entries.keys() | loose)):
                raise ValueError(f'Unconfirmed own cloth bank: {native}')
            routes.append({'roleId': role, 'identity': ROLES[role], 'nativePath': native,
                           'roleIni': ini_paths[role], 'roleCfg': cfg_paths.get(role),
                           'action': action, 'gate': gate, 'actionCode': code,
                           'typedAssetKey': 22 << 24 | cloth << 8 | code, 'defaultConsumers': consumers})
    return {'sourceClientSha256': exe, 'sourceIndexSha256': idx, 'sourcePackageSha256': pkg,
            'loaderEvidence': IO['record'](source_path), 'routes': routes}


def slices(role, action):
    name = ROLES[role]
    master = HERE / f'{name}-{action}-master.png'
    identity = ROOT / f'assets/characters/classics-masters-v1/{name}/master-rgba.png'
    reference = STYLE / f'{action}-master.png'
    receipt_path = master.with_suffix('.png.generation.json')
    receipt = IO['read'](receipt_path)
    if [ROOT / item['file'] for item in receipt['references']] != [identity, reference]:
        raise ValueError(f'ImageGen references differ for Role{role} {action}')
    for item in (receipt, receipt['prompt'], *receipt['references']):
        if IO['record'](ROOT/item['file'])['sha256'] != item['sha256']:
            raise ValueError(f'An image generation file differs: {item["file"]}')
    columns, rows = GRIDS[role, action]
    count = max(PHASES[role, action]) + 1
    cells = []
    with Image.open(master) as sheet:
        if (sheet.mode != 'RGBA' or sheet.getchannel('A').getextrema()[0] != 0
                or sheet.size != (receipt['width'], receipt['height'])):
            raise ValueError(f'Expected the reviewed transparent image at {master.name}')
        for i in range(count):
            row, col = divmod(i, columns)
            row_cuts = TRIGGER_ROWS[role] if action == 'trigger' else tuple(sheet.height*j//rows for j in range(rows+1))
            if row_cuts[-1] != sheet.height:
                raise ValueError(f'{master.name} no longer has its reviewed row boundaries')
            adjacent = (role, action, col) == (18, 'trigger', 0) and row < 2
            if adjacent:
                # The first left boot and next crown have adjacent soft edges.
                # Their solid silhouettes are on opposite sides of pixel 273.
                row_cuts = (0, 273, *row_cuts[2:])
            x, y = col*sheet.width//columns, row_cuts[row]
            tile = sheet.crop((x,y,(col+1)*sheet.width//columns,row_cuts[row+1]))
            bounds = IRON['SUPPORT']['bounds_at'](tile, SOURCE_CROP_ALPHA)
            left, top, right, bottom = bounds if bounds else (0, 0, tile.width, tile.height)
            margins = (left, top if not (adjacent and row==1) else 2,
                       tile.width-right, tile.height-bottom if not (adjacent and row==0) else 2)
            if not bounds or min(margins) < 2:
                raise ValueError(f'{master.name} cel {i} crosses a reviewed cell edge')
            tile.putalpha(tile.getchannel('A').point(lambda a:a if a>=18 else 0))
            left, top, right, bottom = bounds
            cells.append((tile.crop(bounds), [x+left,y+top,x+right,y+bottom]))
    return cells, IO['record'](receipt_path)


def encode(role, action, original, cels, check):
    metadata, _ = NATIVE['inspect_native'](original, metadata_only=True)
    slots = metadata['frames']
    phases = PHASES[role, action]
    if (metadata['declaredCanvas'] != [100,100] or metadata['directions'] != 1
            or any(slot['empty'] or slot['pixelMode'] != 3 for slot in slots)
            or IRON['phase_order'](slots) != phases):
        raise ValueError(f'Role{role} {action} native shape or alias map differs')
    replacement = {}
    for slot, index in zip(slots, phases, strict=True):
        ink = cels[index][0]
        width, height = slot['width'], slot['height']
        sprite = IRON['SUPPORT']['resize'](ink,width-1,height-1)
        canvas = Image.new('RGBA',(width,height))
        canvas.alpha_composite(sprite,((width-sprite.width)//2,height-sprite.height))
        replacement[slot['index']] = canvas
    packed, after, decoded = NATIVE['replace_frames'](original,replacement)
    if (IO['framing'](original,slots) != IO['framing'](packed,after['frames'])
            or IRON['phase_order'](after['frames']) != phases):
        raise ValueError(f'Role{role} {action} encoded shape or alias map differs')
    records = []
    for slot, image in decoded:
        i = slot['index']
        bounds = IRON['SUPPORT']['bounds_at'](image, 32)
        if not bounds or bounds[3] < image.height-2 or bounds[3]-bounds[1] < min(34,image.height-4):
            raise ValueError(f'Role{role} {action} frame {i} shrank or lost its native contact')
        record = IO['png_write'](HERE/ROLES[role]/action/f'frame-{i:02}.png',image,check)
        records.append({'index':i, **record, 'sourceCel':phases[i], 'sourceCropLTRB':cels[phases[i]][1],
                        'nativeOffset':slot['frameOffset'], 'decodedAlpha':IO['measure'](image)})
    preview = IO['png_write'](HERE/ROLES[role]/f'{action}-native-contact.png',IRON['contact'](action,decoded),check)
    return packed, metadata, records, preview


def build(check, roles):
    package, index, entries = SHARED['indexed'](SOURCE)
    audited = registration(entries,roles)
    if (IO['digest'](package),IO['digest'](index)) != (audited['sourcePackageSha256'],audited['sourceIndexSha256']):
        raise ValueError('Extracted fixed package differs from the original archive')
    items, witnesses, originals, previews = [], [], [], []
    for binding in audited['routes']:
        role, action, path = (binding[key] for key in ('roleId','action','nativePath'))
        entry = entries[path]
        stock, compressed = READER.unpack_resource(package,entry)
        pin = HASHES[role, action]
        if IO['digest'](stock) != pin:
            raise ValueError(f'Expected original registered bytes at {path}')
        cels, receipt = slices(role,action)
        packed, shape, frames, preview = encode(role,action,stock,cels,check)
        source = {'nativePath':path,'sourceSha256':pin,'sourcePacked':True,'sourceLoose':False}
        item = IO['write'](HERE/ROLES[role]/Path(path).name,packed,check)
        items.append({**source,**item,'frames':frames})
        witnesses.append({**source,'sourcePackageEntry':entry,'sourceCompressedSha256':compressed,'metadata':shape})
        originals.append(receipt)
        previews.append(preview)
    output = HERE / ('stock-overlay' if len(roles)>1 else f'role{roles[0]}-stock-overlay')
    contract = {'schemaVersion':1,'sourceArchiveSha256':READER.ARCHIVE_SHA256,'sourcePackage':{'sha256':IO['digest'](package)},
                'sourceIndex':{'sha256':IO['digest'](index)},'items':witnesses}
    manifest = output/'manifest.json'
    IO['json_write'](manifest,{'schemaVersion':1,'purpose':__doc__,'items':items,'originals':originals,'previews':previews,
                               'sourceContract':IO['json_write'](output/'source-contract.json',contract,check),
                               'routingEvidence':IO['json_write'](output/'routing-evidence.json',audited,check),
                               'nativeRuntimeVerified':False,'userVisualAccepted':False},check)
    print(f'{len(items)} ordinary native paths and {sum(len(item["frames"]) for item in items)} draw positions.')
    return manifest, contract


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--role', type=int, choices=ROLES)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    args = parser.parse_args()
    manifest, contract = build(args.check,(args.role,) if args.role else tuple(ROLES))
    if args.fixture:
        FIXTURE['fixture'](SOURCE,manifest,contract,args.check)
