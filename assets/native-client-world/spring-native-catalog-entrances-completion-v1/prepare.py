"""Restore the remaining shop entry effects to their original native frame windows."""

import argparse
from io import BytesIO
from math import cos, hypot, pi, sin, sqrt
from pathlib import Path
import random
import runpy
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageDraw, ImageFilter


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
FIRST=runpy.run_path(str(HERE.parent/'spring-native-catalog-entrances-next-v1/prepare.py'))
IO,CODEC,STARTER,FEATURED,SHOP,WORLD=(FIRST[k]for k in ('IO','CODEC','STARTER','FEATURED','SHOP','WORLD'))
arc,line,star,place,bloom,panel,colorspace,cut=(FIRST[k]for k in ('arc','line','star','place','bloom','panel','time_lights','painted_cut'))
PRIOR_MANIFEST=HERE.parent/'spring-native-catalog-entrances-next-v1/overlay/manifest.json'
SOURCE_PALETTE={
    'jade': ((18,54,52),(82,206,162),(245,213,145)),
    'red': ((90,21,34),(232,81,102),(255,203,145)),
    'night': ((20,26,68),(114,149,244),(205,234,253)),
    'violet': ((42,23,68),(158,104,226),(236,190,252)),
    'paper': ((89,47,38),(212,153,91),(255,223,161)),
    'gold': ((82,41,20),(242,154,67),(255,224,149)),
    'cyan': ((18,54,72),(74,190,225),(184,244,242)),
    'ash': ((32,42,54),(145,175,173),(224,234,222)),
    'rose': ((67,29,59),(237,111,163),(255,203,189)),
}
# The entries with genuinely articulated multi-person or dancing body motion
# stay open until original timed full-body poses are available.
HELD={6:'Cheering trio needs independent hand and foot poses.',38:'Dance needs original linked body poses.'}
# Family-specific motion is further parameterized by the identity register and
# the observed frame window, with none of the fixed RGB or matte reused.
ART={
  1:('spot','jade'),2:('spot','gold'),3:('wedding','red'),4:('drum','paper'),8:('badge','jade'),
  10:('confetti','gold'),17:('soccer','jade'),19:('strike','gold'),20:('festival','jade'),
  22:('flight','violet'),25:('planet','cyan'),26:('descent','jade'),27:('cavalcade','gold'),
  29:('spot','red'),33:('meteor','night'),37:('web','ash'),39:('heartfall','rose'),
  40:('embrace','rose'),42:('flag','red'),43:('guard','jade'),44:('flash','gold'),47:('ready','red'),
  49:('countdown','night'),52:('plate','jade'),53:('stamp','red'),54:('spirit','red'),
  55:('dribble','jade'),56:('shoot','violet'),57:('spirit','violet'),58:('scroll','paper'),
  59:('spirit','violet'),63:('gateway','gold'),64:('gateway','cyan'),65:('mechanical','gold'),
  66:('rank','paper'),67:('rank','ash'),68:('rank','gold'),69:('rank','jade'),70:('rank','violet'),
  71:('torch','red'),72:('cycle','gold'),74:('chime','rose'),75:('paperfall','jade'),
  76:('warning','red'),77:('gesture','gold'),78:('crown','gold'),83:('portrait','rose'),84:('portrait','jade'),
}


def tint_sheet(t, palette):
    base,hue,light=palette
    glow=0.88+.12*cos(t*pi)
    return colorspace(t,tuple(28*glow+c*.045 for c in hue),base)


def individual_shape(own):
    alpha=own.getchannel('A')
    w,h=own.size
    pixels=alpha.load()
    remaining={(x,y)for y in range(h)for x in range(w) if pixels[x,y]>=112}
    winner=[]
    while remaining:
        scan=[remaining.pop()]
        component=scan.copy()
        while scan:
            x,y=scan.pop()
            for nearby in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
                if nearby in remaining:
                    remaining.remove(nearby)
                    scan.append(nearby)
                    component.append(nearby)
        if len(component)>len(winner):
            winner=component
    if not winner:
        raise ValueError('Cannot identify an isolated painted emblem')
    matte=Image.new('L',own.size)
    memory=matte.load()
    for x,y in winner:
        memory[x,y]=255
    matte=matte.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.0))
    copy=own.copy()
    copy.putalpha(ImageChops.multiply(alpha,matte))
    return cut(copy)


def twinkle(draw, t, color, seed, count=8):
    gen=random.Random(seed)
    for j in range(count):
        x=(gen.uniform(3,97)+4*sin(t*6+j))%99
        y=(gen.uniform(2,99)-33*t)%99
        alpha=93+111*max(0,sin((t+j*.19)*pi*2))
        star(draw,x,y,.7+(j%4)*.37,color,alpha)


def wheel(draw,x,y,t,radius,hue,light,count=10):
    for j in range(count):
        p=2*pi*j/count+t*.8
        x0,y0=x+radius*.38*cos(p),y+radius*.38*sin(p)
        x1,y1=x+radius*cos(p),y+radius*sin(p)
        line(draw,[(x0,y0),(x1,y1)],hue,157+((j*17)%75),1.2)
        if j%2==0: star(draw,x1,y1,1.65,light,239)


def orbit(draw,x,y,t,radius,hue,light,spread=.49):
    for j in range(3):
        rx=radius+j*5
        ry=rx*spread+j*2
        start=30+230*t+j*85
        arc(draw,(x-rx,y-ry,x+rx,y+ry),start,start+174,hue,95+28*j,1.04)
        phi=(start+134)/180*pi
        star(draw,x+cos(phi)*rx,y+sin(phi)*ry,1.8,light,220)


def architecture(scene,own,draw,t,kind,rid,hue,light):
    if kind=='spot':
        sweep=sin(9*t)*11
        for j in range(3):
            top=15+j*35+sweep*(j%2*2-1)
            x=45+(j-1)*12+sweep*.48
            pts=[(top,2),(x-13,81),(x+13,81)]
            draw.polygon([FEATURED['pt'](*v) for v in pts], fill=(*hue,84+j*20))
            line(draw,[(top,2),(x,80)],light,112,1.3)
            star(draw,x,79,2.2,light,227)
        place(scene,own,50,48,84+5*sin(pi*t),.99,2*sin(7*t))
        return
    if kind=='wedding':
        for j in range(5):
            cx=50+(j-2)*(13+8*t)
            arc(draw,(cx-20,10+j*1.8,cx+20,53+j*1.8),12,176,hue,130+j*9,1.4)
        place(scene,own,50,52-10*sin(t*pi),74+15*t,.99,3*sin(6*t))
        for j in range(7):
            FEATURED['heart'](draw,15+j*11,88-69*((t+j*.14)%1),1.2+j%3,light,158)
        return
    if kind=='guard':
        a,b=cut(own,(0,0,.5,1)),cut(own,(.5,0,1,1))
        swing=3*sin(t*10)
        place(scene,a,21+16*t,51+swing,68,.98,8-9*t)
        place(scene,b,79-16*t,51-swing,68,.98,-8+9*t)
        line(draw,[(49,18+39*t),(49,73-15*t)],hue,154,2.3)
        star(draw,49,46,2+4*sin(t*pi),light,230)
        return
    if kind=='gateway':
        orbit(draw,50,57,t,17+22*t,hue,light, .94 if rid==64 else .61)
        place(scene,own,50,60-6*t,74+14*sin(t*pi),1,0)
        return
    place(scene,own,50,52-4*cos(7*t),83,.99,2*sin(7*t))
    for i in range(5):
        x=26+12*i
        star(draw,x,35+5*sin(8*t+i),1.9,light,90+140*sin((t+.02*i)*pi))
    line(draw,[(11,83),(36,77),(62,78),(88,70)],hue,176,2.6)


def event_motion(scene,own,draw,t,kind,rid,hue,light):
    if kind=='drum':
        x,y=50,54+4*sin(t*9)
        place(scene,own,x,y,79+8*sin(t*pi),1,13*sin(t*13))
        for j in range(3):
            a=99+90*t+50*j; radius=24+32*((t+.33*j)%1)
            arc(draw,(50-radius,y-radius*.51,50+radius,y+radius*.51),a,a+166,hue,113,2.2)
        return
    if kind=='confetti':
        place(scene,own,36,61,74,.99,10*sin(t*7))
        for j in range(9):
            progress=(1.13*t+.12*j)%1
            x=58+progress*(39+j%2*11)
            y=31+12*sin(j)+37*progress
            star(draw,x,y,1.7+j%3,hue if j%2 else light,225-104*progress)
        return
    if kind=='ready':
        place(scene,own,50,54,57+17*sin(t*pi),1,-16+38*t)
        p=(t*2)%1
        line(draw,[(12,82),(20+68*p,82)],light,193,2.3)
        return
    if kind=='countdown':
        stage=min(3,int(t*3)+1)
        place(scene,own,50,54,75+3*sin(t*20),1,3*cos(t*8))
        for j in range(stage):
            y=34+j*17
            arc(draw,(43,y-5,57,y+5),1,359,light,241,1.6)
        return
    if kind=='flash':
        place(scene,own,50,53,52+42*sin(t*pi),.95,14*sin(t*9))
        wheel(draw,50,52,t,16+35*t,hue,light,18)
        return
    if kind=='warning':
        place(scene,own,49,52,74+4*sin(11*t),.95,22*sin(t*11))
        for j,x in enumerate((39,61)):
            arc(draw,(x-30,29,x+29,70),62+100*j,143+100*j,light,165,1.3)
        return
    if kind=='gesture':
        gesture=min(2,int(t*3))
        glyph=cut(own,(gesture/3,0,(gesture+1)/3,1))
        place(scene,glyph,50,50,58,.99,7*cos(9*t))
        wheel(draw,50,51,t,23+11*sin(t*pi),hue,light,8)
        return
    place(scene,own,50,51,68+15*sin(pi*t),1,6*sin(9*t))
    if kind=='crown':
        wheel(draw,50,47,t,34+19*sin(t*pi),hue,light,18)
    else:
        orbit(draw,50,55,t,29+10*sin(t*pi),hue,light)


def travel(scene,own,draw,t,kind,rid,hue,light,motif):
    x,y,size,angle=50,52,65,0
    if kind=='flight':
        x,y,size=85-63*t,65-33*t+8*sin(t*pi),69
        m=sin(t*5)*8
        arc(draw,(x-12,y-17,x+40,y+28),170+m,343+m,hue,155,1.5)
        for j in range(4):
            xx=5+j*28+t*8
            yy=73+6*(j%2)
            line(draw,[(xx-12,yy+4),(xx,yy-4),(xx+12,yy+4)],hue,89,1.6)
            line(draw,[(xx-8,yy+7),(xx+8,yy+7)],hue,73,1.4)
            star(draw,xx+4,yy+9,1.15,light,102)
    elif kind=='descent':
        y,size=21+30*sin(t*pi),76
        draw.polygon([FEATURED['pt'](*q)for q in ((38,y+9),(19,93),(81,93),(62,y+9))],
                     fill=(*hue,53+round(66*sin(t*pi))))
        arc(draw,(22,76,78,90),0,355,light,183,1.5)
    elif kind=='cavalcade':
        x,y,size=-12+112*t,64+3*sin(t*26),91
        for j in range(6):
            xx=x-61+8*j
            arc(draw,(xx-8,66+4*j,xx+17,75+4*j),188,352,hue,104,1.1)
    elif kind=='planet':
        x,y,size=77-36*t,34+26*t,43+41*t
        orbit(draw,x,y,t,18+33*t,hue,light)
        for j in range(9):
            a=j*2.399963+t
            r=22+46*t
            star(draw,x+r*cos(a),y+r*sin(a),1.2,light,144)
    elif kind=='meteor' or kind=='strike':
        x,y,size=83-65*t,17+62*t,42+29*t
        line(draw,[(x,y),(x+29,y-32),(x+45,y-41)],hue,178,3.8)
        line(draw,[(x,y),(x+20,y-22)],light,227,1.5)
        angle=7*sin(9*t)
    elif kind=='soccer':
        for j in range(3):
            a=2*pi*j/3+t*7
            place(scene,motif,50+28*cos(a),54+23*sin(a),29+pulse(t+j*.12)*5,1,55*t+j*17)
        return
    elif kind=='dribble' or kind=='shoot':
        place(scene,own,38+14*t,62-7*sin(11*t),77,1,6*sin(10*t))
        x,y=62+18*t,23+61*abs(sin(t*11)) if kind=='dribble' else 24-19*sin(t*pi)+28*t
        line(draw,[(x-16,y+8),(x-7,y+5),(x,y)],hue,168,1.3)
        star(draw,x,y,2.3,light,201)
        return
    elif kind=='cycle':
        x,y,size=83-68*t,62+2*sin(t*21),87
        for j in range(4):
            xx=x+20+j*9
            line(draw,[(xx,72+j*3),(xx+18,71+j*3)],hue,108+j*16,1.2)
    elif kind=='torch':
        x,y,size=19+68*t,58+7*sin(t*19),74
        for i in range(7):
            p=(t+i*.17)%1
            star(draw,x-5-45*p,y-12-23*p,1.7,light,180*(1-p))
    place(scene,own,x,y,size,.99,angle)


def love_and_signs(scene,own,draw,t,kind,rid,hue,light,area,motif):
    if kind=='heartfall' or kind=='paperfall':
        count=6+(area>340)*3
        size=max(5,min(22,sqrt(area/count)*1.48))
        for j in range(count):
            p=(t+j*.143)%1
            x=8+(j*21)%84+3*sin(p*9+j)
            place(scene,motif,x,7+85*p,size*(.82+.29*(j%2)),.91,45*sin(4*p+j))
        return
    if kind=='web':
        nodes= min(10,3+round(t*7))
        for j in range(nodes):
            p=j*2*pi/10
            line(draw,[(50,53),(50+44*cos(p),53+43*sin(p))],hue,168,.7)
        for j in range(3):
            r=15+12*j
            arc(draw,(50-r,53-r,50+r,53+r),-25,-25+nodes*36,light,107, .75)
        place(scene,own,50,52,59+28*t,.96,19*sin(t*3))
        return
    if kind=='flag':
        place(scene,own,50+7*sin(t*8),52,77+9*sin(14*t),.98,17*sin(t*10))
        line(draw,[(37,76),(29,93),(17,97)],hue,120,1.8)
        return
    if kind=='chime':
        place(scene,own,51,50+6*sin(8*t),69,.98,13*sin(12*t))
        x=30+7*sin(9*t)
        arc(draw,(x-22,21,x+20,67),42+110*t,144+110*t,light,195,1.6)
        return
    if kind=='embrace':
        place(scene,own,50,56-8*t,74+15*t,.98,3*sin(t*6))
        for j in range(7):
            FEATURED['heart'](draw,(17+j*11+3*sin(j+t*3)),70-52*((t+j*.14)%1),1.6+(j%3),hue,163)
        return
    if kind=='stamp' or kind=='portrait':
        y=64-20*sin(t*pi)
        place(scene,own,50,y,50+34*sin(pi*(.17+t*.83)),.97,-17+31*t)
        orbit(draw,50,y,t,25+15*t,hue,light,.86)
        return
    raise ValueError('Missing own entrance motion family')


def award(scene,own,draw,t,kind,hue,light):
    y=52+6*cos(8*t)
    scale=52+30*sin(pi*(.21+t*.68))
    if kind=='spirit':
        for j in range(5):
            p=(t+j*.2)%1
            x=23+14*j+5*sin(p*8+j)
            arc(draw,(x-11,y-30*p,x+16,y-20*p+21),106+51*t,268+51*t,hue,137*(1-p),2.8)
        scale+=5*sin(t*13)
    elif kind=='scroll':
        for j in range(3):
            yy=45+11*j
            line(draw,[(9+11*t,yy),(83-8*t,yy)],hue,93+32*j,1.1)
    elif kind=='mechanical':
        wheel(draw,50,54,t,29+16*t,hue,light,16)
        orbit(draw,50,54,t,24+10*t,hue,light,.92)
    else:
        orbit(draw,50,y,t,27+10*t,hue,light,.62)
    place(scene,own,50,y,scale,1,9*sin(t*7))


def pulse(t):
    return sin(pi*(t%1))


def raster(resource,i,count,own,old,motif):
    kind,palette_key=ART[resource]
    palette=SOURCE_PALETTE[palette_key]
    _,hue,light=palette
    t=i/max(1,count-1)
    src_alpha=old.getchannel('A')
    low,high=src_alpha.getextrema()
    area=sum(src_alpha.histogram()[32:])
    backing=low==255 or area>9170
    stage=tint_sheet(t,palette) if backing else panel()
    overlay=panel()
    d=ImageDraw.Draw(overlay)
    if kind in ('spot','wedding','guard','gateway','festival'):
        architecture(stage,own,d,t,kind,resource,hue,light)
    elif kind in ('drum','confetti','ready','countdown','flash','warning','gesture','badge','crown','plate'):
        event_motion(stage,own,d,t,kind,resource,hue,light)
    elif kind in ('flight','descent','cavalcade','planet','meteor','strike','soccer','dribble','shoot','cycle','torch'):
        travel(stage,own,d,t,kind,resource,hue,light,motif)
    elif kind in ('heartfall','paperfall','web','flag','chime','embrace','stamp','portrait'):
        love_and_signs(stage,own,d,t,kind,resource,hue,light,area,motif)
    else:
        award(stage,own,d,t,kind,hue,light)
    twinkle(d,t,light,resource,2 if area<250 else 9)
    bloom(stage,overlay)
    output=stage.convert('RGBa').resize(old.size,Image.Resampling.LANCZOS).convert('RGBA')
    if low==0:
        alpha=output.getchannel('A')
        if backing:
            # The source treats this phase as an almost full viewport, with
            # a thin transparent perimeter rather than a detached motif.
            edge=Image.new('L',output.size)
            ImageDraw.Draw(edge).rounded_rectangle((0,0,output.width-1,output.height-1),radius=4,fill=255)
            alpha=ImageChops.multiply(alpha,edge)
        peak=alpha.getextrema()[1]
        if peak==0:
            raise ValueError('Authored entrance has an empty active frame')
        output.putalpha(alpha.point(lambda a:round(a*high/peak)))
    return output


def export_bank(rid,raw,art,check):
    old,_=CODEC['inspect_native'](raw,metadata_only=True)
    if old['directions']!=1 or old['trailingByteLength'] or old['version'] not in (65536,65537):
        raise ValueError('Unsupported native entrance framing')
    source=old['frames']
    active=[f for f in source if not f['empty']]
    by_index={f['index']:CODEC['decode_native_frame'](raw,f)for f in active}
    if not active or any(f['pixelMode'] not in (3,8)for f in active):
        raise ValueError('Unsupported entrance pixel format')
    source_aliases={}
    art_image=FIRST['paint_source'](art)
    motif=individual_shape(art_image) if ART[rid][0] in ('soccer','paperfall','heartfall') else None
    original={}
    rasterized={}
    for f in active:
        i=f['index']
        im=by_index[i]
        first=source_aliases.setdefault((im.size,im.tobytes()),i)
        original[i]=first
        rasterized[i]=raster(rid,i,len(source),art_image,im,motif) if first==i else rasterized[first]
    data,after,decoded=CODEC['replace_frames'](raw,rasterized)
    if IO['framing'](raw,active)!=IO['framing'](data,[f for f in after['frames'] if not f['empty']]):
        raise ValueError('Entrance nonpixel bytes changed')
    path=HERE/str(rid)
    aliased={}
    readback={f['index']:im for f,im in decoded}
    frames,playback=[],[]
    for f in source:
        i=f['index']
        composition=Image.new('RGBA',(120,120))
        if not f['empty']:
            im=readback[i]
            if aliased.setdefault((im.size,im.tobytes()),i)!=original[i]:
                raise ValueError(f'Entrance {rid} lost its alias relation at {i}')
            a=im.getchannel('A'); b=by_index[i].getchannel('A')
            if a.getextrema()!=b.getextrema():
                raise ValueError(f'Entrance {rid} alpha maximum or opacity changed at {i}')
            composition.alpha_composite(im,tuple(f['frameOffset']))
            frames.append({'index':i,**IO['png_write'](path/'frames'/f'{i:02}.png',im,check),
                           'repeatOf':original[i],'stockAlpha32':sum(b.histogram()[32:]),
                           'artAlpha32':sum(a.histogram()[32:])})
        else:
            frames.append({'index':i,'empty':True})
        playback.append(composition)
    contact=Image.new('RGBA',(6*125,((len(source)+5)//6)*139),'#2e4438')
    label=ImageDraw.Draw(contact)
    for i,img in enumerate(playback):
        px,py=(i%6)*125,(i//6)*139
        contact.alpha_composite(img,(px+3,py+15))
        label.text((px+4,py+3),f'{rid} / {i:02}',fill='#ffeecc')
    png=IO['png_write'](path/'native-contact.png',contact,check)
    animation=BytesIO()
    playback[0].save(animation,format='PNG',save_all=True,append_images=playback[1:],duration=100,loop=0,disposal=1,blend=0)
    motion=IO['write'](path/'motion.apng',animation.getvalue(),check)
    native=f'object/enter/enter{rid}_stand.img'
    endpoint={'nativePath':native,'sourceSha256':IO['digest'](raw),'sourcePacked':False,'sourceLoose':True}
    binary=IO['write'](path/Path(native).name,data,check)
    return {**endpoint,**binary,'frames':frames,'contact':png,'playback':motion},{**endpoint,'metadata':old}


def build(check):
    base,base_record=FIRST['base_paths'](True)
    previous=IO['read'](PRIOR_MANIFEST)['items']
    occupied={path for path in base if path.startswith('object/enter/')}
    occupied.update(row['nativePath'] for row in previous)
    inventory={row['resourceNumber']:row for row in IO['read'](FEATURED['INVENTORY'])['items']if row['category']=='enter'}
    catalog=IO['read'](STARTER['CATALOG'])
    expected={row['resource_id']:row for row in catalog['items'] if row['category']=='enter'
              and f'object/enter/enter{row["resource_id"]}_stand.img' not in occupied}
    if expected.keys()!=ART.keys() | HELD.keys():
        raise ValueError('Scope overlaps with an already accepted entrance or omits a measurement')
    origins,assets,contracts,artifacts,rejected={},[],[],[],[]
    with ZipFile(STARTER['ARCHIVE']) as archive:
        prefix=STARTER['PREFIX']
        packed=FEATURED['package_names'](archive.read(prefix+'data/object.idx'),archive.getinfo(prefix+'data/object.pkg').file_size)
        if (IO['digest'](archive.read(catalog['sourceMember']))!=catalog['sourceMemberSha256']
            or IO['digest'](archive.read(prefix+'Client.exe'))!=FEATURED['SOURCE_EXE']):
            raise ValueError('Fixed entrance source archive changed')
        shop=archive.read(SHOP['SHOP'])
        offers,_=SHOP['shop_routes'](shop)
        regs={member:archive.read(prefix+member) for member in FEATURED['REGISTRIES']}
        for rid,(kind,palette) in ART.items():
            row=inventory[rid]
            native=f'object/enter/enter{rid}_stand.img'
            icon=f'res/uiRes/icon/enter/enter{rid}.img'
            item=expected[rid]['item_id']
            if (row['itemId'],row['nativePath'],row['sha256'])!=(item,icon,base[icon.casefold()]) or native in packed or item not in offers:
                raise ValueError(f'Unexpected original inventory art route {native}')
            bind={member:FEATURED['check_registration'](data,item,rid)for member,data in regs.items()}
            refs={key:row['frames'][0]['derivedFrom'][key]for key in FIRST['SHAPES']}
            stock=archive.read(prefix+native)
            try:
                out,source=export_bank(rid,stock,refs,check)
            except ValueError as error:
                rejected.append({'resourceId':rid,'itemId':item,'reason':str(error)})
                continue
            origins[native]=stock
            assets.append(out)
            contracts.append(source)
            artifacts.append({'resourceId':rid,'itemId':item,'name':row['sourceName'],'nativePath':native,
                              'shopOffers':offers[item],'bindingHashes':bind,'art':refs,'motionFamily':kind,'palette':palette})
    overlay=HERE/'overlay'
    evidence=IO['json_write'](overlay/'art-evidence.json',{'base':base_record,'earlierOriginal':IO['record'](PRIOR_MANIFEST),
        'shopSha256':IO['digest'](shop),'items':artifacts,'heldForNewBodyPoses':HELD,'otherBlocked':rejected},check)
    source=IO['json_write'](overlay/'source-contract.json',{'schemaVersion':1,'sourceArchiveSha256':catalog['sourceArchiveSha256'],
        'items':contracts},check)
    manifest=overlay/'manifest.json'
    rec=IO['json_write'](manifest,{'schemaVersion':1,'purpose':__doc__,'sourceContract':source,'renderEvidence':evidence,
        'items':assets},check)
    WORLD['exercise'](manifest,rec,origins,assets,check)
    print(f'{len(assets)} entrances, {sum(len(item["frames"])for item in assets)} positions, blocked {rejected}')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--check',action='store_true')
    args=cli.parse_args()
    build(args.check)
