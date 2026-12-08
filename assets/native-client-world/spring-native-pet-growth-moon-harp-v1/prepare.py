"""Draw the Moon Harp performer for Pet25033's two registered stages."""

import argparse
from pathlib import Path
import runpy

from PIL import ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
SHADOW = runpy.run_path(str(HERE / 'shadowed_bgra.py'))
BASE = SHADOW['BASE']
art, shade, translated, outline_line, oval = (
    BASE[name] for name in ('art', 'shade', 'translated', 'outline_line', 'oval')
)
REFERENCES = {
    'crescentHairpinIvorySleevesAndHarp': 'assets/items/petcards/icons/28045-yuexianshi-musician-card.png',
}
HAIR = ('#483432', '#967050', '#533a38')
SKIN = ('#da9b7d', '#ffdfb7', '#ae7864')
IVORY = ('#c2b294', '#fff2cb', '#a59076')
TEAL = ('#3c786e', '#a5c8a5', '#3e645d')
PINE = ('#415c66', '#759a93', '#3e5c5e')
GOLD = ('#a87b49', '#f7d989', '#8f6e48')
PINK = ('#c6898b', '#f6c6ad', '#ad7580')
STEP = (0, 15, 22, -3, -19, -11)
BREATH = (0, -2, -4, 0, 2, 3)


def shoe(pic, tip, side, grown):
    x, y = tip
    oval(pic, (x + (5 if side else 0), y), (25 if grown else 23, 14), TEAL if grown else GOLD)
    ImageDraw.Draw(pic).line([(x - 4, y - 4), (x + 9, y - 2)], fill='#e5cd91', width=3)


def harp(pic, x, y, phase, moving):
    sway = STEP[phase]*.27 if moving else 0
    frame = [(-26, 22), (-18, -34), (-10, -46), (14, -39), (38, -29), (43, -15),
             (21, 9), (-4, 28), (-21, 31)]
    points = [(x + dx + sway*(dy/45), y + dy) for dx, dy in frame]
    shade(pic, points, *TEAL, poly=True)
    upper = [(-25, 23), (-17, -31), (-11, -45), (12, -39), (35, -28)]
    lower = [(-25, 23), (-8, 27), (20, 9), (39, -16), (39, -25)]
    for beam in (upper, lower):
        anchors = [(x + dx + sway*(dy/45), y + dy) for dx, dy in beam]
        outline_line(pic, anchors, '#efd48e', '#9a714b', 6)
    pen = ImageDraw.Draw(pic)
    for i in range(5):
        cx = x - 10 + i*9
        pen.line((cx - sway*.6, y - 39 + i*3, cx + sway*.28, y + 20 - i*7), fill='#fff1bc', width=2)
    oval(pic, (x - 23 + sway*.42, y + 20), (16, 15), GOLD)


def hair_veil(pic, x, y, side, rear, grown, phase, moving):
    stride = STEP[phase]*.5 if moving else BREATH[phase]
    width = 50 if rear else 44
    tips = [(-39, -32), (20, -38), (width, -20), (width - 5, 22), (width - 11 + stride*.4, 62),
            (18 + stride*.6, 83 if grown else 67), (-15 + stride*.7, 76 if grown else 65),
            (-43 + stride*.9, 66 if grown else 54), (-width - 8, 30), (-width - 4, -8)]
    if side:
        tips = [(dx - 10 if dy > 20 else dx, dy) for dx, dy in tips]
    shade(pic, translated(tips, x, y), *HAIR, poly=True)
    d = ImageDraw.Draw(pic)
    for dx in (-22, 1, 24):
        d.line([(x + dx, y + 8), (x + dx - 5, y + 29), (x + dx + stride*.58 - 5, y + 57)],
               fill='#b48a63' if rear else '#936d52', width=4, joint='curve')


def face(pic, x, y, side, grown, phase, moving):
    oval(pic, (x, y), (91 if grown else 101, 81 if grown else 91), HAIR)
    fx = x + (17 if side else 0)
    oval(pic, (fx, y + 10), (73 if side else 80, 70 if grown else 76), SKIN)
    brow = [(-34, -13), (-31, -28), (-13, -42), (17, -39), (29, -28), (31, -20),
            (22, -26), (13, -23), (1, -10), (-12, -17), (-26, -10)]
    shade(pic, translated(brow, fx - (7 if side else 0), y), *HAIR, poly=True)
    d = ImageDraw.Draw(pic)
    for px in ([fx + 11] if side else [fx - 19, fx + 20]):
        if phase == 4 and not moving:
            d.arc((px - 8, y + 1, px + 8, y + 15), 229, 348, fill='#745052', width=4)
        else:
            d.ellipse((px - 8, y - 4, px + 8, y + 15), fill='#67454a')
            d.ellipse((px - 5, y + 5, px + 6, y + 13), fill='#b88162')
            d.ellipse((px - 5, y - 2, px, y + 3), fill='#fff4d6')
        d.ellipse((px - 7, y + 16, px + 8, y + 23), fill='#eda992')
    mx = fx + (18 if side else 0)
    d.arc((mx - 8, y + 18, mx + 8, y + 31), 9, 165, fill='#a16459', width=4)


def jewel(pic, hx, hy, side, rear, grown, phase, moving):
    x = hx - (34 if side else 25)
    swing = STEP[phase]*.32 if moving else BREATH[phase]*.67
    sprig = [(-10, 0), (-14, -14), (-9, -25), (1, -31), (-1, -19), (4, -9), (15, -7), (9, 2)]
    shade(pic, translated(sprig, x, hy - 14), *TEAL, poly=True)
    for dx, dy in ((-11, 2), (-2, -1), (5, 3)):
        oval(pic, (x + dx, hy - 15 + dy), (13, 13), GOLD)
    if grown:
        branch = [(x - 4, hy - 8), (x - 14, hy + 10), (x - 17 + swing, hy + 33)]
        outline_line(pic, branch, '#e7cb90', '#877058', 5)
        oval(pic, branch[-1], (11, 16), TEAL if rear else GOLD)


def performer(model, angle, phase, moving):
    pic = art()
    side, rear = angle in ('east', 'west'), angle == 'north'
    grown = model == 56
    rise = BREATH[phase] if moving else phase - 2
    step = STEP[phase] if moving else 0
    y = (144 if grown else 154) + rise
    for sign in (-1, 1):
        x = 120 + sign*(11 if side else 21)
        toe = (x + step*sign*(.92 if side else .28), 232 - max(0, step*sign)*.40)
        outline_line(pic, [(x, y + 27), ((x + toe[0])/2 - 2, toe[1] - 19), toe],
                     '#d9d3ac' if grown else '#f3c5a3', '#8a796a', 14)
        shoe(pic, toe, side, grown)
    outer = [(-27, -25), (23, -28), (36, 0), (43, 37), (18, 57 if grown else 46),
             (4, 49), (-17, 54 if grown else 48), (-42, 39)]
    shade(pic, translated(outer, 119, y), *(PINE if grown else TEAL), poly=True)
    skirt = [(-23, -14), (18, -18), (28, 17), (23 + step*.12, 43), (5, 50), (-22, 33)]
    shade(pic, translated(skirt, 119, y), *IVORY, poly=True)
    sash = [(-29, -13), (-15, -15), (26, 1), (32, 13), (10, 13), (-26, -3)]
    shade(pic, translated(sash, 119, y), *TEAL, poly=True)
    hx, hy = (133 if side else 119), y - (66 if grown else 61)
    hair_veil(pic, hx, hy, side, rear, grown, phase, moving)
    if not rear:
        face(pic, hx, hy, side, grown, phase, moving)
    jewel(pic, hx, hy, side, rear, grown, phase, moving)
    if grown and not rear:
        harp(pic, 148 if side else 149, y + 13, phase, moving)
    for sign in (-1, 1):
        if rear or side and sign > 0:
            continue
        shoulder = (120 + sign*28, y - 14)
        palm = (shoulder[0] + (35 if side else sign*10) + step*.54,
                y + (12 if grown else 18) - step*sign*.40)
        elbow = (shoulder[0] + (14 if side else sign*13), y + 2)
        outline_line(pic, [shoulder, elbow, palm], '#eee1b6', '#a68b73', 18)
        oval(pic, palm, (17, 17), SKIN)
    if not grown and not rear:
        oval(pic, (129 if side else 119, y - 2), (18, 18), GOLD)
        oval(pic, (129 if side else 119, y - 2), (10, 10), PINK)
    return ImageOps.mirror(pic) if angle == 'west' else pic


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    SHADOW['build'](HERE, 'Moon Harp stages for Pet25033', ((25033,), 55, 56), performer,
                    REFERENCES, parser.parse_args().check, flight=False)
