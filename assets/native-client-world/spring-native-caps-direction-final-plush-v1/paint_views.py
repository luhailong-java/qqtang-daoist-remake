"""Project the final paired plush and sculpted caps from their exact original paintings."""

from pathlib import Path
import runpy

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps


WORLD = Path(__file__).resolve().parents[1]
PAINT = runpy.run_path(str(WORLD / 'spring-native-caps-direction-masks-v1/paint_views.py'))
plate, piece, trim, seam, details, blank, feather = (PAINT[k] for k in
    ('plate', 'piece', 'trim', 'arc', 'details', 'blank', 'feather'))


def twins(front):
    side = blank(front)
    plate(side, front, (66, 16, 84, 27), (8, 3, 77, 69))
    details(side, front, [
        ((50, 0, 100, 76), (33, 5, 98, 77), False),
        ((64, 73, 95, 100), (58, 72, 96, 100), False),
        ((8, 2, 27, 30), (5, 1, 30, 48), True),
        ((4, 74, 19, 94), (15, 60, 34, 87), True),
    ])
    rear = blank(front)
    plate(rear, front, (26, 11, 41, 31), (0, 0, 57, 80))
    plate(rear, front, (66, 14, 85, 29), (43, 5, 100, 80))
    for x in (23, 76):
        seam(rear, (x - 19, 13, x + 17, 76), '#963936', 2, (31, 143))
    details(rear, front, [
        ((14, 38, 42, 48), (1, 50, 44, 66), True),
        ((60, 41, 87, 50), (55, 52, 100, 68), True),
        ((7, 73, 29, 100), (0, 66, 26, 100), True),
        ((72, 76, 99, 100), (73, 66, 100, 100), True),
    ])
    return side, rear, front, 'One near face and one narrow far bonnet, with two closed velvet bonnets and jade pendants behind'


def fleur_helm(front):
    side = blank(front)
    plate(side, front, (31, 18, 42, 27), (5, 5, 96, 94),
          [(0, 50), (6, 29), (23, 13), (42, 5), (71, 4), (86, 14), (91, 32),
           (96, 48), (100, 63), (94, 74), (78, 86), (55, 98), (29, 96), (13, 79)])
    details(side, front, [
        ((17, 0, 56, 20), (18, 0, 79, 26), False),
    ])
    feather(side, front, (0, 24, 24, 76), (13, 24, 54, 81))
    feather(side, front, (67, 55, 96, 92), (65, 52, 100, 98))
    feather(side, front, (40, 21, 63, 55), (57, 26, 87, 58))
    rear = blank(front)
    plate(rear, front, (29, 18, 41, 26), (5, 6, 95, 96))
    details(rear, front, [
        ((15, 0, 56, 21), (13, 0, 56, 26), True),
        ((44, 0, 85, 21), (44, 0, 86, 26), True),
        ((2, 28, 25, 84), (1, 29, 28, 93), True),
        ((77, 26, 98, 84), (72, 29, 99, 93), True),
    ])
    seam(rear, (17, 31, 83, 84), '#aa835c', 2, (10, 170))
    seam(rear, (26, 24, 75, 69), '#70655a', 1, (198, 344))
    seam(rear, (23, 18, 77, 76), '#5b483d', 2, (44, 137))
    return side, rear, front, 'Side red jewel and ivory flower tip in front of a dark segmented rear shell'


def ape(front):
    side = blank(front)
    plate(side, front, (24, 31, 39, 45), (6, 13, 97, 98))
    details(side, front, [
        ((34, 0, 75, 40), (22, 0, 80, 53), False),
        ((0, 40, 21, 71), (23, 35, 49, 73), False),
        ((2, 64, 24, 100), (15, 61, 39, 100), False),
    ])
    feather(side, front, (51, 50, 90, 90), (54, 45, 98, 96))
    rear = blank(front)
    plate(rear, front, (29, 26, 39, 39), (7, 12, 96, 98))
    details(rear, front, [
        ((28, 0, 75, 39), (27, 0, 74, 44), True),
        ((0, 39, 21, 73), (0, 33, 22, 79), True),
        ((80, 39, 100, 74), (80, 34, 100, 79), True),
        ((1, 66, 20, 100), (77, 61, 99, 100), True),
    ])
    for y in (44, 62, 77):
        seam(rear, (24, y - 11, 75, y + 10), '#a36943', 2, (21, 151))
    return side, rear, front, 'One eye and angled muzzle in profile, with stacked brown tufts, ears, and a reversed clover clasp behind'


def sleepy_hood(front):
    side = blank(front)
    plate(side, front, (34, 13, 46, 24), (3, 3, 93, 98))
    details(side, front, [
        ((26, 3, 74, 40), (19, 0, 76, 43), True),
        ((0, 37, 22, 81), (34, 37, 59, 84), False),
        ((36, 25, 67, 64), (66, 27, 98, 62), False),
    ])
    feather(side, front, (52, 57, 89, 97), (56, 54, 97, 100))
    rear = blank(front)
    plate(rear, front, (43, 11, 61, 24), (3, 2, 97, 98))
    detail = ((0, 37, 23, 82), (70, 36, 96, 90), True)
    details(rear, front, [detail])
    seam(rear, (20, 24, 79, 91), '#717076', 1, (22, 166))
    seam(rear, (13, 15, 87, 88), '#514b52', 2, (194, 342))
    return side, rear, front, 'A protruding gold beak, one sleepy eye, and a quiet dark nape with the reversed ribbon clasp'


def teal_horns(front):
    side = blank(front)
    plate(side, front, (34, 24, 52, 38), (5, 18, 98, 98))
    details(side, front, [
        ((7, 0, 31, 46), (27, 0, 55, 53), False),
        ((2, 40, 22, 62), (13, 37, 43, 63), False),
        ((62, 36, 79, 54), (64, 34, 85, 56), False),
        ((20, 58, 36, 90), (50, 57, 80, 95), True),
        ((64, 57, 82, 91), (77, 53, 99, 95), False),
    ])
    opening = Image.new('L', front.size)
    ImageDraw.Draw(opening).rounded_rectangle((184, 178, 294, 288), radius=29, fill=255)
    side.putalpha(ImageChops.subtract(side.getchannel('A'), opening.filter(ImageFilter.GaussianBlur(2))))
    rear = blank(front)
    plate(rear, front, (31, 26, 53, 36), (6, 14, 94, 98))
    details(rear, front, [
        ((6, 0, 28, 45), (7, 0, 35, 54), True),
        ((70, 0, 94, 46), (66, 0, 95, 54), True),
        ((0, 42, 18, 63), (0, 38, 26, 65), True),
        ((83, 42, 99, 62), (74, 38, 100, 65), True),
        ((8, 56, 26, 94), (12, 55, 31, 92), True),
        ((76, 54, 94, 93), (69, 55, 89, 92), True),
    ])
    seam(rear, (22, 45, 78, 93), '#438b9a', 2, (16, 167))
    return side, rear, front, 'An open side jaw and one near horn, with reversed ivory mounts and blue embossed rear scales'


def ember_lion(front):
    side = blank(front)
    plate(side, front, (32, 22, 50, 44), (5, 7, 95, 95))
    details(side, front, [
        ((16, 5, 39, 48), (27, 2, 64, 60), False),
        ((4, 37, 24, 81), (9, 40, 38, 88), False),
        ((41, 33, 58, 57), (47, 25, 72, 60), False),
    ])
    feather(side, front, (58, 55, 85, 88), (61, 44, 99, 93), True)
    rear = blank(front)
    plate(rear, front, (40, 6, 58, 38), (5, 3, 96, 98))
    details(rear, front, [
        ((14, 5, 38, 45), (4, 2, 37, 54), True),
        ((60, 4, 86, 46), (63, 2, 96, 54), True),
        ((5, 28, 23, 85), (0, 31, 29, 93), True),
        ((78, 30, 96, 85), (71, 31, 100, 92), True),
    ])
    seam(rear, (19, 30, 80, 94), '#8c3327', 2, (9, 172))
    seam(rear, (27, 20, 73, 86), '#e16b46', 1, (14, 163))
    return side, rear, front, 'A single profile tusk and horn, with the two ivory attachments and stepped red armor behind'


def aureate(front):
    side = blank(front)
    plate(side, front, (29, 26, 44, 42), (7, 10, 97, 95))
    details(side, front, [
        ((32, 0, 65, 43), (37, 0, 73, 59), False),
        ((0, 43, 31, 92), (4, 37, 46, 94), False),
    ])
    feather(side, front, (47, 33, 60, 66), (60, 27, 79, 61), True)
    feather(side, front, (57, 53, 86, 88), (56, 54, 98, 92), False)
    rear = blank(front)
    plate(rear, front, (32, 27, 46, 41), (5, 12, 94, 96))
    details(rear, front, [
        ((32, 0, 65, 38), (33, 0, 68, 48), True),
        ((0, 45, 28, 94), (0, 34, 31, 94), True),
        ((73, 45, 100, 96), (69, 34, 100, 94), True),
    ])
    seam(rear, (20, 42, 81, 86), '#986235', 2, (9, 168))
    seam(rear, (25, 24, 74, 76), '#e1b669', 1, (194, 352))
    return side, rear, front, 'Separate carved side curls, a narrow cheek and a closed gold back plate below the central crest'


SUBJECTS = {1728: twins, 2245: fleur_helm, 2471: ape, 4416: sleepy_hood, 4495: teal_horns,
            4633: ember_lion, 4675: aureate}


def directions(item, original):
    source = original.convert('RGBa').resize((300, 300), Image.Resampling.LANCZOS).convert('RGBA')
    side, rear, front, projection = SUBJECTS[item](source)
    side = trim(side)
    return [side, trim(rear), ImageOps.mirror(side), trim(front)], projection
