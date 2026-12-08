"""Paint the Frost Lantern snow folk for Pet25042's two world stages."""

import argparse
from pathlib import Path
import runpy

from PIL import ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
MOTION = runpy.run_path(str(HERE / 'ground_shadow.py'))
BASE = MOTION['BASE']
art, shade, translated, outline_line, oval = (
    BASE[name] for name in ('art', 'shade', 'translated', 'outline_line', 'oval')
)
REFERENCES = {
    'snowLayersAndExpressiveFace': 'assets/maps/box/pieces/14125-festival-snowman-v2.png',
    'iceTintAndRoundedFootprint': 'assets/maps/exploration/pieces/16213-shovel-snowman.png',
}
SNOW = ('#7fa5bb', '#f7f2d9', '#5e809a')
FROST = ('#a3b9cb', '#fbf4dd', '#7991a8')
GLASS = ('#5792a9', '#c5e1db', '#50788d')
TEAL = ('#377b7e', '#98c2b2', '#366b78')
GOLD = ('#ad7a46', '#edd18b', '#9b714c')
NOSE = ('#c7794a', '#fac28b', '#9c6e59')
PINK = ('#cf9ca7', '#f4c6bc', '#a992a3')
TWIG = ('#806760', '#b9a183', '#725e62')
STEP = (0, 10, 19, -2, -17, -10)
BOB = (0, -3, -5, -1, 3, 4)


def glacier(pic, x, y, side, adult, phase):
    sway = STEP[phase] if adult else STEP[phase]*.51
    tips = [(-44, 7), (-36, -17), (-27 + sway*.20, -37), (-15, -48), (6, -57 if adult else -35),
            (19 + sway*.28, -37), (29, -40 if adult else -27), (43, -10), (38, 12), (-22, 19)]
    shade(pic, translated(tips, x, y), *GLASS, poly=True)
    d = ImageDraw.Draw(pic)
    sides = [(-41, 6), (-16, -9), (6, -32), (16, -18), (36, -7)]
    d.line(translated(sides, x, y), fill='#d9ebe2', width=5, joint='curve')
    if adult:
        crest = [(-2, -16), (9, -28), (20, -16), (18, -4), (7, 3)]
        shade(pic, translated(crest, x + (3 if side else 0), y), *GOLD, poly=True)
    oval(pic, (x - 4, y + 8), (74 if adult else 68, 17), FROST)


def arm(pic, root, sign, side, adult, phase, moving):
    x, y = root
    pace = STEP[phase]*(1 if moving else .49)
    if adult:
        wrist = (x + sign*(39 + pace*.28), y - 23 - pace*sign*.47)
        branch = [root, (x + sign*19, y - 9), wrist]
        outline_line(pic, branch, TWIG[1], TWIG[2], 11)
        points = [(wrist[0] - sign*6, wrist[1] + 3), wrist, (wrist[0] + sign*8, wrist[1] - 12)]
        outline_line(pic, points, '#9ac0ba', '#718e9b', 7)
        if side or sign < 0:
            oval(pic, wrist, (23, 21), GLASS)
    else:
        mitten = (x + sign*(20 + pace*.23), y - 2 - pace*sign*.28)
        outline_line(pic, [root, mitten], '#9bb8c6', '#64879c', 13)
        oval(pic, mitten, (28, 24), FROST)


def face(pic, x, y, side, rear, adult, phase, moving):
    oval(pic, (x, y), (106 if side else 117, 100 if adult else 98), SNOW)
    glaze = ImageDraw.Draw(pic)
    if rear:
        glaze.arc((x - 36, y - 30, x + 33, y + 14), 198, 341, fill='#d7e3d9', width=5)
        return
    fx = x + (15 if side else 0)
    for ix in ([fx + 9] if side else [fx - 23, fx + 23]):
        if phase == 4 and not moving:
            glaze.arc((ix - 9, y - 7, ix + 9, y + 14), 13, 150, fill='#567989', width=4)
        else:
            glaze.ellipse((ix - 9, y - 6, ix + 9, y + 14), fill='#4c7389')
            glaze.ellipse((ix - 5, y - 4, ix + 1, y + 2), fill='#f7ebcf')
        oval(pic, (ix + (3 if side else 0), y + 20), (18, 12), PINK)
    nx = fx + (15 if side else 0)
    nose = [(-11, -5), (6, -6), (21, 3), (8, 11), (-1, 10)] if side else [
        (-8, -1), (0, -7), (9, -1), (7, 9), (-6, 9)]
    shade(pic, translated(nose, nx, y + 10), *NOSE, poly=True)
    glaze.arc((nx - 18, y + 17, nx + 11, y + 35), 16, 161, fill='#8b817f', width=4)


def scarf(pic, x, y, side, rear, adult, phase, moving):
    step = STEP[phase] if moving else BOB[phase]
    hem = [(-46, -14), (-24, -11), (15, -14), (44, -19), (53, -5), (47, 12), (23, 23),
           (-2, 24), (-34, 17), (-51, 5)]
    shade(pic, translated(hem, x, y), *TEAL, poly=True)
    tie = [(-14, -1), (4, -7), (14, 4), (18 + step*.4, 25), (21 + step*.4, 46 if adult else 29),
           (6 + step*.5, 41 if adult else 25), (-2 + step*.4, 43 if adult else 26), (-5, 23)]
    tx = x + (22 if side else -19 if rear else 29)
    shade(pic, translated(tie, tx, y + 11), *TEAL, poly=True)
    d = ImageDraw.Draw(pic)
    d.line([(tx + 3, y + 14), (tx + 8 + step*.42, y + 37)], fill='#e0cf94', width=5)
    if adult and not rear:
        oval(pic, (x + (15 if side else 0), y + 7), (24, 20), GOLD)
        oval(pic, (x + (15 if side else 0), y + 7), (13, 12), GLASS)


def spirit(model, angle, phase, moving):
    pic = art()
    side, rear = angle in ('east', 'west'), angle == 'north'
    adult = model == 66
    drift = STEP[phase] if moving else 0
    y = 157 + (BOB[phase] if moving else phase - 2)
    x = 120
    for sign in (-1, 1):
        foot = (x + sign*(24 if side else 35) + drift*sign*.42, 219 - max(0, drift*sign)*.44)
        oval(pic, foot, (39 if adult else 47, 23), FROST)
    oval(pic, (x, y + 13), (125 if adult else 134, 119 if adult else 115), SNOW)
    for sign in (-1, 1):
        if side and sign > 0:
            continue
        arm(pic, (x + sign*50, y + 7), sign, side, adult, phase, moving)
    if not rear:
        for i in range(3 if adult else 1):
            oval(pic, (x + (26 if side else 0), y + 1 + i*17), (15, 13), GLASS if i == 1 else GOLD)
    hx, hy = x + (11 if side else 0), y - (66 if adult else 56)
    face(pic, hx, hy, side, rear, adult, phase, moving)
    glacier(pic, hx - (4 if side else 0), hy - 36, side, adult, phase)
    scarf(pic, x + (10 if side else 0), y - 15, side, rear, adult, phase, moving)
    return ImageOps.mirror(pic) if angle == 'west' else pic


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    MOTION['build'](HERE, 'Frost Lantern stages for Pet25042', ((25042,), 65, 66), spirit,
                    REFERENCES, parser.parse_args().check, flight=False)
