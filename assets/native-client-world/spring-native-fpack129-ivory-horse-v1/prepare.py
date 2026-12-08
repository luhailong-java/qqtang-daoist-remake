"""Register separately painted sides and frontal views for the original ivory festival horse."""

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
ID = 3826
EXPECTED = {'stand':(24,'b2f378c2cadf04594e8bb929a4739f974118a18c15e6b97e99a27ab2e30cee38'),
            'walk':(24,'b2f378c2cadf04594e8bb929a4739f974118a18c15e6b97e99a27ab2e30cee38')}


ATLAS=HERE/'ivory-horse-front-and-back-source.png'
SOURCE=HERE/'source-provenance.json'
POSES = {
    0:(0,-1), 1:(8,-1), 2:(0,-1), 3:(0,-1), 4:(0,-1), 5:(-8,-1),
    6:(0,0), 7:(0,0), 8:(0,0), 9:(0,1), 10:(0,1), 11:(0,1),
    18:(0,0), 19:(0,0), 20:(0,0), 21:(0,0), 22:(0,1), 23:(0,1),
}


def load_directions():
    proof=IO['read'](SOURCE)
    root=HERE.parents[2]
    if IO['digest']((root/proof['reference']['file']).read_bytes())!=proof['reference']['sha256']:
        raise ValueError('original side-facing reference changed')
    if IO['digest'](ATLAS.read_bytes())!=proof['output']['sha256']:
        raise ValueError('generated original paired views changed')
    with Image.open(ATLAS) as image:
        atlas=image.convert('RGBA')
    middle=atlas.width//2
    front=CELLS['TRIM'](atlas.crop((0,0,middle,atlas.height)))
    back=CELLS['TRIM'](atlas.crop((middle,0,atlas.width,atlas.height)))
    return front,back


def legs_at_stance(frame,source):
    width,height=frame.size
    cutoff=int(height*.74); anatomy=MASK(source,128)
    composed=frame.copy(); composed.paste((0,0,0,0),(0,cutoff,width,height))
    for from_x,to_x in ((0,width//2),(width//2,width)):
        native=anatomy.crop((from_x,cutoff,to_x,height)).getbbox()
        if not native:continue
        painted=CELLS['TRIM'](frame.crop((from_x,cutoff,to_x,height)))
        old=(native[0]+from_x,native[1]+cutoff,native[2]+from_x,native[3]+cutoff)
        if painted.getchannel('A').getbbox() and (old[3]-old[1])>1:
            sampled=FIT['pose_window'](painted,source.size,old,2.15)
            if sampled:composed.alpha_composite(sampled)
    return composed



def place_horse(art, views, source, direction, limits, row):
    index=row['index']
    angle,shift=POSES[index]
    full=views[1 if direction==1 else 0] if direction%2 else (art if direction==2 else ImageOps.mirror(art))
    projected=FIT['transform'](full,angle,False)
    mode=row['pixelMode']
    target=[MASK(source,k) for k in LEVELS]
    sprite=FIT['pose_window'](projected,source.size,target[0].getbbox(),3.4,(shift,0),.97)
    if sprite is None:
        raise ValueError(f'horse frame {index} loses its native mount')
    if direction%2:
        sprite=legs_at_stance(sprite,source)
    safe=FIT['clear_face_edge'](sprite,limits,mode)
    score=FIT['evaluate'](safe,target,limits,mode) if safe is not None else None
    if score is None or score<.48:
        raise ValueError(f'horse frame {index} exceeds native silhouette or face coverage')
    return safe,{'profile':('rear-facing original' if direction==1 else 'front-facing original' if direction==3
                            else 'existing side-facing inventory original'),
                 'footPlacementRetimed':bool(direction%2),'alphaOverlap':round(score,4)}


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
        image,notes[i]=place_horse(art,views,old[i],d,limits.get(i,()),row)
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
    if (item['category'],item['resource_id'])!=('fpack',129):
        raise ValueError('fixed original horse registration changed')
    paths=[f'object/fpack/fpack129_{a}.img' for a in EXPECTED]
    icon='res/uiRes/icon/fpack/fpack129.img'
    icons={r['nativePath']:r for r in IO['read'](W['ICONS'])['items']}
    if baseline:
        have={r['nativePath'].casefold():r['installedSha256'] for r in IO['read'](baseline)['resources']}
        if have.get(icon.casefold())!=icons[icon]['sha256'] or any(p.casefold() in have for p in paths):
            raise ValueError('exact original title or stock route is absent from candidate')
        selection={'baseline':IO['record'](baseline.resolve()),'itemId':ID,'resourceId':129,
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
            raise ValueError('fixed horse mount unavailable')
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
    print('3826 preserves 24 standing and 24 walking cels')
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
