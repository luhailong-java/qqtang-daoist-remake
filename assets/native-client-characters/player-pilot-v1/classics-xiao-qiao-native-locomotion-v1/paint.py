"""Paint Xiao Qiao's native-scale independent costume and face cels."""

from math import cos, pi, sin

from PIL import Image, ImageDraw, ImageOps


# Pixel coordinates in the project's approved 128 px Xiao Qiao master proof.
SWATCHES = {
    'hairLight': (45, 22), 'hairMid': (65, 22), 'hairDark': (40, 29),
    'flowerShade': (40, 33), 'flower': (50, 33), 'petal': (50, 26),
    'petalLight': (85, 22), 'gold': (55, 26), 'goldLight': (60, 64),
    'skin': (75, 42), 'skinLight': (75, 33), 'skinShade': (75, 56),
    'rose': (55, 80), 'roseLight': (65, 80), 'clothDark': (80, 80),
    'ribbon': (70, 72), 'jade': (70, 60), 'shoeShadow': (70, 108),
    'shoeLight': (75, 108), 'cream': (75, 95),
}
INK = '#2b201d'
STEP = (0.0, -.72, -1.0, 0.0, .72, 1.0)


def palette(master):
    colors = {}
    for name, point in SWATCHES.items():
        red, green, blue, alpha = master.getpixel(point)
        if alpha < 192:
            raise ValueError(f'Master swatch lost its opacity: {name}')
        colors[name] = (red, green, blue)
    return colors


class Cel:
    def __init__(self, colors):
        self.colors = colors
        self.image = Image.new('RGBA', (300, 300))
        self.draw = ImageDraw.Draw(self.image)

    def color(self, name):
        return self.colors.get(name, name)

    def polygon(self, points, fill, edge=None, width=3):
        vertices = [(round(3 * x), round(3 * y)) for x, y in points]
        self.draw.polygon(vertices, self.color(fill))
        if edge is not None:
            self.draw.line([*vertices, vertices[0]], fill=self.color(edge), width=3 * width, joint='curve')

    def oval(self, bounds, fill, edge=None, width=3):
        self.draw.ellipse(tuple(round(3 * axis) for axis in bounds), fill=self.color(fill),
                          outline=self.color(edge), width=3 * width)

    def line(self, points, fill, width=3):
        self.draw.line([(round(3 * x), round(3 * y)) for x, y in points],
                       fill=self.color(fill), width=3 * width, joint='curve')


def blossom(cel, x, y, radius):
    for index in range(5):
        angle = (index / 5 - .25) * 2 * pi
        dx, dy = cos(angle) * radius * .54, sin(angle) * radius * .54
        size = radius * .52
        cel.oval((x + dx - size, y + dy - size, x + dx + size, y + dy + size),
                 'petal' if index < 3 else 'flower', 'flowerShade', 1)
    cel.oval((x - radius * .24, y - radius * .24, x + radius * .24, y + radius * .24), 'goldLight')


def headdress(cel, direction, phase, cap):
    motion = STEP[phase]
    if direction == 'right':
        bun_x, far_x = 24, 68
        outline = [(11, 35), (18, 27), (29, 18), (53, 14), (73, 20), (87, 36), (91, 49),
                   (81, 46), (69, 43), (53, 51), (44, 66), (37, 78), (28, 96), (12, 95), (5, 82)]
        sheen = [(17, 38), (29, 29), (49, 25), (65, 30), (75, 36)]
    elif direction == 'up':
        bun_x, far_x = 19, 81
        outline = [(8, 39), (23, 24), (43, 16), (59, 16), (82, 25), (92, 44), (96, 69),
                   (87, 91), (68, 98), (51, 88), (31, 99), (10, 87), (3, 67)]
        sheen = [(16, 43), (29, 32), (45, 27), (62, 26), (77, 32), (87, 45)]
    else:
        bun_x, far_x = 20, 80
        outline = [(4, 64), (9, 38), (20, 25), (41, 15), (59, 15), (79, 24), (91, 40), (96, 65),
                   (92, 89), (82, 98), (77, 77), (75, 56), (63, 46), (57, 37), (47, 45),
                   (33, 52), (27, 66), (23, 88), (14, 98), (8, 87)]
        sheen = [(15, 43), (26, 32), (42, 27), (57, 25), (70, 30), (82, 40)]
    if cap and direction != 'right':
        # Its native window is ten pixels wider than the hair layer. Keep both
        # buns on the same roots and reserve the extra width for the ribbons.
        outline = [(50 + .84 * (x - 50), y) for x, y in outline]
        sheen = [(50 + .84 * (x - 50), y) for x, y in sheen]
        bun_x, far_x = (50 + .84 * (x - 50) for x in (bun_x, far_x))
    for center in (bun_x, far_x):
        cel.oval((center - 15, 3, center + 15, 39), 'hairDark', INK)
        cel.oval((center - 11, 8, center + 8, 29), 'hairMid')
        cel.line([(center - 8, 17), (center - 5, 12), (center + 2, 11)], 'hairLight', 2)
    cel.polygon([(x + motion * max(0, y - 53) / 8, y) for x, y in outline], 'hairMid', 'hairDark', 3)
    cel.line(sheen, 'hairLight', 4)
    if direction == 'up':
        cel.line([(41, 37), (35 + motion, 58), (33 + 2 * motion, 80), (25 + 4 * motion, 92)], 'hairDark', 4)
        cel.line([(59, 36), (65 + motion, 56), (67 + 2 * motion, 79), (76 + 4 * motion, 90)], 'hairDark', 4)
    if cap:
        flower_points = ((24, 38), (77, 30)) if direction == 'right' else ((19, 36), (81, 36))
        for index, (x, y) in enumerate(flower_points):
            side = -1 if index == 0 else 1
            outer = x + side * 13
            cel.polygon([(x, y + 4), (x + side * 8, y + 2), (outer + motion, y + 15),
                         (outer + motion * 3, y + 35), (x + side * 3 + motion, y + 25)],
                        'flower', 'flowerShade', 2)
            cel.line([(x, y + 3), (x + side * 7, y + 11), (outer + motion * 2, y + 27)], 'petalLight', 2)
            blossom(cel, x, y, 10 if index == 0 or direction != 'right' else 7)


def face(cel, direction, phase):
    if direction == 'up':
        # A shaded nape under the back-facing hair mass, with no facial marks.
        cel.oval((7, 3, 95, 97), 'skinShade', 'hairDark')
        cel.oval((24, 22, 83, 91), 'skin')
        return
    side = direction == 'right'
    contour = [(8, 21), (26, 8), (61, 5), (82, 14), (92, 38), (92, 49), (99, 54),
               (98, 60), (92, 63), (91, 76), (77, 91), (60, 97), (38, 93), (19, 82), (9, 62)] if side else [
                   (9, 20), (29, 7), (53, 4), (75, 10), (89, 26), (95, 48), (92, 72),
                   (78, 89), (55, 96), (34, 94), (16, 84), (7, 65), (5, 45)]
    cel.polygon(contour, 'skinShade', 'skinShade', 2)
    cel.oval((20, 13, 90, 88) if side else (12, 12, 89, 86), 'skin')
    cel.oval((40, 18, 83, 72) if side else (24, 16, 79, 69), 'skinLight')
    eye_positions = (76,) if side else (34, 68)
    blink = phase == 2
    for x in eye_positions:
        cel.line([(x - 9, 54), (x - 1, 51), (x + 7, 54)], 'hairMid', 2)
        if blink:
            cel.line([(x - 8, 63), (x, 61), (x + 7, 63)], INK, 3)
        else:
            cel.oval((x - 8, 56, x + 9, 75), 'cream', 'hairDark', 2)
            cel.oval((x - 4, 57, x + 6, 73), 'shoeShadow', INK, 1)
            cel.oval((x, 57, x + 5, 62), 'cream')
    for x in ((82,) if side else (21, 80)):
        cel.oval((x - 4, 74, x + 6, 80), 'roseLight')
    nose = 90 if side else 53
    cel.line([(nose - 3, 76), (nose, 78)], 'skinShade', 2)
    cel.line([(nose - 5, 84), (nose, 85), (nose + 5, 82)], 'flowerShade', 2)


def garment(cel, direction, phase):
    sway = 8 * STEP[phase]
    side = direction == 'right'
    back = direction == 'up'
    collar = 59 if side else 50
    cel.polygon([(26, 14), (42, 5), (61, 4), (78, 15), (86 + sway, 43), (74, 57),
                 (86 + sway, 80), (77 + sway, 95), (24 + sway, 96), (10 + sway, 83),
                 (23, 60), (10 + sway, 52), (10, 34)], 'rose', 'clothDark', 5)
    cel.polygon([(19, 33), (31, 16), (51, 22), (42, 55), (64 + sway, 77),
                 (59 + sway, 92), (22 + sway, 89), (24, 65)], 'roseLight')
    cel.polygon([(68, 12), (79, 23), (78 + sway, 50), (68, 49), (63, 28)], 'skinShade', 'clothDark', 2)
    cel.line([(17 + sway, 83), (34 + sway, 88), (63 + sway, 88), (82 + sway, 80)], 'goldLight', 5)
    if back:
        cel.line([(37, 10), (50, 22), (63, 11)], 'goldLight', 6)
        cel.polygon([(27, 51), (43, 49), (52, 57), (69, 49), (77, 62), (60, 66),
                     (55 + sway, 82), (48, 69), (30 + sway, 80), (41, 62)], 'ribbon', 'clothDark', 2)
    else:
        cel.line([(collar - 19, 13), (collar, 34), (collar + 17, 11)], 'goldLight', 7)
        cel.oval((collar - 7, 22, collar + 7, 40), 'jade', 'gold', 2)
        cel.line([(28, 54), (51, 59), (72, 53)], 'gold', 5)
        cel.polygon([(51, 57), (64, 57), (62 + sway, 84), (53 + sway, 73)], 'ribbon')


def boots(cel, direction, phase):
    travel = 9 * STEP[phase]
    for x, motion in ((24, -travel), (66, travel)):
        lift = max(0, motion) * .9
        x += motion * (.7 if direction == 'right' else .27)
        cel.polygon([(x, 10 + lift), (x + 20, 11 + lift), (x + 22, 53 + lift),
                     (x + 34, 60 + lift), (x + 34, 86 + lift), (x + 25, 95 + lift),
                     (x - 6, 93 + lift), (x - 10, 74 + lift)], 'shoeLight', 'shoeShadow', 6)
        cel.line([(x, 23 + lift), (x + 19, 23 + lift)], 'goldLight', 8)
        cel.line([(x - 4, 70 + lift), (x + 26, 68 + lift)], 'ribbon', 6)


def draw_part(part, direction, phase, colors):
    cel = Cel(colors)
    visible_direction = 'right' if direction == 'left' else direction
    if part in ('cap', 'hair'):
        headdress(cel, visible_direction, phase, part == 'cap')
    elif part == 'face':
        face(cel, visible_direction, phase)
    elif part == 'cloth':
        garment(cel, visible_direction, phase)
    elif part == 'leg':
        boots(cel, visible_direction, phase)
    else:
        raise ValueError(f'Unknown Xiao Qiao layer {part}')
    return ImageOps.mirror(cel.image) if direction == 'left' else cel.image
