"""Project the original festival mascots and crown into their visible native facings."""

from pathlib import Path
import runpy

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps


PILOT = Path(__file__).resolve().parents[1]
CORE = runpy.run_path(str(PILOT / 'spring-native-caps-direction-final-candidates-v1/paint_views.py'))
panel, detail, trim, seam = (CORE[k] for k in ('painted_panel', 'crop_piece', 'trim', 'channel_outline'))


def apply(art, front, pieces):
    for source, target, mirror in pieces:
        detail(art, front, source, target, mirror)


def feathered(art, front, source, target, mirror=False):
    piece = Image.new('RGBA', front.size)
    detail(piece, front, source, target, mirror)
    mask = Image.new('L', front.size)
    bounds = tuple(3 * n for n in target)
    ImageDraw.Draw(mask).ellipse(bounds, fill=255)
    piece.putalpha(ImageChops.multiply(piece.getchannel('A'), mask.filter(ImageFilter.GaussianBlur(2.2))))
    art.alpha_composite(piece)


def fish(front):
    east = ImageOps.mirror(front)
    south = Image.new('RGBA', front.size)
    panel(south, front, (11, 36, 26, 46), (7, 18, 94, 93))
    apply(south, front, [
        ((40, 0, 81, 30), (29, 1, 71, 32), False),
        ((46, 44, 68, 70), (40, 22, 61, 48), False),
    ])
    feathered(south, front, (23, 38, 39, 59), (25, 37, 42, 62))
    feathered(south, front, (23, 38, 39, 59), (58, 37, 75, 62), True)
    feathered(south, front, (0, 48, 17, 72), (36, 58, 65, 83))
    feathered(south, front, (74, 34, 99, 79), (76, 43, 100, 78))
    feathered(south, front, (74, 34, 99, 79), (0, 43, 24, 78), True)
    rear = Image.new('RGBA', front.size)
    panel(rear, front, (66, 19, 79, 37), (7, 16, 95, 94))
    apply(rear, front, [
        ((40, 0, 81, 29), (30, 1, 70, 31), True),
        ((77, 39, 100, 79), (29, 35, 72, 95), True),
        ((48, 45, 67, 69), (1, 47, 30, 74), True),
        ((48, 45, 67, 69), (71, 47, 100, 74), False),
    ])
    return east, rear, south, 'Simultaneous paired eyes and front fins, a single profile eye, and a broad rear tail'


def jar(front):
    side = Image.new('RGBA', front.size)
    panel(side, front, (55, 22, 72, 38), (7, 16, 93, 94))
    apply(side, front, [
        ((30, 0, 69, 34), (18, 0, 78, 35), False),
        ((69, 0, 100, 63), (61, 3, 98, 65), False),
        ((8, 36, 34, 88), (4, 38, 42, 96), True),
        ((56, 42, 71, 62), (49, 39, 64, 61), False),
        ((44, 54, 61, 70), (63, 54, 83, 71), False),
    ])
    rear = Image.new('RGBA', front.size)
    panel(rear, front, (63, 28, 78, 38), (8, 18, 92, 100))
    apply(rear, front, [
        ((30, 0, 68, 34), (25, 0, 75, 36), True),
        ((1, 1, 31, 65), (0, 0, 31, 65), False),
        ((68, 0, 99, 63), (68, 0, 100, 65), False),
        ((8, 41, 26, 85), (12, 40, 31, 89), True),
        ((76, 58, 94, 88), (69, 43, 90, 90), True),
    ])
    seam(rear, (15, 45, 86, 95), '#8dc0c6', 2, (10, 165))
    return side, rear, front, 'Near ceramic handle and narrow side inlay, with the relief pattern continuing over a plain rear body'


def amphibian(front):
    side = Image.new('RGBA', front.size)
    panel(side, front, (15, 25, 26, 39), (7, 9, 98, 96))
    panel(side, front, (24, 54, 34, 68), (32, 17, 95, 85))
    apply(side, front, [
        ((35, 0, 64, 25), (50, 1, 79, 28), False),
        ((56, 24, 83, 54), (59, 28, 89, 61), False),
        ((12, 41, 31, 82), (60, 47, 97, 89), True),
        ((1, 46, 25, 99), (4, 47, 30, 98), False),
        ((79, 46, 100, 100), (65, 61, 89, 100), True),
    ])
    rear = Image.new('RGBA', front.size)
    panel(rear, front, (14, 26, 24, 37), (4, 7, 96, 95))
    apply(rear, front, [
        ((1, 37, 19, 100), (0, 37, 25, 100), False),
        ((79, 38, 100, 100), (76, 37, 100, 100), False),
        ((35, 0, 64, 25), (35, 0, 65, 29), True),
    ])
    seam(rear, (18, 29, 83, 89), '#d4a46a', 2, (6, 168))
    return side, rear, front, 'Single profile frog eye, curved yellow lappet, and a closed golden cloth back without mask eyes'


def seedling(front):
    side = Image.new('RGBA', front.size)
    panel(side, front, (34, 37, 43, 49), (5, 24, 97, 99))
    detail(side, front, (28, 0, 77, 32), (34, 0, 78, 33))
    feathered(side, front, (56, 46, 85, 78), (62, 44, 97, 86))
    feathered(side, front, (22, 37, 37, 49), (16, 50, 44, 69), True)
    rear = Image.new('RGBA', front.size)
    panel(rear, front, (58, 38, 75, 52), (2, 24, 98, 99))
    detail(rear, front, (28, 0, 77, 32), (25, 0, 75, 33), True)
    feathered(rear, front, (30, 82, 46, 97), (8, 44, 94, 100), True)
    seam(rear, (11, 35, 90, 95), '#c4a37b', 1, (25, 157))
    return side, rear, front, 'Side cheek and one leaf fold, and a plain gathered cream back with the sprout turned'


def cat(front):
    side = Image.new('RGBA', front.size)
    panel(side, front, (39, 29, 53, 42), (8, 18, 98, 96))
    apply(side, front, [
        ((66, 0, 92, 51), (33, 0, 68, 57), False),
        ((79, 37, 100, 74), (28, 38, 52, 78), True),
    ])
    feathered(side, front, (53, 47, 80, 70), (64, 46, 94, 72))
    feathered(side, front, (44, 67, 65, 89), (71, 66, 96, 92))
    feathered(side, front, (68, 77, 92, 91), (65, 72, 98, 91))
    rear = Image.new('RGBA', front.size)
    panel(rear, front, (28, 33, 44, 49), (6, 19, 94, 98))
    for x in (6, 60):
        panel(rear, front, (32, 25, 42, 39), (x, 0, x + 34, 56),
              [(4, 0), (31, 3), (72, 37), (96, 77), (90, 98), (14, 98)])
    apply(rear, front, [
        ((1, 37, 21, 72), (2, 40, 24, 79), True),
        ((80, 38, 99, 76), (77, 39, 99, 80), True),
    ])
    seam(rear, (24, 25, 75, 85), '#c57958', 2, (10, 167))
    seam(rear, (33, 18, 65, 73), '#bf7257', 2, (17, 152))
    return side, rear, front, 'One jade bell and an angled ear, plus a back-of-fur view with outer ears and two retained bells'


def rabbit(front):
    side = Image.new('RGBA', front.size)
    panel(side, front, (44, 47, 59, 62), (6, 27, 96, 98))
    apply(side, front, [
        ((0, 1, 36, 45), (17, 8, 52, 57), False),
        ((63, 0, 100, 49), (49, 0, 82, 54), False),
        ((0, 31, 43, 71), (18, 34, 52, 72), False),
        ((64, 55, 84, 88), (66, 52, 95, 90), False),
    ])
    rear = Image.new('RGBA', front.size)
    panel(rear, front, (36, 41, 62, 57), (5, 27, 96, 98))
    external = [(11, 0), (58, 0), (83, 25), (98, 77), (87, 96), (46, 100), (19, 53), (5, 27)]
    panel(rear, front, (68, 46, 81, 53), (8, 1, 40, 58), external)
    panel(rear, front, (53, 37, 64, 57), (60, 1, 92, 58),
          [(95 - x, y) for x, y in external])
    apply(rear, front, [((0, 31, 44, 70), (59, 31, 96, 72), True)])
    seam(rear, (13, 7, 31, 47), '#d2b8ac', 1, (159, 271))
    seam(rear, (25, 43, 75, 97), '#c4aaa2', 1, (15, 164))
    return side, rear, front, 'Asymmetric cream ears, one near pink cheek, and a wrap tied around the nape with reversed ears'


def patch_cat(front):
    side = Image.new('RGBA', front.size)
    panel(side, front, (22, 21, 37, 38), (5, 19, 99, 94))
    apply(side, front, [
        ((67, 0, 93, 37), (42, 1, 77, 50), False),
        ((55, 18, 91, 48), (53, 17, 89, 52), False),
        ((56, 43, 89, 61), (63, 49, 98, 69), False),
        ((64, 58, 100, 99), (54, 59, 99, 100), False),
        ((2, 51, 30, 79), (10, 56, 41, 85), True),
    ])
    rear = Image.new('RGBA', front.size)
    panel(rear, front, (38, 36, 55, 47), (5, 16, 97, 97))
    panel(rear, front, (30, 23, 49, 35), (6, 0, 39, 51),
          [(4, 0), (38, 9), (77, 38), (98, 85), (58, 99), (9, 100)])
    panel(rear, front, (57, 36, 68, 45), (62, 0, 96, 51),
          [(96, 2), (63, 8), (23, 39), (4, 88), (44, 99), (89, 99)])
    apply(rear, front, [
        ((54, 17, 82, 41), (15, 30, 47, 58), True),
        ((73, 58, 100, 99), (68, 48, 97, 98), True),
    ])
    seam(rear, (23, 36, 76, 89), '#a18477', 2, (15, 167))
    return side, rear, front, 'A side-facing eye and stitched green patch, with closed sewn fabric and tassel behind the ears'


def dumpling(front):
    side = Image.new('RGBA', front.size)
    panel(side, front, (29, 54, 41, 63), (7, 14, 97, 98))
    apply(side, front, [
        ((16, 0, 89, 43), (23, 0, 88, 41), False),
        ((56, 57, 91, 86), (61, 56, 97, 96), False),
        ((39, 43, 57, 57), (60, 40, 79, 59), True),
    ])
    rear = Image.new('RGBA', front.size)
    panel(rear, front, (76, 44, 86, 58), (5, 16, 96, 99))
    apply(rear, front, [
        ((15, 0, 86, 39), (15, 0, 86, 43), True),
        ((22, 86, 83, 100), (23, 86, 82, 100), True),
    ])
    seam(rear, (11, 52, 91, 94), '#ceb18d', 2, (16, 163))
    return side, rear, front, 'One folded cheek in profile, and a leaf and gathered pastry folds over a blank rear surface'


PAINT = {1730: fish, 1731: jar, 2332: amphibian, 2472: seedling,
         3613: cat, 4494: rabbit, 4584: patch_cat, 4635: dumpling}


def split_crown(front):
    side = Image.new('RGBA', front.size)
    side_pen = ImageDraw.Draw(side)
    side_curve = [(86, 27), (75, 19), (62, 11), (46, 6), (31, 5), (18, 10), (11, 20), (14, 34),
                  (22, 49), (36, 64), (42, 75), (39, 85), (28, 93), (12, 95), (2, 91)]
    near = [(3 * x, 3 * y) for x, y in side_curve]
    side_pen.line(near, fill='#8d572a', width=11, joint='curve')
    side_pen.line(near, fill='#d7974c', width=8, joint='curve')
    side_pen.line([(x + 1, y - 2) for x, y in near], fill='#f3c876', width=3, joint='curve')
    feathered(side, front, (45, 45, 66, 92), (74, 18, 98, 42))
    feathered(side, front, (61, 70, 76, 95), (76, 28, 98, 45), True)
    rear = Image.new('RGBA', front.size)
    south = Image.new('RGBA', front.size)
    long = ((49, 24), (38, 14), (28, 7), (18, 5), (9, 9), (6, 19), (7, 31),
            (14, 44), (24, 63), (26, 73), (23, 83), (14, 91), (6, 91), (1, 87))
    frontal = ((49, 19), (37, 10), (27, 5), (18, 4), (8, 8), (5, 18), (6, 31), (11, 43),
               (20, 56), (24, 69), (23, 80), (17, 88), (9, 94), (1, 91))
    for art, curve in ((rear, long), (south, frontal)):
        pen = ImageDraw.Draw(art)
        for reflect in (False, True):
            points = [((100 - x if reflect else x) * 3, (y + (1 if reflect and y > 70 else 0)) * 3)
                      for x, y in curve]
            pen.line(points, fill='#8d572a', width=11, joint='curve')
            pen.line(points, fill='#d7974c', width=8, joint='curve')
            pen.line([(x + (-2 if reflect else 2), y - 1) for x, y in points],
                     fill='#f3c876', width=3, joint='curve')
    feathered(rear, front, (22, 75, 39, 95), (43, 19, 58, 34), True)
    feathered(south, front, (44, 45, 64, 93), (41, 13, 60, 37))
    return side, rear, south, 'Open golden strands meet a small amethyst in front and a narrow joining clasp at the nape'


def directions(number, image):
    original = image.convert('RGBa').resize((300, 300), Image.Resampling.LANCZOS).convert('RGBA')
    painter = split_crown if number == 4199 else PAINT[number]
    side, rear, front, name = painter(original)
    right = trim(side)
    return [right, trim(rear), ImageOps.mirror(right), trim(front)], name
