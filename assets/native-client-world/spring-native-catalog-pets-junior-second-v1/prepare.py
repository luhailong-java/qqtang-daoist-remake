"""Make six stage-four companion designs from their confirmed stage-seven families."""

import argparse
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageOps


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
STYLE=runpy.run_path(str(HERE.parent/'spring-native-catalog-pets-junior-v1/prepare.py'))
ADULT=runpy.run_path(str(HERE.parent/'spring-native-catalog-pets-cranes-and-loongs-v1/prepare.py'))
BASE=STYLE['BASE']
IO,CODEC,WORLD,FIRST,AUDIT=(BASE[k] for k in ('IO','CODEC','WORLD','FIRST','AUDIT'))
art,original,part,place,shade,translated,outline_line,primary_bbox,native_pose,membrane=(
    BASE[k] for k in ('art','original','part','place','shade','translated','outline_line','primary_bbox','native_pose','membrane'))
oval,eye,muzzle=(STYLE[k] for k in ('oval','eye','muzzle'))
DIRECTIONS=BASE['DIRECTIONS']
MODELS={
    13:(14,'青胚灵芽','两枚胚叶和松结取代成体大叶冠，短须脚随根身交替起落'),
    15:(16,'碧芽幼龙','短角、圆头、细环蟠尾与较短蓝蝶翼，双翅不等相位扇动'),
    17:(18,'杏团幼犬','低垂杏绒耳、四趾踏地和幼犬绳结，尾巴随脚摆动'),
    19:(20,'金绒幼鹤','短颈、绒翎、环形小杖与双足踏步，颈部随踏步压伸'),
    21:(22,'碧绒幼鹤','玉青角冠、双片披肩和短云杖，窄身快步与手翼持杖'),
    23:(24,'绛芽幼龙','带绯翅斑、尖芽短角、尖耳和小卷尾，左右翅拍幅有别'),
}
PACE=(0,9,18,-6,-18,-9)


def sprout(angle,phase,moving):
    pic=art()
    side=angle=='east'
    rear=angle=='north'
    sway=PACE[phase]
    soil=('#c9a986','#fff0ce','#a58464')
    for sign in (-1,1):
        x=115+sign*28
        y=214-max(0,sign*sway)//2 if moving else 214
        oval(pic,(x,y),(28,27),soil)
    oval(pic,(118,162),(117,106),soil)
    stubs=[(112,110),(111+sway//2,78),(109+sway,58)]
    outline_line(pic,stubs,'#93b26e','#638651',8)
    left=translated([(110,87),(76,73),(55,59),(49,37),(71,32),(94,40),(111,66)],sway//2,0)
    right=translated([(110,83),(126,51),(148,34),(179,41),(178,58),(161,77),(137,89)],sway,0)
    shade(pic,left,'#729252','#bfdb84','#65814d',poly=True)
    if side:
        right=[(x-21,y-13) for x,y in right]
    shade(pic,right,'#799f57','#cfde8f','#63814c',poly=True)
    pen=ImageDraw.Draw(pic)
    pen.line([left[0],left[2],left[3]],fill='#a8c572',width=4,joint='curve')
    pen.line([right[0],right[2],right[3]],fill='#a8c572',width=4,joint='curve')
    pen.arc((62,158,173,196),0,180,fill='#ad7e46',width=9)
    pen.arc((62,158,173,193),0,180,fill='#d6af66',width=6)
    if rear:
        knot=[(110,179),(93,171),(82,175),(88,187),(108,184),(124,190),(142,178),(136,171)]
        shade(pic,knot,'#a47e4b','#e9c474','#976d3d',poly=True)
    else:
        x=149 if side else 119
        for pos in ([143] if side else [94,145]):
            eye(pic,pos,145,'#714b3b',phase==3 and not moving)
        muzzle(pic,x+(10 if side else 0),164,'#97584d')
        mark=[(x-10,124),(x+1,113),(x+11,124),(x-1,134)]
        shade(pic,mark,'#bf5f50','#ed8d71','#a05348',poly=True)
    return pic


def puppy(layers,angle,phase,moving):
    pic=art()
    side=angle=='east'
    rear=angle=='north'
    sway=PACE[phase]
    skin=('#c79861','#ffdb93','#9f773f')
    cream=('#d2aa76','#fff0c6','#b28b59')
    ox=107 if side else 120
    if side or rear:
        tail_tip=(41+sway//3,111-sway//2) if side else (119+sway,125-sway//3)
        tail_base=(68,148) if side else (122,170)
        outline_line(pic,[tail_base,(tail_tip[0]-3,tail_tip[1]+12),tail_tip],'#e6ae6e','#a27848',14)
    feet=((-58,1),(-27,-1),(28,1),(59,-1)) if side else ((-36,1),(35,-1))
    for dx,sign in feet:
        y=200-max(0,sign*sway) if moving else 198
        oval(pic,(ox+dx+sign*sway*.32,y),(32,35),cream)
    oval(pic,(ox,164),(148 if side else 116,77),skin)
    if side:
        x=143
    else:
        x=119
    oval(pic,(x,123),(105,95),skin)
    if not rear:
        oval(pic,(x+(18 if side else 0),142),(62,54),cream)
        for e in ([153] if side else [93,144]):
            eye(pic,e,119,'#674a36')
        muzzle(pic,171 if side else 120,141,'#624936')
    pen=ImageDraw.Draw(pic)
    pen.arc((x-42,135,x+47,173),9,165,fill='#739171',width=9)
    knot=(x+22 if side else x,167)
    oval(pic,knot,(19,19),('#947041','#ecd08a','#896a43'))
    # The hinged ears use own stage-seven fur with a low juvenile silhouette.
    swing=4+sway*.58
    place(pic,layers['ear'],(x-39,120),(44,65),17+swing)
    if not side:
        place(pic,ImageOps.mirror(layers['ear']),(x+40,118),(43,64),-13+swing)
    if not rear:
        pen.arc((x-13,84,x+19,106),194,340,fill='#f6d695',width=5)
    return pic


def chick(model,angle,phase,moving):
    pic=art()
    side=angle=='east'
    rear=angle=='north'
    gold=model==19
    pale='#fff0cc' if gold else '#edf7f1'
    low='#d2ae92' if gold else '#b0c3be'
    rim='#a78365' if gold else '#6e918d'
    silk='#cf7e62' if gold else '#ca86a0'
    strong='#ae6747' if gold else '#4a8886'
    glow='#e6b55e' if gold else '#a5dfd6'
    pace=PACE[phase] if moving else 0
    y=131+(-3 if moving and phase in (1,2) else 0)
    for i,sign in enumerate((-1,1)):
        fx=114+sign*(13 if side else 29)
        fy=220-max(0,pace*sign)
        toe=pace*sign*(1 if side else .26)
        outline_line(pic,[(fx,y+49),(fx-toe*.18,fy-14),(fx+toe,fy)],'#e3ae5e','#9e6d46',6)
        for offset in (-9,0,8):
            outline_line(pic,[(fx+toe,fy),(fx+toe+offset+(4 if side else 0),fy+5)],'#e3ae5e','#9e6d46',4)
    low_tail=[(115,y+32),(60,y+23),(38,y-2),(70,y+9),(108,y+12)] if side else [(75,y+32),(92,y+58),(116,y+63),(140,y+56),(156,y+31)]
    shade(pic,low_tail,low,pale,rim,poly=True)
    oval(pic,(112,y+21),(115,80),(low,pale,rim))
    for i,sign in enumerate((-1,1)):
        if side and i==1:
            continue
        x=112+sign*(36 if not side else 15)
        wing=[(x-21,y+13),(x-7,y+1),(x+18,y+7),(x+27,y+24),(x+12,y+30+pace*sign//3),
              (x+1,y+44+pace*sign//3),(x-15,y+34)]
        shade(pic,wing,low,pale,rim,poly=True)
    shade(pic,[(69,y+12),(94,y+5),(130,y+6),(156,y+13),(141,y+24),(104,y+25),(76,y+22)],
          strong,silk,rim,poly=True)
    hx=133 if side else 115
    hy=y-29-pace*.28
    oval(pic,(hx,y-1),(52,71),(low,pale,rim))
    oval(pic,(hx,hy),(81,76),(low,pale,rim))
    if rear:
        ImageDraw.Draw(pic).arc((hx-22,hy-4,hx+20,hy+12),28,149,fill=rim,width=3)
    else:
        x=hx+(28 if side else 0)
        beak=[(x-12,hy+3),(x+4,hy-4),(x+44,hy+13),(x+6,hy+19),(x-8,hy+13)] if side else [
            (x-10,hy+6),(x+11,hy+6),(x+13,hy+17),(x,hy+36),(x-13,hy+17)]
        shade(pic,beak,'#bd8241','#f8d172','#9b693e',poly=True)
        for ex in ([hx+15] if side else [hx-21,hx+21]):
            eye(pic,ex,round(hy), '#6f4e3b' if gold else '#4b6761')
    if gold:
        oval(pic,(hx,hy-34),(32,25),('#a77337','#ecc476','#a77337'))
        oval(pic,(hx,hy-29),(12,11),('#669b77','#b6d196','#71916f'))
    else:
        branch=[(hx-21,hy-24),(hx-26,hy-45),(hx-1,hy-38),(hx+12,hy-42),
                (hx+32,hy-31),(hx+13,hy-22)]
        shade(pic,branch,'#6ea59c','#aadbd0','#668c83',poly=True)
    kx=(176 if gold else 68) if not rear else (69 if gold else 160)
    head=(kx+pace//5,y-10)
    end=(kx-pace//3,y+54)
    outline_line(pic,[head,(kx,y+23),end],glow,strong,5)
    if gold:
        d=ImageDraw.Draw(pic)
        d.ellipse((head[0]-10,head[1]-16,head[0]+10,head[1]+3),outline=strong,width=6)
        d.ellipse((head[0]-9,head[1]-15,head[0]+9,head[1]+2),outline=glow,width=4)
    else:
        cloud=translated([(-16,-7),(-7,-15),(7,-15),(15,-8),(12,0),(2,5),(-9,2)],*head)
        shade(pic,cloud,strong,glow,rim,poly=True)
    oval(pic,(kx,y+23),(20,14),(low,pale,rim))
    return pic


def dragon(layers,model,angle,phase,moving):
    pic=art()
    side=angle=='east'
    rear=angle=='north'
    blue=model==15
    if blue:
        deep,light,edge,belly=('#39889d','#7bd3c3','#276d84','#ffecbd')
        crest=('#d4a45a','#ffda8f','#9a7f51')
    else:
        deep,light,edge,belly=('#ae547d','#ec92ac','#934368','#ffddce')
        crest=('#b48755','#fdd597','#9f684f')
    flex=PACE[phase]
    tilt=(-19,12,47,18,-18,-37)[phase]+(5 if moving else 0)
    far_tilt=tilt+(11 if blue else -12)
    bob=(0,-3,-9,1,6,4)[phase]
    root=(118,131+bob)
    width=(82,91,70,89,83,70)[phase]
    membrane(pic,layers['wing'],(root[0]-13,root[1]),width,tilt,-1)
    membrane(pic,layers['wing'],(root[0]+21,root[1]-5),width*(.64 if side else .91),far_tilt,1)
    tail=[(120,141+bob),(107,168+bob),(86,181+bob),(59+flex//3,191+bob),(62+flex//2,203+bob),(81+flex,202+bob)] if side else [
        (121,137+bob),(126,165+bob),(121,184+bob),(104,198+bob),(85+flex//2,190+bob),(89+flex,181+bob)]
    outline_line(pic,tail,deep,edge,23 if blue else 19)
    for i in range(1,4):
        tx,ty=tail[i]
        ImageDraw.Draw(pic).arc((tx-9,ty-9,tx+8,ty+7),11,136,fill=light,width=4)
    for sign in (-1,1):
        x=120+sign*(20 if not side else 13)
        y=157+bob+(flex//5)*sign
        outline_line(pic,[(x,y-13),(x+sign*9,y)],light,edge,8)
    hx=130 if side else 119
    hy=104+bob
    ear=[(hx-24,hy-2),(hx-45,hy-31),(hx-47,hy-6),(hx-40,hy+16),(hx-17,hy+18)]
    shade(pic,ear,deep,light,edge,poly=True)
    if not side:
        shade(pic,[(2*hx-x,y) for x,y in ear],deep,light,edge,poly=True)
    for sign in (-1,1):
        x=hx+sign*15
        sy=hy-27-(sign*flex//4)
        horn=[(x-6,sy+5),(x-13 if blue else x-8,sy-13),(x-1,sy-20 if blue else sy-26),
              (x+7,sy-5),(x+7,sy+8)]
        shade(pic,horn,*crest,poly=True)
    oval(pic,(hx,hy),(101 if side else 94,69),(deep,light,edge))
    if rear:
        pen=ImageDraw.Draw(pic)
        for k in (-24,0,24):
            pen.arc((hx+k-6,hy-3,hx+k+17,hy+17),27,119,fill=deep,width=3)
    else:
        xs=[hx+14] if side else [hx-21,hx+21]
        for x in xs:
            eye(pic,x,hy,'#52453d' if blue else '#804459')
        x=hx+(35 if side else 0)
        oval(pic,(x,hy+17),(39,28),(deep,belly,edge))
        muzzle(pic,x,hy+13,'#70584e')
    return pic


def paint(model,layers,angle,phase,moving):
    if model==13:
        return sprout(angle,phase,moving)
    if model==17:
        return puppy(layers,angle,phase,moving)
    if model in (19,21):
        return chick(model,angle,phase,moving)
    return dragon(layers,model,angle,phase,moving)


def flight_windows(im):
    a=im.getchannel('A')
    kept=[a.crop((0,y,im.width,y+1)).getextrema()[1] for y in range(im.height)]
    cut=next((y for y in range(17,im.height-2) if max(kept[y:y+3])<40),None)
    if cut is None:
        raise ValueError('A separate dragon ground shadow is missing')
    rect=a.crop((0,0,im.width,cut)).point(lambda v:255 if v>=136 else 0).getbbox()
    sr=a.crop((0,cut,im.width,im.height)).point(lambda v:255 if v>=40 else 0).getbbox()
    if rect is None or sr is None:
        raise ValueError('Body or ground shadow is blank')
    return rect,(sr[0],sr[1]+cut,sr[2],sr[3]+cut)


def bank(raw,model,native,action,layers,check):
    before,_=CODEC['inspect_native'](raw,metadata_only=True)
    n=16 if model==13 and action=='stand' else 24
    canvas=[27,37] if model==13 and action=='walk' else [100,100]
    if (before['version'],before['frameCount'],before['directions'],before['declaredCanvas'],before['trailingByteLength'])!=(65536,n,4,canvas,0):
        raise ValueError(f'{native}: unreviewed native image envelope')
    if any(f['empty'] or f['pixelMode']!=3 for f in before['frames']):
        raise ValueError(f'{native}: unreviewed pixel format')
    stock=[CODEC['decode_native_frame'](raw,f) for f in before['frames']]
    repeats=FIRST['aliases'](stock)
    flying=model in (15,23)
    windows=[flight_windows(im) if flying else (primary_bbox(im),None) for im in stock]
    stride=n//4
    images={}
    for i,old in enumerate(stock):
        d,phase=divmod(i,stride)
        if repeats[i]<i:
            images[i]=images[repeats[i]]
            continue
        mate=i-2*stride
        if d==2 and old.size==stock[mate].size and old.tobytes()==ImageOps.mirror(stock[mate]).tobytes():
            images[i]=ImageOps.mirror(images[mate])
            continue
        pic=paint(model,layers,'east' if d==2 else DIRECTIONS[d],phase,action=='walk')
        pic=ImageOps.mirror(pic) if d==2 else pic
        images[i]=ADULT['flight_pose'](pic,old,windows[i]) if flying else native_pose(pic,old,False)
    payload,after,decoded=CODEC['replace_frames'](raw,images)
    render_repeats=FIRST['aliases']([pic for _,pic in decoded])
    if render_repeats!=repeats:
        conflicts=[(i,a,b) for i,(a,b) in enumerate(zip(repeats,render_repeats,strict=True)) if a!=b]
        raise ValueError(f'{native}: native repeat positions changed {conflicts}')
    if IO['framing'](raw,before['frames'])!=IO['framing'](payload,after['frames']):
        raise ValueError(f'{native}: native nonpixel framing differs')
    folder=HERE/str(model)/action
    contact=Image.new('RGB',(stride*112,460),'#344e41')
    tags=ImageDraw.Draw(contact)
    entries,spatial=[],[]
    for i,(f,pic) in enumerate(decoded):
        old,shadow=windows[i]
        bounds=primary_bbox(pic)
        alpha=pic.getchannel('A').getextrema()
        if not bounds or bounds[0]<old[0] or bounds[1]<old[1] or bounds[2]>old[2] or bounds[3]>old[3] or alpha[0]!=0 or alpha[1]<244:
            raise ValueError(f'{native} frame {i}: invalid body geometry or opacity')
        if pic.tobytes()==stock[i].tobytes():
            raise ValueError(f'{native} frame {i}: stock art remained')
        entries.append({'index':i,**IO['png_write'](folder/f'{i:02}.png',pic,check)})
        spatial.append({'index':i,'direction':DIRECTIONS[i//stride],'repeatOf':repeats[i],
                        'sourceSolidBounds':old,'solidBounds':bounds,'sourceShadowBounds':shadow,'alphaExtrema':alpha})
        preview=Image.new('RGBA',(100,100),'#426550')
        preview.alpha_composite(pic,tuple(f['frameOffset']))
        x,y=i%stride*112,i//stride*115
        contact.paste(preview,(x+4,y+13))
        tags.text((x+5,y+3),f'{model} {DIRECTIONS[i//stride]} {i:02}',fill='#fff5dd')
    source={'nativePath':native,'sourceSha256':IO['digest'](raw),'sourcePacked':False,'sourceLoose':True}
    item={**source,**IO['write'](folder/Path(native).name,payload,check),'frames':entries,
          'contact':IO['png_write'](folder/'contact.png',contact,check)}
    return item,{**source,'metadata':before},{'nativePath':native,'frames':spatial}


def build(check):
    icons={int(item['nativePath'].split('/pet')[-1].removesuffix('.img')):item['frames'][0]['derivedFrom']
           for item in IO['read'](BASE['ICON_MANIFEST'])['items'] if item['nativePath'].startswith('res/uiRes/icon/pet/pet')}
    items,sources,provenance,old_files=[],[],[],{}
    with ZipFile(WORLD['SHARED']['ARCHIVE']) as archive:
        cfg=AUDIT['audited_inputs'](archive)
        levels=AUDIT['levels'](cfg['config/PetCfg.ini'])
        typed={p:v for p,v in levels.items() if v.get(4) in MODELS}
        indexed={r['modelId']:r for r in AUDIT['world_records'](archive,typed,{})}
        for model,(adult,name,traits) in MODELS.items():
            belong={p:v for p,v in typed.items() if v.get(4)==model}
            if not belong or any(v.get(7)!=adult for v in belong.values()):
                raise ValueError(f'PetCfg biological stage mapping differs for model {model}')
            source=icons[adult]
            picture=original(source['paintedCell'])
            if model in (15,23):
                layers=ADULT['loong_parts'](picture,adult)
            elif model==17:
                ear=part(picture,[(-.02,.15),(.25,.065),(.26,.265),(.225,.47),(.108,.56),(-.03,.442)])
                layers={'ear':ear}
            else:
                layers={}
            native_poses=[]
            for action,row in zip(('stand','walk'),indexed[model]['paths'],strict=True):
                native=f'object/pet/pet{model}_{action}.img'
                if row['nativePath']!=native or tuple(row['sourceSha256ByLane'])!=('loose',):
                    raise ValueError(f'{native}: unexpected source lane')
                raw=archive.read(AUDIT['PREFIX']+native)
                item,contract,poses=bank(raw,model,native,action,layers,check)
                items.append(item)
                sources.append(contract)
                old_files[native]=raw
                native_poses.append(poses)
            provenance.append({'modelId':model,'stage':4,'name':name,'newJuvenileTraits':traits,
                'adultModel':adult,'adultStage':7,'adultSource':source['paintedCell'],'adultArtProvenance':source['provenance'],
                'registeredPetTypes':belong,'nativePoses':native_poses})
    target=HERE/'overlay'
    registry=IO['read'](ROOT/'references/qqtang-item-data/catalog.json')
    contract=IO['json_write'](target/'source-contract.json',{'schemaVersion':1,'sourceArchiveSha256':registry['sourceArchiveSha256'],
        'items':sources},check)
    proof=IO['json_write'](target/'art-evidence.json',{'schemaVersion':1,'items':provenance,'fixedData':AUDIT['PINS']},check)
    manifest=target/'manifest.json'
    record=IO['json_write'](manifest,{'schemaVersion':1,'purpose':__doc__,'sourceContract':contract,
        'artEvidence':proof,'items':items},check)
    WORLD['exercise'](manifest,record,old_files,items,check)
    print(f'{len(items)} banks and {sum(len(item["frames"]) for item in items)} native positions verified')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    build(parser.parse_args().check)
