"""Build registered crane and winged loong companion poses from exact own art."""

import argparse
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = runpy.run_path(str(HERE.parent/'spring-native-catalog-pets-articulated-v1/prepare.py'))
IO, CODEC, WORLD, FIRST, AUDIT = (BASE[key] for key in ('IO','CODEC','WORLD','FIRST','AUDIT'))
art, original, part, place, shade, sized, trim = (BASE[key] for key in ('art','original','part','place','shade','sized','trim'))
outline_line, translated, primary_bbox, native_pose, membrane = (
    BASE[key] for key in ('outline_line','translated','primary_bbox','native_pose','membrane'))
MODELS = (16,20,22,24)
BIRDS = (20,22)
WINGS = 'assets/native-client-world/spring-native-crane-orchid-wings-v1'
CRANE_ANGLES = WINGS+'/crane-master.png'
CRANE_FEET = 'assets/characters/spring-native-cloud-duck-walk-v1/walk-master.png'
LOONG_ANGLES = WINGS+'/butterfly-master.png'
DIRECTIONS = BASE['DIRECTIONS']
ICON_MANIFEST = BASE['ICON_MANIFEST']


def crane_parts(source, model):
    if model == 20:
        profile = [(.0,-.02),(1.02,-.02),(1.02,.26),(.97,.79),(.84,.887),(.71,.844),
                   (.62,.768),(.38,.853),(.16,.75),(-.02,.28)]
        crown = [(.39,.01),(.73,-.02),(.74,.18),(.55,.201),(.45,.183)]
        wing = [(.95,.297),(1.03,.312),(1.03,.487),(.88,.627),(.78,.68),(.63,.621),(.64,.535)]
        staff = [(-.02,.186),(.211,.172),(.277,.299),(.35,.569),(.416,.789),(.39,.822),(.342,.81),(.122,.403),(.026,.376)]
        badge = [(.44,.453),(.53,.465),(.584,.588),(.512,.68),(.429,.669),(.385,.55)]
    else:
        profile = [(-.02,-.02),(1.02,-.02),(1.02,.535),(1.02,.701),(.76,.796),(.72,.811),
                   (.55,.779),(.23,.826),(.13,.689),(-.02,.367)]
        crown = [(.482,-.02),(.745,-.02),(.771,.143),(.53,.177),(.455,.129)]
        wing = [(.943,.421),(1.015,.416),(1.02,.57),(.93,.735),(.833,.665),(.92,.556)]
        staff = [(-.03,.181),(.232,.192),(.307,.33),(.381,.623),(.413,.829),(.373,.861),(.303,.757),(.168,.433),(.048,.369)]
        badge = [(.734,.468),(.837,.477),(.875,.548),(.835,.665),(.728,.671),(.689,.562)]
    return {name:part(source,bounds) for name,bounds in
            {'profile':profile,'crown':crown,'wing':wing,'staff':staff,'badge':badge}.items()}


def crane_foot(pic, origin, swing, raised, far, aside):
    x,y = origin
    knee = (x-round(swing*.43),y-26-raised//4)
    toe = (x+round(swing),y-raised)
    light = '#bd8348' if far else '#f3be63'
    dark = '#816349' if far else '#9c602d'
    outline_line(pic,[(x,y-41),knee,toe],light,dark,5)
    tips = ((17,-1),(12,5),(-7,4)) if aside else ((-10,4),(1,8),(12,4))
    for dx,dy in tips:
        outline_line(pic,[toe,(toe[0]+dx,toe[1]+dy)],light,dark,3)


def crane_head(pic, layers, model, angle, dy, step):
    female = model == 22
    rear = angle == 'north'
    ivory = '#fff0df' if female else '#fff5d7'
    low = '#c4adab' if female else '#c7ac90'
    edge = '#9f817c' if female else '#a1806d'
    if rear:
        shade(pic,(80,67+dy,142,130+dy),low,ivory,edge)
        shade(pic,(75,44+dy,147,99+dy),low,ivory,edge)
        crest = [(81,83),(58,65),(67,94),(84,103),(98,100)]
        shade(pic,translated(crest,0,dy),low,ivory,edge,poly=True)
        shade(pic,translated([(145,83),(166,62),(157,94),(140,104),(129,99)],0,dy),low,ivory,edge,poly=True)
        pen = ImageDraw.Draw(pic)
        pen.arc((86,62+dy,138,96+dy),30,151,fill='#d4b9a6',width=3)
    else:
        shade(pic,(79,68+dy,143,142+dy),low,ivory,edge)
        shade(pic,(70,44+dy,153,100+dy),low,ivory,edge)
        beak = translated([(100,76),(121,76),(123,85),(111,110),(101,96)],0,dy)
        shade(pic,beak,'#c38235','#ffe68a','#8a562c',poly=True)
        pen = ImageDraw.Draw(pic)
        for eye in (88,135):
            if female:
                pen.ellipse((eye-12,63+dy,eye+12,86+dy),fill='#5fa899',outline='#377d76',width=2)
                pen.ellipse((eye-7,65+dy,eye+7,81+dy),fill='#a74c36',outline='#603425',width=2)
            else:
                pen.ellipse((eye-7,65+dy,eye+7,80+dy),fill='#5a4031',outline='#75614d',width=2)
            pen.ellipse((eye-3,66+dy,eye+2,72+dy),fill='#fff7e5')
    place(pic,layers['crown'],(110,48+dy),(64,49),-step*4)


def crane(layers, model, angle, phase, walking):
    pic=art()
    side=angle=='east'
    front=angle=='south'
    dy = (0,-2,-5,1,2,4)[phase] if walking else (0,1,2,-1,-2,-3)[phase]
    step = (0,.66,1,-.14,-.66,-1)[phase] if walking else 0
    feet_y = 228 if model == 20 else 227
    for i, sign in enumerate((-1,1)):
        x=110+sign*(12 if side else 25)
        y=feet_y-(5 if side and i==0 else 0)
        crane_foot(pic,(x,y),step*sign*(25 if side else 11),round(19*abs(step)) if sign*step>0 else 0,
                   i==0 and side, side)
    if side:
        body = ImageOps.mirror(layers['profile']) if model==20 else layers['profile']
        place(pic,body,(116,106+dy),(217,183),2*step)
        return pic

    dark,light,edge = ('#b1a3a9','#fbebdf','#917b80') if model==22 else ('#beaa96','#fff0d6','#987e70')
    sash = '#de8e9b' if model==22 else '#d36c55'
    shade(pic,(67,125+dy,154,204+dy),dark,light,edge)
    for i in range(5):
        x=80+15*i
        y=172+dy+round(4*(2-abs(i-2)))
        feather = [(x-7,y-7),(x+8,y-6),(x+7,y+21),(x+2,y+28),(x-7,y+18)]
        shade(pic,feather,dark,light,edge,poly=True)
    place(pic,layers['wing'],(66,150+dy),(48,62),19+step*12)
    place(pic,ImageOps.mirror(layers['wing']),(154,150+dy),(48,62),-19+step*12)
    pen=ImageDraw.Draw(pic)
    pen.arc((67,133+dy,154,171+dy),3,177,fill='#98564c',width=13)
    pen.arc((67,133+dy,154,169+dy),3,177,fill=sash,width=10)
    crane_head(pic,layers,model,angle,dy,step)
    if front:
        place(pic,layers['badge'],(110,162+dy),(41,38),step*4)
    else:
        knots=translated([(103,156),(115,157),(121,180),(110,176),(103,191),(96,183)],0,dy)
        shade(pic,knots,'#ab5b54',sash,'#9c5145',poly=True)
    hand = (177 if front else 53)
    place(pic,layers['staff'],(hand,125+dy),(54,132),(-7 if front else 10)+step*6)
    reach=1 if front else -1
    grip=[(hand-reach*21,140+dy),(hand-reach*5,145+dy),(hand+reach*5,144+dy),
          (hand+reach*6,153+dy),(hand-reach*4,158+dy),(hand-reach*17,151+dy)]
    shade(pic,grip,dark,light,edge,poly=True)
    return pic


def loong_parts(source, model):
    if model==16:
        wing = [(-.023,.09),(.24,.081),(.43,.279),(.46,.38),(.47,.53),(.47,.65),(.34,.768),(.22,.654),(.04,.54)]
        head = [(.30,-.01),(.72,-.01),(.803,.299),(.787,.409),(.85,.45),(.78,.523),(.54,.574),(.431,.465)]
        body = [(.351,.46),(.675,.45),(.665,.658),(.60,.798),(.495,.943),(.362,1.02),(.03,1.02),(.032,.756),(.216,.668),(.356,.563)]
        horns = [(.30,-.02),(.725,-.02),(.73,.16),(.536,.274),(.409,.247)]
        eye = [(.496,.292),(.664,.302),(.668,.424),(.617,.456),(.533,.436),(.48,.375)]
        tip = [(.508,-.02),(.632,-.02),(.741,.171),(.713,.256),(.625,.237),(.548,.124)]
    else:
        wing = [(-.02,.025),(.223,.036),(.426,.232),(.48,.349),(.52,.49),(.45,.598),(.33,.744),(.14,.737),(.035,.63)]
        head = [(.387,-.02),(.717,-.02),(.868,.316),(.918,.461),(.807,.548),(.585,.582),(.48,.485),(.411,.318)]
        body = [(.474,.445),(.818,.443),(.833,.629),(.799,.717),(.717,.852),(.663,.99),(.362,1.02),(.306,.825),(.39,.635)]
        horns = [(.397,-.02),(.727,-.02),(.721,.132),(.633,.272),(.499,.249),(.451,.14)]
        eye = [(.565,.283),(.724,.289),(.758,.403),(.684,.47),(.596,.443),(.555,.378)]
        tip = [(.544,-.02),(.643,-.02),(.742,.154),(.713,.24),(.637,.209),(.569,.117)]
    layers={name:part(source,bounds) for name,bounds in
            {'wing':wing,'head':head,'tail':body,'horns':horns,'eye':eye,'horn':tip}.items()}
    horn=layers['horn']
    pixels=horn.load()
    for y in range(horn.height):
        for x in range(horn.width):
            r,g,b,a=pixels[x,y]
            if not (r>g*.90 and g>r*.54 and b<g*.86):
                pixels[x,y]=(r,g,b,0)
    layers['horn']=trim(horn)
    return layers


def curled_tail(pic, model, depth, shift, front):
    if model==16:
        end,dim,edge,belly = '#41b8b5','#247a88','#1b6475','#e7d79f'
    else:
        end,dim,edge,belly = '#e880a7','#9e436c','#7c3c65','#f6bab3'
    dots = [(125,128),(127,151),(119,180),(105,200),(84,210),(66,200),(64,183),(82,174),(94,185)]
    control=[(x+round(shift*i/6),y+depth) for i,(x,y) in enumerate(dots)]
    taper=(41,40,38,36,31,27,21,14,10)
    pen=ImageDraw.Draw(pic)
    for dx,dy,inset,color in ((0,0,0,edge),(0,0,4,dim),(-3,-4,12,end)):
        for i in range(len(control)-1):
            x,y=control[i]
            x2,y2=control[i+1]
            width=max(3,taper[i]-inset)
            radius=width//2
            pen.line([(x+dx,y+dy),(x2+dx,y2+dy)],fill=color,width=width)
            pen.ellipse((x+dx-radius,y+dy-radius,x+dx+radius,y+dy+radius),fill=color)
        x,y=control[-1]
        width=max(2,(taper[-1]-inset)//2)
        pen.ellipse((x+dx-width,y+dy-width,x+dx+width,y+dy+width),fill=color)
    if front:
        for y,x in ((145,125),(157,124),(169,121),(181,116)):
            pen.arc((x-11,y-7+depth,x+11,y+5+depth),22,153,fill=belly,width=4)
    else:
        for y,x in ((159,123),(173,117),(187,105),(197,89)):
            pen.arc((x-10,y-4+depth,x+6,y+6+depth),19,127,fill=dim,width=3)
    return end, dim, edge, belly


def loong(layers, model, angle, phase, moving):
    pic=art()
    slope=(-26,0,51,19,-12,-36)[phase]
    if not moving:
        slope=round(slope*.92)
    beat=(0,-5,-8,-4,5,6)[phase] if moving else (0,-3,-6,-2,4,5)[phase]
    tail_tip=(0,7,14,5,-5,-10)[phase]
    width=(93,100,82,85,98,86)[phase]
    front=angle=='south'
    north=angle=='north'
    if angle=='east':
        membrane(pic,layers['wing'],(139,127+beat),width*.67,slope-11,1)
        membrane(pic,layers['wing'],(118,135+beat),width,slope,-1)
        place(pic,layers['tail'],(105+tail_tip/3,177+beat),(121,106),-tail_tip)
        place(pic,layers['head'],(137,96+beat),(106,132),-beat/2)
        return pic
    sideways=(2 if not front else 0)
    membrane(pic,layers['wing'],(103+sideways,126+beat),width,slope,-1)
    membrane(pic,layers['wing'],(145+sideways,126+beat),width,slope,1)
    glow,dim,edge,belly = curled_tail(pic,model,beat,tail_tip,front)
    if north:
        bounds=(79,62+beat,163,146+beat)
        shade(pic,bounds,dim,glow,edge)
        crest=[(87,122),(68,101),(66,81),(95,91),(116,104),(138,93),(169,78),(173,103),(156,128)]
        shade(pic,translated(crest,0,beat),dim,glow,edge,poly=True)
        pen=ImageDraw.Draw(pic)
        for y in (120,133,149):
            pen.arc((104,y+beat,137,y+beat+12),30,147,fill=belly,width=3)
        place(pic,ImageOps.mirror(layers['horns']),(120,66+beat),(91,90),-tail_tip*.3)
    else:
        shade(pic,(94,112+beat,150,168+beat),dim,belly,edge)
        loong_front(pic,layers,beat,tail_tip,glow,dim,edge,belly)
        for sign in (-1,1):
            x=121+sign*30
            outline_line(pic,[(x,136+beat),(x+9*sign,145+beat),(x+11*sign,153+beat)],glow,edge,5)
    return pic


def loong_front(pic,layers,beat,twist,glow,dim,edge,belly):
    for scale, sign in ((1,-1),(.97,1)):
        layer=layers['horn'] if sign>0 else ImageOps.mirror(layers['horn'])
        place(pic,layer,(121+sign*31,62+beat),(32*scale,80*scale),sign*11-twist*.22)
    fins=[(77,93),(60,72),(68,111),(85,130),(109,126),(134,126),(157,131),(174,106),(181,77),(163,92)]
    shade(pic,translated(fins,0,beat),dim,glow,edge,poly=True)
    shade(pic,(74,67+beat,169,139+beat),dim,glow,edge)
    near=layers['eye']
    place(pic,near,(99,102+beat),(36,32),5)
    place(pic,ImageOps.mirror(near),(143,102+beat),(36,32),-5)
    shade(pic,(93,115+beat,149,139+beat),glow,belly,edge)
    pen=ImageDraw.Draw(pic)
    pen.arc((106,120+beat,138,135+beat),31,148,fill=edge,width=3)
    for x in (116,127):
        pen.ellipse((x-2,119+beat,x+2,123+beat),fill=edge)


def flight_windows(stock):
    alpha=stock.getchannel('A')
    rows=[alpha.crop((0,y,stock.width,y+1)).getextrema()[1] for y in range(stock.height)]
    cut=next((y for y in range(26,stock.height-4) if max(rows[y:y+4])<136),None)
    if cut is None:
        raise ValueError('Flight silhouette has no separate ground shadow gap')
    body=alpha.crop((0,0,stock.width,cut)).point(lambda a: 255 if a>=136 else 0).getbbox()
    below=alpha.crop((0,cut,stock.width,stock.height)).point(lambda a: 255 if a>=40 else 0).getbbox()
    if not body or not below:
        raise ValueError('Flight silhouette is missing body or ground shadow reference')
    l,t,r,b=below
    return body,(l,t+cut,r,b+cut)


def flight_pose(pic, stock, windows):
    (x,y,r,b),(sx,sy,sr,sb)=windows
    result=Image.new('RGBA',stock.size)
    shadow=ImageDraw.Draw(result)
    shadow.ellipse((sx,sy,sr-1,sb-1),fill=(29,41,30,72))
    inset=min(3,(sb-sy-2)//2)
    if inset>0:
        shadow.ellipse((sx+2,sy+inset,sr-3,sb-inset-1),fill=(24,34,27,110))
    result.alpha_composite(sized(trim(pic),r-x,b-y),(x,y))
    return result


def render(raw, model, native, action, layers, check):
    source,_=CODEC['inspect_native'](raw,metadata_only=True)
    envelope=(source['version'],source['frameCount'],source['directions'],source['declaredCanvas'],source['trailingByteLength'])
    if envelope!=(65536,24,4,[100,100],0) or any(f['empty'] or f['pixelMode']!=3 for f in source['frames']):
        raise ValueError(f'{native}: unrecognized companion envelope')
    originals=[CODEC['decode_native_frame'](raw,f) for f in source['frames']]
    flying=model not in BIRDS
    geometry=[flight_windows(stock) if flying else (primary_bbox(stock),None) for stock in originals]
    repeats=FIRST['aliases'](originals)
    art_method=crane if model in BIRDS else loong
    replacements={}
    for i,stock in enumerate(originals):
        direction,phase=divmod(i,6)
        if repeats[i]<i:
            replacements[i]=replacements[repeats[i]]
            continue
        alias=i-12
        west=direction==2
        if west and stock.size==originals[alias].size and stock.tobytes()==ImageOps.mirror(originals[alias]).tobytes():
            replacements[i]=ImageOps.mirror(replacements[alias])
            continue
        angle='east' if west else DIRECTIONS[direction]
        pic=art_method(layers,model,angle,phase,action=='walk')
        pic=ImageOps.mirror(pic) if west else pic
        replacements[i]=flight_pose(pic,stock,geometry[i]) if flying else native_pose(pic,stock,False)
    binary,metadata,frames=CODEC['replace_frames'](raw,replacements)
    rendered_aliases=FIRST['aliases']([pic for _,pic in frames])
    if rendered_aliases!=repeats:
        changed=[(i,old,new) for i,(old,new) in enumerate(zip(repeats,rendered_aliases,strict=True)) if old!=new]
        raise ValueError(f'{native}: native alias changes {changed}')
    if IO['framing'](raw,source['frames'])!=IO['framing'](binary,metadata['frames']):
        raise ValueError(f'{native}: nonpixel data did not round trip')
    contact=Image.new('RGB',(672,460),'#344c3e')
    draw=ImageDraw.Draw(contact)
    folder=HERE/str(model)/action
    inputs=[]
    output=[]
    for i,(slot,pic) in enumerate(frames):
        old,shadow=geometry[i]
        new=primary_bbox(pic)
        if not new or old[0]>new[0] or old[1]>new[1] or old[2]<new[2] or old[3]<new[3]:
            raise ValueError(f'{native} {i}: visible bounds left the native model window')
        alpha=pic.getchannel('A').getextrema()
        if pic.tobytes()==originals[i].tobytes() or alpha[0]!=0 or alpha[1]<244:
            raise ValueError(f'{native} {i}: missing transparent frame or replacement')
        review=Image.new('RGBA',(100,100),'#466653')
        review.alpha_composite(pic,tuple(slot['frameOffset']))
        x,y=(i%6)*112,(i//6)*115
        contact.paste(review,(x+4,y+13))
        draw.text((x+6,y+2),f'{model} {DIRECTIONS[i//6]} {i:02}',fill='#fff2da')
        output.append({'index':i,**IO['png_write'](folder/f'{i:02}.png',pic,check)})
        inputs.append({'index':i,'direction':DIRECTIONS[i//6],'nativeRepeatOf':repeats[i],
                       'sourceSolidBounds':old,'sourceGroundShadowBounds':shadow,
                       'replacementSolidBounds':new,'alphaExtrema':alpha})
    pin={'nativePath':native,'sourceSha256':IO['digest'](raw),'sourcePacked':False,'sourceLoose':True}
    entry={**pin,**IO['write'](folder/Path(native).name,binary,check),'frames':output,
           'contact':IO['png_write'](folder/'contact.png',contact,check)}
    return entry,{**pin,'metadata':source},{'nativePath':native,'frames':inputs}


def build(check):
    icons={int(item['nativePath'].split('/pet')[-1].removesuffix('.img')):item['frames'][0]['derivedFrom']
           for item in IO['read'](ICON_MANIFEST)['items'] if item['nativePath'].startswith('res/uiRes/icon/pet/pet')}
    bank,contract,art_records,originals=[],[],[],{}
    with ZipFile(WORLD['SHARED']['ARCHIVE']) as archive:
        audit=AUDIT['audited_inputs'](archive)
        types=AUDIT['levels'](audit['config/PetCfg.ini'])
        relevant={typ:lv for typ,lv in types.items() if set(lv.values())&set(MODELS)}
        rows={row['modelId']:row for row in AUDIT['world_records'](archive,relevant,{})}
        for model in MODELS:
            own=icons[model]
            exact=original(own['paintedCell'])
            if model in BIRDS:
                angles=(CRANE_ANGLES,CRANE_FEET)
                layers=crane_parts(exact,model)
            else:
                angles=(LOONG_ANGLES,)
                layers=loong_parts(exact,model)
            geometries=[]
            for action,row in zip(('stand','walk'),rows[model]['paths'],strict=True):
                native=f'object/pet/pet{model}_{action}.img'
                if row['nativePath']!=native or tuple(row['sourceSha256ByLane'])!=('loose',):
                    raise ValueError(f'{native}: native routing is shadowed or the registration changed')
                raw=archive.read(AUDIT['PREFIX']+native)
                entry,fixed,geometry=render(raw,model,native,action,layers,check)
                bank.append(entry)
                contract.append(fixed)
                originals[native]=raw
                geometries.append(geometry)
            art_records.append({'modelId':model,'sameModelArt':own['paintedCell'],'provenance':own['provenance'],
                'angleReferences':[IO['record'](ROOT/p) for p in angles],'nativeFrames':geometries,
                'registeredTypeLevels':{t:{lvl:n for lvl,n in v.items() if n==model}
                                        for t,v in relevant.items() if model in v.values()}})
    overlay=HERE/'overlay'
    registry=IO['read'](ROOT/'references/qqtang-item-data/catalog.json')
    inputs=IO['json_write'](overlay/'source-contract.json',{'schemaVersion':1,'sourceArchiveSha256':registry['sourceArchiveSha256'],
        'items':contract},check)
    evidence=IO['json_write'](overlay/'art-evidence.json',{'schemaVersion':1,'items':art_records,'fixedInputs':AUDIT['PINS']},check)
    manifest=overlay/'manifest.json'
    frozen=IO['json_write'](manifest,{'schemaVersion':1,'purpose':__doc__,'sourceContract':inputs,'artEvidence':evidence,'items':bank},check)
    WORLD['exercise'](manifest,frozen,originals,bank,check)
    print(f'{len(bank)} native entries and {sum(len(item["frames"]) for item in bank)} positions verified')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    build(parser.parse_args().check)
