"""Paint Song Jiang's black gauze cap, goatee and scroll-bearing robe in four directions."""

from pathlib import Path
import runpy

from PIL import ImageOps


CELS = runpy.run_path(str(Path(__file__).resolve().parent.parent / 'classics-xiao-qiao-native-locomotion-v1/paint.py'))
Cel = CELS['Cel']
SWAY = (0, -4.7, -6.5, 0, 4.7, 6.5)
SWATCHES = {
    'ink': (38, 39), 'hatDark': (46, 21), 'hat': (50, 23), 'hatLight': (54, 13),
    'hair': (50, 31), 'hairLight': (62, 25), 'beard': (70, 55), 'brow': (58, 34),
    'goldDark': (42, 62), 'gold': (54, 23), 'goldBright': (58, 21),
    'skinDark': (50, 47), 'skin': (62, 44), 'skinLight': (66, 29), 'cheek': (58, 44),
    'iris': (62, 41), 'white': (62, 55), 'parchment': (74, 66), 'parchmentShade': (86, 53),
    'jadeDark': (54, 66), 'jade': (58, 66), 'jadeLight': (42, 66), 'pendant': (58, 87),
    'lining': (82, 80), 'redDark': (58, 76), 'red': (58, 73), 'redLight': (54, 76),
    'boot': (74, 104), 'sole': (74, 109),
}


def palette(proof):
    result = {}
    for name, point in SWATCHES.items():
        red, green, blue, alpha = proof.getpixel(point)
        if alpha < 190:
            raise ValueError(f'Original Song Jiang color sample is outside its painted area: {name}')
        result[name] = (red, green, blue)
    return result


def cloud_clasp(cel, x, y, scale):
    for offset, height, radius in ((-10, 3, 9), (0, -3, 11), (10, 3, 9)):
        cx, cy = x + offset * scale, y + height * scale
        size = radius * scale
        cel.oval((cx - size, cy - size * .67, cx + size, cy + size * .67), 'gold', 'goldDark', 2)
        cel.line([(cx - size * .5, cy + size * .08), (cx - size * .2, cy - size * .3),
                  (cx + size * .23, cy - size * .29), (cx + size * .39, cy),
                  (cx + size * .15, cy + size * .18)], 'goldBright', 2)


def cap_and_hair(cel, direction, sway):
    if direction == 'up':
        cel.polygon([(6, 48), (10, 27), (23, 12), (46, 4), (69, 8), (85, 21), (94, 38), (90, 61),
                     (70, 69), (29, 70), (11, 59)], 'hat', 'hatDark', 3)
        cel.line([(19, 43), (24, 25), (38, 15), (57, 12), (76, 19)], 'hatLight', 5)
        cel.polygon([(8, 56), (28, 52), (62, 53), (88, 57), (97, 66), (91, 79), (76, 86), (65, 83),
                     (58, 94), (44, 99), (33, 91), (21, 93), (13, 82), (4, 71)], 'hair', 'hatDark', 3)
        cel.line([(12, 55), (28, 52), (52, 53), (81, 59)], 'goldDark', 5)
        cel.line([(15, 55), (28, 52), (53, 53), (76, 57)], 'gold', 2)
        cel.line([(21, 72), (28, 80), (37, 85)], 'hairLight', 5)
        cel.line([(78, 71), (70, 81), (58, 87)], 'hairLight', 4)
        cel.polygon([(45, 59), (57, 56), (67, 64), (65, 73), (56, 78), (45, 75), (41, 69)], 'hatDark', 'ink', 3)
        cel.polygon([(44, 70), (52, 74), (40 + sway, 85), (27 + sway, 93), (31 + sway, 80)], 'hat', 'hatDark', 2)
        cel.polygon([(60, 71), (64, 77), (73 + sway, 83), (81 + sway, 94), (66 + sway, 90)], 'hat', 'hatDark', 2)
        return
    if direction == 'right':
        cel.polygon([(16, 51), (15, 31), (27, 15), (50, 5), (71, 10), (82, 22), (88, 41), (89, 52),
                     (70, 57), (42, 62), (24, 62)], 'hat', 'hatDark', 3)
        cel.line([(22, 43), (25, 29), (35, 19), (50, 14), (67, 16)], 'hatLight', 4)
        cel.line([(59, 12), (68, 17), (72, 28), (72, 42)], 'goldDark', 3)
        cel.polygon([(20, 55), (42, 48), (66, 43), (85, 46), (96, 55), (98, 68), (89, 67),
                     (82, 59), (72, 56), (65, 61), (59, 72), (51, 77), (46, 91), (36, 88),
                     (30, 99), (23, 93), (20, 82), (13, 74)], 'hair', 'hatDark', 3)
        cel.line([(23, 57), (42, 51), (60, 48), (77, 48), (88, 53)], 'gold', 4)
        cel.line([(29, 64), (39, 61), (57, 56), (68, 55)], 'hairLight', 4)
        cel.line([(23, 72), (29, 81), (34, 85), (45, 86)], 'hairLight', 4)
        cel.polygon([(20, 58), (15, 72), (8 + sway, 88), (3 + sway, 84), (5 + sway, 75), (8, 63)], 'hat', 'hatDark', 2)
        cel.polygon([(22, 64), (19, 79), (8 + sway, 98), (3 + sway, 91), (10, 74)], 'hat', 'hatDark', 2)
        cloud_clasp(cel, 74, 42, .56)
        return
    cel.polygon([(18, 49), (15, 31), (28, 14), (48, 4), (65, 5), (83, 16), (90, 35), (89, 48),
                 (77, 56), (42, 60), (22, 57)], 'hat', 'hatDark', 3)
    cel.line([(24, 38), (30, 24), (43, 16), (57, 12), (73, 18)], 'hatLight', 5)
    cel.line([(40, 10), (34, 18), (29, 28), (26, 40)], 'goldDark', 3)
    cel.line([(66, 8), (72, 16), (78, 28), (79, 42)], 'goldDark', 3)
    cel.polygon([(9, 59), (24, 47), (46, 43), (65, 44), (84, 49), (94, 56), (99, 74),
                 (91, 94), (82, 97), (82, 82), (76, 72), (63, 65), (53, 63), (36, 66), (25, 76),
                 (22, 91), (14, 98), (7, 86), (3, 72)], 'hair', 'hatDark', 3)
    cel.line([(11, 59), (27, 51), (52, 48), (70, 50), (87, 56)], 'gold', 5)
    cel.line([(18, 67), (32, 62), (50, 57), (69, 60), (80, 66)], 'hairLight', 4)
    cel.polygon([(12, 65), (10, 80), (3 + sway * .5, 91), (2 + sway * .5, 81)], 'hat', 'hatDark', 2)
    cloud_clasp(cel, 53, 44, .75)


def face(cel, direction, phase):
    if direction == 'up':
        cel.oval((5, 3, 95, 93), 'hair', 'hatDark', 3)
        cel.oval((25, 47, 75, 98), 'skinDark')
        cel.oval((33, 55, 68, 92), 'skin')
        return
    profile = direction == 'right'
    if profile:
        cel.polygon([(6, 37), (18, 22), (39, 12), (62, 6), (82, 15), (91, 32), (91, 49), (98, 57),
                     (98, 61), (93, 65), (92, 79), (78, 89), (63, 96), (38, 91), (17, 81), (7, 66)],
                    'skinDark', 'skinDark', 2)
        cel.oval((17, 16, 90, 91), 'skin')
        cel.oval((36, 18, 85, 68), 'skinLight')
        cel.oval((8, 54, 39, 85), 'skin', 'skinDark', 3)
        cel.oval((17, 62, 28, 77), 'skinDark')
        # This underpainting is the scalp below the fitted gauze cap. The
        # forehead begins below the brim in each profile, including tall cels.
        cel.polygon([(6, 37), (18, 22), (39, 12), (62, 6), (82, 15), (91, 32), (91, 48),
                     (84, 44), (71, 38), (56, 39), (44, 44), (31, 56), (23, 58), (12, 54)], 'hair')
        eyes, center = (75,), 79
    else:
        cel.polygon([(7, 37), (16, 20), (32, 10), (53, 7), (70, 11), (85, 20), (94, 38), (96, 64),
                     (88, 80), (71, 93), (49, 97), (27, 92), (12, 81), (6, 65)], 'skinDark', 'skinDark', 2)
        cel.oval((12, 17, 91, 91), 'skin')
        cel.oval((22, 20, 81, 69), 'skinLight')
        cel.polygon([(7, 37), (16, 20), (32, 10), (53, 7), (70, 11), (85, 20), (94, 38),
                     (93, 52), (85, 48), (75, 42), (61, 39), (50, 42), (43, 39), (31, 42),
                     (20, 48), (13, 57), (8, 52)], 'hair')
        eyes, center = (33, 68), 51
    for x in eyes:
        cel.line([(x - 10, 51), (x - 4, 47), (x + 5, 47), (x + 9, 51)], 'brow', 4)
        if phase == 3:
            cel.line([(x - 9, 60), (x - 2, 57), (x + 6, 59)], 'brow', 3)
        else:
            cel.oval((x - 9, 55, x + 9, 68), 'white', 'brow', 2)
            cel.oval((x - 4, 55, x + 5, 68), 'iris', 'brow', 1)
            cel.oval((x + 1, 55, x + 4, 59), 'white')
    for x in ((83,) if profile else (19, 81)):
        cel.oval((x - 4, 66, x + 5, 71), 'cheek')
    cel.line([(center - 4, 69), (center + 1, 71), (center + 4, 69)], 'skinDark', 2)
    cel.line([(center - 18, 81), (center - 14, 75), (center - 4, 74)], 'beard', 4)
    if not profile:
        cel.line([(center + 3, 74), (center + 13, 75), (center + 16, 81)], 'beard', 4)
    cel.line([(center - 8, 79), (center, 81), (center + 6, 79)], 'redDark', 2)
    cel.polygon([(center - 8, 87), (center - 5, 83), (center, 85), (center + 6, 83), (center + 10, 88),
                 (center + 8, 94), (center + 1, 99), (center - 5, 94)], 'beard', 'brow', 2)
    cel.line([(center - 1, 86), (center + 2, 96)], 'hairLight', 2)


def scroll(cel, x, y, swing):
    cel.polygon([(x + 3, y), (x + 22, y + 4), (x + 12 + swing * .25, y + 49), (x - 3 + swing * .25, y + 44)],
                'parchment', 'parchmentShade', 4)
    cel.oval((x + 2, y - 4, x + 25, y + 8), 'gold', 'goldDark', 2)
    cel.oval((x + 9, y - 1, x + 19, y + 5), 'parchmentShade')
    cel.line([(x + 3, y + 24), (x + 15, y + 27)], 'red', 5)
    cel.line([(x + 1, y + 39), (x + 12, y + 42)], 'goldBright', 3)


def robe(cel, direction, swing):
    profile, rear = direction == 'right', direction == 'up'
    corner = 52 + swing
    for anchor in (39, 62):
        cel.polygon([(anchor - 8, 79), (anchor + 7, 78), (anchor + 8, 98),
                     (anchor - 8, 98)], 'jadeDark')
    cel.polygon([(23, 15), (38, 6), (64, 5), (79, 14), (92, 34), (89, 53), (76, 57), (91 + swing, 82),
                 (83 + swing, 94), (corner, 99), (22 + swing, 96), (9 + swing, 87), (19, 57), (7, 50), (6, 34)],
                'jade', 'jadeDark', 4)
    cel.polygon([(19, 25), (33, 16), (43, 32), (39, 45), (26, 63), (18, 53), (13, 38)], 'jadeLight')
    cel.line([(24, 56), (19, 71), (25 + swing, 82), (43 + swing, 87)], 'jadeDark', 5)
    cel.line([(73, 62), (77 + swing, 73), (72 + swing, 87)], 'jadeDark', 5)
    cel.line([(13 + swing, 85), (27 + swing, 92), (50 + swing, 95), (78 + swing, 91), (85 + swing, 85)], 'lining', 5)
    cel.line([(17 + swing, 84), (28 + swing, 89), (50 + swing, 92), (77 + swing, 89)], 'gold', 3)
    if rear:
        cel.line([(26, 18), (44, 27), (59, 23), (74, 16)], 'goldBright', 5)
        cel.line([(47, 30), (56, 51), (55 + swing, 77)], 'jadeDark', 4)
    else:
        center = 61 if profile else 50
        cel.line([(center - 19, 15), (center + 6, 35), (center - 7, 61), (center - 12 + swing, 92)], 'lining', 7)
        cel.line([(center - 16, 15), (center + 7, 35), (center - 7, 61)], 'goldBright', 3)
        book = 72 if profile else 67
        scroll(cel, book, 13, swing)
        cel.oval((book - 5, 39, book + 7, 58), 'skin', 'skinDark', 2)
    cel.line([(23, 59), (48, 60), (76, 53)], 'redDark', 8)
    cel.line([(24, 56), (48, 57), (75, 51)], 'red', 5)
    knot = 49 if rear else 42
    cel.polygon([(knot - 9, 54), (knot - 2, 55), (knot + 1, 64), (knot - 6, 70),
                 (knot - 14 + swing, 87), (knot - 20 + swing, 83), (knot - 14, 74)], 'red', 'redDark', 2)
    cel.polygon([(knot + 1, 58), (knot + 7, 57), (knot + 17 + swing, 75), (knot + 13 + swing, 82),
                 (knot + 6, 76), (knot, 66)], 'redLight', 'redDark', 2)
    if not rear:
        cel.oval((knot + 9, 69, knot + 18, 82), 'pendant', 'jadeDark', 2)


def boots(cel, direction, phase):
    profile = direction == 'right'
    travel = 2.45 * SWAY[phase]
    for idx, (center, lift) in enumerate(((25, -travel), (68 if profile else 72, travel))):
        x = center + abs(travel) * (-.22 if idx == 0 else .16)
        y = -max(0, lift)
        toe = 24 if profile else 18
        cel.polygon([(x - 13, 26 + y), (x + 14, 25 + y), (x + 16, 48 + y), (x + toe, 58 + y),
                     (x + toe + 1, 74 + y), (x + toe - 4, 89 + y), (x - 14, 89 + y),
                     (x - 17, 78 + y), (x - 15, 59 + y)], 'boot', 'hatDark', 4)
        cel.line([(x - 12, 38 + y), (x + 14, 35 + y)], 'goldDark', 6)
        cel.line([(x - 9, 73 + y), (x - 3, 63 + y), (x + 4, 62 + y), (x + 8, 67 + y),
                  (x + 14, 63 + y)], 'gold', 5)
        cel.line([(x - 14, 79 + y), (x - 8, 85 + y), (x + toe - 4, 85 + y), (x + toe, 79 + y)], 'sole', 9)


def draw(part, direction, phase, colors):
    cel = Cel(colors)
    facing = 'right' if direction == 'left' else direction
    if part == 'hair':
        cap_and_hair(cel, facing, SWAY[phase])
    elif part == 'face':
        face(cel, facing, phase)
    elif part == 'cloth':
        robe(cel, facing, SWAY[phase])
    elif part == 'leg':
        boots(cel, facing, phase)
    else:
        raise ValueError(f'Unexpected Song Jiang private layer: {part}')
    return ImageOps.mirror(cel.image) if direction == 'left' else cel.image
