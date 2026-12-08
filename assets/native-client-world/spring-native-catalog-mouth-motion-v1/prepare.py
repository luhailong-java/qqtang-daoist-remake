"""Register original chest and lower-face decorations in their native mouth layer."""

import argparse
from configparser import RawConfigParser
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FOOT = runpy.run_path(str(HERE.parent/'spring-native-catalog-footprints-motion-v1/prepare.py'))
WORLD, SHARED, IO, CODEC, READER, SHOP = (FOOT[k] for k in ('WORLD','SHARED','IO','CODEC','READER','SHOP'))
HALO = WORLD['HALO']
MASK = runpy.run_path(str(HERE.parent/'spring-native-mouth-adornment-motion-v1/prepare.py'))
ALPHA = MASK['M']['ALPHA_LUT']
CHEST = (195,241,1032,1033,1034,1035,1324,1942,1943,2612,3787,3788,3789,4213,4240)
PROPS = (277,304,305,2146,2744,4073,4076,4144,4159,4317)
COVERS = (2144,2145,3021,2493,4365)
ITEMS = CHEST + PROPS + COVERS
REAR_STRAPS = {195,241,1032,1033,1034,1035,3787,3788,3789,4240}
ICON_MANIFESTS = [ROOT/'assets/native-client-ui'/name/'manifest.json' for name in ('inventory-v1','mouth-extra-v1')]
DIRECTIONS = SHARED['DIRECTIONS']
PARTS = ('leg','cloth','face','hair','cap','mouth')


def inventory_sources():
    return {i['nativePath'].casefold(): i for manifest in ICON_MANIFESTS for i in IO['read'](manifest)['items']
            if '/icon/mouth/' in i['nativePath'].casefold()}


def own_art(icon):
    origin = icon['frames'][0].get('derivedFrom')
    if not origin:
        raise ValueError('Exact original high-definition mouth artwork is unavailable')
    cell = origin.get('paintedCell') or {k:origin[k] for k in ('file','sha256')}
    picture = WORLD['verified'](cell)
    origin_evidence = {k:origin[k] for k in ('provenance','master','generationRecord') if k in origin}
    for record in origin_evidence.values():
        WORLD['verified'](record)
    if 'provenance' not in origin_evidence:
        receipt = picture.with_suffix('.png.provenance.json')
        origin_evidence['provenance'] = IO['record'](receipt)
    with Image.open(picture) as master:
        image = MASK['trim'](master.convert('RGBA'))
    return image, {'paintedCell':cell,**origin_evidence}


def selection(path, catalog, icons):
    active = {row['nativePath'].casefold():row['installedSha256'] for row in IO['read'](path)['resources']}
    chosen = []
    for item in ITEMS:
        row = catalog[item]
        rid = row['resource_id']
        icon = f'res/uires/icon/mouth/mouth{rid}.img'
        paths = [p for p in row['installed_files'] if p.startswith('object/mouth/') and p.endswith('.img')]
        if row['category']!='mouth' or len(paths)!=2 or active.get(icon)!=icons[icon]['sha256']:
            raise ValueError(f'Item {item}: fixed stock and original inventory routes differ')
        if not any(p.casefold() in active for p in paths):
            chosen.append({'itemId':item,'resourceId':rid,'iconPath':icon,'iconSha256':active[icon],
                           'nativePaths':paths})
    return {'sourceReadback':IO['record'](path.resolve()),'items':chosen}


def art_view(art, key, facing, size):
    w,h = art.size
    item = key
    if facing==1 and item in REAR_STRAPS:
        return MASK['trim'](art.crop((0,0,w,round(h*.32)))), 'underside of upper ribbon'
    if facing in (0,2) and item in COVERS:
        middle = round(w*.59)
        view = MASK['trim'](art.crop((0,0,middle,h)))
        return (ImageOps.mirror(view) if facing==2 else view), 'near half with strap'
    if facing in (0,2) and item in (4213,4317):
        view = MASK['trim'](art.crop((0,0,round(w*.50),h)))
        return (ImageOps.mirror(view) if facing==2 else view), 'one visible stamp'
    if facing in (0,2) and item==4073:
        angle = 29 if facing==0 else -29
        view = art.convert('RGBa').rotate(angle,Image.Resampling.BICUBIC,expand=True).convert('RGBA')
        return MASK['trim'](view), 'tilted bottle in profile'
    if item==305 and min(size)<=2:
        return MASK['trim'](art.crop((0,0,round(w*.46),h))), 'lip glint'
    if item==305:
        return MASK['trim'](art.crop((round(w*.37),0,w,h))), 'bubble at native mouth anchor'
    if facing==2 and item in (2146,4076):
        return ImageOps.mirror(art), 'stick pointing outward'
    return art, 'original visible symbol'


def metrics(image, threshold):
    return IO['alpha'](image,threshold)


def fit(pose, stock, mode, phase):
    spec = [metrics(stock,k) for k in (8,32)]
    if not spec[0]['bounds']:
        return Image.new('RGBA',stock.size), {'projection':'literal transparent plane'}
    left,top,right,bottom = spec[0]['bounds']
    w,h = right-left,bottom-top
    alpha_max = stock.getchannel('A').getextrema()[1]
    if w*h<=4:
        source = pose.resize((1,1),Image.Resampling.LANCZOS).getpixel((0,0))[:3]
        image = Image.new('RGBA',stock.size)
        direction,beat = divmod(phase,6)
        light = (beat-2)*4+(0,8,-9,14)[direction]
        for y in range(top,bottom):
            for x in range(left,right):
                corner_light = light - (x-left)*13 - (y-top)*6
                color = tuple(max(0,min(255,v+corner_light)) for v in source)
                image.putpixel((x,y),(*color,alpha_max))
        return image, {'projection':'native tiny visible mark'}
    best = None
    for pad in (0,1,2):
        fit_w,fit_h = max(1,w-pad),max(1,h-pad)
        scaled = pose.convert('RGBa').resize((fit_w,fit_h),Image.Resampling.LANCZOS).convert('RGBA')
        authored = scaled.getchannel('A')
        for threshold in (12,32,56,80,104,128,152,176,200,224):
            mask = authored.point(lambda a: round(min(a/(255-threshold),1) * alpha_max) if a>=threshold else 0)
            candidate = scaled.copy()
            candidate.putalpha(mask)
            alpha = mask.point(ALPHA) if mode==3 else mask
            placed = Image.new('L',stock.size)
            at = (left+(w-fit_w)//2, top+(h-fit_h)//2)
            placed.paste(alpha,at)
            ratios = []
            max_edge = 0
            for i, minimum in enumerate((8,32)):
                target = spec[i]
                if not target['bounds']:
                    continue
                measure = placed.point(lambda a:255 if a>=minimum else 0)
                bounds = measure.getbbox()
                if not bounds:
                    ratios.append(1)
                    max_edge = max(max_edge,4)
                    continue
                ratios.append(abs(measure.histogram()[255]/target['visiblePixels']-1))
                max_edge = max(max_edge,max(abs(a-b) for a,b in zip(bounds,target['bounds'],strict=True)))
            err = (max_edge>2 or ratios[0]>.43,max_edge>1,.70*max(ratios)+.13*max_edge,max_edge,threshold)
            if best is None or err<best[0]:
                out = Image.new('RGBA',stock.size)
                out.paste(candidate,at)
                best = (err,out,{'cropWindow':list(spec[0]['bounds']),'alphaFloor':threshold,'registration':list(at)})
    _,picture,parameters = best
    FOOT['reflected_light'](picture,phase)
    return picture,parameters


def bubble_fragments(paint, stock, mode, phase):
    # The final puff breaks into separate small fragments in the native attack bank.
    shadows = FOOT['HEARTS']['clusters'](stock.getchannel('A'))
    if len(shadows)<=1:
        return fit(paint,stock,mode,phase)
    out = Image.new('RGBA',stock.size)
    windows = []
    for shape in shadows:
        bounds = tuple(shape['box'])
        piece, placement = fit(paint,stock.crop(bounds),mode,phase)
        out.alpha_composite(piece,bounds[:2])
        windows.append({'offset':list(bounds[:2]),'registration':placement})
    return out,{'fragmentWindows':windows}


def layer_setup(archive):
    source = IO['read'](HALO['SOURCE'])
    ref = source['layerDepthConfig']
    raw = archive.read(SHARED['PREFIX']+ref['nativePath'])
    if IO['digest'](raw)!=ref['sha256']:
        raise ValueError('Mouth overlay draw order differs')
    parser = RawConfigParser()
    parser.read_string(raw.decode('gb18030'))
    layers = {action:[sorted(PARTS,key=lambda p:parser.getint(action,f'{p}_z_{direction}'))
                      for direction in DIRECTIONS] for action in ('stand','walk')}
    return ref, layers, SHARED['load_actors'](source['previewRoleLayers'])


def overlap_above_lips(image, n, actors, frame_offset):
    direction, phase = n
    cut = (50, 0, 50, 50)[direction]
    total = {}
    render = Image.new('RGBA',(100,100))
    render.alpha_composite(image,tuple(frame_offset))
    top = render.getchannel('A').crop((0,0,100,cut)).tobytes()
    for name, role in actors.items():
        offset, face = role['face'][6*direction+phase]
        layer = Image.new('L',(100,100))
        layer.paste(face.getchannel('A'),tuple(offset))
        actor = layer.crop((0,0,100,cut)).tobytes()
        total[name] = sum(a>=32 and b>=32 for a,b in zip(top,actor,strict=True))
    return total


def render_bank(raw, art, actors, item):
    meta,_ = CODEC['inspect_native'](raw,metadata_only=True)
    rows = [f for f in meta['frames'] if not f['empty']]
    if (meta['directions']!=4 or meta['declaredCanvas']!=[100,100] or meta['frameCount'] not in (4,24)
        or meta['trailingByteLength'] or any(f['pixelMode'] not in (3,8) for f in rows)):
        raise ValueError('Mouth geometry needs separate source work')
    stride = meta['frameCount']//4
    stock = {row['index']:CODEC['decode_native_frame'](raw,row) for row in rows}
    aliases, facing_mirrors, output, projections = {}, {}, {}, {}
    indexed = {}
    for i,image in stock.items():
        first = indexed.setdefault((image.size,image.tobytes()),i)
        aliases[i] = first
        if first!=i:
            output[i] = output[first]
            projections[i] = {'repeatOf':first}
            continue
        east = i-2*stride
        if 2*stride<=i<3*stride and east in stock and image.size==stock[east].size and image.tobytes()==ImageOps.mirror(stock[east]).tobytes():
            output[i] = ImageOps.mirror(output[east])
            facing_mirrors[i] = east
            projections[i] = {'mirrorOf':east}
        else:
            direction,phase = divmod(i,stride)
            posed,how = art_view(art,item,direction,image.size)
            painter = bubble_fragments if item==305 else fit
            output[i],change = painter(posed,image,meta['frames'][i]['pixelMode'],direction*6+phase)
            projections[i] = {'projection':how,**change}
    binary,_,decoded = CODEC['replace_frames'](raw,output)
    after,_ = CODEC['inspect_native'](binary,metadata_only=True)
    if IO['framing'](raw,rows) != IO['framing'](binary,[f for f in after['frames'] if not f['empty']]):
        raise ValueError('Layer framing changed')
    art_after = {row['index']:image for row,image in decoded}
    seen, report = {}, []
    for row,image in decoded:
        i = row['index']
        if seen.setdefault((image.size,image.tobytes()),i)!=aliases[i]:
            raise ValueError(f'Visual repeat at {i} differs from native source')
        if i in facing_mirrors and image.tobytes()!=ImageOps.mirror(art_after[facing_mirrors[i]]).tobytes():
            raise ValueError('East and west frame reflection differs')
        indicator = divmod(i,stride)
        old_eyes = overlap_above_lips(stock[i],indicator,actors,row['frameOffset'])
        new_eyes = overlap_above_lips(image,indicator,actors,row['frameOffset'])
        if any(new_eyes[role]>old_eyes[role] for role in actors):
            raise ValueError(f'Artwork increases overlap above the lips in frame {i}')
        old_a = metrics(stock[i],8)
        new_a = metrics(image,8)
        if old_a['visiblePixels']:
            ratio = new_a['visiblePixels']/old_a['visiblePixels']
            if not .60<=ratio<=1.46 or max(abs(a-b) for a,b in zip(old_a['bounds'],new_a['bounds'],strict=True))>2:
                raise ValueError(f'Visible registration differs in frame {i}: {ratio:.3f}')
        elif new_a['visiblePixels']:
            raise ValueError('Originally transparent layer becomes visible')
        report.append({'index':i,'offset':row['frameOffset'],'beforeAlpha8':old_a,'afterAlpha8':new_a,
                       'eyeOverlapBefore':old_eyes,'eyeOverlapAfter':new_eyes,**projections[i]})
    return binary,meta,art_after,report


def make_contact(batch, layers, actors):
    card = Image.new('RGBA',(860,len(batch)*112),'#263b30')
    labels = ImageDraw.Draw(card)
    for n,(item_id,meta,art) in enumerate(batch):
        stride = meta['frameCount']//4
        labels.text((7,112*n+4),str(item_id),fill='#ffefd5')
        for r,(name,role) in enumerate(actors.items()):
            for direction in range(4):
                i = stride*direction
                view = Image.new('RGBA',(100,100),'#47604c')
                for layer in layers[direction]:
                    if layer=='mouth':
                        if i in art:
                            view.alpha_composite(art[i],tuple(meta['frames'][i]['frameOffset']))
                    elif layer in role:
                        at,picture = role[layer][direction*6]
                        view.alpha_composite(picture,tuple(at))
                x = (r*4+direction)*106+6
                card.alpha_composite(view,(x,112*n+11))
    return card


def build(from_readback, check):
    registry = IO['read'](SHARED['CATALOG'])
    catalog = {row['item_id']:row for row in registry['items']}
    icons = inventory_sources()
    select_path = HERE/'selection.json'
    raw_selection = selection(from_readback,catalog,icons) if from_readback else IO['read'](select_path)
    selected = IO['json_write'](select_path,raw_selection,check)
    items, originals, contracts, studies, errors, batch = [], {}, [], [], [], []
    with ZipFile(SHARED['ARCHIVE']) as archive:
        prefix = SHARED['PREFIX']
        index = archive.read(prefix+'data/object.idx')
        size = archive.getinfo(prefix+'data/object.pkg').file_size
        packed = {r['path'].replace('\\','/').casefold() for r in READER.parse_index(index,size)['entries']}
        if IO['digest'](archive.read(registry['sourceMember']))!=registry['sourceMemberSha256']:
            raise ValueError('Original mouth registration differs from archive')
        commodity = archive.read(SHOP['SHOP'])
        offers,_ = SHOP['shop_routes'](commodity)
        depth,layer,actors = layer_setup(archive)
        for choice in raw_selection['items']:
            item = choice['itemId']
            rid = choice['resourceId']
            icon = icons[choice['iconPath']]
            if item not in offers or icon['sha256']!=choice['iconSha256']:
                raise ValueError(f'Original icon or shop binding differs at {item}')
            art,evidence = own_art(icon)
            successful = []
            try:
                stored = {}
                for path in choice['nativePaths']:
                    if path.casefold() in packed or path not in catalog[item]['installed_files']:
                        raise ValueError(f'Native route differs: {path}')
                    raw = archive.read(prefix+path)
                    key = IO['digest'](raw)
                    if key not in stored:
                        stored[key] = render_bank(raw,art,actors,item)
                    successful.append((path,raw,*stored[key]))
            except ValueError as exc:
                errors.append({'itemId':item,'paths':choice['nativePaths'],'review':str(exc)})
                continue
            worlds = []
            for path,raw,binary,meta,frames,data in successful:
                out = HERE/'frames'/str(rid)/Path(path).stem.rsplit('_',1)[1]
                proof = {'nativePath':path,'sourcePacked':False,'sourceLoose':True,'sourceSha256':IO['digest'](raw)}
                contract = {**proof,'metadata':meta}
                pngs = [{'index':i,**IO['png_write'](out/f'{i:02}.png',im,check)} for i,im in frames.items()]
                items.append({**proof,**IO['write'](out/Path(path).name,binary,check),'frames':pngs})
                contracts.append(contract)
                originals[path] = raw
                worlds.append({'path':path,'readback':data})
            studies.append({'itemId':item,'artwork':evidence,'actions':worlds})
            _,_,_,met,frm,_ = successful[0]
            batch.append((item,met,frm))
    pages = [IO['png_write'](HERE/'preview'/f'{i//6+1:02}.png',make_contact(batch[i:i+6],layer['stand'],actors),check)
             for i in range(0,len(batch),6)]
    proof = IO['json_write'](HERE/'render-evidence.json',{'items':studies,'pending':errors,'selection':selected,
          'layerDepth':depth,'drawOrder':layer,'shopSha256':IO['digest'](commodity),'contacts':pages},check)
    contract = IO['json_write'](HERE/'source-contract.json',{'items':contracts,
          'sourceArchiveSha256':registry['sourceArchiveSha256']},check)
    manifest = HERE/'manifest.json'
    receipt = IO['json_write'](manifest,{'schemaVersion':1,'purpose':__doc__,'sourceContract':contract,
                                        'renderEvidence':proof,'items':items},check)
    print(f'{len(studies)} selected mouth accessories, {len(items)} routes, {sum(len(i["frames"]) for i in items)} nonempty slots')
    for row in errors:
        print(row['itemId'],row['review'])
    return manifest,receipt,originals,items


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback',type=Path)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    parser.add_argument('--verify-baseline',type=Path)
    args = parser.parse_args()
    verification = build(args.from_readback,args.check)
    if args.fixture:
        WORLD['exercise'](*verification,args.check)
    if args.verify_baseline:
        FOOT['verify_baseline'](args.verify_baseline,verification[2])
