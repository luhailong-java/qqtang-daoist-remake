"""Draw a flotation ring, leather bag, cloth toy and crystal sleeve mounts in four views."""

import argparse
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
CRAFT = runpy.run_path(str(HERE.parent / 'spring-native-catalog-apparel-held-fits-v5/prepare.py'))
BASE, GARMENT, FIT = CRAFT['BASE'], CRAFT['GARMENT'], CRAFT['FIT']
RESAMPLE, TRIM, CROP = CRAFT['RESAMPLE'], CRAFT['TRIM'], CRAFT['CROP']
NATIVE_SLOTS = GARMENT['slot_art']
NATIVE_SLOTS.__globals__['registered'] = FIT['FIT']
STRIDES = CRAFT['STRIDES']
POLYGON = CRAFT['shape']


def swan_ring(direction, rise):
    art = Image.new('RGBA', (176, 114))
    draw = ImageDraw.Draw(art)
    petal = ((.016,.025),(.065,.052),(.09,.154),(.13,.31),(.20,.48),(.28,.64),(.38,.70),
             (.36,.79),(.24,.81),(.15,.704),(.085,.56),(.035,.37),(.01,.17))
    for side in (petal, tuple((1-x,y) for x,y in petal)):
        points = POLYGON(draw, side, art.size, '#fff2de', '#b9947a', 3)
        draw.line(points[:7], fill='#fffdf1', width=5, joint='curve')
        draw.line(points[5:10], fill='#daa85d', width=3, joint='curve')
    oval = ((.13,.69),(.24,.67),(.39,.70),(.62,.70),(.78,.67),(.88,.70),(.87,.81),(.78,.93),
            (.63,.98),(.38,.98),(.22,.92),(.15,.81))
    base = POLYGON(draw, oval, art.size, '#f5ded0', '#b68a6b', 4)
    draw.line(base[:7], fill='#fff7df', width=5, joint='curve')
    draw.line(base[6:11], fill='#edba68', width=4, joint='curve')
    if direction == 3:
        # From the front, the carved bird head sits forward of the center opening.
        draw.ellipse((68,49,111,89), fill='#fbede2', outline='#b69479', width=3)
        draw.polygon(((80,71),(91,79),(108,70),(96,87),(85,85)), fill='#788c99')
        draw.ellipse((80,63,84,67), fill='#51424a')
        draw.ellipse((98,63,102,67), fill='#51424a')
        y = 92 + round(rise * 3)
        draw.ellipse((76,y-8,100,y+8), fill='#69a77c', outline='#3e7057', width=3)
        draw.ellipse((84,y-4,91,y+3), fill='#edd36d')
    else:
        draw.arc((41,76,136,112), 1, 179, fill='#d5a788', width=3)
    return TRIM(art)


def toy_back(art):
    # Repaint the rear in the toy's warm pile, preserve the original curled tail
    # and lifted arm silhouette and replace the front's eyes and bow with seams.
    w,h = art.size
    back = art.copy()
    pile = Image.new('RGBA', art.size)
    d = ImageDraw.Draw(pile)
    d.ellipse((round(w*.255), round(h*.09), round(w*.75), round(h*.54)), fill='#c88743',
              outline='#a86636', width=max(2,round(w*.018)))
    d.ellipse((round(w*.29), round(h*.13), round(w*.71), round(h*.495)), fill='#df9d56')
    d.arc((round(w*.39), round(h*.12), round(w*.69), round(h*.52)), 80, 265, fill='#e9ac65',
          width=max(1,round(w*.013)))
    d.ellipse((round(w*.42), round(h*.52), round(w*.71), round(h*.82)), fill='#d69856',
              outline='#b67a3f', width=max(1,round(w*.014)))
    d.line(((round(w*.56),round(h*.49)),(round(w*.54),round(h*.75))), fill='#f4b46a',
           width=max(1,round(w*.012)))
    for y in (.54,.59,.64,.69,.74):
        x = round(w * (.552 - (y-.54)*.08))
        d.line((x-2,round(y*h),x+3,round(y*h)-1),fill='#97633c',width=max(1,round(w*.009)))
    back.alpha_composite(pile)
    back.putalpha(art.getchannel('A'))
    return back


def bag_view(art, direction, beat):
    cel = Image.new('RGBA', (142, 126))
    d = ImageDraw.Draw(cel)
    strap = ((.945,.035),(.96,.14),(.86,.29),(.69,.44),(.59,.54),(.55,.62))
    if direction == 1:
        strap = tuple((1-x,y) for x,y in strap)
    coords = [(round(cel.width*x),round(cel.height*y)) for x,y in strap]
    d.line(coords, fill='#2b3b35', width=14, joint='curve')
    d.line(coords, fill='#556459', width=8, joint='curve')
    d.line(coords, fill='#c9ad72', width=2, joint='curve')
    if direction == 1:
        body = Image.new('RGBA', (88,84))
        leather = ImageDraw.Draw(body)
        leather.rounded_rectangle((2,3,83,81),radius=20, fill='#394f42',outline='#283a32',width=4)
        leather.rounded_rectangle((8,8,77,74),radius=17,outline='#b99d63',width=2)
        leather.arc((11,5,74,54),5,175,fill='#788470',width=4)
        leather.line(((11,63),(25,70),(63,70),(74,65)),fill='#667a62',width=2)
        x,y = 52,40
    else:
        body = CROP(art, .43, 1, 0, .95).convert('RGBa').resize((88,85),RESAMPLE).convert('RGBA')
        x,y = 1,42
    cel.alpha_composite(body,(x,y))
    pull = round(STRIDES[beat]*15)
    hang = ((x+69,y+56),(x+77,y+65),(x+76+pull,y+78))
    d.line(hang,fill='#b58149',width=5,joint='curve')
    d.ellipse((x+72+pull,y+68,x+82+pull,y+79),fill='#d17058',outline='#994c40',width=2)
    return TRIM(cel)


def crystal_view(art,direction,step):
    cel = Image.new('RGBA', (176, 124))
    d = ImageDraw.Draw(cel)
    height_shift = STRIDES[step]*.42
    wing = ((.045,.015),(.13,.105),(.16,.20),(.29,.19),(.34,.25),(.37,.43),(.36,.57),
            (.39,.70),(.35,.855),(.30,.94),(.25,.985),(.16,.88),(.10,.73),(.09,.58),(.034,.44),(.02,.24))
    if direction == 1:
        wing = tuple((x*1.16,y) for x,y in wing)
        center = CROP(art, 0, .54, .22, .72).convert('RGBa').resize((104,67),RESAMPLE).convert('RGBA')
        cel.alpha_composite(center,(36,3))
    for blade in (wing, tuple((1-x,min(1,y+height_shift)) for x,y in wing)):
        path = POLYGON(d,blade,cel.size,'#6b99c7','#48688f',4)
        outer = tuple(((x*.77 + blade[6][0]*.23), y*.86 + blade[4][1]*.14) for x,y in blade)
        POLYGON(d,outer,cel.size,'#8ac5e3','#badcf0',3)
        d.line(path[:5],fill='#f2cb82',width=5,joint='curve')
        d.line((path[3],path[7],path[10]),fill='#d8ecf8',width=3,joint='curve')
    return TRIM(cel)


def rear_cloth(art,item_id,formal):
    if item_id == 1249:
        return swan_ring(1, 0)
    if item_id == 3637:
        return bag_view(art, 1, 0)
    if item_id == 3638:
        return toy_back(art)
    return crystal_view(art, 1, 0)


def drawn_fit(art, stock, lean, height, ident):
    result = FIT['FIT'](art, stock, lean, height, ident)
    return FIT['last_fit'](result, stock)


def raised_sleeve(cel, direction, height):
    w, h = cel.size
    layer = Image.new('RGBA', (w*4,h*4))
    draw = ImageDraw.Draw(layer)
    tip = ((.007,.026),(.075,.079),(.125,.16),(.108,.279),(.148,.404),(.245,.50),
           (.31,.58),(.27,.685),(.16,.62),(.088,.51),(.044,.40),(.018,.23))
    tip = tuple((1-x if direction == 2 else x,y*height) for x,y in tip)
    path = POLYGON(draw,tip,layer.size,'#75b2d8','#4c648b',3)
    draw.line(path[:8],fill='#b8e6f1',width=4,joint='curve')
    draw.line(path[3:7],fill='#ecc77c',width=3,joint='curve')
    result = cel.copy()
    result.alpha_composite(layer.resize(cel.size,RESAMPLE))
    return result


def slots(item_id, meta, stock, atlas, action):
    stride, canonical, mirrors = GARMENT['find_slot_aliases'](meta, stock)
    originals, _, _, old_timing = NATIVE_SLOTS(item_id, meta, stock, atlas, action)
    images, timing = {}, {}
    front = atlas[3]
    for index, leader in enumerate(canonical):
        if index != leader:
            images[index] = images[leader]
            timing[index] = {'repeatOf': leader}
        elif index in mirrors:
            images[index] = ImageOps.mirror(images[mirrors[index]])
            timing[index] = {'mirrorOf': mirrors[index]}
        else:
            direction, beat = divmod(index,stride)
            lean = STRIDES[beat] * (.65 if action == 'stand' else 1)
            height = (1,.978,1.042,.958,1.026,.982)[beat]
            study = None
            if item_id == 1249 and direction in (1,3):
                study = swan_ring(direction, lean)
            elif item_id == 3637:
                study = bag_view(front, direction, beat)
                if direction == 2:
                    study = ImageOps.mirror(study)
            elif item_id == 4291 and direction in (1,3):
                study = crystal_view(front,direction,beat)
            elif item_id in (1249,4291) and direction in (0,2):
                study = CROP(front,.03,1,.02,.92)
                if direction == 2:
                    study = ImageOps.mirror(study)
            default = FIT['last_fit'](originals[index],stock[index])
            if study is None:
                images[index] = default
                timing[index] = old_timing[index]
                continue
            painted = drawn_fit(study,stock[index],lean,height,item_id)
            if item_id in (1249,4291) and direction in (1,3):
                images[index] = painted
            elif item_id == 4291:
                choice = FIT['best_overlap'](stock[index],(default,painted))
                images[index] = FIT['best_overlap'](stock[index],(choice,raised_sleeve(choice,direction,.9),
                                                                   raised_sleeve(choice,direction,1.1)))
            else:
                images[index] = FIT['best_overlap'](stock[index],(default,painted))
            timing[index] = {'cel':direction,'lean':lean,'verticalChange':height}
    return images, canonical, mirrors, timing


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback',type=Path)
    parser.add_argument('--fixture',action='store_true')
    parser.add_argument('--check',action='store_true')
    args = parser.parse_args()
    BASE['encode'].__globals__['GARMENT']['slot_art'] = slots
    build = BASE['build']
    build.__globals__['rear_jersey'] = rear_cloth
    result = build(args.check,True,True,args.from_readback,custom=HERE)
    if args.fixture:
        BASE['WORLD']['exercise'](*result,args.check)


if __name__ == '__main__':
    main()
