"""Register the original silver sword and its independently painted orbit."""

import argparse
from math import cos, pi, radians, sin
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
ID = 2528
EXPECTED = {'stand':(24,'f957c870950b40465d577b4af5eef36f3d47e3cc826dbabc21ddb806f593bf7b'),
            'walk':(24,'f957c870950b40465d577b4af5eef36f3d47e3cc826dbabc21ddb806f593bf7b')}


ATLAS=HERE/'silver-sword-orthographic-source.png'
SOURCE=HERE/'source-provenance.json'
POSES = {
    0: (28, 0.92, [0, 0], 10, 90, -2, 0),
    1: (28, 0.92, [0, 2], 14, 90, 0, 0),
    2: (28, 0.92, [-2, 0], 17, 90, 0, 0),
    3: (19, 1.01, [0, 2], 21, 90, 0, 0),
    4: (19, 1.01, [2, 0], 17, 90, 0, 0),
    5: (44, 1.01, [0, 0], 14, 120, -2, 0),
    6: (44, 0.92, [0, 0], 8, 30, -2, 2),
    7: (53, 1.01, [0, 2], 14, 90, 0, 0),
    8: (53, 0.92, [0, 0], 17, 60, -2, 2),
    9: (28, 0.92, [0, -2], 21, 90, 0, 2),
    10: (44, 1.01, [2, 0], 21, 90, 2, 2),
    11: (44, 1.01, [0, 0], 19, 90, 0, 2),
    18: (-46, 0.92, [0, 2], 10, 0, 0, 0),
    19: (-55, 0.92, [0, 2], 14, 150, 2, 2),
    20: (-37, 0.92, [0, 0], 17, 0, 2, 2),
    21: (-30, 0.92, [0, -2], 21, 0, 2, 2),
    22: (-37, 1.01, [0, -2], 21, 0, 0, 0),
    23: (-46, 1.01, [2, 0], 19, 0, 0, 0),
}


def aura(size,cx,cy,radius,rotation,strength,head):
    canvas=Image.new('RGBA',(size[0]*4,size[1]*4))
    d=ImageDraw.Draw(canvas)
    cx,cy,radius=round(cx*4),round(cy*4),round(radius*4)
    for wing in (0,180):
        outer,inner=[],[]
        for step in range(20):
            t=step/19; a=radians(rotation+wing+100*t)
            edge=radius*(.79+.21*t); depth=radius*(.10+.47*sin(pi*t)**1.32)
            outer.append((round(cx+edge*cos(a)),round(cy+edge*sin(a)*.88)))
            inner.append((round(cx+(edge-depth)*cos(a)),round(cy+(edge-depth)*sin(a)*.88)))
        d.polygon(outer+inner[::-1],fill=(242,181,43,round(227*strength)))
        d.line(outer[4:17],fill=(255,221,98,round(245*strength)),width=max(2,radius//11))
    d.ellipse((cx-head*4,cy-head*4,cx+head*4,cy+head*4),fill=(239,179,39,round(108*strength)))
    return canvas.filter(ImageFilter.GaussianBlur(1.65)).resize(size,Image.Resampling.LANCZOS)


def load_directions():
    note=IO['read'](SOURCE)
    if IO['digest']((HERE.parents[2]/note['reference']['file']).read_bytes())!=note['reference']['sha256']:
        raise ValueError('original silver sword reference changed')
    if IO['digest'](ATLAS.read_bytes())!=note['output']['sha256']:
        raise ValueError('silver sword atlas changed')
    with Image.open(ATLAS) as image:
        sprite=image.convert('RGBA').crop((0,0,770,image.height))
    visible=MASK(sprite,186).getbbox()
    sprite=CELLS['TRIM'](sprite.crop(visible))
    sprite.thumbnail((220,220),Image.Resampling.LANCZOS)
    return sprite


def place_sword(art,paint,source,direction,limits,row):
    index=row['index']
    w,h=source.size
    angle,scale,shift,radius,phase,ox,oy=POSES[index]
    targets=[MASK(source,key) for key in LEVELS]
    sword=FIT['pose_window'](FIT['transform'](paint,angle,False),source.size,targets[1].getbbox(),3.3,tuple(shift),scale)
    if sword is None:
        raise ValueError(f'silver sword cel {index} exceeds its fixed view')
    # The hue is measured for the center of the native effect only. Steel, gold,
    # green jade, and the particles are always sourced from project-owned cels.
    anchors=[]
    for y in range(h):
        for x in range(w):
            red,green,blue,alpha=source.getpixel((x,y))
            if alpha>90 and red>blue+65 and green>blue+52:
                anchors.append((x,y))
    if not anchors:
        anchors=[(w//2,h//2)]
    cx=sum(x for x,y in anchors)/len(anchors)
    cy=sum(y for x,y in anchors)/len(anchors)
    power=(.40,.78,.98,1.0,.81,.49)[index%6]
    cell=aura(source.size,cx+ox,cy+oy,radius,phase,power,4)
    cell.alpha_composite(sword)
    mode=row['pixelMode']
    safe=FIT['clear_face_edge'](cell,limits,mode)
    score=FIT['evaluate'](safe,targets,limits,mode) if safe is not None else None
    if score is None or score<.48:
        raise ValueError(f'silver sword cel {index} misses its protected visibility')
    return safe,{'profile':'new silver sword and painted two-part gold orbit',
                 'angle':angle,'orbitRadius':radius,'orbitSweep':phase,'alphaOverlap':round(score,4)}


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
        image,notes[i]=place_sword(art,views,old[i],d,limits.get(i,()),row)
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
    if (item['category'],item['resource_id'])!=('fpack',92):
        raise ValueError('fixed silver sword registration changed')
    paths=[f'object/fpack/fpack92_{a}.img' for a in EXPECTED]
    icon='res/uiRes/icon/fpack/fpack92.img'
    icons={r['nativePath']:r for r in IO['read'](W['ICONS'])['items']}
    if baseline:
        have={r['nativePath'].casefold():r['installedSha256'] for r in IO['read'](baseline)['resources']}
        if have.get(icon.casefold())!=icons[icon]['sha256'] or any(p.casefold() in have for p in paths):
            raise ValueError('exact original title or stock route is absent from candidate')
        selection={'baseline':IO['record'](baseline.resolve()),'itemId':ID,'resourceId':92,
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
            raise ValueError('fixed silver sword mount unavailable')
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
    print('2528 preserves 24 standing and 24 walking cels')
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
