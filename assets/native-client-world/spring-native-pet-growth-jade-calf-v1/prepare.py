"""Draw the quadrupedal and upright jade-calf stages on Pet25022."""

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
    'creamCoatCharcoalPatchAndJadeMedallion': 'assets/items/petcards/icons/28033-fortune-jade-calf-card.png',
}
CREAM = ('#c3afa3', '#fff3d7', '#8e7770')
FAR = ('#8a7773', '#cfb5a2', '#77616a')
COAL = ('#443b42', '#766370', '#483843')
PINK = ('#ce8d87', '#f7b6a0', '#9d6770')
GOLD = ('#af7746', '#f6d596', '#8a624c')
JADE = ('#467460', '#a8c49c', '#42645e')
SASH = ('#ae6252', '#e5a277', '#85495d')
STEP = (0, 18, 23, -2, -20, -12)
BREATH = (0, -2, -4, 0, 2, 3)


def medallion(canvas, x, y, grown):
    size = 29 if grown else 22
    oval(canvas, (x, y), (size, size), GOLD)
    oval(canvas, (x, y), (size - 9, size - 9), JADE)
    pen = ImageDraw.Draw(canvas)
    half = 6 if grown else 4
    pen.line([(x - half, y + 1), (x, y - half), (x + half, y + 1)], fill='#f5e0a0', width=3)


def head(canvas, x, y, side, rear, grown, phase, moving):
    ears = (-1, 1)
    for sign in ears:
        hx = x + sign*(30 if not side else 17) - (12 if side else 0)
        horn = [(0, 2), (3, -13), (0, -25), (-9, -44 if grown else -30), (6, -38 if grown else -26),
                (19, -25 if grown else -18), (19, -13), (11, 1)]
        shade(canvas, [(hx + sign*dx, y - 26 + dy) for dx, dy in horn], *GOLD, poly=True)
    for sign in ears:
        if side and sign == 1:
            continue
        ex = x + sign*39 - (7 if side else 0)
        ear_bob = BREATH[phase] * sign
        ear = [(0, 5), (10, -12), (34, -16 + ear_bob), (45, -7 + ear_bob),
               (35, 13), (20, 21), (8, 14)]
        shade(canvas, [(ex + sign*dx, y + dy) for dx, dy in ear], *(COAL if sign < 0 else CREAM), poly=True)
        ear = [(10, 3), (22, -6), (34, -6 + ear_bob), (29, 8), (18, 13)]
        if not rear:
            shade(canvas, [(ex + sign*dx, y + dy) for dx, dy in ear], *PINK, poly=True)
    oval(canvas, (x, y + 6), (114 if grown else 121, 99), CREAM)
    patch = [(-36, 10), (-50, -10), (-38, -36), (-21, -40), (-29, -28), (-13, -27),
             (-25, -10), (-18, 8), (-27, 24), (-37, 25)]
    sign = -1 if rear else 1
    shade(canvas, [(x + sign*dx, y + dy) for dx, dy in patch], *COAL, poly=True)
    pen = ImageDraw.Draw(canvas)
    if rear:
        pen.arc((x - 21, y - 20, x + 24, y + 10), 18, 145, fill='#ebd2b1', width=4)
        return
    snout = x + (28 if side else 0)
    oval(canvas, (snout, y + 26), (65 if side else 77, 44), PINK)
    for pupil in ([x + 18] if side else [x - 26, x + 26]):
        if phase == 4 and not moving:
            pen.arc((pupil - 11, y - 6, pupil + 11, y + 15), 201, 338, fill='#684453', width=4)
        else:
            pen.ellipse((pupil - 10, y - 10, pupil + 10, y + 14), fill='#5b3946')
            pen.ellipse((pupil - 7, y + 2, pupil + 7, y + 11), fill='#b47763')
            pen.ellipse((pupil - 6, y - 8, pupil + 1, y - 1), fill='#fff0d4')
    for dx in ((14,) if side else (-18, 18)):
        pen.ellipse((snout + dx - 4, y + 20, snout + dx + 4, y + 26), fill='#965968')
    pen.arc((snout - 18, y + 22, snout + 18, y + 39), 16, 162, fill='#ab6371', width=4)


def hoof(canvas, origin, stride, side, near, ground):
    x, y = origin
    toe = (x + stride*(1 if side else .28), ground - max(0, stride)*.48)
    knee = ((x + toe[0])/2 - (8 if side else 0), toe[1] - 16)
    fur = CREAM if near else FAR
    outline_line(canvas, [origin, knee, toe], fur[1], fur[2], 15)
    oval(canvas, (toe[0] + (5 if side else 0), toe[1]), (27, 17), COAL)
    ImageDraw.Draw(canvas).line((toe[0] + 2, toe[1] - 3, toe[0] + 2, toe[1] + 4), fill='#ad8a88', width=3)


def calf(canvas, side, rear, phase, moving):
    stride = STEP[phase] if moving else 0
    sway = BREATH[phase] if moving else phase - 2
    y = 161 + sway
    x = 101 if side else 120
    if side or rear:
        tail = (x - 72 if side else x + 13 + sway, y - 4 if side else y + 36)
        outline_line(canvas, [(x - 34 if side else x, y + 5), (tail[0] + 6, tail[1] + 6), tail], '#d2b399', '#8d7372', 8)
        oval(canvas, tail, (22, 15), COAL)
    for sign in (-1, 1):
        hoof(canvas, (x + sign*(32 if side else 21), y + 25), stride*sign, side, False, 217)
    oval(canvas, (x, y + 20), (125 if side else 95, 66), CREAM)
    spot = [(-43, 0), (-45, -17), (-28, -25), (-15, -17), (-12, 0), (-25, 14), (-40, 10)]
    shade(canvas, translated(spot, x + (13 if rear else 0), y + 19), *COAL, poly=True)
    for sign in (-1, 1):
        hoof(canvas, (x + sign*(39 if side else 28), y + 39), -stride*sign, side, True, 232)
    hx = 151 if side else 120
    head(canvas, hx, 128 + sway//2, side, rear, False, phase, moving)
    if not rear:
        pen = ImageDraw.Draw(canvas)
        pen.arc((hx - 37, y - 11, hx + 32, y + 20), 9, 169, fill='#699881', width=11)
        medallion(canvas, hx + (15 if side else 0), y + 19, False)


def steward(canvas, side, rear, phase, moving):
    stride = STEP[phase] if moving else 0
    sway = BREATH[phase] if moving else phase - 2
    y = 160 + sway
    for sign in (-1, 1):
        hoof(canvas, (118 + sign*(10 if side else 23), y + 38), stride*sign, side, True, 229)
    robe = [(-32, -33), (29, -31), (43, -5), (39, 28), (28, 41), (-29, 41), (-43, 28), (-45, -5)]
    shade(canvas, translated(robe, 119, y), *JADE, poly=True)
    apron = [(-21, -25), (21, -22), (24, 29), (11, 40), (-14, 40), (-25, 27)]
    shade(canvas, translated(apron, 119, y), *(JADE if rear else SASH), poly=True)
    d = ImageDraw.Draw(canvas)
    d.line([(88, y + 11), (123, y + 22), (152, y + 10)], fill='#e7c28c', width=6, joint='curve')
    if rear:
        tail = (118 + stride*.44, y + 45)
        outline_line(canvas, [(118, y + 22), (tail[0] - 10, tail[1] - 10), tail], '#d0b398', '#937878', 8)
        oval(canvas, tail, (19, 16), COAL)
    for sign in (-1, 1):
        if side and sign > 0:
            continue
        shoulder = (119 + sign*34, y - 8)
        palm = (shoulder[0] + (20 if side else sign*12) + stride*.45, y + 19 - stride*sign*.43)
        outline_line(canvas, [shoulder, (shoulder[0] + sign*8, y + 7), palm], '#a1bd97', '#456d61', 21)
        oval(canvas, palm, (23, 20), COAL)
    hx = 131 if side else 119
    head(canvas, hx, 99 + sway, side, rear, True, phase, moving)
    if not rear:
        medallion(canvas, 132 if side else 120, y + 3, True)


def jade_calf(model, angle, phase, moving):
    canvas = art()
    paint = calf if model == 41 else steward
    paint(canvas, angle == 'east', angle == 'north', phase, moving)
    return canvas


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    BASE['build'](HERE, 'Jade calf stages for Pet25022', ((25022,), 41, 42), jade_calf,
                  REFERENCES, parser.parse_args().check)
