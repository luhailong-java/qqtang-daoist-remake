"""Draw the Moonbud deer and its branching-antler form for Pet25020."""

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
    'fawnCoatMoonTintedAntlersAndBlueKnot': 'assets/items/petcards/icons/28031-xiajiaolu-festival-card.png',
}
COAT = ('#a46d4e', '#e4b77f', '#764c41')
CREAM = ('#d5a77e', '#fff0c8', '#b18567')
FAR = ('#865b48', '#bf8e65', '#6f483e')
NAVY = ('#41516e', '#7a9db5', '#3b455d')
SILK = ('#536d8a', '#b3ccd4', '#455a74')
GOLD = ('#a88152', '#eed5a1', '#8c6c50')
STONES = ('#aaa6be', '#eee1cc', '#8e8196')
EAR = ('#cc977f', '#f3c1a3', '#a87c6a')
STEP = (0, 13, 21, 3, -19, -10)
BOB = (0, -3, -4, 0, 3, 4)


def foot(canvas, hip, phase, moving, far, front, side, rear, grown):
    sign = 1 if far == front else -1
    stride = STEP[phase]*sign if moving else 0
    x, y = hip
    ground = (221 if far else 233) - max(0, stride)*(0.48 if grown else .38)
    toe = (x + stride*(.88 if side else .21) + (2 if side and front else 0), ground)
    knee = ((x + toe[0])/2 + (-8 if side and front else 4), (y + ground)/2 - 5)
    fur = FAR if far else COAT
    outline_line(canvas, [hip, knee, toe], fur[1], fur[2], 12 if grown else 15)
    oval(canvas, (toe[0] + (4 if side else 0), toe[1]), (19 if grown else 24, 13), FAR)
    cu = ImageDraw.Draw(canvas)
    cu.line((toe[0], toe[1] - 2, toe[0] + (5 if side else 0), toe[1] + 4),
            fill='#684640' if rear or far else '#ad7e61', width=3)


def coat(canvas, y, side, rear, grown, phase):
    d = ImageDraw.Draw(canvas)
    if side or rear:
        tail = [(-8, 2), (-14, -7), (-14 + BOB[phase]*.5, -23), (0, -19), (12, -7), (6, 10)]
        shade(canvas, translated(tail, 53 if side else 119, y + (9 if side else 23)), *CREAM, poly=True)
    center = (108 if side else 119, y + 23)
    oval(canvas, center, (127 if side else 93, 76 if grown else 67), COAT)
    if side:
        oval(canvas, (139, y + 15), (74, 70 if grown else 62), COAT)
        dots = [(66, 5), (84, 11), (101, 6), (76, 23), (95, 27), (58, 19)]
    elif rear:
        oval(canvas, (119, y + 27), (55, 46), CREAM)
        dots = [(89, 12), (104, 7), (131, 7), (148, 12), (94, 25), (143, 29)]
    else:
        oval(canvas, (120, y + 34), (56, 61 if grown else 52), CREAM)
        dots = [(94, 14), (145, 15), (93, 28), (149, 28)]
    for i, (px, py) in enumerate(dots):
        w = (3, 5, 4)[i % 3]
        d.ellipse((px - w, y + py - 3, px + w, y + py + 3), fill='#f2dcad')
    if rear:
        d.arc((100, y + 10, 139, y + 46), 195, 344, fill='#b88966', width=3)


def antler(canvas, x, y, sign, grown, phase):
    tip = x + sign*(19 if grown else 12)
    bend = x + sign*12
    end = y - (58 if grown else 33) + BOB[phase]*.32
    thick = 7 if grown else 5
    outline_line(canvas, [(x, y), (bend, y - 22), (tip, end)], '#d4bdd1', '#957f92', thick)
    if grown:
        fork = [(bend - sign*3, y - 20), (x + sign*28, y - 31), (x + sign*34, y - 45)]
        tine = [(tip, y - 37), (x + sign*8, y - 45), (x + sign*7, y - 56)]
        outline_line(canvas, fork, '#e4ccb7', '#92788d', 6)
        outline_line(canvas, tine, '#dfbad0', '#8d7788', 5)
        oval(canvas, (fork[-1][0], fork[-1][1] + 1), (11, 10), GOLD)
    else:
        leaf = [(0, 1), (-5, -8), (-2, -14), (8, -13), (10, -6), (6, 2)]
        shade(canvas, translated(leaf, tip - 2, end + 4), *STONES, poly=True)


def portrait(canvas, x, y, side, rear, grown, phase, moving):
    neck_y = y + (47 if grown else 35)
    oval(canvas, (x - (13 if side else 0), neck_y), (58, 85 if grown else 67), COAT)
    if not rear:
        oval(canvas, (x + (9 if side else 0), neck_y + 12), (41, 56), CREAM)
    signs = (-1, 1)
    for sign in signs:
        px = x + sign*(24 if not side else 16) - (9 if side else 0)
        antler(canvas, px, y - 25 + (3 if side and sign > 0 else 0), sign, grown, phase)

    ear_drop = BOB[phase]*.55
    for sign in signs:
        ex = x + sign*(31 if not side else 26) - (11 if side else 0)
        shape = [(2, 8), (14, -14), (38, -23 + ear_drop), (36, -7), (25, 12), (9, 17)]
        outer = [(ex + sign*dx, y + dy) for dx, dy in shape]
        shade(canvas, outer, *COAT, poly=True)
        if not rear:
            shape = [(9, 5), (17, -8), (30, -14 + ear_drop), (28, -3), (19, 10)]
            shade(canvas, [(ex + sign*dx, y + dy) for dx, dy in shape], *EAR, poly=True)
    oval(canvas, (x, y + 6), (96 if grown else 105, 82 if grown else 85), COAT)
    d = ImageDraw.Draw(canvas)
    if rear:
        d.arc((x - 29, y - 13, x + 25, y + 22), 33, 142, fill='#c69062', width=5)
        d.arc((x - 20, y - 20, x + 18, y + 9), 32, 148, fill='#efbe89', width=4)
    else:
        muzzle = (x + (31 if side else 0), y + 27)
        oval(canvas, muzzle, (65 if side else 67, 45), CREAM)
        eyes = (x + 18,) if side else (x - 25, x + 25)
        for px in eyes:
            if phase == 4 and not moving:
                d.arc((px - 11, y + 0, px + 11, y + 22), 206, 342, fill='#5c3f42', width=4)
            else:
                d.ellipse((px - 11, y - 4, px + 11, y + 20), fill='#5a3d44')
                d.ellipse((px - 7, y + 8, px + 7, y + 17), fill='#ba7d53')
                d.ellipse((px - 6, y - 2, px, y + 4), fill='#fff5d4')
        nx = muzzle[0] + (21 if side else 0)
        d.rounded_rectangle((nx - 8, y + 19, nx + 9, y + 29), radius=4, fill='#6d4545')
        d.arc((nx - 12, y + 22, nx + 7, y + 39), 12, 156, fill='#98605c', width=4)
        blaze = [(-6, 0), (1, -9), (8, -1), (1, 12)]
        shade(canvas, translated(blaze, x + (36 if side else 0), y - 13), *CREAM, poly=True)

    neck_x = x - (14 if side else 0)
    cuff = [(-31, -4), (-10, 6), (20, -3), (32, 2), (28, 15), (3, 25), (-23, 17)]
    shade(canvas, translated(cuff, neck_x, neck_y + 6), *NAVY, poly=True)
    knot_x = neck_x - 18 if side else neck_x
    if rear or grown:
        curl = [(-16, 2), (4, -7), (18, 1), (15, 12), (7, 16), (-2, 9), (-12, 14)]
        shade(canvas, translated(curl, knot_x, neck_y + 17), *SILK, poly=True)
    if not rear:
        oval(canvas, (neck_x + (14 if side else 0), neck_y + 30), (19, 19), GOLD)
        ImageDraw.Draw(canvas).arc((neck_x + (10 if side else -4), neck_y + 25,
                                   neck_x + (20 if side else 6), neck_y + 34),
                                  26, 225, fill='#fff0aa', width=3)


def deer(model, angle, phase, moving):
    canvas = art()
    side, rear = angle == 'east', angle == 'north'
    grown = model == 38
    y = (155 if grown else 163) + (BOB[phase] if moving else phase - 2)
    across = (76, 142) if side else (91, 146)
    front = (81, 153) if side else (99, 139)
    for is_front, px in enumerate(across):
        foot(canvas, (px, y + 33), phase, moving, True, is_front == 1, side, rear, grown)
    coat(canvas, y, side, rear, grown, phase)
    for is_front, px in enumerate(front):
        foot(canvas, (px, y + 48), phase, moving, False, is_front == 1, side, rear, grown)
    if rear:
        oval(canvas, (119, y + 40), (54, 28), CREAM)
    portrait(canvas, 155 if side else 119, y - (48 if grown else 34), side, rear, grown, phase, moving)
    return canvas


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    BASE['build'](HERE, 'Moonbud deer for Pet25020', ((25020,), 37, 38), deer, REFERENCES,
                  parser.parse_args().check)
