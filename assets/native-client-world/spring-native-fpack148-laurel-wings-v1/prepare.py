"""Register independently folded solid and translucent laurel wings."""

import argparse
from configparser import ConfigParser
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageOps


HERE = Path(__file__).resolve().parent
W = runpy.run_path(str(HERE.parent/'spring-native-catalog-wing-adornments-cels-v1/prepare.py'))
IO, BACK, SHARED, HALO, FIT, WORLD, FOOT, READER, SHOP, CODEC, CELLS, MASK, LEVELS = (
    W[k] for k in ('IO','BACK','SHARED','HALO','FIT','WORLD','FOOT','READER','SHOP','CODEC','CELLS','MASK','LEVELS')
)
ID = 4086
EXPECTED = {'stand':(24,'f3f5d9e47adb194f16a6c6c308bbf3f56deb4f8f09b78ac84a605013e88d383a'),
            'walk':(24,'f3f5d9e47adb194f16a6c6c308bbf3f56deb4f8f09b78ac84a605013e88d383a')}


NARROW = {
    2:(42,'row',.39,.94), 3:(62,'row',.39,1.10), 7:(0,'column',.39,1.10),
    8:(-24,'column',.39,.94), 9:(-62,'column',.39,.94), 21:(-62,'row',.39,.94),
}
SHALLOW = {
    1:(.22,45,True,.35), 22:(0,70,True,.35), 23:(0,70,True,.35),
}


def double_profile(panels, original, direction, pose):
    angle,axis,opacity,width=pose
    out=Image.new('RGBA',original.size)
    middle=original.width//2
    areas=([(0,0,middle,original.height),(middle,0,original.width,original.height)] if direction%2
           else [(0,0,original.width,original.height)])
    for index,area in enumerate(areas):
        native=original.crop(area)
        solid=MASK(native,128)
        if solid.getbbox() is None:
            continue
        core=Image.new('RGBA',native.size)
        core.putalpha(solid)
        feather=panels[index] if len(areas)>1 else panels[0 if direction==0 else 1]
        blur=CELLS['contoured_art'](feather,native,angle,False,axis,True,width)
        blur.putalpha(blur.getchannel('A').point(lambda a:round(a*opacity)))
        front=CELLS['contoured_art'](feather,core,angle,False,axis,True,width)
        blur.alpha_composite(front)
        out.alpha_composite(blur,area[:2])
    return out


def shallow_panels(panels, original, target, pose):
    left,angle,flip,opacity=pose
    for panel in panels:
        clipped=CELLS['part'](panel,(left,0,1,.89))
        turned=FIT['transform'](clipped,angle,flip)
        direct=FIT['pose_window'](turned,original.size,target[1].getbbox() or target[0].getbbox(),4.15)
        echo=FIT['pose_window'](turned,original.size,target[0].getbbox(),4.15)
        if direct is None or echo is None:
            continue
        echo.putalpha(echo.getchannel('A').point(lambda a:round(a*opacity)))
        echo.alpha_composite(direct)
        yield echo


def place_laurel(art, source, direction, limits, row):
    profiles=W['wing_panels'](art,ID)
    try:
        return W['render_pose'](art,profiles,source,limits,row)
    except ValueError:
        index=row['index']
        if index not in NARROW and index not in SHALLOW:
            raise

    target=[MASK(source,k) for k in LEVELS]
    mode=row['pixelMode']
    if index in NARROW:
        mapping=NARROW[index]
        candidates=(double_profile(profiles,source,direction,mapping),)
    else:
        mapping=SHALLOW[index]
        candidates=shallow_panels(profiles,source,target,mapping)
    best=None
    for picture in candidates:
        protected=FIT['clear_face_edge'](picture,limits,mode)
        score=FIT['evaluate'](protected,target,limits,mode) if protected is not None else None
        if score is not None and score>=.48 and (best is None or score>best[0]):
            best=score,protected
    if best is None:
        raise ValueError(f'gold leaf frame {index} fails the protected face and silhouette')
    score,placed=best
    return placed,{'profile':'solid feather fan and translucent folded leaves','mapping':mapping,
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
        image,notes[i]=place_laurel(art,old[i],d,limits.get(i,()),row)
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
    if (item['category'],item['resource_id'])!=('fpack',148):
        raise ValueError('fixed laurel wing registration changed')
    paths=[f'object/fpack/fpack148_{a}.img' for a in EXPECTED]
    icon='res/uiRes/icon/fpack/fpack148.img'
    icons={r['nativePath']:r for r in IO['read'](W['ICONS'])['items']}
    if baseline:
        have={r['nativePath'].casefold():r['installedSha256'] for r in IO['read'](baseline)['resources']}
        if have.get(icon.casefold())!=icons[icon]['sha256'] or any(p.casefold() in have for p in paths):
            raise ValueError('exact original title or stock route is absent from candidate')
        selection={'baseline':IO['record'](baseline.resolve()),'itemId':ID,'resourceId':148,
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
            raise ValueError('fixed laurel wing is unavailable')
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
    print('4086 preserves 24 standing and 24 walking cels')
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
