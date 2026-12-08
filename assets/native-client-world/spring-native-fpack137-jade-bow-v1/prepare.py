"""Register separately painted jade bow limbs, silk inlay and the gold feather accent."""

import argparse
from configparser import ConfigParser
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageDraw


HERE = Path(__file__).resolve().parent
RACKET = runpy.run_path(str(HERE.parent/'spring-native-fpack139-racket-shuttle-v1/prepare.py'))
IO,BACK,SHARED,HALO,FIT,WORLD,READER,SHOP,CODEC,CELLS,MASK,LEVELS = (
    RACKET[k] for k in ('IO','BACK','SHARED','HALO','FIT','WORLD','READER','SHOP','CODEC','CELLS','MASK','LEVELS')
)
ID,RESOURCE = 3764,137
SOURCE_HASH = '2ec91604b2b73478b9f587136d4f603a481e2b733a7186042e05703a8af66b23'
SOURCE_ICON_HASH = 'ce658ac7adaaa8f6eec9a599ab383207775a039b9c903230b4605f5342d944ec'
ACTIONS = ('stand','walk')
SWING = (0,-.023,.036,0,.030,-.023)
RESAMPLE = Image.Resampling.LANCZOS


def trace(draw,points,screen,flip,warp,color,edge=None,width=0):
    xy = []
    for x,y in points:
        x = (x-.5)*warp[0]+.5+warp[1]*(1-y)
        y = y*warp[2]+warp[3]
        xy.append((round((1-x if flip else x)*screen[0]),round(y*screen[1])))
    draw.polygon(xy,fill=color,outline=edge,width=width)
    return xy


def feather_inlay(pane,start,end):
    brushwork = Image.new('RGBA',pane.size)
    d = ImageDraw.Draw(brushwork)
    sx,sy = start
    ex,ey = end
    dx,dy = ex-sx,ey-sy
    d.line((start,end),fill='#dcad67',width=6,joint='curve')
    for phase in (.16,.24,.32):
        x,y = round(sx+dx*phase),round(sy+dy*phase)
        d.line((x-round(dy*.09),y+round(dx*.09),x,y,x+round(dy*.07),y-round(dx*.07)),
               fill='#f5ddac',width=4,joint='curve')
    alpha = pane.getchannel('A')
    brushwork.putalpha(ImageChops.multiply(brushwork.getchannel('A'),alpha))
    pane.alpha_composite(brushwork)
    pane.putalpha(alpha)


def bow_profile(size,direction,warp):
    w,h = size
    board = Image.new('RGBA',(w*5,h*5))
    brush = ImageDraw.Draw(board)
    lateral = direction in (0,2)
    flip = direction in (2,3)
    curve = ((.135,.014),(.193,.033),(.24,.142),(.31,.217),(.386,.253),(.46,.302),(.506,.388),
             (.495,.496),(.425,.553),(.339,.595),(.282,.664),(.238,.737),(.203,.828),(.21,.901),
             (.174,.986),(.121,.980),(.116,.921),(.143,.870),(.138,.796),(.168,.706),(.204,.611),
             (.259,.532),(.32,.465),(.359,.402),(.322,.339),(.264,.282),(.212,.202),(.156,.157))
    if not lateral:
        curve = tuple((x*.763,y) for x,y in curve)
    p = trace(brush,curve,board.size,flip,warp,'#427865','#81512c',5)
    brush.line(p[:16],fill='#dcac5f',width=8,joint='curve')
    brush.line(p[3:14],fill='#81ad72',width=5,joint='curve')
    # A soft ivory line suggests the decorative bowstring without filling its opening.
    brush.line((p[1],p[15]),fill=(255,237,198,205),width=3)

    sleeve = ((.062,.213),(.152,.227),(.205,.325),(.254,.384),(.357,.429),(.424,.423),(.494,.345),
              (.572,.304),(.678,.257),(.776,.266),(.875,.307),(.926,.298),(.957,.275),(.982,.303),
              (.949,.357),(.853,.392),(.773,.414),(.674,.436),(.612,.489),(.586,.547),(.618,.635),
              (.681,.698),(.75,.77),(.766,.866),(.687,.904),(.589,.855),(.544,.802),(.496,.761),
              (.472,.694),(.396,.623),(.317,.586),(.28,.515),(.234,.466),(.156,.427),(.103,.384),(.044,.307))
    if not lateral:
        sleeve = tuple((x*.91,y if y < .467 else y*.92) for x,y in sleeve)
    q = trace(brush,sleeve,board.size,flip,warp,'#39745f','#764d31',4)
    brush.line(q[6:18],fill='#eabb66',width=6,joint='curve')
    brush.line(q[22:32],fill='#6b9b75',width=7,joint='curve')

    fletch = ((.094,.242),(.141,.252),(.21,.343),(.281,.383),(.326,.428),(.299,.476),(.24,.467),
              (.163,.416),(.093,.379),(.039,.318),(.035,.277))
    s = trace(brush,fletch,board.size,flip,warp,'#b94d38','#713f31',4)
    brush.line((s[1],s[3],s[5],s[6]),fill='#ee8459',width=5,joint='curve')
    plectrum = ((.615,.434),(.589,.504),(.617,.563),(.670,.615),(.730,.694),(.757,.778),(.725,.845),
                (.678,.841),(.636,.785),(.598,.709),(.557,.664),(.537,.603),(.551,.521))
    r = trace(brush,plectrum,board.size,flip,warp,'#bd613c','#7c5839',4)
    brush.line((r[0],r[2],r[4],r[7]),fill='#f0b666',width=6,joint='curve')
    grip = q[18]
    brush.ellipse((grip[0]-9,grip[1]-9,grip[0]+9,grip[1]+9),fill='#62a37c',outline='#e5bb71',width=4)
    brush.ellipse((grip[0]-4,grip[1]-6,grip[0]+1,grip[1]-1),fill='#b0dfb0')
    feather_inlay(board,((r[0][0]+r[12][0])//2,(r[0][1]+r[12][1])//2),
                  ((r[5][0]+r[8][0])//2,(r[5][1]+r[8][1])//2))
    return board.resize(size,RESAMPLE)


def end_view(size,direction,warp,drift):
    width,height = size
    pane = Image.new('RGBA',(width*5,height*5))
    draw = ImageDraw.Draw(pane)
    flip = direction == 3
    near = ((.148,.006),(.188,.063),(.229,.141),(.274,.178),(.348,.216),(.383,.267),(.315,.305),
            (.282,.336),(.303,.414),(.254,.469),(.202,.501),(.184,.576),(.156,.621),(.136,.702),
            (.113,.788),(.110,.870),(.064,.994),(.031,.974),(.055,.858),(.063,.755),(.081,.630),
            (.106,.527),(.136,.437),(.139,.377),(.112,.342),(.061,.327),(.007,.275),(.027,.232),
            (.072,.233),(.144,.280),(.180,.258),(.183,.195),(.154,.147),(.111,.091),(.090,.039))
    near = tuple((x+drift*(.4+.6*y),y) for x,y in near)
    p = trace(draw,near,pane.size,flip,warp,'#497b62','#744c33',4)
    draw.line(p[:17],fill='#e9b561',width=7,joint='curve')
    draw.line(p[18:27],fill='#84af79',width=5,joint='curve')
    lobe = ((.414,.249),(.468,.207),(.557,.185),(.631,.206),(.696,.243),(.743,.263),
            (.817,.285),(.894,.273),(.962,.225),(.979,.255),(.953,.301),(.900,.331),(.862,.315),
            (.816,.326),(.721,.324),(.667,.309),(.562,.321),(.449,.364),(.422,.350))
    q = trace(draw,lobe,pane.size,flip,warp,'#568e6b','#8b6040',4)
    draw.line(q[3:12],fill='#dfad62',width=7,joint='curve')
    draw.line(q[0:5],fill='#b5ce87',width=5,joint='curve')
    pendant = ((.356,.423),(.427,.436),(.479,.458),(.520,.462),(.533,.500),(.616,.482),
               (.669,.506),(.690,.552),(.690,.648),(.652,.731),(.608,.783),(.601,.840),
               (.549,.910),(.470,.960),(.431,.927),(.445,.859),(.421,.802),(.436,.719),
               (.399,.657),(.415,.593),(.376,.530))
    pendant = tuple((.54+(x-.54)*(1-abs(drift)*2.2)+drift*.46,y) for x,y in pendant)
    r = trace(draw,pendant,pane.size,flip,warp,'#ae563e','#7b5034',5)
    draw.line(r[5:14],fill='#d79e60',width=7,joint='curve')
    draw.line(r[7:12],fill='#ec8d53',width=4,joint='curve')
    # Ivory feather edges and the tiny jade hinge sit apart from the near bow.
    fletch = ((.028,.248),(.077,.220),(.151,.273),(.174,.315),(.128,.348),(.066,.331),(.011,.299))
    t = trace(draw,fletch,pane.size,flip,warp,'#e8cf9b','#8f633e',3)
    draw.line(t[:5],fill='#fff1c9',width=4,joint='curve')
    gem = p[10]
    draw.ellipse((gem[0]-8,gem[1]-8,gem[0]+8,gem[1]+8),fill='#75aa7e',outline='#dcb774',width=4)
    string = Image.new('RGBA',pane.size)
    ImageDraw.Draw(string).line([p[0],p[16]],fill=(253,230,193,173),width=3)
    pane.alpha_composite(string)
    feather_inlay(pane,((r[4][0]+r[18][0])//2,(r[4][1]+r[18][1])//2),
                  ((r[12][0]+r[14][0])//2,(r[12][1]+r[14][1])//2))
    return pane.resize(size,RESAMPLE)


def atom_profile(painted,source,direction,limits,row):
    targets = [MASK(source,k) for k in LEVELS]
    outer = targets[0].getbbox()
    if outer is None:
        raise ValueError('The solid bow route unexpectedly became empty')
    components = CELLS['component_layout'](targets[0])
    best = None

    def consider(canvas, description):
        nonlocal best
        allowed = FIT['clear_face_edge'](canvas,limits,row['pixelMode'])
        if allowed is None:
            return
        score = FIT['evaluate'](allowed,targets,limits,row['pixelMode'])
        if score is not None and (best is None or score > best[0]):
            best = score,allowed,description

    beat = row['index']%6
    for width in (.85,.94,1,1.06,1.14):
        for shift in (-.085,0,.085):
            for stretch in (.92,1.00,1.05):
                profile = (width,shift+SWING[beat],stretch,(1-stretch)*.4)
                render = bow_profile(source.size,direction,profile)
                consider(render,{'view':direction,'proportion':list(profile),'cel':'drawn bow limbs and separate inlay'})
                if direction in (1,3):
                    for drift in (0,.047,.086):
                        rear = end_view(source.size,direction,profile,drift)
                        consider(rear,{'view':direction,'proportion':list(profile),'limbDrift':drift,
                                       'cel':'drawn end-on limb and separate pendant'})

    # The scanned mother art provides the red/green material and gilded arrow
    # accent for the alternative cel. Its two pieces are never stretched as one.
    limb = CELLS['part'](painted,(0,0,.70,1))
    ornament = CELLS['part'](painted,(.43,.26,1,.98))
    for angle in (-38,-23,-10,0,12,25,40,60):
        ink = FIT['transform'](limb,angle,direction in (2,3))
        for extent in (.85,1,1.08):
            main = FIT['pose_window'](ink,source.size,outer,3.6,(0,0),extent)
            if main is None:
                continue
            render = main.copy()
            for region in components[1:4]:
                part = FIT['pose_window'](ornament,source.size,region['box'],3.2)
                if part is not None:
                    render.alpha_composite(part)
            consider(render,{'view':direction,'turn':angle,'scale':extent,'cel':'mother art split limb and gold accent'})
    if best is None or best[0] < .48:
        got = None if best is None else round(best[0],4)
        raise ValueError(f'Bow cel {row["index"]} violates its native face or contour budget ({got})')
    return best[1],{**best[2],'alphaOverlap':round(best[0],4)}


def build(check,client):
    registry = IO['read'](BACK['CATALOG'])
    item = next(row for row in registry['items'] if row['item_id']==ID)
    paths = [f'object/fpack/fpack{RESOURCE}_{action}.img' for action in ACTIONS]
    if (item['category'],item['resource_id']) != ('fpack',RESOURCE) or not set(paths)<=set(item['installed_files']):
        raise ValueError('The exact native jade bow inventory route changed')
    icons = {entry['nativePath']:entry for entry in IO['read'](RACKET['W']['ICONS'])['items']}
    icon = f'res/uiRes/icon/fpack/fpack{RESOURCE}.img'
    selection = {'itemId':ID,'resourceId':RESOURCE,'iconPath':icon,'iconSha256':SOURCE_ICON_HASH,'nativePaths':paths}
    if icons[icon]['sha256'] != SOURCE_ICON_HASH or client and IO['digest']((client/icon).read_bytes()) != SOURCE_ICON_HASH:
        raise ValueError('The original olive-jade inventory icon no longer matches its artwork evidence')
    pinned = IO['json_write'](HERE/'selection.json',selection,check)
    art,refs = BACK['own_art'](selection,icons)
    actors = SHARED['load_actors'](IO['read'](HALO['SOURCE'])['previewRoleLayers'])
    bank = RACKET['build_bank']
    bank.__globals__.update(EXPECTED={action:(24,SOURCE_HASH) for action in ACTIONS},place_racket=atom_profile)
    actual,sources,previews,evidence,originals = [],[],[],[],{}
    with ZipFile(SHARED['ARCHIVE']) as archive:
        prefix = SHARED['PREFIX']
        if IO['digest'](archive.read(registry['sourceMember'])) != registry['sourceMemberSha256']:
            raise ValueError('The fixed native inventory changed')
        index = READER.parse_index(archive.read(prefix+'data/object.idx'),archive.getinfo(prefix+'data/object.pkg').file_size)
        packed = {row['path'].replace('\\','/').casefold() for row in index['entries']}
        offers,_ = SHOP['shop_routes'](archive.read(SHOP['SHOP']))
        if ID not in offers or any(path in packed for path in paths):
            raise ValueError('The bow no longer resolves to original loose native files')
        layer = BACK['BACK']['LAYER_PATH']
        raw_layers = archive.read(prefix+layer)
        config = ConfigParser(interpolation=None)
        config.read_string(raw_layers.decode('gb18030'))
        for path,action in zip(paths,ACTIONS,strict=True):
            depth = {d:{p:config.getint(action,f'{v}_z_{d}') for p,v in RACKET['W']['PARTS']}
                     for d in SHARED['DIRECTIONS']}
            raw = archive.read(prefix+path)
            if client and (client/path).read_bytes()!=raw:
                raise ValueError(f'Original live source changed for {path}')
            payload,meta,frames,facts = bank(raw,action,art,actors,depth)
            folder = HERE/action
            link = {'nativePath':path,'sourceSha256':IO['digest'](raw),'sourceLoose':True,'sourcePacked':False}
            pictures = [{'index':n,**IO['png_write'](folder/f'{n:02}.png',pic,check)} for n,pic in frames.items()]
            actual.append({**link,**IO['write'](folder/Path(path).name,payload,check),'frames':pictures})
            sources.append({**link,'metadata':meta});originals[path]=raw
            evidence.append({'nativePath':path,'originalArt':refs,'frames':facts})
            board = FIT['contact']([(ID,meta,frames)],actors,depth)
            previews.append(IO['png_write'](HERE/'preview'/f'{action}.png',board,check))
    proof = IO['json_write'](HERE/'render-evidence.json',{'selection':pinned,'items':evidence,'preview':previews,
                           'mountDepth':{'nativePath':layer,'sha256':IO['digest'](raw_layers)}},check)
    contract = IO['json_write'](HERE/'source-contract.json',{'sourceArchiveSha256':registry['sourceArchiveSha256'],
                              'items':sources},check)
    manifest = HERE/'manifest.json'
    record = IO['json_write'](manifest,{'schemaVersion':1,'purpose':__doc__,'sourceContract':contract,
                                       'renderEvidence':proof,'items':actual},check)
    print('Jade bow: preserved all 24 standing and 24 walking cels')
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
