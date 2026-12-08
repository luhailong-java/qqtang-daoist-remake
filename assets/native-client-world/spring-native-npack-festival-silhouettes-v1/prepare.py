"""Register independent festival back-attachment turns in the native banks."""

import argparse
from collections import deque
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageFilter


HERE = Path(__file__).resolve().parent
BASE = runpy.run_path(str(HERE.parent / 'spring-native-catalog-npack-folded-backs-v1/prepare.py'))
ITEMS = (259, 1674, 2645, 3964, 4166, 4341, 4649, 4699)
FLEXIBLE = {259, 3964, 4166, 4341, 4649, 4699}
MASK, FIT, HELD = (BASE[key] for key in ('MASK', 'FIT', 'HELD'))
STOCK_FIT = BASE['fit']
LEVELS = BASE['VISIBLE']


def parts(mask, minimum):
    remaining = {(x, y) for y in range(mask.height) for x in range(mask.width) if mask.getpixel((x, y))}
    found = []
    while remaining:
        start = remaining.pop()
        queue = deque([start])
        component = [start]
        while queue:
            x, y = queue.popleft()
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    point = x + dx, y + dy
                    if point in remaining:
                        remaining.remove(point)
                        queue.append(point)
                        component.append(point)
        if len(component) >= minimum:
            xs, ys = zip(*component)
            found.append((len(component), (min(xs), min(ys), max(xs)+1, max(ys)+1)))
    return sorted(found, reverse=True)


def articulated(cel, native, item, cache, direction):
    key = 'separated ornament', direction
    if key not in cache:
        cache[key] = parts(MASK(cel, 128), 90)
    authored = cache[key]
    mount = parts(MASK(native, 32), 1 if item == 4166 else 5)
    if not mount or len(authored) < 2:
        return
    main = cel.crop(authored[0][1])
    sparks = [cel.crop(bounds) for _, bounds in authored[1:]]
    trials = ((1, 1), (.88, 1), (.74, .90), (.63, .92), (.79, .84), (1.08, .92))
    if item == 4166:
        trials += ((.52, .95), (.56, .90), (.69, 1.06), (.81, 1.1))
    for bulk, trim in trials:
        for use_profile in (False, True):
            output = Image.new('RGBA', native.size)
            for ordinal, (_, (x0,y0,x1,y1)) in enumerate(mount):
                tile = main if ordinal == 0 else sparks[(ordinal-1) % len(sparks)]
                width, height = x1-x0, y1-y0
                amount = bulk if ordinal == 0 and item == 4166 else trim
                w, h = max(1, round(width*amount)), max(1, round(height*trim))
                if ordinal == 0 and item == 4166 and use_profile:
                    panel = Image.new('RGBA', native.size)
                    piece = native.crop((x0,y0,x1,y1))
                    shaped = HELD['contoured_art'](tile, piece, 0, False, 'column', False, bulk)
                    panel.alpha_composite(shaped, (x0,y0))
                    output.alpha_composite(panel)
                else:
                    if ordinal and item == 4166 and max(width,height) <= 3:
                        painted = Image.new('RGBA', (w,h), (246,154,159,203) if ordinal%3 else (252,222,173,218))
                    else:
                        painted = tile.convert('RGBa').resize((w,h),Image.Resampling.LANCZOS).convert('RGBA')
                    output.alpha_composite(painted, (x0+(width-w)//2,y0+(height-h)//2))
            yield output, {'mount': 'independent ornament layers and separate sparks', 'bodyScale': bulk,
                           'fragmentScale': trim, 'profiledBody': use_profile}


def bamboo_scatter(native, direction, phase):
    width, height = native.size
    side = direction in (0, 2)
    start_x, end_x = (.49, .66) if side else (.38, .92)
    if direction in (2, 3):
        start_x, end_x = 1-start_x, 1-end_x
    start_x, end_x = start_x*width, end_x*width
    lamp = MASK(native, 128)
    def rod_x(y):
        return start_x+(end_x-start_x)*y/max(1,height-1)

    raster = 4
    colors = ('#cb544a','#e07f51','#f5be63','#f7d88b')
    for spacing, fleck_size, mist in ((5,.51,62),(4,.43,51),(5,.43,76),(6,.52,73),(4,.52,73),
                                     (5,.55,84),(4,.61,72),(3,.59,66),(4,.66,61),(5,.57,49)):
        glow = Image.new('RGBA',(width*raster,height*raster))
        shade = ImageDraw.Draw(glow)
        ink = Image.new('RGBA', glow.size)
        pen = ImageDraw.Draw(ink)
        x0,x1 = .05*width,.88*width
        if not side and direction == 1:
            x1 = .60*width
        if not side and direction == 3:
            x0 = .40*width
        shade.ellipse(tuple(round(k*raster) for k in (x0,height*.11,x1,height*.94)),fill=(190,149,63,mist))
        for y0 in range(0,height,spacing):
            for x0 in range(0,width,spacing):
                points = [(x,y) for y in range(y0,min(height,y0+spacing))
                          for x in range(x0,min(width,x0+spacing))
                          if lamp.getpixel((x,y)) and abs(x-rod_x(y)) > 2]
                if len(points) < 2:
                    continue
                x,y = (sum(coord)/len(points) for coord in zip(*points))
                d = max(.72,min(spacing*.55,(len(points)**.5)*fleck_size))
                color=colors[(3*x0+7*y0+phase)%len(colors)]
                rx,ry = x*raster,y*raster
                extent=d*raster
                shade.ellipse((rx-2*extent,ry-2*extent,rx+2*extent,ry+2*extent), fill=(230,164,60,96))
                pen.polygon(((rx-extent,ry),(rx-extent*.15,ry-extent),(rx+extent,ry-extent*.08),
                             (rx+extent*.1,ry+extent)),fill=color)
                if d > 1.35:
                    pen.line(((rx-extent*.33,ry-extent*.1),(rx+extent*.20,ry-extent*.42)),
                             fill='#ffe3a0',width=2)
        line = [(round(rod_x(y)*raster),round(y*raster)) for y in (1,height*.52,height-4)]
        pen.line(line,fill='#a86d39',width=4*raster,joint='curve')
        pen.line(line,fill='#dcb057',width=3*raster,joint='curve')
        pen.line([(x-raster//2,y) for x,y in line],fill='#fff0ba',width=raster,joint='curve')
        for y in (4,height/3,height*2/3,height-7):
            x=rod_x(y)
            pen.line(((round((x-1.8)*raster),round(y*raster)),(round((x+1.8)*raster),round((y+1)*raster))),
                     fill='#f5cd78',width=raster)
        if phase%3 == 1:
            fold = -1 if direction in (0,1) else 1
            for y in (height*.26,height*.37,height*.47):
                x = rod_x(y) + fold*(3.2 if side else 6)
                bounds = tuple(round(value*raster) for value in (x-1.6,y-2.5,x+1.6,y+2.5))
                pen.rounded_rectangle(bounds,radius=raster,fill='#b94e42',outline='#f0b873',width=2)
                pen.line(((round((x-1.3)*raster),round((y-1.5)*raster)),
                          (round((x+.9)*raster),round((y-1.7)*raster))),fill='#ffce8d',width=2)
        glow = glow.filter(ImageFilter.GaussianBlur(1.9*raster))
        glow.alpha_composite(ink)
        outlined = glow.resize(native.size,Image.Resampling.LANCZOS)
        for dx,dy in ((0,0),(-1,0),(1,0),(0,-1),(0,1),(-2,0),(2,0)):
            picture = Image.new('RGBA', native.size)
            picture.alpha_composite(outlined, (dx,dy))
            yield picture, {'mount':'fixed gold bamboo and independently drawn red paper flecks',
                            'paperSpacing':spacing,'paperScale':fleck_size,'glowAlpha':mist,'shift':[dx,dy]}


def conservative_fit(cel, old, row, item, direction, phase, limits, cache):
    scattered_paper = item == 4341 and phase%3 != 0
    if item != 4166 and not scattered_paper:
        try:
            return STOCK_FIT(cel, old, row, item, direction, phase, limits, cache)
        except ValueError as err:
            original_error = str(err)
    else:
        original_error = f'Frame {row["index"]}: the ornament and particles need separate placement'

    native = [MASK(old, value) for value in LEVELS]
    mode = row['pixelMode']
    best = None

    def consider(picture, evidence):
        nonlocal best
        if picture is None:
            return
        score = FIT['evaluate'](picture,native,limits,mode)
        if score is None:
            picture = FIT['clear_face_edge'](picture,limits,mode)
            if picture is None:
                return
            score = FIT['evaluate'](picture,native,limits,mode)
        if score is not None and (best is None or score > best[0]):
            best = score, picture, evidence

    if item in (3964,4166):
        for picture, evidence in articulated(cel,old,item,cache,direction):
            consider(picture,evidence)
    if scattered_paper:
        for picture, evidence in bamboo_scatter(old,direction,phase):
            consider(picture,evidence)
    if item == 4166 and (best is None or best[0] < .40) and phase in (0,3,4,5):
        return STOCK_FIT(cel,old,row,item,direction,phase,limits,cache)
    if (best is None or best[0] < .45) and item != 4166:
        for axis in ('column','row'):
            for angle in (0,-6,6,-14,14,-28,28):
                for scale in (.57,.66,.76,.86,.94):
                    picture = HELD['contoured_art'](cel,old,angle,False,axis,False,scale)
                    detail = {'mount':'profiled independent drawing within the existing attachment turn',
                              'axis':axis,'angle':angle,'scale':scale}
                    consider(picture,detail)
                    if best is not None and best[0] >= .57:
                        break
    if best is None or best[0] < .40:
        value = None if best is None else round(best[0],4)
        raise ValueError(f'{original_error}; independently aligned parts {value}')
    score, picture, detail = best
    return picture, {**detail,'silhouetteScore':round(score,4),'nativeWindow':native[0].getbbox()}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback', type=Path)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    args = parser.parse_args()
    build = BASE['build']
    build.__globals__.update(HERE=HERE, ITEMS=ITEMS, FLEXIBLE=FLEXIBLE, fit=conservative_fit, __doc__=__doc__)
    product = build(args.from_readback, args.check)
    if args.fixture and product[3]:
        BASE['WORLD']['exercise'](*product, args.check)
