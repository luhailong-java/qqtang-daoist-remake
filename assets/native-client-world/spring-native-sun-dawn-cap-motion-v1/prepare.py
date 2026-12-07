"""Register original Sun Plume and Dawn Wing hats with native cap and hair layering."""

import argparse
import json
from pathlib import Path
import re
import runpy
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageOps


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
WARDROBE = runpy.run_path(str(HERE.parent/'spring-native-knight-moon-capes-v1/prepare.py'))
HEAD, IO, CODEC, READER = (WARDROBE[key] for key in ('HEAD','IO','CODEC','READER'))
PILOT = HEAD['PILOT']
GEOMETRY = HERE/'source-geometry.json'
OVERLAY = HERE/'sun-dawn-cap-loose-overlay-v1'
STYLE = ROOT/'assets/items/hats/morning-courtesy-b'
SETS = {40:(12,'40-crimson-sun-plume-cap.png'),41:(13,'41-ivory-dawn-wing-cap.png')}
Z_INI, Z_CFG = 'object/player/player_z.ini', 'object/player/player_z.cfg'
ACTIONS = ('stand','walk')
PHASE_ART = (0,1,2,0,1,3)
ROLL = (-0.4,0.0,0.5,0.9,-0.5,1.5)


def measurements(roster, order, slots, pictures):
    records = []
    for actor, actions in roster.items():
        for action, parts in actions.items():
            for frame, hat in zip(slots,pictures,strict=True):
                index = frame['index']
                direction, phase = divmod(index,6)
                layers = WARDROBE['at_camera'](parts,direction,phase,action)
                layers.pop('cap',None)
                if order[action][direction].index('cap')<order[action][direction].index('hair'):
                    raise ValueError('The original cap no longer draws over hair')
                record = {'actor':actor,'action':action,'index':index}
                for threshold in (32,128):
                    cap = WARDROBE['mask'](hat,frame['nativeOffset'],threshold)
                    face = WARDROBE['mask'](*layers['face'],threshold)
                    hair = WARDROBE['mask'](*layers['hair'],threshold)
                    record[str(threshold)] = {
                        'capPixels':cap.histogram()[255],
                        'faceOverlap':WARDROBE['overlap'](cap,face),
                        'hairCovered':WARDROBE['overlap'](cap,hair),
                        'withinOnePixelOfHair':bool(WARDROBE['overlap'](cap.filter(ImageFilter.MaxFilter(3)),hair)),
                    }
                records.append(record)
    return records


def layer_registration(exe, ini, cfg, parts):
    original_build = runpy.run_path(str(PILOT/'classics-lin-private-body-motion-v1/prepare.py'))
    native = original_build['BINARY']
    reader, as_u32 = native['pe_reader'](exe), native['u32']
    names, _ = original_build['static_routes'](exe)
    cap = names.index('cap')
    dispatch = as_u32(reader(0x426BC1+cap*4,4))
    selector = reader(dispatch+8,2)
    if selector[0]!=0x6a:
        raise ValueError('Native cap resource type changed')
    kind = selector[1]
    typed_dispatch = as_u32(reader(0x4478C9+(kind-1)*4,4))
    typed_name = reader(as_u32(reader(typed_dispatch+1,4)),20).split(b'\0')[0]
    if typed_name!=b'cap':
        raise ValueError('Native typed cap registration changed')
    stock = HEAD['RawConfigParser']()
    stock.read_string(ini.decode('gb18030'))
    words = struct.unpack('<342I',cfg)
    groups = (2,0,2,1)
    values,order = {},{}
    for slot,action in enumerate(ACTIONS):
        values[action],order[action] = [],[]
        for block,direction in zip(groups,HEAD['DIRECTIONS'],strict=True):
            depth = {part:stock.getint(action,f'{part}_z_{direction}') for part in parts}
            if any(words[block*114+names.index(part)*6+slot]!=z for part,z in depth.items()):
                raise ValueError(f'Compiled and ini depth differ for {action}/{direction}')
            if not depth['cap']>depth['hair']>depth['face']:
                raise ValueError(f'Original cap, hair and face order changed at {action}/{direction}')
            values[action].append({part:depth[part] for part in ('cap','hair','face')})
            order[action].append(sorted(parts,key=lambda part:(depth[part],part)))
    return {'capLayerIndex':cap,'typedAssetResourceType':kind,'hairLayerIndex':names.index('hair'),
            'depths':values,'layerOrders':order}


def capture():
    catalog = IO['read'](HEAD['CATALOG'])
    actors = WARDROBE['original_actors']()
    selected = WARDROBE['load_actors'](actors)
    with ZipFile(HEAD['ARCHIVE']) as archive:
        prefix = HEAD['PREFIX']
        cata = IO['digest'](archive.read(catalog['sourceMember']))
        if cata!=catalog['sourceMemberSha256']:
            raise ValueError('Fixed cap registry differs')
        exe = archive.read(prefix+'Client.exe')
        ini,cfg = (archive.read(prefix+name) for name in (Z_INI,Z_CFG))
        idx = archive.read(prefix+'data/object.idx')
        pkg = archive.getinfo(prefix+'data/object.pkg').file_size
        packed = {row['path'].replace('\\','/').lower() for row in READER.parse_index(idx,pkg)['entries']}
        archive_names = {name.removeprefix(prefix).lower() for name in archive.namelist() if name.startswith(prefix)}
        parts = {'cap'} | {part for role in actors.values() for action in role.values() for part in action}
        registration = layer_registration(exe,ini,cfg,parts)
        items, originals = [], {}
        for item,(resource,art_name) in SETS.items():
            path_root = f'object/cap/cap{resource}'
            paths = [f'{path_root}_{action}.img' for action in ACTIONS]
            record, = (row for row in catalog['items'] if row['item_id']==item)
            if (record['category'],record['resource_id'])!=('cap',resource) or not set(paths)<=set(record['installed_files']) or set(paths)&packed:
                raise ValueError(f'Cap registration differs or is shadowed for item {item}')
            lookups = sorted(p for p in archive_names|packed if p.startswith(path_root+'_'))
            stand,walk = (archive.read(prefix+path) for path in paths)
            if stand!=walk or lookups!=sorted(paths):
                raise ValueError(f'Native cap action or hair sidecar scope differs for item {item}')
            metadata,_ = CODEC['inspect_native'](stand,metadata_only=True)
            frames, images = HEAD['banks'](metadata,stand)
            if (metadata['version'],metadata['declaredCanvas'],metadata['directions'],len(frames),
                metadata['trailingByteLength'])!=(65536,[100,100],4,24,0):
                raise ValueError('Cap frame topology is not the pinned four-direction bank')
            art,source = STYLE/art_name, (STYLE/art_name).with_suffix('.png.provenance.json')
            if IO['read'](source)['sha256']!=IO['digest'](art.read_bytes()):
                raise ValueError('Original inventory crown reference differs')
            items.append({'itemId':item,'resourceId':resource,'nativePaths':paths,'confirmedCapFiles':lookups,
                          'stockSha256':IO['digest'](stand),'metadata':metadata,'frames':frames,
                          'nonPixelChunks':IO['framing'](stand,metadata['frames']),'originalIcon':IO['record'](art),
                          'iconProvenance':IO['record'](source),
                          'stockVisibility':measurements(selected,registration['layerOrders'],frames,images)})
            originals.update(dict.fromkeys(paths,stand))
    return {'schemaVersion':1,'sourceArchiveSha256':catalog['sourceArchiveSha256'],'catalogMemberSha256':cata,
            'layerDepthConfig':{'nativePath':Z_INI,'sha256':IO['digest'](ini)},'compiledLayerSha256':IO['digest'](cfg),
            'clientExeSha256':IO['digest'](exe),'registration':registration,
            'actorLayers':actors,'items':items},originals


def art_atlas(entry,check):
    item = entry['itemId']
    folder = HERE/str(item)
    file = folder/'master.png'
    output = (folder/'tool-output.txt').read_text(encoding='ascii').strip()
    m = re.search(rb'c2pa\.created[^\d]{1,16}(20[\d:T.Z-]+Z)',file.read_bytes())
    if not m or not re.fullmatch(r'exec-[a-f0-9-]{36}\.png',output):
        raise ValueError('The generated cap atlas does not have the actual native tool receipt')
    with Image.open(file) as handle:
        if handle.mode!='RGBA' or handle.getchannel('A').getextrema()[0]!=0:
            raise ValueError('Cap sprite sheet does not have true transparent regions')
        image = handle.copy()
    cells = []
    for row in range(3):
        for column in range(4):
            l,t,r,b = (column*image.width//4,row*image.height//3,
                       (column+1)*image.width//4,(row+1)*image.height//3)
            view = image.crop((l,t,r,b))
            active = view.getchannel('A').point(lambda a:255 if a>=100 else 0).getbbox()
            if not active or min(active[0],active[1],view.width-active[2],view.height-active[3])<1:
                raise ValueError(f'Incomplete cap illustration at {item}/{row}/{column}')
            cells.append([l+active[0],t+active[1],l+active[2],t+active[3]])
    evidence = IO['json_write'](folder/'master.png.generation.json',{
        **IO['record'](file),'sourceToolOutput':output,'generatedAt':m[1].decode('ascii'),
        'width':image.width,'height':image.height,'reviewedCellRects':cells,
        'tool':'image_gen','route':'builtin','actualModel':None,'actualQuality':None,
        'submittedParameters':{'transparent_background':True},'prompt':IO['record'](folder/'prompt.txt'),
        'referenceIcon':entry['originalIcon'],'referenceProvenance':entry['iconProvenance'],
    },check)
    return image,cells,evidence


def paint(item,sheet,cells,frame):
    direction,phase = divmod(frame['index'],6)
    art_row = (0,1,0,2)[direction]
    stamp = sheet.crop(cells[art_row*4+PHASE_ART[phase]])
    stamp.putalpha(stamp.getchannel('A').point(lambda v:0 if v<30 else v))
    turned = stamp.convert('RGBa').rotate(ROLL[phase],resample=Image.Resampling.BICUBIC,expand=True)
    alpha = turned.getchannel('a')
    turned = turned.crop(alpha.point(lambda a:255 if a>=16 else 0).getbbox())
    width,height = frame['size']
    if item==40:
        extent = (width-1,height-(5 if direction==3 else 3))
    else:
        extent = (width-2,height-(18 if direction==0 else 4))
    art = turned.resize(extent,Image.Resampling.LANCZOS).convert('RGBA')
    if phase in (3,4,5):
        art = ImageEnhance.Brightness(art).enhance((0.981,1.013,0.969)[phase-3])
    out = Image.new('RGBA',(width,height))
    out.alpha_composite(art,((width-extent[0])//2,0))
    return out


def rebuild(entry,check):
    item = entry['itemId']
    sheet,cells,generated = art_atlas(entry,check)
    dummy = bytearray(entry['metadata']['byteLength'])
    for chunk in entry['nonPixelChunks']:
        offset,data = chunk['offset'],bytes.fromhex(chunk['hex'])
        dummy[offset:offset+len(data)] = data
    candidates = {}
    for frame in entry['frames']:
        i,alias,mirror = (frame[k] for k in ('index','repeatOf','mirrorOf'))
        if i!=alias:
            candidates[i] = candidates[alias]
        elif mirror is not None:
            candidates[i] = ImageOps.mirror(candidates[mirror])
        else:
            candidates[i] = paint(item,sheet,cells,frame)
    result,_,decoded = CODEC['replace_frames'](bytes(dummy),candidates)
    meta,_ = CODEC['inspect_native'](result,metadata_only=True)
    if IO['framing'](result,meta['frames'])!=entry['nonPixelChunks']:
        raise ValueError('Cap non-pixel bytes differ')
    unique,images,previews = {},[],[]
    for ref,frame,(_,art) in zip(entry['frames'],meta['frames'],decoded,strict=True):
        i,mirror = ref['index'],ref['mirrorOf']
        if (list(art.size)!=ref['size'] or frame['frameOffset']!=ref['nativeOffset']
                or unique.setdefault(frame['encodedPixelSha256'],i)!=ref['repeatOf']
                or mirror is not None and art.tobytes()!=ImageOps.mirror(images[mirror]).tobytes()):
            raise ValueError(f'Cap repeat, orientation or frame geometry differs at {item}/{i}')
        previews.append({'index':i,**IO['png_write'](HERE/str(item)/'frames'/f'{i:02}.png',art,check),
                         'visibleAlpha':IO['measure'](art),'offset':frame['frameOffset']})
        images.append(art)
    installed = [{**IO['write'](HERE/str(item)/Path(name).name,result,check),
                  'nativePath':name,'sourceSha256':entry['stockSha256'],'sourcePacked':False,
                  'sourceLoose':True,'frames':previews} for name in entry['nativePaths']]
    return installed,images,generated


def review(source, rebuilt, check):
    actors = WARDROBE['load_actors'](source['actorLayers'])
    order = source['registration']['layerOrders']
    board = Image.new('RGB',(1488,260),'#253a34')
    label = ImageDraw.Draw(board)
    details = []
    for row,(entry,(_,images,art)) in enumerate(zip(source['items'],rebuilt,strict=True)):
        current = measurements(actors,order,entry['frames'],images)
        for new,before in zip(current,entry['stockVisibility'],strict=True):
            if any(new[str(level)]['faceOverlap']>before[str(level)]['faceOverlap'] for level in (32,128)):
                raise ValueError(f'Cap covers new face pixels at item {entry["itemId"]}: {new} versus {before}')
            if not new['128']['withinOnePixelOfHair']:
                raise ValueError(f'Cap is detached from hair at item {entry["itemId"]}: {new}')
        details.append({'itemId':entry['itemId'],'sourceAtlas':art,'original':entry['stockVisibility'],'authored':current})
        for actor_index,(name,actions) in enumerate(actors.items()):
            for a,(action,parts) in enumerate(actions.items()):
                phase = 0 if action=='stand' else 2
                for direction in range(4):
                    i = 6*direction+phase
                    stack = WARDROBE['at_camera'](parts,direction,phase,action)
                    stack['cap'] = (images[i],entry['frames'][i]['nativeOffset'])
                    plate = Image.new('RGBA',(100,100),'#4c6253' if action=='stand' else '#71573d')
                    for part in order[action][direction]:
                        if part in stack:
                            asset,offset = stack[part]
                            plate.alpha_composite(asset,tuple(offset))
                    x,y = actor_index*496+a*248+direction*62,row*130+15
                    board.paste(plate.crop((19,0,81,100)).convert('RGB'),(x,y))
                    label.text((x+3,y+102),f'{a+1}.{direction+1}',fill='#fbe2b9')
                    if direction==0:
                        label.text((x+2,y-13),f'{entry["itemId"]} {name} / {action}',fill='#fbe2b9')
    return IO['json_write'](HERE/'render-evidence.json',{'schemaVersion':1,
        'nativeContact':IO['png_write'](HERE/'native-contact.png',board,check),'items':details,
        'nativeRuntimeVerified':False,'userVisualAccepted':False},check)


def fixture(manifest,record,originals,check):
    with TemporaryDirectory(prefix='sun-dawn-cap-fixture-') as sandbox:
        client = Path(sandbox)
        marker = b'Inert installer test marker.'
        (client/'Client.exe').write_bytes(marker)
        for name,data in originals.items():
            path = client/name
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_bytes(data)

        def tool(*flags):
            p = subprocess.run([sys.executable,'-B','scripts/install-native-ui.py','--client-root',str(client),
                                '--manifest',str(manifest),*flags],cwd=ROOT,check=True,capture_output=True,encoding='utf-8')
            return json.loads(p.stdout.splitlines()[-1])

        pre,applied = tool(),tool('--apply')
        hashes = {name:IO['digest']((client/name).read_bytes()) for name in originals}
        pins = {row['nativePath']:row['sha256'] for row in IO['read'](manifest)['items']}
        again,restore = tool('--apply'),tool('--restore')
        if (pre['patchedLooseResources']!=4 or pre['patchedPackedResources']!=0 or not applied['applied']
                or not again.get('alreadyInstalled') or restore['restoredFiles']!=4 or hashes!=pins
                or (client/'Client.exe').read_bytes()!=marker
                or any((client/name).read_bytes()!=raw for name,raw in originals.items())):
            raise ValueError('Cap fixture failed its exact install and restore')
    IO['json_write'](OVERLAY/'fixture-receipt.json',{'schemaVersion':1,'manifest':record,
        'installedSha256ByPath':hashes,'preflightApplyIdempotencyAndRestorationVerified':True,
        'nativeRuntimeVerified':False,'userVisualAccepted':False},check)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture',action='store_true')
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--verify-source',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    parser.add_argument('--verify-client',type=Path)
    args = parser.parse_args()
    originals = None
    if args.capture or args.verify_source or args.fixture:
        source,originals = capture()
        IO['json_write'](GEOMETRY,source,args.check or not args.capture)
    source = IO['read'](GEOMETRY)
    built = [rebuild(entry,args.check) for entry in source['items']]
    items = [row for batch,_,_ in built for row in batch]
    evidence = review(source,built,args.check)
    contract = IO['json_write'](OVERLAY/'source-contract.json',{'schemaVersion':1,'sourceArchiveSha256':source['sourceArchiveSha256'],
        'items':[{'nativePath':path,'sourcePacked':False,'sourceLoose':True,
                  'sourceSha256':row['stockSha256'],'metadata':row['metadata']} for row in source['items'] for path in row['nativePaths']]},args.check)
    IO['json_write'](HERE/'manifest.json',{'schemaVersion':1,'sourceGeometry':IO['record'](GEOMETRY),'renderEvidence':evidence,'items':items},args.check)
    manifest = OVERLAY/'manifest.json'
    pin = IO['json_write'](manifest,{'schemaVersion':1,'purpose':__doc__,'sourceContract':contract,'items':items},args.check)
    if args.fixture:
        fixture(manifest,pin,originals,args.check)
    if args.verify_client:
        HEAD['verify_client'](args.verify_client,source,items)
        if IO['digest']((args.verify_client/Z_CFG).read_bytes())!=source['compiledLayerSha256']:
            raise ValueError('Active cap depth table differs')
    print('Native hats verified: 4 loose paths, 96 occupied positions.')


if __name__=='__main__':
    main()
