"""Paint the Jade Shoot hare's crouch, takeoff and landing for Pet25046."""

import argparse
from pathlib import Path
import runpy

from PIL import ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
MOTION = runpy.run_path(str(HERE / 'ink_ground.py'))
BASE = MOTION['BASE']
art, shade, translated, outline_line, oval = (
    BASE[name] for name in ('art', 'shade', 'translated', 'outline_line', 'oval')
)
REFERENCES = {
    'fourViewHareEarsAndBentHindFeet': 'assets/creatures/spring-native-adventure-pair-role141-v1/30101-half1.png',
    'jadeBambooLeafAndCreamPaper': 'assets/creatures/spring-native-paper-bamboo-role127-v1/30080-idle.png',
}
FUR = ('#b7a79f', '#f7edd4', '#8e858a')
CHEEK = ('#c6b0a6', '#fff2d8', '#afa099')
FAR = ('#9b8d91', '#d5c9b8', '#8a7f8a')
PINK = ('#b77f8c', '#f4baac', '#a17686')
JADE = ('#528b72', '#b1ca98', '#517768')
GOLD = ('#b5864d', '#eacd91', '#a47d55')
FACE = ('#684752', '#aa7368', '#614854')
PACE = (0, 12, 21, 8, -14, -8)
BOB = (2, -3, -10, -6, 2, 4)


def ear(pic, x, y, sign, folded, grown, phase, inside):
    motion = PACE[phase]*.44
    reach = 58 if grown else 42
    if folded:
        shape = [(-13, 6), (-15, -12), (-39 - motion, -28), (-40 - motion, -43),
                 (-30, -48), (-9, -39), (13, -15), (10, 5)]
        inner = [(-7, -3), (-15, -20), (-33 - motion, -32), (-29, -38), (-12, -31), (4, -11)]
    else:
        shape = [(-11, 7), (-15, -13), (-13 + motion*.3, -reach + 13),
                 (-1 + motion*.62, -reach), (12 + motion*.33, -reach + 4), (20, -26), (13, 4)]
        inner = [(-7, -4), (-8, -18), (-1 + motion*.55, -reach + 9), (9 + motion*.4, -reach + 15),
                 (12, -29), (7, -10)]

    def view(points):
        return [(x + sign*dx, y + dy) for dx, dy in points]

    shade(pic, view(shape), *FUR, poly=True)
    if inside:
        shade(pic, view(inner), *PINK, poly=True)


def face(pic, x, y, side, rear, grown, folded, phase, moving):
    far_y = y - 30
    ear(pic, x + (16 if side else -22), far_y - 3, -1 if not side else 1, folded, grown, phase, not rear)
    ear(pic, x - (9 if side else -25), far_y + 3, 1, folded, grown, phase, not rear)
    oval(pic, (x, y + 2), (96 if side else 113, 85 if grown else 83), FUR)
    if rear:
        d = ImageDraw.Draw(pic)
        d.arc((x - 29, y - 16, x + 25, y + 19), 20, 156, fill='#d8c9bc', width=5)
        return
    fx = x + (19 if side else 0)
    oval(pic, (fx, y + 16), (68 if side else 89, 56), CHEEK)
    d = ImageDraw.Draw(pic)
    for ex in ([fx + 10] if side else [fx - 26, fx + 25]):
        if phase in (4, 5) and not moving:
            d.arc((ex - 9, y - 7, ex + 9, y + 11), 28, 151, fill=FACE[0], width=4)
        else:
            oval(pic, (ex, y + 1), (21 if grown else 19, 24 if grown else 22), FACE)
            d.ellipse((ex - 6, y - 7, ex, y - 2), fill='#fff3d8')
        d.ellipse((ex - 11, y + 12, ex + 7, y + 19), fill='#edb1a3')
    mx = fx + (17 if side else 0)
    d.polygon([(mx - 7, y + 10), (mx + 7, y + 10), (mx, y + 17)], fill='#a56b7f')
    d.arc((mx - 13, y + 12, mx + 12, y + 28), 12, 167, fill='#a97981', width=4)


def bamboo(pic, x, y, adult, rear, side, phase):
    pace = PACE[phase]
    blade = [(-9, 4), (-15, -13), (-11, -25), (2, -39), (10, -37),
             (13, -20), (11, -8), (4, 7)]
    shade(pic, [(x + a + (pace*b*.012), y + b) for a, b in blade], *JADE, poly=True)
    if adult:
        leaf = [(-24, 4), (-17, -11), (1, -18), (17, -20), (29, -16), (23, -4), (9, 8), (-9, 13)]
        shade(pic, translated(leaf, x - (11 if side else 0), y + 1), *JADE, poly=True)
        d = ImageDraw.Draw(pic)
        d.line([(x - 18, y + 9), (x + 1, y - 3), (x + 16, y - 9)], fill='#d3d8a6', width=4)
    if not rear:
        oval(pic, (x + 1, y + 10), (20 if adult else 13, 16 if adult else 11), GOLD)


def hare(model, angle, phase, moving):
    pic = art()
    side, rear = angle in ('east', 'west'), angle == 'north'
    grown = model == 74
    folded = side and not moving and phase in (0, 1, 4, 5)
    leap = PACE[phase] if moving else phase - 2
    y = (151 if grown else 157) + BOB[phase]*(1 if moving else .44)
    x = 108 if side else 120
    if side or rear:
        oval(pic, (x - 54 - leap*.25 if side else x, y + (6 if side else 31)),
             (44 if grown else 35, 40 if grown else 33), CHEEK)
    for far in (-1, 1):
        fx = x + far*(44 if side else 22)
        knee = (fx - 8 if side else fx, y + 24)
        toe = (fx + leap*far*.71, y + 47 - max(0, leap*far)*.39)
        outline_line(pic, [knee, toe], FAR[1], FAR[2], 17)
        oval(pic, toe, (36, 25), FAR)
    oval(pic, (x, y + 15), (127 if side else 99, 76 if grown else 66), FUR)
    for sign in (-1, 1):
        fx = x + sign*(49 if side else 26)
        toe = (fx - leap*sign*.63, y + 51 - max(0, -leap*sign)*.43)
        oval(pic, toe, (35 if grown else 34, 26), CHEEK)
        ImageDraw.Draw(pic).line((toe[0] - 6, toe[1] + 2, toe[0] - 5, toe[1] + 8), fill='#b89f9f', width=3)
    hx = 153 if side else 120
    hy = y - (18 if folded else 31 if grown else 24)
    face(pic, hx, hy, side, rear, grown, folded, phase, moving)
    dx = 40 if side else 17 if rear else 3
    bamboo(pic, hx - dx, y + (7 if side else 19), grown, rear, side, phase)
    return ImageOps.mirror(pic) if angle == 'west' else pic


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    MOTION['build'](HERE, 'Jade Shoot hare stages for Pet25046', ((25046,), 73, 74), hare,
                    REFERENCES, parser.parse_args().check, ground_rgb=(0, 0, 0))
