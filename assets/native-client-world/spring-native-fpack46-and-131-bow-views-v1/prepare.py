"""Draw the gold-heart bow and the jade feather bow in separate native views."""

import argparse
from configparser import ConfigParser
from math import sin, cos, pi
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
BOW = runpy.run_path(str(HERE.parent/'spring-native-fpack137-jade-bow-v1/prepare.py'))
IO,BACK,SHARED,HALO,FIT,WORLD,READER,SHOP,CODEC,CELLS,MASK,LEVELS = (
    BOW[k] for k in ('IO','BACK','SHARED','HALO','FIT','WORLD','READER','SHOP','CODEC','CELLS','MASK','LEVELS')
)
RACKET = BOW['RACKET']
ITEMS = {
    1559: (46,'28cc3cb04fe4600830cbdeedc6dfc585a3f3fa328d8751c38a85dbc8282897b3',
           'c03bca7933eca4d3bccdedb63b0aa4ccf0e2626f9e2fde99f83324ba9c194c7b'),
    3047: (131,'08b6110aa3a1f08607a7c78b78eab9cc13e8c8ba7289b1b5bb52f77e540aecad',
           '29a3915df678471a19020dda1815a6620429ab782c728a03aeb41a01be713d96'),
}
ACTIONS = ('stand','walk')
SS = 5
BEATS = (0,.02,.039,0.,-.024,-.039)


def pencil(size,flip,warp):
    panel = Image.new('RGBA',(size[0]*SS,size[1]*SS))
    brush = ImageDraw.Draw(panel)
    width,height,dip = warp

    def at(x,y):
        x = (x-.50)*width+.50+dip*(1-y)
        y = (y-.52)*height+.52
        return round((1-x if flip else x)*panel.width),round(y*panel.height)

    def line(points,color,thickness):
        brush.line([at(x,y) for x,y in points],fill=color,width=max(1,round(thickness*SS)),joint='curve')

    def poly(points,fill,edge=None,thickness=1):
        brush.polygon([at(x,y) for x,y in points],fill=fill,outline=edge,width=max(1,round(thickness*SS)))

    return panel,brush,at,line,poly


def curl(line,center,span,twist,color,thickness):
    x,y = center
    rx,ry = span
    points = []
    for i in range(16):
        a = (twist+i*.112)*pi
        fade = 1-i*.045
        points.append((x+sin(a)*rx*fade,y+cos(a)*ry*fade))
    line(points,color,thickness)


def rose_bow(size,direction,phase,warp):
    side = direction in (0,2)
    flip = direction in (2,3)
    panel,d,at,line,poly = pencil(size,flip,warp)
    if side:
        branch = ((.78,.072),(.85,.13),(.69,.20),(.58,.27),(.63,.34),(.74,.40),(.70,.51),
                  (.61,.62),(.51,.73),(.39,.82),(.47,.94),(.59,.965),(.66,.902))
        spear = ((.11,.045),(.42,.117),(.76,.191),(.91,.235))
        heart = (.59,.49)
        scrolls = ((.70,.23),(.44,.80))
        dimensions = (.19,.074)
        stripe = ((.104,.15),(.135,.32),(.21,.49),(.23,.62),(.22,.79))
    else:
        branch = ((.84,.044),(.76,.105),(.65,.165),(.57,.30),(.62,.38),(.72,.51),(.81,.62),
                  (.84,.74),(.82,.88),(.76,.957),(.67,.934),(.66,.875))
        spear = ((.112,.147),(.32,.167),(.53,.237),(.77,.332))
        heart = (.64,.43)
        scrolls = ((.64,.23),(.79,.75))
        dimensions = (.104,.085)
        stripe = ((.22,.15),(.266,.364),(.403,.527),(.39,.67),(.16,.88),(.082,.935))
    width = max(2.3,size[0]*(.225 if side else .153))
    line(branch,'#a95146',width*1.20)
    line(branch,'#e09380',width)
    line(branch[1:11],'#f1b499',width*.56)
    line(branch[2:9],'#f8c89a',width*.22)
    line((branch[0],branch[-2]),'#fff0d4',.69)
    line(stripe,(255,236,211,192),.82 if side else 1.16)
    for i,p in enumerate(scrolls):
        curl(line,p,dimensions,phase*.027+i*.88,'#a77243',width*.83)
        curl(line,p,dimensions,phase*.027+i*.88,'#edbc72',width*.64)
        curl(line,p,dimensions,phase*.027+i*.88,'#ffe2a2',width*.24)
    line(spear,'#9c663b',width*.75)
    line(spear,'#e9b970',width*.46)
    x,y = spear[0]
    poly(((x-.11,y+.018),(x+.115,y-.022),(x+.05,y+.053)), '#eac486','#ab6c47',.58)
    x,y = spear[-1]
    poly(((x-.08,y-.034),(x+.074,y-.028),(x+.108,y+.038),(x+.043,y+.077)), '#db9c96','#905349',.58)
    cx,cy = heart
    shape = ((cx-.13,cy-.05),(cx-.10,cy-.10),(cx-.044,cy-.11),(cx,cy-.069),
             (cx+.041,cy-.11),(cx+.105,cy-.098),(cx+.127,cy-.047),(cx+.091,cy+.030),(cx,cy+.108),(cx-.089,cy+.030))
    poly(shape,'#b3404b','#ebbc77',.92)
    line(((cx-.082,cy-.048),(cx-.062,cy-.067),(cx-.029,cy-.053)),'#f4918a',.67)
    return panel.resize(size,Image.Resampling.LANCZOS)


def feather(poly,start,end,diameter,gold):
    sx,sy = start
    ex,ey = end
    dx,dy = ex-sx,ey-sy
    warp = ((sx,sy),(sx+dx*.22-dy*diameter,sy+dy*.22+dx*diameter),
            (sx+dx*.55-dy*diameter,sy+dy*.55+dx*diameter),(ex,ey),
            (sx+dx*.70+dy*diameter,sy+dy*.70-dx*diameter),(sx+dx*.27+dy*diameter,sy+dy*.27-dx*diameter))
    poly(warp,'#d4933f' if gold else '#548f77','#7d5335' if gold else '#305943',.7)


def feather_bow(size,direction,phase,warp):
    side = direction in (0,2)
    flip = direction in (2,3)
    panel,d,at,line,poly = pencil(size,flip,warp)
    if side:
        stem = ((.87,.17),(.79,.102),(.658,.125),(.527,.232),(.362,.33),(.278,.407),(.331,.488),
                (.468,.548),(.635,.626),(.756,.713),(.825,.815),(.808,.913),(.762,.968),(.655,.951),(.598,.878))
        mantle = ((.55,.126),(.723,.139),(.893,.225),(.941,.371),(.905,.478),(.878,.643),(.967,.777),
                  (.934,.875),(.791,.955),(.643,.945),(.46,.833),(.411,.696),(.233,.606),(.173,.51),
                  (.239,.332),(.328,.264))
        forward = (.56,.237)
        plume = ((.051,.175),(.155,.198),(.260,.092))
        parallel = ((.155,.720),(.145,.796),(.34,.881))
    else:
        stem = ((.802,.137),(.731,.055),(.663,.112),(.647,.230),(.711,.339),(.806,.423),
                (.766,.502),(.642,.574),(.488,.615),(.422,.719),(.519,.844),(.64,.901),(.605,.969),(.518,.959),(.427,.915))
        mantle = ((.383,.212),(.521,.244),(.642,.354),(.77,.458),(.879,.562),(.908,.651),(.853,.775),
                  (.777,.853),(.646,.907),(.49,.919),(.386,.861),(.285,.729),(.327,.611),(.259,.505),(.223,.389),(.269,.247))
        forward = (.394,.368)
        plume = ((.245,.17),(.186,.261),(.321,.203))
        parallel = ((.027,.657),(.079,.738),(.262,.86))
    width = size[0]*(.207 if side else .177)
    poly(mantle,'#467d66','#305a48',1.1)
    for idx,point in enumerate(plume):
        feather(poly,forward,(point[0]+BEATS[phase]*.24,point[1]),.40-idx*.074,True)
        line((forward,point),'#efbe6d',.59)
    back = (mantle[10][0]+.045,mantle[10][1]-.14)
    for idx,point in enumerate(parallel):
        feather(poly,back,point,.28-idx*.052,True)
        line((back,point),'#f1b765',.53)
    line(stem,'#365442',width*1.13)
    line(stem,'#408970',width*.91)
    line(stem[1:-1],'#75b490',width*.53)
    line(stem[2:9],'#afd0a1',width*.205)
    curl(line,stem[1],(.076,.068),phase*.03,'#c9c786',width*.29)
    curl(line,stem[-3],(.084,.062),.75,'#d6cb8e',width*.27)
    line((stem[0],stem[-2]),'#f6e7c4',.71)
    x,y = stem[6]
    for displacement in (-.048,.019,.075):
        line(((x-width/size[0]*.41,y+displacement+.011),(x+width/size[0]*.42,y+displacement-.022)),
             '#d7ab59',max(1.05,width*.21))
    return panel.resize(size,Image.Resampling.LANCZOS)


def rose_end(size,direction,phase,warp,inward=0):
    panel,d,at,line,poly = pencil(size,direction==3,warp)
    branch = ((.905,.051),(.908,.112),(.845,.186),(.747,.241),(.696,.282),(.688,.391),(.766,.45),
              (.830,.497),(.868,.573),(.863,.671),(.819,.746),(.831,.821),(.867,.914),(.821,.959))
    width = size[0]*.156
    if inward:
        branch = tuple((x-.11*sin(pi*y)**2,y) for x,y in branch)
    line(branch,'#a66c53',width*(.72 if inward else 1.22))
    line(branch,'#df9a7b',width*(.58 if inward else 1.))
    line(branch[:9],'#a66c53',width*(1.26 if inward else 1.22))
    line(branch[:9],'#df9a7b',width*(1.02 if inward else 1.))
    line(branch[1:-1],'#efb997',width*.43)
    line(branch[3:10],'#f4c681',width*.25)
    curl(line,branch[0],(.068,.095),.17,'#f3cf81',width*.83)
    curl(line,branch[-1],(.083,.088),.72,'#ead197',width*.67)
    line((branch[0],branch[-1]),(253,237,209,205),.68)
    wire = ((.084,.155),(.198,.283),(.29,.405),(.425,.51),(.369,.615),(.247,.719),(.176,.773))
    line(wire,(249,218,176,217),.93)
    arrow = ((.073 if inward else .112,.151),(.267,.136),(.418,.15),(.614,.208),(.720,.277))
    line(arrow,'#935d3e',width*.82)
    line(arrow,'#edb76b',width*.54)
    form = ((.044,.058),(.162,.108),(.179,.192),(.100,.228),(.047,.195))
    poly(tuple((x-(.054 if inward else 0),y) for x,y in form), '#e6bb7a','#ac774c',.71)
    if inward > 1:
        lifted = ((.018,.201),(.04,.115),(.095,.089),(.126,.140),(.152,.178),(.28,.182),(.42,.171),
                  (.53,.158),(.57,.209),(.432,.247),(.291,.251),(.192,.292),(.091,.292),(.045,.268))
        poly(lifted,'#d5a365','#895d43',.68)
        line(lifted[3:8],'#f4d28c',.71)
        line(((.41,.498),(.454,.557),(.42,.609),(.349,.663)),(252,218,172,212),1.36)
    poly(((.637,.201),(.760,.245),(.794,.303),(.693,.289)), '#e6be72','#a9744b',.62)
    curl(line,(.185,.815),(.127,.116),phase*.017,'#a14f48',width*.97)
    curl(line,(.185,.815),(.127,.116),phase*.017,'#e1a185',width*.76)
    heart = ((.068,.801),(.078,.737),(.144,.71),(.205,.753),(.253,.718),(.313,.778),(.286,.842),
             (.211,.915),(.131,.895))
    poly(tuple((x-(.060 if inward else 0),y) for x,y in heart),'#ae4550','#edb772',.88)
    line(((.087,.767),(.13,.748),(.176,.775)),'#ed8a81',.66)
    return panel.resize(size,Image.Resampling.LANCZOS)


def jade_end(size,direction,phase,warp):
    panel,d,at,line,poly = pencil(size,direction==3,warp)
    arm = ((.272,.214),(.364,.186),(.439,.208),(.493,.302),(.523,.397),(.616,.481),(.739,.524),(.818,.569),
           (.910,.642),(.927,.718),(.885,.772),(.811,.819),(.750,.888),(.659,.895),(.575,.956),(.425,.965),
           (.365,.913),(.416,.820),(.506,.759),(.494,.673),(.426,.606),(.330,.510),(.270,.428),(.222,.334))
    poly(arm,'#427961','#335c47',1.02)
    spine = ((.293,.287),(.386,.321),(.484,.463),(.586,.579),(.727,.617),(.810,.670),(.814,.739),
             (.735,.817),(.619,.880),(.527,.916),(.442,.898))
    width = size[0]*.111
    line(spine,'#2b5d48',width*1.2)
    line(spine,'#6aa67e',width*.86)
    line(spine[1:8],'#a7c397',width*.22)
    top_hook = ((.663,.050),(.730,.063),(.787,.154),(.772,.211),(.798,.259),(.869,.313),(.903,.419),
                (.905,.463),(.855,.519),(.796,.564),(.717,.582))
    line(top_hook,'#325a48',width*1.14)
    line(top_hook,'#4d9875',width*.92)
    line(top_hook[1:9],'#91ba8a',width*.40)
    curl(line,(.686,.069),(.05,.066),.15,'#c2c188',width*.28)
    line((top_hook[0],spine[-1]),(242,226,190,169),.77)
    lower = (.50,.830)
    for i,tip in enumerate(((.062,.72),(.018,.656),(.204,.708))):
        feather(poly,lower,tip,.41-i*.072,True)
        line((lower,tip),'#f2ad5a',.55)
    for i,tip in enumerate(((.204,.208),(.289,.189),(.323,.135))):
        feather(poly,(.462,.379),tip,.31-i*.055,True)
        line(((.462,.379),tip),'#efc17d',.56)
    for i,tip in enumerate(((.644,.072),(.718,.034),(.799,.145))):
        feather(poly,(.762,.299),tip,.31-i*.042,True)
    for disp in (-.048,.005,.054):
        line(((.534+disp,.548+disp),(.586+disp,.481+disp)),'#d4a25a',1.19)
    return panel.resize(size,Image.Resampling.LANCZOS)


def position(art,stock,direction,limits,row,item):
    targets = [MASK(stock,k) for k in LEVELS]
    bounds = targets[0].getbbox()
    px = row['pixelMode']
    phases = row['index']%6
    renderer = rose_bow if item == 1559 else feather_bow
    end = rose_end if item == 1559 else jade_end
    best = None

    def take(proposal, label):
        nonlocal best
        if proposal is None:
            return
        trimmed = FIT['clear_face_edge'](proposal,limits,px)
        score = FIT['evaluate'](trimmed,targets,limits,px) if trimmed is not None else None
        if score is not None and (best is None or score > best[0]):
            best = score,trimmed,label

    for width in (.82,.92,1.,1.12):
        for height in (.91,1.,1.12):
            for drift in (-.12,-.045,.0,.045,.11):
                warp = (width,height,drift+BEATS[phases])
                frame = renderer(stock.size,direction,phases,warp)
                take(frame,{'profile':list(warp),'cel':'original palette and separately drawn limbs'})
                if direction in (1,3):
                    view = end(stock.size,direction,phases,warp)
                    take(view,{'profile':list(warp),'cel':'distinct end-on curves and detached inlay'})
                    if item == 1559:
                        for lift in (1,2):
                            folded = rose_end(stock.size,direction,phases,warp,inward=lift)
                            take(folded,{'profile':list(warp),'lift':lift,'cel':'inward limb and independent arrow edge'})
    base_angle = (-13,-26,13,26)[direction] if item == 1559 else (4,-18,-4,18)[direction]
    for delta in (-22,-11,0,11,22):
        rotated = FIT['transform'](art,base_angle+delta,direction in (2,3))
        for stretch in ((1,1),(.92,1.05),(1.1,.95),(1.12,1.12)):
            part = FIT['pose_window'](rotated,stock.size,bounds,3.1,(0,0),1.0,stretch)
            take(part,{'angle':base_angle+delta,'cel':'owned original bent limb and directional profile'})
    if best is not None and best[0] < .54:
        base,details = best[1:]
        for dx,dy in ((-2,0),(-1,0),(1,0),(2,0),(0,-2),(0,-1),(0,1),(0,2),(-1,1),(1,-1),(-1,-1),(1,1)):
            place = Image.new('RGBA',stock.size)
            place.alpha_composite(base,(dx,dy))
            take(place,{**details,'fineShift':[dx,dy]})
        base,details = best[1:]
        for angle in (-10,-7,-4,4,7,10):
            turn = base.convert('RGBa').rotate(angle,resample=Image.Resampling.BICUBIC).convert('RGBA')
            for movement in ((0,0),(-1,0),(1,0),(0,-1),(0,1)):
                nudged = Image.new('RGBA',stock.size)
                nudged.alpha_composite(turn,movement)
                take(nudged,{**details,'trimTurn':[angle,*movement]})
    if item == 1559 and direction in (1,3) and best is not None and best[0] < .52:
        base,details = best[1:]
        # The heart and arrow fletching hang opposite the main limb and can
        # lift independently at the tight turn without rotating the bow.
        width,height = base.size
        left,right = (0,round(width*.43)) if direction==1 else (round(width*.57),width)
        top = round(height*.65)
        detail = base.crop((left,top,right,height))
        fixed = base.copy()
        fixed.paste((0,0,0,0),(left,top,right,height))
        for dx in (-2,-1,0,1):
            for dy in (-3,-2,-1,0):
                lifted = fixed.copy()
                lifted.alpha_composite(detail,(left+dx,top+dy))
                take(lifted,{**details,'independentHeartShift':[dx,dy]})
        base,details = best[1:]
        tip_y = round(height*.84)
        tip_box = targets[1].crop((0,tip_y,width,height)).getbbox()
        if tip_box is not None:
            x0,y0,x1,y1 = tip_box
            tip_width,tip_height = x1-x0,y1-y0
            scroll = Image.new('RGBA',(tip_width*SS,tip_height*SS))
            draw = ImageDraw.Draw(scroll)
            draw.ellipse((1,1,scroll.width-2,scroll.height-2),fill='#d8a267',outline='#9b684b',width=3)
            draw.arc((3,2,scroll.width-4,scroll.height-3),15,320,fill='#f6d696',width=5)
            addition = base.copy()
            addition.alpha_composite(scroll.resize((tip_width,tip_height),Image.Resampling.LANCZOS),(x0,tip_y+y0))
            take(addition,{**details,'independentGoldCurl':[x0,tip_y+y0,tip_width,tip_height]})
        base,details = best[1:]
        left,right = (0,round(width*.68)) if direction==1 else (round(width*.32),width)
        top,bottom = round(height*.092),round(height*.31)
        edge = base.crop((left,top,right,bottom))
        fixed = base.copy()
        fixed.paste((0,0,0,0),(left,top,right,bottom))
        for offset in (1,2,3,4,5):
            moved = fixed.copy()
            moved.alpha_composite(edge,(left+(-offset if direction==1 else offset),top))
            take(moved,{**details,'independentArrowShift':offset})
    if best is None or best[0] < .48:
        diagnostic = None if best is None else round(best[0],4)
        raise ValueError(f'{item} frame {row["index"]} exceeds the face or contour budget: {diagnostic}')
    return best[1],{**best[2],'direction':direction,'phase':phases,'alphaOverlap':round(best[0],4)}


def build(check,client):
    registry = IO['read'](BACK['CATALOG'])
    catalog = {row['item_id']:row for row in registry['items']}
    icons = {entry['nativePath']:entry for entry in IO['read'](RACKET['W']['ICONS'])['items']}
    actors = SHARED['load_actors'](IO['read'](HALO['SOURCE'])['previewRoleLayers'])
    bank = RACKET['build_bank']
    actual,sources,previews,evidence,originals,selections = [],[],[],[],{},[]
    with ZipFile(SHARED['ARCHIVE']) as archive:
        prefix = SHARED['PREFIX']
        if IO['digest'](archive.read(registry['sourceMember'])) != registry['sourceMemberSha256']:
            raise ValueError('The fixed catalog changed')
        index = READER.parse_index(archive.read(prefix+'data/object.idx'),archive.getinfo(prefix+'data/object.pkg').file_size)
        packed = {row['path'].replace('\\','/').casefold() for row in index['entries']}
        offers,_ = SHOP['shop_routes'](archive.read(SHOP['SHOP']))
        layer = BACK['BACK']['LAYER_PATH']
        raw_layers = archive.read(prefix+layer)
        config = ConfigParser(interpolation=None)
        config.read_string(raw_layers.decode('gb18030'))
        for item,(resource,stock_sha,icon_sha) in ITEMS.items():
            published = catalog[item]
            paths = [f'object/fpack/fpack{resource}_{action}.img' for action in ACTIONS]
            if ((published['category'],published['resource_id']) != ('fpack',resource) or item not in offers
                or not set(paths)<=set(published['installed_files']) or any(path in packed for path in paths)):
                raise ValueError(f'{item}: registered native gear changed')
            icon = f'res/uiRes/icon/fpack/fpack{resource}.img'
            selection = {'itemId':item,'resourceId':resource,'iconPath':icon,'iconSha256':icon_sha,'nativePaths':paths}
            if icons[icon]['sha256'] != icon_sha or client and IO['digest']((client/icon).read_bytes()) != icon_sha:
                raise ValueError(f'{item}: the original icon no longer matches its art receipt')
            selections.append(selection)
            art,refs = BACK['own_art'](selection,icons)

            def at_slot(artwork,stock,direction,limits,row):
                return position(artwork,stock,direction,limits,row,item)

            bank.__globals__.update(EXPECTED={action:(24,stock_sha) for action in ACTIONS},place_racket=at_slot)
            for path,action in zip(paths,ACTIONS,strict=True):
                depth = {d:{p:config.getint(action,f'{v}_z_{d}') for p,v in RACKET['W']['PARTS']}
                         for d in SHARED['DIRECTIONS']}
                raw = archive.read(prefix+path)
                if client and (client/path).read_bytes()!=raw:
                    raise ValueError(f'Original active source changed for {path}')
                payload,meta,frames,facts = bank(raw,action,art,actors,depth)
                folder = HERE/str(item)/action
                link = {'nativePath':path,'sourceSha256':IO['digest'](raw),'sourceLoose':True,'sourcePacked':False}
                pictures = [{'index':n,**IO['png_write'](folder/f'{n:02}.png',pic,check)} for n,pic in frames.items()]
                actual.append({**link,**IO['write'](folder/Path(path).name,payload,check),'frames':pictures})
                sources.append({**link,'metadata':meta});originals[path]=raw
                evidence.append({'nativePath':path,'originalArt':refs,'frames':facts})
                board = FIT['contact']([(item,meta,frames)],actors,depth)
                previews.append(IO['png_write'](HERE/str(item)/f'{action}-preview.png',board,check))
    pinned = IO['json_write'](HERE/'selection.json',{'items':selections},check)
    proof = IO['json_write'](HERE/'render-evidence.json',{'selection':pinned,'items':evidence,'preview':previews,
                           'mountDepth':{'nativePath':layer,'sha256':IO['digest'](raw_layers)}},check)
    contract = IO['json_write'](HERE/'source-contract.json',{'sourceArchiveSha256':registry['sourceArchiveSha256'],
                              'items':sources},check)
    manifest = HERE/'manifest.json'
    record = IO['json_write'](manifest,{'schemaVersion':1,'purpose':__doc__,'sourceContract':contract,
                                       'renderEvidence':proof,'items':actual},check)
    print('Two independently drawn bows and 96 native frames verified')
    return manifest,record,originals,actual


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--client-root',type=Path)
    parser.add_argument('--fixture',action='store_true')
    parser.add_argument('--check',action='store_true')
    args = parser.parse_args()
    output = build(args.check,args.client_root)
    if args.fixture:
        WORLD['exercise'](*output,args.check)


if __name__=='__main__':
    main()
