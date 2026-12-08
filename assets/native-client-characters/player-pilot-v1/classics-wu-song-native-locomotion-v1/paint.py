"""Paint Wu Song's own directional layers from the project's Water Margin design."""

from pathlib import Path
import runpy

from PIL import ImageOps


CEL_LIBRARY = runpy.run_path(str(Path(__file__).resolve().parent.parent / 'classics-xiao-qiao-native-locomotion-v1/paint.py'))
Cel = CEL_LIBRARY['Cel']
STEP = (0, -.72, -1, 0, .72, 1)

# Positions on the 128 px proof of the project master. The navigation names,
# cut patterns and original layer geometry are independent of the source client.
SWATCHES = {
    'ink': (60, 22), 'hairDark': (45, 34), 'hair': (50, 31), 'hairLight': (60, 25),
    'navyShadow': (60, 63), 'navy': (65, 34), 'navyLight': (70, 34),
    'goldDark': (50, 38), 'gold': (70, 29), 'goldLight': (65, 31),
    'skinShade': (50, 44), 'skin': (65, 47), 'skinLight': (75, 38),
    'iris': (75, 44), 'bead': (65, 57), 'beadHighlight': (60, 57),
    'white': (80, 66), 'linen': (70, 60), 'jade': (40, 72),
    'tiger': (45, 80), 'tigerDark': (50, 80), 'redDark': (55, 76),
    'red': (65, 80), 'redLight': (70, 84), 'boot': (75, 99), 'sole': (75, 109),
}


def master_palette(proof):
    palette = {}
    for label, xy in SWATCHES.items():
        red, green, blue, alpha = proof.getpixel(xy)
        if alpha < 190:
            raise ValueError(f'Wu Song master swatch is outside the painted area: {label}')
        palette[label] = (red, green, blue)
    return palette


def hair(cel, direction, swing):
    if direction == 'up':
        outline = [(5, 47), (8, 30), (18, 19), (39, 12), (33, 4), (51, 8), (58, 14),
                   (69, 4), (78, 13), (78, 24), (91, 32), (98, 48), (96, 75),
                   (85, 92), (71 + swing, 89), (66, 98), (52, 91), (37, 98), (31 + swing, 91),
                   (18, 95), (18, 83), (9, 75)]
        cel.polygon(outline, 'hair', 'ink', 3)
        cel.line([(10, 43), (25, 32), (44, 29), (57, 19)], 'hairLight', 4)
        cel.line([(74, 20), (72, 35), (81, 52), (79 + swing, 76), (70 + swing, 88)], 'hairLight', 4)
        cel.line([(44, 32), (32, 48), (31, 65), (36 + swing, 84), (32 + swing, 91)], 'hairDark', 5)
        cel.line([(60, 30), (54, 49), (53, 62), (58 + swing, 82), (54 + swing, 90)], 'ink', 4)
        cel.line([(81, 32), (91, 49), (88, 70), (77 + swing, 88)], 'hairDark', 3)
        return
    if direction == 'right':
        outline = [(4, 61), (11, 45), (5, 43), (16, 30), (12, 22), (30, 24), (37, 12), (51, 12),
                   (54, 3), (65, 5), (73, 15), (84, 18), (95, 32), (98, 46), (91, 55), (86, 44),
                   (77, 42), (67, 49), (59, 59), (53, 75), (52 + swing, 86), (39, 84),
                   (30 + swing, 97), (23 + swing, 90), (9, 91), (15, 77), (5, 78)]
        shine = [(18, 43), (32, 37), (48, 35), (64, 26), (70, 19)]
        forelock = [(69, 18), (79, 27), (84, 33), (86, 42)]
        ends = [(37, 47), (28, 55), (27, 65), (22 + swing, 80)]
    else:
        outline = [(7, 54), (1, 45), (13, 36), (9, 25), (24, 25), (30, 15), (45, 13), (46, 3),
                   (57, 10), (66, 15), (72, 4), (79, 18), (88, 24), (84, 29), (96, 38), (99, 48),
                   (94, 59), (86, 55), (82, 48), (75, 42), (62, 43), (50, 50), (40, 47), (28, 53),
                   (20, 66), (20 + swing, 86), (13, 83), (6, 70)]
        shine = [(15, 42), (29, 34), (42, 30), (52, 26), (55, 16)]
        forelock = [(62, 17), (72, 24), (71, 34), (60, 44)]
        ends = [(22, 49), (14, 60), (13 + swing, 73)]
    cel.polygon(outline, 'hair', 'ink', 3)
    cel.line(shine, 'hairLight', 4)
    cel.line(forelock, 'hairLight', 5)
    cel.line(ends, 'hairDark', 5)


def band(cel, direction, swing):
    if direction == 'right':
        cel.polygon([(39, 17), (68, 7), (89, 17), (96, 30), (91, 47), (70, 44), (58, 55),
                     (43 + swing, 65), (20 + swing, 72), (7 + swing, 92), (8 + swing, 71),
                     (27, 48), (29, 33)], 'navy', 'navyShadow', 4)
        cel.line([(32, 34), (50, 25), (66, 19), (84, 22), (91, 31)], 'navyLight', 4)
        cel.polygon([(75, 2), (89, 8), (95, 22), (87, 31), (72, 23), (68, 13)], 'gold', 'goldDark', 3)
        cel.oval((75, 7, 88, 21), 'goldLight')
        cel.line([(24 + swing, 63), (18 + swing, 73), (10 + swing, 88)], 'gold', 4)
        return
    if direction == 'up':
        cel.polygon([(2, 43), (22, 27), (40, 24), (55, 12), (74, 19), (98, 42), (93, 60), (73, 47),
                     (61, 44), (50 + swing, 81), (29 + swing, 92), (33 + swing, 69), (40, 45), (23, 45),
                     (9, 60)], 'navy', 'navyShadow', 4)
        cel.line([(7, 43), (29, 34), (47, 30), (61, 26), (86, 36)], 'navyLight', 6)
        cel.line([(45, 49), (42 + swing, 68), (32 + swing, 86)], 'gold', 5)
        cel.oval((43, 21, 60, 49), 'navyShadow')
        cel.line([(45, 32), (53, 27), (57, 34)], 'navyLight', 4)
        return
    cel.polygon([(1, 55), (12, 36), (30, 25), (52, 22), (71, 27), (89, 38), (98, 56),
                 (96, 72), (83, 63), (61, 56), (38, 56), (20, 65), (6 + swing, 83)], 'navy', 'navyShadow', 4)
    cel.line([(12, 51), (26, 40), (49, 35), (71, 40), (89, 52)], 'navyLight', 5)
    cel.line([(12, 62), (23, 54), (31, 55), (33, 60)], 'gold', 5)
    cel.line([(68, 60), (72, 54), (82, 55), (91, 63)], 'gold', 5)
    cel.oval((40, 5, 63, 37), 'gold', 'goldDark', 3)
    cel.oval((32, 22, 51, 46), 'gold', 'goldDark', 2)
    cel.oval((53, 23, 72, 46), 'gold', 'goldDark', 2)
    cel.line([(43, 24), (43, 17), (49, 11), (55, 13), (58, 19), (52, 23)], 'goldLight', 4)
    cel.line([(38, 30), (43, 27), (47, 32)], 'goldLight', 3)
    cel.line([(58, 32), (63, 27), (67, 32)], 'goldLight', 3)


def face(cel, direction, phase):
    if direction == 'up':
        cel.oval((5, 3, 96, 97), 'hairDark', 'ink', 3)
        cel.oval((23, 46, 80, 97), 'skinShade')
        cel.oval((36, 54, 72, 91), 'skin')
        return
    profile = direction == 'right'
    if profile:
        outline = [(4, 50), (9, 35), (24, 21), (42, 12), (69, 12), (84, 21), (89, 36), (90, 52),
                   (98, 59), (99, 64), (92, 72), (90, 83), (78, 92), (62, 97), (39, 93), (22, 81), (9, 73)]
        cheek = (29, 19, 91, 88)
        cel.polygon(outline, 'skinShade', 'skinShade', 3)
        cel.oval(cheek, 'skin')
        cel.oval((8, 54, 35, 83), 'skin', 'skinShade', 3)
        cel.oval((17, 61, 27, 74), 'skinShade')
        cel.oval((51, 24, 86, 59), 'skinLight')
        eyes, center = (76,), 86
        stubble = ((52, 88), (59, 92), (68, 93), (77, 91), (84, 86))
    else:
        cel.polygon([(5, 42), (13, 28), (26, 16), (49, 11), (74, 16), (89, 29), (96, 43), (96, 68),
                     (87, 85), (72, 94), (51, 98), (30, 94), (15, 84), (7, 69)], 'skinShade', 'skinShade', 2)
        cel.oval((10, 17, 91, 93), 'skin')
        cel.oval((20, 22, 81, 63), 'skinLight')
        eyes, center = (32, 68), 51
        stubble = ((26, 87), (34, 91), (44, 94), (53, 95), (62, 93), (71, 89))
    for index, x in enumerate(eyes):
        angle = -1 if index % 2 else 1
        cel.line([(x - 9, 50 - 4 * angle), (x + 8, 50 + 3 * angle)], 'hairDark', 5)
        if phase == 4:
            cel.line([(x - 8, 61), (x - 1, 60), (x + 7, 60)], 'ink', 3)
        else:
            cel.oval((x - 9, 55, x + 10, 73), 'white', 'hairDark', 2)
            cel.oval((x - 3, 55, x + 6, 73), 'iris', 'ink', 1)
            cel.oval((x + 1, 56, x + 5, 61), 'white')
    cel.line([(center - 6, 81), (center, 83), (center + 4, 80)], 'tigerDark', 2)
    for x, y in stubble:
        cel.line([(x, y), (x + 2, y - 6)], 'hairLight', 2)


def brocade(cel, direction, swing):
    collar = 62 if direction == 'right' else 50
    for anchor in ((40, 56) if direction == 'right' else (35, 65)):
        cel.polygon([(anchor - 9, 82), (anchor + 8, 81), (anchor + 9, 98),
                     (anchor - 8, 98)], 'navyShadow', 'navyShadow', 2)
    cel.polygon([(24, 13), (39, 6), (63, 5), (80, 15), (93, 36), (88, 53), (77, 59),
                 (85 + swing, 86), (79 + swing, 94), (27 + swing, 96), (13 + swing, 88),
                 (20, 59), (8, 54), (5, 39)], 'navy', 'navyShadow', 5)
    cel.polygon([(24, 20), (44, 17), (51, 25), (38, 44), (25, 63), (13, 61), (11, 44)], 'linen', 'bead', 2)
    cel.polygon([(75, 20), (89, 29), (90, 45), (83, 56), (76, 56), (71, 41)], 'linen', 'bead', 2)
    cel.line([(15, 57), (26, 50), (32, 50)], 'jade', 7)
    cel.line([(82, 53), (85, 48), (88, 45)], 'jade', 6)
    if direction == 'up':
        cel.line([(25, 16), (38, 21), (48, 17), (69, 13)], 'gold', 5)
        cel.polygon([(29, 26), (52, 24), (68, 27), (79, 45), (68, 56), (42, 51), (21, 56)], 'navyLight')
    else:
        cel.line([(collar - 19, 14), (collar, 36), (collar + 16, 16)], 'linen', 7)
        for j in range(5):
            x, y = collar - 26 + j * 9, 16 + 4 * min(j, 4 - j)
            cel.oval((x - 5, y - 5, x + 5, y + 5), 'bead', 'tigerDark', 2)
            cel.oval((x - 3, y - 3, x, y), 'beadHighlight')
    cel.polygon([(21, 61), (55, 60), (66 + swing, 84), (57 + swing, 94), (27 + swing, 92),
                 (16 + swing, 85)], 'tiger', 'tigerDark', 2)
    for points in ([(19, 73), (30, 69), (39, 73), (49, 69)], [(25, 83), (39, 76), (51, 78), (62, 74)]):
        cel.line([(x + swing * .6, y) for x, y in points], 'tigerDark', 4)
    cel.line([(18 + swing, 84), (30 + swing, 90), (55 + swing, 91), (65 + swing, 84)], 'linen', 5)
    cel.line([(25, 58), (51, 55), (78, 57)], 'redDark', 10)
    cel.line([(26, 56), (51, 54), (76, 56)], 'red', 5)
    tie = 43 if direction == 'up' else 66
    cel.polygon([(tie - 3, 55), (tie + 10, 56), (tie + 17 + swing, 88),
                 (tie + 8 + swing, 93), (tie + 1 + swing, 79), (tie - 6, 65)], 'red', 'redDark', 3)
    cel.line([(tie + 1, 62), (tie + 4 + swing, 75), (tie + 8 + swing, 85)], 'redLight', 3)


def boots(cel, direction, phase):
    profile = direction == 'right'
    travel = 16 * STEP[phase]
    centers = (23, 59) if profile else (25, 71)
    for offset, (center, advance) in enumerate(zip(centers, (-travel, travel), strict=True)):
        widen = abs(travel) * (.23 if profile else .12)
        x = center + (-widen if offset == 0 else widen)
        y = -max(0, advance) * 1.12
        tip = 22 if profile else 19
        cel.polygon([(x - 12, 15 + y), (x + 13, 15 + y), (x + 15, 45 + y),
                     (x + tip, 56 + y), (x + tip + 2, 75 + y), (x + tip - 1, 89 + y),
                     (x - 15, 90 + y), (x - 18, 78 + y), (x - 15, 51 + y)], 'boot', 'ink', 5)
        cel.line([(x - 10, 18 + y), (x + 11, 18 + y)], 'navyShadow', 7)
        cel.line([(x - 11, 31 + y), (x + 12, 29 + y)], 'gold', 7)
        cel.line([(x - 10, 64 + y), (x + 4, 59 + y), (x + tip - 1, 69 + y)], 'goldDark', 6)
        cel.line([(x - 15, 78 + y), (x - 8, 86 + y), (x + tip - 3, 85 + y), (x + tip, 79 + y)], 'sole', 9)
        cel.oval((x + tip - 12, 61 + y, x + tip - 2, 76 + y), 'gold' if direction != 'up' else 'goldDark')


def draw(part, direction, phase, palette):
    cel = Cel(palette)
    facing = 'right' if direction == 'left' else direction
    swing = 5 * STEP[phase]
    if part == 'hair':
        hair(cel, facing, swing)
    elif part == 'cap':
        band(cel, facing, swing)
    elif part == 'face':
        face(cel, facing, phase)
    elif part == 'cloth':
        brocade(cel, facing, swing)
    elif part == 'leg':
        boots(cel, facing, phase)
    else:
        raise ValueError(f'No Wu Song drawing for {part}')
    return ImageOps.mirror(cel.image) if direction == 'left' else cel.image
