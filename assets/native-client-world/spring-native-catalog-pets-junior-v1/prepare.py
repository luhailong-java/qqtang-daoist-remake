"""Create six stage-four pet appearances tied to their registered stage-seven families."""

import argparse
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageOps


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
BASE=runpy.run_path(str(HERE.parent/'spring-native-catalog-pets-articulated-v1/prepare.py'))
IO,CODEC,WORLD,FIRST,AUDIT=(BASE[k] for k in ('IO','CODEC','WORLD','FIRST','AUDIT'))
art,shade,translated,outline_line,primary_bbox,native_pose=(
    BASE[k] for k in ('art','shade','translated','outline_line','primary_bbox','native_pose'))
DIRECTIONS=BASE['DIRECTIONS']
SHIFTS=(0,8,16,-4,-14,5)
CUB_PALETTES={
    1:('#d88683','#f7baa7','#ad6665','#fff0d4','#c36a68','#80a583'),
    3:('#d49d5a','#ffd888','#aa7343','#fff0c3','#ca8748','#ab7d46'),
}
MODELS={
    1:(2,'桃绒团仔','短圆耳、软叶扣和更宽的幼态胸绒，起跳时前爪一起收起'),
    3:(4,'金团幼伴','绒边小兜带、褐耳和交替收脚，幼年挂件为短腰扣'),
    5:(6,'墨绒小灵','一枚绒冠和卷尾、宽眼与小青豆扣，收起前爪后轻浮'),
    7:(8,'桃香小猪','不对称折耳、短荷叶背扣、分开的四蹄与上翘卷尾'),
    9:(10,'赤烛星芽','浅口赤盏、单根引火芯和短火舌，外焰有两段摆动'),
    11:(12,'金沙灯芽','金色灯种、双尖火芽、下方垂束与小圆星，火尖分开摆动'),
}


def oval(pic,center,size,colors):
    x,y=center
    w,h=size
    shade(pic,(round(x-w/2),round(y-h/2),round(x+w/2),round(y+h/2)),*colors)


def eye(pic,x,y,ink,closed=False):
    if closed:
        ImageDraw.Draw(pic).arc((x-12,y-7,x+12,y+10),18,159,fill=ink,width=5)
    else:
        oval(pic,(x,y),(22,27),(ink,'#946044',ink))
        ImageDraw.Draw(pic).ellipse((x-6,y-8,x+1,y-1),fill='#fff0d5')


def muzzle(pic,x,y,ink):
    pen=ImageDraw.Draw(pic)
    pen.ellipse((x-7,y-5,x+6,y+4),fill=ink)
    pen.arc((x-12,y-1,x+11,y+16),23,160,fill=ink,width=4)


def cub(model,angle,phase,moving):
    low,light,rim,milk,blush,stem=CUB_PALETTES[model]
    pic=art()
    east=angle=='east'
    back=angle=='north'
    hop=SHIFTS[phase] if moving else phase*3
    y=115
    ink='#78433d' if model==1 else '#7d532e'
    # Wide juvenile head on a narrow chest, with separately planted forepaws.
    side_x=8 if east else 0
    for i,sign in enumerate((-1,1)):
        px=113+sign*(38 if east else 29)
        py=201-(max(0,sign*hop) if moving else 0)
        oval(pic,(px,py),(31,28),(low,milk,rim))
        if moving and (model==3 or sign*hop>1):
            oval(pic,(px+sign*5,py-6),(15,10),(blush,light,rim))
    oval(pic,(109-side_x,164),(112 if east else 99,75),(low,light,rim))
    if east:
        oval(pic,(54,158),(31,32),(low,light,rim))
    elif back:
        oval(pic,(112,175),(36,34),(low,light,rim))
    for index,sign in enumerate((-1,1)):
        dx=(49 if not east else (26 if index else 47))*sign
        x=114+dx+side_x
        yc=y-49+sign*(hop//3)
        if model==1:
            oval(pic,(x,yc),(50,52),(low,light,rim))
            if not back:
                oval(pic,(x,yc+1),(32,33),(blush,milk,rim))
        else:
            oval(pic,(x,yc),(49,49),('#b57947','#dfab65',rim))
            if not back:
                oval(pic,(x,yc+2),(25,26),(low,'#f8bc78',rim))
    oval(pic,(114+side_x,y),(140 if east else 141,113),(low,light,rim))
    if back:
        for i in range(3):
            x=90+18*i
            ImageDraw.Draw(pic).arc((x-15,y+12,x+14,y+34),33,151,fill='#e4ac8c',width=4)
    else:
        oval(pic,(141 if east else 114,140),(87,54),(blush,milk,low))
        glances=[155] if east else [84,143]
        for x in glances:
            eye(pic,x,y-7,ink,phase==3 and not moving)
        for x in ([167] if east else [68,159]):
            oval(pic,(x,y+17),(28,13),(blush,light,low))
        muzzle(pic,176 if east else 114,135,ink)
    if model==1:
        bud=[(131,74),(139,62),(157,56),(154,71),(142,83)]
        if back:
            bud=[(x-29,y+8) for x,y in bud]
        shade(pic,bud,'#5e886d','#abd0a0','#728f6f',poly=True)
        ImageDraw.Draw(pic).line([(bud[0]),bud[2]],fill='#82a77f',width=3)
    else:
        px=147 if east else 112
        bib=[(px-35,172),(px-14,178),(px+19,175),(px+31,170),(px+24,190),(px-4,196),(px-30,188)]
        shade(pic,bib,'#68907a','#a8b784','#68826a',poly=True)
        oval(pic,(px,185),(17,16),(stem,'#f7d892',rim))
    return pic


def ink_spirit(angle,phase,moving):
    pic=art()
    side=angle=='east'
    back=angle=='north'
    drift=SHIFTS[phase]
    west_tail=[(69,151),(45,164+drift),(24,154+drift),(19,134+drift),(32,124+drift),(39,136+drift)]
    if side:
        outline_line(pic,west_tail,'#5f505c','#39323f',13)
        oval(pic,(30,135+drift),(27,30),('#493f4c','#7a666b','#39323f'))
    elif back:
        oval(pic,(119+drift,173),(52,46),('#4d424f','#76636d','#39323f'))
    for sign in (-1,1):
        x=116+sign*44
        y=182-(max(0,drift*sign) if moving else 0)
        oval(pic,(x,y),(37,38),('#4c4853','#786575','#39323f'))
    oval(pic,(117,133),(141,112),('#494350','#736875','#39323f'))
    crown=[(57,110),(63,79),(87,67),(106,89),(106,60),(123,37),(150,46),(156,64),(140,73),(145,93),(164,74),(180,83),(183,114)]
    shade(pic,crown,'#4b414e','#827183','#423747',poly=True)
    for dx,dy in ((-42,-8),(36,-5),(-37,28),(42,24)):
        ImageDraw.Draw(pic).arc((116+dx-15,133+dy-17,116+dx+15,133+dy+17),29,304,fill='#645768',width=6)
    if not back:
        xo=21 if side else 0
        oval(pic,(113+xo,135),(103 if side else 119,69),('#dab29d','#fff2d9','#a5877b'))
        glances=[156] if side else [93,138]
        for x in glances:
            eye(pic,x,131,'#51424a',phase==3 and not moving)
        muzzle(pic,177 if side else 115,147,'#554149')
    bead_x=137 if side else 117
    oval(pic,(bead_x,78),(20,18),('#477b6b','#b3d6a2','#536f66'))
    return pic


def piglet(angle,phase,moving):
    pic=art()
    side=angle=='east'
    back=angle=='north'
    drift=SHIFTS[phase] if moving else 3*phase
    skin=('#d48683','#f8c9ae','#b17070')
    dark=('#c56f6e','#ef9c91','#a56368')
    main_x=107 if side else 119
    for i,dx in enumerate((-44,43) if not side else (-63,-29,29,55)):
        offset=drift if i%2 else -drift
        y=164-max(0,offset//2) if moving else 164
        oval(pic,(main_x+dx,y),(33,30),skin)
        oval(pic,(main_x+dx,y+5),(25,13),dark)
    if side or back:
        x=42 if side else 118
        curl=[(x+11,132),(x-7,120-drift//3),(x-14,100-drift//3),(x-2,95-drift//3),
              (x+3,106-drift//3),(x-7,110-drift//3)]
        outline_line(pic,curl,'#e7a18e','#ac6e6d',7)
    oval(pic,(main_x,125),(155 if side else 140,87),skin)
    if back:
        oval(pic,(118,115),(33,29),dark)
        for x in (93,133):
            ImageDraw.Draw(pic).arc((x-8,137,x+15,157),40,151,fill='#e8ac9a',width=3)
    elif side:
        oval(pic,(153,120),(95,71),skin)
        oval(pic,(190,134),(43,35),dark)
        eye(pic,166,112,'#714753',phase==1 and not moving)
        ImageDraw.Draw(pic).ellipse((197,128,203,138),fill='#9b585d')
    else:
        oval(pic,(119,125),(116,74),skin)
        oval(pic,(119,136),(60,40),dark)
        for x in (104,131):
            ImageDraw.Draw(pic).ellipse((x-4,128,x+4,143),fill='#a65d65')
        for x in (82,156):
            eye(pic,x,117,'#714753',phase==1 and not moving)
    sign=1 if side else -1
    ear=[(main_x+sign*21,90),(main_x+sign*35,70),(main_x+sign*56,79),
         (main_x+sign*43,115+drift//4),(main_x+sign*30,114+drift//5)]
    shade(pic,ear,'#c9797c','#f8b6ac','#ac686e',poly=True)
    if not side:
        shade(pic,[(147,94),(165,70),(182,78),(176,95),(156,107)],'#c9797c','#f8b6ac','#ac686e',poly=True)
    shade(pic,[(106,93),(116,74),(139,68),(135,82),(119,94)],'#789b70','#bfd19c','#859876',poly=True)
    return pic


def flame(model,angle,phase,moving):
    pic=art()
    drift=SHIFTS[phase]*(1 if moving else .78)
    side=angle=='east'
    back=angle=='north'
    red=model==9
    if red:
        border,lower,upper,core=('#9c3c36','#cf4531','#f79549','#ffeab1')
        silhouette=[(43,151),(53,130),(69,121),(70,101),(81,85),(92,107),(101,92),(104,59),
                    (128+drift,30),(121+drift,70),(140,93),(143+drift,111),(153+drift,86),
                    (166,110),(179,117),(191,140),(195,171),(177,201),(146,215),(94,216),(63,200),(46,181)]
        lens=[(51,166),(83,151),(153,152),(187,166),(174,194),(151,208),(90,210),(63,194)]
        phase_glints=[(154+drift,61),(186+drift*.5,95)]
    else:
        border,lower,upper,core=('#ac682f','#f3962f','#ffca61','#fff4bf')
        silhouette=[(47,161),(64,135),(66,113),(83,120),(91,98),(82,83),(92+drift,58),
                    (100+drift,20),(119+drift,48),(126,75),(138,79),(150,47),(162-drift,35),(170-drift,69),
                    (158,100),(176,114),(185,129),(195,155),(186,177),(157,193),(146,213),(125,226),(100,210),
                    (86,195),(60,188)]
        lens=[(58,155),(84,135),(148,132),(184,156),(178,178),(149,192),(128,211),(102,201),(83,186)]
        phase_glints=[(174-drift,56),(193+drift*.3,101)]
    shade(pic,silhouette,lower,upper,border,poly=True)
    face_dark='#c87843' if red else '#c28c4a'
    shade(pic,lens,'#edaa62' if red else '#efa545',core,face_dark,poly=True)
    for i,(x,y) in enumerate(phase_glints):
        oval(pic,(x,y),(12 if i==0 else 8,16 if i==0 else 9),(lower,upper,border))
    if red:
        pen=ImageDraw.Draw(pic)
        pen.arc((57,151,183,195),7,173,fill='#b4513b',width=7)
        x=114+drift*.4
        shade(pic,[(x-7,113),(x+12,106),(x+10,133),(x-8,144)],'#bb5b37','#ffcf73','#974a32',poly=True)
    else:
        pen=ImageDraw.Draw(pic)
        pen.arc((76,165,167,203),5,175,fill='#d38e43',width=6)
        spot_x=132+drift*.3
        shade(pic,[(spot_x-16,112),(spot_x,94),(spot_x+14,113),(spot_x,125)],
              '#d68842','#ffe59a','#ca883b',poly=True)
        for dx in (-8,0,8):
            pen.line([(125+dx,193),(128+dx,215)],fill='#ffdb72',width=3)
    if back:
        for x in (95,119,143):
            y=155+(x-119)**2//110
            ImageDraw.Draw(pic).arc((x-11,y,x+17,y+23),14,147,fill='#f5ba65',width=5)
        return pic
    raw_eyes=[147] if side else [94,144]
    eye_y=156 if red else 149
    for x in raw_eyes:
        eye(pic,x,eye_y,'#874c33',phase==3 and not moving)
    muzzle(pic,164 if side else 120,179 if red else 171,'#a45837')
    return pic


def drawing(model,direction,phase,moving):
    if model in CUB_PALETTES:
        return cub(model,direction,phase,moving)
    if model==5:
        return ink_spirit(direction,phase,moving)
    if model==7:
        return piglet(direction,phase,moving)
    return flame(model,direction,phase,moving)


def bank(raw,model,native,action,check):
    before,_=CODEC['inspect_native'](raw,metadata_only=True)
    count=16 if model in CUB_PALETTES and action=='stand' else 24
    if (before['version'],before['frameCount'],before['directions'],before['declaredCanvas'],before['trailingByteLength'])!=(65536,count,4,[100,100],0):
        raise ValueError(f'{native}: unreviewed native image envelope')
    if any(f['empty'] or f['pixelMode']!=3 for f in before['frames']):
        raise ValueError(f'{native}: unreviewed frame format')
    stock=[CODEC['decode_native_frame'](raw,f) for f in before['frames']]
    repeats=FIRST['aliases'](stock)
    stride=count//4
    pictures={}
    for i,original in enumerate(stock):
        direction,phase=divmod(i,stride)
        if repeats[i]<i:
            pictures[i]=pictures[repeats[i]]
            continue
        alias=i-stride*2
        west=direction==2
        if west and original.size==stock[alias].size and ImageOps.mirror(stock[alias]).tobytes()==original.tobytes():
            pictures[i]=ImageOps.mirror(pictures[alias])
            continue
        pose=drawing(model,'east' if west else DIRECTIONS[direction],phase,action=='walk')
        pose=ImageOps.mirror(pose) if west else pose
        pictures[i]=native_pose(pose,original,model in (1,3,5))
    payload,after,decoded=CODEC['replace_frames'](raw,pictures)
    rendered_repeats=FIRST['aliases']([pic for _,pic in decoded])
    if rendered_repeats!=repeats:
        conflicts=[(i,a,b) for i,(a,b) in enumerate(zip(repeats,rendered_repeats,strict=True)) if a!=b]
        raise ValueError(f'{native}: native repeat positions changed {conflicts}')
    if IO['framing'](raw,before['frames'])!=IO['framing'](payload,after['frames']):
        raise ValueError(f'{native}: distinct nonpixel headers did not round trip')
    folder=HERE/str(model)/action
    contact=Image.new('RGB',(stride*112,460),'#304a3c')
    tags=ImageDraw.Draw(contact)
    output,visual=[],[]
    for i,(f,pic) in enumerate(decoded):
        bounds=primary_bbox(pic)
        expected=primary_bbox(stock[i])
        alpha=pic.getchannel('A').getextrema()
        if not bounds or bounds[0]<expected[0] or bounds[1]<expected[1] or bounds[2]>expected[2] or bounds[3]>expected[3] or alpha[0]!=0 or alpha[1]<244:
            raise ValueError(f'{native} {i}: visible pose exceeded source body envelope or opacity {bounds} {expected} {alpha}')
        if stock[i].tobytes()==pic.tobytes():
            raise ValueError('A stock pose remained in the rendered bank')
        output.append({'index':i,**IO['png_write'](folder/f'{i:02}.png',pic,check)})
        visual.append({'index':i,'nativeRepeatOf':repeats[i],'direction':DIRECTIONS[i//stride],
                       'sourceSolidBounds':expected,'actualSolidBounds':bounds,'alphaExtrema':alpha})
        preview=Image.new('RGBA',(100,100),'#42634f')
        preview.alpha_composite(pic,tuple(f['frameOffset']))
        x,y=i%stride*112,i//stride*115
        contact.paste(preview,(x+4,y+13))
        tags.text((x+6,y+3),f'{model} {DIRECTIONS[i//stride]} {i:02}',fill='#fff4dd')
    source={'nativePath':native,'sourceSha256':IO['digest'](raw),'sourcePacked':False,'sourceLoose':True}
    entry={**source,**IO['write'](folder/Path(native).name,payload,check),'frames':output,
           'contact':IO['png_write'](folder/'contact.png',contact,check)}
    return entry,{**source,'metadata':before},{'nativePath':native,'frames':visual}


def build(check):
    icons={int(item['nativePath'].split('/pet')[-1].removesuffix('.img')):item['frames'][0]['derivedFrom']
           for item in IO['read'](BASE['ICON_MANIFEST'])['items'] if item['nativePath'].startswith('res/uiRes/icon/pet/pet')}
    output,contracts,visual,originals=[],[],[],{}
    with ZipFile(WORLD['SHARED']['ARCHIVE']) as archive:
        inputs=AUDIT['audited_inputs'](archive)
        levels=AUDIT['levels'](inputs['config/PetCfg.ini'])
        selected={pet:lv for pet,lv in levels.items() if lv.get(4) in MODELS}
        by_model={r['modelId']:r for r in AUDIT['world_records'](archive,selected,{})}
        for model,(older,name,traits) in MODELS.items():
            line={p:lv for p,lv in selected.items() if lv.get(4)==model}
            if not line or any(lv.get(7)!=older for lv in line.values()):
                raise ValueError(f'Model {model} evolution lineage differs from the fixed registry')
            art_record=icons[older]
            WORLD['verified'](art_record['paintedCell'])
            cels=[]
            for action,row in zip(('stand','walk'),by_model[model]['paths'],strict=True):
                native=f'object/pet/pet{model}_{action}.img'
                if row['nativePath']!=native or tuple(row['sourceSha256ByLane'])!=('loose',):
                    raise ValueError(f'{native}: registered sprite differs or is shadowed')
                raw=archive.read(AUDIT['PREFIX']+native)
                entry,source,appearance=bank(raw,model,native,action,check)
                output.append(entry)
                contracts.append(source)
                originals[native]=raw
                cels.append(appearance)
            visual.append({'modelId':model,'stage':4,'name':name,'originalStageFourTraits':traits,
                           'relatedOriginalModel':older,'relatedModelStage':7,'registeredPetTypes':line,
                           'projectAdultArtReference':art_record['paintedCell'],
                           'adultArtProvenance':art_record['provenance'],
                           'renderedCels':cels})
    overlay=HERE/'overlay'
    registry=IO['read'](ROOT/'references/qqtang-item-data/catalog.json')
    pinned=IO['json_write'](overlay/'source-contract.json',{'schemaVersion':1,'sourceArchiveSha256':registry['sourceArchiveSha256'],
        'items':contracts},check)
    proof=IO['json_write'](overlay/'art-evidence.json',{'schemaVersion':1,'items':visual,'fixedLookupFiles':AUDIT['PINS']},check)
    manifest=overlay/'manifest.json'
    record=IO['json_write'](manifest,{'schemaVersion':1,'purpose':__doc__,'sourceContract':pinned,
         'artEvidence':proof,'items':output},check)
    WORLD['exercise'](manifest,record,originals,output,check)
    print(f'{len(output)} native banks and {sum(len(item["frames"]) for item in output)} positions verified')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    build(parser.parse_args().check)
