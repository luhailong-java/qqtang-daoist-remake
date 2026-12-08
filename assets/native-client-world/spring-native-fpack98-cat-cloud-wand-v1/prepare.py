"""Register separately drawn golden sparks around the original cat-cloud wand."""

import argparse
from configparser import ConfigParser
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageFilter, ImageOps


HERE = Path(__file__).resolve().parent
W = runpy.run_path(str(HERE.parent/'spring-native-catalog-wing-adornments-cels-v1/prepare.py'))
IO, BACK, SHARED, HALO, FIT, WORLD, FOOT, READER, SHOP, CODEC, CELLS, MASK, LEVELS = (
    W[k] for k in ('IO','BACK','SHARED','HALO','FIT','WORLD','FOOT','READER','SHOP','CODEC','CELLS','MASK','LEVELS')
)
ID = 2534
EXPECTED = {'stand':(24,'1866e2eaa126ecdb974556ff2d55687e0d678ddb85c3492ad1bf0704853a15b0'),
            'walk':(24,'1866e2eaa126ecdb974556ff2d55687e0d678ddb85c3492ad1bf0704853a15b0')}


POSES = {
    0:(0,False,.97,(2,0),1), 1:(0,False,.97,(0,0),0), 2:(-15,True,.97,(-2,0),1),
    3:(0,False,.97,(2,0),0), 4:(0,False,.97,(2,0),1), 5:(0,False,.97,(2,0),0),
    6:(0,True,.85,(-2,0),1), 7:(0,True,.97,(0,0),0), 8:(-15,True,.97,(-2,0),1),
    9:(0,True,.97,(0,0),0), 10:(-15,True,.97,(-2,0),1), 11:(0,True,.97,(0,0),1),
    18:(0,False,.97,(2,0),1), 19:(0,False,.97,(2,0),1), 20:(0,False,.97,(2,0),1),
    21:(0,False,.97,(2,0),0), 22:(0,False,.97,(2,0),0), 23:(0,False,.97,(2,0),1),
}


def stars(native,main,emission):
    sheet=Image.new('RGBA',(native.width*3,native.height*3)); d=ImageDraw.Draw(sheet)
    sample=native.getchannel('A')
    for unit in emission:
        r=unit['box']
        if unit['pixels']<5 or unit['pixels']>146 or unit['pixels']==main['pixels']:continue
        x,y=(r[0]+r[2]-1)*1.5,(r[1]+r[3]-1)*1.5; span=max(2,min(12,round(max(r[2]-r[0],r[3]-r[1])*1.17)))
        opacity=sample.crop(r).getextrema()[1]
        d.polygon([(x,y-span),(x+2,y-2),(x+span,y),(x+2,y+2),(x,y+span),(x-2,y+2),(x-span,y),(x-2,y-2)],fill=(255,212,103,opacity))
        d.point((round(x),round(y)),fill=(255,248,195,opacity))
    return sheet.resize(native.size,Image.Resampling.LANCZOS)



def place_wand(art, native, limits, row):
    target=[MASK(native,k) for k in LEVELS]
    light_shapes=CELLS['component_layout'](target[0])
    core_shapes=CELLS['component_layout'](target[1])
    core=core_shapes[0]
    particles=stars(native,core,light_shapes[1:]+core_shapes[1:])
    index=row['index']
    angle,mirror,scale,offset,halo=POSES[index]
    cropped=CELLS['part'](art,(0,0,1,.89))
    design=FIT['transform'](cropped,angle,mirror)
    body=FIT['pose_window'](design,native.size,core['box'],2.8,offset,scale)
    if body is None:
        raise ValueError(f'cloud wand frame {index} has no solid mount')
    aura=body.getchannel('A').filter(ImageFilter.GaussianBlur(2+halo)).point(lambda a:min(119,round(a*.86)))
    picture=Image.new('RGBA',native.size,(243,166,44,0))
    picture.putalpha(aura)
    picture.alpha_composite(body)
    picture.alpha_composite(particles)
    mode=row['pixelMode']
    protected=FIT['clear_face_edge'](picture,limits,mode)
    score=FIT['evaluate'](protected,target,limits,mode) if protected is not None else None
    if score is None or score<.48:
        raise ValueError(f'cloud wand frame {index} loses its silhouette or widens the face cover')
    return protected,{'profile':'independent gold sparks and cat-cloud wand','pose':POSES[index],
                      'alphaOverlap':round(score,4)}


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
        image,notes[i]=place_wand(art,old[i],limits.get(i,()),row)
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
    if (item['category'],item['resource_id'])!=('fpack',98):
        raise ValueError('fixed cat-cloud wand registration changed')
    paths=[f'object/fpack/fpack98_{a}.img' for a in EXPECTED]
    icon='res/uiRes/icon/fpack/fpack98.img'
    icons={r['nativePath']:r for r in IO['read'](W['ICONS'])['items']}
    if baseline:
        have={r['nativePath'].casefold():r['installedSha256'] for r in IO['read'](baseline)['resources']}
        if have.get(icon.casefold())!=icons[icon]['sha256'] or any(p.casefold() in have for p in paths):
            raise ValueError('exact original title or stock route is absent from candidate')
        selection={'baseline':IO['record'](baseline.resolve()),'itemId':ID,'resourceId':98,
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
            raise ValueError('fixed wand mount unavailable')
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
    print('2534 preserves 24 standing and 24 walking cels')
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
