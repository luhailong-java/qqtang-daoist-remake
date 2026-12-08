"""Lay out new BGRA growth poses inside registered four-direction native windows."""

from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageOps


ROOT=Path(__file__).resolve().parents[3]
STAGE=runpy.run_path(str(ROOT/'assets/native-client-world/spring-native-pet-growth-bamboo-drum-v1/ground.py'))
IO,CODEC,WORLD,FIRST,AUDIT=(STAGE[k] for k in ('IO','CODEC','WORLD','FIRST','AUDIT'))
DIRECTIONS=STAGE['DIRECTIONS']
art,shade,outline_line,translated,trim,sized,primary_bbox,oval,eye,muzzle=(
    STAGE[k] for k in ('art','shade','outline_line','translated','trim','sized','primary_bbox','oval','eye','muzzle'))
source_boxes,fit=(STAGE[k] for k in ('source_boxes','fit'))


def render(scope,model,action,raw,pose,check):
    native=f'object/pet/pet{model}_{action}.img'
    head,_=CODEC['inspect_native'](raw,metadata_only=True)
    if (head['version'],head['frameCount'],head['directions'],head['declaredCanvas'],head['trailingByteLength'])!=(65537,24,4,[100,100],0):
        raise ValueError(f'{native}: fixed BGRA animation header differs')
    if any(f['empty'] or f['pixelMode']!=8 for f in head['frames']):
        raise ValueError(f'{native}: unsupported registered frame plane')
    originals=[CODEC['decode_native_frame'](raw,f) for f in head['frames']]
    repeats=FIRST['aliases'](originals)
    frames={}
    for i,old in enumerate(originals):
        d,phase=divmod(i,6)
        if repeats[i]<i:
            frames[i]=frames[repeats[i]]
            continue
        west=d==2
        other=i-12
        if west and old.size==originals[other].size and old.tobytes()==ImageOps.mirror(originals[other]).tobytes():
            frames[i]=ImageOps.mirror(frames[other])
            continue
        new=pose(model,'east' if west else DIRECTIONS[d],phase,action=='walk',old.size)
        frames[i]=fit(ImageOps.mirror(new) if west else new,old)
    binary,baked,returned=CODEC['replace_frames'](raw,frames)
    after_repeat=FIRST['aliases']([image for _,image in returned])
    if after_repeat!=repeats or IO['framing'](raw,head['frames'])!=IO['framing'](binary,baked['frames']):
        raise ValueError(f'{native}: frame repeat relationship or header changed {[(i,e) for i,e in enumerate(after_repeat) if e!=repeats[i]]}')
    destination=scope/str(model)/action
    sheet=Image.new('RGB',(672,460),'#304b3d')
    label=ImageDraw.Draw(sheet)
    out,records=[],[]
    for i,(f,image) in enumerate(returned):
        solid,ground=source_boxes(originals[i])
        after=primary_bbox(image)
        alpha=image.getchannel('A')
        if not after or after[0]<solid[0] or after[1]<solid[1] or after[2]>solid[2] or after[3]>solid[3]:
            raise ValueError(f'{native} {i}: authored silhouette escaped the native body window')
        if alpha.getextrema()!=(0,255) or image.tobytes()==originals[i].tobytes():
            raise ValueError(f'{native} {i}: original art retained or missing opacity')
        if ground and not 0<alpha.crop(ground).getextrema()[1]<136:
            raise ValueError(f'{native} {i}: body obstructs the low-alpha shadow')
        out.append({'index':i,**IO['png_write'](destination/f'{i:02}.png',image,check)})
        records.append({'index':i,'direction':DIRECTIONS[i//6],'nativeRepeatOf':repeats[i],
                        'sourceBodyBounds':solid,'replacementBodyBounds':after,'shadowBounds':ground,
                        'nativeFrameOffset':f['frameOffset']})
        pane=Image.new('RGBA',(100,100),'#446754')
        pane.alpha_composite(image,tuple(f['frameOffset']))
        x,y=(i%6)*112,(i//6)*115
        sheet.paste(pane,(x+4,y+13))
        label.text((x+5,y+2),f'{model} {DIRECTIONS[i//6]} {i:02}',fill='#fff1d8')
    pin={'nativePath':native,'sourceSha256':IO['digest'](raw),'sourcePacked':False,'sourceLoose':True}
    entry={**pin,**IO['write'](destination/Path(native).name,binary,check),'frames':out,
           'contact':IO['png_write'](destination/'contact.png',sheet,check)}
    return entry,{**pin,'metadata':head},{'nativePath':native,'frames':records}


def build(scope,concept,route,styles,pose,check):
    pet,small,large=route
    assets,contract,drawings,originals=[],[],[],{}
    with ZipFile(WORLD['SHARED']['ARCHIVE']) as archive:
        records=AUDIT['levels'](AUDIT['audited_inputs'](archive)['config/PetCfg.ini'])
        match={n:r for n,r in records.items() if r.get(4)==small or r.get(7)==large}
        if match!={pet:{1:100,4:small,7:large}}:
            raise ValueError('Fixed type lineage changed')
        models={r['modelId']:r for r in AUDIT['world_records'](archive,match,{})}
        for model in (small,large):
            for action,folder in zip(('stand','walk'),models[model]['paths'],strict=True):
                native=f'object/pet/pet{model}_{action}.img'
                if folder['nativePath']!=native or tuple(folder['sourceSha256ByLane'])!=('loose',):
                    raise ValueError(f'{native}: changed storage lane')
                raw=archive.read(AUDIT['PREFIX']+native)
                built,source,art_proof=render(scope,model,action,raw,pose,check)
                assets.append(built)
                contract.append(source)
                drawings.append(art_proof)
                originals[native]=raw
    overlay=scope/'overlay'
    source_catalog=IO['read'](ROOT/'references/qqtang-item-data/catalog.json')
    origin=IO['json_write'](overlay/'source-contract.json',{'schemaVersion':1,
        'sourceArchiveSha256':source_catalog['sourceArchiveSha256'],'items':contract},check)
    provenance=IO['json_write'](overlay/'art-evidence.json',{'schemaVersion':1,'newWorldIdentity':concept,
        'registeredPetTypes':match,'configurationSources':AUDIT['PINS'],'actualOriginalStyleReferences':{
            role:IO['record'](ROOT/path) for role,path in styles.items()},'historicalItemIdentityClaimed':False,
        'replacementFrames':drawings},check)
    path=overlay/'manifest.json'
    manifest=IO['json_write'](path,{'schemaVersion':1,'purpose':concept,'sourceContract':origin,
        'artEvidence':provenance,'items':assets},check)
    WORLD['exercise'](path,manifest,originals,assets,check)
    print(f'{concept}: {len(assets)} banks, 96 registered positions')
