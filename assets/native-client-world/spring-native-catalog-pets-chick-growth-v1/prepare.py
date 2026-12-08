"""Build the stage-four chick for the exact Pet25013 growth route."""

import argparse
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageOps


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
ADULT=runpy.run_path(str(HERE.parent/'spring-native-catalog-pets-articulated-v1/prepare.py'))
JUNIORS=runpy.run_path(str(HERE.parent/'spring-native-catalog-pets-junior-v1/prepare.py'))
IO,CODEC,WORLD,FIRST,AUDIT=(ADULT[k] for k in ('IO','CODEC','WORLD','FIRST','AUDIT'))
art,original,place,shade,translated,outline_line,primary_bbox,native_pose=(
    ADULT[k] for k in ('art','original','place','shade','translated','outline_line','primary_bbox','native_pose'))
oval,eye=(JUNIORS[k] for k in ('oval','eye'))
DIRS=ADULT['DIRECTIONS']
LOW='#c79468'
PALE='#ffe2a4'
EDGE='#ad7954'


def foot(pic,x,y,fore,lift,facing):
    offset=(fore,y-lift)
    knee=(x-fore*.16,y-14-lift*.34)
    outline_line(pic,[(x-fore,y-26),knee,(x+offset[0],offset[1])],'#efb54d','#946147',7)
    if facing:
        tips=((14,-1),(12,7),(-9,4))
    else:
        tips=((-8,6),(0,8),(11,4))
    for dx,dy in tips:
        outline_line(pic,[(x+offset[0],offset[1]),(x+offset[0]+dx,offset[1]+dy)],'#efb54d','#946147',3)


def chick(layers,angle,phase,moving):
    pic=art()
    side=angle=='east'
    back=angle=='north'
    gait=(0,.69,1,-.13,-.72,-1)[phase] if moving else 0
    height=(0,-2,-6,-2,2,4)[phase] if moving else 0
    y=143+height
    for sign in (-1,1):
        fx=108+sign*(14 if side else 27)
        dy=round(max(0,sign*gait)*15)
        foot(pic,fx,222+(-4 if side and sign<0 else 0),sign*gait*(19 if side else 7),dy,side)
    if side:
        shade(pic,translated([(86,164),(55,141),(43,126),(47,156),(73,178),(96,185)],0,height),
              '#b57859','#eaa063','#9e694d',poly=True)
    oval(pic,(106 if side else 116,y+33),(115 if side else 109,82),(LOW,PALE,EDGE))
    if back:
        for sign in (-1,1):
            feather=[(116,170),(116+sign*30,149),(116+sign*46,168),(116+sign*20,197),(116,189)]
            shade(pic,translated(feather,0,height),'#c68c5d','#f0b977','#ae724e',poly=True)
    for sign in (-1,1):
        if side and sign>0:
            continue
        x=108+sign*34 if not side else 96
        wing=[(x-25,y+14),(x-10,y+3),(x+19,y+8),(x+26,y+27),(x+5,y+38+gait*5),(x-7,y+34),(x-20,y+36)]
        shade(pic,wing,'#c28553','#ffd18d','#ac744e',poly=True)
        pen=ImageDraw.Draw(pic)
        for o in (-9,4):
            pen.arc((x+o-9,y+18,x+o+9,y+31),30,120,fill='#f0ad6b',width=3)
        pen.line([(x-18,y+14),(x-7,y+10),(x+5,y+11)],fill='#ffe0a4',width=3,joint='curve')
    hx=125 if side else 116
    hy=104+height
    oval(pic,(hx,hy),(110 if side else 104,97),(LOW,PALE,EDGE))
    core=layers['crown'] if not back else ImageOps.mirror(layers['crown'])
    place(pic,core,(hx,hy-47),(53,44),gait*9)
    if back:
        shade(pic,translated([(93,142),(102,136),(112,141),(119,136),(135,140),(141,146),(118,154),(101,152)],0,height),
              '#cd9c6c','#f6c480','#bd8d5f',poly=True)
        for x in (-24,-2,19):
            pen=ImageDraw.Draw(pic)
            pen.arc((hx+x-10,hy+18,hx+x+10,hy+31),25,124,fill='#e7b477',width=4)
        return pic
    cx=hx+(41 if side else 0)
    beak=[(cx-16,hy-4),(cx+8,hy-5),(cx+44,hy+9),(cx+32,hy+18),(cx,hy+18),(cx-12,hy+13)] if side else [
        (cx-16,hy+4),(cx+17,hy+4),(cx+20,hy+15),(cx+3,hy+33),(cx-17,hy+20)]
    shade(pic,beak,'#d49a4f','#ffe179','#aa7942',poly=True)
    pen=ImageDraw.Draw(pic)
    pen.line([(cx-12,hy+12),(cx+9,hy+12),(cx+(32 if side else 15),hy+15)],fill='#b78849',width=3)
    for x in ([hx+22] if side else [hx-24,hx+24]):
        eye(pic,x,hy-8,'#664238')
        oval(pic,(x+(0 if side else x*.04-4),hy+14),(19,9),('#d99d7d','#f5bd92','#d79a78'))
    if side:
        pen.arc((hx-33,hy-19,hx+5,hy+19),33,141,fill='#f8ca8b',width=3)
    else:
        for x in (hx-13,hx+3,hx+18):
            pen.arc((x-9,hy+28,x+8,hy+44),34,147,fill='#efb775',width=4)
    return pic


def sprites(raw,action,layers,check):
    source,_=CODEC['inspect_native'](raw,metadata_only=True)
    if (source['version'],source['frameCount'],source['directions'],source['declaredCanvas'],source['trailingByteLength'])!=(65536,24,4,[100,100],0):
        raise ValueError('Model 25 envelope changed')
    if any(f['pixelMode']!=3 or f['empty'] for f in source['frames']):
        raise ValueError('Model 25 has unexpected non-RGB565 positions')
    decoded=[CODEC['decode_native_frame'](raw,f) for f in source['frames']]
    repeats=FIRST['aliases'](decoded)
    design={}
    for i,old in enumerate(decoded):
        d,phase=divmod(i,6)
        if repeats[i]<i:
            design[i]=design[repeats[i]]
            continue
        mate=i-12
        if d==2 and old.size==decoded[mate].size and ImageOps.mirror(decoded[mate]).tobytes()==old.tobytes():
            design[i]=ImageOps.mirror(design[mate])
            continue
        painted=chick(layers,'east' if d==2 else DIRS[d],phase,action=='walk')
        if d==2:
            painted=ImageOps.mirror(painted)
        design[i]=native_pose(painted,old,False)
    payload,after,new=CODEC['replace_frames'](raw,design)
    replaced_repeats=FIRST['aliases']([p for _,p in new])
    if replaced_repeats!=repeats or IO['framing'](raw,source['frames'])!=IO['framing'](payload,after['frames']):
        raise ValueError(f'{action}: repeat relationships or frame metadata changed {replaced_repeats} != {repeats}')
    output=HERE/action
    contact=Image.new('RGB',(672,460),'#344e3e')
    labels=ImageDraw.Draw(contact)
    images,poses=[],[]
    for i,(f,pic) in enumerate(new):
        expected=primary_bbox(decoded[i])
        bounds=primary_bbox(pic)
        alpha=pic.getchannel('A').getextrema()
        if not bounds or any(a<b for a,b in zip(bounds[:2],expected[:2],strict=True)) or any(a>b for a,b in zip(bounds[2:],expected[2:],strict=True)) or alpha[0]!=0 or alpha[1]<244 or pic.tobytes()==decoded[i].tobytes():
            raise ValueError(f'{action} {i}: invalid alpha or body window')
        images.append({'index':i,**IO['png_write'](output/f'{i:02}.png',pic,check)})
        poses.append({'index':i,'direction':DIRS[i//6],'nativeRepeatOf':repeats[i],
                      'sourceSolidBounds':expected,'replacementBounds':bounds,'alphaExtrema':alpha})
        cel=Image.new('RGBA',(100,100),'#41634f')
        cel.alpha_composite(pic,tuple(f['frameOffset']))
        x,y=i%6*112,i//6*115
        contact.paste(cel,(x+4,y+13))
        labels.text((x+5,y+2),f'{action} {DIRS[i//6]} {i:02}',fill='#fff4d8')
    name=f'object/pet/pet25_{action}.img'
    src={'nativePath':name,'sourceSha256':IO['digest'](raw),'sourcePacked':False,'sourceLoose':True}
    return {**src,**IO['write'](output/Path(name).name,payload,check),'frames':images,
            'contact':IO['png_write'](output/'contact.png',contact,check)}, {**src,'metadata':source},poses


def build(check):
    data=IO['read'](ADULT['ICON_MANIFEST'])['items']
    paint_ref=next(row['frames'][0]['derivedFrom'] for row in data if row['nativePath']=='res/uiRes/icon/pet/pet26.img')
    layers=ADULT['bird_parts'](original(paint_ref['paintedCell']))
    items,contracts,angles,originals=[],[],{},{}
    with ZipFile(WORLD['SHARED']['ARCHIVE']) as archive:
        cfg=AUDIT['audited_inputs'](archive)
        levels=AUDIT['levels'](cfg['config/PetCfg.ini'])
        relationship={k:v for k,v in levels.items() if v.get(4)==25}
        if relationship!={25013:{1:100,4:25,7:26}}:
            raise ValueError('Chick is no longer the confirmed stage-four adult Model 26 line')
        route=next(r for r in AUDIT['world_records'](archive,relationship,{}) if r['modelId']==25)
        for action,row in zip(('stand','walk'),route['paths'],strict=True):
            name=f'object/pet/pet25_{action}.img'
            if row['nativePath']!=name or tuple(row['sourceSha256ByLane'])!=('loose',):
                raise ValueError(f'{name}: route is not the reviewed unshadowed loose source')
            raw=archive.read(AUDIT['PREFIX']+name)
            item,contract,poses=sprites(raw,action,layers,check)
            items.append(item)
            contracts.append(contract)
            angles[name]=poses
            originals[name]=raw
    out=HERE/'overlay'
    registry=IO['read'](ROOT/'references/qqtang-item-data/catalog.json')
    contract=IO['json_write'](out/'source-contract.json',{'schemaVersion':1,'sourceArchiveSha256':registry['sourceArchiveSha256'],
        'items':contracts},check)
    evidence=IO['json_write'](out/'art-evidence.json',{'schemaVersion':1,'modelId':25,'adultModelId':26,
        'petType':25013,'registeredLevels':relationship,'appearance':'short gold bill, fluffy down, compact red crest, active toes',
        'originalAdultArt':paint_ref['paintedCell'],'originalArtProvenance':paint_ref['provenance'],
        'originalFootAngleReference':IO['record'](ROOT/ADULT['BIRD_ANGLE']),
        'fixedGameData':AUDIT['PINS'],'geometryByPath':angles},check)
    manifest=out/'manifest.json'
    record=IO['json_write'](manifest,{'schemaVersion':1,'purpose':__doc__,'sourceContract':contract,
        'artEvidence':evidence,'items':items},check)
    WORLD['exercise'](manifest,record,originals,items,check)
    print('2 banks and 48 Model 25 positions verified')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    build(parser.parse_args().check)
