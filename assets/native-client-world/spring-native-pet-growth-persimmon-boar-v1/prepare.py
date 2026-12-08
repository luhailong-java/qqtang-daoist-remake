"""Paint the Persimmon Boar's short-ear and long-horn growth stages for Pet25910."""

import argparse
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
BGRA = runpy.run_path(str(HERE.parent/'spring-native-pet-growth-plume-penguin-v1/bgra.py'))
BASE = BGRA['BASE']
art, shade, translated, outline_line, oval = (
    BASE[name] for name in ('art', 'shade', 'translated', 'outline_line', 'oval')
)
REFERENCES = {
    'cheeksShortFeetAndPigSnout': 'assets/items/petcards/icons/28035-peach-jade-pig-affinity-card.png',
    'amberPetalsAndWarmOrangeShading': 'assets/items/hats/cloud-roaming-a/35-golden-blossom-wreath.png',
}
PELT = ('#b96e59', '#eeb680', '#865846')
FAR = ('#98634e', '#cc976d', '#805b4b')
CREAM = ('#d7ad84', '#fff1c7', '#b5866a')
RED = ('#9e535c', '#e59077', '#874d57')
INNER = ('#c28179', '#f4b395', '#a87979')
LEAF = ('#5d8875', '#b2c591', '#56736b')
GOLD = ('#ac7f4d', '#efd18e', '#8d6952')
PACE = (0, 12, 21, -3, -18, -9)
BOB = (0, -3, -5, 0, 3, 4)


def windows(cel, _has_shadow):
    body = BASE['primary_bbox'](cel)
    ink = Image.new('L', cel.size)
    ink.putdata([255 if r == g == b == 0 and a in (51,77) else 0 for r,g,b,a in cel.get_flattened_data()])
    ground = ink.getbbox()
    if not body or not ground or body[1] >= ground[1]:
        raise ValueError('Cannot identify the fixed boar ground shadow')
    return body, ground


def trot(pic, x, y, side, pace, far, grown):
    for sign in (-1, 1):
        s = pace*sign*(1 if far else -1)
        root = (x + sign*(34 if side else 28), y)
        toe = (root[0] + s*(.89 if side else .34), (213 if far else 232) - max(0,s)*.51)
        mat = FAR if far else PELT
        outline_line(pic, [root, (root[0] - s*.12, toe[1] - 15), toe], mat[1], mat[2], 16 if grown else 19)
        oval(pic, (toe[0] + (3 if side else 0), toe[1]), (28 if grown else 25, 17), CREAM)
        ImageDraw.Draw(pic).line((toe[0] - 2, toe[1] - 2, toe[0] - 1, toe[1] + 5), fill='#a67863', width=3)


def horn(pic, x, y, sign, adult, phase):
    sway = PACE[phase]*.22*sign
    if adult:
        arm = [(0, 0), (20, -11), (38, -24), (49, -48 + sway), (42, -63 + sway),
               (29, -62 + sway), (23, -52), (36, -43)]
        nodes = [(x + sign*a, y + b) for a,b in arm]
        outline_line(pic, nodes, '#d89270', '#8c5760', 17)
        for dx,dy in ((20,-11),(36,-23),(48,-45)):
            oval(pic, (x + sign*dx, y + dy + sway*.37), (19, 18), RED)
        oval(pic, (x + sign*38, y - 60 + sway), (22, 21), GOLD)
    else:
        petals = [(-12, 3), (-6, -14), (5, -28 + sway), (19, -21), (20, -5), (8, 9)]
        shade(pic, [(x + sign*dx, y + dy) for dx,dy in petals], *RED, poly=True)


def face(pic, x, y, side, rear, adult, phase, moving):
    for sign in (-1, 1):
        ex = x + sign*(27 if side else 42)
        oval(pic, (ex, y - 21), (27, 33), INNER if not rear else RED)
        horn(pic, ex, y - 28, sign, adult, phase)
    oval(pic, (x, y + 9), (107 if side else 129, 99 if adult else 97), PELT)
    d = ImageDraw.Draw(pic)
    if rear:
        motif = [(-14, -7), (-8, -21), (3, -22), (17, -16), (20, -2), (7, 11), (-7, 8)]
        shade(pic, translated(motif, x, y), *(LEAF if adult else RED), poly=True)
        d.arc((x - 32, y - 23, x + 28, y + 26), 109, 238, fill=PELT[1], width=4)
        return
    fx = x + (29 if side else 0)
    oval(pic, (fx, y + 22), (68 if side else 95, 51), CREAM)
    for ex in ([fx + 4] if side else [fx - 26, fx + 27]):
        if phase == 4 and not moving:
            d.arc((ex - 10, y - 7, ex + 10, y + 13), 206, 339, fill='#68474e', width=4)
        else:
            d.ellipse((ex - 10, y - 7, ex + 10, y + 15), fill='#674851')
            d.ellipse((ex - 6, y - 5, ex, y + 1), fill='#fff4d5')
        d.ellipse((ex - 11, y + 13, ex + 9, y + 20), fill='#e7a08d')
    mx = fx + (16 if side else 0)
    oval(pic, (mx, y + 25), (47 if side else 53, 24), INNER)
    for dx in ((12,) if side else (-10,10)):
        d.ellipse((mx + dx - 4, y + 21, mx + dx + 4, y + 29), fill='#a26371')
    if adult:
        ivory = [(-6, 8), (-10, -3), (-6, -11), (1, -8), (6, 3), (5, 9)]
        shade(pic, translated(ivory, mx - (18 if side else 25), y + 32), *CREAM, poly=True)
        if not side:
            shade(pic, translated(ivory, mx + 25, y + 32), *CREAM, poly=True)


def pig(model, angle, phase, moving):
    pic = art()
    side, rear = angle in ('east', 'west'), angle == 'north'
    adult = model == 120
    x = 111 if side else 119
    y = 157 + BOB[phase]*(1 if moving else .56)
    pace = PACE[phase] if moving else BOB[phase]
    if side or rear:
        tx = x - 63 if side else x + 15
        tip = (tx - pace*.30, y - 23 if side else y + 42)
        root = (x - 35 if side else x, y + 16)
        outline_line(pic, [root,(tx + 3,tip[1]+9),tip], '#d59b6f', '#986863', 13)
        oval(pic, tip, (22 if adult else 18, 20 if adult else 17), RED)
    trot(pic, x, y + 13, side, pace, True, adult)
    oval(pic, (x, y + 19), (130 if side else 101, 92 if adult else 80), PELT)
    if adult:
        saddle = [(-48, -13), (-36, -29), (-9, -24), (19, -27), (33, -18), (29, 4),
                 (13, 21), (-15, 21), (-39, 13)]
        shade(pic, translated(saddle, x - (17 if side else 0), y + 10), *LEAF, poly=True)
        oval(pic, (x - (25 if side else 2), y + 24), (20, 17), GOLD)
    trot(pic, x + (7 if side else 0), y + 28, side, pace, False, adult)
    hx, hy = (154 if side else 119), y - (34 if adult else 27)
    face(pic, hx, hy, side, rear, adult, phase, moving)
    return ImageOps.mirror(pic) if angle == 'west' else pic


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    BGRA['bank'].__globals__['windows'] = windows
    directions = BGRA['DIRECTIONS']
    BGRA['build'](HERE, 'Persimmon Boar stages for Pet25910', ((25910,), 119, 120), pig, REFERENCES,
                  parser.parse_args().check, layout={'stand': 24, 'walk': 24},
                  views={'stand': directions, 'walk': directions}, has_shadow=True)
