"""Paint independently turned views for eight original caps and an embroidered crown."""

from pathlib import Path
import runpy

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps


PILOT = Path(__file__).resolve().parents[1]
OLD = runpy.run_path(str(PILOT / 'spring-native-caps-direction-masks-v1/paint_views.py'))
plate, piece, trim, arc, blank, details, feather, eyeholes = (OLD[k] for k in
    ('plate', 'piece', 'trim', 'arc', 'blank', 'details', 'feather', 'eyeholes'))


def glass_shell(art, bounds):
    rim = ImageDraw.Draw(art)
    x0, y0, x1, y1 = (x * 3 for x in bounds)
    rim.ellipse((x0, y0, x1, y1), fill=(102, 181, 182, 16), outline=(214, 236, 225, 213), width=15)
    rim.arc((x0 + 10, y0 + 10, x1 - 10, y1 - 10), 199, 323, fill=(226, 246, 236, 211), width=11)
    rim.arc((x0 + 11, y0 + 11, x1 - 11, y1 - 11), 34, 148, fill=(124, 178, 168, 183), width=12)
    rim.arc((x0 + 23, y0 + 21, x1 - 21, y1 - 22), 184, 248, fill=(205, 236, 226, 144), width=5)


def orbital(front):
    south = front.copy()
    opening = Image.new('L', front.size)
    ImageDraw.Draw(opening).ellipse((33, 46, 260, 267), fill=255)
    south.putalpha(ImageChops.subtract(south.getchannel('A'), opening.filter(ImageFilter.GaussianBlur(3.0))))
    glass_shell(south, (3, 2, 96, 91))
    details(south, front, [
        ((83, 49, 100, 77), (83, 47, 100, 77), False),
        ((24, 85, 77, 99), (22, 87, 77, 100), False),
    ])
    east = blank(front)
    glass_shell(east, (4, 2, 96, 91))
    details(east, front, [
        ((85, 48, 100, 80), (19, 43, 45, 81), True),
        ((24, 85, 77, 99), (23, 85, 84, 100), False),
    ])
    rear = blank(front)
    plate(rear, front, (15, 10, 29, 21), (4, 2, 96, 95))
    reinforcement = blank(front)
    glass_shell(reinforcement, (4, 3, 96, 92))
    rear.alpha_composite(reinforcement)
    details(rear, front, [
        ((25, 85, 76, 100), (11, 83, 89, 100), True),
        ((85, 50, 100, 76), (3, 46, 22, 79), True),
        ((85, 50, 100, 76), (78, 46, 96, 79), False),
    ])
    arc(rear, (18, 31, 82, 84), '#78a69e', 2, (6, 175))
    return east, rear, south, 'A clear wearable visor replaces the drawn occupant, with a near ear seal and opaque rear life-support shell'


def wolf(front):
    side = front.copy()
    south = blank(front)
    plate(south, front, (31, 35, 46, 45), (7, 21, 94, 94))
    details(south, front, [
        ((13, 0, 48, 39), (7, 0, 45, 45), False),
        ((13, 0, 48, 39), (55, 0, 93, 45), True),
        ((39, 52, 70, 88), (13, 46, 46, 88), False),
        ((39, 52, 70, 88), (54, 46, 87, 88), True),
        ((58, 29, 78, 43), (39, 22, 61, 47), False),
    ])
    feather(south, front, (45, 39, 62, 59), (27, 47, 45, 65))
    feather(south, front, (45, 39, 62, 59), (55, 47, 73, 65), True)
    feather(south, front, (85, 53, 100, 75), (40, 65, 61, 86))
    rear = blank(front)
    plate(rear, front, (23, 28, 35, 47), (7, 19, 93, 98))
    plate(rear, front, (21, 14, 29, 23), (12, 0, 43, 47),
          [(14, 0), (36, 6), (65, 37), (97, 80), (85, 99), (23, 95), (2, 72)])
    plate(rear, front, (63, 5, 75, 21), (57, 0, 90, 47),
          [(89, 0), (68, 6), (39, 37), (9, 79), (18, 97), (82, 95), (99, 72)])
    feather(rear, front, (2, 37, 24, 66), (3, 41, 30, 83))
    feather(rear, front, (2, 37, 24, 66), (71, 41, 98, 83), True)
    arc(rear, (23, 32, 77, 90), '#76618e', 2, (14, 162))
    return side, rear, south, 'The original pointed muzzle stays in profile, with a centered snout in front and layered purple fur behind'


def lacquer_half(front):
    south = eyeholes(front, (((62, 67), (68, 62), (75, 61), (80, 63), (74, 69), (65, 73)),))
    side = blank(front)
    plate(side, front, (26, 35, 38, 52), (3, 5, 89, 91))
    details(side, front, [
        ((0, 2, 60, 86), (2, 0, 74, 92), True),
        ((20, 69, 46, 100), (10, 71, 37, 100), False),
        ((73, 34, 100, 77), (70, 28, 99, 66), False),
    ])
    feather(side, front, (62, 52, 89, 90), (63, 48, 92, 94))
    side = eyeholes(side, (((69, 61), (79, 54), (88, 59), (81, 65), (73, 70)),))
    rear = blank(front)
    plate(rear, front, (22, 31, 35, 48), (8, 12, 95, 86))
    details(rear, front, [
        ((0, 0, 57, 77), (2, 0, 65, 93), False),
        ((10, 32, 44, 91), (56, 11, 98, 86), True),
        ((18, 69, 43, 100), (65, 66, 88, 100), True),
        ((66, 14, 82, 30), (80, 12, 99, 33), False),
    ])
    return side, rear, south, 'An exposed asymmetric eye opening, a narrow lacquered cheek plate, and copper locks without a rear mask'


def paper(front):
    side = blank(front)
    rear = blank(front)
    outline = [(9, 3), (84, 0), (100, 18), (99, 93), (86, 86), (76, 100),
               (64, 91), (49, 100), (37, 93), (25, 99), (9, 89), (0, 97), (0, 25)]
    plate(side, front, (22, 19, 44, 31), (8, 4, 91, 99), outline)
    plate(rear, front, (30, 20, 58, 31), (3, 0, 97, 98), outline)
    for art, crease in ((side, 71), (rear, 24)):
        d = ImageDraw.Draw(art)
        d.line([(18, 60), (3 * crease, 57), (273, 62)], width=6, fill='#b88b52')
        d.line([(3 * crease, 70), (3 * (crease + 1), 220), (3 * crease, 279)], width=4, fill='#c4a26b')
        d.line([(21, 62), (3 * crease, 62), (269, 67)], width=3, fill='#e9cc99')
    feather(side, front, (76, 46, 99, 76), (63, 45, 95, 73))
    return side, rear, front, 'Folded paper side and rear creases, retaining the green seal on the near side without a second face'


def dragon(front):
    side = blank(front)
    plate(side, front, (30, 31, 40, 47), (5, 10, 94, 97))
    details(side, front, [
        ((0, 0, 28, 48), (20, 0, 52, 58), False),
        ((3, 51, 22, 81), (10, 42, 35, 80), False),
        ((34, 5, 59, 47), (54, 5, 80, 53), False),
    ])
    feather(side, front, (60, 51, 92, 98), (54, 38, 99, 100), True)
    rear = blank(front)
    plate(rear, front, (25, 31, 39, 43), (7, 12, 93, 95))
    rear = OLD['shaded'](rear, .83)
    details(rear, front, [
        ((0, 0, 28, 46), (1, 0, 32, 53), True),
        ((71, 0, 100, 47), (68, 0, 99, 53), True),
        ((2, 50, 22, 87), (4, 42, 32, 86), True),
        ((76, 51, 98, 87), (68, 42, 97, 86), True),
    ])
    feather(rear, front, (38, 14, 62, 34), (32, 22, 68, 73), True)
    arc(rear, (16, 31, 84, 88), '#a76e51', 2, (9, 169))
    arc(rear, (34, 19, 67, 69), '#a47f69', 1, (195, 340))
    return side, rear, front, 'Near gold horn and silver cheek assembly, with layered silver-red infill and separated horn mounts behind'


def pumpkin(front):
    side = blank(front)
    plate(side, front, (7, 51, 21, 64), (2, 34, 97, 99))
    rear = blank(front)
    plate(rear, front, (7, 48, 17, 59), (1, 32, 99, 98))
    feather(rear, front, (23, 42, 40, 55), (12, 34, 88, 96))
    for target, mirror in ((side, False), (rear, True)):
        details(target, front, [
            ((13, 0, 91, 48), (9, 0, 96, 51), mirror),
        ])
        feather(target, front, (1, 56, 14, 84), (3, 53, 21, 91), mirror)
        feather(target, front, (86, 50, 98, 80), (79, 51, 97, 89), mirror)
        for x in (20, 38, 58, 76):
            arc(target, (x - 6, 43, x + 17, 96), '#cc6f26', 1, (282, 82))
    feather(side, front, (53, 52, 78, 83), (60, 56, 94, 86))
    return side, rear, front, 'One carved eye in profile and a ribbed pumpkin back underneath a reversed blue brim'


def tiger(front):
    side = blank(front)
    plate(side, front, (29, 32, 44, 43), (7, 17, 95, 98))
    details(side, front, [
        ((62, 3, 89, 43), (34, 0, 73, 51), False),
        ((7, 7, 54, 47), (24, 7, 73, 56), True),
    ])
    feather(side, front, (53, 53, 93, 91), (56, 47, 100, 98))
    feather(side, front, (0, 52, 23, 88), (4, 39, 33, 94), True)
    rear = blank(front)
    plate(rear, front, (35, 29, 48, 43), (7, 16, 96, 98))
    details(rear, front, [
        ((0, 4, 28, 40), (4, 0, 34, 46), True),
        ((67, 6, 98, 43), (66, 0, 97, 46), True),
        ((7, 5, 47, 44), (53, 7, 95, 52), True),
    ])
    for y in (43, 61, 79):
        arc(rear, (17, y - 14, 82, y + 7), '#93502d', 2, (14, 168))
    return side, rear, front, 'A green ribbon over one orange ear, one muzzle profile, and a striped rear fur shell with leaf accent'


def midnight_bear(front):
    side = blank(front)
    plate(side, front, (42, 27, 65, 46), (5, 16, 95, 99))
    details(side, front, [
        ((0, 0, 37, 41), (23, 0, 63, 49), False),
        ((1, 27, 24, 58), (21, 34, 46, 65), False),
    ])
    feather(side, front, (54, 49, 86, 76), (61, 43, 94, 74))
    feather(side, front, (36, 66, 66, 96), (63, 65, 98, 99))
    rear = blank(front)
    plate(rear, front, (41, 29, 63, 45), (5, 15, 95, 99))
    plate(rear, front, (11, 11, 25, 18), (4, 1, 37, 47))
    plate(rear, front, (69, 12, 80, 21), (63, 1, 96, 46))
    details(rear, front, [
        ((1, 26, 21, 55), (10, 28, 34, 62), True),
        ((77, 26, 99, 54), (66, 29, 92, 62), True),
    ])
    arc(rear, (22, 32, 78, 91), '#565c79', 1, (23, 166))
    return side, rear, front, 'One amber eye and near rounded cheek, dark rear fur, and opposite sides of the two green clasps'


PAINT = {1303: orbital, 2126: wolf, 2265: lacquer_half, 4072: paper,
         4180: dragon, 4195: pumpkin, 4201: tiger, 4413: midnight_bear}


def directions(item, art):
    master = art.convert('RGBa').resize((300, 300), Image.Resampling.LANCZOS).convert('RGBA')
    side, rear, front, description = PAINT[item](master)
    right = trim(side)
    return [right, trim(rear), ImageOps.mirror(right), trim(front)], description
