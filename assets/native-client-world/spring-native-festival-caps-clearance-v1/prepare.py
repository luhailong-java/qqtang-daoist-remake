"""Fit corrected original fabric, ornaments, and glass to native wearable directions."""

import argparse
from collections import deque
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = runpy.run_path(str(HERE.parent/'spring-native-caps-side-margin-v1/prepare.py'))
ADJUST,FOLLOW,CAP,HEAD,IO,CODEC,READER,WARDROBE,SHOP = (BASE[k] for k in
    ('ADJUST','FOLLOW','CAP','HEAD','IO','CODEC','READER','WARDROBE','SHOP'))
ITEMS = (1146,1147,2699,2701,2975,4342,3900,4104)
VISUAL_HOLDS = {2699: 'North crown and rear closure sit visibly high and off-center on hair'}


def prepared_source(picture):
    return picture.convert('RGBa').resize((300,300),Image.Resampling.LANCZOS).convert('RGBA')


def scarf_reverse(source):
    reverse = source.copy()
    band = source.crop((101,64,129,115)).resize((103,66), Image.Resampling.BICUBIC)
    matte = Image.new('L', band.size)
    ImageDraw.Draw(matte).ellipse((4,-11,99,60),fill=255)
    band.putalpha(matte.filter(ImageFilter.GaussianBlur(4)))
    reverse.alpha_composite(band,(99,59))
    return reverse


def scarf_profile(source, angle):
    paste,finish,new = (ADJUST[k] for k in ('paste','trim','painting'))
    art = new()
    if angle==0:
        paste(art,source,(1,31,28,100),(0,20,37,78),True)
        paste(art,source,(18,0,100,50),(32,0,100,64))
        paste(art,source,(6,42,38,71),(23,27,47,52),True)
    elif angle==1:
        paste(art,source,(7,22,37,97),(65,30,100,86),True)
        paste(art,scarf_reverse(source),(13,0,89,39),(0,0,77,55),True)
        paste(art,source,(23,35,41,65),(53,32,84,59),True)
    else:
        paste(art,source,(0,0,100,55),(3,0,97,64))
        paste(art,source,(0,39,24,87),(0,32,23,71))
        paste(art,source,(79,31,100,70),(78,32,100,70))
    return finish(art)


def berry_skin(source):
    skin = source.crop((106,122,130,153)).convert('RGB').resize(source.size,Image.Resampling.BICUBIC)
    for y in range(skin.height):
        for x in range(skin.width):
            radius=((x-124)/195)**2 + ((y-108)/184)**2
            shade=max(.59, 1.08-.36*radius)
            skin.putpixel((x,y),tuple(min(255,round(channel*shade)) for channel in skin.getpixel((x,y))))
    skin = skin.convert('RGBA')
    for x,y,angle in ((47,113,-19),(101,97,-10),(177,100,4),(233,124,21),(76,147,-17),
                      (138,133,-4),(192,153,14),(248,167,24),(45,184,-21),(106,188,-9),
                      (159,176,3),(214,203,17),(77,220,-12),(144,229,0),(182,221,8)):
        seed = source.crop((90,124,108,153)).resize((14,23),Image.Resampling.LANCZOS)
        matte=Image.new('L',seed.size)
        ImageDraw.Draw(matte).ellipse((1,0,12,22),fill=255)
        seed.putalpha(matte.filter(ImageFilter.GaussianBlur(1.2)))
        seed=seed.rotate(angle,Image.Resampling.BICUBIC,expand=True)
        skin.alpha_composite(seed,(x,y))
    return skin


def closed_fabric(source, mode):
    if mode=='sport':
        panel_box = (65,20,284,232)
        height = 71
    elif mode=='berry':
        panel_box = (55,86,135,171)
        height = 87
    elif mode=='wig':
        panel_box = (91,42,208,116)
        height = 84
    else:
        panel_box = (42,58,226,133)
        height = 81
    cap = Image.new('RGBA',source.size)
    sample = (berry_skin(source) if mode=='berry' else
              source.crop(panel_box).convert('RGB').resize(cap.size,Image.Resampling.BICUBIC))
    matte = Image.new('L',cap.size)
    ImageDraw.Draw(matte).ellipse((6,45,294,height*3),fill=255)
    sample = sample.convert('RGBA')
    sample.putalpha(matte.filter(ImageFilter.GaussianBlur(1.8)))
    cap.alpha_composite(sample)
    top = source.crop((0,0,300,104))
    transition = top.getchannel('A')
    shade = Image.new('L',top.size)
    brush = ImageDraw.Draw(shade)
    for y in range(shade.height):
        brush.line((0,y,shade.width-1,y),fill=min(255,round(255*(shade.height-y)/23)))
    top.putalpha(ImageChops.multiply(transition,shade))
    cap.alpha_composite(ImageOps.mirror(top))
    if mode=='sport':
        flap = Image.new('L',cap.size)
        ImageDraw.Draw(flap).arc((53,45,247,221),139,396,fill=215,width=10)
        seam = source.crop((128,114,168,137)).convert('RGB').resize(cap.size,Image.Resampling.BICUBIC).convert('RGBA')
        seam.putalpha(ImageChops.multiply(flap,cap.getchannel('A')))
        cap.alpha_composite(seam)
    return ADJUST['trim'](cap)


def front_opening(source, style):
    paste,finish,new = (ADJUST[k] for k in ('paste','trim','painting'))
    art = new()
    if style=='berry':
        paste(art,source,(0,0,100,74),(0,0,100,65))
        paste(art,source,(6,49,30,100),(7,45,25,93))
        paste(art,source,(71,53,98,100),(75,44,94,93))
        clearance = (23,49,77,114)
    elif style=='jewels':
        paste(art,source,(0,0,100,35),(0,0,100,44))
        paste(art,source,(0,25,28,100),(0,38,23,100))
        paste(art,source,(73,25,100,100),(77,38,100,100))
        clearance = (23,36,77,103)
    else:
        paste(art,source,(0,0,100,52),(0,0,100,53))
        paste(art,source,(0,29,37,100),(0,36,32,99))
        paste(art,source,(63,29,100,100),(68,36,100,99))
        clearance = (29,43,71,103)
    cut = Image.new('L',art.size)
    ImageDraw.Draw(cut).ellipse(ADJUST['rect'](clearance),fill=255)
    art.putalpha(ImageChops.subtract(art.getchannel('A'),cut.filter(ImageFilter.GaussianBlur(2.1))))
    return finish(art)


def glass_views(source):
    result=[]
    for direction in range(4):
        glass=ImageOps.mirror(source) if direction in (1,2) else source.copy()
        f=glass.getchannel('A')
        mask=Image.new('L',glass.size)
        brush=ImageDraw.Draw(mask)
        brush.ellipse((25,29,275,258),fill=224)
        brush.ellipse((43,48,255,240),fill=244)
        mask=mask.filter(ImageFilter.GaussianBlur(6))
        glass.putalpha(ImageChops.multiply(f,ImageOps.invert(mask)))
        result.append(glass)
    return result


def directions(item, icon):
    artwork,evidence = FOLLOW['cap_art'](item,icon)
    master=prepared_source(artwork[3])
    if item in (1146,1147):
        artwork[0],artwork[1],artwork[3]=(scarf_profile(master,heading) for heading in (0,1,3))
        artwork[2]=ImageOps.mirror(artwork[0])
        note='Original scarf turns with a separately placed tie and a shallow crown'
    elif item in (2699,2701):
        artwork[1]=closed_fabric(master,'sport' if item==2699 else 'hood')
        note='Crown and lower rear seam are mounted independently of the face brim'
    elif item in (2975,4104):
        style='berry' if item==2975 else 'wig'
        artwork[1]=closed_fabric(master,style)
        artwork[3]=front_opening(master,style)
        note='Closed rear panel and a re-cut open front derived from the exact original'
    elif item==4342:
        artwork[3]=front_opening(master,'jewels')
        artwork[1]=ImageOps.mirror(artwork[3])
        note='Individual pearl strings hang outside the widened front arch'
    else:
        artwork=glass_views(master)
        note='Own polished rim retained while the center pane remains translucent'
    return artwork,{**evidence,'authoredProjection':note}


def strong_outline(image):
    channel=image.getchannel('A')
    opaque=channel.point(lambda alpha:255 if alpha>=32 else 0)
    w,h=opaque.size
    live={(x,y) for y in range(h) for x in range(w) if opaque.getpixel((x,y))}
    groups=[]
    while live:
        point=live.pop()
        group=[point]
        q=deque(group)
        while q:
            x,y=q.popleft()
            for point in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
                if point in live:
                    live.remove(point)
                    group.append(point)
                    q.append(point)
        groups.append(group)
    minimum=max(5,round(max(len(group) for group in groups)*.012))
    body=[pix for group in groups if len(group)>=minimum for pix in group]
    xs,ys=zip(*body)
    return (min(xs),min(ys),max(xs)+1,max(ys)+1),len(body)


def fit(art,old,heading,phase,rules,item):
    envelope,stock_significant=strong_outline(old)
    x0,y0,x1,y1=envelope
    width,height=x1-x0,y1-y0
    stock_area=sum(old.getchannel('A').histogram()[128:])
    panel=CAP['art_phase'](art,phase,heading)
    scales=(1,.96,.90,.86,.80,.74,.68,.61,.56)
    pairs=sorted(((sx,sy) for sx in scales for sy in scales),key=lambda dims:sum((1-d)**2 for d in dims))
    for sx,sy in pairs:
        w,h=max(1,round(width*sx)),max(1,round(height*sy))
        piece=panel.resize((w,h),Image.Resampling.LANCZOS).convert('RGBA')
        if phase:
            alpha=piece.getchannel('A')
            piece=piece.convert('RGB').point(lambda channel:min(255,round(channel*CAP['STRENGTH'][phase]))).convert('RGBA')
            piece.putalpha(alpha)
        high=sum(piece.getchannel('A').point(CAP['ALPHA32']).histogram()[128:])
        floor=.22 if item==3900 else .34
        if not floor<=high/stock_area<=2.10:
            continue
        idealx=x0+(width-w)//2
        idealy=y0+(height-h)//3
        search=sorted(((x,y) for x in range(max(0,idealx-12),min(old.width-w,idealx+12)+1)
                       for y in range(max(0,idealy-11),min(old.height-h,idealy+8)+1)),
                      key=lambda xy:(abs(xy[0]-idealx)+1.2*abs(xy[1]-idealy)))
        for x,y in search:
            if heading==1 and y>y0+3:
                continue
            fit=Image.new('RGBA',old.size)
            fit.alpha_composite(piece,(x,y))
            if CAP['matches'](fit,rules):
                return fit,{'fitXYWH':[x,y,w,h],'mainStockEnvelope':envelope,
                            'originalSignificantPixels':stock_significant,'authoredVisiblePixels':high,
                            'view':heading,'phase':phase}
    raise ValueError('Authored view does not retain the face clearance, hair mount, and visible silhouette')


def register(item,metadata,old,repeats,mirrors,actors,views):
    limits,evidence=CAP['frame_constraints'](item,old,metadata['frames'],metadata,repeats,mirrors,actors)
    stride=metadata['frameCount']//metadata['directions']
    outputs,choices={},{}
    for i,rep in enumerate(repeats):
        if rep!=i:
            outputs[i],choices[i]=outputs[rep],{'repeatOf':rep}
        elif i in mirrors:
            outputs[i],choices[i]=ImageOps.mirror(outputs[mirrors[i]]),{'mirrorOf':mirrors[i]}
        else:
            view,phase=divmod(i,stride)
            try:
                outputs[i],choices[i]=fit(views[view],old[i],view,phase,limits[i],item)
            except ValueError as error:
                raise ValueError(f'Frame {i}: {error}') from error
    return outputs,choices,evidence


def plan(proof,records,icons):
    snapshot=IO['read'](proof)
    resources={r['nativePath'].casefold():r['installedSha256'] for r in snapshot['resources']}
    rows=[]
    for item in ITEMS:
        registry=records[item]
        paths=FOLLOW['world_paths'](registry)
        icon=icons[item]
        if any(p.casefold() in resources for p in paths) or resources.get(icon['nativePath'].casefold())!=icon['sha256']:
            raise ValueError(f'{item}: current native appearance or exact original icon differs')
        rows.append({'itemId':item,'resourceId':registry['resource_id'],'paths':paths,'iconSha256':icon['sha256']})
    return {'basis':IO['record'](proof.resolve()),'items':rows}


def build(snapshot,check):
    inventory=IO['read'](HEAD['CATALOG'])
    hats={r['item_id']:r for r in inventory['items']}
    layer=IO['read'](CAP['REGISTER'])
    actors=WARDROBE['load_actors'](layer['actorLayers'])
    samples=CAP['fixed_actor_samples'](actors)
    icons=FOLLOW['icon_records']()
    source=HERE/'selection.json'
    selection=plan(snapshot,hats,icons) if snapshot else IO['read'](source)
    source_pin=IO['json_write'](source,selection,check)
    built,unsupported,files,contracts,originals=[],[],[],[],{}
    with ZipFile(HEAD['ARCHIVE']) as archive:
        base=HEAD['PREFIX']
        pins={inventory['sourceMember']:inventory['sourceMemberSha256'],
              base+CAP['CAP']['Z_INI']:layer['layerDepthConfig']['sha256'],
              base+CAP['CAP']['Z_CFG']:layer['compiledLayerSha256']}
        if any(IO['digest'](archive.read(path))!=pin for path,pin in pins.items()):
            raise ValueError('The fixed native catalog or world draw order differs')
        idx=archive.read(base+'data/object.idx')
        packed={v['path'].replace('\\','/').casefold() for v in READER.parse_index(idx,archive.getinfo(
          base+'data/object.pkg').file_size)['entries']}
        commerce=archive.read(SHOP['SHOP'])
        offers,_=SHOP['shop_routes'](commerce)
        for entry in selection['items']:
            item=entry['itemId']
            if item in VISUAL_HOLDS:
                unsupported.append({**entry,'reason':VISUAL_HOLDS[item]})
                continue
            try:
                source,meta=FOLLOW['inspect_world'](archive,entry,hats[item],packed)
                if item not in offers or icons[item]['sha256']!=entry['iconSha256']:
                    raise ValueError('The original icon or commodity route changed')
                views,origins=directions(item,icons[item])
                old,repeats,mirrors=CAP['repeat_and_mirror'](source,meta)
                new,poses,verification=register(item,meta,old,repeats,mirrors,samples,views)
                compiled,decoded,rgba=CODEC['replace_frames'](source,new)
                if IO['framing'](source,meta['frames'])!=IO['framing'](compiled,decoded['frames']):
                    raise ValueError('Nonpixel bytes, frame offsets or container size changed')
                images=[p for _,p in rgba]
                measurements=CAP['verify_pixels'](item,images,repeats,mirrors,verification)
            except ValueError as error:
                unsupported.append({**entry,'reason':str(error)})
                continue
            out=HERE/str(item)
            proof=CAP['native_preview'](item,images,meta['frames'],meta,actors,layer['registration']['layerOrders'])
            preview=IO['png_write'](out/'native-contact.png',proof,check)
            variants=[IO['png_write'](out/f'view-{d}.png',view,check) for d,view in zip('enws',views,strict=True)]
            frames=[{'index':i,**IO['png_write'](out/'frames'/f'{i:02}.png',im,check)} for i,im in enumerate(images)]
            for path in entry['paths']:
                pin={'nativePath':path,'sourceSha256':IO['digest'](source),'sourceLoose':True,'sourcePacked':False}
                files.append({**pin,**IO['write'](out/Path(path).name,compiled,check),'frames':frames})
                contracts.append({**pin,'metadata':meta})
                originals[path]=source
            built.append({'itemId':item,'contact':preview,'views':variants,'fit':poses,'faceAndHair':measurements,
                          'commodityRoutes':offers[item],**origins})
    render=IO['json_write'](HERE/'render-evidence.json',{'schemaVersion':1,'selection':source_pin,'items':built,
        'pending':unsupported,'sourceCommoditySha256':IO['digest'](commerce),'nativeRuntimeVerified':False},check)
    overlay=HERE/'overlay'
    contract=IO['json_write'](overlay/'source-contract.json',{'schemaVersion':1,
        'sourceArchiveSha256':inventory['sourceArchiveSha256'],'items':contracts},check)
    manifest=overlay/'manifest.json'
    receipt=IO['json_write'](manifest,{'schemaVersion':1,'purpose':__doc__,'sourceContract':contract,'renderEvidence':render,
        'items':files},check)
    print(f'{len(built)} native cap designs / {len(files)} files / {sum(len(r["frames"]) for r in files)} occupied frames')
    for mark in unsupported:
        print(mark['itemId'],mark['reason'])
    return manifest,receipt,originals,files


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback',type=Path)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    flags=parser.parse_args()
    result=build(flags.from_readback,flags.check)
    if flags.fixture and result[3]:
        CAP['exercise'](*result,flags.check)
