"""Paint four original open-wheel festival cars around the native rider opening."""

import argparse
from pathlib import Path
import runpy

from PIL import Image, ImageChops, ImageDraw


HERE = Path(__file__).resolve().parent
BASE = runpy.run_path(str(HERE.parent / 'spring-native-surroundings-next-v1/prepare.py'))
VEHICLES = {
    2775: (31, '#164769', '#55bac8', '#fff7d6', '#e1b85e'),
    2776: (32, '#236059', '#5fbf9a', '#fffbe1', '#dbc06c'),
    2777: (33, '#9a3d24', '#fa9b49', '#fff6c8', '#ffce64'),
    2778: (34, '#225278', '#3fbfc9', '#ffc25c', '#f8e5aa'),
}


def car(item, direction, beat):
    _, dark, main, panel, trim = VEHICLES[item]
    board = Image.new('RGBA', (400, 240))
    draw = ImageDraw.Draw(board)
    stroke = '#263638'
    rubber = '#263333'
    tire_light = '#65716c'

    def xy(points):
        return [(round(x * 4), round(y * 4)) for x, y in points]

    def oval(bounds, fill, outline=None, width=1):
        draw.ellipse(tuple(round(n * 4) for n in bounds), fill=fill, outline=outline, width=round(width * 4))

    def poly(points, fill, edge=None):
        draw.polygon(xy(points), fill=fill)
        if edge:
            draw.line(xy((*points, points[0])), fill=edge, width=5, joint='curve')

    def line(points, fill, width=1):
        draw.line(xy(points), fill=fill, width=round(width * 4), joint='curve')

    def wheel(x, y, wide, height, side):
        oval((x-wide, y-height, x+wide, y+height), rubber, stroke, 1.7)
        for track in (-.47, .43):
            line(((x+wide*track, y-height+3), (x+wide*(track+.1), y+height-3)), tire_light, .8)
        if not side:
            return
        oval((x-wide*.74, y-height*.68, x+wide*.74, y+height*.68), '#283945', tire_light, 1)
        oval((x-wide*.57, y-height*.51, x+wide*.57, y+height*.51), dark, trim, 1.4)
        end = ((-.25,-.29),(.28,-.28),(.39,.03),(.21,.29),(-.21,.29),(-.38,-.04))[beat]
        line(((x,y),(x+end[0]*wide,y+end[1]*height)), panel, 1.1)
        oval((x-1.45,y-2,x+1.45,y+2), main, trim,.55)

    if direction in (0, 2):
        # The high rear wing stays behind the seat, and the nose slopes to the low front axle.
        oval((1,41,99,59), (25,37,43,109))
        poly(((3,16),(18,15),(19,30),(7,32)), dark, stroke)
        poly(((1,13),(23,12),(22,20),(2,20)), main, stroke)
        line(((3,14),(20,14)),trim,1.2)
        poly(((5,36),(25,28),(33,25),(38,16),(48,17),(53,28),(67,28),(79,33),(97,43),
              (99,49),(71,51),(26,53),(3,47)), dark, stroke)
        poly(((8,30),(28,29),(35,24),(42,16),(48,17),(54,31),(66,31),(79,35),(94,43),
              (77,45),(58,41),(47,35),(27,41),(11,43)), main)
        poly(((39,21),(47,21),(50,27),(47,32),(34,31)), '#27454a', trim)
        poly(((26,42),(49,35),(59,39),(75,42),(90,44),(68,49),(52,47),(27,51)), panel, trim)
        poly(((90,42),(99,44),(99,50),(92,51),(86,48)), panel, stroke)
        wheel(17,44,13,14,True)
        wheel(79,45,12,13,True)
        line(((48,44),(51,42),(55,43),(56,45),(52,46),(48,44)), dark, 1.1)
        if direction == 2:
            board = board.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    else:
        oval((0,42,100,59), (25,37,43,118))
        wheel(12,41,11,17,False)
        wheel(88,41,11,17,False)
        if direction == 1:
            poly(((11,9),(88,9),(94,17),(87,35),(73,39),(66,53),(34,53),(27,39),(13,35),(6,17)),
                 dark,stroke)
            poly(((9,11),(90,11),(90,20),(79,24),(21,24),(9,20)), main, stroke)
            line(((13,13),(86,13)),trim,1.4)
            poly(((19,25),(80,25),(75,34),(65,38),(34,38),(24,34)), panel, trim)
            poly(((34,36),(66,36),(70,48),(63,54),(37,54),(30,48)), '#324449', stroke)
            for x in (38,62):
                oval((x-4,45,x+4,52), '#433f37', trim, .9)
                oval((x-2,47,x+2,50), '#152d34')
            oval((47,45,53,50), '#f39754', trim, .7)
        else:
            poly(((4,18),(24,16),(40,21),(44,12),(56,12),(60,21),(76,16),(95,18),(98,32),
                  (92,45),(82,53),(18,53),(8,45),(2,31)),dark,stroke)
            poly(((19,22),(38,28),(42,20),(45,11),(55,11),(58,20),(62,28),(81,22),(91,36),
                  (82,46),(63,45),(59,55),(41,55),(37,45),(18,46),(9,36)),main,stroke)
            poly(((37,27),(43,20),(46,15),(54,15),(57,20),(63,27),(56,49),(50,54),(44,49)),panel,trim)
            for sign in (-1,1):
                line(((50+33*sign,28),(50+19*sign,31),(50+14*sign,38)),trim,1.35)
                line(((50+39*sign,40),(50+23*sign,42)),panel,1.65)
            oval((45,33,55,43),trim,dark,1)
            oval((47,35,53,41),main,dark,.65)
        mark = 17 + 2 * beat
        line(((mark,18),(mark+3,18)), panel, .9)
    return board


def register(view, original, beat, checks, mode, item, painter=car):
    if mode != 3:
        raise ValueError('Open-wheel carts require the registered quantized frame format')
    direction = view
    old_alpha = original.getchannel('A')
    _, bounds, old_area = BASE['alpha_box'](old_alpha, 32)
    left, top, right, bottom = bounds
    width, height = right-left, bottom-top
    cap = Image.new('L', original.size, 255)
    for level, face, _, _, _ in checks:
        old_support = old_alpha.point(lambda value: 255 if value >= level else 0)
        exposed_face = ImageChops.multiply(face, ImageChops.invert(old_support))
        cap = ImageChops.darker(cap, exposed_face.point(lambda value: level-12 if value else 255))
    painting = painter(item, direction, beat)
    picture = painting.crop(painting.getchannel('A').getbbox())
    overlap = BASE['WARDROBE']['overlap']
    for height_scale in (1, .95, .9):
        for x_offset, y_offset in ((0,0),(0,1),(1,0),(-1,0),(0,-1),(0,2)):
            candidate = Image.new('RGBA', original.size)
            height_fitted = round(height * height_scale)
            candidate.alpha_composite(BASE['resize'](picture, (width,height_fitted)),
                                      (left+x_offset,bottom-height_fitted+y_offset))
            candidate.putalpha(ImageChops.darker(candidate.getchannel('A'), cap))
            quantized_alpha = candidate.getchannel('A').point(BASE['CAP']['ALPHA32'])
            observed = {level: BASE['alpha_box'](quantized_alpha, level) for level in (32,128)}
            _, outline, area = observed[32]
            if (not outline or not .50 <= area/old_area <= 1.42
                    or max(abs(a-b) for a,b in zip(outline,bounds,strict=True)) > 5):
                continue
            if all(overlap(observed[level][0],face) <= face_cap
                   and (touch < 8 or overlap(observed[level][0],torso) >= max(2,round(.29*touch)))
                   for level,face,torso,face_cap,touch in checks):
                return candidate, {'direction':direction,'phase':beat,'sourceWindow':bounds,
                                   'fittedWindow':outline,'riderOpening':True}
    raise ValueError('The wheelbase and open seat do not fit this native window')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback', type=Path)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    args = parser.parse_args()
    build = BASE['build']
    build.__globals__.update(HERE=HERE, ITEMS={item: values[0] for item,values in VEHICLES.items()},
                             distinct_views=lambda _item, _icon: tuple(range(4)),
                             local_fit=register, __doc__=__doc__)
    result = build(args.from_readback, args.check)
    if not result[3]:
        parser.exit(1, 'No open-wheel car passed the native placement requirements.\n')
    if args.fixture:
        BASE['CAP']['exercise'](*result, args.check)


if __name__ == '__main__':
    main()
