"""Author a new tea-mist spirit for the verified Pet25014 growth pair."""

import argparse
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageOps


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
STYLE=runpy.run_path(str(HERE.parent/'spring-native-catalog-pets-articulated-v1/prepare.py'))
BODY=runpy.run_path(str(HERE.parent/'spring-native-catalog-pets-junior-v1/prepare.py'))
IO,CODEC,WORLD,FIRST,AUDIT=(STYLE[k] for k in ('IO','CODEC','WORLD','FIRST','AUDIT'))
art,shade,trim,sized,outline_line,translated=(STYLE[k] for k in ('art','shade','trim','sized','outline_line','translated'))
oval,eye=(BODY[k] for k in ('oval','eye'))
DIRECTIONS=STYLE['DIRECTIONS']
ORIGINALS={
    'glazeAndTurn':'assets/creatures/spring-native-teacup-bronze-bell-role71-v1/teacup/native-contact.png',
    'lampAndJade':'assets/characters/motion-generated/transformations/avatar-45-cloud-lantern-spirit/qa/master-ivory.jpg',
}
GLAZE=('#82b9aa','#fff0cd','#609483')
JDEEP='#2d766f'
JADE='#60ac98'
JADELIGHT='#98d4ae'
GOLD='#cfaa66'
EDGE='#568c81'
PHASES=(0,8,15,-3,-11,-5)


def leaf(pic,x,y,lean,c,edge):
    points=translated([(0,15),(-22,8),(-29,-12),(-9,-13),(11,0),(31+lean,-18),(35+lean,4),(21,15)],x,y)
    shade(pic,points,c,JADELIGHT,edge,poly=True)
    pen=ImageDraw.Draw(pic)
    pen.line([(x,y+11),(x-12,y-3),(x-22,y-8)],fill='#d3e4a8',width=4)
    pen.line([(x,y+11),(x+19,y+1),(x+29+lean,y-10)],fill='#cfdeb4',width=3)


def lamp(pic,phase,moving):
    def draw(p):
        body=[(58,86),(69,64),(166,64),(180,87),(173,147),(156,169),(83,169),(62,147)]
        shade(p,body,'#d49750','#ffeab4','#9d6445',poly=True)
        halo=ImageDraw.Draw(p)
        halo.line([(91,68),(83,96),(85,137),(96,165)],fill='#cd9154',width=5,joint='curve')
        halo.line([(149,68),(158,95),(158,138),(146,165)],fill='#cd9154',width=5,joint='curve')
        shade(p,[(48,72),(63,50),(176,50),(190,73),(172,84),(66,84)],JDEEP,JADELIGHT,EDGE,poly=True)
        shade(p,[(69,164),(167,164),(167,175),(149,184),(88,184),(69,176)],JDEEP,JADELIGHT,EDGE,poly=True)
        oval(p,(118,47),(39,32),('#699c78','#dbe8b2',EDGE))
        leaf(p,118,117,0,'#91af79','#829d68')
        shade(p,[(115,176),(121,176),(132,205),(108,205)],'#c37757','#e2a66a','#a87850',poly=True)
    draw(pic)
    # Rotation is confined to the upper registered component.
    angle=PHASES[phase]*(1.1 if moving else .55)
    return pic.rotate(angle,resample=Image.Resampling.BICUBIC,center=(118,112))


def tea_body(mature,angle,phase,moving):
    pic=art()
    side=angle=='east'
    back=angle=='north'
    s=PHASES[phase]
    turn=s if moving else round(s*.6)
    x=113 if side else 121
    pen=ImageDraw.Draw(pic)
    if side:
        handle=(41,108,111,184) if mature else (54,133,113,190)
        pen.ellipse(handle,outline=EDGE,width=19)
        pen.ellipse((handle[0]+3,handle[1]+3,handle[2]-3,handle[3]-3),outline=GOLD if mature else JADE,width=10)
        spout=[(155,135),(176,134),(190,118),(194,104),(223,103),(220,128),(206,153),(180,169),(157,178)]
        if not mature:
            spout=[(152,154),(176,149),(193,125),(218,127),(209,162),(192,177),(154,189)]
        shade(pic,spout,*GLAZE,poly=True)
        pen=ImageDraw.Draw(pic)
        pen.line((197 if mature else 193,107 if mature else 131,221 if mature else 215,105 if mature else 130),fill=JDEEP,width=4)
    elif back:
        pen.arc((38,108,102,184),93,266,fill=EDGE,width=14)
        pen.arc((143,108,208,184),-88,88,fill=EDGE,width=14)
        pen.arc((42,112,102,181),94,257,fill=JADELIGHT,width=6)
        pen.arc((143,112,203,180),-81,81,fill=JADELIGHT,width=6)
    if mature:
        bowl=[(61,97),(181,97),(193,124),(196,154),(185,192),(157,218),(88,218),(58,197),(45,158),(47,130)]
        shade(pic,bowl,*GLAZE,poly=True)
        oval(pic,(x,209),(118,37),(JDEEP,JADELIGHT,EDGE))
        oval(pic,(x,113),(140,56),(JDEEP,JADELIGHT,EDGE))
        oval(pic,(x,103),(109,33),('#367b6e','#d3e2a2',EDGE))
        oval(pic,(x,98),(47,21),('#346c65','#7eb49a',EDGE))
    else:
        oval(pic,(x,161),(133,100),GLAZE)
        oval(pic,(x,209),(71,18),(JADE,JADELIGHT,EDGE))
        oval(pic,(x,119),(102,38),(JDEEP,JADELIGHT,EDGE))
        oval(pic,(x,114),(83,25),('#4a8d79','#bacd8d',EDGE))
        leaf(pic,x,102,turn,'#6f9d74',EDGE)
        steam=[(x+2,99),(x-9+turn,84),(x-5+turn,69),(x+13+turn,57),(x+23+turn,44),(x+18+turn,30)]
        outline_line(pic,steam,'#dcecb9','#76a595',8)
    pen=ImageDraw.Draw(pic)
    base=(61,155,184,210) if mature else (62,162,173,208)
    pen.arc(base,16,162,fill='#86ae87',width=7)
    pen.arc((base[0],base[1]-4,base[2],base[3]-2),20,156,fill='#dcce8c',width=3)
    if back:
        leaf(pic,119 if not side else 143,169,turn//3,'#78b397','#638e79')
        pen.arc((102,153,134,189),22,271,fill=JDEEP,width=4)
    else:
        close=phase==3 and not moving
        xeyes=[148] if side else [96,146]
        for px in xeyes:
            eye(pic,px,150,'#416d5a',close)
        mx=163 if side else 121
        pen.arc((mx-11,151,mx+12,172),21,159,fill='#537960',width=4)
        for px in ([150] if side else [85,158]):
            oval(pic,(px,168),(22,10),('#deb7a3','#ffd6ac','#dcb2a0'))
    if mature:
        seal_x=145 if side else 120
        seal=[(seal_x,173),(seal_x+13,184),(seal_x,196),(seal_x-13,184)]
        shade(pic,seal,'#9c784d','#e5c67a','#998355',poly=True)
        oval(pic,(seal_x,184),(7,7),('#6c9278','#b4d8a5','#7b9e81'))
    return pic


def source_windows(model,stock):
    alpha=stock.getchannel('A')
    w,h=stock.size
    solid=alpha.point(lambda v:255 if v>=136 else 0)
    outer=solid.getbbox()
    if not outer:
        raise ValueError('Native hovering pet has a blank body')
    bottom=outer[3]
    low=alpha.crop((0,bottom,w,h)).point(lambda v:255 if v>=32 else 0).getbbox()
    ground=None if low is None else (low[0],bottom+low[1],low[2],bottom+low[3])
    if model==27:
        return outer,ground,None,None
    row_widths=[sum(v!=0 for v in solid.crop((0,y,w,y+1)).tobytes()) for y in range(h)]
    neck=[y for y in range(14,27) if 0<row_widths[y]<=4]
    if not neck:
        raise ValueError('The adult native lamp neck was not distinct')
    cut0,cut1=min(neck),max(neck)+1
    upper=solid.crop((0,0,w,cut0)).getbbox()
    lower=solid.crop((0,cut1,w,bottom)).getbbox()
    if upper is None or lower is None or lower[3]-lower[1]<18 or upper[3]-upper[1]<10:
        raise ValueError('Adult lamp and bowl windows are unresolved')
    return outer,ground,upper,(lower[0],cut1+lower[1],lower[2],cut1+lower[3])


def put_fitted(out,painting,window):
    l,t,r,b=window
    out.alpha_composite(sized(trim(painting),r-l,b-t),(l,t))


def scene(model,stock,angle,phase,moving,mirror=False):
    result=Image.new('RGBA',stock.size)
    outer,ground,upper,lower=source_windows(model,stock)
    paint=tea_body(model==28,angle,phase,moving)
    if mirror:
        paint=ImageOps.mirror(paint)
    if ground:
        l,t,r,b=ground
        ImageDraw.Draw(result).ellipse((l,t,r-1,b-1),fill=(27,54,40,86))
    if model==27:
        put_fitted(result,paint,outer)
    else:
        stem=ImageDraw.Draw(result)
        start=(round((upper[0]+upper[2])/2),upper[3]-1)
        finish=(round((lower[0]+lower[2])/2),lower[1]+1)
        waist=((start[0]+finish[0])//2+(1 if phase in (1,2) else -1),round((start[1]+finish[1])/2))
        stem.line([start,waist,finish],fill=(128,172,142,216),width=1)
        put_fitted(result,paint,lower)
        glow=lamp(art(),phase,moving)
        put_fitted(result,ImageOps.mirror(glow) if mirror else glow,upper)
    return result


def bank(raw,name,model,action,check):
    source,_=CODEC['inspect_native'](raw,metadata_only=True)
    if (source['version'],source['frameCount'],source['directions'],source['declaredCanvas'],source['trailingByteLength'])!=(65536,24,4,[100,100],0):
        raise ValueError(f'{name}: unsupported image register')
    if any(f['empty'] or f['pixelMode']!=3 for f in source['frames']):
        raise ValueError(f'{name}: unexpected pixel mode')
    stock=[CODEC['decode_native_frame'](raw,f) for f in source['frames']]
    repetition=FIRST['aliases'](stock)
    replacements={}
    for i,old in enumerate(stock):
        direction,phase=divmod(i,6)
        if repetition[i]<i:
            replacements[i]=replacements[repetition[i]]
            continue
        peer=i-12
        if direction==2 and old.size==stock[peer].size and ImageOps.mirror(stock[peer]).tobytes()==old.tobytes():
            replacements[i]=ImageOps.mirror(replacements[peer])
            continue
        art_angle='east' if direction==2 else DIRECTIONS[direction]
        replacements[i]=scene(model,old,art_angle,phase,action=='walk',mirror=direction==2)
    payload,metadata,frames=CODEC['replace_frames'](raw,replacements)
    if IO['framing'](raw,source['frames'])!=IO['framing'](payload,metadata['frames']):
        raise ValueError(f'{name}: changed nonpixel data')
    actual=FIRST['aliases']([p for _,p in frames])
    if repetition!=actual:
        raise ValueError(f'{name}: unexpected repeats {[i for i,v in enumerate(actual) if repetition[i]!=v]}')
    out=HERE/str(model)/action
    graph=Image.new('RGB',(672,460),'#304939')
    label=ImageDraw.Draw(graph)
    images,details=[],[]
    for i,(f,pic) in enumerate(frames):
        bounds,shade_rect,upper,lower=source_windows(model,stock[i])
        alpha=pic.getchannel('A')
        solid=alpha.point(lambda v:255 if v>=136 else 0)
        new=solid.getbbox()
        if not new or new[0]<bounds[0] or new[1]<bounds[1] or new[2]>bounds[2] or new[3]>bounds[3] or alpha.getextrema()!=(0,255):
            raise ValueError(f'{name} frame {i}: visible footprint left its original envelope')
        if shade_rect and (not alpha.crop(shade_rect).getbbox() or solid.crop(shade_rect).getbbox()):
            raise ValueError(f'{name} frame {i}: lost separation between body and shadow')
        if upper and (not solid.crop(upper).getbbox() or not solid.crop(lower).getbbox()):
            raise ValueError(f'{name} frame {i}: erased lamp or vessel art')
        if pic.tobytes()==stock[i].tobytes():
            raise ValueError(f'{name} frame {i}: stock art remained')
        images.append({'index':i,**IO['png_write'](out/f'{i:02}.png',pic,check)})
        details.append({'index':i,'direction':DIRECTIONS[i//6],'repeatOf':repetition[i],
                        'sourceBodyBounds':bounds,'replacementBodyBounds':new,'groundShadowBounds':shade_rect,
                        'sourceLampBounds':upper,'sourceVesselBounds':lower,'nativeOffset':f['frameOffset']})
        pane=Image.new('RGBA',(100,100),'#426250')
        pane.alpha_composite(pic,tuple(f['frameOffset']))
        x,y=i%6*112,i//6*115
        graph.paste(pane,(x+4,y+13))
        label.text((x+5,y+2),f'{model} {DIRECTIONS[i//6]} {i:02}',fill='#fff3dc')
    pin={'nativePath':name,'sourceSha256':IO['digest'](raw),'sourcePacked':False,'sourceLoose':True}
    item={**pin,**IO['write'](out/Path(name).name,payload,check),'frames':images,
          'contact':IO['png_write'](out/'contact.png',graph,check)}
    return item,{**pin,'metadata':source},{'nativePath':name,'frames':details}


def build(check):
    items,originals,contracts,paint=[],{},[],[]
    with ZipFile(WORLD['SHARED']['ARCHIVE']) as archive:
        cfg=AUDIT['audited_inputs'](archive)
        levels=AUDIT['levels'](cfg['config/PetCfg.ini'])
        relation={p:lv for p,lv in levels.items() if lv.get(4)==27 or lv.get(7)==28}
        if relation!={25014:{1:100,4:27,7:28}}:
            raise ValueError('Fixed Pet25014 growth identity differs')
        routes={r['modelId']:r for r in AUDIT['world_records'](archive,relation,{})}
        for model in (27,28):
            for action,row in zip(('stand','walk'),routes[model]['paths'],strict=True):
                name=f'object/pet/pet{model}_{action}.img'
                if row['nativePath']!=name or tuple(row['sourceSha256ByLane'])!=('loose',):
                    raise ValueError(f'{name}: unrecognized or shadowed resource lane')
                raw=archive.read(AUDIT['PREFIX']+name)
                item,contract,details=bank(raw,name,model,action,check)
                originals[name]=raw
                items.append(item)
                contracts.append(contract)
                paint.append(details)
    output=HERE/'overlay'
    registry=IO['read'](ROOT/'references/qqtang-item-data/catalog.json')
    pinned=IO['json_write'](output/'source-contract.json',{'schemaVersion':1,
        'sourceArchiveSha256':registry['sourceArchiveSha256'],'items':contracts},check)
    render=IO['json_write'](output/'art-evidence.json',{'schemaVersion':1,'registeredTypeLevels':relation,
        'fixedLookupSources':AUDIT['PINS'],'subject':'new project-defined tea-mist species',
        'projectStyleReferences':{name:IO['record'](ROOT/path) for name,path in ORIGINALS.items()},
        'originalConceptByLevel':{4:'sprouting glazed tea seed',7:'jade tea brazier with an upper tea lantern'},
        'historicalItemIdentityClaimed':False,'renderedByNativePath':paint},check)
    manifest=output/'manifest.json'
    record=IO['json_write'](manifest,{'schemaVersion':1,'purpose':__doc__,'sourceContract':pinned,
        'artEvidence':render,'items':items},check)
    WORLD['exercise'](manifest,record,originals,items,check)
    print('Pet25014: four native banks, 96 positions verified')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--check',action='store_true')
    build(cli.parse_args().check)
