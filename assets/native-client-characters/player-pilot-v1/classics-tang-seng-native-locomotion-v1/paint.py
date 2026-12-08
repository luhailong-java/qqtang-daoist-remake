"""Draw the project Tang Seng's directional costume, expression and walking cels."""

from pathlib import Path
import runpy


Cel = runpy.run_path(str(Path(__file__).resolve().parent.parent /
                          'classics-xiao-qiao-native-locomotion-v1/paint.py'))['Cel']

SWATCHES = {
    'ivory': (654, 843), 'ivoryShade': (854, 764), 'skin': (850, 625),
    'skinMid': (895, 858), 'skinShade': (765, 721), 'scarlet': (937, 1158),
    'vermillion': (905, 1036), 'gold': (922, 1146), 'goldGlint': (678, 1311),
    'jadeDeep': (785, 945), 'white': (737, 173),
}
COLORS = {
    'ink': '#493026', 'cropped': '#645043', 'hairGlint': '#917361', 'ruddy': '#cb7d61',
    'goldShade': '#ab6834', 'scarletShade': '#813923', 'silkShade': '#eee0c8',
    'jade': '#669779', 'jadeGlint': '#a3c8a0', 'shoe': '#47352a', 'sole': '#6a412e',
    'eye': '#694336', 'line': '#61392d', 'page': '#f6d7a9',
}
DIRECTIONS = ('right', 'up', 'left', 'down')
SWAY = (0, -3, -5, 0, 3, 5)
HIP = (0, -5, -3, 0, 5, 3)


def palette(master):
    colors = COLORS.copy()
    for material, location in SWATCHES.items():
        red, green, blue, opacity = master.getpixel(location)
        if opacity < 224:
            raise ValueError(f'Master paint for {material} has changed')
        colors[material] = (red, green, blue)
    return colors


def crown(cel, direction, phase):
    center = (55, 49, 44, 50)[DIRECTIONS.index(direction)]
    glint = (phase % 3) - 1
    cel.oval((center-12, 4, center+12, 32), 'gold', 'goldShade', 2)
    cel.oval((center-4, 7+glint, center+3, 13+glint), 'goldGlint')
    if direction == 'up':
        cel.polygon([(13, 67), (15, 41), (29, 20), (49, 13), (71, 21), (87, 44), (90, 66),
                     (79, 83), (19, 83)], 'vermillion', 'goldShade', 3)
        cel.polygon([(23, 60), (29, 33), (49, 17), (68, 31), (78, 61), (49, 71)],
                    'scarlet', 'gold', 3)
        cel.line([(31, 35), (47+glint, 23), (64, 33)], 'goldGlint', 2)
        cel.line([(17, 62), (40, 69), (62, 69), (85, 62)], 'gold', 5)
        cel.polygon([(16, 72), (34, 77), (65, 78), (85, 73), (83, 94), (72, 97),
                     (27, 98), (20, 91)], 'cropped', 'ink', 2)
        cel.line([(29, 85), (43, 90), (60, 91), (72, 86)], 'hairGlint', 2)
        return
    panels = {
        'right': [(6, 59), (13, 42), (29, 37), (32, 23), (54, 18), (70, 28), (79, 23),
                  (93, 33), (96, 52), (87, 61), (62, 55), (35, 63), (17, 76)],
        'left': [(5, 54), (8, 34), (21, 25), (30, 31), (47, 19), (64, 26), (68, 37),
                 (86, 39), (95, 56), (92, 68), (78, 75), (65, 66), (31, 56)],
        'down': [(5, 53), (12, 35), (27, 37), (33, 24), (50, 15), (67, 23), (73, 36),
                 (87, 34), (94, 50), (91, 63), (70, 59), (50, 57), (29, 60), (10, 64)],
    }[direction]
    brim = {
        'right': [(11, 63), (31, 54), (56, 47), (77, 46), (91, 51)],
        'left': [(8, 52), (26, 47), (49, 48), (73, 55), (90, 65)],
        'down': [(9, 54), (31, 47), (50, 45), (70, 46), (91, 54)],
    }[direction]
    if direction == 'right':
        cel.polygon([(11, 65), (38, 55), (45, 58), (38, 68), (30, 74), (26, 88), (17, 94),
                     (13, 82)], 'cropped', 'ink', 2)
    elif direction == 'left':
        cel.polygon([(89, 64), (70, 55), (60, 57), (65, 69), (72, 74), (77, 89), (87, 94),
                     (91, 82)], 'cropped', 'ink', 2)
    else:
        cel.polygon([(7, 55), (19, 49), (24, 60), (17, 67), (14, 80), (8, 76)], 'cropped', 'ink', 2)
        cel.polygon([(92, 54), (82, 50), (76, 60), (83, 68), (85, 81), (91, 76)], 'cropped', 'ink', 2)
    cel.polygon(panels, 'ivory', 'goldShade', 4)
    cel.line(panels[:10], 'goldGlint', 2)
    for x in ((29, 63, 83) if direction == 'right' else (16, 35, 70) if direction == 'left' else (23, 50, 77)):
        cy = 39 if x in (50, 63, 35) else 45
        cel.oval((x-5, cy-5, x+5, cy+5), 'scarlet')
        cel.oval((x+1, cy-1, x+8, cy+6), 'vermillion')
        cel.line([(x-3, cy-2), (x, cy-3-glint), (x+3, cy)], 'goldGlint', 1)
    cel.line(brim, 'goldShade', 8)
    cel.line([(x, y-1) for x, y in brim], 'gold', 5)
    x = {'right': 79, 'left': 22, 'down': 50}[direction]
    cel.oval((x-6, 44, x+6, 54), 'jadeDeep', 'goldShade', 1)
    cel.oval((x-5, 45, x+5, 53), 'jade', 'goldGlint', 1)
    cel.oval((x-3+glint, 46, x, 48), 'jadeGlint')


def eyes(cel, positions, phase):
    for x, y in positions:
        cel.line([(x-9, y-10), (x-3, y-13), (x+5, y-12), (x+8, y-10)], 'ink', 2)
        if phase == 3:
            cel.line([(x-8, y), (x-1, y+3), (x+7, y)], 'line', 3)
            continue
        width = 9 if phase in (0, 1, 4) else 8
        cel.oval((x-width, y-5, x+width, y+10), 'white', 'line', 1)
        cel.oval((x-4, y-5, x+5, y+9), 'eye')
        cel.oval((x-1, y-4, x+3, y+5), 'ink')
        cel.oval((x+1, y-3+(phase % 2), x+3, y-1+(phase % 2)), 'white')


def face(cel, direction, phase):
    drift = (0, 0, -2, 0, 1, -1)[phase]
    if direction == 'up':
        cel.oval((6, 14, 23, 68), 'skinShade', 'line', 2)
        cel.oval((77, 15, 95, 68), 'skinShade', 'line', 2)
        cel.oval((14, 4, 86, 91), 'cropped', 'line', 3)
        cel.oval((22, 42, 79, 94), 'skinShade')
        cel.oval((30+drift, 55, 70+drift, 93), 'skinMid')
        cel.line([(30, 55), (43, 59+drift), (58, 60), (72, 55)], 'cropped', 3)
        return
    outlines = {
        'right': [(10, 35), (19, 15), (39, 9), (66, 9), (84, 18), (91, 37), (91, 49), (98, 55),
                  (92, 61), (89, 80), (77, 93), (56, 96), (32, 92), (17, 80), (10, 63)],
        'left': [(10, 40), (12, 25), (27, 12), (50, 8), (72, 12), (88, 28), (90, 49),
                 (88, 74), (74, 91), (52, 96), (34, 94), (19, 85), (11, 63), (3, 58), (9, 50)],
        'down': [(9, 34), (20, 18), (35, 11), (62, 11), (80, 18), (92, 37), (94, 61),
                 (88, 80), (73, 92), (51, 96), (28, 92), (13, 80), (7, 64)],
    }
    ears = {'right': (11, 53), 'left': (85, 50), 'down': (10, 90)}[direction]
    for x in ((ears[0], ears[1]) if direction == 'down' else (ears[0],)):
        cel.oval((x-8, 51, x+8, 77), 'skinShade', 'line', 2)
        cel.oval((x-4, 57, x+4, 71), 'ruddy')
    cel.polygon(outlines[direction], 'skinShade', 'line', 2)
    center = {'right': 59, 'left': 40, 'down': 50}[direction]
    cel.oval((center-32, 19, center+31, 91), 'skinMid')
    cel.oval((center-28, 23, center+28, 82), 'skin')
    if direction == 'right':
        stem = [(16, 37), (28, 26), (35, 26), (30, 46), (26, 54)]
        face_marks = ((73, 65+drift),)
        cheek, nose, lips = 66, 88, 78
    elif direction == 'left':
        stem = [(84, 37), (77, 28), (68, 26), (72, 46), (76, 56)]
        face_marks = ((27, 64+drift),)
        cheek, nose, lips = 35, 13, 22
    else:
        stem = [(10, 37), (15, 29), (23, 25), (21, 43), (17, 48)]
        face_marks = ((34, 64+drift), (66, 64+drift))
        cheek, nose, lips = 27, 50, 50
        cel.polygon([(89, 36), (81, 28), (76, 28), (80, 45), (84, 49)], 'cropped')
        cel.oval((68, 77, 78, 82), 'skinShade')
    cel.polygon(stem, 'cropped')
    cel.oval((cheek-4, 76+drift, cheek+4, 81+drift), 'skinShade')
    eyes(cel, face_marks, phase)
    cel.line([(nose-2, 77), (nose, 76), (nose+2, 78)], 'ruddy', 1)
    cel.line([(lips-5, 85+drift), (lips, 86+drift), (lips+5, 83+drift)], 'line', 2)


def robe(cel, direction, phase):
    swing = 4 if direction == 'down' and phase == 3 else SWAY[phase]
    center = {'right': 54, 'up': 50, 'left': 46, 'down': 50}[direction]
    cel.polygon([(12, 76), (16, 43), (27, 17), (center, 7), (72, 15), (86, 40), (92, 80),
                 (71+swing, 94), (29+swing, 96)], 'vermillion', 'scarletShade', 4)
    cel.polygon([(19, 76), (22, 48), (34, 23), (center, 16), (67, 22),
                 (75, 48), (78, 84), (39+swing, 90)], 'scarlet')
    if direction == 'up':
        cel.line([(29, 20), (37, 32), (61, 33), (70, 20)], 'ivory', 6)
        cel.line([(31, 31), (39+swing, 75), (78+swing, 89)], 'gold', 5)
        cel.line([(20, 77), (50+swing, 83), (75+swing, 81)], 'jadeDeep', 7)
    else:
        points = [(21, 24), (39, 48), (70, 79), (81, 83)] if direction == 'left' else [
            (80, 22), (62, 46), (41, 68), (19, 79)]
        cel.line(points, 'goldShade', 13)
        cel.line(points, 'ivory', 9)
        cel.line([(25, 77), (center, 83), (78, 75)], 'jadeDeep', 8)
        cel.polygon([(center-7, 76), (center+3, 72), (center+9, 81),
                     (center+5+swing, 94), (center-4+swing, 94)], 'jade', 'jadeDeep', 2)
        if direction in ('left', 'down'):
            spine = 26 if direction == 'left' else 65
            cel.polygon([(spine-10, 30), (spine+13, 24), (spine+14, 62), (spine-8, 70)],
                        'scarletShade', 'goldShade', 2)
            cel.line([(spine-9, 30), (spine+12, 25)], 'page', 4)
            cel.line([(spine-4, 38), (spine+6, 35), (spine+7, 55)], 'gold', 2)
            cel.oval((spine-13, 56, spine+1, 71), 'skin', 'skinShade', 1)
        else:
            cel.polygon([(65, 59), (75, 53), (86, 60), (85, 73), (77, 78), (61, 70)], 'ivory', 'ivoryShade', 2)
            cel.oval((73, 52, 85, 64), 'skin', 'skinShade', 1)
    cel.line([(23+swing, 84), (40+swing, 89), (65+swing, 87), (79+swing, 82)], 'goldGlint', 3)


def shoes(cel, direction, phase):
    supports = {
        'right': ((38, 59), (25, 75), (31, 69), (38, 59), (24, 74), (31, 67)),
        'up': ((31, 69), (34, 65), (38, 63), (31, 69), (34, 66), (35, 62)),
        'left': ((38, 58), (25, 72), (30, 66), (38, 58), (28, 74), (34, 67)),
        'down': ((32, 68), (29, 66), (33, 64), (31, 69), (34, 65), (37, 65)),
    }
    first, second = supports[direction][phase]
    if phase == 3:
        first -= 3
        second += 2
    def boot(x, y, toe):
        cel.polygon([(x-13, y-25), (x+7, y-26), (x+13, y-17), (x+toe+16, y-9),
                     (x+toe+15, y+5), (x-14, y+5), (x-17, y-4)], 'shoe', 'ink', 3)
        cel.line([(x-12, y+2), (x+toe+13, y+2)], 'sole', 5)
        cel.line([(x-10, y-18), (x, y-20), (x+10, y-14)], 'gold', 6)
        cel.oval((x+toe-4, y-13, x+toe+8, y-3), 'goldGlint', 'goldShade', 1)

    toes = {'right': (6, 9), 'up': (0, 0), 'left': (-9, -6), 'down': (-1, 1)}[direction]
    lift = (0, -12, -20, 0, 12, 20)[phase] + HIP[phase]
    if lift > 0:
        boot(second, 85-lift, toes[1])
        boot(first, 85, toes[0])
    else:
        boot(first, 85+lift, toes[0])
        boot(second, 85, toes[1])


def scroll(cel, direction, phase):
    if direction in ('right', 'left'):
        cel.oval((9, 14, 91, 87), 'scarletShade', 'ink', 3)
        cel.oval((20, 24, 79, 77), 'gold', 'goldShade', 2)
        cel.oval((30, 33, 67, 69), 'ivory', 'goldShade', 1)
        cel.oval((39, 39, 58, 59), 'jadeDeep')
        dal = 2 if direction == 'right' else -3
        cel.line([(47+dal, 44), (52+dal, 45), (53+dal, 51)], 'jadeGlint', 3)
    else:
        cel.polygon([(6, 35), (17, 20), (82, 21), (94, 35), (94, 69), (83, 83), (16, 82), (5, 70)],
                    'ivory', 'goldShade', 3)
        cel.oval((6, 24, 22, 77), 'scarlet', 'goldShade', 2)
        cel.oval((79, 27, 94, 77), 'scarlet', 'goldShade', 2)
        cel.line([(49, 23), (49, 81)], 'gold', 5)
        cel.line([(55, 25), (55, 80)], 'jadeDeep', 3)


def draw(part, direction, phase, colors):
    cel = Cel(colors)
    brushes = {'hair': crown, 'face': face, 'cloth': robe, 'leg': shoes, 'npack': scroll}
    brushes[part](cel, direction, phase)
    return cel.image
