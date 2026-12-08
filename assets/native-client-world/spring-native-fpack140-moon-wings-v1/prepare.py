"""Register separate original lunar ornament and feather cels in their native motion."""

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
ID = 3821
EXPECTED = {'stand':(24,'c4c6938d5fd770a48f8840163a864bcaa9d3fe81cba3f4dc8e83ec0ce84765df'),
            'walk':(24,'c4c6938d5fd770a48f8840163a864bcaa9d3fe81cba3f4dc8e83ec0ce84765df')}


# Physical roots from the exact original bank. The other slots are native mirrors or repeats.
POSES = {
    0:(-66,.86,-5,False), 2:(-86,.86,18,True), 3:(55,.86,-5,True),
    4:(55,.86,-5,True), 5:(-86,.98,18,True), 6:(-86,.86,-5,False),
    7:(-86,.86,-5,False), 8:(72,.86,-5,False), 9:(55,.86,-5,True),
    10:(72,.86,-5,True), 11:(88,.98,-5,True), 18:(-86,.86,-5,False),
    19:(-86,.86,-5,False), 20:(72,.86,-5,False), 21:(55,.86,-5,True),
}


def painted_moon(art):
    crest=art.copy()
    matte=Image.new('L',art.size)
    ImageDraw.Draw(matte).polygon([(38,0),(189,0),(186,106),(164,147),(63,149),(38,112)],fill=255)
    crest.putalpha(FIT['ImageChops'].multiply(crest.getchannel('A'),matte))
    feather=CELLS['part'](art,(0,.48,.30,.86))
    return CELLS['TRIM'](crest),feather


def faint_edge(feather, source):
    # The narrow second beat shows the soft outer feathers behind a more solid tip.
    solid=Image.new('RGBA',source.size)
    solid.putalpha(MASK(source,128))
    faded=CELLS['contoured_art'](feather,source,-106,False,'column',True,1.04)
    faded.putalpha(faded.getchannel('A').point(lambda a:round(a*.40)))
    wing=CELLS['contoured_art'](feather,solid,-106,False,'column',True,1.04)
    faded.alpha_composite(wing)
    return faded


def spread_wings(crest, feather, source, direction, index):
    angle,scale,tilt,fold=POSES[index]
    out=Image.new('RGBA',source.size)
    half=source.width//2
    slots=([(0,0,half,source.height),(half,0,source.width,source.height)] if direction%2
           else [(0,0,source.width,source.height)])
    for slot,extent in enumerate(slots):
        source_slot=source.crop(extent)
        rectangle=MASK(source_slot,32).getbbox()
        if rectangle is None:
            continue
        silhouette=FIT['transform'](feather,angle,False)
        if slot:
            silhouette=ImageOps.mirror(silhouette)
        x,y,right,bottom=rectangle
        width,height=right-x,bottom-y
        edge=round(width*.19)
        if fold:
            near=(x if not slot else x+edge,y,right-edge if not slot else right,bottom)
        else:
            near=rectangle
        placed=FIT['pose_window'](silhouette,source_slot.size,near,3.2,amount=scale)
        if placed is None:
            continue
        if fold:
            shade=FIT['transform'](feather,angle+tilt,slot==1)
            layer=FIT['pose_window'](shade,source_slot.size,(x,y,right,bottom-round(height*.19)),3,amount=.76)
            if layer is not None:
                layer.putalpha(layer.getchannel('A').point(lambda a:round(a*.68)))
                out.alpha_composite(layer,extent[:2])
        out.alpha_composite(placed,extent[:2])
    if direction%2:
        w,h=source.size
        fractions=(.25,.36,.75,.99) if fold else (.31,.41,.70,.94)
        rectangle=tuple(round(value*scale) for value,scale in zip(fractions,(w,h,w,h),strict=True))
        jewel=FIT['pose_window'](crest,source.size,rectangle,2.4)
        if jewel is not None:
            out.alpha_composite(jewel)
    return out


def place_moon(art, source, direction, limits, row):
    crest,feather=painted_moon(art)
    index=row['index']
    if index==1:
        out=faint_edge(feather,source)
        placement={'profile':'separate thin feather and translucent fold'}
    else:
        out=spread_wings(crest,feather,source,direction,index)
        placement={'profile':'independent moon crest and feather panels','tilt':POSES[index][0]}
    mode=row['pixelMode']
    protected=FIT['clear_face_edge'](out,limits,mode)
    before=[MASK(source,k) for k in LEVELS]
    score=FIT['evaluate'](protected,before,limits,mode) if protected is not None else None
    if score is None or score<.48:
        raise ValueError(f'lunar wing frame {index} does not preserve its silhouette and face')
    return protected,{**placement,'alphaOverlap':round(score,4)}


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
        image,notes[i]=place_moon(art,old[i],d,limits.get(i,()),row)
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
    if (item['category'],item['resource_id'])!=('fpack',140):
        raise ValueError('fixed lunar wing registration changed')
    paths=[f'object/fpack/fpack140_{a}.img' for a in EXPECTED]
    icon='res/uiRes/icon/fpack/fpack140.img'
    icons={r['nativePath']:r for r in IO['read'](W['ICONS'])['items']}
    if baseline:
        have={r['nativePath'].casefold():r['installedSha256'] for r in IO['read'](baseline)['resources']}
        if have.get(icon.casefold())!=icons[icon]['sha256'] or any(p.casefold() in have for p in paths):
            raise ValueError('exact original title or stock route is absent from candidate')
        selection={'baseline':IO['record'](baseline.resolve()),'itemId':ID,'resourceId':140,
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
            raise ValueError('fixed lunar wing is unavailable')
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
    print('3821 preserves 24 standing and 24 walking cels')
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
