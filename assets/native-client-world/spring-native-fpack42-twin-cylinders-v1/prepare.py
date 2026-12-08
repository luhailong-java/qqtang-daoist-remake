"""Register the illustrated twin wind cylinders as independent mounted cels."""

import argparse
from configparser import ConfigParser
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
W = runpy.run_path(str(HERE.parent/'spring-native-catalog-wing-adornments-cels-v1/prepare.py'))
IO, BACK, SHARED, HALO, FIT, WORLD, FOOT, READER, SHOP, CODEC, CELLS, MASK, LEVELS = (
    W[k] for k in ('IO','BACK','SHARED','HALO','FIT','WORLD','FOOT','READER','SHOP','CODEC','CELLS','MASK','LEVELS')
)
ID = 1556
EXPECTED = {'stand':(24,'50dadd095ba16f8caeac52d3d2887718b86d0214f984e2fd004a19fdef568a78'),
            'walk':(24,'50dadd095ba16f8caeac52d3d2887718b86d0214f984e2fd004a19fdef568a78')}


def hardware(art):
    tube=art.copy(); alpha=Image.new('L',art.size)
    ImageDraw.Draw(alpha).polygon([(17,0),(82,0),(89,33),(76,52),(78,106),(72,127),(78,149),(65,182),(0,182),(0,42)],fill=255)
    tube.putalpha(FIT['ImageChops'].multiply(tube.getchannel('A'),alpha))
    portrait=CELLS['part'](art,(.34,.29,.68,.79))
    return CELLS['TRIM'](tube),portrait


def place_capsule(art,native,direction,limits,row):
    tube,buckle=hardware(art)
    mode=row['pixelMode']; index=row['index']; target=[MASK(native,k) for k in (32,128)]; W,H=native.size
    if direction%2:
        xs=(W*.33,W*.64)
    else:
        xs=(W*.72 if direction==0 else W*.28,)
    top=round(H*.29)
    tail=0
    # Frontal phases share their barrel spread but differ in the tilt of the exhaust housings.
    width,raise_up,gap,fin=.83,3,-2,1.0
    lean=-11 if 6<=index<12 or index in (20,22) else 0
    props=Image.new('RGBA',(W*4,H*4)); draw=ImageDraw.Draw(props)
    for order,center in enumerate(xs):
        if direction in (0,2):
            sign=-1 if direction==0 else 1
        else:
            sign=-1 if order==0 else 1
        x=center+gap*sign
        root_x=x+sign*2; root_y=H*.62
        tip_x=max(3,min(W-4,root_x+sign*W*.29)); tip_y=H*.71
        wing=[(root_x,root_y),(tip_x,tip_y),(tip_x,tip_y+H*.13),(root_x,root_y+H*.15)]
        scaled=[(round(u*4),round(v*4*fin+(1-fin)*root_y*4)) for u,v in wing]
        draw.polygon(scaled,fill='#b04f3c')
        draw.line([*scaled,scaled[0]],fill='#e2a95a',width=7,joint='curve')
        draw.line([scaled[0],scaled[2]],fill='#50aaa6',width=8)
        tip=round((center+gap*sign)*4)
        draw.line((tip,4*3,tip,4*(top+6)),fill='#ab895b',width=5)
        for p in (4,7,10,13,17,21):
            draw.ellipse((tip-4,p*4-2,tip+4,p*4+2),fill='#f0ca78')
        if direction%2:
            draw.line((int(tip_x*4),int(H*.39*4),int(tip_x*4),int(tip_y*4)),fill='#bf9856',width=5)
    composed=props.resize(native.size,Image.Resampling.LANCZOS)
    if direction%2:
        center=FIT['pose_window'](buckle,native.size,(round(W*.35),round(H*.45),round(W*.65),round(H*.86)),2.5)
        if center:composed.alpha_composite(center)
    for order,center in enumerate(xs):
        sign=(-1 if direction==0 else 1) if not direction%2 else (-1 if order==0 else 1)
        x=center+gap*sign
        radius=round((W*.32 if not direction%2 else W*.15)*width)
        box=(max(0,round(x-radius)),top+raise_up,min(W,round(x+radius)),H-tail)
        profile=FIT['transform'](tube,lean*sign,sign>0)
        picture=FIT['pose_window'](profile,native.size,box,3.5)
        if picture:composed.alpha_composite(picture)
    protected=FIT['clear_face_edge'](composed,limits,mode)
    score=FIT['evaluate'](protected,target,limits,mode) if protected is not None else None
    if score is None or score<.48:
        raise ValueError(f'frame {index} independent capsule placement {score or 0:.4f}')
    return protected,{'profile':'separate cylinders, antennae and fins','tubeTilt':lean,'alphaOverlap':round(score,4)}


def build_bank(raw, action, art, actors, depth):
    count,expected = EXPECTED[action]
    if IO['digest'](raw)!=expected:
        raise ValueError(f'fixed {action} bank digest changed')
    meta,_ = CODEC['inspect_native'](raw,metadata_only=True)
    if (meta['declaredCanvas'],meta['directions'],meta['frameCount'],meta['trailingByteLength']) != ([100,100],4,count,0):
        raise ValueError(f'fixed {action} bank framing changed')
    rows=[r for r in meta['frames'] if not r['empty']]
    if len(rows)!=count or {r['pixelMode'] for r in rows}!={3}:
        raise ValueError(f'fixed {action} pixel layout changed')
    stride=count//4
    old={r['index']:CODEC['decode_native_frame'](raw,r) for r in rows}
    alias,links={},{}
    for row in rows:
        i=row['index']; picture=old[i]; opposite=i-2*stride
        duplicate=alias.setdefault((picture.size,picture.tobytes()),i)
        if duplicate!=i:
            root,mirror=links[duplicate][:2]
        elif 2*stride<=i<3*stride and opposite in old and picture.size==old[opposite].size and picture.tobytes()==ImageOps.mirror(old[opposite]).tobytes():
            root,mirror=links[opposite][0],True
        else:
            root,mirror=i,False
        links[i]=(root,mirror,duplicate)
    limits=FIT['alpha_limits'](rows,old,stride,links,actors,depth)
    originals,notes={},{}
    for row in rows:
        i=row['index']
        if links[i][0]!=i:
            continue
        d,beat=divmod(i,stride)
        image,notes[i]=place_capsule(art,old[i],d,limits.get(i,()),row)
        originals[i]=BACK['BACK']['light'](image,beat,d)
    cels={i:ImageOps.mirror(originals[root]) if flip else originals[root] for i,(root,flip,_) in links.items()}
    data,_,decoded=CODEC['replace_frames'](raw,cels)
    read,_=CODEC['inspect_native'](data,metadata_only=True)
    if IO['framing'](raw,rows)!=IO['framing'](data,read['frames']):
        raise ValueError(f'{action} preserved framing differs')
    mapped,opened,report={},{},[]
    for row,image in decoded:
        i=row['index']; root,mirror,duplicate=links[i]
        if opened.setdefault((image.size,image.tobytes()),i)!=duplicate:
            raise ValueError(f'{action} frame {i} reshaped exact reuse')
        if mirror and image.tobytes()!=ImageOps.mirror(mapped[root]).tobytes():
            raise ValueError(f'{action} frame {i} lost eastern mirror')
        masks=[MASK(old[i],k) for k in LEVELS]
        score=BACK['silhouette_score'](masks,image)
        if score<.48 or (i==root and FIT['evaluate'](image,masks,limits.get(root,()),8) is None):
            raise ValueError(f'{action} frame {i} native overlay outside placement bounds')
        mapped[i]=image
        observed=[{'actor':name,'alpha':key,'source':n,
                    'rendered':FIT['ImageChops'].darker(MASK(mapped[root],key),face).histogram()[255]}
                   for name,key,face,n in limits.get(root,())]
        report.append({'index':i,'offset':row['frameOffset'],'reuse':duplicate,'mirrorOf':root if mirror else None,
                       'placement':notes[root],'alphaOverlap':round(score,4),'faceCoverage':observed})
    return data,meta,mapped,report


def build(baseline,check):
    from_file=HERE/'selection.json'
    registry=IO['read'](BACK['CATALOG'])
    item=next(r for r in registry['items'] if r['item_id']==ID)
    if (item['category'],item['resource_id'])!=('fpack',42):
        raise ValueError('fixed twin-cylinder registration changed')
    paths=[f'object/fpack/fpack42_{a}.img' for a in EXPECTED]
    icon='res/uiRes/icon/fpack/fpack42.img'
    icons={r['nativePath']:r for r in IO['read'](W['ICONS'])['items']}
    if baseline:
        have={r['nativePath'].casefold():r['installedSha256'] for r in IO['read'](baseline)['resources']}
        if have.get(icon.casefold())!=icons[icon]['sha256'] or any(p.casefold() in have for p in paths):
            raise ValueError('exact original title or stock route is absent from candidate')
        selection={'baseline':IO['record'](baseline.resolve()),'itemId':ID,'resourceId':42,
                   'iconPath':icon,'iconSha256':icons[icon]['sha256'],'nativePaths':paths}
    else:
        selection=IO['read'](from_file)
    pick=IO['json_write'](from_file,selection,check)
    art,refs=BACK['own_art'](selection,icons)
    actors=SHARED['load_actors'](IO['read'](HALO['SOURCE'])['previewRoleLayers'])
    actual,source,preview,evidence,originals=[],[],[],[],{}
    with ZipFile(SHARED['ARCHIVE']) as archive:
        prefix=SHARED['PREFIX']
        if IO['digest'](archive.read(registry['sourceMember']))!=registry['sourceMemberSha256']:
            raise ValueError('fixed catalog identity changed')
        num=archive.getinfo(prefix+'data/object.pkg').file_size
        packed={r['path'].replace('\\','/').casefold() for r in READER.parse_index(archive.read(prefix+'data/object.idx'),num)['entries']}
        shop=archive.read(SHOP['SHOP']); offers,_=SHOP['shop_routes'](shop)
        if ID not in offers or any(p.casefold() in packed for p in paths):
            raise ValueError('fixed twin-cylinder mount unavailable')
        layer_path=BACK['BACK']['LAYER_PATH']; raw_layers=archive.read(prefix+layer_path)
        config=ConfigParser(interpolation=None); config.read_string(raw_layers.decode('gb18030'))
        for path,action in zip(paths,EXPECTED,strict=True):
            depth={d:{p:config.getint(action,f'{v}_z_{d}') for p,v in W['PARTS']} for d in SHARED['DIRECTIONS']}
            raw=archive.read(prefix+path)
            binary,meta,frames,facts=build_bank(raw,action,art,actors,depth)
            folder=HERE/action
            key={'nativePath':path,'sourceSha256':IO['digest'](raw),'sourceLoose':True,'sourcePacked':False}
            output=IO['write'](folder/Path(path).name,binary,check)
            recorded=[{'index':i,**IO['png_write'](folder/f'{i:02}.png',picture,check)} for i,picture in frames.items()]
            actual.append({**key,**output,'frames':recorded}); source.append({**key,'metadata':meta}); originals[path]=raw
            evidence.append({'nativePath':path,'originalArt':refs,'nativeActionFrameCount':len(frames),'frames':facts})
            preview.append(IO['png_write'](HERE/'preview'/f'{action}.png',FIT['contact']([(ID,meta,frames)],actors,depth),check))
    result=IO['json_write'](HERE/'render-evidence.json',{'selection':pick,'items':evidence,'preview':preview,
                          'mountDepth':{'nativePath':layer_path,'sha256':IO['digest'](raw_layers)}},check)
    contract=IO['json_write'](HERE/'source-contract.json',{'sourceArchiveSha256':registry['sourceArchiveSha256'],'items':source},check)
    manifest=HERE/'manifest.json'
    recorded=IO['json_write'](manifest,{'schemaVersion':1,'purpose':__doc__,'sourceContract':contract,
                              'renderEvidence':result,'items':actual},check)
    print('1556 preserves 24 standing and 24 walking cels')
    return manifest,recorded,originals,actual


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback',type=Path)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    parser.add_argument('--verify-baseline',type=Path)
    args=parser.parse_args(); reference=build(args.from_readback,args.check)
    if args.fixture:
        WORLD['exercise'](*reference,args.check)
    if args.verify_baseline:
        FOOT['verify_baseline'](args.verify_baseline,reference[2])
