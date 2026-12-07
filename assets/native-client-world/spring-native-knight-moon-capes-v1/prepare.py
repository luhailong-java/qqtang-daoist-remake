"""Register two original short capes in the native four-direction back-adornment banks."""

import argparse
import json
from pathlib import Path
import re
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
HEAD = runpy.run_path(str(HERE.parent / 'spring-native-sun-moon-head-hearts-v1/prepare.py'))
IO, CODEC, READER = (HEAD[key] for key in ('IO', 'CODEC', 'READER'))
PILOT = HEAD['PILOT']
GEOMETRY = HERE / 'source-geometry.json'
OVERLAY = HERE / 'knight-moon-capes-loose-overlay-v1'
STYLE = ROOT / 'assets/items/back-adornments/honor-capes/icons/148-honor-cape-honor-capes-inventory-v3.png'
LAYER_PROOF = PILOT / 'classics-lin-wardrobe-travel-anchors-v1/travel-anchor-evidence.json'
LIN = PILOT / 'classics-lin-native-locomotion-v1/manifest.json'
ITEMS = {201: (26, '青翎巡衣'), 202: (27, '月巡银缀披')}
LAYER_INI = 'object/player/player_z.ini'
LAYER_CFG = 'object/player/player_z.cfg'
ACTIONS = ('stand', 'walk')
PHASES = (0, 1, 2, 3, 2, 1)


def original_actors():
    roles = {}
    for role in ('Guan Yu','Zhao Yun'):
        paths = HEAD['ACTORS'][role]
        flows = {}
        for action in ACTIONS:
            flows[action] = {}
            for part, path in paths.items():
                if action == 'walk':
                    actual = path
                else:
                    text = path.as_posix().replace('/walk/', '/stand/').replace('_walk.img', '_stand.img')
                    actual = Path(text.replace('classics-zhao-yun-native-default-walk-v1',
                                               'classics-zhao-yun-native-default-stand-v1'))
                flows[action][part] = IO['record'](actual)
        roles[role] = flows
    roles['Lin Chong'] = {action:{} for action in ACTIONS}
    for entry in IO['read'](LIN)['items']:
        path = entry['nativePath']
        part = path.split('/')[1]
        action = next(action for action in ACTIONS if path.endswith(f'_{action}.img'))
        roles['Lin Chong'][action][part] = {key:entry[key] for key in ('file','sha256')}
    return roles


def decoded(raw, count):
    metadata, _ = CODEC['inspect_native'](raw, metadata_only=True)
    if (metadata['declaredCanvas'], metadata['directions'], metadata['frameCount'],
        metadata['trailingByteLength']) != ([100,100],4,count,0):
        raise ValueError('Unexpected native role or cape frame structure')
    return [(frame, CODEC['decode_native_frame'](raw,frame)) for frame in metadata['frames']]


def load_actors(source):
    return {name:{action:{part:decoded(HEAD['checked'](row).read_bytes(),4 if action=='stand' else 24)
                         for part,row in layers.items()} for action,layers in flows.items()}
            for name,flows in source.items()}


def isolated_atlas(item, check):
    folder = HERE / str(item)
    path = folder / 'master.png'
    prompt = IO['record'](folder/'prompt.txt')
    returned = (folder/'tool-output.txt').read_text(encoding='ascii').strip()
    timestamp = re.search(rb'c2pa\.created[^\d]{1,16}(20[\d:T.Z-]+Z)', path.read_bytes())
    if not timestamp or not re.fullmatch(r'exec-[a-f0-9-]{36}\.png', returned):
        raise ValueError(f'Original generation evidence is missing at item {item}')
    with Image.open(path) as image:
        if image.mode!='RGBA' or image.getchannel('A').getextrema()[0]!=0:
            raise ValueError('An original cape atlas needs transparent RGBA cells')
        alpha = image.getchannel('A')
        original, cells = image.copy(), []
        for direction in range(3):
            top, bottom = direction*image.height//3, (direction+1)*image.height//3
            matte = alpha.crop((0,top,image.width,bottom)).point(lambda v:255 if v>=100 else 0)
            projection = matte.getprojection()[0]
            cuts = [0]
            for col in (1,2,3):
                ideal = col*image.width//4
                x = min(range(ideal-24,ideal+24), key=lambda x:(projection[x],abs(x-ideal)))
                if projection[x]:
                    raise ValueError(f'Cape droplets cross a frame boundary at item {item} row {direction+1}')
                cuts.append(x)
            cuts.append(image.width)
            for x0,x1 in zip(cuts,cuts[1:]):
                box = matte.crop((x0,0,x1,bottom-top)).getbbox()
                if not box or min(box[0],box[1],x1-x0-box[2],bottom-top-box[3])<1:
                    raise ValueError(f'Cape atlas cell is clipped at {item}/{len(cells)}')
                left,upper,right,lower = box
                cells.append([x0+left,top+upper,x0+right,top+lower])
    gen = IO['json_write'](folder/'master.png.generation.json',{
        **IO['record'](path),'width':original.width,'height':original.height,'sourceToolOutput':returned,
        'tool':'image_gen','route':'builtin','generatedAt':timestamp[1].decode('ascii'),
        'submittedParameters':{'transparent_background':True},'actualModel':None,'actualQuality':None,
        'prompt':prompt,'references':[{**IO['record'](STYLE),'purpose':'project textile rendering style'}],
        'reviewedCellRects':cells,
    },check)
    return original,cells,gen


def mask(image, offset, cut):
    result = Image.new('L',(100,100))
    result.paste(image.getchannel('A').point(lambda a:255 if a>=cut else 0),tuple(offset))
    return result


def overlap(a,b):
    return ImageChops.multiply(a,b).histogram()[255]


def union(masks):
    combined = Image.new('L',(100,100))
    for layer in masks:
        combined = ImageChops.lighter(combined,layer)
    return combined


def at_camera(layers, direction, phase, action):
    actor_slot = direction if action=='stand' else direction*6+phase
    return {part:(frames[actor_slot][1],frames[actor_slot][0]['frameOffset']) for part,frames in layers.items()}


def measurements(actors, cape_slots, pictures, orders):
    results = []
    for actor, actions in actors.items():
        for action, layers in actions.items():
            for cape, picture in zip(cape_slots,pictures,strict=True):
                i = cape['index']
                direction, phase = divmod(i,6)
                order = orders[action][direction]
                item_z = order.index('npack')
                actual = at_camera(layers,direction,phase,action)
                row = {'actor':actor,'action':action,'index':i}
                for threshold in (32,128):
                    body = {part:mask(image,offset,threshold) for part,(image,offset) in actual.items()}
                    cloak = mask(picture,cape['nativeOffset'],threshold)
                    trunk = union(body[part] for part in ('body','cloth') if part in body)
                    head = union(body[part] for part in ('head','face','hair','cap') if part in body)
                    covered = union(layer for part,layer in body.items() if order.index(part)>item_z)
                    touching = bool(overlap(cloak.filter(ImageFilter.MaxFilter(3)),trunk))
                    row[str(threshold)] = {
                        'withinOnePixelOfTorso':touching,
                        'visibleCapePixels':cloak.histogram()[255]-overlap(cloak,covered),
                        'visibleHeadOverlap':overlap(ImageChops.subtract(cloak,covered),head),
                    }
                results.append(row)
    return results


def capture():
    registry = IO['read'](HEAD['CATALOG'])
    proof = IO['read'](LAYER_PROOF)
    roster = original_actors()
    actors = load_actors(roster)
    result, originals = [], {}
    with ZipFile(HEAD['ARCHIVE']) as archive:
        prefix = HEAD['PREFIX']
        if IO['digest'](archive.read(registry['sourceMember']))!=registry['sourceMemberSha256']:
            raise ValueError('Fixed npack catalogue differs')
        exe = IO['digest'](archive.read(prefix+'Client.exe'))
        ini = archive.read(prefix+LAYER_INI)
        cfg = archive.read(prefix+LAYER_CFG)
        if exe!=proof['nativeClientSha256'] or IO['digest'](cfg)!=proof['layerCfgSha256']:
            raise ValueError('Pinned npack compiled depth evidence differs')
        layer_config = HEAD['RawConfigParser']()
        layer_config.read_string(ini.decode('gb18030'))
        parts = {'npack'} | {layer for actions in roster.values() for parts in actions.values() for layer in parts}
        order = {action:[sorted(parts,key=lambda layer:(layer_config.getint(action,f'{layer}_z_{direction}'),layer))
                         for direction in HEAD['DIRECTIONS']] for action in ACTIONS}
        known_names = ('right','back','left','front')
        for action in ACTIONS:
            for direction, facing in enumerate(known_names):
                verified = proof['layerOrder'][action][facing]
                if [part for part in order[action][direction] if part in verified]!=verified:
                    raise ValueError(f'Pinned npack sort differs for {action} {facing}')
        index = archive.read(prefix+'data/object.idx')
        size = archive.getinfo(prefix+'data/object.pkg').file_size
        packed = {row['path'].replace('\\','/').lower() for row in READER.parse_index(index,size)['entries']}
        for item,(resource,label) in ITEMS.items():
            row, = (entry for entry in registry['items'] if entry['item_id']==item)
            native = [f'object/npack/npack{resource}_{action}.img' for action in ACTIONS]
            if row['category']!='npack' or row['resource_id']!=resource or not set(native)<=set(row['installed_files']) or set(native)&packed:
                raise ValueError(f'Unexpected npack registration {item}')
            stand,walk = (archive.read(prefix+path) for path in native)
            if stand!=walk:
                raise ValueError(f'Stock cape stand and walk differ at item {item}')
            meta,_ = CODEC['inspect_native'](stand,metadata_only=True)
            rows, images, repeated = [], [], {}
            for frame,image in decoded(stand,24):
                i = frame['index']
                paired = i-12 if 12<=i<18 else None
                if frame['pixelMode']!=3 or paired is not None and image.tobytes()!=ImageOps.mirror(images[paired]).tobytes():
                    raise ValueError(f'Unexpected cape codec or side mirror at {item}/{i}')
                alpha = IO['measure'](image)
                rows.append({'index':i,'size':list(image.size),'nativeOffset':frame['frameOffset'],
                             'repeatOf':repeated.setdefault(frame['encodedPixelSha256'],i),'mirrorOf':paired,
                             'sourceAlpha':alpha})
                images.append(image)
            result.append({'itemId':item,'resourceId':resource,'label':label,'nativePaths':native,
                'sourceSha256':IO['digest'](stand),'metadata':meta,'frames':rows,'sourceMeasurements':measurements(actors,rows,images,order),
                'nonPixelChunks':IO['framing'](stand,meta['frames'])})
            originals.update(dict.fromkeys(native,stand))
    return {'schemaVersion':1,'sourceArchiveSha256':registry['sourceArchiveSha256'],'clientExeSha256':exe,
            'catalogMemberSha256':registry['sourceMemberSha256'],'layerDepthConfig':{'nativePath':LAYER_INI,'sha256':IO['digest'](ini)},
            'layerCfgSha256':IO['digest'](cfg),'nativeLayerSortEvidence':IO['record'](LAYER_PROOF),
            'orders':order,'actorLayers':roster,'items':result}, originals


def paint(original, cells, ref):
    direction,phase = divmod(ref['index'],6)
    row = (0,1,0,2)[direction]
    cel = original.crop(cells[row*4+PHASES[phase]])
    cel.putalpha(cel.getchannel('A').point(lambda value:0 if value<10 else value))
    width,height = ref['size']
    # Reserve clearance at the top of the original window for common hairstyle and armor silhouettes.
    clearance = (7,5,7,0)[direction]
    art = cel.convert('RGBa').resize((width,height-clearance),Image.Resampling.LANCZOS).convert('RGBA')
    mounted = Image.new('RGBA',(width,height))
    mounted.alpha_composite(art,(0,clearance))
    return mounted


def rebuild(entry,check):
    item = entry['itemId']
    original,cells,gen = isolated_atlas(item,check)
    blank = bytearray(entry['metadata']['byteLength'])
    for chunk in entry['nonPixelChunks']:
        offset,payload = chunk['offset'],bytes.fromhex(chunk['hex'])
        blank[offset:offset+len(payload)] = payload
    assembled = {}
    for ref in entry['frames']:
        i,prior,other = (ref[k] for k in ('index','repeatOf','mirrorOf'))
        if i!=prior:
            assembled[i] = assembled[prior]
        elif other is not None:
            assembled[i] = ImageOps.mirror(assembled[other])
        else:
            assembled[i] = paint(original,cells,ref)
    raw,_,decoded_frames = CODEC['replace_frames'](bytes(blank),assembled)
    meta,_ = CODEC['inspect_native'](raw,metadata_only=True)
    if IO['framing'](raw,meta['frames'])!=entry['nonPixelChunks']:
        raise ValueError(f'Cape changed original envelope at item {item}')
    frames,views,repeats = [],[],{}
    for ref,frame,(_,picture) in zip(entry['frames'],meta['frames'],decoded_frames,strict=True):
        i,other = ref['index'],ref['mirrorOf']
        if (list(picture.size)!=ref['size'] or frame['frameOffset']!=ref['nativeOffset']
                or repeats.setdefault(frame['encodedPixelSha256'],i)!=ref['repeatOf']
                or other is not None and picture.tobytes()!=ImageOps.mirror(frames[other]).tobytes()
                or IO['measure'](picture)['32']['visiblePixels']<0.65*ref['sourceAlpha']['32']['visiblePixels']):
            raise ValueError(f'Cape changed native frame order, mirrors or coverage at item {item}/{i}')
        frames.append(picture)
        views.append({'index':i,**IO['png_write'](HERE/str(item)/'frames'/f'{i:02}.png',picture,check),
                      'visibleAlpha':IO['measure'](picture),'offset':frame['frameOffset']})
    items = [{**IO['write'](HERE/str(item)/Path(path).name,raw,check),'nativePath':path,
              'sourcePacked':False,'sourceLoose':True,'sourceSha256':entry['sourceSha256'],'frames':views}
             for path in entry['nativePaths']]
    return items, frames, gen


def review(source, results, check):
    actors = load_actors(source['actorLayers'])
    board = Image.new('RGB',(1488,258),'#253933')
    labels = ImageDraw.Draw(board)
    reports = []
    for group,(entry,(_,pictures,gen)) in enumerate(zip(source['items'],results,strict=True)):
        report = measurements(actors,entry['frames'],pictures,source['orders'])
        for own, old in zip(report,entry['sourceMeasurements'],strict=True):
            if any(own[str(level)]['visibleHeadOverlap']>old[str(level)]['visibleHeadOverlap'] for level in (32,128)):
                raise ValueError(f'Cape covers new head pixels: {entry["itemId"]} {own}')
            if own['index']//6 in (0,2) and not own['128']['withinOnePixelOfTorso']:
                raise ValueError(f'Cape detaches from original actor torso: {entry["itemId"]} {own}')
        reports.append({'itemId':entry['itemId'],'inputArt':gen,'original':entry['sourceMeasurements'],'authored':report})
        for actor_idx,(name,layers) in enumerate(actors.items()):
            for a,action in enumerate(ACTIONS):
                for direction in range(4):
                    phase = 0 if action=='stand' else 2
                    native_slot = direction*6+phase
                    stack = at_camera(layers[action],direction,phase,action)
                    stack['npack'] = (pictures[native_slot],entry['frames'][native_slot]['nativeOffset'])
                    tile = Image.new('RGBA',(100,100),'#435e50' if a==0 else '#73583b')
                    for layer in source['orders'][action][direction]:
                        if layer in stack:
                            picture,point = stack[layer]
                            tile.alpha_composite(picture,tuple(point))
                    x,y = actor_idx*496+a*248+direction*62, group*129+15
                    board.paste(tile.crop((19,0,81,98)).convert('RGB'),(x,y))
                    labels.text((x+2,y+101),f'{a+1}.{direction+1}',fill='#ffe4ad')
                    if direction==0:
                        labels.text((x+2,y-13),f'{entry["itemId"]} {name} / {action}',fill='#ffe4ad')
    return IO['json_write'](HERE/'render-evidence.json',{'schemaVersion':1,
        'nativeContact':IO['png_write'](HERE/'native-contact.png',board,check),'items':reports,
        'nativeRuntimeVerified':False,'userVisualAccepted':False},check)


def fixture(manifest,record,originals,check):
    with TemporaryDirectory(prefix='knight-moon-capes-overlay-') as directory:
        client = Path(directory)
        sentinel = b'Isolated equipment installer marker.'
        (client/'Client.exe').write_bytes(sentinel)
        for name,data in originals.items():
            destination = client/name
            destination.parent.mkdir(parents=True,exist_ok=True)
            destination.write_bytes(data)

        def apply(*flags):
            proc = subprocess.run([sys.executable,'-B','scripts/install-native-ui.py','--client-root',str(client),
                                   '--manifest',str(manifest),*flags],cwd=ROOT,check=True,capture_output=True,encoding='utf-8')
            return json.loads(proc.stdout.splitlines()[-1])

        preflight,first = apply(),apply('--apply')
        obtained = {name:IO['digest']((client/name).read_bytes()) for name in originals}
        desired = {row['nativePath']:row['sha256'] for row in IO['read'](manifest)['items']}
        again,undo = apply('--apply'),apply('--restore')
        if (preflight['patchedLooseResources']!=4 or preflight['patchedPackedResources']!=0 or not first['applied']
                or obtained!=desired or not again.get('alreadyInstalled') or undo['restoredFiles']!=4
                or (client/'Client.exe').read_bytes()!=sentinel
                or any((client/name).read_bytes()!=data for name,data in originals.items())):
            raise ValueError('Isolated cape installation has different resources')
    IO['json_write'](OVERLAY/'fixture-receipt.json',{'schemaVersion':1,'manifest':record,'installedSha256ByPath':obtained,
        'preflightApplyIdempotencyAndRestorationVerified':True,'nativeRuntimeVerified':False,'userVisualAccepted':False},check)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture',action='store_true')
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--verify-source',action='store_true')
    parser.add_argument('--verify-client',type=Path)
    parser.add_argument('--fixture',action='store_true')
    args = parser.parse_args()
    originals = None
    if args.capture or args.verify_source or args.fixture:
        data, originals = capture()
        IO['json_write'](GEOMETRY,data,args.check or not args.capture)
    source = IO['read'](GEOMETRY)
    rendered = [rebuild(row,args.check) for row in source['items']]
    assets = [asset for group,_,_ in rendered for asset in group]
    evidence = review(source,rendered,args.check)
    root_receipt = IO['json_write'](OVERLAY/'source-contract.json',{
        'schemaVersion':1,'sourceArchiveSha256':source['sourceArchiveSha256'],
        'items':[{'nativePath':path,'sourcePacked':False,'sourceLoose':True,
                  'sourceSha256':entry['sourceSha256'],'metadata':entry['metadata']}
                 for entry in source['items'] for path in entry['nativePaths']]},args.check)
    IO['json_write'](HERE/'manifest.json',{'schemaVersion':1,'sourceGeometry':IO['record'](GEOMETRY),
                     'renderEvidence':evidence,'items':assets},args.check)
    manifest = OVERLAY/'manifest.json'
    record = IO['json_write'](manifest,{'schemaVersion':1,'purpose':__doc__,'sourceContract':root_receipt,'items':assets},args.check)
    if args.fixture:
        fixture(manifest,record,originals,args.check)
    if args.verify_client:
        HEAD['verify_client'](args.verify_client,source,assets)
        if IO['digest']((args.verify_client/LAYER_CFG).read_bytes())!=source['layerCfgSha256']:
            raise ValueError('Actual compiled npack ordering differs')
    print('Two original mounted capes verified: 4 loose paths, 96 native positions.')


if __name__ == '__main__':
    main()
