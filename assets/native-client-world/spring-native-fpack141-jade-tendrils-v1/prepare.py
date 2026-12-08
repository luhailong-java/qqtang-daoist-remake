"""Register separate new jade tendril profiles and axial cels."""

import argparse
from math import atan2, cos, sin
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
RESAMPLE = Image.Resampling.LANCZOS
ID = 3837
EXPECTED = {'stand':(24,'b298f4313e281ed0c5b49aaca2212b396be797b0357753fc82b63b87281a2d82'),
            'walk':(24,'b298f4313e281ed0c5b49aaca2212b396be797b0357753fc82b63b87281a2d82')}


ATLAS=HERE/'jade-tendrils-directional-source.png'
SOURCE=HERE/'source-provenance.json'
POSES = {
    0: (1.08, 0.055, 0, 1.27, 0.101),
    1: (1.0, 0.055, -0.06, 1.27, 0.125),
    2: (1.08, 0.055, -0.06, 1.27, 0.125),
    3: (1.0, 0.055, -0.06, 1.27, 0.125),
    4: (1.08, 0.055, 0, 1.04, 0.125),
    5: (1.08, -0.055, 0, 1.27, 0.125),
    6: (1.08, -0.055, 0, 1.27, 0.125),
    7: (1.08, 0, -0.06, 1.27, 0.125),
    8: (1.0, -0.055, 0, 1.27, 0.083),
    9: (1.08, 0, 0, 1.27, 0.083),
    10: (1.0, 0, 0, 1.27, 0.083),
    11: (1.08, -0.055, 0, 1.17, 0.125),
    18: (1.0, 0, 0, 1.27, 0.125),
    19: (1.08, 0, -0.06, 1.27, 0.125),
    20: (1.08, 0.055, -0.06, 1.27, 0.083),
    21: (1.0, 0, 0.06, 1.27, 0.101),
    22: (1.08, -0.055, -0.06, 1.27, 0.101),
    23: (1.08, 0, -0.06, 1.27, 0.125),
}


# Hand-registered poses for the three visible lateral arms. Near arms alternate
# up and back while the shorter far arm travels around the jade center.
SIDE=(
    ((.10,.52,.16,.33,.35,.04),(.07,.76,.12,.66,.27,.40),(.35,.79,.45,.95,.063,.82)),
    ((.23,.02,.32,.29,.04,.04),(.43,.58,.15,.44,.12,.50),(.43,.62,.10,.63,.26,.99)),
    ((.64,.14,.07,-.09,.04,.24),(.33,.52,.29,.60,.04,.50),(.45,.64,.32,.89,.49,.99)),
    ((.65,.21,.57,.01,.03,.12),(.52,.32,.22,.33,.08,.72),(.49,.65,.34,.90,.25,.98)),
    ((.25,.55,.34,.34,.35,.05),(.37,.44,.06,.50,.04,.64),(.54,.73,.49,.97,.17,.86)),
    ((.14,.55,.08,.09,.68,.06),(.17,.38,.30,.26,.52,.30),(.20,.63,.01,.69,.41,.98)),
)
AXIAL=(
    ((.23,.42,.15,.42,.04,.22),(.26,.54,-.01,.81,.08,.60),(.33,.52,.30,.69,.23,1),(.73,.56,.94,.50,.93,.03),(.78,.77,.86,.82,.95,.74)),
    ((.28,.21,.04,-.18,.09,.47),(.19,.59,.03,.61,.08,.26),(.24,.66,.08,.83,.15,.70),(.69,.19,.89,.34,.96,.05),(.69,.57,.80,.68,.84,.99)),
    ((.38,.24,.40,-.12,.08,.14),(.26,.42,.07,.55,.13,.30),(.26,.65,.37,.97,.23,.79),(.67,.18,.89,-.01,.98,.27),(.69,.57,.82,.60,.99,.54),(.68,.63,.79,.76,.73,.97)),
    ((.25,.40,.17,.32,.18,.03),(.22,.45,.14,.54,.05,.31),(.25,.73,.36,.89,.13,.76),(.68,.26,.79,.06,.99,.23),(.69,.46,.98,.47,.93,.73),(.57,.72,.64,.85,.80,.98)),
    ((.29,.43,.13,.56,.11,.29),(.17,.25,.19,.12,.32,.14),(.36,.55,.28,.72,.33,.85),(.75,.47,.83,.33,.80,.04),(.68,.66,.71,.97,.53,.80)),
    ((.19,.35,.13,.18,.24,.04),(.19,.44,.10,.53,.04,.72),(.31,.69,.19,.94,.31,.99),(.80,.36,.96,.06,.72,.06),(.71,.25,.98,.47,.93,.21),(.67,.59,.63,.90,.83,.75)),
)
FRONT=(
    ((.25,.36,.17,.17,.23,.03),(.24,.49,.12,.55,.08,.35),(.25,.63,.12,.77,.08,.71),(.72,.35,.88,.39,.95,.23),(.66,.64,.85,.79,.95,.67),(.63,.69,.75,.77,.78,.99)),
    ((.31,.36,.20,.24,.07,.06),(.27,.59,.12,.56,.23,.71),(.34,.70,.20,.82,.25,.98),(.69,.16,.94,-.17,.91,.42),(.74,.46,.89,.57,.94,.27),(.73,.62,.87,.79,.78,.66)),
    ((.31,.28,.16,.02,.07,.28),(.31,.45,.38,.62,.07,.64),(.37,.60,.20,.79,.26,.79),(.61,.20,.71,-.09,.94,.06),(.72,.25,.93,.38,.78,.46),(.72,.63,.85,.76,.81,.97)),
    ((.35,.46,.37,.14,.06,.20),(.29,.39,.13,.42,.06,.58),(.35,.67,.39,.78,.20,.98),(.68,.35,.87,.26,.85,.03),(.70,.67,.81,.95,.91,.74)),
    ((.29,.41,.25,.35,.24,.03),(.28,.46,.10,.55,.13,.68),(.34,.63,.30,.90,.16,.80),(.69,.44,.91,.18,.73,.14),(.73,.54,.90,.50,.94,.59),(.62,.65,.70,.89,.83,.98)),
    ((.29,.41,.20,.40,.12,.04),(.31,.63,.16,.78,.37,.83),(.69,.31,.91,.30,.85,.03),(.73,.42,.93,.42,.99,.68),(.74,.64,.84,.82,.67,.68),(.67,.62,.79,.83,.70,.98)),
)


def curves(start,points):
    x0,y0=start; x1,y1,x2,y2,x3,y3=points
    return [((1-t)**3*x0+3*(1-t)**2*t*x1+3*(1-t)*t*t*x2+t**3*x3,
             (1-t)**3*y0+3*(1-t)**2*t*y1+3*(1-t)*t*t*y2+t**3*y3)
            for t in (k/25 for k in range(26))]


def stroke(brush,points,thickness):
    brush.line(points,fill='#78572c',width=thickness+4,joint='curve')
    brush.line(points,fill='#679149',width=thickness,joint='curve')
    brush.line([(x,y-2) for x,y in points[1:-1]],fill='#adba63',width=max(2,thickness//4),joint='curve')
    x0,y0=points[-6]; x1,y1=points[-1]
    theta=atan2(y1-y0,x1-x0)
    for orientation,amount in ((-.68,.85),(.24,1.18)):
        heading=theta+orientation
        lng=thickness*amount
        def at(a,b):
            return (round(x1+a*cos(heading)-b*sin(heading)),round(y1+a*sin(heading)+b*cos(heading)))
        claw=[at(-.41*lng,-.32*lng),at(.05*lng,-.49*lng),at(.57*lng,-.35*lng),at(lng,.16*lng),
              at(.54*lng,.11*lng),at(.27*lng,.25*lng),at(-.22*lng,.28*lng)]
        brush.polygon(claw,fill='#d79936',outline='#784e20',width=2)
        brush.line(claw[1:5],fill='#f8dc85',width=max(2,thickness//6),joint='curve')


def tendril_sprite(core,size,rect,direction,beat,settings):
    w,h=size; x,y,right,bottom=rect
    fx,fy=right-x,bottom-y
    sx=6
    board=Image.new('RGBA',(w*sx,h*sx)); brush=ImageDraw.Draw(board)
    bounds=SIDE[beat] if direction==0 else AXIAL[beat] if direction==1 else FRONT[beat]
    mx,my=((.70,.58) if direction==0 else (.50,.56)); scale,dx,dy,cpad,limb_width=settings
    def drawpoint(xy):
        a,b=xy
        return (round((x+(mx+(a-mx)*scale+dx)*fx)*sx),round((y+(my+(b-my)*scale+dy)*fy)*sx))
    for route in bounds:
        endx,endy=route[-2:]
        base=mx+(.05 if endx>mx else -.05),my+(.06 if endy>my else -.06)
        pos=[drawpoint(xy) for xy in curves(base,route)]
        stroke(brush,pos,round(max(2,min(fx,fy)*limb_width)*sx))
    ux0,uy0=drawpoint((mx-(.20 if direction else .27)*cpad,my-.24*cpad))
    ux1,uy1=drawpoint((mx+(.20 if direction else .26)*cpad,my+.24*cpad))
    board.alpha_composite(core.resize((max(1,ux1-ux0),max(1,uy1-uy0)),RESAMPLE),(ux0,uy0))
    return board.resize(size,RESAMPLE)


def core_art():
    with Image.open(ATLAS) as picture:
        atlas=picture.convert('RGBA')
    # Crop along the carved edge of the real project medallion, before the joints.
    medallion=(1050,246,1264,588)
    contour=[(1155,248),(1182,280),(1188,312),(1223,335),(1243,364),(1260,402),(1262,465),(1241,502),
             (1208,539),(1182,554),(1155,586),(1134,558),(1098,538),(1070,500),(1057,459),
             (1050,406),(1067,368),(1084,343),(1126,310),(1138,274)]
    matte=Image.new('L',atlas.size)
    ImageDraw.Draw(matte).polygon(contour,fill=255)
    atlas.putalpha(FIT['ImageChops'].multiply(atlas.getchannel('A'),matte))
    return atlas.crop(medallion)


def load_directions():
    documented=IO['read'](SOURCE)
    root=HERE.parents[2]
    reference=root/documented['reference']['file']
    if IO['digest'](reference.read_bytes())!=documented['reference']['sha256']:
        raise ValueError('original jade tendril reference changed')
    if IO['digest'](ATLAS.read_bytes())!=documented['output']['sha256']:
        raise ValueError('selected transparent directional atlas changed')
    return core_art()


def place_tendrils(art, crest, source, direction, limits, row):
    index=row['index']
    pose=POSES[index]
    target=[MASK(source,key) for key in LEVELS]
    out=tendril_sprite(crest,source.size,target[0].getbbox(),direction,index%6,pose)
    mode=row['pixelMode']
    safe=FIT['clear_face_edge'](out,limits,mode)
    score=FIT['evaluate'](safe,target,limits,mode) if safe is not None else None
    if score is None or score<.48:
        raise ValueError(f'jade tendril frame {index} fails the native protected visibility')
    return safe,{'profile':'original jade medallion, individually posed cords and gold claws',
                 'rig':pose,'alphaOverlap':round(score,4)}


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
        image,notes[i]=place_tendrils(art,views,old[i],d,limits.get(i,()),row)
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
    if (item['category'],item['resource_id'])!=('fpack',141):
        raise ValueError('fixed jade tendril registration changed')
    paths=[f'object/fpack/fpack141_{a}.img' for a in EXPECTED]
    icon='res/uiRes/icon/fpack/fpack141.img'
    icons={r['nativePath']:r for r in IO['read'](W['ICONS'])['items']}
    if baseline:
        have={r['nativePath'].casefold():r['installedSha256'] for r in IO['read'](baseline)['resources']}
        if have.get(icon.casefold())!=icons[icon]['sha256'] or any(p.casefold() in have for p in paths):
            raise ValueError('exact original title or stock route is absent from candidate')
        selection={'baseline':IO['record'](baseline.resolve()),'itemId':ID,'resourceId':141,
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
            raise ValueError('fixed jade tendril mount unavailable')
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
    print('3837 preserves 24 standing and 24 walking cels')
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
