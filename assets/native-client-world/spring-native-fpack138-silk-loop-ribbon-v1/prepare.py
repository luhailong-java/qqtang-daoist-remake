"""Register moving curls of silk and the original gilt grip in four directions."""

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
ID = 3765
EXPECTED = {'stand':(24,'edf0b0fbb4f83cdd29720c005b39b6b46a6d36f62290a06cca70e304cdee7690'),
            'walk':(24,'edf0b0fbb4f83cdd29720c005b39b6b46a6d36f62290a06cca70e304cdee7690')}


ATLAS=HERE/'silk-ribbon-directional-source.png'
SOURCE=HERE/'source-provenance.json'
POSES={
    0:(0,1.0,'row'), 1:(-33,.85,'row'), 2:(-33,1.0,'row'),
    3:(-33,1.0,'row'), 4:(33,1.0,'column'), 5:(0,1.0,'row'),
    6:(33,1.0,'row'), 7:(-33,.85,'row'), 8:(-15,.85,'row'), 9:(33,1.0,'row'),
    10:(-15,1.0,'row'), 11:(-15,1.0,'row'), 18:(33,1.0,'row'),
    19:(-33,.85,'row'), 20:(-15,1.0,'row'), 21:(33,1.0,'row'),
    22:(-15,1.0,'row'), 23:(15,1.0,'row'),
}



def load_directions():
    documented=IO['read'](SOURCE)
    root=HERE.parents[2]
    if IO['digest']((root/documented['reference']['file']).read_bytes())!=documented['reference']['sha256']:
        raise ValueError('original silk ribbon reference changed')
    if IO['digest'](ATLAS.read_bytes())!=documented['output']['sha256']:
        raise ValueError('selected transparent directional atlas changed')
    with Image.open(ATLAS) as picture:
        atlas=picture.convert('RGBA')
    split=825
    side=CELLS['TRIM'](atlas.crop((0,0,split,atlas.height)))
    wide=CELLS['TRIM'](atlas.crop((split,0,atlas.width,atlas.height)))
    for image in (side,wide):
        image.thumbnail((300,300),Image.Resampling.LANCZOS)
    return side,wide


def split_fit(pose,native,angle,scale,axis):
    W,H=native.size; frame=Image.new('RGBA',(W,H))
    for j,coords in enumerate(((0,0,W,H//2),(0,H//2,W,H))):
        section=native.crop(coords)
        top=.51
        layer=CELLS['part'](pose,(0,0,1,top) if not j else (0,1-top,1,1))
        piece=CELLS['contoured_art'](layer,section,angle if not j else -angle,False,axis,True,scale)
        frame.alpha_composite(piece,coords[:2])
    return frame



def place_silk(art, views, source, direction, limits, row):
    index=row['index']
    angle,scale,axis=POSES[index]
    painting=views[1] if direction%2 else (views[0] if direction==0 else ImageOps.mirror(views[0]))
    position=split_fit(painting,source,angle,scale,axis)
    target=[MASK(source,k) for k in LEVELS]
    mode=row['pixelMode']
    safe=FIT['clear_face_edge'](position,limits,mode)
    score=FIT['evaluate'](safe,target,limits,mode) if safe is not None else None
    if score is None or score<.48:
        raise ValueError(f'silk ribbon frame {index} fails the native protected visibility')
    return safe,{'profile':'independent curled silk folds and grip','fold':POSES[index],
                 'alphaOverlap':round(score,4)}


def build_bank(raw, action, art, views, actors, depth):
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
        image,notes[i]=place_silk(art,views,old[i],d,limits.get(i,()),row)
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
    if (item['category'],item['resource_id'])!=('fpack',138):
        raise ValueError('fixed silk ribbon registration changed')
    paths=[f'object/fpack/fpack138_{a}.img' for a in EXPECTED]
    icon='res/uiRes/icon/fpack/fpack138.img'
    icons={r['nativePath']:r for r in IO['read'](W['ICONS'])['items']}
    if baseline:
        have={r['nativePath'].casefold():r['installedSha256'] for r in IO['read'](baseline)['resources']}
        if have.get(icon.casefold())!=icons[icon]['sha256'] or any(p.casefold() in have for p in paths):
            raise ValueError('exact original title or stock route is absent from candidate')
        selection={'baseline':IO['record'](baseline.resolve()),'itemId':ID,'resourceId':138,
                   'iconPath':icon,'iconSha256':icons[icon]['sha256'],'nativePaths':paths}
    else:
        selection=IO['read'](from_file)
    pick=IO['json_write'](from_file,selection,check)
    art,refs=BACK['own_art'](selection,icons)
    views=load_directions()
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
            raise ValueError('fixed silk ribbon mount unavailable')
        layer_path=BACK['BACK']['LAYER_PATH']; raw_layers=archive.read(prefix+layer_path)
        config=ConfigParser(interpolation=None); config.read_string(raw_layers.decode('gb18030'))
        for path,action in zip(paths,EXPECTED,strict=True):
            depth={d:{p:config.getint(action,f'{v}_z_{d}') for p,v in W['PARTS']} for d in SHARED['DIRECTIONS']}
            raw=archive.read(prefix+path)
            binary,meta,frames,facts=build_bank(raw,action,art,views,actors,depth)
            folder=HERE/action
            key={'nativePath':path,'sourceSha256':IO['digest'](raw),'sourceLoose':True,'sourcePacked':False}
            output=IO['write'](folder/Path(path).name,binary,check)
            recorded=[{'index':i,**IO['png_write'](folder/f'{i:02}.png',picture,check)} for i,picture in frames.items()]
            actual.append({**key,**output,'frames':recorded}); source.append({**key,'metadata':meta}); originals[path]=raw
            evidence.append({'nativePath':path,'originalArt':refs,'newViews':IO['record'](ATLAS),'viewProvenance':IO['record'](SOURCE),'nativeActionFrameCount':len(frames),'frames':facts})
            preview.append(IO['png_write'](HERE/'preview'/f'{action}.png',FIT['contact']([(ID,meta,frames)],actors,depth),check))
    result=IO['json_write'](HERE/'render-evidence.json',{'selection':pick,'items':evidence,'preview':preview,
                          'mountDepth':{'nativePath':layer_path,'sha256':IO['digest'](raw_layers)}},check)
    contract=IO['json_write'](HERE/'source-contract.json',{'sourceArchiveSha256':registry['sourceArchiveSha256'],'items':source},check)
    manifest=HERE/'manifest.json'
    recorded=IO['json_write'](manifest,{'schemaVersion':1,'purpose':__doc__,'sourceContract':contract,
                              'renderEvidence':result,'items':actual},check)
    print('3765 preserves 24 standing and 24 walking cels')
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
