"""Draw a peach-bud child that grows from crawling to upright steps on Pet25018."""

import argparse
from pathlib import Path
import runpy

from PIL import ImageDraw


HERE = Path(__file__).resolve().parent
BASE = runpy.run_path(str(HERE.parent / 'spring-native-pet-growth-bamboo-drum-v1/ground.py'))
art, shade, translated, outline_line, oval = (
    BASE[name] for name in ('art', 'shade', 'translated', 'outline_line', 'oval')
)
REFERENCES = {
    'peachFlowersTopknotsAndRoseSilk': 'assets/items/petcards/icons/28029-peach-baby-girl-card.png',
}
SKIN = ('#dc9676', '#ffdbb3', '#9a6554')
HAIR = ('#452c2c', '#855942', '#51302f')
ROSE = ('#ad535d', '#ef9190', '#8c4857')
PINK = ('#d3817e', '#ffd4b1', '#a95b60')
PETAL = ('#dd969c', '#ffebc8', '#b97178')
JADE = ('#577f61', '#b5c98e', '#486b59')
GOLD = ('#ae7642', '#f3cb80', '#a17044')
STEP = (0, 14, 21, 1, -19, -12)
BOB = (0, -3, -5, -2, 2, 4)


def flower(canvas, x, y, size):
    for dx, dy in ((-1, 0), (-.55, -.8), (.5, -.84), (1, 0), (0, .75)):
        oval(canvas, (x + dx*size, y + dy*size), (size*1.40, size*1.35), PETAL)
    oval(canvas, (x, y), (size, size), GOLD)


def head(canvas, x, y, side, rear, grown, phase, moving):
    ears = (-1,) if side else (-1, 1)
    if grown:
        for sign in ears:
            oval(canvas, (x + sign*38, y - 37), (47, 42), HAIR)
    else:
        shade(canvas, translated([(-18, -28), (-28, -54), (-21, -67), (5, -62), (18, -42), (12, -28)],
                                 x - (10 if side else 0), y), *HAIR, poly=True)
    oval(canvas, (x, y), (98 if grown else 115, 98 if grown else 101), HAIR)
    for sign in ears:
        oval(canvas, (x + sign*(45 if grown else 51), y + 12), (23, 29), SKIN)
    d = ImageDraw.Draw(canvas)
    if rear:
        for dx in (-17, 7, 27):
            d.arc((x + dx - 20, y - 24, x + dx + 10, y + 27), 60, 140, fill='#a07455', width=4)
        d.arc((x - 17, y + 20, x + 17, y + 51), 17, 167, fill='#b57a69', width=5)
    else:
        face = x + (19 if side else 0)
        oval(canvas, (face, y + 12), (83 if side else 88, 76), SKIN)
        fringe = [(-43, -9), (-38, -27), (-22, -42), (9, -45), (36, -27), (39, -13),
                  (27, -19), (19, -9), (7, -20), (-4, -9), (-16, -18), (-28, -5)]
        shade(canvas, translated(fringe, face - (5 if side else 0), y), *HAIR, poly=True)
        eyes = (face + 10,) if side else (face - 23, face + 22)
        for eye_x in eyes:
            if phase == 4 and not moving:
                d.arc((eye_x - 9, y - 1, eye_x + 9, y + 15), 200, 337, fill='#704049', width=4)
            else:
                d.ellipse((eye_x - 10, y - 4, eye_x + 10, y + 17), fill='#694047')
                d.ellipse((eye_x - 7, y + 6, eye_x + 7, y + 14), fill='#ba725d')
                d.ellipse((eye_x - 5, y - 2, eye_x + 1, y + 4), fill='#fff4d6')
            d.ellipse((eye_x - 12, y + 19, eye_x + 9, y + 26), fill='#eea18e')
        mouth = face + (20 if side else 0)
        d.arc((mouth - 9, y + 17, mouth + 9, y + 33), 14, 166, fill='#a96159', width=4)
        d.point((mouth + 1, y + 16), fill='#dc9a7d')
    clip = x + (-35 if side or grown else 12)
    flower(canvas, clip, y - (35 if grown else 46), 9 if grown else 10)
    if grown and not side:
        flower(canvas, x + 35, y - 37, 8)
    swing = BOB[phase] if moving else phase - 2
    ribbon = [(-5, 0), (7, 2), (9 + swing, 22), (2 + swing, 15), (-6 + swing, 20), (-3, 11)]
    shade(canvas, translated(ribbon, clip - 5, y - 27), *ROSE, poly=True)


def crawling(canvas, side, rear, phase, moving):
    step = STEP[phase] if moving else 0
    breath = BOB[phase] if moving else phase - 2
    x = 91 if side else 118
    y = 161 + breath
    for sign in (-1, 1):
        h = x + sign*(12 if side else 21)
        knee = (h - 24 + step*sign*.35 if side else h + sign*6, y + 31 - max(0, step*sign)//4)
        foot = (knee[0] - 15 if side else knee[0] + sign*7, knee[1] + 5)
        outline_line(canvas, [(h, y + 1), knee, foot], '#e7aa89', '#aa6a60', 14)
        oval(canvas, foot, (26, 18), SKIN)
    oval(canvas, (x, y + 7), (99 if side else 92, 62), ROSE)
    hem = [(-41, -2), (-35, -20), (-11, -29), (12, -24), (43, -13), (37, 16), (20, 22),
           (5, 15), (-12, 22), (-30, 13)]
    shade(canvas, translated(hem, x, y), *PINK, poly=True)
    if side or rear:
        leaf = [(-26, 1), (-11, -6), (0, 4), (14, -5), (27, 0), (10, 15), (-7, 16)]
        shade(canvas, translated(leaf, x - (9 if side else 0), y + 5), *JADE, poly=True)
        flower(canvas, x - (13 if side else 0), y + 10, 6)
    hx = 161 if side else 119
    head(canvas, hx, 111 + breath//2, side, rear, False, phase, moving)
    for sign in (-1, 1):
        if side and sign > 0:
            continue
        shoulder = (x + (39 if side else sign*29), y + 2)
        palm = (shoulder[0] + (33 if side else sign*13) + step*sign*.53,
                y + 40 - max(0, -step*sign)//2)
        joint = (palm[0] - (14 if side else sign*6), y + 22)
        outline_line(canvas, [shoulder, joint, palm], '#efbc98', '#a97561', 14)
        oval(canvas, palm, (27, 16), SKIN)
    if not rear:
        oval(canvas, (hx + (13 if side else 0), 155 + breath//2), (25, 11), JADE)


def upright(canvas, side, rear, phase, moving):
    step = STEP[phase] if moving else 0
    y = 157 + (BOB[phase] if moving else phase - 2)
    for sign in (-1, 1):
        h = 118 + sign*(11 if side else 21)
        foot = (h + step*sign*(.9 if side else .27), 223 - max(0, step*sign)//2)
        knee = ((foot[0] + h)/2 - 3, foot[1] - 21)
        outline_line(canvas, [(h, y + 23), knee, foot], '#e6b88e', '#955c59', 13)
        oval(canvas, (foot[0] + (6 if side else 0), foot[1]), (28, 17), ROSE)
        ImageDraw.Draw(canvas).line([(foot[0] - 3, foot[1] - 3), (foot[0] + 9, foot[1] - 4)], fill='#eabb80', width=3)
    skirt = [(-25, -29), (27, -27), (35, -5), (45, 31), (25, 42), (1, 39), (-28, 42), (-44, 31)]
    shade(canvas, translated(skirt, 119, y), *ROSE, poly=True)
    for sign in (-1, 0, 1):
        leaf = [(-15, -11), (8, -17), (19, 1), (12, 20), (-5, 25), (-16, 11)]
        shade(canvas, translated(leaf, 117 + sign*22 + step*sign*.13, y + 19), *PINK, poly=True)
    sash = [(-32, -4), (23, -3), (34, 5), (20, 15), (-28, 12)]
    shade(canvas, translated(sash, 120, y), *JADE, poly=True)
    for sign in (-1, 1):
        if side and sign > 0:
            continue
        shoulder = (119 + sign*31, y - 17)
        palm = (shoulder[0] + (18 if side else sign*16) + step*.45, y + 15 - step*sign*.40)
        outline_line(canvas, [shoulder, (shoulder[0] + sign*10, y - 1), palm], '#e9a58d', '#a85e66', 24)
        oval(canvas, palm, (21, 18), SKIN)
    head(canvas, 133 if side else 120, y - 63, side, rear, True, phase, moving)
    if rear:
        ribbon = [(-4, -4), (-21, -10), (-33, 0), (-17, 10), (0, 5), (18, 12), (29, 1), (18, -9)]
        shade(canvas, translated(ribbon, 119 + step*.12, y + 7), *JADE, poly=True)
    else:
        flower(canvas, 129 if side else 120, y + 8, 7)


def child(model, angle, phase, moving):
    canvas = art()
    paint = crawling if model == 35 else upright
    paint(canvas, angle == 'east', angle == 'north', phase, moving)
    return canvas


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    BASE['build'](HERE, 'Peach-bud childhood for Pet25018', ((25018,), 35, 36), child,
                  REFERENCES, parser.parse_args().check)
