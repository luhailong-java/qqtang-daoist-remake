"""Project three original carnival hoods, masks and crowns onto the native turns."""

from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageOps


WORLD = Path(__file__).resolve().parents[1]
PAINT = runpy.run_path(str(WORLD / 'spring-native-caps-direction-masks-v1/paint_views.py'))
plate, piece, trim, arc, details, blank, feather = (PAINT[k] for k in
    ('plate', 'piece', 'trim', 'arc', 'details', 'blank', 'feather'))


def silver_automaton(front):
    side = blank(front)
    plate(side, front, (12, 69, 25, 82), (7, 11, 89, 96))
    feather(side, front, (40, 0, 59, 37), (52, 0, 72, 48))
    feather(side, front, (0, 22, 25, 79), (10, 24, 45, 91))
    feather(side, front, (50, 35, 84, 64), (44, 27, 96, 67))
    feather(side, front, (56, 64, 87, 94), (61, 59, 100, 96))
    rear = blank(front)
    plate(rear, front, (65, 15, 73, 21), (5, 6, 95, 98))
    feather(rear, front, (0, 38, 22, 81), (0, 41, 25, 89), True)
    feather(rear, front, (77, 37, 98, 82), (75, 41, 100, 89), True)
    feather(rear, front, (42, 2, 58, 30), (38, 0, 62, 52))
    arc(rear, (21, 28, 79, 83), '#a9bfc0', 3, (5, 175))
    arc(rear, (17, 26, 81, 87), '#5c777a', 2, (3, 170))
    return side, rear, front, 'Single red profile eye, teal side mount, and silver rear plate with blue vent'


def breathing_mask(front):
    side = blank(front)
    plate(side, front, (58, 12, 69, 25), (5, 0, 96, 94))
    arc(side, (13, 10, 91, 78), '#6f6762', 2, (111, 260))
    feather(side, front, (74, 28, 98, 66), (19, 26, 54, 72))
    feather(side, front, (48, 41, 82, 72), (48, 34, 100, 78))
    feather(side, front, (54, 71, 84, 96), (60, 64, 99, 98))
    rear = blank(front)
    plate(rear, front, (48, 11, 62, 24), (5, 0, 95, 95))
    hardware = ImageDraw.Draw(rear)
    hardware.rounded_rectangle((37, 135, 263, 180), radius=17, fill='#63574f', outline='#ae9880', width=5)
    hardware.rounded_rectangle((115, 136, 186, 182), radius=10, fill='#8e7662', outline='#c2ab83', width=4)
    hardware.line((111, 28, 106, 111), fill='#8f8377', width=3)
    hardware.line((190, 28, 196, 111), fill='#8f8377', width=3)
    feather(rear, front, (1, 37, 17, 69), (1, 39, 23, 83), True)
    feather(rear, front, (80, 28, 96, 66), (77, 39, 99, 83), True)
    return side, rear, front, 'Curved profile visor and breathing flange, with a metal rear strap and buckle'


def amethyst_count(front):
    side = blank(front)
    plate(side, front, (23, 23, 36, 36), (8, 9, 94, 95))
    details(side, front, [((20, 0, 72, 35), (15, 1, 84, 47), False)])
    feather(side, front, (54, 53, 87, 96), (55, 41, 98, 98))
    feather(side, front, (0, 56, 28, 88), (20, 43, 57, 86))
    feather(side, front, (47, 22, 70, 42), (56, 20, 86, 50))
    rear = blank(front)
    plate(rear, front, (45, 12, 57, 22), (5, 4, 95, 99))
    details(rear, front, [((22, 0, 86, 36), (14, 0, 99, 47), True)])
    feather(rear, front, (0, 56, 24, 88), (0, 53, 22, 88), True)
    feather(rear, front, (74, 56, 99, 88), (78, 53, 100, 88), True)
    feather(rear, front, (45, 21, 70, 43), (38, 44, 62, 71), True)
    arc(rear, (19, 22, 81, 96), '#645462', 2, (15, 168))
    arc(rear, (34, 13, 69, 90), '#5d4e60', 1, (16, 163))
    return side, rear, front, 'Single pointed ear and eye, swept plum curls, and a rear green and gold clasp'


SUBJECTS = {2479: silver_automaton, 4490: breathing_mask, 4632: amethyst_count}


def directions(item, original):
    front = original.convert('RGBa').resize((300, 300), Image.Resampling.LANCZOS).convert('RGBA')
    east, north, south, projection = SUBJECTS[item](front)
    east = trim(east)
    return (east, trim(north), ImageOps.mirror(east), trim(south)), projection
