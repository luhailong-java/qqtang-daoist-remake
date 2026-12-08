"""Draw an original silver blade, gilded scroll guard and independent six-phase glint."""

import argparse
from configparser import ConfigParser
from math import hypot, pi, sin, cos
from pathlib import Path
import runpy
from statistics import median
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageFilter


HERE = Path(__file__).resolve().parent
PREVIOUS = runpy.run_path(str(HERE.parent/'spring-native-fpack137-jade-bow-v1/prepare.py'))
IO,BACK,SHARED,HALO,FIT,WORLD,READER,SHOP,CODEC,CELLS,MASK,LEVELS = (
    PREVIOUS[k] for k in ('IO','BACK','SHARED','HALO','FIT','WORLD','READER','SHOP','CODEC','CELLS','MASK','LEVELS')
)
RACKET = PREVIOUS['RACKET']
ID,RESOURCE = 2528,92
STOCK = 'f957c870950b40465d577b4af5eef36f3d47e3cc826dbabc21ddb806f593bf7b'
ICON = 'f9904cebb72a8276812afa91bf53eeebe08d4b330e402329d0ff4ed43c883497'
ACTIONS = ('stand','walk')
SUBPIXELS = 5


def blade_axis(stock,direction):
    w,h = stock.size
    spans = CELLS['row_spans'](MASK(stock,128))
    samples = [(y,(span[1]+span[0]-1)/2,span[1]-span[0]) for y,span in enumerate(spans[:round(h*.32)])
               if span is not None]
    thickness = median(p[2] for p in samples)
    edge = [(y,x) for y,x,width in samples if width <= thickness*1.7]
    y0, y1 = edge[0][0], edge[-1][0]
    a = median(x for y,x in edge if y <= y0+3)
    b = median(x for y,x in edge if y >= y1-3)
    slope = (b-a)/max(1,y1-y0-3)
    if slope * (1 if direction in (0,1) else -1) <= 0:
        raise ValueError('Native silver blade tip would reverse its registered direction')
    visible_bottom = max(i for i,span in enumerate(spans) if span)
    end_y = visible_bottom-.8
    tip = (a - 1.2*slope,y0-.35)
    end = (min(w-1.,max(.1,tip[0]+slope*(end_y-tip[1]))),end_y)
    length = hypot(end[0]-tip[0],end[1]-tip[1])
    ratio = (end[1]-tip[1])/length
    return tip,end,thickness*ratio


def point_map(tip,end):
    dx,dy = end[0]-tip[0],end[1]-tip[1]
    length = hypot(dx,dy)
    nx,ny = -dy/length,dx/length

    def point(t, offset):
        return (round((tip[0]+dx*t+nx*offset)*SUBPIXELS),round((tip[1]+dy*t+ny*offset)*SUBPIXELS))

    return point


def line(draw,points,color,width):
    draw.line(points,fill=color,width=max(1,round(width*SUBPIXELS)),joint='curve')


def disk(draw,center,radius,color,edge=None):
    x,y = center
    r = radius*SUBPIXELS
    draw.ellipse((round(x-r),round(y-r),round(x+r),round(y+r)),fill=color,outline=edge,
                 width=max(1,round(.58*SUBPIXELS)))


def forged_blade(size,tip,end,thickness,guard_span,guard_phase,flare):
    w,h = size
    stamp = Image.new('RGBA',(w*SUBPIXELS,h*SUBPIXELS))
    d = ImageDraw.Draw(stamp)
    at = point_map(tip,end)
    edge = thickness/2
    blade = ((0,0),(.084,-edge*.84),(.212,-edge),(.609,-edge*.88),(.695,-edge*.70),
             (.723,0),(.674,edge*.75),(.18,edge),(.052,edge*.56))
    d.polygon([at(*p) for p in blade],fill='#c5c6d2',outline='#657283',width=round(.75*SUBPIXELS))
    bright_edge = ((.018,0),(.084,-edge*.61),(.201,-edge*.82),(.610,-edge*.63),(.683,-edge*.44),(.661,.12))
    d.polygon([at(*p) for p in bright_edge],fill='#f5f2ef')
    d.polygon([at(*p) for p in ((.083,.08),(.656,.08),(.646,edge*.51),(.283,edge*.70))],fill='#a2acbd')
    line(d,[at(.15,-edge*.17),at(.625,-edge*.10)],'#ffffff',.50)
    line(d,[at(.68,0),at(.966,0)],'#553e32',thickness*.63)
    line(d,[at(.705,0),at(.955,0)],'#865d43',thickness*.40)
    for band in (.77,.82,.87,.92):
        line(d,[at(band-.018,-edge*.36),at(band+.007,edge*.41)],'#c29762',.61)
    disk(d,at(.955,0),thickness*.43,'#cfa060','#745737')
    disk(d,at(.964,0),thickness*.30,'#79ab89','#dccc94')
    # The paired volutes are authored scroll motifs rather than a scaled blade.
    middle = guard_phase
    disk(d,at(middle,0),thickness*.69,'#d19a4d','#79583a')
    for sign in (-1,1):
        branch = [at(middle,0),at(middle+.022,sign*guard_span*.36),
                  at(middle-.016,sign*guard_span*.64),at(middle-.061,sign*guard_span*.80)]
        line(d,branch,'#895e36',thickness*.65)
        line(d,branch,'#e2ac51',thickness*.44)
        points = []
        for j in range(13):
            t = j*1.52*pi/12
            roll = 1-j*.046
            points.append(at(middle-.041+sin(t)*.045*roll,sign*guard_span*(.78+cos(t)*.24*roll)))
        line(d,points,'#865c34',thickness*.59)
        line(d,points,'#f1be63',thickness*.40)
        line(d,points[:9],'#f4d799',.63)
    disk(d,at(middle-.024,0),thickness*.51,'#50a17d','#f0d28a')
    disk(d,at(middle-.047,-thickness*.17),thickness*.17,'#d8f3ca')

    glint = Image.new('RGBA',stamp.size)
    g = ImageDraw.Draw(glint)
    bloom = (20,30,41,64,51,35)[flare]
    finish = (0,.012,.047,.075,.058,.020)[flare]
    for sign in (-1,1):
        flare_scene = [at(middle-.15,sign*guard_span*.52),at(middle-.13,sign*guard_span*.95),
                       at(middle-.02,sign*guard_span*(1.12+finish)),at(middle+.095,sign*guard_span*.80)]
        line(g,flare_scene,(216,176,111,bloom+16),thickness*(.44+finish*3.4))
        star = at(middle-.073-finish,sign*guard_span*(1.0+finish))
        if flare >= 2:
            sx,sy = star
            rad = max(2,round(SUBPIXELS*(.8+finish*10)))
            g.polygon(((sx-rad,sy),(sx,sy-rad),(sx+rad,sy),(sx,sy+rad)),fill=(255,216,135,bloom+40))
    glint = glint.filter(ImageFilter.GaussianBlur(radius=1.38*SUBPIXELS))
    support = stamp.getchannel('A').filter(ImageFilter.GaussianBlur(.8*SUBPIXELS))
    inner = Image.new('RGBA',stamp.size,(216,188,147,0))
    inner.putalpha(support.point(lambda x: min(111,round(x*.62))))
    glint.alpha_composite(inner)
    glint.alpha_composite(stamp)
    return glint.resize(size,Image.Resampling.LANCZOS)


def flash_ribbon(source,direction,depth):
    w,h = source.size
    y0,y1 = round(h*.45),round(h*.95)
    x0,upper,x1,lower = MASK(source.crop((0,y0,w,y1)),32).getbbox()
    sw,sh = x1-x0,lower-upper
    pane = Image.new('RGBA',(sw*SUBPIXELS,sh*SUBPIXELS))
    d = ImageDraw.Draw(pane)
    crescent = ((.008,.62),(.15,.49),(.31,.52),(.47,.43),(.61,.40),(.77,.25),(.90,.04),(.976,.15),
                (.98,.37),(.84,.61),(.73,.709),(.48,.78),(.31,.87),(.14,.86),(.017,.77))
    flip = direction in (2,3)
    curves = [[(round((1-x if flip else x)*pane.width),round((y+offset)*pane.height)) for x,y in crescent]
              for offset in (.02,-.09,.14)]
    d.polygon(curves[0],fill=(207,156,95,189))
    d.polygon(curves[1],fill=(235,185,109,round(138*depth)))
    d.polygon(curves[2],fill=(244,198,125,round(82*depth)))
    line(d,curves[0][2:8],(255,221,141,177),.75)
    feathered = pane.filter(ImageFilter.GaussianBlur(radius=SUBPIXELS*(1.2-depth*.4))).resize(
        (sw,sh),Image.Resampling.LANCZOS)
    output = Image.new('RGBA',source.size)
    output.alpha_composite(feathered,(x0,y0+upper))
    return output


def silver_profile(art,source,direction,limits,row):
    del art
    tip,end,thickness = blade_axis(source,direction)
    targets = [MASK(source,t) for t in LEVELS]
    widest = max(x1-x0 for s in CELLS['row_spans'](targets[1]) if s for x0,x1 in (s,))
    face_mode = row['pixelMode']
    beat = row['index']%6
    flare_layers = ((0,None),)
    if beat == 3:
        flare_layers += tuple((opacity,flash_ribbon(source,direction,opacity)) for opacity in (.55,.78,1.))
    best = None
    for grow in (.81,.94,1.09,1.26):
        for shape in (.75,1,1.25,1.47):
            for center in (.65,.695,.735,.775):
                guard = (widest*.45+thickness*.37)*shape
                candidate = forged_blade(source.size,tip,end,thickness*grow,guard,center,beat)
                for intensity, transient in flare_layers:
                    composed = candidate if transient is None else transient.copy()
                    if transient is not None:
                        composed.alpha_composite(candidate)
                    permitted = FIT['clear_face_edge'](composed,limits,face_mode)
                    score = FIT['evaluate'](permitted,targets,limits,face_mode) if permitted is not None else None
                    if score is not None and (best is None or score > best[0]):
                        best = score,permitted,(grow,shape,center,intensity)
    if best is None or best[0] < .48:
        tested = None if best is None else round(best[0],4)
        raise ValueError(f'Silver sword frame {row["index"]} fails the fixed axis or face coverage ({tested})')
    return best[1],{'tip':[round(v,3) for v in tip],'pommel':[round(v,3) for v in end],
                    'guardProfile':best[2],'glintPhase':beat,'alphaOverlap':round(best[0],4),
                    'parts':'silver facets, twin golden volutes, wrapped grip, jade pommel and separate glint'}


def build(check,client):
    registry = IO['read'](BACK['CATALOG'])
    item = next(row for row in registry['items'] if row['item_id']==ID)
    paths = [f'object/fpack/fpack{RESOURCE}_{action}.img' for action in ACTIONS]
    if (item['category'],item['resource_id']) != ('fpack',RESOURCE) or not set(paths)<=set(item['installed_files']):
        raise ValueError('The silver blade is no longer registered to its fixed fpack routes')
    icons = {entry['nativePath']:entry for entry in IO['read'](RACKET['W']['ICONS'])['items']}
    icon = f'res/uiRes/icon/fpack/fpack{RESOURCE}.img'
    selection = {'itemId':ID,'resourceId':RESOURCE,'iconPath':icon,'iconSha256':ICON,'nativePaths':paths}
    if icons[icon]['sha256'] != ICON or client and IO['digest']((client/icon).read_bytes()) != ICON:
        raise ValueError('The original silver sword artwork receipt changed')
    pinned = IO['json_write'](HERE/'selection.json',selection,check)
    art,refs = BACK['own_art'](selection,icons)
    actors = SHARED['load_actors'](IO['read'](HALO['SOURCE'])['previewRoleLayers'])
    bank = RACKET['build_bank']
    bank.__globals__.update(EXPECTED={action:(24,STOCK) for action in ACTIONS},place_racket=silver_profile)
    actual,sources,previews,evidence,originals = [],[],[],[],{}
    with ZipFile(SHARED['ARCHIVE']) as archive:
        prefix = SHARED['PREFIX']
        if IO['digest'](archive.read(registry['sourceMember'])) != registry['sourceMemberSha256']:
            raise ValueError('The fixed catalog changed')
        index = READER.parse_index(archive.read(prefix+'data/object.idx'),archive.getinfo(prefix+'data/object.pkg').file_size)
        packed = {row['path'].replace('\\','/').casefold() for row in index['entries']}
        offers,_ = SHOP['shop_routes'](archive.read(SHOP['SHOP']))
        if ID not in offers or any(path in packed for path in paths):
            raise ValueError('The silver sword does not resolve to the fixed loose mounts')
        layer = BACK['BACK']['LAYER_PATH']
        raw_layers = archive.read(prefix+layer)
        config = ConfigParser(interpolation=None)
        config.read_string(raw_layers.decode('gb18030'))
        for path,action in zip(paths,ACTIONS,strict=True):
            depth = {d:{p:config.getint(action,f'{v}_z_{d}') for p,v in RACKET['W']['PARTS']} for d in SHARED['DIRECTIONS']}
            raw = archive.read(prefix+path)
            if client and (client/path).read_bytes()!=raw:
                raise ValueError(f'Original active source changed for {path}')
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
    print('Silver sword: exact standing and walking banks, 48 frames')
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
