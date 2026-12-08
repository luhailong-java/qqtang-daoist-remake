"""Paint side and rear fittings for nine original collection headpieces."""

from pathlib import Path
import runpy

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps


PILOT = Path(__file__).resolve().parents[1]
TOOLS = runpy.run_path(str(PILOT / 'spring-native-caps-direction-followup-v1/paint_views.py'))
CORE = TOOLS['CORE']
plate, piece, trim, arc = (CORE[k] for k in ('painted_panel', 'crop_piece', 'trim', 'channel_outline'))
feather = TOOLS['feathered']


def blank(front):
    return Image.new('RGBA', front.size)


def details(art, front, parts):
    for source, target, mirrored in parts:
        piece(art, front, source, target, mirrored)


def eyeholes(front, holes):
    panel = front.copy()
    matte = Image.new('L', front.size)
    pen = ImageDraw.Draw(matte)
    for opening in holes:
        pen.polygon([(x * 3, y * 3) for x, y in opening], fill=255)
    panel.putalpha(ImageChops.subtract(front.getchannel('A'), matte.filter(ImageFilter.GaussianBlur(1.25))))
    return panel


def shaded(art, gain):
    alpha = art.getchannel('A')
    result = art.convert('RGB').point(lambda value: round(value * gain)).convert('RGBA')
    result.putalpha(alpha)
    return result


def blossom_mask(front):
    south = eyeholes(front, (
        ((24, 63), (28, 63), (35, 63), (41, 65), (43, 69), (38, 68), (32, 68), (28, 66)),
        ((57, 69), (60, 65), (65, 63), (72, 63), (76, 62), (73, 66), (68, 68), (63, 68)),
    ))
    side = blank(front)
    plate(side, front, (53, 74, 62, 85), (10, 19, 93, 95),
          [(3, 30), (15, 14), (45, 0), (77, 12), (94, 30), (96, 55),
           (84, 73), (67, 88), (54, 95), (38, 88), (20, 69), (9, 53)])
    details(side, front, [
        ((31, 0, 72, 41), (34, 0, 89, 38), False),
        ((2, 31, 22, 78), (8, 24, 38, 72), False),
        ((5, 72, 24, 100), (18, 66, 37, 99), False),
        ((64, 48, 78, 62), (61, 47, 85, 61), False),
    ])
    side = eyeholes(side, (((63, 61), (75, 60), (86, 61), (82, 67), (69, 70)),))
    rear = blank(front)
    plate(rear, front, (20, 42, 29, 55), (6, 12, 94, 79),
          [(0, 41), (12, 17), (33, 0), (67, 1), (88, 18), (100, 39),
           (95, 59), (78, 68), (63, 56), (37, 56), (17, 69), (5, 59)])
    details(rear, front, [
        ((34, 0, 65, 36), (34, 0, 66, 32), False),
        ((2, 42, 23, 79), (0, 24, 27, 71), True),
        ((76, 41, 98, 79), (73, 24, 100, 71), True),
        ((5, 73, 23, 99), (11, 62, 30, 99), True),
        ((77, 73, 95, 99), (70, 62, 89, 99), True),
    ])
    arc(rear, (18, 30, 82, 70), '#d79e4b', 2, (193, 347))
    return side, rear, south, 'Cut mask sockets, a single profile eye opening, and a rear gold wreath with hanging silk'


def velvet_wing(front):
    side = blank(front)
    plate(side, front, (62, 24, 73, 37), (5, 9, 95, 64),
          [(0, 45), (12, 20), (34, 4), (60, 1), (83, 17), (98, 35), (99, 57),
           (82, 80), (64, 74), (36, 85), (14, 83), (0, 65)])
    details(side, front, [
        ((1, 0, 44, 51), (3, 0, 63, 62), True),
        ((45, 8, 57, 37), (68, 16, 89, 46), False),
        ((10, 37, 25, 99), (25, 45, 43, 99), False),
        ((74, 36, 90, 68), (45, 31, 64, 64), True),
    ])
    rear = blank(front)
    plate(rear, front, (61, 29, 68, 38), (5, 8, 95, 69),
          [(0, 37), (17, 12), (36, 3), (62, 0), (85, 14), (100, 37), (91, 56),
           (67, 49), (50, 43), (31, 51), (10, 58)])
    arc(rear, (13, 14, 87, 55), '#d59e52', 2, (194, 348))
    details(rear, front, [
        ((14, 50, 23, 99), (7, 42, 23, 97), False),
        ((80, 50, 90, 99), (77, 42, 94, 97), False),
        ((32, 17, 43, 32), (41, 20, 58, 33), True),
    ])
    return side, rear, front, 'One near tassel and emerald profile piece, with a narrow velvet bridge and open rear nape'


def paladin(front):
    side = blank(front)
    plate(side, front, (30, 26, 40, 46), (5, 6, 98, 94))
    details(side, front, [
        ((37, 0, 66, 44), (43, 0, 73, 54), False),
        ((0, 41, 29, 89), (8, 36, 43, 91), False),
        ((65, 53, 88, 99), (64, 49, 96, 98), True),
    ])
    feather(side, front, (43, 25, 59, 52), (66, 26, 84, 53), True)
    rear = blank(front)
    plate(rear, front, (37, 22, 51, 38), (5, 10, 96, 99))
    details(rear, front, [
        ((36, 0, 65, 24), (37, 0, 64, 26), True),
        ((2, 47, 27, 84), (0, 41, 29, 88), True),
        ((73, 44, 99, 88), (72, 41, 100, 88), True),
    ])
    arc(rear, (13, 45, 87, 88), '#9b6737', 2, (4, 173))
    arc(rear, (18, 44, 83, 83), '#dfb568', 2, (8, 165))
    return side, rear, front, 'Raised near cheek spiral, a staggered gold profile brow, and a riveted rounded rear dome'


def guardian_mask(front):
    side = blank(front)
    plate(side, front, (21, 31, 38, 51), (10, 15, 94, 91))
    details(side, front, [
        ((0, 0, 40, 48), (5, 0, 53, 51), False),
        ((5, 61, 25, 100), (13, 56, 35, 99), False),
        ((38, 51, 64, 89), (64, 52, 96, 92), False),
        ((51, 48, 71, 66), (57, 43, 80, 65), False),
    ])
    feather(side, front, (36, 35, 60, 53), (63, 31, 87, 51), False)
    rear = blank(front)
    plate(rear, front, (22, 20, 35, 38), (7, 18, 94, 91))
    details(rear, front, [
        ((0, 0, 39, 47), (0, 0, 41, 52), True),
        ((60, 0, 100, 46), (60, 0, 100, 51), True),
        ((3, 66, 24, 99), (6, 59, 27, 100), True),
        ((78, 66, 98, 99), (73, 59, 96, 100), True),
        ((31, 16, 42, 30), (43, 23, 57, 42), True),
    ])
    arc(rear, (12, 45, 88, 85), '#b56135', 2, (5, 170))
    return side, rear, front, 'Near-eye sculpture and far lappet in profile, with gold horn backs and a rear tie without face jewels'


def ember_mask(front):
    south = eyeholes(front, (
        ((13, 56), (21, 57), (31, 59), (42, 63), (39, 66), (33, 65), (23, 62), (17, 60)),
        ((59, 63), (71, 59), (82, 56), (88, 56), (84, 61), (77, 64), (66, 66), (61, 66)),
    ))
    side = blank(front)
    plate(side, front, (46, 13, 56, 25), (8, 9, 93, 96))
    side = shaded(side, .83)
    details(side, front, [
        ((0, 0, 27, 32), (24, 0, 55, 41), False),
        ((1, 43, 17, 85), (14, 39, 39, 84), False),
    ])
    feather(side, front, (61, 43, 87, 98), (58, 37, 98, 100), True)
    feather(side, front, (42, 35, 66, 57), (58, 31, 81, 55))
    side = eyeholes(side, (((64, 57), (78, 55), (89, 58), (82, 63), (71, 64)),))
    rear = blank(front)
    plate(rear, front, (44, 15, 54, 26), (6, 11, 96, 98))
    rear = shaded(rear, .72)
    details(rear, front, [
        ((0, 0, 27, 32), (3, 1, 31, 40), True),
        ((75, 0, 99, 31), (67, 1, 98, 40), True),
        ((0, 44, 15, 80), (0, 41, 22, 83), True),
        ((86, 44, 99, 80), (78, 41, 100, 83), True),
    ])
    arc(rear, (15, 26, 86, 75), '#b44032', 2, (11, 169))
    arc(rear, (29, 12, 73, 74), '#754834', 1, (195, 343))
    return side, rear, south, 'Slit eye sockets, a side horn and cheek, and dark rear metal edged with red piping'


def violet_mask(front):
    side = blank(front)
    plate(side, front, (42, 14, 59, 33), (7, 12, 92, 96))
    details(side, front, [
        ((12, 0, 32, 43), (25, 0, 51, 51), False),
        ((1, 43, 24, 85), (6, 39, 40, 87), False),
        ((55, 57, 84, 97), (60, 47, 98, 98), False),
    ])
    feather(side, front, (35, 38, 55, 63), (46, 32, 68, 55), True)
    rear = blank(front)
    plate(rear, front, (35, 15, 60, 35), (6, 9, 95, 97))
    details(rear, front, [
        ((10, 0, 33, 41), (5, 0, 35, 51), True),
        ((66, 0, 89, 43), (66, 0, 96, 50), True),
        ((1, 45, 23, 85), (0, 42, 31, 88), True),
        ((77, 44, 99, 85), (70, 42, 100, 89), True),
    ])
    arc(rear, (18, 37, 82, 82), '#6e426f', 2, (8, 171))
    return side, rear, front, 'One projecting horn and cheek in profile, with a violet rear shell and reversed gold attachments'


def frost_helm(front):
    side = blank(front)
    plate(side, front, (39, 14, 57, 32), (6, 11, 97, 96))
    details(side, front, [
        ((23, 0, 49, 46), (37, 0, 62, 55), False),
        ((0, 22, 25, 55), (18, 11, 46, 57), False),
        ((6, 51, 29, 95), (14, 39, 41, 96), False),
        ((57, 54, 86, 100), (65, 44, 98, 99), False),
    ])
    feather(side, front, (41, 43, 56, 59), (63, 29, 82, 54), True)
    rear = blank(front)
    plate(rear, front, (34, 17, 63, 35), (7, 8, 94, 96))
    details(rear, front, [
        ((20, 0, 38, 40), (12, 0, 35, 50), True),
        ((63, 0, 80, 39), (65, 1, 88, 50), True),
        ((5, 53, 23, 92), (0, 43, 31, 88), True),
        ((77, 52, 95, 94), (70, 42, 100, 89), True),
        ((35, 7, 63, 30), (39, 6, 61, 45), True),
    ])
    arc(rear, (17, 39, 87, 90), '#829bd0', 2, (12, 169))
    return side, rear, front, 'Layered chevron in profile and a blue-steel back under the gold finials'


def bone_mask(front):
    south = eyeholes(front, (
        ((26, 56), (33, 55), (39, 57), (42, 61), (41, 66), (36, 70), (31, 68), (28, 65)),
        ((59, 61), (63, 57), (69, 55), (74, 56), (73, 63), (70, 67), (65, 70), (60, 66)),
    ))
    side = blank(front)
    plate(side, front, (15, 31, 24, 41), (8, 19, 92, 89),
          [(0, 41), (12, 16), (32, 4), (53, 5), (67, 22), (97, 31),
           (100, 60), (93, 88), (69, 98), (35, 93), (9, 79)])
    plate(side, front, (50, 22, 66, 34), (53, 23, 93, 96),
          [(13, 15), (31, 0), (62, 4), (87, 22), (99, 43), (92, 68), (68, 83),
           (60, 99), (42, 92), (29, 74), (4, 60)])
    details(side, front, [
        ((0, 0, 29, 58), (11, 0, 50, 66), False),
        ((15, 42, 30, 66), (30, 46, 48, 71), False),
        ((61, 68, 83, 99), (65, 64, 95, 99), False),
        ((39, 31, 59, 51), (64, 25, 84, 54), False),
    ])
    side = eyeholes(side, (((67, 55), (78, 53), (87, 57), (84, 65), (73, 68), (67, 63)),))
    rear = blank(front)
    plate(rear, front, (13, 31, 25, 43), (4, 18, 97, 94),
          [(0, 40), (18, 17), (38, 8), (58, 5), (81, 14), (100, 37),
           (97, 65), (79, 75), (55, 73), (39, 69), (15, 77), (0, 60)])
    details(rear, front, [
        ((0, 0, 28, 52), (0, 1, 32, 59), False),
        ((72, 0, 99, 52), (67, 1, 100, 58), False),
        ((7, 39, 20, 67), (9, 46, 25, 71), True),
        ((80, 41, 93, 68), (76, 46, 93, 71), True),
    ])
    arc(rear, (14, 29, 87, 76), '#a77a50', 2, (10, 169))
    return side, rear, south, 'Recessed eye sockets, an angled ivory fang, and a dark rear harness with separate horn attachments'


def spirit_helm(front):
    side = blank(front)
    plate(side, front, (45, 17, 56, 35), (6, 9, 96, 95))
    details(side, front, [
        ((30, 0, 56, 49), (36, 0, 67, 57), True),
        ((1, 21, 29, 65), (11, 26, 47, 81), False),
        ((58, 53, 88, 99), (62, 48, 97, 99), False),
    ])
    feather(side, front, (25, 32, 37, 64), (56, 28, 75, 57), False)
    rear = blank(front)
    plate(rear, front, (45, 14, 58, 29), (3, 9, 98, 97))
    details(rear, front, [
        ((21, 1, 47, 31), (11, 0, 37, 41), True),
        ((60, 2, 85, 33), (65, 0, 93, 41), True),
        ((0, 45, 23, 90), (0, 40, 24, 93), True),
        ((77, 43, 99, 89), (77, 40, 100, 93), True),
        ((42, 12, 58, 29), (39, 17, 63, 58), True),
    ])
    arc(rear, (18, 48, 83, 91), '#a5adcf', 2, (12, 172))
    return side, rear, front, 'A swept cheek guard and near crimson inset over a layered steel nape with separate raised fins'


PAINT = {438: blossom_mask, 1192: velvet_wing, 2344: paladin, 2881: guardian_mask,
         2980: ember_mask, 4038: violet_mask, 4242: frost_helm, 4457: bone_mask, 4552: spirit_helm}


def directions(item, image):
    master = image.convert('RGBa').resize((300, 300), Image.Resampling.LANCZOS).convert('RGBA')
    side, rear, front, description = PAINT[item](master)
    east = trim(side)
    return [east, trim(rear), ImageOps.mirror(east), trim(front)], description
