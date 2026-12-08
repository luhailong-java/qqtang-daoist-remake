"""Draw four-angle tiger body weight, stripes and locally designed regalia."""

from pathlib import Path
import runpy

from PIL import ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
ASSEMBLY = runpy.run_path(str(HERE / 'spliced.py'))
BASE = ASSEMBLY['BASE']
art, shade, translated, outline_line, oval = (
    BASE[name] for name in ('art', 'shade', 'translated', 'outline_line', 'oval')
)
PACE = (0, 15, 23, -2, -20, -12)
BOB = (0, -3, -5, 0, 3, 4)
WHITE = ('#9aaabe', '#f4edda', '#6c8097')
WHITE_DARK = ('#768ca6', '#c0c8c8', '#667b94')
WHITE_STRIPE = ('#52617e', '#8595aa', '#4b607e')
GOLD = ('#b5754c', '#f4ba78', '#81564a')
GOLD_DARK = ('#95624f', '#d9a071', '#80594d')
GOLD_STRIPE = ('#7b4d47', '#a57360', '#6d4b45')
IVORY = ('#cabaa7', '#fff1d0', '#9c9396')
EAR = ('#b97f8b', '#f1b3aa', '#a07583')
JADE = ('#547e76', '#b6caa4', '#446e6e')
COPPER = ('#a3694f', '#e6b981', '#895e55')
DEEP_RED = ('#965264', '#d6876f', '#854e61')
BLUE_IRIS = ('#558e93', '#acdbc4', '#476f7e')
AMBER_IRIS = ('#a77846', '#edbc82', '#8a6652')


def paws(pic, x, y, side, near, grown, stride, pelt):
    for sign in (-1, 1):
        tx = x + sign*(46 if side else 28)
        lift = stride*sign*(-1 if near else 1)
        ground = 234 if near else 219
        toe = (tx + lift*(.94 if side else .24), ground - max(0, lift)*.43)
        knee = ((tx + toe[0])/2 - (7 if side and sign < 0 else 0), toe[1] - (24 if grown else 17))
        outline_line(pic, [(tx, y), knee, toe], pelt[1], pelt[2], 21 if grown else 18)
        oval(pic, (toe[0] + (3 if side else 0), toe[1]), (32 if grown else 26, 18), IVORY if near else pelt)
        d = ImageDraw.Draw(pic)
        for dx in (-5, 3):
            d.line((toe[0] + dx, toe[1], toe[0] + dx + 1, toe[1] + 6), fill=pelt[2], width=3)


def rings(pic, x, y, side, rear, white, grown, phase):
    if not side and not rear:
        return
    n = PACE[phase]*.43
    if side:
        points = [(x - 53, y + 12), (x - 72, y + 2), (x - 87 - n, y - 22),
                  (x - (97 if white else 91) - n, y - (49 if white else 18)),
                  (x - (82 if white else 94) - n, y - (73 if white and grown else 53 if white else 39))]
    else:
        points = [(x + 3, y + 17), (x + 31, y + 14), (x + 48 + n, y - 4),
                  (x + 49 + n, y - 31), (x + 40, y - (64 if grown and white else 53))]
    fur, stripe = (WHITE, WHITE_STRIPE) if white else (GOLD, GOLD_STRIPE)
    outline_line(pic, points, fur[1], fur[2], 16 if grown else 12)
    for i, node in enumerate(points[1:]):
        if i % 2 == 0:
            oval(pic, node, (19 if grown else 15, 19 if grown else 15), stripe)
    oval(pic, points[-1], (23 if grown else 16, 21 if grown else 17), stripe)


def shell(pic, x, y, side, rear, grown, white):
    fur, stripe = (WHITE, WHITE_STRIPE) if white else (GOLD, GOLD_STRIPE)
    oval(pic, (x, y), (143 if side and grown else 126 if side else 95, 82 if grown else 71), fur)
    if not rear:
        oval(pic, (x + (27 if side else 0), y + 17), (78 if side else 49, 63), IVORY)
    for i, off in enumerate((-40, -17, 8, 31)):
        if not side:
            off *= .63
        pattern = [(-9, -13), (-4, -28), (4, -34), (10, -22), (8, -5), (-2, 13 - i*2)]
        if rear:
            pattern = [(a + .27*b, b + 14) for a,b in pattern]
        shade(pic, translated(pattern, x + off, y + 2), *stripe, poly=True)


def helm(pic, x, y, side, rear, white, stride):
    if white:
        panels = [(-48, -13), (-37, -35), (-17, -43), (16, -39), (37, -25), (51, -15),
                  (43, 4), (25, 15), (-22, 14), (-43, 2)]
        shade(pic, translated(panels, x, y), *JADE, poly=True)
        d = ImageDraw.Draw(pic)
        for shift in (-21, 10):
            d.line([(x + shift - 8, y - 30), (x + shift + 10, y - 20), (x + shift + 14, y + 2)],
                   fill='#e1d7a2', width=4, joint='curve')
        fletch = [(-12, -4), (-24, -16), (-19, -35), (-11, -56), (0, -50),
                  (9, -32), (23, -28), (22, -14), (11, -5)]
        shade(pic, translated(fletch, x - (14 if side else 0), y - 16), *WHITE_DARK, poly=True)
    else:
        cuff = [(-38, -14), (-22, -28), (17, -29), (41, -19), (34, 7), (14, 24), (-25, 18)]
        shade(pic, translated(cuff, x, y), *COPPER, poly=True)
        center = x - (15 if side else 0)
        medallion = [(-13, -9), (0, -17), (15, -9), (12, 8), (0, 15), (-15, 7)]
        shade(pic, translated(medallion, center, y), *JADE, poly=True)
        width = 29 if rear else 19
        ribbon = [(-width, 0), (-13, -10), (9, -12), (width, -4), (18 + stride*.29, 15),
                  (7 + stride*.28, 31), (-4, 20), (-16 + stride*.17, 31), (-23, 12)]
        shade(pic, translated(ribbon, center, y + 12), *DEEP_RED, poly=True)


def head(pic, x, y, side, rear, grown, white, phase, moving):
    fur, stripe = (WHITE, WHITE_STRIPE) if white else (GOLD, GOLD_STRIPE)
    for sign in (-1, 1):
        ex = x + sign*(33 if side else 46)
        tip = y - (36 if grown else 31) + BOB[phase]*.51*sign
        oval(pic, (ex, tip), (40, 44 if grown else 40), stripe)
        if not rear:
            oval(pic, (ex, tip + 2), (25, 29), EAR)
    oval(pic, (x, y), (113 if side else 128, 91 if grown else 94), fur)
    pen = ImageDraw.Draw(pic)
    for sign in (-1, 1):
        ex = x + sign*(32 if side else 45)
        for i in (0, 1):
            stripes = [(0, -9), (10, -5), (20, 2), (18, 9), (8, 9), (1, 3)]
            shade(pic, [(ex - sign*a, y + 12*i + b) for a,b in stripes], *stripe, poly=True)
    crown = [(-19, -6), (-12, -16), (0, -12), (12, -17), (20, -7), (7, -3), (0, 10), (-5, 0)]
    shade(pic, translated(crown, x + (17 if side else 0), y - 22), *stripe, poly=True)
    if rear:
        pen.arc((x - 24, y - 20, x + 24, y + 13), 31, 149, fill=fur[1], width=4)
        return
    fx = x + (27 if side else 0)
    oval(pic, (fx, y + 20), (70 if side else 95, 52), IVORY)
    for ex in ([fx + 3] if side else [fx - 25, fx + 25]):
        if phase == 4 and not moving:
            pen.arc((ex - 10, y - 10, ex + 10, y + 10), 205, 344, fill='#4c5369', width=5)
        else:
            oval(pic, (ex, y - 1), (22 if grown else 21, 25 if grown else 23), BLUE_IRIS if white else AMBER_IRIS)
            pen.ellipse((ex - 5, y - 7, ex + 5, y + 10), fill='#4b5366')
            pen.ellipse((ex - 5, y - 6, ex, y - 1), fill='#fff1d7')
    nx = fx + (17 if side else 0)
    pen.polygon([(nx - 10, y + 12), (nx + 10, y + 12), (nx + 1, y + 22)], fill='#9a6876')
    pen.arc((nx - 15, y + 15, nx + 15, y + 35), 16, 165, fill='#786788', width=4)


def tiger(model, angle, phase, moving, *, white):
    pic = art()
    base = 67 if white else 69
    grown = model == base + 1
    side, rear = angle in ('east', 'west'), angle == 'north'
    pace = PACE[phase] if moving else BOB[phase]
    x = 111 if side else 119
    y = 167 + (BOB[phase] if moving else phase - 2)
    rings(pic, x + (9 if side else 0), y, side, rear, white, grown, phase)
    paws(pic, x, y + 6, side, False, grown, pace, WHITE_DARK if white else GOLD_DARK)
    shell(pic, x, y, side, rear, grown, white)
    paws(pic, x + (4 if side else 0), y + 20, side, True, grown, pace, WHITE if white else GOLD)
    if grown:
        helm(pic, x - (17 if side else 0), y - 6, side, rear, white, pace)
    hx = 155 if side else 120
    hy = y - (37 if grown else 26)
    head(pic, hx, hy, side, rear, grown, white, phase, moving)
    if grown and white and not rear:
        diamond = [(-9, -4), (3, -14), (13, -7), (11, 7), (0, 11), (-7, 5)]
        shade(pic, translated(diamond, hx + (15 if side else 0), hy - 18), *JADE, poly=True)
    elif grown and not white and not rear:
        oval(pic, (hx + (18 if side else 0), hy + 41), (24, 16), COPPER)
    return ImageOps.mirror(pic) if angle == 'west' else pic
