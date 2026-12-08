"""Paint Sun Er Niang's scarlet head wrap and emerald innkeeper costume."""

from pathlib import Path
import runpy

from PIL import ImageOps


DRAW = runpy.run_path(str(Path(__file__).resolve().parent.parent / 'classics-xiao-qiao-native-locomotion-v1/paint.py'))
Cel, STEP = DRAW['Cel'], DRAW['STEP']
PALETTE = {
    'ink': '#302325', 'black': '#392b2c', 'warm': '#785044', 'ember': '#812f31',
    'red': '#c4533e', 'redLight': '#e9794e', 'gold': '#d8974c', 'brocade': '#f5d699',
    'skin': '#efae8b', 'light': '#ffd6a2', 'skinShade': '#b96e53', 'eye': '#4f2d28',
    'green': '#44734f', 'greenDark': '#284b3c', 'greenLight': '#7fa468',
    'boot': '#4e3834', 'sole': '#935b44',
}


def draw_hair(cel, side, rear, sway):
    crown = 33 if side else 43 if rear else 52
    cel.oval((crown - 25, 2, crown + 24, 37), 'black', 'ink', 4)
    cel.oval((crown - 17, 8, crown + 16, 30), 'warm', 'black', 2)
    if rear:
        points = [(7, 37), (25, 22), (51, 15), (75, 21), (91, 41), (97, 67),
                  (88 + sway, 91), (69 + sway, 98), (50, 91), (24 + sway, 97), (9, 80)]
    else:
        points = [(8, 40), (23, 24), (48, 17), (68, 17), (91, 39), (92, 54), (80, 48),
                  (71, 32), (53, 36), (34, 46), (26 + sway, 70), (25 + sway, 98), (8, 80)]
    cel.polygon(points, 'black', 'ink', 3)
    cel.line([(13, 44), (24, 34), (43, 26), (62, 25), (78, 34)], 'warm', 4)
    wrap_edge = [(17, 32), (27, 21), (44, 16), (62, 22)] if side else [(20, 30), (39, 17), (62, 17), (80, 28)]
    cel.line(wrap_edge, 'ember', 6)
    cel.line(wrap_edge[:-1], 'red', 3)
    if rear:
        cel.line([(36, 34), (29, 60), (28 + sway, 85)], 'warm', 4)
        cel.line([(59, 33), (72, 58), (71 + sway, 85)], 'warm', 4)


def wrap(cel, side, rear, sway):
    anchor = 75 if side else 66 if rear else 24
    shape = [(10, 32), (32, 18), (57, 21), (78, 36), (94, 55), (91, 69), (78, 67),
             (anchor + 11, 98), (anchor - 9, 98), (anchor - 12, 78), (58, 61), (30, 58), (10, 68)]
    cel.polygon(shape, 'red', 'ember', 4)
    cel.line([(15, 41), (33, 31), (52, 35), (68, 43)], 'gold', 4)
    tail_x = 35 if side else 68
    cel.polygon([(anchor, 56), (tail_x, 52), (tail_x - 13 + sway, 74), (tail_x - 10 + sway, 93),
                 (tail_x + 3 + sway, 84), (tail_x + 13, 64)], 'redLight', 'ember', 2)
    cel.oval((anchor - 10, 53, anchor + 9, 72), 'redLight', 'ember', 3)
    if not rear:
        cel.oval((anchor - 4, 60, anchor + 4, 68), 'brocade')


def draw_face(cel, side, rear, phase):
    if rear:
        cel.oval((9, 12, 92, 97), 'skinShade')
        cel.oval((24, 26, 82, 91), 'skin')
        return
    profile = [(12, 29), (28, 13), (49, 6), (74, 12), (87, 32), (88, 46), (99, 56),
               (98, 62), (88, 64), (83, 81), (69, 92), (51, 95), (31, 86), (15, 68)]
    front = [(9, 29), (23, 13), (44, 7), (65, 8), (84, 19), (92, 38), (92, 65),
             (82, 82), (65, 94), (42, 96), (23, 85), (12, 71), (7, 51)]
    cel.polygon(profile if side else front, 'skinShade')
    cel.oval((17, 14, 90, 89), 'skin')
    cel.oval((29, 15, 85, 72), 'light')
    for x in ((76,) if side else (33, 68)):
        cel.line([(x - 10, 49), (x - 1, 45), (x + 7, 47)], 'black', 3)
        if phase == 3:
            cel.line([(x - 8, 58), (x, 60), (x + 7, 57)], 'ink', 3)
        else:
            cel.oval((x - 8, 51, x + 9, 69), 'brocade', 'ink', 2)
            cel.oval((x - 2, 53, x + 8, 68), 'eye')
            cel.oval((x + 2, 54, x + 6, 58), 'light')
    x = 84 if side else 51
    cel.line([(x - 6, 79), (x, 81), (x + 7, 76)], 'ember', 3)


def draw_coat(cel, side, rear, sway):
    cel.polygon([(26, 11), (44, 5), (69, 8), (84, 17), (91, 34), (84, 54),
                 (73, 63), (88 + sway, 85), (77 + sway, 97), (16 + sway, 95), (8, 81),
                 (24, 59), (8, 50), (10, 27)], 'green', 'greenDark', 5)
    cel.polygon([(18, 27), (29, 14), (47, 20), (42, 48), (21, 57), (12, 44)], 'greenLight')
    cel.line([(21, 81), (42 + sway, 88), (70 + sway, 87), (82 + sway, 81)], 'gold', 4)
    if rear:
        cel.line([(26, 24), (50, 39), (73, 22)], 'gold', 6)
        cel.polygon([(24, 53), (49, 47), (75, 50), (84, 65), (58, 64), (63 + sway, 81),
                     (48, 70), (36 + sway, 82), (38, 63), (19, 67)], 'red', 'ember', 2)
    else:
        collar = 57 if side else 51
        cel.line([(collar - 16, 15), (collar, 32), (collar + 15, 16)], 'brocade', 7)
        cel.line([(18, 58), (45, 53), (69, 59), (83, 53)], 'red', 8)
        cel.polygon([(48, 53), (65, 53), (64 + sway, 85), (51 + sway, 81)], 'redLight', 'ember', 2)
        cel.oval((12, 26, 25, 44), 'gold', 'greenDark', 2)


def draw_boots(cel, side, sway):
    for base, travel in ((24, -sway), (63, sway)):
        x = base + travel * (1 if side else .5)
        y = max(0, travel) * .9
        cel.polygon([(x - 9, 26 + y), (x + 13, 28 + y), (x + 20, 57 + y), (x + 26, 67 + y),
                     (x + 22, 85 + y), (x - 12, 87 + y), (x - 18, 71 + y), (x - 13, 46 + y)],
                    'boot', 'ink', 5)
        cel.line([(x - 12, 51 + y), (x + 13, 54 + y)], 'gold', 6)
        cel.line([(x - 13, 78 + y), (x + 19, 78 + y)], 'sole', 6)


def draw(part, direction, phase):
    cel = Cel(PALETTE)
    side, rear, sway = direction in ('left', 'right'), direction == 'up', 6 * STEP[phase]
    if part == 'hair':
        draw_hair(cel, side, rear, sway)
    elif part == 'cap':
        wrap(cel, side, rear, sway)
    elif part == 'face':
        draw_face(cel, side, rear, phase)
    elif part == 'cloth':
        draw_coat(cel, side, rear, sway)
    else:
        draw_boots(cel, side, sway)
    return ImageOps.mirror(cel.image) if direction == 'left' else cel.image
