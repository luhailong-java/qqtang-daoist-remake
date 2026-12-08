"""Paint Princess Iron Fan's braided crown, red silk and jade leaf fan."""

from pathlib import Path
import runpy

from PIL import ImageOps


BRUSH = runpy.run_path(str(Path(__file__).resolve().parent.parent / 'classics-xiao-qiao-native-locomotion-v1/paint.py'))
Cel, STEP = BRUSH['Cel'], BRUSH['STEP']
COLORS = {
    'ink': '#321e26', 'hair': '#4a3331', 'hairLight': '#895e4b', 'crown': '#d78b45',
    'gold': '#fff0b7', 'scarlet': '#b54b3d', 'red': '#7b2c34', 'pink': '#f29d78',
    'jade': '#4f8762', 'jadeLight': '#abbe77', 'jadeDark': '#31594d', 'cream': '#f4d995',
    'skin': '#eeb293', 'light skin': '#ffdbb2', 'skin shadow': '#ba735a', 'shoe': '#634b37',
}


def braid(cel, x, y):
    cel.oval((x-16, y-14, x+16, y+15), 'hair', 'ink', 4)
    cel.oval((x-11, y-10, x+10, y+11), 'hairLight', 'hair', 2)
    cel.line([(x-9, y+1),(x-2, y-6),(x+8, y-5)], 'hair', 3)


def hair(cel, side, rear, sway):
    for x, y in ((22, 29), (70, 25)) if side else ((18, 29), (82, 29)):
        braid(cel, x, y)
    if rear:
        perimeter = [(9, 32), (25, 18), (50, 13), (77, 22), (90, 40), (94, 73),
                     (79+sway, 94), (57+sway, 97), (46, 89), (19+sway, 98), (6, 78)]
    else:
        perimeter = [(9, 37), (27, 19), (50, 14), (73, 15), (89, 33), (92, 50),
                     (79, 44), (70, 34), (51, 35), (32, 49), (28+sway, 74), (23+sway, 97), (8, 80)]
    cel.polygon(perimeter, 'hair', 'ink', 4)
    cel.line([(14, 44), (30, 28), (47, 24), (63, 23), (78, 31)], 'hairLight', 4)
    if rear:
        cel.line([(36, 39), (29, 64), (25+sway, 84)], 'hairLight', 3)
        cel.line([(64, 38), (71, 56), (72+sway, 84)], 'hairLight', 3)
    apex = 62 if side else 50
    cel.polygon([(apex-24, 30), (apex-17, 18), (apex-7, 24), (apex, 10), (apex+8, 22),
                 (apex+17, 17), (apex+21, 27), (apex+6, 35), (apex-9, 35)], 'crown', 'ink', 2)
    cel.oval((apex-6, 17, apex+6, 30), 'jadeLight' if rear else 'gold', 'crown', 2)
    for x, angle in ((12, -1), (82, 1)):
        cel.line([(x, 44), (x + angle*4, 53), (x + sway, 72)], 'red', 6)
        cel.oval((x+sway-4, 67, x+sway+5, 77), 'pink', 'red', 1)


def face(cel, side, rear, phase):
    if rear:
        cel.oval((9, 13, 91, 96), 'skin shadow')
        cel.oval((22, 24, 83, 93), 'skin')
        return
    nose = 91 if side else 51
    cel.oval((7, 8, 94, 96), 'skin shadow')
    cel.oval((14, 14, 91, 88), 'skin')
    cel.oval((23, 16, 83, 72), 'light skin')
    if side:
        cel.polygon([(83, 43), (99, 56), (96, 62), (83, 66)], 'skin')
    for x in ((76,) if side else (33, 68)):
        cel.line([(x-10, 49), (x-1, 45), (x+7, 48)], 'hair', 3)
        if phase == 3:
            cel.line([(x-8, 60), (x, 62), (x+8, 57)], 'ink', 3)
        else:
            cel.oval((x-8, 52, x+9, 72), 'gold', 'ink', 2)
            cel.oval((x-1, 53, x+8, 70), 'hair')
            cel.oval((x+3, 54, x+7, 59), 'gold')
    cel.line([(nose-8, 82), (nose-1, 84), (nose+6, 79)], 'scarlet', 3)


def coat(cel, side, rear, sway):
    cel.polygon([(23, 14), (43, 4), (65, 6), (83, 18), (95, 39), (77, 57), (86+sway, 82),
                 (79+sway, 97), (25+sway, 96), (9, 83), (22, 59), (7, 44)],
                'jade', 'jadeDark', 5)
    cel.polygon([(41, 13), (66, 17), (65, 43), (52, 56), (68+sway, 85),
                 (47+sway, 93), (27+sway, 82), (34, 46)], 'cream', 'crown', 3)
    cel.line([(19, 59), (45, 55), (69, 60), (82, 54)], 'scarlet', 7)
    if rear:
        cel.line([(34, 19), (50, 32), (64, 20)], 'gold', 5)
        cel.line([(28, 66), (50, 74), (75, 66)], 'jadeLight', 4)
    else:
        x = 22 if side else 24
        cel.polygon([(x-18, 10), (x+5, 6), (x+24, 18), (x+23, 41),
                     (x+4, 59), (x-13, 46), (x-20, 28)], 'jadeDark', 'crown', 4)
        cel.polygon([(x-11, 15), (x+3, 12), (x+18, 21), (x+17, 39),
                     (x+5, 51), (x-7, 42), (x-15, 28)], 'jade')
        cel.line([(x+4, 53), (x+3, 35), (x+7, 14)], 'gold', 4)
        cel.line([(x+4, 43), (x-10, 27)], 'jadeLight', 3)
        cel.line([(x+4, 53), (x-4, 70)], 'crown', 5)
        cel.polygon([(52, 57), (64, 58), (62+sway, 84), (54+sway, 78)], 'scarlet', 'red', 2)


def boots(cel, side, sway):
    for x, travel in ((24, -sway), (62, sway)):
        x += travel*(.9 if side else .46)
        y = max(0, travel)*.8
        cel.polygon([(x-9, 21+y), (x+14, 21+y), (x+22, 56+y), (x+26, 70+y),
                     (x+17, 86+y), (x-11, 85+y), (x-17, 72+y), (x-14, 46+y)], 'shoe', 'ink', 5)
        cel.line([(x-11, 51+y), (x+13, 50+y)], 'crown', 6)
        cel.line([(x-12, 75+y), (x+20, 75+y)], 'jadeLight', 4)


def draw(part, direction, phase):
    cel = Cel(COLORS)
    side, rear, sway = direction in ('left', 'right'), direction == 'up', 6 * STEP[phase]
    if part == 'hair':
        hair(cel, side, rear, sway)
    elif part == 'face':
        face(cel, side, rear, phase)
    elif part == 'cloth':
        coat(cel, side, rear, sway)
    else:
        boots(cel, side, sway)
    return ImageOps.mirror(cel.image) if direction == 'left' else cel.image
