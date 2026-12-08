"""Mount original hat rims and narrow ribbon profiles using the native actor clearances."""

import argparse
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageOps


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ADJUST = runpy.run_path(str(HERE.parent/'spring-native-festival-caps-direction-refinement-v1/prepare.py'))
FOLLOW,CAP,HEAD,IO,CODEC,READER,WARDROBE,SHOP = (ADJUST[k] for k in
    ('FOLLOW','CAP','HEAD','IO','CODEC','READER','WARDROBE','SHOP'))
ITEMS = (2260,2699,4239)
AREA_EDGE = .34
THIN_FRAMES = {2260:(.63,.61),4239:(.49,.66)}
HELD = {2699}


def flower_rear(front):
    source=front.convert('RGBa').resize((300,300),Image.Resampling.LANCZOS).convert('RGBA')
    paper=Image.new('RGBA',(300,300))
    for source_box,cast_outline,energy in (
        ((153,80,240,142),(4,111,297,231),.88),
        ((147,45,224,101),(49,23,254,183),1.0),
    ):
        texture=source.crop(source_box).convert('RGB').resize(paper.size,Image.Resampling.BICUBIC)
        mask=Image.new('L',paper.size)
        ImageDraw.Draw(mask).ellipse(cast_outline,fill=255)
        texture=ImageEnhance.Brightness(texture).enhance(energy).convert('RGBA')
        texture.putalpha(mask.filter(ImageFilter.GaussianBlur(1.8)))
        paper.alpha_composite(texture)
    ornamental=ImageOps.mirror(source.crop((0,12,145,219)))
    veil=Image.new('L',ornamental.size)
    canvas=ImageDraw.Draw(veil)
    canvas.ellipse((8,4,144,179),fill=255)
    canvas.polygon([(94,102),(139,140),(140,206),(112,181),(99,145)],fill=255)
    ornamental.putalpha(ImageChops.multiply(ornamental.getchannel('A'),veil.filter(ImageFilter.GaussianBlur(2.4))))
    paper.alpha_composite(ornamental,(147,22))
    return ADJUST['trim'](paper)


def top_fit(item, direction, phase, tile, stock, rules):
    alpha = stock.getchannel('A')
    hard = alpha.point(lambda a:255 if a>=32 else 0)
    left,top,right,bottom = hard.getbbox()
    width,height = right-left,bottom-top
    old_area = sum(alpha.histogram()[128:])
    x_min,y_min = THIN_FRAMES[item]
    panel = CAP['art_phase'](tile,phase,direction)
    values = (1,.96,.90,.85,.80,.75,.70,.65,.60,.55,.50,.45)
    sizes = sorted(((x,y) for x in values if x>=x_min for y in values if y>=y_min),
                   key=lambda v: ((1-v[0])**2+(1-v[1])**2, -v[0]*v[1]))
    for scale_x,scale_y in sizes:
        w,h = max(1,round(width*scale_x)),max(1,round(height*scale_y))
        fitted = panel.resize((w,h),Image.Resampling.LANCZOS).convert('RGBA')
        if phase:
            toned = ImageEnhance.Brightness(fitted.convert('RGB')).enhance(CAP['STRENGTH'][phase]).convert('RGBA')
            toned.putalpha(fitted.getchannel('A'))
            fitted = toned
        if sum(fitted.getchannel('A').point(CAP['ALPHA32']).histogram()[128:]) < old_area*AREA_EDGE:
            continue
        aim = left + (width-w)//2
        xs = sorted(range(stock.width-w+1),key=lambda x:abs(x-aim))
        ys = sorted(range(stock.height-h+1),key=lambda y:abs(y-top))[:13]
        if item==2260 and direction==1:
            ys = [y for y in ys if y<=top+3]
        for y in ys:
            for x in xs:
                out = Image.new('RGBA',stock.size)
                out.alpha_composite(fitted,(x,y))
                if CAP['matches'](out,rules):
                    return out,{'nativePlacement':[x,y,w,h],'direction':direction,'phase':phase,'align':'upper attachment'}
    raise ValueError('No position retains the original outline area and the three actors’ face clearance')


def frame_art(item,meta,old,repeats,mirrors,actors,views):
    constraints,verify = CAP['frame_constraints'](item,old,meta['frames'],meta,repeats,mirrors,actors)
    stride = meta['frameCount']//meta['directions']
    art,poses = {},{}
    for i,rep in enumerate(repeats):
        if rep!=i:
            art[i],poses[i] = art[rep],{'repeatOf':rep}
            continue
        if i in mirrors:
            art[i],poses[i] = ImageOps.mirror(art[mirrors[i]]),{'mirrorOf':mirrors[i]}
            continue
        direction,phase = divmod(i,stride)
        if item==2260 and direction==1:
            art[i],poses[i] = top_fit(item,direction,phase,views[direction],old[i],constraints[i])
            continue
        try:
            art[i],poses[i] = CAP['fit'](views[direction],old[i],phase,direction,constraints[i],item,i)
        except ValueError:
            try:
                art[i],poses[i] = top_fit(item,direction,phase,views[direction],old[i],constraints[i])
            except ValueError as wrong:
                raise ValueError(f'Frame {i}: {wrong}') from wrong
    return art,poses,verify


def select(snapshot,registry,icons):
    proof = IO['read'](snapshot)
    covered = {e['nativePath'].casefold():e['installedSha256'] for e in proof['resources']}
    result = []
    for i in ITEMS:
        item = registry[i]
        files = FOLLOW['world_paths'](item)
        if any(p.casefold() in covered for p in files) or covered.get(icons[i]['nativePath'].casefold())!=icons[i]['sha256']:
            raise ValueError(f'{i}: current asset or exact shop icon route changed')
        result.append({'itemId':i,'resourceId':item['resource_id'],'paths':files,'iconSha256':icons[i]['sha256']})
    return {'items':result,'basis':IO['record'](snapshot.resolve())}


def pack(snapshot,check):
    catalog = IO['read'](HEAD['CATALOG'])
    registry = {v['item_id']:v for v in catalog['items']}
    layer = IO['read'](CAP['REGISTER'])
    icons = FOLLOW['icon_records']()
    actors = WARDROBE['load_actors'](layer['actorLayers'])
    samples = CAP['fixed_actor_samples'](actors)
    selection = HERE/'selection.json'
    chosen = select(snapshot,registry,icons) if snapshot else IO['read'](selection)
    selection_pin = IO['json_write'](selection,chosen,check)
    files,source,stock,reports,pending = [],[],{},[],[]
    with ZipFile(HEAD['ARCHIVE']) as archive:
        pref = HEAD['PREFIX']
        pins = {catalog['sourceMember']:catalog['sourceMemberSha256'],
                pref+CAP['CAP']['Z_INI']:layer['layerDepthConfig']['sha256'],
                pref+CAP['CAP']['Z_CFG']:layer['compiledLayerSha256']}
        if any(IO['digest'](archive.read(n))!=h for n,h in pins.items()):
            raise ValueError('Pinned native draw order or inventory source changed')
        idx=archive.read(pref+'data/object.idx')
        length=archive.getinfo(pref+'data/object.pkg').file_size
        packed={x['path'].replace('\\','/').casefold() for x in READER.parse_index(idx,length)['entries']}
        commodity=archive.read(SHOP['SHOP'])
        offers,_=SHOP['shop_routes'](commodity)
        for item in chosen['items']:
            identifier=item['itemId']
            if identifier in HELD:
                pending.append({**item,'reason':'Rear visor remains detached from the crown at native scale'})
                continue
            try:
                old,meta=FOLLOW['inspect_world'](archive,item,registry[identifier],packed)
                if identifier not in offers or icons[identifier]['sha256']!=item['iconSha256']:
                    raise ValueError('Original item offer or inventory art differs')
                views,origin=ADJUST['angles'](identifier,icons[identifier])
                if identifier==2260:
                    original=FOLLOW['cap_art'](identifier,icons[identifier])[0][3]
                    views[1]=flower_rear(original)
                    origin['rearView']='Rounded crown and woven brim with the same original trailing flower'
                pictures,repeats,mirrors=CAP['repeat_and_mirror'](old,meta)
                authored,poses,counts=frame_art(identifier,meta,pictures,repeats,mirrors,samples,views)
                serialized,recovered,read=CODEC['replace_frames'](old,authored)
                if IO['framing'](old,meta['frames'])!=IO['framing'](serialized,recovered['frames']):
                    raise ValueError('Native frame position, palette or nonpixel data changed')
                decoded=[img for _,img in read]
                visibility=CAP['verify_pixels'](identifier,decoded,repeats,mirrors,counts)
                for i,(new,before) in enumerate(zip(decoded,pictures,strict=True)):
                    before_area=sum(before.getchannel('A').histogram()[128:])
                    new_area=sum(new.getchannel('A').histogram()[128:])
                    if not AREA_EDGE<=new_area/before_area<=2.05:
                        raise ValueError(f'Frame {i} differs too much from the stock silhouette area')
            except ValueError as error:
                pending.append({**item,'reason':str(error)})
                continue
            out=HERE/str(identifier)
            preview=CAP['native_preview'](identifier,decoded,meta['frames'],meta,actors,layer['registration']['layerOrders'])
            contact=IO['png_write'](out/'native-contact.png',preview,check)
            complete=[{'index':i,**IO['png_write'](out/'frames'/f'{i:02}.png',img,check)} for i,img in enumerate(decoded)]
            for native in item['paths']:
                common={'nativePath':native,'sourceSha256':IO['digest'](old),'sourceLoose':True,'sourcePacked':False}
                files.append({**common,**IO['write'](out/Path(native).name,serialized,check),'frames':complete})
                source.append({**common,'metadata':meta})
                stock[native]=old
            reports.append({'itemId':identifier,'contact':contact,'poses':poses,'faceAndHair':visibility,
                            'relevantOffers':offers[identifier],**origin})
    detail=IO['json_write'](HERE/'render-evidence.json',{'schemaVersion':1,'selection':selection_pin,'items':reports,
        'pending':pending,'sourceShopSha256':IO['digest'](commodity),'nativeRuntimeVerified':False},check)
    target=HERE/'overlay'
    contract=IO['json_write'](target/'source-contract.json',{'schemaVersion':1,'sourceArchiveSha256':catalog['sourceArchiveSha256'],
        'items':source},check)
    manifest=target/'manifest.json'
    receipt=IO['json_write'](manifest,{'schemaVersion':1,'purpose':__doc__,'sourceContract':contract,'renderEvidence':detail,
        'items':files},check)
    print(f'{len(reports)} cosmetic caps, {len(files)} paths, {sum(len(row["frames"]) for row in files)} frames')
    for entry in pending:
        print(entry['itemId'],entry['reason'])
    return manifest,receipt,stock,files


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--from-readback',type=Path)
    cli.add_argument('--check',action='store_true')
    cli.add_argument('--fixture',action='store_true')
    args=cli.parse_args()
    result=pack(args.from_readback,args.check)
    if args.fixture and result[3]:
        CAP['exercise'](*result,args.check)
