"""Register original purple flame wings with independent cyan lights."""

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
ID = 3006
EXPECTED = {'stand':(24,'fb64d13e01fbca75c8fe317450823c9ba34d06eba32775ce3906db21bf044a06'),
            'walk':(24,'fb64d13e01fbca75c8fe317450823c9ba34d06eba32775ce3906db21bf044a06')}


MOTE_POSES = {
    0:(36,1.09,2,2,True), 1:(0,.82,2,2,True), 2:(0,.95,0,2,True),
    3:(0,.95,0,2,True), 4:(36,.95,2,3,True), 5:(0,.82,-2,2,False),
    6:(0,.95,0,2,False), 7:(18,.95,0,3,False), 8:(36,.82,2,2,True),
    9:(0,.95,0,2,False), 10:(18,.95,0,2,False), 11:(0,.95,0,2,False),
    18:(0,.95,0,2,False), 19:(18,.95,0,2,False), 20:(0,.95,0,2,False),
    21:(0,.95,0,2,False), 22:(0,.95,0,2,False), 23:(0,.95,0,2,False),
}


def moth_cels(art,native,direction):
    W,H=native.size
    halves=[(0,0,W,H)] if not direction%2 else [(0,0,W//2,H),(W//2,0,W,H)]
    panels=CELLS['part'](art,(0,0,.48,1)),CELLS['part'](art,(.52,0,1,1))
    stops=[]
    for j,area in enumerate(halves):
        region=native.crop(area)
        opaque=MASK(region,128)
        mark=CELLS['component_layout'](opaque)
        if not mark:continue
        wing=panels[j] if direction%2 else panels[0 if direction==0 else 1]
        scope=mark[0]['box']
        if not direction%2 and direction==0: wing=ImageOps.mirror(wing)
        stops.append((area,wing,opaque,scope))
    shine=Image.new('RGBA',(W*4,H*4)); draw=ImageDraw.Draw(shine); alpha=native.getchannel('A')
    clusters=CELLS['component_layout'](MASK(native,128))
    for region in clusters:
        if not 4<=region['pixels']<=240:continue
        l,t,r,b=region['box']; x,y=2*(l+r-1),2*(t+b-1); radius=round(min(19,max(4,(r-l+b-t)*1.05)))
        opacity=alpha.crop(region['box']).getextrema()[1]
        draw.ellipse((x-radius,y-radius,x+radius,y+radius),fill=(102,193,230,min(135,opacity)))
        draw.polygon([(x-radius,y),(x-2,y-2),(x,y-radius),(x+2,y-2),
                      (x+radius,y),(x+2,y+2),(x,y+radius),(x-2,y+2)],
                     fill=(196,231,244,opacity))
        draw.point((x,y),fill=(226,248,247,opacity))
    return stops,shine.resize((W,H),Image.Resampling.LANCZOS)


def compose(native,parts,sparks,angle,amount,offset,spread,handed):
    W,H=native.size
    wing_body=Image.new('RGBA',(W,H))
    for j,(area,panel,opaque,scope) in enumerate(parts):
        shape=panel
        if handed:shape=ImageOps.mirror(shape)
        rotate=angle if not j else -angle
        shape=FIT['transform'](shape,rotate,False)
        fitted=FIT['pose_window'](shape,opaque.size,scope,3.0,(offset if not j else -offset,0),amount)
        if fitted:wing_body.alpha_composite(fitted,area[:2])
    blur=wing_body.getchannel('A').filter(ImageFilter.GaussianBlur(spread)).point(lambda a:min(121,round(a*1.20)))
    out=Image.new('RGBA',(W,H),(137,128,212,0));out.putalpha(blur)
    out.alpha_composite(wing_body);out.alpha_composite(sparks)
    return out



def place_lantern(art, source, direction, limits, row):
    index=row['index']
    parts,sparks=moth_cels(art,source,direction)
    sprite=compose(source,parts,sparks,*MOTE_POSES[index])
    target=[MASK(source,k) for k in LEVELS]
    mode=row['pixelMode']
    safe=FIT['clear_face_edge'](sprite,limits,mode)
    score=FIT['evaluate'](safe,target,limits,mode) if safe is not None else None
    if score is None or score<.48:
        raise ValueError(f'wing motes frame {index} outside native visibility bounds')
    return safe,{'profile':'distinct lavender wings and independent cyan motes',
                 'tiltAndGlow':MOTE_POSES[index],'alphaOverlap':round(score,4)}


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
        image,notes[i]=place_lantern(art,old[i],d,limits.get(i,()),row)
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
    if (item['category'],item['resource_id'])!=('fpack',119):
        raise ValueError('fixed flame wing registration changed')
    paths=[f'object/fpack/fpack119_{a}.img' for a in EXPECTED]
    icon='res/uiRes/icon/fpack/fpack119.img'
    icons={r['nativePath']:r for r in IO['read'](W['ICONS'])['items']}
    if baseline:
        have={r['nativePath'].casefold():r['installedSha256'] for r in IO['read'](baseline)['resources']}
        if have.get(icon.casefold())!=icons[icon]['sha256'] or any(p.casefold() in have for p in paths):
            raise ValueError('exact original title or stock route is absent from candidate')
        selection={'baseline':IO['record'](baseline.resolve()),'itemId':ID,'resourceId':119,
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
            raise ValueError('fixed flame wing mount unavailable')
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
    print('3006 preserves 24 standing and 24 walking cels')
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
