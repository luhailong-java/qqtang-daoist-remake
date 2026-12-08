"""Set the original cloud staves and letter pens into their moving native back slots."""

import argparse
from math import hypot
from pathlib import Path
import runpy

from PIL import Image, ImageChops, ImageDraw, ImageFilter


HERE = Path(__file__).resolve().parent
FOLDS = runpy.run_path(str(HERE.parent / 'spring-native-catalog-npack-folded-backs-v1/prepare.py'))
ATLAS = runpy.run_path(str(HERE.parent / 'spring-native-catalog-drawn-garment-views-v1/prepare.py'))
IO, WORLD, BACK = (FOLDS[key] for key in ('IO', 'WORLD', 'BACK'))
ITEMS = (1549, 2386, 4509, 4510)
MASTER = 'cf6ff4d98fb6547d56fa2d0e21724b8c25c6a27558a24a55d307af8f359eacfa'
FIT, HELD, MASK = (FOLDS[key] for key in ('FIT', 'HELD', 'MASK'))
PAINTED_PEN = {
    4509: (((276, 16), (6, 290)), ((174, 17), (49, 294)), ((251, 16), (6, 282))),
    4510: (((274, 19), (8, 329)), ((169, 14), (49, 342)), ((251, 17), (7, 333))),
}


def star(draw, x, y, rx, ry, color):
    outer = ((x,y-ry), (x+rx*.22,y-ry*.25), (x+rx,y), (x+rx*.22,y+ry*.25),
             (x,y+ry), (x-rx*.22,y+ry*.25), (x-rx,y), (x-rx*.22,y-ry*.25))
    draw.polygon(outer, fill=color)
    draw.line((x-rx*.65,y,x+rx*.65,y), fill='#fff4d6', width=2)
    draw.line((x,y-ry*.66,x,y+ry*.66), fill='#fff4d6', width=2)


def shaft(cel, canvas, source, target, width):
    (sx, sy), (ex, ey) = source
    (tx, ty), (bx, by) = target
    dx, dy = bx-tx, by-ty
    ux, uy = ex-sx, ey-sy
    span, painted = hypot(dx, dy), hypot(ux, uy)
    scale = 4
    along, across = span**2*scale, span*scale*painted*width
    a, b = ux*dx/along+uy*dy*100/across, ux*dy/along-uy*dx*100/across
    d, e = uy*dx/along-ux*dy*100/across, uy*dy/along+ux*dx*100/across
    layer = cel.transform(canvas, Image.Transform.AFFINE,
                          (a, b, sx-scale*(a*tx+b*ty), d, e, sy-scale*(d*tx+e*ty)),
                          Image.Resampling.BICUBIC)
    normal = -dy*width/(2*span), dx*width/(2*span)
    stencil = Image.new('L', canvas)
    ImageDraw.Draw(stencil).polygon([((x+sign*normal[0])*scale, (y+sign*normal[1])*scale)
        for x,y,sign in ((tx-dx*.10,ty-dy*.10,1),(bx+dx*.04,by+dy*.04,1),
                         (bx+dx*.04,by+dy*.04,-1),(tx-dx*.10,ty-dy*.10,-1))],fill=255)
    layer.putalpha(Image.composite(layer.getchannel('A'), Image.new('L', canvas), stencil))
    return layer


def pen_parts(cel, old, item, direction):
    west = direction == 2
    index = (0, 1, 0, 2)[direction]
    source = PAINTED_PEN[item][index]
    if west:
        source = tuple((cel.width-x, y) for x,y in source)
    side = direction in (0,2)
    reflected = west or direction == 3 or (direction == 1 and item == 4510)
    guides = ((.755,.16), (.36,.965)) if side else ((.295,.345), (.785,.96))
    if reflected:
        guides = tuple((1-x, y) for x,y in guides)
    (x0,y0),(x1,y1) = [(x*old.width,y*old.height) for x,y in guides]
    dx,dy = x1-x0,y1-y0
    normal = hypot(dx,dy)
    remote = MASK(old, 128)
    remote.putdata([remote.getpixel((x,y)) if abs(dy*(x-x0)-dx*(y-y0))>6*normal else 0
                    for y in range(old.height) for x in range(old.width)])
    regions = HELD['component_layout'](remote)
    canvas = old.width*4, old.height*4
    glow = '#73d2ed' if item == 4509 else '#f68abf'
    for star_ratio in (1, .78, .65):
        backdrop = Image.new('RGBA', canvas)
        draw = ImageDraw.Draw(backdrop)
        for region in regions:
            a,b,c,d = region['box']
            if min(c-a, d-b) >= 3 and region['pixels'] >= 6:
                star(draw, 2*(a+c), 2*(b+d), min(c-a,10)*1.6*star_ratio, min(d-b,10)*1.6*star_ratio, glow)
        for width in (16, 18, 14, 20, 12, 22, 10):
            for dx,dy in ((0,0),(-1,0),(1,0),(0,-1),(0,1),(-2,0),(2,0),(-1,-1),(1,-1)):
                endpoints = tuple((x*old.width+dx,y*old.height+dy) for x,y in guides)
                picture = backdrop.copy()
                (tx,ty),(bx,by) = endpoints
                barrel = [(tx*4,ty*4),(bx*4-(bx-tx)*.16*4,by*4-(by-ty)*.16*4)]
                lining = ImageDraw.Draw(picture)
                lining.line(barrel, fill='#584567' if item==4510 else '#375779', width=round(width*2.3))
                lining.line(barrel, fill='#faa4c2' if item==4510 else '#5eb9d8', width=round(width*1.9))
                picture.alpha_composite(shaft(cel, canvas, source, endpoints, width))
                yield picture.resize(old.size, Image.Resampling.LANCZOS), {
                    'paintedPenAnchors': source, 'nativeShaftAnchors': endpoints,
                    'shaftWidth': width, 'separatedStarScale': star_ratio}


def branch_center(mask, y):
    positions = [x for x in range(mask.width) if mask.getpixel((x,y))]
    return (min(positions)+max(positions))/2 if positions else mask.width/2


def staff_parts(cel, old, item):
    foreground = MASK(old, 128)
    _, top, _, bottom = foreground.getbbox()
    sun = item == 1549
    cut = top+round((bottom-top)*(.48 if sun else .30))
    head_shapes = HELD['component_layout'](MASK(old, 190).crop((0,top,old.width,cut)))
    x, up, right, down = head_shapes[0]['box']
    max_y = bottom-(7 if sun else 2)
    neck = branch_center(foreground,cut+7)
    tail = branch_center(foreground,max_y)
    size = (old.width*4, old.height*4)
    crystal = cel.crop((0,0,cel.width,round(cel.height*(.46 if sun else .44))))
    crystal = FIT['transform'](crystal,0,False)
    if sun:
        light = MASK(old, 32).crop((0,0,old.width,cut+3)).getbbox()
    for width in (6, 5, 4, 7, 3, 2):
        for lift,shift in ((0,0),(1,0),(-1,0),(0,-1),(0,1),(-2,0),(0,-2),(0,2)):
            board = Image.new('RGBA', size)
            draw = ImageDraw.Draw(board)
            if sun:
                rim = (light[0]*4+5, light[1]*4+8, light[2]*4-6, light[3]*4+13)
                draw.ellipse(rim, outline=(241,195,83,157), width=9)
                board = board.filter(ImageFilter.GaussianBlur(2.8))
                draw = ImageDraw.Draw(board)
            knot = ((neck+(neck-tail)*.23+shift)*4, (cut+lift-4)*4)
            endpoint = (tail*4, max_y*4)
            draw.line((knot,endpoint), fill='#95663f' if sun else '#5b8d95', width=width*4)
            draw.line((knot,endpoint), fill='#e9a65d' if sun else '#83d6e0', width=width*3)
            draw.line(((knot[0]-1,knot[1]),(endpoint[0]-1,endpoint[1])), fill='#fff0c1', width=3)
            star(draw, endpoint[0], endpoint[1]+3, 15 if sun else 6, 18 if sun else 6, '#81dde5')
            chip = crystal.convert('RGBa').resize(((right-x)*4,(down-up+2)*4), Image.Resampling.LANCZOS).convert('RGBA')
            board.alpha_composite(chip, ((x+shift)*4,(top+up+lift-1)*4))
            yield board.resize(old.size, Image.Resampling.LANCZOS), {
                'separateStaffHead': [x,top+up,right,top+down], 'tail': [tail,max_y], 'shaftWidth': width}


def fit_charms(cel, old, row, item, direction, phase, rules, cache):
    reference = [MASK(old, level) for level in FOLDS['VISIBLE']]
    if not reference[0].getbbox():
        return FOLDS['fit'](cel, old, row, item, direction, phase, rules, cache)
    choices = staff_parts(cel, old, item) if item in (1549,2386) else pen_parts(cel, old, item, direction)
    best = 0, None, None
    rejected = []
    for picture, placement in choices:
        score = FIT['evaluate'](picture, reference, rules, row['pixelMode'])
        if score is None:
            score = FIT['evaluate'](picture, reference, (), row['pixelMode'])
            if score >= .32:
                rejected.append((score, picture, placement))
        elif score > best[0]:
            best = score, picture, placement
            if score >= .54:
                break
    score, picture, placement = best
    if score < .40:
        faces = Image.new('L', old.size)
        for _, threshold, face, _ in rules:
            if threshold == 32:
                faces = ImageChops.lighter(faces, face)
        for _, trial, detail in sorted(rejected, key=lambda row: row[0], reverse=True)[:40]:
            alpha = trial.getchannel('A')
            retained = Image.composite(ImageChops.darker(alpha, old.getchannel('A')), alpha, faces)
            visible = sum(alpha.histogram()[32:])
            lost = visible-sum(retained.histogram()[32:])
            if lost <= .30*visible:
                trial.putalpha(retained)
                trial_score = FIT['evaluate'](trial, reference, rules, row['pixelMode'])
                if trial_score is not None and trial_score > score:
                    score, picture, placement = trial_score, trial, {**detail, 'faceEdgeTrim': lost}
    if score >= .40:
        return picture, {**placement, 'silhouetteScore': round(score,4)}
    return FOLDS['fit'](cel, old, row, item, direction, phase, rules, cache)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback', type=Path)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    args = parser.parse_args()
    generation = HERE/'generation.json'
    receipt = IO['read'](generation)
    references = {row['itemId']: {key: row[key] for key in ('file', 'sha256')} for row in receipt['actualInputs']}
    atlas = ATLAS['atlas'](HERE, ITEMS, MASTER, 110, 144, args.check, (0, 350, 725, 1048, 1448), 6)

    def painted(entry, icons):
        _, evidence = BACK['own_art'](entry, icons)
        item = entry['itemId']
        if evidence['paintedCell'] != references[item] or not receipt['transparentBackgroundRequested']:
            raise ValueError(f'{item}: directional reference differs from the registered inventory painting')
        WORLD['verified'](references[item])
        return atlas[item], {**evidence, 'actualGeneration': IO['record'](generation),
                             'atlasCoordinates': IO['record'](HERE/'cel-evidence.json'),
                             'independentlyPaintedDirections': ['east', 'north', 'south']}

    build = FOLDS['build']
    build.__globals__.update(HERE=HERE, ITEMS=ITEMS, FLEXIBLE=set(ITEMS), VISUAL_HOLDS={},
                             authored=painted, fit=fit_charms, __doc__=__doc__)
    result = build(args.from_readback, args.check)
    if args.fixture and result[3]:
        WORLD['exercise'](*result, args.check)
