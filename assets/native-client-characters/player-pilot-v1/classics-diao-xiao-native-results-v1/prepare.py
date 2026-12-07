"""Register the original Diao Chan and Xiao Qiao victory, retreat and loss art."""

import argparse
from configparser import RawConfigParser
from pathlib import Path
import re
import runpy
import struct
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
DEFEATS = runpy.run_path(str(HERE.parent / 'classics-native-defeats-v1/prepare.py'))
VICTORY, ROOT, SOURCE, IO, NATIVE, READER, FIXTURE, PREFIX = (
    DEFEATS[key] for key in ('VICTORY', 'ROOT', 'SOURCE', 'IO', 'NATIVE', 'READER', 'FIXTURE', 'PREFIX')
)
INDEXED = DEFEATS['indexed']
CANVAS = (100, 100)
ROLES = {2: 'diao-chan', 5: 'xiao-qiao'}
ACTIONS = {'win': (4, 10, 3), 'die': (3, 6, 4), 'lose': (5, 8, 4)}
WIN_ORDER = {2: (0, 1, 2), 5: (0, 1, 2, 3)}
DEFEAT_ORDER = (4, 5, 4, 5)
WIN_FLOORS = {2: (81, 81, 67), 5: (81, 81, 76, 81)}
DEFEAT_FLOORS = {2: (81, 81, 81, 81), 5: (82, 82, 82, 82)}
# Rectangles were reviewed against the alpha-connected figure boundaries. The third Xiao Qiao pose
# crosses the nominal grid division; its whole folding fan belongs to the third figure.
CELLS = {
    'diao-chan': ((101, 21, 378, 422), (540, 14, 808, 421), (974, 12, 1257, 399),
                  (1425, 21, 1666, 421), (121, 467, 366, 872), (555, 482, 806, 872)),
    'xiao-qiao': ((4, 124, 315, 554), (315, 114, 608, 554), (610, 106, 937, 520),
                  (960, 125, 1226, 555), (48, 720, 305, 1156), (347, 744, 610, 1149)),
}
SHEET_SIZE = {'diao-chan': (1774, 887), 'xiao-qiao': (1254, 1254)}
ART_HEIGHTS = {'diao-chan': (54, 51, 51, 51, 51, 48), 'xiao-qiao': (54, 51, 54, 51, 48, 50)}
# Contact toe centers from the reviewed frames, in full-sheet coordinates.
FOOT_CENTERS_X = {'diao-chan': (232, 664, 1098, 1551, 241, 674),
                  'xiao-qiao': (172, 472, 773, 1104, 168, 457)}


def routes(archive, stock_entries, live, roles=ROLES):
    fixed = IO['read'](VICTORY['ROUTING'])
    exe = IO['digest'](archive.read(PREFIX + 'Client.exe'))
    idx = IO['digest'](archive.read(PREFIX + 'data/object.idx'))
    if (exe, idx) != (fixed['sourceClientSha256'], fixed['sourcePackageIndexSha256']):
        raise ValueError('Archived executable and index disagree with the audited cloth path')
    if live and IO['digest']((live/'Client.exe').read_bytes()) != exe:
        raise ValueError('The selected client no longer matches the fixed cloth path code')
    observed_codes = {slot['slot']: slot['id'] for slot in fixed['items'][0]['enabledSlots']}
    if any(observed_codes[name] != code for name, (_, code, _) in ACTIONS.items()):
        raise ValueError('The native action suffix codes changed')

    pattern = re.compile(re.escape(PREFIX) + r'object/player/player(\d+)\.(ini|cfg)', re.I)
    ini, bindings, compiled = {}, {}, set()
    loose_paths = {name.lower().removeprefix(PREFIX.lower()) for name in archive.namelist()}
    for name in sorted(archive.namelist(), key=lambda name: name.lower().endswith('.cfg')):
        found = pattern.fullmatch(name)
        if found is None:
            continue
        role = int(found[1])
        raw = archive.read(name)
        if found[2].lower() == 'cfg':
            if len(raw) != 532:
                raise ValueError(f'Unexpected cloth role configuration byte length at {name}')
            flags = struct.unpack_from('<7I', raw, 13 * 28)
            bindings[role] = (flags[0], *(flags[slot] for slot, _, _ in ACTIONS.values()))
            compiled.add(role)
        else:
            ini[role] = (name.removeprefix(PREFIX), IO['digest'](raw))
            parser = RawConfigParser()
            parser.read_string(raw.decode('gb18030'))
            bindings[role] = tuple(parser.getint(action, 'cloth', fallback=0) for action in ('stand', *ACTIONS))

    roster = {row['plannedNativeRoleId']: row['slug'] for row in IO['read'](VICTORY['ROSTER'])['characters']}
    scoped = []
    for role, identity in roles.items():
        base, *gates = bindings[role]
        ini_path, ini_sha = ini[role]
        if role in compiled or base != 10001 + 100 * role or roster[role] != identity:
            raise ValueError(f'Unexpected source default bank for {identity}')
        if live and (IO['digest']((live/ini_path).read_bytes()) != ini_sha or (live/ini_path).with_suffix('.cfg').exists()):
            raise ValueError(f'Live role configuration differs for {identity}')
        for i, ((action, (_, code, increment)), gate) in enumerate(zip(ACTIONS.items(), gates, strict=True), start=1):
            path = f'object/cloth/cloth{base}_{action}.img'
            gate_path = f'object/cloth/cloth{gate}_{action}.img'
            owners = sorted(key for key, owned in bindings.items() if owned[0] == base and owned[i] > 0)
            if (owners != [role] or gate != base + increment or path not in stock_entries
                    or path in loose_paths or gate_path in stock_entries or gate_path in loose_paths
                    or (live and (live/path).exists())):
                raise ValueError(f'Expected an unshadowed and unique default cloth path at {path}')
            scoped.append({'roleId': role, 'identity': identity, 'action': action, 'actionCode': code,
                           'resourceKey': 22 << 24 | base << 8 | code, 'iniPath': ini_path, 'iniSha256': ini_sha,
                           'nativePath': path, 'baseClothId': base, 'configuredGate': gate, 'defaultConsumers': owners,
                           'absentGateNumberPath': gate_path})
    return {'schemaVersion': 1, 'clientExeSha256': exe, 'stockPackageIndexSha256': idx,
            'numberedIniConsumersScanned': len(ini), 'numberedCfgConsumersScanned': len(compiled), 'actions': scoped}


def master(identity, check, folder=HERE, sheet=None):
    sheet = sheet or {'name':'master','size':SHEET_SIZE[identity],'cells':CELLS[identity]}
    stem = sheet['name']
    path = folder/identity/f'{stem}.png'
    reference = ROOT/'assets/characters/classics-masters-v1'/identity/'master.json'
    expected = IO['read'](reference)['packagedMaster']
    if IO['record'](ROOT/expected['file']) != expected:
        raise ValueError(f'Original character identity reference differs at {identity}')
    prefix = '' if stem == 'master' else f'{stem}-'
    tool_receipt = folder/identity/f'{prefix}tool-output.txt'
    service_name = tool_receipt.read_text(encoding='ascii').strip()
    raw = path.read_bytes()
    stamp = re.search(rb'c2pa\.created[^\d]{1,16}(20[\d:T.Z-]+Z)', raw)
    if not re.fullmatch(r'exec-[a-f0-9-]{36}\.png',service_name) or stamp is None:
        raise ValueError(f'Original atlas is missing image tool provenance at {identity}')
    with Image.open(path) as image:
        if (image.mode != 'RGBA' or image.size != tuple(sheet['size'])
                or image.getchannel('A').getextrema()[0] != 0 or image.getchannel('A').getextrema()[1] < 250):
            raise ValueError(f'The generated atlas does not match the reviewed source alpha and canvas for {identity}')
        cels = []
        for index, bounds in enumerate(sheet['cells']):
            tile = image.crop(bounds)
            # Respect the source edge matte while clearing the low-opacity field around each independent figure.
            alpha = tile.getchannel('A').point(lambda value: max(0, min(255, round((value-99)*255/148))))
            occupied = alpha.point(lambda value: 255 if value >= 32 else 0).getbbox()
            if occupied is None or any(extent <= 0 for extent in (*occupied[:2],
                    tile.width-occupied[2], tile.height-occupied[3])):
                raise ValueError(f'The original figure clips or joins a neighbor at {identity} atlas cell {index}')
            tile.putalpha(alpha)
            cels.append((tile.crop(occupied), bounds[0] + occupied[0]))
    source = IO['json_write'](folder/identity/f'{stem}.png.generation.json', {
        **IO['record'](path), 'sourceTool': 'image_gen', 'route': 'built-in', 'toolOutput': service_name,
        'submittedParameters': {'transparent_background': True},
        'generatedAt': stamp[1].decode('ascii'), 'actualModel': None, 'actualQuality': None,
        'reference': expected, 'prompt': IO['record'](folder/identity/f'{prefix}prompt.txt'),
        'toolOutputReceipt': IO['record'](tool_receipt), 'reviewedCells': [list(box) for box in sheet['cells']],
    }, check)
    return cels, source


def register(identity, cell, cel, frame, floor, design=None):
    picture, crop_left = cel
    heights = design['heights'] if design else ART_HEIGHTS[identity]
    contacts = design['footCentersX'] if design else FOOT_CENTERS_X[identity]
    height = heights[cell]
    width = round(picture.width * height / picture.height)
    limit = design['maxWidths'][cell] if design else width
    target_width = min(width, limit)
    if target_width / width < 0.88:
        raise ValueError(f'The narrow native pose needs a more compact original drawing at {identity} cell {cell}')
    size = (target_width,height)
    art = picture.convert('RGBa').resize(size,Image.Resampling.LANCZOS).convert('RGBA')
    contact_scale = target_width / picture.width if target_width < width else height / picture.height
    root_x = round((contacts[cell] - crop_left) * contact_scale)
    left, top = frame['frameOffset']
    right, bottom = left + frame['width'], top + frame['height']
    if bottom != floor:
        raise ValueError(f'Unexpected native floor at {identity} cell {cell}')
    artwork_x = 49 - root_x
    if design:
        aligned_x = min(max(artwork_x,left),right-target_width)
        if abs(artwork_x-aligned_x)>3:
            raise ValueError(f'The artwork needs a different contact pose at {identity} cell {cell}')
        artwork_x = aligned_x
    origin = (artwork_x, floor - height)
    canvas = Image.new('RGBA',CANVAS)
    canvas.alpha_composite(art,origin)
    visible = IO['alpha'](canvas,8)['bounds']
    if visible is None or not (left <= visible[0] < visible[2] <= right
            and top <= visible[1] < visible[3] <= bottom and visible[3] >= floor-1 and visible[3]-visible[1] >= 46):
        raise ValueError(f'Native action window clips or loses the feet for {identity} cell {cell}: {visible} in {(left,top,right,bottom)}')
    return canvas.crop((left,top,right,bottom)), {'atlasCel': cell,'alpha8ActorBounds': visible,
                                                'nativeGroundY': floor,'artOrigin': list(origin),'artSize': list(size)}


def preview(rows):
    sheet = Image.new('RGBA',(824, (len(rows)//2)*200),'#28443b')
    draw = ImageDraw.Draw(sheet)
    for line,(identity,action,frames) in enumerate(rows):
        column, line_y = line % 2, line // 2 * 200
        x0 = column * 412
        draw.text((x0+10,line_y+10),f'{identity}  {action}',fill='#f9eed0')
        for index,(frame,art) in enumerate(frames):
            x, y = x0 + index * 101 + 2,line_y + 33
            actor = Image.new('RGBA',CANVAS)
            actor.alpha_composite(art,tuple(frame['frameOffset']))
            sheet.alpha_composite(actor,(x,y))
            floor = frame['frameOffset'][1]+frame['height']
            draw.line((x+2,y+81,x+98,y+81),fill='#6e8c7b')
            draw.text((x+8,y+105),f'{index+1}  floor {floor}',fill='#e3d7af')
    return sheet


def prepare(base, output, check, live, *, folder=HERE, designs=None, purpose=__doc__):
    stock_package, _, stock_entries = INDEXED(SOURCE)
    base_package, base_index, base_entries = INDEXED(base)
    roles = {role:design['identity'] for role,design in designs.items()} if designs else ROLES
    with ZipFile(SOURCE/'QQTang-Local-v1.3.4.zip') as archive:
        route = routes(archive,stock_entries,live,roles)
        if IO['digest'](stock_package) != IO['digest'](archive.read(PREFIX+'data/object.pkg')):
            raise ValueError('The unpacked baseline package differs from the fixed archive')
    sources = {}
    for role,identity in roles.items():
        if designs:
            sheets = [master(identity,check,folder,sheet) for sheet in designs[role]['sheets']]
            sources[identity] = ([cel for cells,_ in sheets for cel in cells], [ref for _,ref in sheets])
        else:
            sources[identity] = master(identity,check)
    manifests, contracts, previews, retreats = [], [], [], {}
    for row in route['actions']:
        role, identity, action, name = (row[key] for key in ('roleId','identity','action','nativePath'))
        native, compressed = READER.unpack_resource(stock_package,stock_entries[name])
        if READER.unpack_resource(base_package,base_entries[name]) != (native,compressed):
            raise ValueError(f'The prepared baseline already changes {name}')
        before,_ = NATIVE['inspect_native'](native,metadata_only=True)
        frames = before['frames']
        design = designs[role] if designs else None
        if design:
            stage = 'win' if action == 'win' else 'defeat'
            order,floors = design[stage+'Order'],design[stage+'Floors']
        else:
            order,floors = (WIN_ORDER[role],WIN_FLOORS[role]) if action == 'win' else (DEFEAT_ORDER,DEFEAT_FLOORS[role])
        stock_aliases = list(dict.fromkeys(frame['encodedPixelSha256'] for frame in frames))
        distinct = tuple(stock_aliases.index(f['encodedPixelSha256']) for f in frames)
        artist_aliases = list(dict.fromkeys(order))
        if (before['directions'] != 1 or before['declaredCanvas'] != list(CANVAS)
                or distinct != tuple(artist_aliases.index(i) for i in order)):
            raise ValueError(f'Unexpected native phase declaration at {name}')
        registered = {i:register(identity,cell,sources[identity][0][cell],frame,floor,design)
                      for i,(cell,frame,floor) in enumerate(zip(order,frames,floors,strict=True))}
        asset,_,decoded = NATIVE['replace_frames'](native,{i:value[0] for i,value in registered.items()})
        after,_ = NATIVE['inspect_native'](asset,metadata_only=True)
        if IO['framing'](native,frames) != IO['framing'](asset,after['frames']):
            raise ValueError(f'Native non-pixel framing changed at {name}')
        new_aliases = list(dict.fromkeys(frame['encodedPixelSha256'] for frame in after['frames']))
        if distinct != tuple(new_aliases.index(f['encodedPixelSha256']) for f in after['frames']):
            raise ValueError(f'The decoded native artwork does not preserve the unique poses and repeats at {name}')
        if action == 'die':
            retreats[role] = asset
        if action == 'lose' and retreats[role] != asset:
            raise ValueError(f'The original identical defeat and loss banks no longer match for {identity}')
        if action != 'lose':
            previews.append((identity,action,decoded))
        projected = []
        for slot,image in decoded:
            index = slot['index']
            alpha = IO['measure'](image)
            bounds = alpha['8']['bounds']
            if bounds is None or bounds[3]+slot['frameOffset'][1] < floors[index]-2:
                raise ValueError(f'Defeat or victory feet float after native quantization at {name} frame {index}')
            projected.append({'index':index,**IO['png_write'](folder/identity/action/f'{index:02}.png',image,check),
                              **registered[index][1],'nativeFrameOffset':slot['frameOffset'],'decodedAlpha':alpha})
        ref = {'nativePath':name,'sourceSha256':IO['digest'](native),'sourcePacked':True,'sourceLoose':False}
        manifests.append({**ref,**IO['write'](folder/identity/Path(name).name,asset,check),'frames':projected})
        contracts.append({**ref,'sourcePackageEntry':base_entries[name],'sourceCompressedSha256':compressed,'metadata':before})
    contract = {'schemaVersion':1,'sourceArchiveSha256':READER.ARCHIVE_SHA256,
                'sourcePackage':{'sha256':IO['digest'](base_package)},'sourceIndex':{'sha256':IO['digest'](base_index)},
                'items':contracts}
    manifest = output/'manifest.json'
    IO['json_write'](manifest, {'schemaVersion':1,'purpose':purpose,'items':manifests,
        'sourceContract':IO['json_write'](output/'source-contract.json',contract,check),
        'routing':IO['json_write'](folder/'routing-evidence.json',route,check),
        'preview':IO['png_write'](folder/'preview.png',preview(previews),check),
        'originalAtlases':{key:record for key,(_,record) in sources.items()},
        'nativeRuntimeVerified':False,'userVisualAccepted':False},check)
    return manifest,contract


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    parser.add_argument('--base-data',type=Path,default=SOURCE)
    parser.add_argument('--verify-client',type=Path)
    args = parser.parse_args()
    base = args.base_data.resolve(strict=True)
    output = HERE/('diao-xiao-result-stock-v1' if base == SOURCE else 'diao-xiao-result-overlay-v1')
    manifest,contract = prepare(base,output,args.check,args.verify_client)
    if args.fixture:
        FIXTURE['fixture'](base,manifest,contract,args.check)
    print('Diao Chan and Xiao Qiao native result art: 6 resources, 23 frame positions.')


if __name__ == '__main__':
    main()
