"""Paint Diao Chan's pearl headdress, dark hair and apricot brocade cels."""

from pathlib import Path
import runpy

from PIL import ImageOps


PAINT = runpy.run_path(str(Path(__file__).resolve().parent.parent / 'classics-xiao-qiao-native-locomotion-v1/paint.py'))
Cel, STEP = PAINT['Cel'], PAINT['STEP']
COLORS = {
    'ink': '#382226', 'hair': '#4d3735', 'hairLight': '#815548', 'hairDark': '#2d2124',
    'rose': '#bd5f4d', 'red': '#8c3a35', 'peach': '#ee9c73', 'apricot': '#f3c692',
    'gold': '#cf9154', 'pearl': '#ffe7b7', 'shade': '#bd7860',
    'skin': '#efb195', 'skinLight': '#ffd7a9', 'eye': '#5a322c', 'white': '#fff2d4',
}


def hair(cel, side, back, sway):
    x = 36 if side else 48
    cel.oval((x - 26, 3, x + 24, 35), 'hairDark', 'ink')
    cel.oval((x - 20, 7, x + 16, 29), 'hair', 'hairLight', 2)
    if back:
        outline = [(12, 30), (33, 17), (61, 16), (83, 29), (93, 50), (90, 74),
                   (85 + sway, 94), (65 + sway, 99), (50, 93), (25 + sway, 99), (8, 82), (5, 56)]
    else:
        outline = [(6, 52), (13, 30), (32, 19), (63, 16), (84, 28), (92, 48), (83, 58),
                   (77, 38), (61, 31), (48, 39), (29, 51), (24, 68), (29 + sway, 87),
                   (21 + sway, 98), (6, 88)]
        if not side:
            outline += [(10, 72)]
    cel.polygon(outline, 'hair', 'hairDark', 3)
    cel.line([(14, 48), (25, 34), (42, 28), (59, 25), (78, 33)], 'hairLight', 4)
    if back:
        cel.line([(45, 33), (40, 56), (42 + sway, 84), (31 + sway, 93)], 'hairDark', 5)
        cel.line([(59, 33), (67, 52), (63 + sway, 79), (75 + sway, 90)], 'hairLight', 4)
    else:
        cel.line([(20, 53), (14, 73), (21 + sway, 89)], 'hairLight', 3)


def crown(cel, side, back, sway):
    center = 49 if side else 52
    cel.line([(9, 57), (20, 43), (center, 34), (78, 42), (91, 57)], 'ink', 11)
    cel.line([(10, 54), (20, 41), (center, 32), (78, 39), (91, 54)], 'gold', 6)
    crest = [(center - 24, 33), (center - 19, 17), (center - 8, 22), (center, 8),
             (center + 7, 21), (center + 18, 14), (center + 22, 32), (center + 12, 44), (center - 14, 44)]
    cel.polygon(crest, 'gold', 'ink', 3)
    for x, y in ((center - 14, 26), (center, 19), (center + 13, 26)):
        cel.oval((x - 5, y - 5, x + 5, y + 5), 'pearl', 'red', 1)
    cel.oval((center - 7, 29, center + 7, 41), 'rose' if back else 'pearl', 'red', 2)
    for x, angle in ((13, -1), (87, 1)):
        cel.line([(x, 51), (x + angle * 4, 68), (x + angle * 2 + sway, 88)], 'red', 7)
        cel.line([(x, 52), (x + angle * 5, 68), (x + angle * 2 + sway, 87)], 'peach', 3)
        tip = x + angle * 2 + sway
        cel.oval((tip - 4, 85, tip + 4, 96), 'pearl', 'gold', 2)


def face(cel, side, back, phase):
    if back:
        cel.oval((6, 8, 94, 96), 'shade')
        cel.oval((24, 27, 82, 87), 'skin')
        return
    contour = [(11, 17), (37, 7), (63, 5), (81, 17), (93, 32), (93, 49), (99, 58),
               (92, 63), (88, 78), (72, 93), (54, 96), (30, 90), (14, 75), (6, 52)]
    if not side:
        contour = [(8, 32), (18, 15), (37, 7), (64, 7), (83, 15), (93, 34), (92, 61),
                   (85, 79), (68, 92), (49, 96), (32, 91), (15, 77), (7, 57)]
    cel.polygon(contour, 'shade')
    cel.oval((16, 13, 91, 88), 'skin')
    cel.oval((29, 15, 84, 72), 'skinLight')
    for x in ((76,) if side else (33, 68)):
        cel.line([(x - 9, 49), (x, 46), (x + 8, 49)], 'hair', 2)
        if phase == 3:
            cel.line([(x - 8, 59), (x, 62), (x + 7, 58)], 'ink', 3)
        else:
            cel.oval((x - 8, 53, x + 9, 69), 'white', 'ink', 2)
            cel.oval((x - 1, 54, x + 7, 68), 'eye')
            cel.oval((x + 2, 55, x + 6, 59), 'white')
    x = 84 if side else 52
    cel.line([(x - 7, 78), (x, 80), (x + 5, 77)], 'red', 2)


def garment(cel, side, back, sway):
    hem = 44 + sway
    cel.polygon([(24, 12), (43, 5), (67, 7), (83, 18), (94, 40), (79, 57), (91 + sway, 85),
                 (79 + sway, 96), (hem, 98), (13 + sway, 91), (7, 79), (23, 53), (6, 40)],
                'rose', 'red', 5)
    cel.polygon([(26, 16), (42, 12), (63, 18), (55, 47), (70 + sway, 83), (58 + sway, 94),
                 (23 + sway, 84), (28, 58), (17, 42)], 'apricot', 'gold', 3)
    cel.line([(17, 77), (30 + sway, 83), (56 + sway, 86), (80 + sway, 80)], 'pearl', 4)
    if back:
        cel.polygon([(32, 42), (53, 51), (73, 41), (82, 60), (59, 62), (64 + sway, 79),
                     (49, 67), (37 + sway, 80), (38, 62), (25, 59)], 'peach', 'red', 2)
    else:
        collar = 59 if side else 49
        cel.line([(collar - 18, 15), (collar, 31), (collar + 13, 14)], 'pearl', 6)
        cel.line([(22, 57), (47, 54), (68, 57), (82, 51)], 'red', 6)
        cel.oval((collar - 4, 26, collar + 5, 38), 'gold', 'red', 1)


def boots(cel, side, sway):
    for x, motion in ((26, -sway), (62, sway)):
        x += motion if side else motion * .6
        y = max(0, motion) * .8
        cel.polygon([(x - 9, 30 + y), (x + 14, 28 + y), (x + 24, 52 + y), (x + 27, 68 + y),
                     (x + 17, 85 + y), (x - 12, 86 + y), (x - 19, 73 + y), (x - 16, 53 + y)],
                    'apricot', 'red', 5)
        cel.line([(x - 10, 63 + y), (x + 7, 60 + y), (x + 18, 67 + y)], 'gold', 6)


def draw(part, direction, phase):
    cel = Cel(COLORS)
    side, back, sway = direction in ('left', 'right'), direction == 'up', 6 * STEP[phase]
    if part == 'cap':
        crown(cel, side, back, sway)
    elif part == 'hair':
        hair(cel, side, back, sway)
    elif part == 'face':
        face(cel, side, back, phase)
    elif part == 'cloth':
        garment(cel, side, back, sway)
    else:
        boots(cel, side, sway)
    return ImageOps.mirror(cel.image) if direction == 'left' else cel.image
