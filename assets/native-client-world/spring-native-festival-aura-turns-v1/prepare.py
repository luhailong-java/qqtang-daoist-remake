"""Fit original festival spirit pouches and body auras to registered native frames."""

import argparse
from pathlib import Path
import runpy

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageOps


HERE = Path(__file__).resolve().parent
BASE = runpy.run_path(str(HERE.parent / 'spring-native-surroundings-next-v1/prepare.py'))
ATLAS = runpy.run_path(str(HERE.parent / 'spring-native-catalog-drawn-garment-views-v1/prepare.py'))
OPEN_FACE = runpy.run_path(str(HERE.parent / 'spring-native-open-wheel-cars-v1/prepare.py'))['register']
ITEMS = {1642: 16, 2016: 19, 2017: 20, 4535: 57}
MASTER = '2cb5769685232bda6fbb766be72f546a64927335f15a143532a8ba9129505b2e'


def shield(paint, item):
    light = (220, 125, 188) if item == 2016 else (108, 216, 187)
    board = Image.new('RGBA', (174, 180))
    luminous = Image.new('RGBA', board.size)
    edge = ImageDraw.Draw(luminous)
    edge.ellipse((4,3,169,168), outline=(*light,41), width=6)
    edge.arc((6,5,167,170), 31, 158, fill=(*light,92), width=7)
    board.alpha_composite(luminous.filter(ImageFilter.GaussianBlur(1.5)))
    pen = ImageDraw.Draw(board)
    guard = ((17,75),(39,104),(59,117),(88,119),(117,110),(139,90),(159,68),
             (152,104),(136,128),(115,146),(86,152),(53,147),(29,120))
    pen.polygon(guard, fill=(*light,200))
    pen.line(guard[:7], fill=(254,221,190,231), width=4, joint='curve')
    if item == 2016:
        pen.arc((10,40,166,160), 19, 163, fill=(*light,194), width=15)
    board.alpha_composite(BASE['resize'](paint, (172,106)), (1,73))
    return board.crop(board.getbbox())


def thunder(paint, direction):
    board = Image.new('RGBA', (180, 196))
    aura = Image.new('RGBA', board.size)
    pen = ImageDraw.Draw(aura)
    pen.ellipse((18,14,163,187), outline=(250,186,47,76), width=22)
    pen.arc((20,16,161,185), 185, 304, fill=(239,162,51,102), width=10)
    aura = aura.filter(ImageFilter.GaussianBlur(8))
    board.alpha_composite(aura)
    pen = ImageDraw.Draw(board)
    line = ((119,13),(110,34),(139,57),(128,76),(151,94),(137,113),
            (160,132),(138,148),(150,174))
    if direction == 1:
        line = tuple((180-x,y) for x,y in line)
    pen.line(line, fill=(252,193,67,154), width=5, joint='curve')
    pen.line(line, fill=(255,234,162,232), width=2, joint='curve')
    # The inner threads still sit above the shoulders and waist when the
    # original, loosely painted halo drifts high in its larger frame windows.
    for offset in (0, 11):
        coil = ((19+offset,135),(39+offset,125),(57+offset,105),(80+offset,106),
                (91+offset,91),(103+offset,106),(119+offset,102),(136+offset,121))
        pen.line(coil, fill=(242,176,59,171), width=22, joint='curve')
        pen.line(coil, fill=(255,220,115,211), width=3, joint='curve')
    pen.arc((36,70,145,155), 16, 156, fill=(239,165,53,167), width=19)
    board.alpha_composite(BASE['resize'](paint, (175,79)), (2,113))
    return board.crop(board.getbbox())


def original_views(check):
    views = ATLAS['atlas'](HERE, tuple(ITEMS), MASTER, 120, 144, check, (0, 362, 724, 1086, 1448), 12)
    io = BASE['IO']
    records = []
    for item in (2016, 2017, 4535):
        east, north, _, south = views[item]
        panels = []
        for direction, heading, original in ((0, 'east', east), (1, 'north', north), (3, 'south', south)):
            panel = thunder(original, direction) if item == 4535 else shield(original, item)
            panels.append(panel)
            painted = io['png_write'](HERE/'panels'/str(item)/f'{heading}.png', panel, check)
            records.append({'itemId': item, 'heading': heading, **painted})
        east, north, south = panels
        views[item] = [east, north, ImageOps.mirror(east), south]
    io['json_write'](HERE/'panel-evidence.json', {'auraArtwork': records}, check)
    return views


def fit_aura(painted_view, stock, phase, checks, mode, item):
    direction, view = painted_view
    try:
        return BASE['local_fit'](view, stock, phase, checks, mode, item)
    except ValueError:
        if item == 1642:
            raise
        shaded = ImageEnhance.Brightness(view.convert('RGB')).enhance(BASE['PHASE_LIGHT'][phase]).convert('RGBA')
        shaded.putalpha(view.getchannel('A'))
        if mode == 3:
            try:
                return OPEN_FACE(direction, stock, phase, checks, mode, item, painter=lambda *_: shaded)
            except ValueError:
                pass
        return register_aura(shaded, stock, direction, phase, mode, checks)


def register_aura(art, stock, direction, phase, mode, checks):
    original = stock.getchannel('A')
    _, bounds, area = BASE['alpha_box'](original, 32)
    x, y, right, bottom = bounds
    width, height = right-x, bottom-y
    cap = Image.new('L', stock.size, 255)
    for level, face, _, _, _ in checks:
        preserved = original.point(lambda a: 255 if a >= level else 0)
        exposed = ImageChops.multiply(face, ImageChops.invert(preserved))
        cap = ImageChops.darker(cap, exposed.point(lambda a: level-12 if a else 255))
    overlap = BASE['WARDROBE']['overlap']
    for sw, sh in ((1,1), (.97,1), (.97,.95), (.93,.95), (1,.95), (.92,.86), (.95,1.05), (1.05,.95)):
        w, h = round(width*sw), round(height*sh)
        fitted = BASE['resize'](art, (w,h))
        for dx in (0,-1,1,-2,2,-3,3,-4,4):
            for dy in (0,-2,-4,1,2,-3,-5):
                left, top = x+(width-w)//2+dx, bottom-h+dy
                if min(left, top) < 0 or left+w > stock.width or top+h > stock.height:
                    continue
                picture = Image.new('RGBA', stock.size)
                picture.alpha_composite(fitted, (left,top))
                envelope = ImageChops.darker(picture.getchannel('A'), cap)
                picture.putalpha(envelope)
                if mode == 3:
                    envelope = envelope.point(BASE['CAP']['ALPHA32'])
                masks = {level: BASE['alpha_box'](envelope, level) for level in (32,128)}
                _, box, new_area = masks[32]
                if not box or not .50 <= new_area/area <= 1.42 or max(abs(a-b) for a,b in zip(box,bounds,strict=True)) > 5:
                    continue
                if all(overlap(masks[level][0],face) <= allowed and
                       (contact < 8 or overlap(masks[level][0],cloth) >= max(2, round(.29*contact)))
                       for level,face,cloth,allowed,contact in checks):
                    return picture, {'direction':direction,'phase':phase,'sourceWindow':bounds,'fitWindow':box}
    raise ValueError('The aura cannot fit the original face and torso exposure')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback', type=Path)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    args = parser.parse_args()
    views = original_views(args.check)
    build = BASE['build']
    build.__globals__.update(HERE=HERE, ITEMS=ITEMS, distinct_views=lambda item, _icon: tuple(enumerate(views[item])),
                             local_fit=fit_aura, __doc__=__doc__)
    result = build(args.from_readback, args.check)
    if not result[3]:
        parser.exit(1, 'No native aura art passed the registered overlay requirements.\n')
    if args.fixture:
        BASE['CAP']['exercise'](*result, args.check)
