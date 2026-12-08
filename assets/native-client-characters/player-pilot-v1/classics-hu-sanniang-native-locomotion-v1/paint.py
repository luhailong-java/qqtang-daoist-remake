"""Paint original Hu Sanniang's directional crown, braided hair and jade armor."""

from pathlib import Path
import runpy

from PIL import ImageOps


CELS = runpy.run_path(str(Path(__file__).resolve().parent.parent / 'classics-xiao-qiao-native-locomotion-v1/paint.py'))
Cel = CELS['Cel']
STEP = (0, -.72, -1, 0, .72, 1)
SWATCHES = {
    'ink': (66, 30), 'hairDark': (46, 40), 'hair': (54, 30), 'hairLight': (58, 30),
    'goldDark': (58, 23), 'gold': (58, 19), 'goldLight': (58, 16), 'goldWhite': (54, 23),
    'jadeLight': (62, 23), 'jade': (62, 68), 'jadeDark': (70, 61),
    'skin': (74, 50), 'skinLight': (58, 53), 'skinShade': (50, 50), 'iris': (62, 46),
    'eyeWhite': (66, 61), 'eyeCatch': (50, 68),
    'silk': (46, 68), 'silkShade': (50, 68), 'blade': (58, 84), 'bladeShadow': (66, 84),
    'redDark': (42, 36), 'red': (42, 33), 'redLight': (38, 36),
    'boot': (54, 98), 'sole': (54, 109),
}


def palette(proof):
    colors = {}
    for label, point in SWATCHES.items():
        red, green, blue, alpha = proof.getpixel(point)
        if alpha < 190:
            raise ValueError(f'Hu Sanniang palette sample is outside the project art: {label}')
        colors[label] = (red, green, blue)
    return colors


def cloud(cel, x, y, scale):
    for dx, dy, radius in ((-8, 2, 6), (0, -2, 9), (8, 2, 6)):
        cx, cy, r = x + dx * scale, y + dy * scale, radius * scale
        cel.oval((cx-r, cy-r*.63, cx+r, cy+r*.63), 'gold', 'goldDark', 2)
        cel.line([(cx-r*.52, cy), (cx-r*.20, cy-r*.31), (cx+r*.36, cy-r*.16), (cx+r*.15, cy+r*.11)],
                 'goldWhite', 2)


def jewel(cel, x, y, radius):
    cel.oval((x-radius, y-radius, x+radius, y+radius), 'gold', 'goldDark', 3)
    r = radius * .66
    cel.oval((x-r, y-r, x+r, y+r), 'jadeLight', 'jade', 2)
    cel.oval((x-r*.55, y-r*.58, x-r*.1, y-r*.2), 'goldWhite')


def hair(cel, direction, sway):
    side = direction == 'right'
    if direction == 'up':
        shape = [(10,39),(20,22),(37,13),(54,13),(73,18),(89,33),(96,51),(93,74),
                 (82,88),(66,88),(53,94),(42,90),(21,89),(9,75),(4,56)]
        tails = (25, 75)
    elif side:
        shape = [(7,47),(17,29),(33,15),(54,14),(75,20),(90,35),(96,52),(89,59),
                 (85,48),(77,43),(67,45),(59,55),(55,64),(49,69),(44,81),(35,91),(21,93),(8,76)]
        tails = (26,)
    else:
        shape = [(6,49),(14,30),(33,16),(54,13),(76,17),(91,30),(97,50),(96,69),
                 (91,85),(87,91),(84,81),(86,65),(77,53),(63,45),(52,43),(38,46),(23,54),
                 (16,67),(16,82),(11,93),(6,83),(4,66)]
        tails = (13, 89)
    cel.polygon(shape, 'hair', 'ink', 3)
    cel.line([(14,48),(26,35),(42,27),(57,25),(72,31),(84,43)], 'hairLight', 4)
    cel.line([(12,56),(21,45),(36,37),(50,32)], 'hairDark', 3)
    if direction == 'up':
        cel.line([(55,27),(53,48),(52,64),(60+sway,85)], 'hairLight', 4)
        cel.line([(77,40),(72,59),(69+sway,75)], 'hairDark', 4)
    for x in tails:
        cel.polygon([(x-7,73),(x+5,73),(x+13+sway*.6,84),(x+12+sway,92),(x+3+sway,99),
                     (x-9+sway,96),(x-12+sway,88)], 'hair', 'ink', 3)
        cel.line([(x-7,80),(x-1,77),(x+6,78)], 'gold', 6)
        cel.line([(x-8+sway*.5,87),(x-6+sway,94),(x+sway,97)], 'hairLight', 2)


def crown(cel, direction, sway):
    side, back = direction == 'right', direction == 'up'
    x = 65 if side else 50
    # The side-facing native cap window extends behind the head. Fill that
    # area with the tied ribbon and braid instead of stretching the crown.
    if side:
        cel.polygon([(x-17,23),(x-29,17),(x-36,24),(x-29,40),(x-43,46),(x-56+sway,68),
                     (x-62+sway,88),(x-50+sway,82),(x-32+sway,68),(x-22,56),(x-9,43)], 'red', 'redDark', 4)
        cel.line([(x-34,25),(x-24,27),(x-19,38),(x-31,51),(x-55+sway,76)], 'redLight', 5)
        cel.polygon([(x-16,42),(x-27,53),(x-41+sway,62),(x-56+sway,96),(x-42+sway,87),
                     (x-28+sway,80),(x-17,63),(x-8,56)], 'redDark', 'redDark', 2)
    else:
        cel.polygon([(x-18,31),(x-35,25),(x-44,35),(x-38,49),(x-44+sway,64),(x-48+sway,83),
                     (x-37+sway,78),(x-25+sway,59),(x-11,43)], 'red', 'redDark', 3)
        cel.polygon([(x+13,34),(x+26,24),(x+38,32),(x+33,49),(x+46+sway,75),(x+35+sway,80),
                     (x+21+sway,64),(x+9,46)], 'red', 'redDark', 3)
        cel.line([(x-39,38),(x-29,34),(x-16,42)], 'redLight', 4)
        cel.line([(x+15,42),(x+27,34),(x+34,38)], 'redLight', 4)
    cel.oval((x-24,4,x+23,49), 'hairDark', 'ink', 3)
    cel.oval((x-18,9,x+18,38), 'hair', 'hairLight', 2)
    cel.polygon([(x-26,25),(x-21,14),(x-12,10),(x,2),(x+15,12),(x+25,19),(x+26,41),
                 (x+20,49),(x-17,49),(x-27,41)], 'gold', 'goldDark', 4)
    cel.line([(x-23,29),(x-14,18),(x,10),(x+14,20),(x+24,30)], 'goldWhite', 5)
    cel.oval((x-15,19,x+15,43), 'hairDark', 'goldDark', 3)
    cloud(cel, x, 47, 1.13 if not side else .91)
    if back:
        cel.oval((x-10,49,x+10,64), 'redDark', 'goldDark', 3)
    else:
        jewel(cel, x, 43, 12 if not side else 10)
    cel.line([(x-26,58),(x-13,54),(x+5,54),(x+22,61)], 'goldDark', 5)
    cel.line([(x-24,58),(x-11,55),(x+9,56),(x+23,62)], 'goldLight', 2)
    if side:
        cel.polygon([(x-15,55),(x-5,55),(x+5,63),(x+6,74),(x-2,82),(x-10,87),
                     (x-20+sway,96),(x-24+sway,88),(x-16,78),(x-17,64)], 'hair', 'ink', 3)
        cel.line([(x-15,64),(x-8,59),(x,66),(x-5,74)], 'hairLight', 3)
    else:
        cel.polygon([(x-21,55),(x-6,58),(x+2,68),(x-3,81),(x-14,89),(x-21+sway,99),
                     (x-27+sway,94),(x-22,81),(x-26,69)], 'hair', 'ink', 3)
        cel.polygon([(x+13,56),(x+24,57),(x+29,68),(x+25,81),(x+30+sway,92),
                     (x+23+sway,98),(x+13,84),(x+15,67)], 'hair', 'ink', 3)
        cel.line([(x-20,66),(x-12,70),(x-10,80)], 'hairLight', 3)


def face(cel, direction, phase):
    if direction == 'up':
        cel.oval((9,5,92,93), 'hairDark', 'ink', 3)
        cel.oval((29,56,72,96), 'skinShade')
        cel.oval((38,64,64,94), 'skin')
        return
    profile = direction == 'right'
    if profile:
        outline = [(10,38),(20,19),(37,12),(62,9),(82,20),(91,40),(91,52),(98,59),
                   (96,66),(91,68),(87,81),(75,90),(57,96),(37,91),(19,82),(8,66)]
        cel.polygon(outline, 'skinShade', 'skinShade', 2)
        cel.oval((17,20,91,90), 'skin')
        cel.oval((36,34,84,73), 'skinLight')
        cel.oval((8,56,33,82), 'skin', 'skinShade', 2)
        cel.oval((16,63,25,75), 'skinShade')
        cel.polygon([(10,38),(20,19),(37,12),(62,9),(82,20),(91,38),(84,40),(72,34),
                     (53,36),(40,47),(29,55),(12,56)], 'hair')
        eyes, center = (77,), 82
        cel.line([(44,47),(60,42),(75,38),(88,42)], 'jade', 5)
        jewel(cel, 83, 39, 9)
    else:
        cel.polygon([(1,41),(6,25),(22,14),(43,9),(61,10),(81,16),(93,29),(99,45),
                     (96,69),(85,83),(67,92),(49,97),(25,91),(12,83),(3,70)], 'hairDark')
        outline = [(11,37),(18,22),(32,13),(51,10),(72,13),(86,23),(93,39),(94,64),
                   (85,80),(69,91),(50,96),(31,92),(17,82),(8,66)]
        cel.polygon(outline, 'skinShade', 'skinShade', 2)
        cel.oval((12,20,91,93), 'skin')
        cel.oval((26,37,79,75), 'skinLight')
        cel.polygon([(8,38),(18,22),(32,13),(51,10),(72,13),(86,23),(93,38),(89,49),
                     (78,43),(64,37),(52,37),(40,39),(26,45),(14,53)], 'hair')
        eyes, center = (38, 62), 51
        cel.line([(16,46),(31,40),(48,38),(65,39),(85,44)], 'jade', 6)
        jewel(cel, 51, 38, 10)
    for x in eyes:
        cel.line([(x-9,54),(x-3,50),(x+7,54)], 'hairDark', 4)
        if phase == 4:
            cel.line([(x-8,64),(x-1,61),(x+7,64)], 'ink', 3)
        else:
            cel.oval((x-8,57,x+9,75), 'eyeWhite', 'ink', 2)
            cel.oval((x-3,58,x+6,74), 'iris', 'hairDark', 1)
            cel.oval((x+1,58,x+4,61), 'eyeCatch')
    cel.line([(center-3,76),(center,77),(center+4,75)], 'skinShade', 2)
    cel.polygon([(center-9,82),(center-1,80),(center+9,81),(center+5,88),(center,90),(center-5,88)], 'red', 'redDark', 1)
    cel.line([(center-6,81),(center+5,82)], 'eyeWhite', 2)


def guarded_hilt(cel, x, y, swing, side):
    # The native coat window has no independent weapon slot, so the held
    # position uses the small gilt guard, handle and tassel inside the cuff.
    cel.line([(x+side*3,y-9),(x,y),(x-side*4,y+11)], 'boot', 6)
    cel.line([(x-side*2,y+6),(x-side*11,y+16),(x-side*17,y+22)], 'bladeShadow', 6)
    cel.line([(x-side*4,y+8),(x-side*11,y+18)], 'blade', 3)
    cel.oval((x-6,y-4,x+6,y+8), 'gold', 'goldDark', 2)
    cel.oval((x-2,y-1,x+2,y+4), 'jadeLight')
    cel.line([(x+side*3,y+3),(x+side*5+swing,y+15)], 'red', 3)


def coat(cel, direction, sway):
    side, back = direction == 'right', direction == 'up'
    cel.polygon([(22,12),(37,6),(66,6),(81,14),(92,29),(94,46),(80,58),(89+sway,80),(85+sway,94),
                 (57+sway,98),(26+sway,97),(12+sway,87),(19,58),(8,50),(6,34)], 'jade', 'jadeDark', 5)
    for anchor in (38,62):
        cel.polygon([(anchor-7,79),(anchor+8,78),(anchor+10,99),(anchor-8,99)], 'boot')
    cel.polygon([(17,29),(34,18),(41,31),(37,49),(28,63),(14,62),(10,47)], 'silkShade', 'goldDark', 2)
    cel.polygon([(67,24),(82,24),(92,39),(89,53),(79,62),(73,51)], 'silkShade', 'goldDark', 2)
    cloud(cel, 26, 18, .78)
    cloud(cel, 76, 17, .79)
    cel.polygon([(30,39),(49,32),(68,36),(78,52),(71,63),(53,71),(31,62),(25,51)], 'jade', 'goldDark', 4)
    cel.line([(29,43),(45,36),(63,37),(74,47)], 'goldLight', 4)
    if back:
        cel.line([(40,40),(50,47),(58,62)], 'gold', 5)
        cel.line([(64,38),(57,47),(49,63)], 'goldDark', 5)
    else:
        cloud(cel, 51 if not side else 58, 50, .76)
        if not side:
            guarded_hilt(cel, 19, 54, sway * .4, -1)
        guarded_hilt(cel, 82, 58, sway * .5, 1)
    cel.polygon([(28,64),(50,63),(58+sway,87),(46+sway,92),(25+sway,87),(15+sway,81)], 'jade', 'goldDark', 3)
    cel.polygon([(56,63),(76,61),(86+sway,83),(77+sway,92),(60+sway,89)], 'jade', 'goldDark', 3)
    cel.line([(15+sway,81),(25+sway,89),(48+sway,93)], 'goldLight', 5)
    cel.line([(63+sway,90),(77+sway,91),(85+sway,84)], 'goldLight', 5)
    cel.line([(25,60),(45,58),(75,61)], 'redDark', 8)
    cel.line([(26,58),(46,56),(75,60)], 'red', 4)
    knot = 51 if back else 59
    cel.polygon([(knot-6,56),(knot+3,56),(knot+9,65),(knot+14+sway,89),(knot+9+sway,93),(knot+1+sway,80),
                 (knot-4,68),(knot-12,65)], 'red', 'redDark', 2)
    cel.line([(knot+1,63),(knot+5+sway,76),(knot+10+sway,87)], 'redLight', 3)


def boots(cel, direction, phase):
    travel = STEP[phase] * 16
    profile = direction == 'right'
    for i, (center, rise) in enumerate(((27, -travel), (69 if profile else 73, travel))):
        x = center + abs(travel) * (-.21 if i == 0 else .17)
        y, toe = -max(0, rise) * 1.08, 25 if profile else 18
        cel.polygon([(x-15,20+y),(x+13,18+y),(x+16,46+y),(x+toe,59+y),(x+toe,78+y),
                     (x+toe-5,92+y),(x-14,91+y),(x-18,78+y),(x-16,47+y)], 'boot', 'ink', 4)
        cel.line([(x-13,34+y),(x+13,33+y)], 'gold', 7)
        cloud(cel, x+3, 61+y, .58)
        cel.line([(x-15,80+y),(x-6,88+y),(x+toe-4,87+y),(x+toe,79+y)], 'sole', 8)
        cel.line([(x-10,83+y),(x+toe-4,83+y)], 'goldLight', 3)


def draw(part, direction, phase, colors):
    cel = Cel(colors)
    facing = 'right' if direction == 'left' else direction
    sway = 6 * STEP[phase]
    if part == 'hair':
        hair(cel, facing, sway)
    elif part == 'cap':
        crown(cel, facing, sway)
    elif part == 'face':
        face(cel, facing, phase)
    elif part == 'cloth':
        coat(cel, facing, sway)
    elif part == 'leg':
        boots(cel, facing, phase)
    else:
        raise ValueError(f'Unexpected Hu Sanniang asset layer: {part}')
    return ImageOps.mirror(cel.image) if direction == 'left' else cel.image
