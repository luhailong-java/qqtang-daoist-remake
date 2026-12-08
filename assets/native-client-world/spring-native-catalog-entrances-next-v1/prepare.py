"""Build twelve registered entry scenes from the game's original shop paintings."""

import argparse
from io import BytesIO
from math import cos, hypot, pi, sin, sqrt
from pathlib import Path
import random
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FEATURED = runpy.run_path(str(HERE.parent/'spring-native-featured-entrance-motion-v1/prepare.py'))
WORLD = runpy.run_path(str(HERE.parent/'spring-native-featured-bubbles-second-v1/prepare.py'))
IO, CODEC, STARTER = (FEATURED[k] for k in ('IO','CODEC','STARTER'))
SHOP = WORLD['SHOP']
SKINS = {
    # resource: item, frames, primary light, secondary light
    7: (18,6,(235,135,180),(144,231,211)),
    11: (1040,12,(252,150,166),(255,223,165)),
    12: (1041,12,(244,113,150),(255,199,170)),
    14: (1112,11,(91,177,228),(213,246,242)),
    18: (1163,17,(243,160,91),(255,228,153)),
    24: (1275,6,(218,95,76),(255,200,117)),
    28: (1427,12,(235,144,55),(255,225,124)),
    30: (1567,9,(222,107,129),(238,177,139)),
    48: (2413,10,(249,114,84),(255,210,107)),
    79: (4179,9,(177,223,164),(255,219,113)),
    81: (4380,8,(157,222,153),(254,223,164)),
    82: (4381,10,(151,213,235),(249,207,153)),
}
SHAPES = ('paintedCell','provenance','mother','generationRecord')
BASELINE = ROOT/'.artifacts/online-art-20261206/entrance-and-trail-live-combined.json'
BASELINE_SHA = '3740be2404fbb0a692bd1e2dee238996bf203c2fa2b21e6ddc0a11b2fffa48b6'
STAGE = FEATURED['STAGE']
place, star, arc, line, bloom = (FEATURED[f] for f in ('place','star','arc','line','bloom'))


def panel():
    return Image.new('RGBA',STAGE)


def clamp(value):
    return max(0,min(1,value))


def painted_cut(art, box=None):
    if box:
        w,h = art.size
        art = art.crop(tuple(round(v*(w if k%2==0 else h)) for k,v in enumerate(box)))
    a = art.getchannel('A')
    bounds = a.point(lambda v:255 if v>=26 else 0).getbbox()
    if bounds is None:
        raise ValueError('Prepared original effect crop has no pigment')
    return art.crop(bounds)


def paint_source(record):
    for row in record.values():
        FEATURED['checked'](row)
    with Image.open(FEATURED['checked'](record['paintedCell'])) as im:
        return painted_cut(im.convert('RGBA'))


def time_lights(t, RGB, base):
    sky = Image.new('RGB',(100,100))
    sky.putdata([
        tuple(max(0,min(255,round(value+max(0,1-hypot((x-50)/65,(y-40)/70))*RGB[k]
                  + 2*cos(t*6+x/15)))) for k,value in enumerate(base))
        for y in range(100) for x in range(100)
    ])
    return sky.resize(STAGE, Image.Resampling.BICUBIC).convert('RGBA')


def background(scene, resource, t, glow):
    if resource == 14:
        bright = max(0,sin((t-.35)*pi*4))**8*glow
        layer = time_lights(t,(10+70*bright,28+91*bright,48+100*bright),(7,21,35))
    elif resource == 30:
        layer = time_lights(t,(16,20,35),(228,183,156))
    elif resource == 48:
        layer = time_lights(t,(87,37,22),(103,22,29))
    else:
        layer = time_lights(t,(34,46,65),(13,29,61))
    scene.alpha_composite(layer)


def streamers(scene, t, own, colors, energy):
    rose, jade = colors
    layer = panel()
    d = ImageDraw.Draw(layer)
    place(scene,own,51,30-3*sin(t*6),74+6*sin(t*pi),.98,15*sin(t*5))
    for i in range(9):
        points=[]
        scroll=(t*.64+i*.117)%1
        for k in range(13):
            v=k/12
            y=33+61*v+5*i%8
            x=49+(i-4)*v*9+8*sin(7*v+7*scroll)+3*sin(18*v+i)
            points.append((x,y))
        line(d,points,(rose,jade,(245,196,111), (186,168,249))[i%4],165+80*energy,1.5+(i%3)*.45)
    bloom(scene,layer)


def falling_motif(scene, w, h, t, own, expected, heart):
    shape = (.0,.0,.57,.43)
    if heart:
        shape = (.0,.0,.55,.46)
    shape = painted_cut(own,shape)
    # Sparse stock planes are the paths of a few falling petals or hearts,
    # so authored marks are small and distributed across the apparent window.
    quantity = 3+round(expected/76)
    span = sqrt(expected/max(1,quantity)) * sqrt(10000/(w*h)) * (1.35 if heart else 1.50)
    rng=random.Random(199 if heart else 101)
    for i in range(quantity):
        offset = rng.random()
        phase=(t*(.9+.14*(i%3))+offset)%1
        x=min(93,max(7,rng.uniform(9,89)+8*sin(phase*6+i)))
        y=6+88*phase
        size=span*(.76+.25*sin(i+2*t)+.16*(i%2))
        order=(-29,10,40,-14)[i%4]
        place(scene,shape,x,y,max(5,size),.80+.2*sin(phase*pi),order+43*sin(phase*3))


def storm(scene, t, own, colors, energy):
    blue, light=colors
    layer = panel()
    draw=ImageDraw.Draw(layer)
    random_source=random.Random(21)
    for i in range(35):
        y=(random_source.uniform(10,110)+105*t*(1+i%3/8))%100
        x=(random_source.uniform(0,110)-27*t)%100
        line(draw,[(x,y),(x-4,y+9+(i%4))],blue,80+64*energy,.6+(i%3)*.3)
    for i in range(3):
        arc(draw,(7+i*6,76-i*2,94-i*8,105-i*5),181,344,blue,64+20*i,1.0)
    lightning = max(0,sin((t-.23)*pi*4))**6
    if lightning>.18:
        bx=62+12*sin(t*8)
        points=[(bx,34),(bx-8,49),(bx+1,48),(bx-10,71),(bx-2,59)]
        line(draw,points,light,255*lightning,2.0)
    place(scene,own,57-14*t,39-6*cos(t*5),76,.90,3*sin(t*4))
    bloom(scene,layer)


def fireworks(scene, t, own, colors):
    gold, light=colors
    layer=panel()
    draw=ImageDraw.Draw(layer)
    for i,(x,y,lag) in enumerate(((24,51,.08),(55,28,.20),(78,61,.29))):
        p=clamp((t-lag)*1.42)
        if p<=0:
            ux,uy=x+2,y+43*(1-t/max(.08,lag))
            line(draw,[(ux,uy+12),(ux-1,uy),(ux-2,uy-4)],gold,226,1.3)
            star(draw,ux,uy-4,2.3,light,255)
            continue
        radius=7+(18+5*i)*sin(p*pi*.78)
        opacity=clamp(1-(p-.48)*1.7)
        for j in range(10):
            phi=2*pi*j/10+.19*i+.75*t
            start=radius*(.54+.05*(j%3))
            end=radius*(.84+.10*(j%2))
            line(draw,[(x+cos(phi)*start,y+sin(phi)*start),
                       (x+cos(phi)*end,y+sin(phi)*end+15*p*p)], gold,200*opacity,.7+.38*(j%3))
            star(draw,x+cos(phi)*end,y+sin(phi)*end+15*p*p,1.35+i*.19,light,222*opacity)
        if .12<p<.68:
            place(scene,own,x,y,13+27*p,min(.78,opacity*.75),23*p)
    for i in range(10):
        phi=i*2.39996+t
        r=24+22*sin((i*.17+t)%1*pi)
        star(draw,50+r*cos(phi),50+r*sin(phi),.85+(i%3)*.42,light,92)
    bloom(scene,layer)


def procession(scene, resource, t, own, colors, energy, stock_box_width, slot_w):
    tint,light=colors
    layer=panel()
    draw=ImageDraw.Draw(layer)
    if resource==24:
        visible=stock_box_width!=slot_w
        x= 35-34*t if visible else 67-30*t
        y=56+3*sin(11*t)
        size= 78 if visible else 60+27*energy
    elif resource==79:
        x=45+7*sin(t*7)
        y=66-26*t+4*sin(10*t)
        size=47+45*t
    else:
        x=67-50*t
        y=58+5*sin(13*t)
        size=84
    for i in range(3):
        rx=(23+8*i)*(1+.4*energy)
        cx=x+11+7*i
        cy= y+18-4*i
        a=125+150*t+38*i
        arc(draw,(cx-rx,cy-9-i*3,cx+rx,cy+9+i*3),a,a+155,tint,160-i*28,1.2+i*.5)
        for k in range(4):
            xx=cx-rx+10*k
            yy=cy-8*sin(k+10*t+i)+3*i
            star(draw,xx,yy,1.2+1.0*energy,light,155)
    if resource==79:
        for i in range(4):
            cx=52+27*sin(t*5+i*.93)
            cy=63+i*9-17*t
            arc(draw,(cx-37,cy-15,cx+37,cy+15),172,358,tint,121+19*i,3+i)
    bloom(scene,layer)
    place(scene,own,x,y,size,.99,7*sin(t*6))


def ingot(scene, t, own, colors, energy, maximum):
    tint,light=colors
    layer=panel()
    draw=ImageDraw.Draw(layer)
    if maximum<220:
        for i in range(3):
            arc(draw,(11+i*6,-34+i*10,87-i*6,49+i*6),0,178,light,118,5-i)
        bloom(scene,layer)
        place(scene,own,50,-6,71,.38,0)
        return
    center= 48+(t-.47)*10
    for i in range(6):
        r=10+6*i+13*t
        alpha=(140-i*13)*energy+38
        arc(draw,(50-r,center-r*.73,50+r,center+r*.73),35+120*t,335+120*t,tint,alpha,2.5)
    for i in range(12):
        p=(t+i*.081)%1
        x=50+(i%4-1.5)*(p*23+13)
        y=center-48*p
        star(draw,x,y,.8+1.7*(1-p),light,200*(1-p)*energy)
    bloom(scene,layer)
    place(scene,own,50,center,50+30*sin((.23+.65*t)*pi),.98,9*sin(9*t))


def opaque_festive(scene, resource,t,own,colors,energy):
    tint,light=colors
    layer=panel()
    draw=ImageDraw.Draw(layer)
    if resource==30:
        total=1+round(6*t)
        for i in range(total):
            p=clamp((t-i*.12)*2.7)
            angle=i*2.39996
            x=50+(34-10*t)*cos(angle) if i else 50
            y=(58+(32-11*t)*sin(angle))+(1-p)*30 if i else 53+32*(1-p)
            place(scene,own,x,y,25+18*(1-i/8),p,22*sin(i+p*7))
    elif resource==48:
        x=66-35*t+4*cos(t*11)
        y=56-10*sin(t*10)
        for i in range(3):
            r=12+10*i+18*energy
            arc(draw,(x-r,y-r*.52,x+r,y+r*.52),26+260*t,256+260*t,light,129-i*29,1.7)
        place(scene,own,x,y,62+16*sin(t*pi),1,-13*cos(7*t))
    else:
        x,y=50+6*sin(9*t),60-13*t
        place(scene,own,x,y,54+16*sin(pi*t),.96,13*sin(6*t))
        for i in range(24):
            p=(t+i*.043)%1
            phi=i*2.39996
            radius=8+43*p
            xx,yy=x+radius*cos(phi),y+radius*sin(phi)-21*p
            c=(light,tint,(247,148,177),(161,237,150))[i%4]
            line(draw,[(xx,yy),(xx+2*cos(phi+p*3),yy-4*sin(phi+p)),(xx-1,yy-6)],c,255*(1-p),1.4)
            if i%5==0:
                star(draw,xx,yy,2.1,c,240*(1-p))
    for i in range(7):
        x=(i*16+t*12)%94+3
        y=(i*31-t*24)%95+2
        star(draw,x,y,1.3+1.6*energy,light,85+67*sin(t*pi))
    bloom(scene,layer)


def render_frame(resource, index, count, own, slot, old):
    w,h=old.size
    observed=old.getchannel('A')
    low, maximum=observed.getextrema()
    source_pixels=sum(observed.histogram()[32:])
    if not source_pixels:
        raise ValueError('Entrance record has no visible native phase')
    _,_,light1,light2=SKINS[resource]
    colors=(light1,light2)
    t=index/max(1,count-1)
    energy=sin(pi*(.13+.84*t))
    scene=panel()
    if low==255:
        background(scene,resource,t,energy)
    if resource==7:
        streamers(scene,t,own,colors,energy)
    elif resource in (11,12):
        falling_motif(scene,w,h,t,own,source_pixels,resource==12)
    elif resource==14:
        storm(scene,t,own,colors,energy)
    elif resource==18:
        fireworks(scene,t,own,colors)
    elif resource in (24,79,81):
        box=observed.point(lambda a:255 if a>=32 else 0).getbbox()
        procession(scene,resource,t,own,colors,energy,box[2]-box[0],w)
    elif resource==28:
        ingot(scene,t,own,colors,energy,maximum)
    else:
        opaque_festive(scene,resource,t,own,colors,energy)
    frame=scene.convert('RGBa').resize((w,h),Image.Resampling.LANCZOS).convert('RGBA')
    if low==0:
        a=frame.getchannel('A')
        available=a.getextrema()[1]
        if available:
            a=a.point(lambda v:round(v*maximum/available))
            frame.putalpha(a)
    alpha=frame.getchannel('A')
    if (alpha.getextrema()!=(low,maximum) or
        sum(alpha.histogram()[32:]) < 9 or (low==0 and alpha.histogram()[0] < 6)):
        raise ValueError(f'Entrance {resource} has changed full/translucent mode or lacks art in frame {slot["index"]}')
    return frame


def export_bank(resource, raw, art, check):
    item,count,*_=SKINS[resource]
    before,_=CODEC['inspect_native'](raw,metadata_only=True)
    expected=[99,99] if resource==7 else [100,100]
    if (before['version'],before['frameCount'],before['directions'],before['declaredCanvas'],before['trailingByteLength'])!=(65536,count,1,expected,0):
        raise ValueError('Fixed entrance timing or canvas changed')
    if any(s['empty'] or s['pixelMode']!=3 for s in before['frames']):
        raise ValueError('Entrance frame mode differs from the pinned original')
    old=[CODEC['decode_native_frame'](raw,s)for s in before['frames']]
    first={}
    aliases=[first.setdefault((f.size,f.tobytes()),i)for i,f in enumerate(old)]
    rendered={}
    own=paint_source(art)
    for i,slot in enumerate(before['frames']):
        first=aliases[i]
        rendered[i]=render_frame(resource,i,count,own,slot,old[i]) if i==first else rendered[first]
    new,after,frames=CODEC['replace_frames'](raw,rendered)
    if IO['framing'](new,after['frames'])!=IO['framing'](raw,before['frames']):
        raise ValueError('Non-pixel entrance frame data changed')
    folder=HERE/str(resource)
    seen={}
    previews=[]
    full=[]
    for i,(slot,picture) in enumerate(frames):
        if seen.setdefault((picture.size,picture.tobytes()),i)!=aliases[i]:
            raise ValueError(f'Repeated entrance frame changed: {resource}/{i}')
        src_alpha=old[i].getchannel('A')
        a=picture.getchannel('A')
        if a.getextrema()!=src_alpha.getextrema():
            raise ValueError(f'Native alpha envelope changed: {resource}/{i}')
        previews.append({'index':i,**IO['png_write'](folder/'frames'/f'{i:02}.png',picture,check),
                         'repeatOf':aliases[i],'sourceAlpha32':sum(src_alpha.histogram()[32:]),
                         'authoredAlpha32':sum(a.histogram()[32:])})
        canvas=Image.new('RGBA',(100,100))
        canvas.alpha_composite(picture,tuple(slot['frameOffset']))
        full.append(canvas)
    contact=Image.new('RGBA',(6*108,((count+5)//6)*122),'#314739')
    labels=ImageDraw.Draw(contact)
    for i,im in enumerate(full):
        x,y=i%6*108,i//6*122
        contact.alpha_composite(im,(x+3,y+17))
        labels.text((x+5,y+4),f'{resource} / {i:02}',fill='#fff0ce')
    p=IO['png_write'](folder/'motion-preview.png',contact,check)
    flip=BytesIO()
    full[0].save(flip,format='PNG',save_all=True,append_images=full[1:],duration=100,loop=0,disposal=1,blend=0)
    playback=IO['write'](folder/'motion.apng',flip.getvalue(),check)
    native=f'object/enter/enter{resource}_stand.img'
    pin={'nativePath':native,'sourceSha256':IO['digest'](raw),'sourcePacked':False,'sourceLoose':True}
    out=IO['write'](folder/Path(native).name,new,check)
    return ({**pin,**out,'frames':previews,'preview':p,'playback':playback},
            {**pin,'metadata':before})


def base_paths(check):
    path=HERE/'overlay/base-art-selection.json'
    if BASELINE.is_file():
        record=IO['record'](BASELINE)
        if record['sha256']!=BASELINE_SHA:
            raise ValueError('The source installation proof differs')
        selected={row['nativePath'].casefold():row['installedSha256'] for row in IO['read'](BASELINE)['resources']
                  if row['nativePath'].casefold().startswith(('object/enter/','res/uires/icon/enter/'))}
        proof={'readback':record,'originalEntranceAndIconPaths':selected}
        return selected, IO['json_write'](path,proof,check)
    proof=IO['read'](path)
    if proof['readback']['sha256']!=BASELINE_SHA:
        raise ValueError('Installation selection does not refer to the pinned proof')
    return proof['originalEntranceAndIconPaths'],IO['record'](path)


def build(check):
    installed, baseline=base_paths(check)
    catalog=IO['read'](STARTER['CATALOG'])
    registered={row['item_id']:row for row in catalog['items']}
    icons={row['resourceNumber']:row for row in IO['read'](FEATURED['INVENTORY'])['items'] if row['category']=='enter'}
    originals, resources, source, proof={},[],[],[]
    with ZipFile(STARTER['ARCHIVE']) as archive:
        prefix=STARTER['PREFIX']
        member_bytes=archive.read(catalog['sourceMember'])
        if (IO['digest'](member_bytes)!=catalog['sourceMemberSha256']
            or IO['digest'](archive.read(prefix+'Client.exe'))!=FEATURED['SOURCE_EXE']):
            raise ValueError('Fixed entrance inventory archive differs')
        packed=FEATURED['package_names'](archive.read(prefix+'data/object.idx'),archive.getinfo(prefix+'data/object.pkg').file_size)
        commodity=archive.read(SHOP['SHOP'])
        offers,_=SHOP['shop_routes'](commodity)
        registries={filename:archive.read(prefix+filename)for filename in FEATURED['REGISTRIES']}
        for rid,(item,*_) in SKINS.items():
            native=f'object/enter/enter{rid}_stand.img'
            icon=f'res/uiRes/icon/enter/enter{rid}.img'
            row=icons[rid]
            if (native in installed or native in packed or item not in offers or row['sha256']!=installed.get(icon.casefold())
                or (row['nativePath'], row['itemId'])!=(icon,item)
                or (registered[item]['category'],registered[item]['resource_id'])!=('enter',rid)
                or not {native,icon} <= set(registered[item]['installed_files'])):
                raise ValueError(f'Fixed entrance scope overlap or provenance issue: {native}')
            binds={name: FEATURED['check_registration'](data,item,rid)for name,data in registries.items()}
            raw=archive.read(prefix+native)
            artwork={name: row['frames'][0]['derivedFrom'][name]for name in SHAPES}
            output,contract=export_bank(rid,raw,artwork,check)
            originals[native]=raw
            resources.append(output)
            source.append(contract)
            proof.append({'itemId':item,'resourceId':rid,'nativePath':native,'originalArt':artwork,
                          'shopOffers':offers[item],'definitionHashes':binds,'approvedIcon':row['sha256']})
    location=HERE/'overlay'
    src=IO['json_write'](location/'source-contract.json',{'schemaVersion':1,
        'sourceArchiveSha256':catalog['sourceArchiveSha256'],'items':source},check)
    arts=IO['json_write'](location/'art-evidence.json',{'shopMember':SHOP['SHOP'],'shopSha256':IO['digest'](commodity),
        'baseReadback':baseline,'items':proof},check)
    manifest=location/'manifest.json'
    rec=IO['json_write'](manifest,{'schemaVersion':1,'purpose':__doc__,'sourceContract':src,'artEvidence':arts,
        'items':resources},check)
    WORLD['exercise'](manifest,rec,originals,resources,check)
    print(f'{len(resources)} entrances with {sum(len(item["frames"])for item in resources)} native slots')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    args=parser.parse_args()
    build(args.check)
