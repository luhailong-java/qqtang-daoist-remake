"""Attach remaining original catalog masks, face panels and accessories to native world positions."""

import argparse
from collections import defaultdict
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageFilter, ImageOps


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SECOND = runpy.run_path(str(HERE.parent/'spring-native-catalog-mouth-followup-v1/prepare.py'))
FIRST, WORLD, FOOT, SHOP, SHARED, IO, CODEC, READER = (SECOND[k] for k in (
    'PREVIOUS','WORLD','FOOT','SHOP','SHARED','IO','CODEC','READER'))
ART = FIRST['MASK']
FROZEN = ('spring-native-catalog-mouth-motion-v1','spring-native-catalog-mouth-followup-v1')
PREVIOUS_PENDING = {456,2745,4689,1052,1093,1913,2264}
PROPS = {2352,2353,2354,2642,3951,4045,4075,4161,4278,4424,4461,4462,4506,4507,4508,4559,4560,4687,4688}
DIRECTED = {3952,4075,4158,4161,4278,4461,4506,4507,4508,4558,4688}
BACK_PLATE = {1667,1668,1669,2041,2042,2043,2044,2046,2263,2641,4255,4256}
NARROW_REAR = {2352,2353,2354,2357,4267,4559,4560,4687}
DIVIDED_MOTIFS = {3955,4161,4278,4688}
REVEAL_THROUGH_COSMETIC = {3951,4075,4161,4424,4560,4688}


def selection(readback, registry, icons):
    adopted = {i['nativePath'].casefold():i['installedSha256'] for i in IO['read'](readback)['resources']}
    for folder in FROZEN:
        adopted.update({i['nativePath'].casefold():i['sha256']
                        for i in IO['read'](HERE.parent/folder/'manifest.json')['items']})
    selected = []
    for r in registry['items']:
        item, resource = r['item_id'],r['resource_id']
        if r['category']!='mouth' or item in PREVIOUS_PENDING:
            continue
        icon = f'res/uires/icon/mouth/mouth{resource}.img'
        stock = [p for p in r['installed_files'] if p.startswith('object/mouth/') and p.endswith('.img')]
        if not stock or any(p.casefold() in adopted for p in stock):
            continue
        if len(stock)!=2 or adopted.get(icon)!=icons[icon]['sha256']:
            raise ValueError(f'{item}: fixed stock world and original icon routes differ')
        selected.append({'itemId':item,'resourceId':resource,'paths':stock,'icon':icon,'iconSha256':adopted[icon]})
    return {'readback':IO['record'](readback.resolve()),'previousPendingItems':sorted(PREVIOUS_PENDING),'items':selected}


def back_plate(art):
    # Paint the inside of a solid festival mask with colour from the owned faceplate.
    w,h = art.size
    paint = Image.new('RGBA',art.size)
    source = art.load()
    rim = art.getchannel('A').filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(2.2))
    dest = paint.load()
    edge_color = [0,0,0]
    samples = 0
    for y in range(h):
        for x in range(w):
            r,g,b,a = source[x,y]
            if a>=180:
                edge_color[0]+=r
                edge_color[1]+=g
                edge_color[2]+=b
                samples+=1
    tone = [round(35+v/samples*.38) for v in edge_color]
    for y in range(h):
        for x in range(w):
            a = rim.getpixel((x,y))
            if a:
                curve = 23*((1-(x/w-.31)**2*2)*(1-y/h)) - (x/w+y/h)*8
                highlight = (5 if y<h*.28 and x<w*.44 else 0)
                dest[x,y] = (*[max(0,min(255,round(v+curve+highlight))) for v in tone],a)
    return ART['trim'](paint)


def art_for_view(item, art, direction, frame, rear=None):
    w,h = art.size
    if direction==1 and item in BACK_PLATE:
        return rear,'painted reverse surface'
    if direction==1 and item in NARROW_REAR and frame[1]<frame[0]*.55:
        return ART['trim'](art.crop((0,0,w,round(h*.33)))),'only visible upper tie or edge'
    if direction in (0,2) and item not in DIRECTED:
        portion = min(.88,max(.51,.48 + frame[0]/frame[1]*.19))
        pose = ART['trim'](art.crop((0,0,round(w*portion),h)))
        return (ImageOps.mirror(pose) if direction==2 else pose),'matched cheek or side panel'
    if direction==2 and item in DIRECTED:
        return ImageOps.mirror(art),'device or floating motif toward the opposite side'
    return art,'corresponding original visible face'


def fit_tuned(art, stock, mode, beat):
    candidate, registration = FIRST['fit'](art,stock,mode,beat)
    native,current = (IO['alpha'](im,8)['visiblePixels'] for im in (stock,candidate))
    if not native or native==current:
        return candidate,registration
    if current <= native*1.4:
        return candidate,registration
    alpha = candidate.getchannel('A')
    core = alpha.filter(ImageFilter.MinFilter(3))
    narrow = Image.blend(alpha,core,.68)
    box = alpha.point(lambda a:255 if a>=8 else 0).getbbox()
    over = current-round(native*1.40)
    # Remove only the weakest feather pixels inside the outer contour. Keep its registration border.
    if box:
        x1,y1,x2,y2 = box
        points = sorted((narrow.getpixel((x,y)),alpha.getpixel((x,y)),x,y)
                        for y in range(y1+1,y2-1) for x in range(x1+1,x2-1)
                        if alpha.getpixel((x,y))>=8 and core.getpixel((x,y)) < alpha.getpixel((x,y)))
        for _,_,x,y in points[:over]:
            alpha.putpixel((x,y),0)
        candidate.putalpha(alpha)
        return candidate,{**registration,'edgeFeatherPixelsRemoved':min(over,len(points))}
    return candidate,registration


def fit_components(art, source, mode, index, item):
    pieces = SECOND['FOOT']['HEARTS']['clusters'](source.getchannel('A'))
    if len(pieces)<=1:
        return fit_tuned(art,source,mode,index)
    largest = max(p['pixels'] for p in pieces)
    output = Image.new('RGBA',source.size)
    windows = []
    for part in pieces:
        rect = tuple(part['box'])
        if item in (3955,4161,4278,4507,4688) and part['pixels']<largest*.30:
            # Use the own painted highlights and cloud fragments for airborne subsidiary marks.
            brush = ART['trim'](art.crop((round(art.width*.34),0,art.width,round(art.height*.62))))
        elif item in NARROW_REAR and rect[2]-rect[0]<=2:
            w,h = art.size
            brush = ART['trim'](art.crop((0,0,w,round(h*.58))))
        else:
            brush = art
        part_image,method = fit_tuned(brush,source.crop(rect),mode,index)
        output.alpha_composite(part_image,rect[:2])
        windows.append({'part':list(rect),'shapeFit':method})
    return output,{'detachedComponents':windows}


def extend_effect(candidate, source):
    intended = IO['alpha'](source,8)['bounds']
    ink = IO['alpha'](candidate,8)['bounds']
    if not intended or not ink or max(abs(a-b) for a,b in zip(intended,ink,strict=True))<=2:
        return candidate
    left,top,right,bottom = intended
    fitted = candidate.crop(ink).convert('RGBa').resize((right-left,bottom-top),Image.Resampling.LANCZOS)
    output = Image.new('RGBA',candidate.size)
    output.paste(fitted.convert('RGBA'),(left,top))
    return output


def new_bank(raw, original_art, actors, item):
    meta,_ = CODEC['inspect_native'](raw,metadata_only=True)
    native_frames = [f for f in meta['frames'] if not f['empty']]
    if (meta['directions']!=4 or meta['frameCount'] not in (4,24) or meta['trailingByteLength']
        or meta['declaredCanvas']!=([65,57] if item==115 else [100,100])
        or any(f['pixelMode'] not in (3,8) for f in native_frames)):
        raise ValueError('Native container needs separate treatment')
    step = meta['frameCount']//4
    original = {f['index']:CODEC['decode_native_frame'](raw,f) for f in native_frames}
    back = back_plate(original_art) if item in BACK_PLATE else None
    first_by_key, alias, linking, images, fits = {},{}, {},{},{}
    groups = defaultdict(list)
    for row in native_frames:
        i = row['index']
        shape = original[i]
        alias[i] = first = first_by_key.setdefault((shape.size,shape.tobytes()),i)
        east = i-2*step
        if i!=first:
            head,reflect = linking[first]
        elif 2*step<=i<3*step and east in original and original[east].size==shape.size and ImageOps.mirror(original[east]).tobytes()==shape.tobytes():
            head,reflect = linking[east][0],True
        else:
            head,reflect = i,False
            direction,beat = divmod(i,step)
            replaced,view = art_for_view(item,original_art,direction,shape.size,back)
            phase = direction*6+beat
            if item in DIVIDED_MOTIFS or direction==1 and item in NARROW_REAR:
                images[i], fit = fit_components(replaced,shape,row['pixelMode'],phase,item)
            else:
                images[i], fit = fit_tuned(replaced,shape,row['pixelMode'],phase)
            if item in (4461,4688):
                images[i] = extend_effect(images[i],shape)
            fits[i] = {'view':view,**fit}
        linking[i] = (head,reflect)
        groups[head].append(row)
    for head,rows in groups.items():
        adjusted = False
        for row in rows:
            i = row['index']
            direction,beat = divmod(i,step)
            eye = SECOND['eye_bounds'](row,original[i],actors,direction,beat)
            reflect = linking[i][1]
            shape = ImageOps.mirror(images[head]) if reflect else images[head]
            before,after = (SECOND['count_opaque'](im,eye) for im in (original[i],shape))
            can_adjust = item not in PROPS or item in REVEAL_THROUGH_COSMETIC or all(after[name][level]-before[name][level]<=6
                         for name in actors for level in ('32','128'))
            if can_adjust and SECOND['clear_lens'](shape,original[i],eye,row['pixelMode']):
                images[head] = ImageOps.mirror(shape) if reflect else shape
                adjusted = True
        fits[head]['eyeApertureAdjusted'] = adjusted
    staged = {i:ImageOps.mirror(images[head]) if reflect else images[head]
              for i,(head,reflect) in linking.items()}
    binary,_, decoded = CODEC['replace_frames'](raw,staged)
    checked,_ = CODEC['inspect_native'](binary,metadata_only=True)
    if IO['framing'](raw,native_frames)!=IO['framing'](binary,[f for f in checked['frames'] if not f['empty']]):
        raise ValueError('Frame opening, empty markers or other nonpixel fields differ')
    frames,observed,metrics = {},{},[]
    for row,image in decoded:
        i = row['index']
        direction,beat = divmod(i,step)
        head,mirror = linking[i]
        areas = SECOND['eye_bounds'](row,original[i],actors,direction,beat)
        old_eye,new_eye = (SECOND['count_opaque'](im,areas) for im in (original[i],image))
        if any(new_eye[name][level]>value for name,area in old_eye.items() for level,value in area.items()):
            raise ValueError(f'Additional eye coverage in slot {i}')
        old_bounds,new_bounds = (IO['alpha'](im,8) for im in (original[i],image))
        if old_bounds['visiblePixels']:
            coverage = new_bounds['visiblePixels']/old_bounds['visiblePixels']
            floor = .55 if item==4461 else .58
            if (not floor<=coverage<=1.48 or not new_bounds['bounds'] or
                max(abs(x-y) for x,y in zip(old_bounds['bounds'],new_bounds['bounds'],strict=True))>2):
                raise ValueError(f'Original visible window differs in slot {i}: {coverage:.3f}')
        elif new_bounds['visiblePixels']:
            raise ValueError(f'Original transparent slot became visible at {i}')
        if observed.setdefault((image.size,image.tobytes()),i)!=alias[i]:
            raise ValueError(f'Original phase repeat differs at {i}')
        if mirror and image.tobytes()!=ImageOps.mirror(frames[head]).tobytes():
            raise ValueError(f'Original exact east/west mirror differs at {i}')
        frames[i] = image
        metrics.append({'index':i,'offset':row['frameOffset'],'registration':fits[head],
                        'repeatOf':alias[i],'mirrorOf':head if mirror else None,
                        'eyes':areas,'olderEyes':old_eye,'authoredEyes':new_eye,
                        'oldAlpha8':old_bounds,'authoredAlpha8':new_bounds})
    return binary,meta,frames,metrics


def build(readback, check):
    registry = IO['read'](SHARED['CATALOG'])
    icons = FIRST['inventory_sources']()
    pin = HERE/'selection.json'
    chosen = selection(readback,registry,icons) if readback else IO['read'](pin)
    chosen_ref = IO['json_write'](pin,chosen,check)
    source_rows = {r['item_id']:r for r in registry['items']}
    originals,items,contracts,results,pending,gallery = {},[],[],[],[],[]
    with ZipFile(SHARED['ARCHIVE']) as z:
        prefix = SHARED['PREFIX']
        idx = z.read(prefix+'data/object.idx')
        size = z.getinfo(prefix+'data/object.pkg').file_size
        packed = {r['path'].replace('\\','/').casefold() for r in READER.parse_index(idx,size)['entries']}
        depth,layers,actors = FIRST['layer_setup'](z)
        commodity = z.read(SHOP['SHOP'])
        offers,_ = SHOP['shop_routes'](commodity)
        if IO['digest'](z.read(registry['sourceMember']))!=registry['sourceMemberSha256']:
            raise ValueError('Fixed archive inventory records differ')
        for entry in chosen['items']:
            item,rid = entry['itemId'],entry['resourceId']
            icon = icons[entry['icon']]
            if icon['sha256']!=entry['iconSha256'] or item not in offers:
                raise ValueError(f'Exact store inventory art changed at {item}')
            original,original_record = FIRST['own_art'](icon)
            ready,storage = [],{}
            try:
                for native in entry['paths']:
                    if native.casefold() in packed or native not in source_rows[item]['installed_files']:
                        raise ValueError(f'Layer is detached or shadowed in the fixed archive: {native}')
                    raw = z.read(prefix+native)
                    key = IO['digest'](raw)
                    if key not in storage:
                        storage[key] = new_bank(raw,original,actors,item)
                    ready.append((native,raw,*storage[key]))
            except ValueError as failure:
                pending.append({'itemId':item,'paths':entry['paths'],'evidence':str(failure)})
                continue
            assets = []
            for native,raw,binary,metadata,frames,metrics in ready:
                scope = HERE/'frames'/str(rid)/Path(native).stem.rsplit('_',1)[1]
                source = {'nativePath':native,'sourcePacked':False,'sourceLoose':True,'sourceSha256':IO['digest'](raw)}
                imgs = [{'index':i,**IO['png_write'](scope/f'{i:02}.png',image,check)} for i,image in frames.items()]
                items.append({**source,**IO['write'](scope/Path(native).name,binary,check),'frames':imgs})
                contracts.append({**source,'metadata':metadata})
                originals[native] = raw
                assets.append({'path':native,'frames':metrics})
            results.append({'itemId':item,'artwork':original_record,'actions':assets})
            _,_,_,met,frm,_ = ready[0]
            gallery.append((item,met,frm))
    contacts = [IO['png_write'](HERE/'preview'/f'{n//6+1:02}.png',
                FIRST['make_contact'](gallery[n:n+6],layers['stand'],actors),check) for n in range(0,len(gallery),6)]
    read = IO['json_write'](HERE/'render-evidence.json',{'items':results,'selection':chosen_ref,'pending':pending,
           'layerDepth':depth,'shopSha256':IO['digest'](commodity),'contacts':contacts},check)
    contract = IO['json_write'](HERE/'source-contract.json',{'sourceArchiveSha256':registry['sourceArchiveSha256'],
                                                             'items':contracts},check)
    manifest = HERE/'manifest.json'
    receipt = IO['json_write'](manifest,{'schemaVersion':1,'purpose':__doc__,'sourceContract':contract,
                                        'renderEvidence':read,'items':items},check)
    print(f'{len(results)} accessories, {len(items)} routes, {sum(len(x["frames"]) for x in items)} occupied native positions')
    for error in pending:
        print(error['itemId'],error['evidence'])
    return manifest,receipt,originals,items


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--from-readback',type=Path)
    cli.add_argument('--check',action='store_true')
    cli.add_argument('--fixture',action='store_true')
    cli.add_argument('--verify-baseline',type=Path)
    args = cli.parse_args()
    bundle = build(args.from_readback,args.check)
    if args.fixture:
        WORLD['exercise'](*bundle,args.check)
    if args.verify_baseline:
        FOOT['verify_baseline'](args.verify_baseline,bundle[2])
