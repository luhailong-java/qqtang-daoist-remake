"""Fit the original mauve double-knot outfit and its translucent silk ribbon bank."""

import argparse
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
FIT = runpy.run_path(str(HERE.parent / 'spring-native-catalog-apparel-held-fits-v7/prepare.py'))
BASE, GARMENT = FIT['BASE'], FIT['GARMENT']
WORLD, IO = BASE['WORLD'], BASE['IO']
SOURCE = HERE.parent / 'spring-native-catalog-drawn-garment-views-v1'
RESAMPLE = FIT['RESAMPLE']
ITEM_ID = 2365


def authored_views():
    rows = [entry for entry in IO['read'](SOURCE/'cel-evidence.json')['cels'] if entry['itemId']==ITEM_ID]
    refs = [{name:row[name] for name in ('file','sha256')} for row in rows]
    pictures = {}
    for record in refs:
        path = WORLD['verified'](record)
        with Image.open(path) as original:
            pictures[path.stem] = original.convert('RGBA')
    if set(pictures) != {'east','north','south'}:
        raise ValueError('The independent east, north and south cels changed')
    views = (pictures['east'],pictures['north'],ImageOps.mirror(pictures['east']),pictures['south'])
    return views,refs


def paint_band(draw,points,size,flipped,scale,swivel,color):
    coords = []
    for x,y in points:
        x = (x-.50)*scale+.50 + swivel*(1-y)
        coords.append((round((1-x if flipped else x)*size[0]),round(y*size[1])))
    draw.polygon(coords,fill=color)
    return coords


def hanging_ribbons(size,direction,lean,scale,variant):
    w,h = size
    silk = Image.new('RGBA',(w*4,h*4))
    d = ImageDraw.Draw(silk)
    flipped = direction in (2,3)
    strand = ((.29,.022),(.47,.013),(.56,.057),(.50,.113),(.38,.163),(.44,.224),(.41,.301),
              (.35,.346),(.29,.419),(.32,.501),(.25,.613),(.30,.686),(.50,.703),(.72,.655),
              (.82,.697),(.87,.806),(.78,.937),(.61,.95),(.45,.911),(.28,.93),(.18,.879),
              (.11,.815),(.12,.731),(.08,.658),(.09,.563),(.05,.474),(.12,.383),(.20,.35),
              (.22,.262),(.29,.186),(.25,.111))
    border = [((x-.45)*(1+variant)+.45,y) for x,y in strand]
    paint_band(d,border,silk.size,flipped,scale,lean*.43,(123,78,151,63))
    hem = ((.08,.45),(.15,.415),(.26,.41),(.31,.455),(.23,.53),(.23,.615),(.29,.686),(.44,.70),
           (.54,.69),(.77,.665),(.85,.725),(.81,.783),(.70,.762),(.53,.79),(.33,.79),(.22,.745),
           (.12,.68),(.09,.592))
    p = paint_band(d,hem,silk.size,flipped,scale,lean*.43,(176,120,200,92))
    d.line(p[2:11],fill=(214,163,214,102),width=5,joint='curve')
    ribbon = ((.28,.019),(.40,.006),(.51,.034),(.54,.075),(.42,.08),(.35,.11),(.33,.19),
              (.28,.22),(.255,.15),(.29,.10),(.25,.069))
    points = paint_band(d,ribbon,silk.size,flipped,scale,lean*.43,(183,123,201,86))
    d.line(points[:6],fill=(232,178,213,105),width=4,joint='curve')
    for x,y,rx,ry in ((.73,.14,.043,.045),(.60,.35,.052,.048),(.91,.465,.025,.071),(.90,.92,.035,.021)):
        mote = ((x-rx,y),(x,y-ry),(x+rx,y),(x,y+ry))
        paint_band(d,mote,silk.size,flipped,scale,lean*.43,(214,153,216,61))
    return silk.resize(size,RESAMPLE)


def swatch(size,direction,fullness):
    w,h = size
    plate = Image.new('RGBA',(w*5,h*5))
    d = ImageDraw.Draw(plate)
    edge = 1-fullness
    shape = ((0,.45),(.12,.13*edge),(.33,.04),(.54,0),(.86,.17*edge),(1,.45),(.88,.81),
             (.70,.97),(.42,1),(.18,.83))
    if h > w:
        shape = tuple((y,x) for x,y in shape)
    if direction in (2,3):
        shape = tuple((1-x,y) for x,y in shape)
    coords = [(round(x*plate.width),round(y*plate.height)) for x,y in shape]
    d.polygon(coords,fill=(153,102,186,76))
    d.line(coords[:6],fill=(204,154,217,77),width=max(2,round(min(plate.size)*.16)),joint='curve')
    return plate.resize(size,RESAMPLE)


def regional_ribbons(stock,core,direction,band_height,fullness):
    output = Image.new('RGBA',stock.size)
    width,height = stock.size
    # When the swing exposes only short lengths of cloth, the region layout
    # sets the size of each independently painted, transparent silk segment.
    cut_lines = sorted({*range(0,height,band_height),height,core[1],core[3]})
    for y0,y1 in zip(cut_lines,cut_lines[1:]):
        strip = stock.crop((0,y0,width,y1))
        for area,(x0,top,x1,bottom),_ in FIT['ISLANDS'](strip,32):
            if area < 2:
                continue
            size = (x1-x0,bottom-top)
            # A single-pixel tip uses an authored tint at the same amplitude.
            if 1 in size:
                painted = Image.new('RGBA',size,(194,143,209,53))
            else:
                painted = swatch(size,direction,fullness)
            output.alpha_composite(painted,(x0,y0+top))
    return output


def fit_silk(view,stock,direction,lean,scale):
    width,height = stock.size
    core = FIT['ISLANDS'](stock,128)[0][1]
    cloth = stock.crop(core)
    hem = FIT['CROP'](view,.32,.92)
    near = FIT['CROP'](view,.24,.90,.10,.92)
    solids = [FIT['FIT']['FIT'](art,cloth,lean,scale,ITEM_ID) for art in (hem,near)]
    options = []
    for width_scale in (.84,.94,1.02,1.10):
        for variant in (-.08,0,.08):
            curtain = hanging_ribbons((width,height),direction,lean,width_scale,variant)
            for body in solids:
                result = curtain.copy()
                result.alpha_composite(body,core[:2])
                options.append(result)
    for band_height in (5,7,10):
        for fullness in (.40,.75,1):
            curtain = regional_ribbons(stock,core,direction,band_height,fullness)
            for body in solids:
                result = curtain.copy()
                result.alpha_composite(body,core[:2])
                options.append(result)
    return FIT['FIT']['best_overlap'](stock,options)


def slots(item,metadata,originals,atlas,action):
    stride,canonical,mirrors = GARMENT['find_slot_aliases'](metadata,originals)
    views,_ = authored_views()
    artwork,timing = {},{}
    for i,leader in enumerate(canonical):
        if i != leader:
            artwork[i] = artwork[leader]
            timing[i] = {'repeatOf':leader}
        elif i in mirrors:
            artwork[i] = ImageOps.mirror(artwork[mirrors[i]])
            timing[i] = {'mirrorOf':mirrors[i]}
        else:
            direction,phase = divmod(i,stride)
            lean = FIT['STEPS'][phase]*(.58 if action=='stand' else 1)
            scale = (1,.982,1.034,.962,1.026,.981)[phase]
            artwork[i] = fit_silk(views[direction],originals[i],direction,lean,scale)
            timing[i] = {'cel':direction,'lean':lean,'verticalChange':scale,'silkSeparateFromCloth':True}
    return artwork,canonical,mirrors,timing


def rear(artwork,item,formal):
    return authored_views()[0][1]


def encode(raw,artwork,rear,item,action,mixed_catalog,regions):
    body,metadata,pics,analysis = BASE['encode'](raw,artwork,rear,item,action,mixed_catalog,regions=False)
    return body,metadata,pics,{**analysis,'ownedDirectionalArtwork':authored_views()[1],
                              'directionalGeneration':IO['record'](SOURCE/'generation.json')}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback',type=Path)
    parser.add_argument('--fixture',action='store_true')
    parser.add_argument('--check',action='store_true')
    args = parser.parse_args()
    BASE['encode'].__globals__['GARMENT']['slot_art'] = slots
    build = BASE['build']
    build.__globals__.update(encode=encode,rear_jersey=rear)
    result = build(args.check,True,True,args.from_readback,custom=HERE)
    if args.fixture:
        WORLD['exercise'](*result,args.check)


if __name__ == '__main__':
    main()
