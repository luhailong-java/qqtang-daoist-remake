"""Draw trailing silk, leafy costume panels and independent woven collar views."""

import argparse
from pathlib import Path
import runpy

from PIL import Image, ImageChops, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
FIT = runpy.run_path(str(HERE.parent / 'spring-native-catalog-apparel-held-fits-v4/prepare.py'))
BASE, GARMENT = FIT['BASE'], FIT['GARMENT']
RESAMPLE, TRIM = FIT['RESAMPLE'], FIT['TRIM']
NATIVE_SLOTS = GARMENT['slot_art']
NATIVE_SLOTS.__globals__['registered'] = FIT['FIT']
CROP = FIT['crop_cloth']
ISLANDS = FIT['TAILOR']['COMPONENTS']
STRIDES = (0, .05, .088, .01, -.057, -.092)


def shape(draw, points, size, color, outline=None, thickness=0):
    xy = [(round(x*size[0]), round(y*size[1])) for x,y in points]
    draw.polygon(xy, fill=color, outline=outline, width=thickness)
    return xy


def wrap_art(item_id, direction, beat):
    art = Image.new('RGBA', (156, 112))
    d = ImageDraw.Draw(art)
    motion = STRIDES[beat] * .23
    if item_id == 4215:
        outline, cloth, seam, trim = '#672d52', '#b65e83', '#e098a8', '#ffe1bc'
        if direction == 1:
            core = ((.04, .11), (.18, .015), (.27, .19), (.44, .24), (.61, .22), (.77, .06), (.91, .03),
                    (.98, .31), (.95, .78), (.78, .95), (.23, .96), (.08, .76), (.024, .45))
            bands = (core,)
        else:
            core = ((.035, .05), (.18, .03), (.27, .17), (.42, .16), (.62, .16), (.79, .02), (.94, .07),
                    (.98, .25), (.88, .36), (.71, .39), (.43, .36), (.27, .36), (.10, .29))
            tail = ((.052, .26), (.31, .26), (.34 + motion, .60), (.32 + motion, .93),
                    (.23 + motion, .995), (.067 + motion, .96), (.013 + motion, .73), (.023, .48))
            bands = (tail, core)
            if direction == 0:
                bands = tuple(tuple((1-x,y) for x,y in panel) for panel in bands)
    else:
        outline, cloth, seam, trim = '#4e3b64', '#9272aa', '#bf94c0', '#efccab'
        if direction in (1, 3):
            core = ((.04, .55), (.18, .38), (.47, .32), (.57, .13), (.72, .05), (.86, .035), (.96, .10),
                    (.88, .25), (.79, .37), (.72, .46), (.85, .48), (.97, .65), (.93, .77), (.71, .77),
                    (.66 + motion, .98), (.58 + motion, .98), (.48, .73), (.30, .81), (.06, .90), (.018, .74))
            bands = (core,) if direction == 1 else (tuple((1-x,y) for x,y in core),)
        else:
            core = ((.08, .07), (.23, .05), (.31, .19), (.46, .23), (.60, .40), (.77, .37), (.91, .33),
                    (.96, .53), (.97, .67), (.80, .77), (.68, .95), (.58, .92), (.48, .78), (.39, .88),
                    (.29, .88), (.20, .73), (.02, .69), (.10, .53), (.19, .50), (.13, .39))
            bands = (core,)
    for band in bands:
        points = shape(d, band, art.size, cloth, outline, 4)
        d.line(points[:5], fill=seam, width=7, joint='curve')
        d.line(points[-4:-1], fill=trim, width=4, joint='curve')
    if direction != 1:
        pin = (.77, .27) if item_id == 4215 and direction == 0 else (.26, .28)
        if item_id == 4349:
            pin = (.68, .52) if direction == 0 else (.51, .52)
        x, y = round(pin[0]*art.width), round(pin[1]*art.height)
        d.ellipse((x-8, y-7, x+8, y+7), fill='#d7a366', outline=outline, width=2)
        d.polygon(((x, y-5), (x+6, y), (x, y+5), (x-5, y)), fill='#62a18a')
    return TRIM(art)


def rear_cloth(art, item_id, formal):
    if item_id in (4215, 4349):
        return wrap_art(item_id, 1, 0)
    if item_id == 2511:
        art = CROP(art, 0, 1, 0, .70)
    elif item_id == 1891:
        art = CROP(art)
    return FIT['PAINT_REAR'](art, item_id, formal)


def violet_leaf(size, translucent):
    w, h = size
    tile = Image.new('RGBA', (w*4, h*4))
    d = ImageDraw.Draw(tile)
    blade = ((.64,.025),(.83,.148),(.78,.28),(.88,.44),(.94,.58),(.76,.75),(.50,.91),(.10,.98),
             (.28,.75),(.28,.58),(.50,.48),(.56,.35),(.49,.19))
    dim, bright = (106, 115) if translucent else (201, 239)
    path = shape(d, blade, tile.size, (137, 91, 168, dim), (192, 130, 203, dim), 3)
    d.line((path[1], path[3], path[5], path[7]), fill=(232, 174, 220, bright), width=3, joint='curve')
    d.line((path[10], path[8], path[7]), fill=(174, 104, 172, dim), width=4, joint='curve')
    return tile.resize(size, RESAMPLE)


def fit_front_attachment(art, stock, angle, direction, lean, scale):
    reference = [FIT['MOTION']['alpha_mask'](stock, threshold) for threshold in (32, 128)]
    stepped = FIT['TAILOR']['fit_apron'](art, stock, lean, scale, 2363)
    if FIT['native_overlap'](reference, stepped) >= .63:
        return stepped
    pieces = []
    # Attach the separate violet fabric at its own pinned bounds, away from
    # the registered torso. Each turn uses the same owned leaf colorway.
    core = ISLANDS(stock, 120)[0][1]
    source = stock.crop(core)
    edge = core[0] if direction == 1 else core[2]
    start = 0 if direction == 1 else edge
    stop = edge if direction == 1 else stock.width
    trim = stock.crop((start, 0, stop, stock.height))
    fringe = []
    for area, (x0,y0,x1,y1), _ in ISLANDS(trim, 32):
        if x1-x0 < 2 or y1-y0 < 3 or area < 7:
            continue
        intensity = trim.getchannel('A').crop((x0,y0,x1,y1)).getextrema()[1]
        ribbon = violet_leaf((x1-x0, y1-y0), intensity < 128)
        if direction == 1:
            ribbon = ImageOps.mirror(ribbon)
        fringe.append((ribbon, (start+x0,y0)))
    for cloth in (CROP(art, 0, .88, .09, .83), CROP(art, .06, .95, .14, .77)):
        torso = FIT['FIT'](cloth, source, lean * .55, scale, 2363)
        plate = Image.new('RGBA', stock.size)
        for ribbon, position in fringe:
            plate.alpha_composite(ribbon, position)
        plate.alpha_composite(torso, core[:2])
        pieces.append(plate)
        if direction == 3 and angle in (2, 5):
            # The open cuff reveals the underlay on the near edge during the lift.
            opening = (.10, .29) if angle == 2 else (.69, .88)
            mask = Image.new('L', plate.size, 255)
            ImageDraw.Draw(mask).ellipse((round(opening[0]*plate.width), round(.65*plate.height),
                                          round(opening[1]*plate.width), round(.80*plate.height)), fill=0)
            clear = plate.copy()
            clear.putalpha(ImageChops.multiply(plate.getchannel('A'), mask))
            pieces.append(clear)
    return FIT['best_overlap'](stock, (stepped, *pieces))


def coat_sash(item_id, shape_size, angle, beat, inset=0):
    w, h = shape_size
    cel = Image.new('RGBA', (w*4, h*4))
    draw = ImageDraw.Draw(cel)
    sway = STRIDES[beat] * .55
    if item_id == 1891:
        seam = ((.03, .03), (.13, .10), (.23, .17), (.37, .28), (.54, .43), (.70, .49),
                (.72, .58), (.59, .67), (.45, .58), (.30, .46), (.15, .34), (.055, .25))
        flip = angle == 1
        seam = tuple((1-x if flip else x, y+sway+inset) for x,y in seam)
        path = shape(draw, seam, cel.size, '#4091bd', '#28547f', 3)
        draw.line(path[:7], fill='#a7d2db', width=4, joint='curve')
        draw.line(path[8:12], fill='#e3bd78', width=2, joint='curve')
    else:
        # Two lobed leaf shapes and separate veins replace the zigzag tail.
        branch = ((.025,.19),(.10,.085),(.24,.035),(.31,.09),(.30,.23),(.23,.38),(.35,.32),
                  (.48,.35),(.51,.46),(.57,.57),(.73,.59),(.71,.71),(.57,.76),(.43,.65),(.31,.49),(.16,.44))
        flip = angle == 3
        branch = tuple((1-x if flip else x, y+sway+inset) for x,y in branch)
        path = shape(draw, branch, cel.size, '#77a345', '#3b6935', 4)
        draw.line((path[1], path[4], path[7], path[13]), fill='#d0cb75', width=4, joint='curve')
        draw.line((path[6], path[8], path[10]), fill='#a3bd66', width=3, joint='curve')
    return cel.resize(shape_size, RESAMPLE)


def fit_body_and_sash(art, stock, item_id, direction, beat, lean, scale):
    if item_id == 1891 and direction == 3:
        return FIT['FIT'](art, stock, lean, scale, item_id)
    if item_id == 1891 and direction == 1:
        regions = sorted((bounds for area, bounds, _ in ISLANDS(stock, 96) if area >= 45),
                         key=lambda bounds: bounds[1])
        if len(regions) < 2:
            return FIT['FIT'](art, stock, lean, scale, item_id)
        upper, lower = regions[:2]
        back = Image.new('RGBA', stock.size)
        tie = ImageOps.mirror(coat_sash(item_id, (120, 70), 0, beat))
        tie = TRIM(tie)
        back.alpha_composite(FIT['FIT'](tie, stock.crop(upper), lean, scale, item_id), upper[:2])
        back.alpha_composite(FIT['FIT'](CROP(art, .20, 1), stock.crop(lower), lean, scale, item_id), lower[:2])
        return back
    w,h = stock.size
    views = []
    for level in (.36, .47, .53):
        if item_id == 1891:
            split = .32 if direction != 1 else 0
            stop = 1 if direction != 1 else .79
        else:
            split = .37 if direction != 3 else 0
            stop = 1 if direction != 3 else .56
        x0,x1 = round(w*split),round(w*stop)
        y0 = round(h*level)
        sample = stock.crop((x0, y0, x1, h))
        bounds = ISLANDS(sample, 96)[0][1]
        shirt = FIT['FIT'](art, sample.crop(bounds), lean, scale, item_id)
        for inset in (-.03, .03, .075):
            view = coat_sash(item_id, stock.size, direction, beat, inset)
            view.alpha_composite(shirt, (x0+bounds[0], y0+bounds[1]))
            views.append(view)
    return FIT['best_overlap'](stock, views)


def slots(item_id, meta, stock, atlas, action):
    stride, canonical, mirrors = GARMENT['find_slot_aliases'](meta, stock)
    if item_id == 2363:
        images, _, _, timing = NATIVE_SLOTS(item_id, meta, stock, atlas, action)
    else:
        images, timing = {}, {}
    original = atlas[3]
    if item_id == 2511:
        front = CROP(original, 0, 1, 0, .73)
    else:
        front = CROP(original) if item_id == 1891 else original
    side = CROP(front, 0, 1, .06, .88)
    for index, leader in enumerate(canonical):
        if leader != index:
            images[index] = images[leader]
            timing[index] = {'repeatOf': leader}
        elif index in mirrors:
            images[index] = ImageOps.mirror(images[mirrors[index]])
            timing[index] = {'mirrorOf': mirrors[index]}
        else:
            direction, phase = divmod(index, stride)
            lean = STRIDES[phase] * (.6 if action == 'stand' else 1)
            scale = (1, .976, 1.043, .959, 1.028, .981)[phase]
            if item_id in (4215, 4349):
                woven = wrap_art(item_id, 0 if direction == 2 else direction, phase)
                if direction == 2:
                    woven = ImageOps.mirror(woven)
                simple = FIT['FIT'](woven, stock[index], lean, scale, item_id)
                cel = FIT['last_fit'](simple, stock[index])
            elif item_id == 2363:
                former = images[index]
                alternatives = [former]
                if direction in (1, 3):
                    base = atlas[1] if direction == 1 else front
                    alternatives.append(fit_front_attachment(base, stock[index], phase, direction, lean, scale))
                cel = FIT['last_fit'](FIT['best_overlap'](stock[index], alternatives), stock[index])
            else:
                roots = (side, atlas[1], ImageOps.mirror(side), front)
                local = stock[index]
                if direction == 2:
                    local = ImageOps.mirror(local)
                body = fit_body_and_sash(roots[0] if direction == 2 else roots[direction], local, item_id,
                                         0 if direction == 2 else direction, phase, lean, scale)
                if direction == 2:
                    body = ImageOps.mirror(body)
                plain = FIT['FIT'](roots[direction], stock[index], lean, scale, item_id)
                cel = FIT['last_fit'](FIT['best_overlap'](stock[index], (body, plain)), stock[index])
            images[index] = cel
            timing[index] = {'cel': direction, 'lean': lean, 'verticalChange': scale}
    return images, canonical, mirrors, timing


def encode(raw, artwork, rear, item_id, action, mixed_catalog, regions):
    return BASE['encode'](raw, artwork, rear, item_id, action, mixed_catalog, regions=item_id == 2363)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback', type=Path)
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    BASE['encode'].__globals__['GARMENT']['slot_art'] = slots
    build = BASE['build']
    build.__globals__['rear_jersey'] = rear_cloth
    build.__globals__['encode'] = encode
    result = build(args.check, True, True, args.from_readback, custom=HERE)
    if args.fixture:
        BASE['WORLD']['exercise'](*result, args.check)


if __name__ == '__main__':
    main()
