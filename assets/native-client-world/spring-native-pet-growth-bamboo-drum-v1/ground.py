"""Render authored ground creatures into their fixed four-direction native banks."""

from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageOps


ROOT=Path(__file__).resolve().parents[3]
STYLE=runpy.run_path(str(ROOT/'assets/native-client-world/spring-native-catalog-pets-articulated-v1/prepare.py'))
FACES=runpy.run_path(str(ROOT/'assets/native-client-world/spring-native-catalog-pets-junior-v1/prepare.py'))
IO,CODEC,WORLD,FIRST,AUDIT=(STYLE[k] for k in ('IO','CODEC','WORLD','FIRST','AUDIT'))
DIRECTIONS=STYLE['DIRECTIONS']
art,shade,outline_line,translated,trim,sized,primary_bbox=(STYLE[k] for k in ('art','shade','outline_line','translated','trim','sized','primary_bbox'))
oval,eye,muzzle=(FACES[k] for k in ('oval','eye','muzzle'))


def source_boxes(cel):
    body=primary_bbox(cel)
    alpha=cel.getchannel('A')
    if not body:
        raise ValueError('Ground creature has no solid native body')
    lower=alpha.crop((0,body[3],cel.width,cel.height))
    shadow=lower.point(lambda v:255 if v>=28 else 0).getbbox()
    if shadow:
        shadow=(shadow[0],body[3]+shadow[1],shadow[2],body[3]+shadow[3])
    return body,shadow


def fit(artwork,original):
    body,shadow=source_boxes(original)
    l,t,r,b=body
    out=Image.new('RGBA',original.size)
    if shadow:
        sx,sy,sr,sb=shadow
        ImageDraw.Draw(out).ellipse((sx,sy,sr-1,sb-1),fill=(27,53,39,79))
    out.alpha_composite(sized(trim(artwork),r-l,b-t),(l,t))
    return out


def bank(folder,model,action,raw,draw_pose,check):
    source,_=CODEC['inspect_native'](raw,metadata_only=True)
    native=f'object/pet/pet{model}_{action}.img'
    if (source['version'],source['frameCount'],source['declaredCanvas'],source['directions'],source['trailingByteLength'])!=(65536,24,[100,100],4,0):
        raise ValueError(f'{native}: changed native image register')
    if any(f['empty'] or f['pixelMode']!=3 for f in source['frames']):
        raise ValueError(f'{native}: unsupported pixel plane')
    stock=[CODEC['decode_native_frame'](raw,f) for f in source['frames']]
    rank=FIRST['aliases'](stock)
    drawings={}
    for i,source_image in enumerate(stock):
        direction,phase=divmod(i,6)
        if rank[i]<i:
            drawings[i]=drawings[rank[i]]
            continue
        mate=i-12
        west=direction==2
        if west and source_image.size==stock[mate].size and ImageOps.mirror(stock[mate]).tobytes()==source_image.tobytes():
            drawings[i]=ImageOps.mirror(drawings[mate])
            continue
        pose=draw_pose(model,'east' if west else DIRECTIONS[direction],phase,action=='walk')
        drawings[i]=fit(ImageOps.mirror(pose) if west else pose,source_image)
    payload,metadata,decoded=CODEC['replace_frames'](raw,drawings)
    actual=FIRST['aliases']([image for _,image in decoded])
    if actual!=rank or IO['framing'](raw,source['frames'])!=IO['framing'](payload,metadata['frames']):
        raise ValueError(f'{native}: native repeat positions or nonpixel fields changed: {[i for i,v in enumerate(actual) if v!=rank[i]]}')
    destination=folder/str(model)/action
    contact=Image.new('RGB',(672,460),'#334e3f')
    labels=ImageDraw.Draw(contact)
    image_records,frame_positions=[],[]
    for i,(f,image) in enumerate(decoded):
        old,shade_bounds=source_boxes(stock[i])
        body=primary_bbox(image)
        alpha=image.getchannel('A').getextrema()
        if not body or body[0]<old[0] or body[1]<old[1] or body[2]>old[2] or body[3]>old[3] or alpha!=(0,255):
            raise ValueError(f'{native} position {i}: invalid alpha or body limits')
        if image.tobytes()==stock[i].tobytes():
            raise ValueError(f'{native} position {i}: stock art was retained')
        image_records.append({'index':i,**IO['png_write'](destination/f'{i:02}.png',image,check)})
        frame_positions.append({'index':i,'direction':DIRECTIONS[i//6],'repeatOf':rank[i],
                                'sourceBounds':old,'replacementBounds':body,'sourceShadowBounds':shade_bounds,
                                'nativeFrameOffset':f['frameOffset']})
        pane=Image.new('RGBA',(100,100),'#446650')
        pane.alpha_composite(image,tuple(f['frameOffset']))
        x,y=(i%6)*112,(i//6)*115
        contact.paste(pane,(x+4,y+13))
        labels.text((x+5,y+2),f'{model} {DIRECTIONS[i//6]} {i:02}',fill='#fff5df')
    opening={'nativePath':native,'sourceSha256':IO['digest'](raw),'sourcePacked':False,'sourceLoose':True}
    active={**opening,**IO['write'](destination/Path(native).name,payload,check),'frames':image_records,
            'contact':IO['png_write'](destination/'contact.png',contact,check)}
    return active,{**opening,'metadata':source},{'nativePath':native,'frames':frame_positions}


def build(folder,subject,route,painting,refs,check):
    types,seed,adult=route
    rows,source_contract,frames,originals=[],[],[],{}
    with ZipFile(WORLD['SHARED']['ARCHIVE']) as archive:
        level_data=AUDIT['levels'](AUDIT['audited_inputs'](archive)['config/PetCfg.ini'])
        registered={p:lv for p,lv in level_data.items() if lv.get(4)==seed or lv.get(7)==adult}
        if registered!={p:{1:100,4:seed,7:adult} for p in types}:
            raise ValueError('Underlying fixed type sequence changed')
        resolved={r['modelId']:r for r in AUDIT['world_records'](archive,registered,{})}
        for model in (seed,adult):
            for action,entry in zip(('stand','walk'),resolved[model]['paths'],strict=True):
                native=f'object/pet/pet{model}_{action}.img'
                if entry['nativePath']!=native or tuple(entry['sourceSha256ByLane'])!=('loose',):
                    raise ValueError(f'{native}: expected unshadowed original route')
                raw=archive.read(AUDIT['PREFIX']+native)
                row,source,evidence=bank(folder,model,action,raw,painting,check)
                rows.append(row)
                source_contract.append(source)
                frames.append(evidence)
                originals[native]=raw
    target=folder/'overlay'
    stock=IO['read'](ROOT/'references/qqtang-item-data/catalog.json')
    original=IO['json_write'](target/'source-contract.json',{'schemaVersion':1,'sourceArchiveSha256':stock['sourceArchiveSha256'],
        'items':source_contract},check)
    art_evidence=IO['json_write'](target/'art-evidence.json',{'schemaVersion':1,'originalConcept':subject,
        'registeredPetTypes':registered,'fixedConfiguration':AUDIT['PINS'],
        'actualProjectReferences':{role:IO['record'](ROOT/p) for role,p in refs.items()},
        'historicalItemIdentityClaimed':False,'groundMotion':True,'banks':frames},check)
    manifest=target/'manifest.json'
    record=IO['json_write'](manifest,{'schemaVersion':1,'purpose':subject,'sourceContract':original,
        'artEvidence':art_evidence,'items':rows},check)
    WORLD['exercise'](manifest,record,originals,rows,check)
    print(f'{subject}: {len(rows)} banks with {sum(len(row["frames"]) for row in rows)} native slots')
