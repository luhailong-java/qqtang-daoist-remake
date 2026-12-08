"""Create the separate loose Model 100 silk-cord rabbit from owned art references."""

import argparse
import json
from pathlib import Path
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory

from PIL import Image, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TECH = runpy.run_path(str(HERE.parent/'spring-native-catalog-pet100-lane-audit-v1/check_lanes.py'))
STYLE = runpy.run_path(str(HERE.parent/'spring-native-catalog-pets-articulated-v1/prepare.py'))
IO,CODEC,WORLD,FIRST,AUDIT = (STYLE[key] for key in ('IO','CODEC','WORLD','FIRST','AUDIT'))
art, shade, translated, trim, sized, primary_bbox = (STYLE[key] for key in
    ('art','shade','translated','trim','sized','primary_bbox'))
REFS = {
    'fur': 'assets/native-client-ui/extra-icons-v1/painted-cells/class-011.png',
    'ribbon': 'assets/native-client-ui/extra-icons-v1/painted-cells/class-012.png',
    'angles': 'assets/creatures/spring-native-adventure-pair-role141-v1/30101-half1.png',
}
DIRECTIONS = STYLE['DIRECTIONS']
CREAM = '#fff2d8'
FUR = '#dfbfa6'
EDGE = '#a98979'
SHADE = '#b99c8e'
RED = '#bd4945'
LIP = '#7f4949'


def oval(pic, center, span, palette):
    x,y=center
    w,h=span
    shade(pic,(round(x-w/2),round(y-h/2),round(x+w/2),round(y+h/2)),*palette)


def ear(pic,bend,reach,dy,near,back):
    points=[(106+reach,92),(92+reach+bend*.3,66),(86+reach+bend,34),(91+reach+bend,13),
            (101+reach+bend*1.1,4),(109+reach+bend,16),(115+reach+bend,43),(119+reach,66),(118+reach,89)]
    shade(pic,translated(points,0,dy),FUR,CREAM,EDGE,poly=True)
    if not back and near:
        pink=[(108+reach,80),(97+reach+bend*.45,61),(94+reach+bend,34),(101+reach+bend,21),
              (108+reach+bend,36),(112+reach+bend*.48,62),(114+reach,76)]
        shade(pic,translated(pink,0,dy),'#d39793','#f4c4b6','#d6a19c',poly=True)


def wraps(pic,center,angle,direction):
    x,y=center
    if direction == 'east':
        runs=[(x-23,y-4),(x-12,y+8),(x+11,y+10),(x+20,y+6)]
        knot=(x-7,y+4)
    else:
        runs=[(x-36,y-8),(x-26,y+8),(x-4,y+15),(x+16,y+11),(x+32,y-4)]
        knot=(x+(18 if direction=='north' else 0),y+12)
    ribbon=ImageDraw.Draw(pic)
    ribbon.line(runs,fill='#8d3f3c',width=13,joint='curve')
    ribbon.line(runs,fill=RED,width=9,joint='curve')
    ribbon.line([(u,v-3) for u,v in runs],fill='#eaa082',width=3,joint='curve')
    kx,ky=knot
    if direction == 'north':
        left=[(kx-14,ky-6),(kx-26,ky-7),(kx-29,ky+1),(kx-17,ky+6),(kx-5,ky+1),
              (kx-19,ky+17),(kx-12,ky+15),(kx-13,ky+26),(kx-3,ky+20),(kx+2,ky+4)]
        right=[(kx+2,ky),(kx+8,ky-9),(kx+16,ky-7),(kx+21,ky-3),(kx+17,ky+6),(kx+5,ky+3),
               (kx+12+angle,ky+15),(kx+8+angle,ky+20),(kx+6+angle,ky+15),(kx+2,ky+9)]
        shade(pic,left,'#ae4845','#f18c76','#923e3a',poly=True)
        shade(pic,right,'#ae4845','#f18c76','#923e3a',poly=True)
        oval(pic,(kx,ky),(13,13),('#ae4845','#f18c76','#923e3a'))
    else:
        link=[(kx-3,ky),(kx+4,ky),(kx+6,ky+12),(kx-3,ky+11)]
        shade(pic,link,'#8b744a','#ffda7d','#7f663f',poly=True)
        oval(pic,(kx,ky+14),(20,20),('#b08147','#ffe0a3','#987445'))
        d=ImageDraw.Draw(pic)
        d.line([(kx-5,ky+15),(kx,ky+19),(kx+5,ky+13)],fill='#7c876a',width=3)
        d.ellipse((kx-3,ky+9,kx+3,ky+15),fill='#76a27f',outline='#5b896c',width=2)


def toe(pic,x,y,shape):
    span=(30,19) if shape=='east' else (28,22)
    oval(pic,(x,y),span,(FUR,CREAM,EDGE))
    ImageDraw.Draw(pic).arc((x-2,y-3,x+6,y+7),265,340,fill=FUR,width=2)


def rabbit_face(pic,direction,center,closing):
    x,y=center
    face=(100,77) if direction!='north' else (90,75)
    oval(pic,center,face,(FUR,CREAM,EDGE))
    if direction=='north':
        p=ImageDraw.Draw(pic)
        for j in range(3):
            u=x-14+j*14
            p.arc((u-16,y-1,u+13,y+24),29,104,fill='#e9d6bd',width=3)
        return
    east=direction=='east'
    xs=[x+14] if east else [x-19,x+19]
    eye_y=y-3
    for u in xs:
        pen=ImageDraw.Draw(pic)
        if closing:
            pen.arc((u-10,eye_y-3,u+10,eye_y+9),20,153,fill=LIP,width=4)
        else:
            oval(pic,(u,eye_y),(19,24),('#6b4236','#9e6350','#614338'))
            pen.ellipse((u-6,eye_y-8,u+1,eye_y-1),fill='#fff7df')
            pen.ellipse((u+1,eye_y+2,u+4,eye_y+6),fill='#f0b79e')
        pen.arc((u-12,eye_y-16,u+8,eye_y-9),185,329,fill=SHADE,width=2)
        oval(pic,(u+(13 if east else (-8 if u<x else 8)),y+14),(22,10),('#e9b0a3','#f5c9ad','#e6b19e'))
    muzzle_x=x+45 if east else x
    oval(pic,(muzzle_x,y+15),(17,13) if east else (36,20),('#f4dfc4','#fff4dd','#edd7bc'))
    pen=ImageDraw.Draw(pic)
    pen.polygon([(muzzle_x-5,y+9),(muzzle_x+5,y+9),(muzzle_x,y+15)],fill='#b36d66')
    pen.arc((muzzle_x-8,y+13,muzzle_x+9,y+21),27,150,fill=LIP,width=2)
    hair=[(x-17,y-37),(x-4,y-47),(x-5,y-38),(x+5,y-47),(x+3,y-36),(x+15,y-39),(x+12,y-27),(x-10,y-31)]
    shade(pic,hair,FUR,CREAM,EDGE,poly=True)


def rabbit(direction,phase,moving):
    pic=art()
    side=direction=='east'
    back=direction=='north'
    lift=(0,2,16,21,11,1)[phase] if moving else 0
    openness=(0,8,15,12,-9,-12)[phase] if moving else (0,3,4,-3,7,-4)[phase]
    lean=(0,4,9,5,3,-2)[phase] if moving else (0,1,0,-1,0,-1)[phase]
    root_dx=(lean if side else round(lean*.25))
    root_dy=23-lift+(1 if (phase==4 and not moving) else 0)
    cx=113+root_dx
    tail_x=cx-38 if side else cx
    if side or back:
        oval(pic,(tail_x,184+root_dy),(26,27),(FUR,CREAM,EDGE))
    if side:
        ear(pic,openness*.6,-17+root_dx*.4,root_dy,False,False)
        ear(pic,openness-7,3+root_dx*.4,root_dy,True,False)
    else:
        ear(pic,openness-13,-22,root_dy,True,back)
        ear(pic,9+openness*.47,14,root_dy,True,back)
    cy=184+root_dy
    for i,sign in enumerate((-1,1)):
        spread=9 if side else 21
        foot_x=cx+sign*spread+(sign*openness if side else round(sign*openness*.24))
        foot_y=cy+30+(round(openness*.34)*sign if moving else 0)
        toe(pic,foot_x,foot_y,direction)
    body_len=(71 if side else 81)
    oval(pic,(cx,cy), (body_len,64), (FUR,CREAM,EDGE))
    vest=[(cx-33,cy-17),(cx-23,cy-31),(cx-7,cy-26),(cx+24,cy-30),(cx+34,cy-12),(cx+27,cy+15),
          (cx+7,cy+24),(cx-11,cy+23),(cx-30,cy+12)]
    shade(pic,vest,'#a13738','#e37166','#973d3c',poly=True)
    if not back:
        oval(pic,(cx+(15 if side else 0),cy+4),(39,35),(FUR,CREAM,EDGE))
        for sign in ((1,) if side else (-1,1)):
            x=cx+sign*(20 if side else 27)
            y=cy-3+(round(openness*.47)*sign if moving else 0)
            oval(pic,(x,y),(24,24),(FUR,CREAM,EDGE))
    wraps(pic,(cx,cy-25),openness,direction)
    rabbit_face(pic,direction,(cx+(6 if side else 0),113+root_dy+(2 if phase==1 else 0)),phase==4 and not moving)
    return pic


def fit(pic,stock):
    x,y,r,b=primary_bbox(stock)
    depth=stock.height-b
    left,top,right,bottom=pic.getchannel('A').getbbox()
    if min(left,top,pic.width-right,pic.height-bottom)<1:
        raise ValueError('Original rabbit pose was clipped before native fitting')
    layer=sized(trim(pic),r-x,b-y)
    out=Image.new('RGBA',stock.size)
    if depth>=4:
        out=FIRST['shadow'](stock.size,max(10,min(39,round(stock.width*.81))),min(10,depth))
    out.alpha_composite(layer,(x,y))
    return out


def bank(action,original,check):
    before,frames=TECH['declared'](original)
    framespec=before['frames']
    if before['version']!=65537 or any(f['empty'] or f['pixelMode']!=8 for f in framespec):
        raise ValueError('Selected artwork requires the loose BGRA rabbit envelope')
    repeats=FIRST['aliases'](frames)
    images={}
    for index,stock in enumerate(frames):
        d,phase=divmod(index,6)
        if repeats[index]<index:
            images[index]=images[repeats[index]]
            continue
        other=index-12
        west=d==2
        if west and stock.size==frames[other].size and ImageOps.mirror(frames[other]).tobytes()==stock.tobytes():
            images[index]=ImageOps.mirror(images[other])
            continue
        pose=rabbit('east' if west else DIRECTIONS[d],phase,action=='walk')
        if west:
            pose=ImageOps.mirror(pose)
        images[index]=fit(pose,stock)
    payload,after,decoded=CODEC['replace_frames'](original,images)
    if IO['framing'](original,framespec)!=IO['framing'](payload,after['frames']):
        raise ValueError('Loose rabbit altered original header and geometry')
    actual_repeats=FIRST['aliases']([pic for _,pic in decoded])
    if actual_repeats!=repeats:
        raise ValueError(f'{action}: native repeat relationship changed from {repeats} to {actual_repeats}')
    location=HERE/action
    contact=Image.new('RGB',(672,460),'#2f493d')
    tags=ImageDraw.Draw(contact)
    artfiles,geometries=[],[]
    for index,(f,pic) in enumerate(decoded):
        old,new=primary_bbox(frames[index]),primary_bbox(pic)
        if new is None or new[0]<old[0] or new[1]<old[1] or new[2]>old[2] or new[3]>old[3]:
            raise ValueError('Motion exceeded original body register')
        alpha=pic.getchannel('A').getextrema()
        if alpha!=(0,255) or frames[index].tobytes()==pic.tobytes():
            raise ValueError('Original RGB or invalid alpha remained')
        artfiles.append({'index':index,**IO['png_write'](location/f'{index:02}.png',pic,check)})
        geometries.append({'index':index,'direction':DIRECTIONS[index//6],'repeatsIndex':repeats[index],
                           'sourceBounds':old,'replacementBounds':new,'alphaExtrema':alpha})
        pane=Image.new('RGBA',(100,100),'#446350')
        pane.alpha_composite(pic,tuple(f['frameOffset']))
        x,y=index%6*112,index//6*115
        contact.paste(pane,(x+4,y+13))
        tags.text((x+6,y+2),f'{action} {DIRECTIONS[index//6]} {index:02}',fill='#fff5dc')
    native=TECH['resource'](action)
    pin={'nativePath':native,'sourceSha256':IO['digest'](original),'sourcePacked':False,'sourceLoose':True}
    item={**pin,**IO['write'](location/Path(native).name,payload,check),'frames':artfiles,
          'contact':IO['png_write'](location/'contact.png',contact,check)}
    return item,{**pin,'metadata':before},{'nativePath':native,'frames':geometries}


def fixture(manifest,record,package,index,loose,items,check):
    expected={item['nativePath']:item['sha256'] for item in items}
    images=TECH['index_keys'](index,package)
    packed={p:IO['digest'](TECH['READER']['unpack_resource'](package,images[p])[0]) for p in loose}
    with TemporaryDirectory(prefix='linghu-pet100-loose-') as temp:
        root=Path(temp)
        protected={TECH['PACKAGE']:package,TECH['INDEX']:index,'Client.exe':b'isolated Model 100 fixture sentinel'}
        for name,data in {**loose,**protected}.items():
            path=root/name
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_bytes(data)
        command=[sys.executable,'-B','scripts/install-native-ui.py','--client-root',str(root),'--manifest',str(manifest)]

        def run(action):
            return json.loads(subprocess.check_output([*command,action],cwd=ROOT).splitlines()[-1])

        applied,repeat=run('--apply'),run('--apply')
        actual={p:IO['digest']((root/p).read_bytes()) for p in loose}
        if (not applied.get('applied') or not repeat.get('alreadyInstalled') or actual!=expected
                or any((root/p).read_bytes()!=data for p,data in protected.items())):
            raise ValueError('Loose-only application changed the packed lane or lost installed art')
        restored=run('--restore')
        if restored['restoredFiles']!=len(loose) or any((root/p).read_bytes()!=data for p,data in {**loose,**protected}.items()):
            raise ValueError('Loose-only restoration did not restore the complete fixture')
    IO['json_write'](manifest.parent/'fixture-receipt.json',{
        'manifest':record,'installedSha256ByPath':actual,'unchangedPackedSha256ByPath':packed,
        'applyRepeatAndRestoreVerified':True,'nativeRuntimeVerified':False},check)


def build(check):
    package,index,orig,levels=TECH['read_sources']()
    items,sources,geometries=[],[],[]
    loose={}
    for action in TECH['ACTIONS']:
        item,source,geometry=bank(action,orig['loose',action],check)
        items.append(item)
        sources.append(source)
        geometries.append(geometry)
        loose[item['nativePath']]=orig['loose',action]
    overlay=HERE/'overlay'
    registry=IO['read'](ROOT/'references/qqtang-item-data/catalog.json')
    contract=IO['json_write'](overlay/'source-contract.json',{
        'schemaVersion':1,'sourceArchiveSha256':registry['sourceArchiveSha256'],'items':sources},check)
    evidence=IO['json_write'](overlay/'art-evidence.json',{
        'schemaVersion':1,'modelId':100,'sourceLane':'loose','shape':'new silk-cord white rabbit',
        'method':'new painted raster body with separate ears, paws, tail, coat, silk cord, bell and four native directions',
        'references':{role:IO['record'](ROOT/path) for role,path in REFS.items()},
        'registeredTypeLevels':levels,'geometries':geometries,
        'packedLaneOwners':{TECH['resource'](a):IO['digest'](orig['packed',a]) for a in TECH['ACTIONS']}},check)
    manifest=overlay/'manifest.json'
    final=IO['json_write'](manifest,{'schemaVersion':1,'purpose':__doc__,'sourceContract':contract,
        'artEvidence':evidence,'items':items},check)
    fixture(manifest,final,package,index,loose,items,check)
    print(f'{len(items)} loose-only banks and {sum(len(item["frames"]) for item in items)} positions verified')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    build(parser.parse_args().check)
