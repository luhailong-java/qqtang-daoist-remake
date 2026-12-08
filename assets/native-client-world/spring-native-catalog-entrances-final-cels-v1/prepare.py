"""Bind original cheer and dance key poses to the two remaining entrance banks."""

import argparse
from io import BytesIO
from math import atan2, cos, degrees, hypot, pi, radians, sin
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageDraw, ImageFilter


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
SCENES=runpy.run_path(str(HERE.parent/'spring-native-catalog-entrances-completion-v1/prepare.py'))
FIRST=SCENES['FIRST']
IO,CODEC,STARTER,FEATURED,SHOP,WORLD=(SCENES[k] for k in ('IO','CODEC','STARTER','FEATURED','SHOP','WORLD'))
panel,star,line,arc,bloom=(SCENES[k] for k in ('panel','star','line','arc','bloom'))
pt=FEATURED['pt']
S=FEATURED['SUPER']
ENDPOINTS={6:(17,34,[96,96]),38:(1898,18,[100,100])}
TINTS={
    'blush': {'sleeve':(246,163,159),'shade':(155,65,89),'light':(254,205,172),'hem':(217,112,130),'shoe':(132,55,64)},
    'jade': {'sleeve':(217,233,194),'shade':(58,84,64),'light':(248,238,186),'hem':(99,142,87),'shoe':(69,107,65)},
    'indigo': {'sleeve':(145,176,234),'shade':(51,58,112),'light':(213,218,249),'hem':(93,116,181),'shoe':(52,67,123)},
}
# center x, pelvis height, body lean, far hand, near hand, rear foot, lead foot.
# Hand and foot positions are relative to the waist. Separate sequences for
# the turn, cross-step, broad side reach, knee lift and stage release.
DANCE=(
 (52,64,-12,(-24,-12),(16,-31),(-11,16),(15,18)),
 (52,63,-4,(-17,-25),(15,-32),(-12,17),(13,16)),
 (54,65,14,(-10,-27),(22,-11),(-14,16),(16,14)),
 (52,65,19,(-9,-24),(22,-25),(-15,18),(14,14)),
 (48,67,13,(-24,-26),(6,-37),(-13,16),(12,17)),
 (47,65,-6,(-10,-29),(12,-35),(-10,16),(11,16)),
 (46,66,-14,(-14,-18),(17,-30),(-12,17),(11,11)),
 (47,65,-6,(-23,-30),(22,-29),(-12,15),(15,18)),
 (51,64,11,(-24,-11),(14,-27),(-18,15),(10,17)),
 (55,63,13,(-15,-34),(22,-20),(-13,11),(13,18)),
 (57,61,9,(-12,-35),(17,-15),(-9,16),(18,13)),
 (56,59,-6,(-19,-23),(20,-27),(-12,15),(16,13)),
 (53,62,-15,(-25,-25),(7,-34),(-12,15),(11,17)),
 (51,66,-11,(-16,-23),(12,-36),(-10,17),(11,16)),
 (52,66,3,(-12,-20),(14,-35),(-16,9),(12,17)),
 (56,64,12,(-22,-19),(23,-31),(-14,16),(20,14)),
 (61,59,16,(-16,-12),(24,-21),(-13,13),(16,10)),
 (69,62,29,(-16,-10),(24,-20),(-14,14),(17,12)),
)
CHEER=(
 ((-10,-15),(10,-15),(-5,6),(5,6)),
 ((-11,-19),(11,-12),(-6,7),(4,6)),
 ((-12,-22),(12,-21),(-5,8),(6,7)),
 ((-9,-25),(8,-24),(-7,6),(5,7)),
 ((-12,-16),(12,-17),(-8,6),(7,7)),
 ((-10,-13),(9,-25),(-5,7),(6,6)),
 ((-12,-26),(11,-12),(-7,6),(7,7)),
 ((-12,-18),(11,-18),(-5,8),(5,6)),
)


def masked(original, poly):
    m=Image.new('L',original.size)
    ImageDraw.Draw(m).polygon(poly,fill=255)
    m=m.filter(ImageFilter.GaussianBlur(1.15))
    a=ImageChops.multiply(original.getchannel('A'),m)
    im=original.copy()
    im.putalpha(a)
    return im


def crop_with_pivot(full, pivot):
    rect=full.getchannel('A').point(lambda a:255 if a>=8 else 0).getbbox()
    if not rect:
        raise ValueError('Original costume cut has no painted pixels')
    return full.crop(rect),(pivot[0]-rect[0],pivot[1]-rect[1])


def matching_art(data, resource):
    for key in FIRST['SHAPES']:
        FEATURED['checked'](data[key])
    with Image.open(FEATURED['checked'](data['paintedCell'])) as src:
        original=src.convert('RGBA')
    if resource==6:
        if original.size!=(307,304):
            raise ValueError('The fixed original cheer painting changed')
        raw=(
            ([(27,137),(43,126),(47,113),(67,101),(95,109),(117,136),(119,156),
              (110,174),(99,193),(77,198),(60,179),(43,173),(32,155)],(81,194)),
            ([(104,157),(116,134),(153,115),(179,116),(204,136),(209,157),(207,182),
              (195,201),(170,215),(139,208),(117,191)],(158,205)),
            ([(189,144),(197,117),(215,104),(243,107),(259,127),(270,147),(271,166),
              (254,179),(234,194),(210,184),(201,170)],(230,184)),
        )
        return {'heads':[crop_with_pivot(masked(original,cut),pivot)for cut,pivot in raw]}
    if original.size!=(300,297):
        raise ValueError('The fixed original dance painting changed')
    cuts={
        'head': ([(75,38),(113,24),(186,25),(247,41),(257,110),(221,119),(203,110),
                  (193,129),(175,150),(146,151),(121,145),(91,124),(81,108)],(154,143)),
        'coat': ([(104,135),(137,139),(154,145),(171,137),(191,133),(199,147),(191,165),
                  (204,180),(215,191),(220,202),(214,213),(203,219),(187,215),(182,203),
                  (178,188),(168,181),(148,178),(133,179),(126,187),(118,191),(114,201),
                  (102,208),(93,204),(91,194),(96,182),(102,171)],(151,182)),
        'farHand': ([(42,109),(70,111),(94,124),(107,142),(96,159),(67,152),(49,139),(42,127)],(94,140)),
        'nearHand': ([(180,126),(197,120),(218,110),(227,113),(231,125),(218,144),
                      (205,149),(194,146),(184,137)],(192,136)),
        'shoe': ([(128,226),(145,228),(151,247),(151,261),(140,269),(131,259),(126,239)],(138,232)),
    }
    return {key:crop_with_pivot(masked(original,poly),pivot)for key,(poly,pivot) in cuts.items()}


def pose_piece(scene, art, anchor, scale, angle=0):
    im,pivot=art
    w,h=im.size
    rw,rh=max(1,round(w*S*scale)),max(1,round(h*S*scale))
    image=im.convert('RGBa').resize((rw,rh),Image.Resampling.LANCZOS).convert('RGBA')
    px,py=round(pivot[0]*S*scale),round(pivot[1]*S*scale)
    radius=max(rw,rh,abs(px),abs(py))*2
    padded=Image.new('RGBA',(2*radius+1,2*radius+1))
    padded.alpha_composite(image,(radius-px,radius-py))
    if angle:
        padded=padded.convert('RGBa').rotate(angle,resample=Image.Resampling.BICUBIC,
                    center=(radius,radius)).convert('RGBA')
    center=pt(*anchor)
    scene.alpha_composite(padded,(center[0]-radius,center[1]-radius))


def rgb_mix(a,b,p):
    return tuple(round((1-p)*x+p*y) for x,y in zip(a,b,strict=True))


def ellipse(draw,x,y,rx,ry,color):
    draw.ellipse((*pt(x-rx,y-ry),*pt(x+rx,y+ry)),fill=color)


def cloth(draw, bone_a, bone_b, radius_a, radius_b, color, shadow, highlight):
    x,y=bone_a
    xx,yy=bone_b
    size=max(.01,hypot(xx-x,yy-y))
    dx,dy=(yy-y)/size,(x-xx)/size
    fill=[
        (x+dx*radius_a,y+dy*radius_a),(xx+dx*radius_b,yy+dy*radius_b),
        (xx-dx*radius_b,yy-dy*radius_b),(x-dx*radius_a,y-dy*radius_a),
    ]
    draw.polygon([pt(*p)for p in fill],fill=color)
    ellipse(draw,x,y,radius_a,radius_a,color)
    ellipse(draw,xx,yy,radius_b,radius_b,color)
    line(draw,[fill[0],fill[1]],shadow,175,.54)
    line(draw,[(x-dx*radius_a*.49,y-dy*radius_a*.49),
               (xx-dx*radius_b*.43,yy-dy*radius_b*.43)],highlight,203,.9)


def torso(draw, root, scale, palette):
    x,y=root
    poly=[(x-6*scale,y-12*scale),(x+6*scale,y-12*scale),(x+6.5*scale,y-3*scale),
          (x+8*scale,y+3*scale),(x,y+5*scale),(x-8*scale,y+3*scale)]
    draw.polygon([pt(*v)for v in poly],fill=palette['hem'])
    ellipse(draw,x,y-6*scale,5.2*scale,7.2*scale,palette['sleeve'])
    line(draw,[(x-4*scale,y-9*scale),(x+5*scale,y-2*scale)],palette['light'],255,.63*scale)
    line(draw,[(x+4*scale,y-11*scale),(x-5*scale,y-1*scale)],palette['shade'],211,.63*scale)
    line(draw,[(x-6*scale,y-1*scale),(x+6*scale,y-1*scale)],(177,127,57),246,.9*scale)
    ellipse(draw,x+.2*scale,y-1*scale,1.55*scale,1.4*scale,(143,186,118))
    ellipse(draw,x-.24*scale,y-1.4*scale,.65*scale,.55*scale,(249,220,145))


def joint(x,y,relative,scale):
    return x+relative[0]*scale,y+relative[1]*scale


def limb_path(origin,destination,bend):
    x,y=origin
    ex,ey=destination
    dx,dy=ex-x,ey-y
    dist=max(.01,hypot(dx,dy))
    return x+.52*dx+bend*dy/dist,y+.52*dy-bend*dx/dist


def dance_actor(scene,art,spec):
    x,y,lean,far_hand,near_hand,rear_foot,lead_foot=spec
    d=ImageDraw.Draw(scene)
    scale=.98
    color=TINTS['jade']
    for side,foot in ((-1,rear_foot),(1,lead_foot)):
        hip=(x+side*5,y-1)
        stop=joint(x,y,foot,scale)
        knee=limb_path(hip,stop,side*4.9)
        shade=rgb_mix((249,234,200),(125,114,92),.29 if side<0 else .10)
        cloth(d,hip,knee,5.5,5.2,shade,(168,153,113),(255,241,218))
        cloth(d,knee,stop,4.8,3.0,shade,(158,143,106),(255,241,216))
        angle=degrees(atan2(stop[0]-knee[0],stop[1]-knee[1]))
        pose_piece(scene,art['shoe'],stop,.29,angle*.64)
    for side,rel in ((-1,far_hand),(1,near_hand)):
        at=(x+side*9,y-16-side*lean/19)
        stop=joint(x,y,rel,scale)
        elbow=limb_path(at,stop,side*4.8)
        cloth(d,at,elbow,5.2,4.7,color['sleeve'],color['shade'],color['light'])
        cloth(d,elbow,stop,4.6,2.7,color['sleeve'],color['shade'],color['light'])
        raw_angle=degrees(atan2(stop[1]-elbow[1],stop[0]-elbow[0]))
        pose_piece(scene,art['farHand' if side<0 else 'nearHand'],stop,.215,
                   (165-raw_angle) if side<0 else (-20-raw_angle))
    pose_piece(scene,art['coat'],(x,y),.31,-lean*.72)
    pose_piece(scene,art['head'],(x-lean*.16,y-19),.30,lean*.42)


def cheer_actor(scene,head,x,y,scale,index,palette):
    arms=CHEER[index%len(CHEER)]
    d=ImageDraw.Draw(scene)
    color=TINTS[palette]
    for side,stop in ((-1,arms[2]),(1,arms[3])):
        hip=(x+side*3.8*scale,y+1.6*scale)
        sole=joint(x,y,stop,scale)
        knee=limb_path(hip,sole,side*1.3*scale)
        cloth(d,hip,knee,3.2*scale,2.4*scale,color['hem'],color['shade'],color['light'])
        cloth(d,knee,sole,2.25*scale,1.5*scale,color['light'],color['shade'],color['light'])
        ellipse(d,sole[0]+side*.50*scale,sole[1]+.6*scale,2.4*scale,1.45*scale,color['shoe'])
    for side,stop in ((-1,arms[0]),(1,arms[1])):
        origin=(x+side*4.2*scale,y-8.7*scale)
        hand=joint(x,y,stop,scale)
        elbow=limb_path(origin,hand,-side*1.8*scale)
        cloth(d,origin,elbow,2.9*scale,2.55*scale,color['sleeve'],color['shade'],color['light'])
        cloth(d,elbow,hand,2.55*scale,1.55*scale,color['sleeve'],color['shade'],color['light'])
        ellipse(d,*hand,1.7*scale,1.5*scale,(240,171,121))
        for n in range(6):
            phi=n*pi/3+index*.285
            offset=2.0*scale
            xx,yy=hand[0]+offset*cos(phi),hand[1]+offset*sin(phi)
            ellipse(d,xx,yy,1.3*scale,1.35*scale,rgb_mix(color['sleeve'],color['light'],n/7))
        ellipse(d,*hand,1.2*scale,1.2*scale,color['light'])
    torso(d,(x,y),scale,color)
    neck=(x+.35*sin(index*.8)*scale,y-10.6*scale)
    pose_piece(scene,head,neck,.162*scale,8*sin(index*.9))


def phase_scene(resource,frame,art):
    if resource==38:
        t=frame/17
        scene=SCENES['tint_sheet'](t,SCENES['SOURCE_PALETTE']['jade'])
        geometry=panel();d=ImageDraw.Draw(geometry)
        for j in range(7):
            angle=j*pi/7+t*.8
            x0,y0=50+16*cos(angle),66+7*sin(angle)
            x1,y1=50+53*cos(angle),68+34*sin(angle)
            line(d,[(x0,y0),(x1,y1)],(237,171,85),114,1.15)
        arc(d,(11,64,94,87),172,355,(150,229,166),187,1.4)
        SCENES['twinkle'](d,t,(244,215,143),133,9)
        bloom(scene,geometry)
        if frame==17:
            # The original terminal position is an entrance flourish.
            SCENES['wheel'](d,53,50,t,41,(238,166,75),(255,236,146),14)
            for j in range(5):
                star(d,48+j*4,50+sin(j*.7)*8,2.0+j*.35,(255,231,154),239)
            bloom(scene,geometry)
        else:
            ellipse(ImageDraw.Draw(scene),DANCE[frame][0],84,14,4,(21,45,37,183))
            dance_actor(scene,art,DANCE[frame])
        return scene
    t=frame/33
    scene=SCENES['tint_sheet'](t,SCENES['SOURCE_PALETTE']['paper'])
    decoration=panel(); d=ImageDraw.Draw(decoration)
    for j in range(4):
        points=[(10+j*26+sin(k*.77+j+t*8)*8,13+4*k) for k in range(12)]
        line(d,points,((243,143,149),(254,204,114),(145,219,163),(161,193,246))[j],172,2.4)
    SCENES['twinkle'](d,t,(254,229,166),177,17)
    bloom(scene,decoration)
    beats=(0,1,2,3,6,4,5,4,6,7,2,3)
    for row in range(2):
        for j,color in enumerate(('blush','jade','indigo')):
            beat=beats[(frame+j*2+row*3)%len(beats)]
            bounce=(0,1,-3,-4,0,-2,-3,1)[beat]
            x=18+j*32+3*sin(frame*.75+j)
            y=51+29*row+bounce
            cheer_actor(scene,art['heads'][j],x,y,.66 if row==0 else .78,beat,color)
    return scene


def export(resource,raw,art,check):
    item,n,canvas=ENDPOINTS[resource]
    before,_=CODEC['inspect_native'](raw,metadata_only=True)
    slots=before['frames']
    if (before['version'],before['frameCount'],before['directions'],before['declaredCanvas'],before['trailingByteLength'])!=(65536,n,1,canvas,0):
        raise ValueError('Original cheer/dance timeline changed')
    if any(f['empty'] or f['pixelMode']!=3 for f in slots):
        raise ValueError('Original entrance slots differ')
    native=[CODEC['decode_native_frame'](raw,slot)for slot in slots]
    aliases={}
    order=[aliases.setdefault((im.size,im.tobytes()),i) for i,im in enumerate(native)]
    poses={}
    source_art=matching_art(art,resource)
    for i,first in enumerate(order):
        if i!=first: poses[i]=poses[first];continue
        cell=phase_scene(resource,i,source_art)
        rendered=cell.convert('RGBa').resize(native[i].size,Image.Resampling.LANCZOS).convert('RGBA')
        if resource==6:
            mask=Image.new('L',rendered.size)
            ImageDraw.Draw(mask).rounded_rectangle((0,0,mask.width-1,mask.height-1),radius=8,fill=255)
            # Recreate the original opacity counts with an independent
            # antialiased rim, using no source mask pixels.
            rim=((5,0),(0,5),(90,0),(95,5),(0,90),(5,95),(90,95))
            for at,opacity in zip(rim,(8,8,8,16,24,24,32),strict=True):
                mask.putpixel(at,opacity)
            rendered.putalpha(mask)
        else:
            # The dancer's viewport is a fully opaque native panel.
            rendered.putalpha(255)
        poses[i]=rendered
    output,after,decoded=CODEC['replace_frames'](raw,poses)
    if IO['framing'](raw,slots)!=IO['framing'](output,after['frames']):
        raise ValueError('Nonpixel native entrance timing bytes changed')
    actual={}
    thumbs,contact_rows=[],[]
    folder=HERE/str(resource)
    for i,(slot,im) in enumerate(decoded):
        if actual.setdefault((im.size,im.tobytes()),i)!=order[i]:
            raise ValueError(f'Original action repetition differs at phase {i}')
        alpha=im.getchannel('A')
        original_alpha=native[i].getchannel('A')
        if alpha.getextrema()!=original_alpha.getextrema() or sum(alpha.histogram()[32:])!=sum(original_alpha.histogram()[32:]):
            raise ValueError(f'Original stage opacity differs at phase {i}')
        thumbs.append({'index':i,**IO['png_write'](folder/'frames'/f'{i:02}.png',im,check),'repeatOf':order[i]})
        contact_rows.append(im)
    contact=Image.new('RGBA',(6*106,((len(slots)+5)//6)*114),'#304535')
    titles=ImageDraw.Draw(contact)
    for i,im in enumerate(contact_rows):
        x,y=i%6*106,i//6*114
        contact.alpha_composite(im,(x+3,y+12))
        titles.text((x+5,y+2),f'{resource}/{i:02}',fill='#fff1cb')
    review=IO['png_write'](folder/'native-contact.png',contact,check)
    buffer=BytesIO()
    contact_rows[0].save(buffer,format='PNG',save_all=True,append_images=contact_rows[1:],
                         duration=100,loop=0,disposal=1,blend=0)
    preview=IO['write'](folder/'motion.apng',buffer.getvalue(),check)
    native_path=f'object/enter/enter{resource}_stand.img'
    setup={'nativePath':native_path,'sourceSha256':IO['digest'](raw),'sourcePacked':False,'sourceLoose':True}
    binrec=IO['write'](folder/Path(native_path).name,output,check)
    return {**setup,**binrec,'frames':thumbs,'contact':review,'playback':preview}, {**setup,'metadata':before}


def build(check):
    known,readback=FIRST['base_paths'](True)
    catalog=IO['read'](STARTER['CATALOG'])
    icons={r['resourceNumber']:r for r in IO['read'](FEATURED['INVENTORY'])['items']if r['category']=='enter'}
    rows,contracts,art=[],[],[]
    sources={}
    with ZipFile(STARTER['ARCHIVE']) as archive:
        prefix=STARTER['PREFIX']
        if (IO['digest'](archive.read(prefix+'Client.exe'))!=FEATURED['SOURCE_EXE']
            or IO['digest'](archive.read(catalog['sourceMember']))!=catalog['sourceMemberSha256']):
            raise ValueError('Original contract archive changed')
        packed=FEATURED['package_names'](archive.read(prefix+'data/object.idx'),archive.getinfo(prefix+'data/object.pkg').file_size)
        offers,_=SHOP['shop_routes'](archive.read(SHOP['SHOP']))
        registers={member:archive.read(prefix+member)for member in FEATURED['REGISTRIES']}
        for rid,(item,*_) in ENDPOINTS.items():
            native=f'object/enter/enter{rid}_stand.img'
            icon=f'res/uiRes/icon/enter/enter{rid}.img'
            original=icons[rid]
            if (native in known or native in packed or item not in offers
                or (original['itemId'],original['nativePath'],original['sha256'])!=(item,icon,known[icon.casefold()])):
                raise ValueError('Entrance installation scope changed')
            source=archive.read(prefix+native)
            record={key:original['frames'][0]['derivedFrom'][key]for key in FIRST['SHAPES']}
            route={name:FEATURED['check_registration'](data,item,rid)for name,data in registers.items()}
            row,contract=export(rid,source,record,check)
            rows.append(row);contracts.append(contract);sources[native]=source
            art.append({'itemId':item,'resourceId':rid,'nativePath':native,'ownedArt':record,
                        'shopOffers':offers[item],'registryLines':route,'transform':'Independent planted feet, arms, elbows and hip trajectories. Original heads and costume cuts follow the pose.'})
    overlay=HERE/'overlay'
    src=IO['json_write'](overlay/'source-contract.json',{'schemaVersion':1,'sourceArchiveSha256':catalog['sourceArchiveSha256'],
        'items':contracts},check)
    evidence=IO['json_write'](overlay/'art-evidence.json',{'validatedIconBase':readback,'items':art},check)
    manifest=overlay/'manifest.json'
    receipt=IO['json_write'](manifest,{'schemaVersion':1,'purpose':__doc__,'sourceContract':src,'artEvidence':evidence,'items':rows},check)
    WORLD['exercise'](manifest,receipt,sources,rows,check)
    print(f'{len(rows)} entries, {sum(len(i["frames"])for i in rows)} body-pose positions')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    options=parser.parse_args()
    build(options.check)
