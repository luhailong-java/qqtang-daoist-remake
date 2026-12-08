"""Register the original four-cloud cinnabar seal in its native translucent mounts."""

import argparse
from configparser import ConfigParser
from pathlib import Path
import runpy
from zipfile import ZipFile

from math import sin,cos,pi

from PIL import Image, ImageDraw, ImageFilter, ImageOps


HERE = Path(__file__).resolve().parent
W = runpy.run_path(str(HERE.parent/'spring-native-catalog-wing-adornments-cels-v1/prepare.py'))
IO, BACK, SHARED, HALO, FIT, WORLD, FOOT, READER, SHOP, CODEC, CELLS, MASK, LEVELS = (
    W[k] for k in ('IO','BACK','SHARED','HALO','FIT','WORLD','FOOT','READER','SHOP','CODEC','CELLS','MASK','LEVELS')
)
ID = 3007
EXPECTED = {'stand':(24,'17a5a5176419734fbf09178a6ca4969d94b753d26c400b6fd92d766a11e33917'),
            'walk':(24,'17a5a5176419734fbf09178a6ca4969d94b753d26c400b6fd92d766a11e33917')}


def rings(native,art,seed,middle,tension,shift):
    W,H=native.size; rect=MASK(native,128).getbbox(); x,y,u,v=rect
    w,h=u-x,v-y; cx=(x+u)*.5+shift; cy=(y+v)*.5
    rx=w*.49*seed; ry=h*.49*seed
    # Four cloud coins and curved strands use the project's cinnabar and polished gold palette.
    edge=Image.new('RGBA',(W*4,H*4)); d=ImageDraw.Draw(edge)
    def ring(a,b):
        return tuple(round(4*value) for value in (cx-rx*a,cy-ry*b,cx+rx*a,cy+ry*b))
    for scale in (.98,.76):
        d.ellipse(ring(scale,scale),outline='#c82a2a',width=round(18*tension))
        d.ellipse(ring(scale,scale),outline='#f4a73d',width=round(7*tension))
    for offset in (-1,1):
        points=[]
        for i in range(49):
            t=i*2*pi/48
            modulation=1+(.12*cos(4*t))
            ax=cx+rx*(.64+.09*offset)*cos(t)*modulation
            ay=cy+ry*(.65+.07*offset)*sin(t)*modulation
            points.append((round(ax*4),round(ay*4)))
        d.line(points,fill='#da4931',width=round(7*tension),joint='curve')
    trim=CELLS['part'](art,(.37,.03,.64,.35)); ornaments=[]
    width=max(5,round(w*.19*middle)); height=max(5,round(h*.17*middle))
    for step in range(4):
        at=step*pi/2+pi/4
        px=cx+rx*.77*cos(at); py=cy+ry*.77*sin(at)
        box=(max(0,round(px-width/2)),max(0,round(py-height/2)),min(W,round(px+width/2)),min(H,round(py+height/2)))
        spr=FIT['pose_window'](trim,native.size,box,2.9)
        if spr:ornaments.append(spr)
    outline=edge.resize(native.size,Image.Resampling.LANCZOS)
    aura=outline.getchannel('A').filter(ImageFilter.GaussianBlur(round(2.4*tension))).point(lambda a: min(110,round(a*1.15)))
    out=Image.new('RGBA',native.size,(210,37,27,0)); out.putalpha(aura);out.alpha_composite(outline)
    for coin in ornaments:out.alpha_composite(coin)
    return out




def place_seal(art, source, direction, limits, row):
    coin_size=1.2 if direction%2 else .82
    picture=rings(source,art,.97,coin_size,1.3,0)
    mode=row['pixelMode']
    protected=FIT['clear_face_edge'](picture,limits,mode)
    target=[MASK(source,k) for k in LEVELS]
    score=FIT['evaluate'](protected,target,limits,mode) if protected is not None else None
    if score is None or score<.48:
        raise ValueError(f'cloud seal frame {row["index"]} fails its native fit')
    return protected,{'profile':'four cloud coins and transparent engraved rings',
                      'coinScale':coin_size,'alphaOverlap':round(score,4)}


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
        image,notes[i]=place_seal(art,old[i],d,limits.get(i,()),row)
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
    if (item['category'],item['resource_id'])!=('fpack',124):
        raise ValueError('fixed cloud seal registration changed')
    paths=[f'object/fpack/fpack124_{a}.img' for a in EXPECTED]
    icon='res/uiRes/icon/fpack/fpack124.img'
    icons={r['nativePath']:r for r in IO['read'](W['ICONS'])['items']}
    if baseline:
        have={r['nativePath'].casefold():r['installedSha256'] for r in IO['read'](baseline)['resources']}
        if have.get(icon.casefold())!=icons[icon]['sha256'] or any(p.casefold() in have for p in paths):
            raise ValueError('exact original title or stock route is absent from candidate')
        selection={'baseline':IO['record'](baseline.resolve()),'itemId':ID,'resourceId':124,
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
            raise ValueError('fixed cloud seal mount unavailable')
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
    print('3007 preserves 24 standing and 24 walking cels')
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
