"""Project six same-number shop paintings into separate cap views."""

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps


def trim(art):
    bounds = art.getchannel('A').point(lambda value: 255 if value >= 32 else 0).getbbox()
    if bounds is None:
        raise ValueError('A directional painting has no visible pixels')
    return art.crop(bounds)


def crop_piece(art, front, source, target, reflected=False):
    source = tuple(3 * n for n in source)
    x, y, right, bottom = (3 * n for n in target)
    piece = front.crop(source)
    if reflected:
        piece = ImageOps.mirror(piece)
    piece = piece.convert('RGBa').resize((right - x, bottom - y), Image.Resampling.LANCZOS).convert('RGBA')
    art.alpha_composite(piece, (x, y))


def layout(front, pieces):
    art = Image.new('RGBA', front.size)
    for source, target, reflected in pieces:
        crop_piece(art, front, source, target, reflected)
    return art


def painted_panel(art, front, sample, bounds, outline=None):
    left, top, right, bottom = (3 * value for value in bounds)
    w, h = right - left, bottom - top
    base = front.crop(tuple(3 * value for value in sample)).convert('RGB').resize((w, h), Image.Resampling.LANCZOS)
    matte = Image.new('L', (w, h))
    pen = ImageDraw.Draw(matte)
    if outline is None:
        pen.ellipse((1, 1, w - 2, h - 2), fill=255)
    else:
        pen.polygon([(round(w * x / 100), round(h * y / 100)) for x, y in outline], fill=255)
    base.putalpha(matte.filter(ImageFilter.GaussianBlur(1.4)))
    art.alpha_composite(base, (left, top))


def channel_outline(art, box, color, width=2, arc=(195, 345)):
    ImageDraw.Draw(art).arc(tuple(3 * n for n in box), arc[0], arc[1], fill=color, width=3 * width)


def fishery(front):
    side = Image.new('RGBA', front.size)
    painted_panel(side, front, (35, 46, 47, 56), (5, 23, 96, 82))
    for a, b, mirror in (
        ((21, 0, 44, 43), (57, 0, 82, 52), False),
        ((2, 31, 23, 72), (69, 27, 98, 85), False),
        ((1, 64, 22, 98), (6, 62, 40, 93), True),
        ((20, 55, 39, 84), (51, 53, 76, 79), False),
        ((41, 29, 64, 54), (66, 38, 79, 56), False),
    ):
        crop_piece(side, front, a, b, mirror)
    rear = Image.new('RGBA', front.size)
    painted_panel(rear, front, (36, 45, 48, 57), (3, 24, 97, 80))
    for a, b, mirror in (
        ((3, 32, 23, 84), (2, 31, 30, 88), True), ((78, 32, 98, 84), (70, 31, 98, 88), True),
        ((1, 68, 21, 98), (12, 64, 40, 95), True), ((79, 68, 99, 98), (60, 64, 88, 95), True),
    ):
        crop_piece(rear, front, a, b, mirror)
    painted_panel(rear, front, (29, 40, 39, 53), (23, 3, 43, 46))
    painted_panel(rear, front, (61, 43, 72, 57), (59, 4, 79, 46))
    channel_outline(rear, (21, 33, 80, 74), '#e28952')
    return side, rear, front, 'Front jade clasp, turned claw and eye stalk, closed red rear shell without pupils'


def flower_bower(front):
    opened = front.copy()
    remove = Image.new('L', front.size)
    ImageDraw.Draw(remove).ellipse((77, 135, 223, 319), fill=255)
    opened.putalpha(ImageChops.subtract(opened.getchannel('A'), remove.filter(ImageFilter.GaussianBlur(2))))
    side = Image.new('RGBA', front.size)
    painted_panel(side, front, (38, 37, 46, 49), (7, 17, 95, 84))
    for a, b, mirror in (
        ((40, 8, 61, 38), (43, 4, 72, 40), False),
        ((72, 23, 100, 65), (63, 37, 99, 74), False),
        ((71, 68, 99, 100), (13, 64, 48, 100), True),
        ((8, 24, 30, 48), (7, 24, 28, 47), True),
    ):
        crop_piece(side, front, a, b, mirror)
    rear = Image.new('RGBA', front.size)
    painted_panel(rear, front, (28, 38, 36, 48), (6, 17, 94, 94))
    for a, b, mirror in (
        ((30, 6, 71, 37), (32, 0, 69, 34), True),
        ((4, 29, 27, 65), (3, 32, 30, 67), True),
        ((74, 27, 98, 63), (67, 32, 99, 68), True),
        ((7, 72, 31, 100), (9, 65, 39, 98), True),
        ((70, 72, 94, 100), (63, 65, 95, 99), True),
    ):
        crop_piece(rear, front, a, b, mirror)
    channel_outline(rear, (23, 20, 78, 86), '#f3a298', 1, (29, 137))
    return side, rear, opened, 'Flower clusters with separated pink nape folds and an open face arch'


def antenna_crown(front):
    side = layout(front, [
        ((0, 0, 46, 65), (12, 9, 49, 68), False),
        ((57, 0, 100, 64), (48, 2, 91, 64), False),
        ((20, 66, 43, 100), (12, 69, 51, 98), True),
        ((32, 49, 74, 96), (44, 48, 75, 94), False),
        ((66, 69, 79, 98), (70, 74, 88, 98), True),
    ])
    rear = Image.new('RGBA', front.size)
    painted_panel(rear, front, (26, 88, 37, 97), (16, 65, 84, 98),
                  [(0, 36), (11, 16), (33, 3), (65, 4), (90, 19), (100, 38),
                   (96, 71), (88, 88), (64, 93), (50, 88), (31, 95), (9, 84)])
    for a, b, mirror in (
        ((0, 0, 45, 69), (1, 3, 46, 78), False),
        ((55, 0, 100, 69), (54, 3, 99, 78), False),
        ((22, 74, 37, 95), (15, 68, 32, 92), True),
        ((63, 74, 78, 95), (68, 68, 85, 92), True),
    ):
        crop_piece(rear, front, a, b, mirror)
    channel_outline(rear, (19, 65, 81, 97), '#e4bb62', 2)
    return side, rear, front, 'Offset near and far gold antennae with a closed rear band and the amethyst on the front only'


def armored_tank(front):
    side = Image.new('RGBA', front.size)
    painted_panel(side, front, (39, 27, 57, 38), (6, 7, 98, 76))
    for a, b, mirror in (
        ((10, 7, 79, 57), (6, 2, 91, 57), False),
        ((0, 45, 21, 95), (68, 44, 98, 96), False),
        ((22, 55, 43, 97), (55, 57, 75, 99), False),
        ((53, 39, 70, 60), (41, 42, 63, 66), False),
    ):
        crop_piece(side, front, a, b, mirror)
    rear = Image.new('RGBA', front.size)
    painted_panel(rear, front, (37, 24, 46, 38), (3, 9, 97, 93))
    for a, b, mirror in (
        ((11, 1, 34, 42), (12, 8, 38, 67), True),
        ((39, 0, 60, 33), (39, 0, 62, 65), True),
        ((68, 4, 87, 40), (66, 8, 87, 68), True),
        ((0, 55, 21, 89), (2, 48, 18, 88), True),
        ((79, 55, 100, 89), (82, 48, 99, 88), True),
    ):
        crop_piece(rear, front, a, b, mirror)
    channel_outline(rear, (12, 59, 86, 90), '#8e8439', 2, (14, 167))
    return side, rear, front, 'Near ear protector and separated metal ribs continue onto a green rear shell without the badge'


def golden_wings(front):
    side = Image.new('RGBA', front.size)
    painted_panel(side, front, (31, 46, 44, 57), (9, 15, 95, 76))
    for a, b, mirror in (
        ((0, 0, 35, 62), (19, 0, 63, 70), False),
        ((36, 15, 67, 63), (62, 17, 91, 64), False),
        ((4, 53, 26, 96), (26, 56, 63, 98), False),
        ((72, 38, 89, 75), (65, 41, 84, 86), True),
    ):
        crop_piece(side, front, a, b, mirror)
    rear = Image.new('RGBA', front.size)
    painted_panel(rear, front, (28, 37, 41, 54), (7, 22, 93, 89))
    for a, b, mirror in (
        ((1, 0, 32, 57), (0, 3, 33, 62), True),
        ((67, 0, 99, 57), (67, 3, 100, 62), True),
        ((1, 58, 24, 99), (3, 52, 32, 100), True),
        ((76, 58, 99, 99), (68, 52, 97, 100), True),
        ((36, 39, 45, 61), (42, 30, 58, 71), True),
    ):
        crop_piece(rear, front, a, b, mirror)
    channel_outline(rear, (22, 45, 78, 77), '#f1cd86', 1, (12, 160))
    return side, rear, front, 'A near wing and side lappet lead into opposite gold feather backs and an unjeweled rear seam'


def bear_hood(front):
    side = Image.new('RGBA', front.size)
    painted_panel(side, front, (23, 33, 33, 47), (5, 18, 94, 79))
    for a, b, mirror in (
        ((4, 6, 27, 51), (21, 7, 51, 60), False),
        ((28, 8, 58, 47), (45, 7, 84, 47), False),
        ((50, 25, 74, 53), (67, 27, 96, 63), False),
        ((4, 50, 32, 99), (31, 50, 66, 99), False),
    ):
        crop_piece(side, front, a, b, mirror)
    rear = Image.new('RGBA', front.size)
    painted_panel(rear, front, (23, 29, 33, 45), (6, 15, 94, 97))
    for a, b, mirror in (
        ((2, 4, 28, 46), (5, 5, 32, 48), True),
        ((71, 4, 99, 46), (68, 5, 95, 48), True),
        ((1, 55, 24, 99), (4, 48, 29, 100), True),
        ((77, 55, 99, 99), (71, 48, 96, 100), True),
    ):
        crop_piece(rear, front, a, b, mirror)
    channel_outline(rear, (24, 23, 75, 92), '#a96e44', 1, (26, 151))
    return side, rear, front, 'One near ear and curled bell cord in profile, and a rounded fur nape without the face'


PAINT = {1723: fishery, 1724: flower_bower, 4199: antenna_crown,
         4279: armored_tank, 4585: golden_wings, 4634: bear_hood}


def directions(number, image):
    squared = image.convert('RGBa').resize((300, 300), Image.Resampling.LANCZOS).convert('RGBA')
    side, rear, front, description = PAINT[number](squared)
    side = trim(side)
    south = trim(front)
    return [side, trim(rear), ImageOps.mirror(side), south], description
