"""Register a badminton head, joined handle and floating shuttle as separate original pieces."""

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
ID = 3766
EXPECTED = {'stand':(24,'5bed0e68b06467bb600d4218bf4141a754d63d8cd8dde70a5503a0dec0d66a3b'),
            'walk':(24,'5bed0e68b06467bb600d4218bf4141a754d63d8cd8dde70a5503a0dec0d66a3b')}


DETACHED=runpy.run_path(str(HERE.parent/'spring-native-catalog-fpack-props-detached-v1/prepare.py'))
HEAD_POSES = {
    6:(32,(2,0),.97,195), 7:(-50,(0,0),1.04,195), 8:(-15,(0,-2),.88,195),
    9:(-50,(0,0),.97,195), 10:(-50,(0,2),1.04,195), 11:(-32,(0,2),1.04,195),
    18:(0,(0,2),1.04,148), 19:(32,(2,0),1.04,148), 20:(15,(0,0),.97,148),
    21:(-15,(0,0),.97,148), 22:(0,(0,0),.97,195), 23:(-15,(0,0),.97,148),
}


def poly_center(points):
    return sum((l+r)/2 for l,r in points)/len(points)


def traced_head(art, direction, mesh):
    head=CELLS['part'](art,(.34,0,1,.575))
    if direction==3:head=ImageOps.mirror(head)
    matte=head.getchannel('A'); rgba=head.load(); strength=matte.load()
    for y in range(head.height):
        for x in range(head.width):
            r,g,b,a=rgba[x,y]
            if g>=r+12 and b>=r-13:
                strength[x,y]=min(a,mesh+max(0,min(r,g,b)-154)*2)
    head.putalpha(matte)
    return head


def silhouette_attachment(shuttle, art, source, index, angle, root_shift, size_factor, mesh):
    W,H=source.size
    split=round(H*.51)
    source_mask=MASK(source,128)
    mounts=CELLS['row_spans'](source_mask)
    a,b=round(H*.66),round(H*.90)
    at=lambda i:poly_center([span for span in mounts[i-1:i+2] if span])
    offset,slope=at(a),(at(b)-at(a))/(b-a)
    attach=round(H*.47)
    endpoint=offset+slope*(H-1-a)

    base=Image.new('RGBA',(W*4,H*4)); draw=ImageDraw.Draw(base)
    dark='#7b342a'; gold='#d19a51'; red='#c03d34'; gleam='#fbc874'
    start=(round(4*(offset+slope*(attach-a))),4*attach); end=(round(4*endpoint),4*(H-1))
    draw.line((start,end),fill=dark,width=15)
    draw.line((start,end),fill=gold,width=11)
    grip_row=round(H*.83); grip=(round(4*(offset+slope*(grip_row-a))),4*grip_row)
    draw.line((grip,end),fill=dark,width=21)
    draw.line((grip,end),fill=red,width=15)
    draw.line([(grip[0]-3,grip[1]),(end[0]-3,end[1])],fill=gleam,width=3)
    for px,py in (start,grip):
        draw.line((px-7,py-2,px+7,py+2),fill=gleam,width=4)
    # Fit the actual painted racket head separately; the thin handle no longer compresses it.
    head=traced_head(art,index//6,mesh)
    headbox=source_mask.crop((0,0,W,split)).getbbox()
    picked=None
    if headbox is not None:
        wing=FIT['transform'](head,angle,False)
        picked=FIT['pose_window'](wing,source.size,headbox,3.8,root_shift,size_factor)
        if picked is not None:
            sx,sy=(round(x/4) for x in start)
            edge=MASK(picked,128)
            points=[(x,y) for y in range(max(0,sy-7),min(H,sy+8))
                    for x in range(max(0,sx-7),min(W,sx+8)) if edge.getpixel((x,y))]
            if points:
                vx,vy=min(points,key=lambda xy:(xy[0]-sx)**2+(xy[1]-sy)**2)
                draw.line((start,(vx*4,vy*4)),fill=dark,width=15)
                draw.line((start,(vx*4,vy*4)),fill=gold,width=10)
    base=base.resize(source.size,Image.Resampling.LANCZOS)
    if picked is not None:base.alpha_composite(picked)

    # Choose the off-axis flight point inside the head's ellipse for the broad views.
    plume=None
    if plume is None and headbox is not None:
        x,y,r,b=headbox; mx=round((x+r)*.5); my=round(y+(b-y)*.48)
        plume=(mx-4,my-4,mx+5,my+5)
    if plume:
        held=FIT['pose_window'](shuttle,source.size,plume,2.8)
        if held is not None:base.alpha_composite(held)
    return base




def place_racket(art, source, direction, limits, row):
    parts=DETACHED['painted_parts'](art,ID)
    if direction in (0,2):
        return DETACHED['position'](parts,source,ID,row,limits)

    index=row['index']
    parameters=HEAD_POSES[index]
    picture=silhouette_attachment(parts[1],art,source,index,*parameters)
    mode=row['pixelMode']
    protected=FIT['clear_face_edge'](picture,limits,mode)
    target=[MASK(source,k) for k in LEVELS]
    overlap=FIT['evaluate'](protected,target,limits,mode) if protected is not None else None
    if overlap is None or overlap<.48:
        raise ValueError(f'racket frame {index} loses its original mounting or expands face overlap')
    return protected,{'profile':'independent racket head, joined handle and shuttle',
                      'paintedPose':parameters,'alphaOverlap':round(overlap,4)}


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
        image,notes[i]=place_racket(art,old[i],d,limits.get(i,()),row)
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
    if (item['category'],item['resource_id'])!=('fpack',139):
        raise ValueError('fixed original racket registration changed')
    paths=[f'object/fpack/fpack139_{a}.img' for a in EXPECTED]
    icon='res/uiRes/icon/fpack/fpack139.img'
    icons={r['nativePath']:r for r in IO['read'](W['ICONS'])['items']}
    if baseline:
        have={r['nativePath'].casefold():r['installedSha256'] for r in IO['read'](baseline)['resources']}
        if have.get(icon.casefold())!=icons[icon]['sha256'] or any(p.casefold() in have for p in paths):
            raise ValueError('exact original title or stock route is absent from candidate')
        selection={'baseline':IO['record'](baseline.resolve()),'itemId':ID,'resourceId':139,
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
            raise ValueError('fixed racket mount unavailable')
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
    print('3766 preserves 24 standing and 24 walking cels')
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
