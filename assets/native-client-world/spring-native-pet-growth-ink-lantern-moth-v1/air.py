"""Render independently painted pet flight poses against four native banks."""

from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageOps


ROOT=Path(__file__).resolve().parents[3]
STYLE=runpy.run_path(str(ROOT/'assets/native-client-world/spring-native-catalog-pets-articulated-v1/prepare.py'))
ART=runpy.run_path(str(ROOT/'assets/native-client-world/spring-native-catalog-pets-junior-v1/prepare.py'))
IO,CODEC,WORLD,FIRST,AUDIT=(STYLE[k] for k in ('IO','CODEC','WORLD','FIRST','AUDIT'))
DIRECTIONS=STYLE['DIRECTIONS']
art,shade,translated,outline_line,trim,sized=(STYLE[k] for k in ('art','shade','translated','outline_line','trim','sized'))
oval,eye,muzzle=(ART[k] for k in ('oval','eye','muzzle'))


def windows(model,original):
    alpha=original.getchannel('A')
    solid=alpha.point(lambda n:255 if n>=136 else 0)
    if model==48:
        bounds=solid.getbbox()
        if bounds is None:
            raise ValueError('Adult cloud body is empty')
        return bounds,None
    width,height=original.size
    rows=[alpha.crop((0,y,width,y+1)).getextrema()[1] for y in range(height)]
    gap=next((y for y in range(24,height-2) if rows[y]<32 and max(rows[y+1:],default=0)>=35),None)
    if gap is None:
        raise ValueError(f'Model {model} is missing a detached ground shadow')
    shadow=alpha.crop((0,gap,width,height)).point(lambda v:255 if v>=35 else 0).getbbox()
    body=solid.crop((0,0,width,gap)).getbbox()
    if body is None or shadow is None:
        raise ValueError('Source body or shadow geometry is blank')
    return body,(shadow[0],gap+shadow[1],shadow[2],gap+shadow[3])


def fit(model,design,original):
    body,shadow=windows(model,original)
    x,y,r,b=body
    out=Image.new('RGBA',original.size)
    if shadow:
        l,t,sr,sb=shadow
        pen=ImageDraw.Draw(out)
        pen.ellipse((l,t,sr-1,sb-1),fill=(47,70,49,65))
        if sr-l>=7 and sb-t>=5:
            pen.ellipse((l+2,t+1,sr-3,sb-2),fill=(28,50,41,103))
    out.alpha_composite(sized(trim(design),r-x,b-y),(x,y))
    return out


def bank(scope,model,action,raw,draw_pose,check):
    native=f'object/pet/pet{model}_{action}.img'
    info,_=CODEC['inspect_native'](raw,metadata_only=True)
    version,mode=(65536,3) if model<47 else (65537,8)
    if (info['version'],info['frameCount'],info['directions'],info['declaredCanvas'],info['trailingByteLength'])!=(version,24,4,[100,100],0):
        raise ValueError(f'{native}: unexpected native flight envelope')
    if any(f['empty'] or f['pixelMode']!=mode for f in info['frames']):
        raise ValueError(f'{native}: unexpected native pixel plane')
    originals=[CODEC['decode_native_frame'](raw,f) for f in info['frames']]
    repeats=FIRST['aliases'](originals)
    images={}
    for i,src in enumerate(originals):
        d,phase=divmod(i,6)
        if repeats[i]<i:
            images[i]=images[repeats[i]]
            continue
        west=d==2
        if west and src.size==originals[i-12].size and src.tobytes()==ImageOps.mirror(originals[i-12]).tobytes():
            images[i]=ImageOps.mirror(images[i-12])
            continue
        authored=draw_pose(model,'east' if west else DIRECTIONS[d],phase,action=='walk')
        images[i]=fit(model,ImageOps.mirror(authored) if west else authored,src)
    replaced,check_info,decoded=CODEC['replace_frames'](raw,images)
    acts=FIRST['aliases']([image for _,image in decoded])
    if acts!=repeats:
        raise ValueError(f'{native}: source repeat positions changed {[i for i,v in enumerate(acts) if v!=repeats[i]]}')
    if IO['framing'](raw,info['frames'])!=IO['framing'](replaced,check_info['frames']):
        raise ValueError(f'{native}: nonpixel information changed')
    folder=scope/str(model)/action
    sheet=Image.new('RGB',(672,460),'#334b3e')
    label=ImageDraw.Draw(sheet)
    outputs,proof=[],[]
    for i,(f,image) in enumerate(decoded):
        source,ground=windows(model,originals[i])
        alpha=image.getchannel('A')
        solid=alpha.point(lambda n:255 if n>=136 else 0)
        bounds=solid.getbbox()
        if not bounds or bounds[0]<source[0] or bounds[1]<source[1] or bounds[2]>source[2] or bounds[3]>source[3]:
            raise ValueError(f'{native} frame {i}: physical visible window shifted')
        if alpha.getextrema()!=(0,255) or image.tobytes()==originals[i].tobytes():
            raise ValueError(f'{native} frame {i}: original art or invalid opacity remained')
        if ground and (not alpha.crop(ground).getbbox() or solid.crop(ground).getbbox()):
            raise ValueError(f'{native} frame {i}: missing separately registered ground shadow')
        outputs.append({'index':i,**IO['png_write'](folder/f'{i:02}.png',image,check)})
        proof.append({'index':i,'direction':DIRECTIONS[i//6],'sourceBodyBounds':source,'replacementBodyBounds':bounds,
                      'groundShadowBounds':ground,'repeatOf':repeats[i],'nativeFrameOffset':f['frameOffset']})
        pane=Image.new('RGBA',(100,100),'#426451')
        pane.alpha_composite(image,tuple(f['frameOffset']))
        x,y=i%6*112,i//6*115
        sheet.paste(pane,(x+4,y+13))
        label.text((x+5,y+3),f'{model} {DIRECTIONS[i//6]} {i:02}',fill='#fff5dd')
    pin={'nativePath':native,'sourceSha256':IO['digest'](raw),'sourcePacked':False,'sourceLoose':True}
    item={**pin,**IO['write'](folder/Path(native).name,replaced,check),'frames':outputs,
          'contact':IO['png_write'](folder/'contact.png',sheet,check)}
    return item,{**pin,'metadata':info},{'nativePath':native,'frames':proof}


def build(scope,title,route,draw_pose,refs,check):
    pet,juvenile,adult=route
    items,source,poses,originals=[],[],[],{}
    with ZipFile(WORLD['SHARED']['ARCHIVE']) as archive:
        config=AUDIT['levels'](AUDIT['audited_inputs'](archive)['config/PetCfg.ini'])
        same={p:lv for p,lv in config.items() if lv.get(4)==juvenile or lv.get(7)==adult}
        if same!={pet:{1:100,4:juvenile,7:adult}}:
            raise ValueError('Fixed growth identity changed')
        by_model={r['modelId']:r for r in AUDIT['world_records'](archive,same,{})}
        for model in (juvenile,adult):
            for action,entry in zip(('stand','walk'),by_model[model]['paths'],strict=True):
                name=f'object/pet/pet{model}_{action}.img'
                if name!=entry['nativePath'] or tuple(entry['sourceSha256ByLane'])!=('loose',):
                    raise ValueError(f'{name}: unexpected packed or redirected source')
                raw=archive.read(AUDIT['PREFIX']+name)
                row,contract,positions=bank(scope,model,action,raw,draw_pose,check)
                items.append(row)
                source.append(contract)
                poses.append(positions)
                originals[name]=raw
    output=scope/'overlay'
    archive_record=IO['read'](ROOT/'references/qqtang-item-data/catalog.json')
    frozen=IO['json_write'](output/'source-contract.json',{'schemaVersion':1,'sourceArchiveSha256':archive_record['sourceArchiveSha256'],
        'items':source},check)
    evidence=IO['json_write'](output/'art-evidence.json',{'schemaVersion':1,'newWorldIdentity':title,'registeredPetTypes':same,
        'fixedSources':AUDIT['PINS'],'existingStyleReferences':{n:IO['record'](ROOT/path) for n,path in refs.items()},
        'historicalItemIdentityClaimed':False,'flight':True,'banks':poses},check)
    manifest=output/'manifest.json'
    record=IO['json_write'](manifest,{'schemaVersion':1,'purpose':title,'sourceContract':frozen,'artEvidence':evidence,'items':items},check)
    WORLD['exercise'](manifest,record,originals,items,check)
    print(f'{title}: {len(items)} banks with 96 native positions')
