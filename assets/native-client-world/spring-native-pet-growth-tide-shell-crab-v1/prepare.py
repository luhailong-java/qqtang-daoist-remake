"""Draw the tide-shell crab stages for Pet25032's stationary and side-step views."""

import argparse
from pathlib import Path
import runpy

from PIL import ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
BGRA = runpy.run_path(str(HERE.parent / 'spring-native-pet-growth-plume-penguin-v1/bgra.py'))
BASE = BGRA['BASE']
art, shade, translated, outline_line, oval = (
    BASE[name] for name in ('art', 'shade', 'translated', 'outline_line', 'oval')
)
REFERENCES = {
    'shellPlateClawsAndEyeStalks': 'assets/creatures/spring-native-crab-fish-role144-v1/30097-idle.png',
    'independentPincersAndGroundFootwork': 'assets/creatures/spring-native-crab-fish-role144-v1/162/walk-contact.png',
}
SHELL = ('#4c8276', '#b2cdaf', '#3c645f')
FAR = ('#53776f', '#97b4a0', '#425d59')
IVORY = ('#ac9c7c', '#eee2b7', '#80775d')
RUST = ('#b06e57', '#e8ac78', '#865650')
BRASS = ('#a77d4d', '#ead793', '#7e674e')
EYE = ('#938366', '#f2dfad', '#66644f')
WAVE = (0, 11, 18, -3, -16, -9)
NOD = (0, -3, -5, 0, 3, 4)


def legs(pic, side, phase, moving, adult):
    stride = WAVE[phase] if moving else 0
    for bank in (-1, 1):
        for index in range(4):
            gait = (stride if index % 2 == 0 else -stride)*bank
            if side:
                x = 84 + index*22 + bank*7
                hip, elbow = (x, 173 + bank*5), (x + 3 + gait*.28, 193 + bank*8)
                toe = (x + gait*.67 + 4, 219 + bank*5 - max(0, gait)*.42)
            else:
                x = 119
                hip, elbow = (x + bank*(44 + index*3), 160 + index*11), (x + bank*(63 + index*7), 168 + index*12)
                toe = (elbow[0] + bank*(11 + gait*.37), 194 + index*11 - max(0, gait)*.43)
            mat = FAR if bank < 0 else SHELL
            outline_line(pic, [hip, elbow, toe], mat[1], mat[2], 10 if adult else 9)
            oval(pic, elbow, (13, 12), RUST)
            oval(pic, toe, (15, 10), IVORY)


def pincer(pic, x, y, sign, pose, adult, variant):
    center = (x + sign*(9 if adult else 7), y - (23 if adult else 17) + pose*.28*sign)
    knuckle = (x + sign*(17 if adult else 13), y + 10)
    outline_line(pic, [(x - sign*8, y + 43), knuckle, center], SHELL[1], SHELL[2], 15 if adult else 12)
    oval(pic, knuckle, (23 if adult else 17, 20 if adult else 17), BRASS)
    cx, cy = center
    base = (48 if adult else 34, 38 if adult else 29)
    oval(pic, center, base, SHELL)
    pinch = pose*sign*.26
    if adult:
        tall = [(0, 5), (4, -19), (28, -40), (44, -60 if variant else -57), (46, -38),
                (35, -16), (19, 3), (8, 11)]
        low = [(-9, 6), (5, -5), (24, -16 + pinch), (46, -24 + pinch), (43, -7 + pinch),
               (23, 12), (6, 17)]
    else:
        tall = [(0, 4), (1, -17), (11, -33), (22, -39), (20, -23), (16, -10), (8, 7)]
        low = [(-5, 6), (4, -3), (18, -12 + pinch), (33, -24 + pinch), (30, -8 + pinch),
               (20, 7), (7, 13)]

    def anchored(shape):
        return [(cx + sign*dx, cy + dy) for dx, dy in shape]

    shade(pic, anchored(tall), *(IVORY if adult else SHELL), poly=True)
    shade(pic, anchored(low), *(IVORY if adult else SHELL), poly=True)
    d = ImageDraw.Draw(pic)
    d.line(anchored([(5, -16), (15, -27), (25 if adult else 19, -34)]), fill='#f1d9a7', width=4)
    oval(pic, (cx + sign*7, cy + 3), (16 if adult else 11, 13 if adult else 10), RUST)
    if adult:
        cap = [(-18, -9), (-10, -22), (21, -22), (32, -10), (25, 0), (0, 4)]
        shade(pic, anchored(cap), *SHELL, poly=True)
        d.line(anchored([(-8, -13), (8, -16), (21, -13)]), fill='#d2d1a0', width=4)


def carapace(pic, x, y, side, rear, adult):
    w = 56 if side else 82
    h = 47 if adult else 42
    shell = [(-w, -10), (-w + 8, -29), (-.58*w, -h), (.29*w, -h), (.73*w, -34), (w, -12),
             (.91*w, 13), (.67*w, 33), (.21*w, 45), (-.5*w, 41), (-.82*w, 29)]
    shade(pic, translated(shell, x, y), *SHELL, poly=True)
    pen = ImageDraw.Draw(pic)
    if rear:
        plate = [(-.67*w, -10), (-.35*w, -29), (.32*w, -30), (.64*w, -14), (.54*w, 14),
                 (.18*w, 31), (-.30*w, 29), (-.57*w, 15)]
        shade(pic, translated(plate, x, y), *FAR, poly=True)
        for dx in (-1, 1):
            pen.line([(x + dx*w*.46, y - 15), (x + dx*w*.23, y - 7), (x, y + 16)], fill='#a6baa1', width=5, joint='curve')
        if adult:
            oval(pic, (x, y + 12), (27, 18), BRASS)
        return
    ventral = (x + (19 if side else 0), y + 17)
    oval(pic, ventral, (52 if side else 101, 37), IVORY)
    pen.arc((ventral[0] - (19 if side else 32), y + 1, ventral[0] + 27, y + 25), 17, 161, fill='#97785c', width=4)
    if adult:
        helm = [(-44, -24), (-27, -36), (31, -38), (44, -27), (35, -18), (-27, -13)]
        shade(pic, translated(helm, x, y), *IVORY, poly=True)
        medallion = [(-13, -8), (-2, -14), (12, -8), (11, 4), (0, 12), (-12, 4)]
        shade(pic, translated(medallion, ventral[0], y + 17), *BRASS, poly=True)
        pen.arc((ventral[0] - 6, y + 11, ventral[0] + 7, y + 20), 192, 337, fill='#f6e2ad', width=4)


def crab(model, angle, phase, moving):
    pic = art()
    adult = model == 54
    side, rear = angle in ('east', 'west'), angle == 'north'
    travel = WAVE[phase] if moving else WAVE[phase]*.62
    y = 157 + NOD[phase]
    center = 118
    if side:
        pincer(pic, center + 17, y - 59, 1, travel, adult, True)
    else:
        for sign in (-1, 1):
            pincer(pic, center + sign*(59 if adult else 63), y - 46, sign, travel, adult, sign < 0)
    legs(pic, side, phase, moving, adult)
    for sign in (-1, 1):
        if rear or side and sign < 0:
            continue
        x = center + (25 if side else sign*33)
        ey = y - 59 + travel*sign*.21
        outline_line(pic, [(x - sign*9, y - 22), (x, ey)], SHELL[1], SHELL[2], 9)
        oval(pic, (x, ey), (25 if adult else 22, 24 if adult else 21), EYE)
        d = ImageDraw.Draw(pic)
        pupil = x + (3 if side else 0)
        d.ellipse((pupil - 5, ey - 5, pupil + 5, ey + 6), fill='#4a5050')
        d.ellipse((pupil - 4, ey - 4, pupil, ey), fill='#fff2cb')
    carapace(pic, center, y, side, rear, adult)
    if side:
        pincer(pic, center - 24, y - 38, -1, -travel, adult, False)
    return ImageOps.mirror(pic) if angle == 'west' else pic


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    views = {'stand': BGRA['DIRECTIONS'], 'walk': ('south', 'west', 'south', 'east')}
    BGRA['build'](HERE, 'Tide-shell crab stages for Pet25032', ((25032,), 53, 54), crab,
                  REFERENCES, parser.parse_args().check, layout={'stand': 24, 'walk': 24},
                  views=views, has_shadow=True)
