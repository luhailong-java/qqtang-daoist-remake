"""Fit painted Tang Seng results to the verified Role6 native action banks."""

import argparse
from configparser import RawConfigParser
from pathlib import Path
import re
import runpy
import struct
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
TOOL = runpy.run_path(str(HERE.parent/'classics-native-defeats-v1/prepare.py'))
ROOT, SOURCE, IO, NATIVE, READER, FIXTURE, PREFIX = (TOOL[key] for key in
    ('ROOT', 'SOURCE', 'IO', 'NATIVE', 'READER', 'FIXTURE', 'PREFIX'))
LOSS = runpy.run_path(str(HERE.parent/'classics-zhuge-liang-native-loss-v1/prepare.py'))
WIN = ((29,23,43,58), (27,28,46,53), (29,23,43,58))
CRY = ((15,28,70,53), (13,31,74,50))
ROUTES = {'win': (4,10,10604,WIN,(0,1,2)),
          'die': (3,6,10605,CRY,(0,1,0,1)),
          'lose': (5,8,10605,CRY,(0,1,0,1))}


def registration(entries):
    with ZipFile(SOURCE/'QQTang-Local-v1.3.4.zip') as archive:
        loader = IO['read'](TOOL['VICTORY']['ROUTING'])
        exe = IO['digest'](archive.read(PREFIX+'Client.exe'))
        idx = IO['digest'](archive.read(PREFIX+'data/object.idx'))
        if (exe, idx) != (loader['sourceClientSha256'], loader['sourcePackageIndexSha256']):
            raise ValueError('The audited game loader or original index changed')
        codes = {slot['slot']: slot['id'] for slot in loader['items'][0]['enabledSlots']}
        bindings = {}
        loose = set()
        pattern = re.compile(r'object/player/player(\d+)\.(ini|cfg)')
        ini_hash = None
        for member in sorted(archive.namelist(), key=lambda name:name.casefold().endswith('.cfg')):
            name = member.casefold().removeprefix(PREFIX.casefold())
            loose.add(name)
            match = pattern.fullmatch(name)
            if not match:
                continue
            raw = archive.read(member)
            if match[2] == 'cfg':
                values = struct.unpack_from('<7I',raw,13*28)
                row = (values[0],*(values[route[0]] for route in ROUTES.values()))
            else:
                config = RawConfigParser()
                config.read_string(raw.decode('gb18030'))
                row = tuple(config.getint(section,'cloth',fallback=0) for section in ('stand',*ROUTES))
                if int(match[1]) == 6:
                    ini_hash = IO['digest'](raw)
            bindings[int(match[1])] = row
    roster_path = TOOL['VICTORY']['ROSTER']
    roster = IO['read'](roster_path)['characters']
    if not any(row['plannedNativeRoleId'] == 6 and row['slug'] == 'tang-seng' for row in roster):
        raise ValueError('Role6 no longer selects Tang Seng')
    if bindings[6] != (10601,10604,10605,10605) or 'object/player/player6.cfg' in loose or not ini_hash:
        raise ValueError('The audited Role6 binding changed')
    results = []
    for slot,(action,(_,code,gate,_,_)) in enumerate(ROUTES.items(),1):
        native = f'object/cloth/cloth10601_{action}.img'
        lookalike = f'object/cloth/cloth{gate}_{action}.img'
        owners = [role for role,row in bindings.items() if row[0] == 10601 and row[slot] > 0]
        if owners != [6] or codes[action] != code or native not in entries or native in loose or lookalike in entries or lookalike in loose:
            raise ValueError(f'Original sole-owner action lane changed: {native}')
        results.append({'nativePath':native,'action':action,'code':code,'slotGate':gate,'defaultConsumers':owners})
    return {'roleId':6,'identity':'tang-seng','roster':IO['record'](roster_path),'roleIniSha256':ini_hash,
            'sourceClientSha256':exe,'sourceIndexSha256':idx,'routes':results}


def slices(kind,count):
    proof = IO['read'](HERE/f'{kind}-master.png.generation.json')
    if len(proof['references']) != 2:
        raise ValueError(f'Expected the exact character and project style references for {kind}')
    for item in [proof,proof['prompt'],*proof['references']]:
        if IO['record'](ROOT/item['file'])['sha256'] != item['sha256']:
            raise ValueError(f'Generation bytes differ: {item["file"]}')
    with Image.open(ROOT/proof['file']) as atlas:
        if atlas.mode != 'RGBA' or atlas.getchannel('A').getextrema() != (0,255):
            raise ValueError(f'{kind}: expected a genuine transparent source')
        for i in range(count):
            cell = atlas.crop((i*atlas.width//count,0,(i+1)*atlas.width//count,atlas.height))
            if kind == 'loss':
                cell.putalpha(cell.getchannel('A').point(lambda a:max(0, min(255,round((a-118)*255/133)))))
            alpha = cell.getchannel('A')
            box = alpha.point(lambda a:255 if a >= 32 else 0).getbbox()
            if not box or min(*box[:2],cell.width-box[2],cell.height-box[3]) < 6:
                raise ValueError(f'{kind} phase {i}: clipped or missing painted cel')
            yield cell.crop(box)


def fit(cel, frame, action):
    width,height = frame['width'],frame['height']
    if action == 'win':
        fit_height = height-1
        fit_width = min(width-2,round(cel.width*fit_height/cel.height*1.15))
    else:
        fit_width, fit_height = width-2,height-1
    ratios = (fit_width/cel.width,fit_height/cel.height)
    if max(ratios)/min(ratios) > 1.36:
        raise ValueError('Fitting would exceed the original silhouette tolerance')
    painted = cel.convert('RGBa').resize((fit_width,fit_height),Image.Resampling.LANCZOS).convert('RGBA')
    window = Image.new('RGBA',(width,height))
    window.alpha_composite(painted,((width-fit_width)//2,height-fit_height))
    return window


def build(check):
    package,index,entries = TOOL['indexed'](SOURCE)
    evidence = registration(entries)
    source = {action: READER.unpack_resource(package,entries[row['nativePath']])
              for row in evidence['routes'] for action in (row['action'],)}
    if source['die'][0] != source['lose'][0]:
        raise ValueError('Role6 death and defeat no longer use the same original expressions')
    art = {'win':list(slices('win',3)), 'die':list(slices('loss',2))}
    art['lose'] = art['die']
    board = Image.new('RGBA',(416,3*125),'#29463d')
    labels = ImageDraw.Draw(board)
    items, contracts = [], []
    for line,row in enumerate(evidence['routes']):
        path, action = row['nativePath'], row['action']
        original, packed_hash = source[action]
        meta, _ = NATIVE['inspect_native'](original,metadata_only=True)
        frames = meta['frames']
        *_, windows, order = ROUTES[action]
        original_aliases = list(dict.fromkeys(frame['encodedPixelSha256'] for frame in frames))
        actual_order = tuple(original_aliases.index(frame['encodedPixelSha256']) for frame in frames)
        actual_windows = tuple((*frame['frameOffset'],frame['width'],frame['height']) for frame in frames)
        if (meta['declaredCanvas'],meta['directions'],actual_order,actual_windows) != ([100,100],1,order,tuple(windows[i] for i in order)):
            raise ValueError(f'{path}: original frame registration changed')
        prepared = {i:fit(art[action][choice],frames[i],action) for i,choice in enumerate(order)}
        packed, after, decoded = NATIVE['replace_frames'](original,prepared)
        if IO['framing'](original,frames) != IO['framing'](packed,after['frames']):
            raise ValueError(f'{path}: a non-pixel byte changed')
        after_aliases = list(dict.fromkeys(frame['encodedPixelSha256'] for frame in after['frames']))
        if tuple(after_aliases.index(frame['encodedPixelSha256']) for frame in after['frames']) != order:
            raise ValueError(f'{path}: painted phase reuse differs')
        records = []
        for i,(frame,raster) in enumerate(decoded):
            shape = IO['measure'](raster)
            bound = shape['32']['bounds']
            if not bound or bound[3] < frame['height']-2:
                raise ValueError(f'{path}: frame {i} lost the native floor')
            if action != 'win':
                LOSS['blue_tears'](raster)
            x,y = 104*i,125*line
            x_offset,y_offset = frame['frameOffset']
            board.alpha_composite(raster,(x+x_offset,y+y_offset+10))
            labels.text((x+4,y+4),f'{action} {i}',fill='#f0e6cb')
            records.append({**IO['png_write'](HERE/action/f'frame-{i:02}.png',raster,check),
                            'index':i,'nativeOffset':frame['frameOffset'],'decodedAlpha':shape})
        installed = {**IO['write'](HERE/Path(path).name,packed,check),'nativePath':path,
                     'sourceSha256':IO['digest'](original),'sourcePacked':True,'sourceLoose':False,'frames':records}
        items.append(installed)
        contracts.append({key:installed[key] for key in ('nativePath','sourceSha256','sourcePacked','sourceLoose')}|
                         {'sourcePackageEntry':entries[path], 'sourceCompressedSha256':packed_hash, 'metadata':meta})
    output = HERE/'stock-overlay'
    contract = {'schemaVersion':1,'sourceArchiveSha256':READER.ARCHIVE_SHA256,
                'sourcePackage':{'sha256':IO['digest'](package)},'sourceIndex':{'sha256':IO['digest'](index)},'items':contracts}
    manifest = output/'manifest.json'
    IO['json_write'](manifest, {'schemaVersion':1,'purpose':__doc__,'items':items,
                               'sourceContract':IO['json_write'](output/'source-contract.json',contract,check),
                               'routingEvidence':IO['json_write'](HERE/'routing-evidence.json',evidence,check),
                               'preview':IO['png_write'](HERE/'preview.png',board,check),
                               'nativeRuntimeVerified':False,'userVisualAccepted':False}, check)
    return manifest, contract


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    args = parser.parse_args()
    manifest,contract = build(args.check)
    if args.fixture:
        FIXTURE['fixture'](SOURCE,manifest,contract,args.check)
