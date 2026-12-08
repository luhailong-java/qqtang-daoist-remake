"""Hand-paint Sun Shangxiang's directional costume pieces on the native grid."""

from PIL import Image, ImageDraw


INK = '#2e2020'
HAIR_SHADE, HAIR_MID, HAIR_LIGHT = '#372522', '#56372b', '#815740'
SILK_DARK, SILK, SILK_LIGHT = '#1d524b', '#3e8172', '#74a387'
RED_DARK, RED, RED_LIGHT = '#783128', '#ba4d37', '#e97553'
GOLD_DARK, GOLD, GOLD_LIGHT = '#935c35', '#d3a36a', '#f6d68d'
SKIN_SHADE, SKIN, SKIN_LIGHT = '#b66e57', '#eaa985', '#fad0a0'
BOOT_SHADE, BOOT, SOLE = '#3b2923', '#755037', '#272025'
STEP = (0, -1.05, -.65, 0, .75, 1.1)


class Canvas:
    def __init__(self, phase, direction, shift):
        self.scale = 5
        self.image = Image.new('RGBA', (500, 500))
        self.draw = ImageDraw.Draw(self.image)
        self.phase = phase
        self.direction = direction
        self.dx, self.dy = shift

    def point(self, x, y):
        if self.direction == 'left':
            x = 100 - x
        return round((x + self.dx) * self.scale), round((y + self.dy) * self.scale)

    def oval(self, box, fill, outline=None, width=1):
        x1, y1, x2, y2 = box
        a, b = self.point(x1, y1), self.point(x2, y2)
        self.draw.ellipse((min(a[0], b[0]), a[1], max(a[0], b[0]), b[1]),
                          fill=fill, outline=outline, width=round(width * self.scale))

    def polygon(self, points, fill, outline=None, width=1.1):
        points = [self.point(x, y) for x, y in points]
        self.draw.polygon(points, fill=fill)
        if outline:
            self.draw.line(points + points[:1], fill=outline, width=round(width * self.scale), joint='curve')

    def line(self, points, fill, width=1):
        points = [self.point(x, y) for x, y in points]
        self.draw.line(points, fill=fill, width=round(width * self.scale), joint='curve')

    def at_window(self, frame):
        x, y = frame['frameOffset']
        w, h = frame['width'], frame['height']
        bounds = tuple(value * self.scale for value in (x, y, x + w, y + h))
        ink = self.image.crop(bounds).convert('RGBa')
        return ink.resize((w, h), Image.Resampling.LANCZOS).convert('RGBA')


def face(pen):
    side = pen.direction in ('right', 'left')
    if pen.direction == 'up':
        pen.oval((33, 31, 67, 62), HAIR_MID, INK, 1.55)
        pen.oval((32, 47, 38, 54), SKIN_SHADE, INK, .9)
        pen.oval((62, 47, 68, 54), SKIN_SHADE, INK, .9)
        pen.polygon(((45, 55), (55, 55), (56, 62), (44, 62)), SKIN_SHADE, INK)
        pen.line(((46, 57), (53, 57)), SKIN, 1.7)
        return
    if side:
        pen.polygon(((37, 34), (51, 29), (58, 32), (62, 38), (62, 46), (66, 51),
                     (64, 55), (60, 59), (53, 61), (44, 60), (38, 55), (35, 47)), SKIN_SHADE, INK, 1.6)
        pen.oval((41, 32, 62, 58), SKIN)
        pen.polygon(((53, 36), (60, 36), (61, 46), (64, 50), (60, 54), (55, 56), (47, 53)), SKIN_LIGHT)
        pen.oval((39, 46, 48, 56), SKIN, SKIN_SHADE, .9)
        pen.line(((42, 50), (45, 51), (43, 54)), SKIN_SHADE, .8)
        eyes = (57,)
    else:
        for x in (33, 67):
            pen.oval((x - 2.5, 45, x + 2.5, 54), SKIN, SKIN_SHADE, 1)
        pen.oval((34, 29, 66, 62), SKIN_SHADE, INK, 1.4)
        pen.oval((36, 30, 64, 59), SKIN)
        pen.oval((39, 34, 61, 57), SKIN_LIGHT)
        eyes = (42, 57)
    for x in eyes:
        pen.line(((x - 4, 42.4), (x, 41.5), (x + 3, 42.5)), HAIR_MID, 1.1)
        pen.oval((x - 4, 45, x + 3.5, 50.8), '#fff0cd', INK, .75)
        pen.oval((x - .9, 45.2, x + 3, 50.5), INK)
        pen.oval((x + .3, 45.5, x + 1.2, 47.3), '#fff2c9')
    for x in ((55,) if side else (39, 59)):
        pen.oval((x - 2, 51.2, x + 2.7, 53.2), '#d38972')
    x = 59 if side else 50
    pen.line(((x - 2, 55), (x, 55.6), (x + 2.3, 55)), '#934b46', 1.05)
    pen.line(((x - 1, 55.8), (x + 1.3, 56)), '#efb197', .5)


def hair(pen):
    side = pen.direction in ('right', 'left')
    sway = STEP[pen.phase]
    if side:
        pen.polygon(((36, 34), (51, 33), (49, 48), (45, 56), (41 + sway, 59),
                     (34 + sway, 57), (31 + sway, 50)), HAIR_SHADE, INK, 1.5)
        pen.oval((33, 26, 63, 49.5), HAIR_MID, INK, 1.5)
        pen.polygon(((58, 34), (63, 36), (66, 44), (64, 48), (59, 44),
                     (54, 43), (48, 47), (47, 43), (43, 46), (40, 53), (37, 50),
                     (34, 39)), HAIR_MID, INK)
        pen.line(((39, 35), (44, 31), (53, 31), (60, 37)), HAIR_LIGHT, 1.45)
        pen.line(((40, 48), (38 + sway, 55), (35 + sway, 54)), HAIR_LIGHT, 1.05)
        pen.line(((53, 37), (51, 40), (48, 42)), HAIR_LIGHT, .9)
        return
    if pen.direction == 'up':
        pen.oval((32, 26, 68, 58), HAIR_MID, INK, 1.5)
        pen.polygon(((34, 40), (41, 38), (59, 37), (65, 41), (68 + sway, 56), (62, 61),
                     (52, 57), (44, 61), (33 + sway, 57)), HAIR_MID, INK, 1.3)
        for x in (40, 46, 55, 62):
            pen.line(((x, 32), (x - .4, 43), (x + sway * .3, 54)), HAIR_LIGHT if x in (40, 55) else HAIR_SHADE, 1.15)
        pen.line(((40, 33), (47, 29), (55, 30), (62, 34)), HAIR_LIGHT, 1.4)
        return
    pen.polygon(((32, 38), (38, 32), (46, 28), (59, 30), (65, 35), (69, 42), (67 + sway, 58),
                 (60, 60), (61, 48), (58, 43), (54, 40), (48, 43), (43, 41),
                 (38, 46), (39, 58), (33 + sway, 55)), HAIR_MID, INK, 1.4)
    pen.line(((35, 42), (39, 35), (47, 33), (53, 33), (59, 35), (64, 41)), HAIR_LIGHT, 1.35)
    pen.line(((36, 46), (36 + sway, 54)), HAIR_LIGHT, 1)
    pen.line(((64, 46), (64 + sway, 53)), HAIR_SHADE, 1.2)
    pen.line(((44, 38), (50, 36), (58, 37)), HAIR_LIGHT, .8)


def cap(pen):
    side = pen.direction in ('right', 'left')
    x = 42 if side else 47 if pen.direction == 'down' else 50
    sway = STEP[pen.phase] * 1.3
    pen.oval((x - 8, 25.2, x + 7, 39.5), HAIR_SHADE, INK, 1.35)
    pen.oval((x - 5.8, 26.4, x + 4.5, 35.9), HAIR_MID)
    pen.line(((x - 4.8, 30), (x - 3, 27.5), (x + 1, 27), (x + 4, 30)), HAIR_LIGHT, 1.1)
    pen.line(((x - 6.2, 33.5), (x - .3, 32.2), (x + 6, 34.6)), RED_DARK, 2.6)
    pen.line(((x - 6.5, 32.7), (x - .3, 31.7), (x + 5.5, 33.8)), RED_LIGHT, .8)
    end = x - (18 if side else 15)
    if pen.direction == 'up':
        end = x + 15
    pen.polygon(((x - 2, 33), (end + sway + 3, 37), (end + sway, 44), (end + sway + 6, 41.5),
                 (x + 1, 34.5)), RED, RED_DARK, .9)
    pen.polygon(((x - 2, 35), (end + sway + 2, 43), (end + sway + 1, 48 + sway),
                 (end + sway + 8, 44), (x + 1, 35.7)), RED_DARK)
    pen.line(((x - 2, 35), (end + sway + 5, 42), (end + sway + 2, 46 + sway)), RED_LIGHT, .85)
    pen.oval((x - 4, 29, x + 1.5, 34), GOLD_DARK, INK, .75)
    pen.oval((x - 3, 29.4, x + .5, 32.7), GOLD_LIGHT)


def bow(pen, x, y, swing):
    p = ((x - .7, y - 4.8), (x + 1 + swing, y - 3.55), (x + 1.95, y - 1.5),
         (x + .95, y + .2), (x + 2.2, y + 2.6), (x + .65 + swing, y + 4.5), (x - .65, y + 4.8))
    pen.line(p, INK, 1.7)
    pen.line(p, RED_DARK, 1.2)
    pen.line((p[0], p[1], p[2]), GOLD_LIGHT, 1.1)
    pen.line((p[4], p[5], p[6]), GOLD, 1.05)
    pen.line((p[0], (x - 1.05, y + .2), p[-1]), '#ead3a5', .59)
    pen.oval((x - .05, y - .8, x + 1.65, y + 1.25), RED_LIGHT, GOLD_DARK, .4)


def cloth(pen):
    side = pen.direction in ('right', 'left')
    wave = STEP[pen.phase]
    x0, x1 = (42.6, 57.7) if side else (36.8, 63.5)
    pen.polygon(((x0 + 3, 61.6), (x1 - 3, 61.7), (x1, 65.2), (x1 + wave * .44, 69),
                 (x1 - 1.6, 72.7), (x0 + 1.6, 73.2), (x0, 69), (x0, 64.8)), SILK_DARK, INK)
    pen.polygon(((x0 + 2.5, 62.9), (x1 - 2.5, 62.6), (x1 - 1, 66.6), (x1 - 2.8, 71.8),
                 (x0 + 3.5, 72.1), (x0 + 1.1, 69)), SILK)
    pen.polygon(((x0 + 4.1, 63.6), (x0 + 8.8, 65.8), (x1 - 3.8, 63.4), (x1 - 5.5, 66.4),
                 (x0 + 5.4, 69.1)), SILK_LIGHT)
    if pen.direction == 'up':
        pen.line(((x0 + 2, 66), (x0 + 7.1, 68.4), (x1 - 6.8, 67.8), (x1 - 1.2, 66.1)), GOLD, .9)
        pen.line(((46, 63), (47 + wave * .3, 65.1), (47 + wave * .3, 67.4)), SILK_LIGHT, .75)
        pen.line(((53, 63.2), (52 + wave * .3, 65.1), (52 + wave * .3, 67.2)), SILK_DARK, .7)
    else:
        pen.line(((x0 + 3, 63), (x0 + 7.3, 65), (x1 - 3.1, 62.8)), GOLD_LIGHT, .95)
        x = 49.2 if side else 50
        pen.oval((x - .85, 64.1, x + .9, 66.5), GOLD_DARK, INK, .4)
        pen.oval((x - .40, 64.5, x + .49, 65.6), GOLD_LIGHT)
    pen.line(((x0 + 1.6, 69.3), (50, 70.3), (x1 - 1.6, 68.8)), RED_DARK, 1.7)
    pen.line(((x0 + 2.5, 68.9), (50, 69.7), (x1 - 2.1, 68.3)), RED_LIGHT, .68)
    pen.line(((x0 + 2, 72.2), (50, 73), (x1 - 1.4, 72)), GOLD, .8)
    pen.polygon(((48, 69.8), (50.8, 69.8), (49.7 + wave * .55, 73), (47.3 + wave * .60, 72.6)), RED_DARK)
    pen.line(((49.5, 70.2), (48.7 + wave * .62, 72.5)), RED_LIGHT, .62)
    hand = x1 - 4.1 if pen.direction != 'up' else x0 + 3.0
    pen.oval((hand - 1.4, 66.4 + wave * .34, hand + 1.05, 68.9 + wave * .34), SKIN, SKIN_SHADE, .6)
    bow(pen, hand + (1.3 if pen.direction != 'up' else -.15), 67.9, wave * .26)


def render(part, direction, phase, slot, standing_slot):
    x, y = slot['frameOffset']
    base_x, base_y = standing_slot['frameOffset']
    shift_x, shift_y = x - base_x, y - base_y
    if part in ('cap', 'hair'):
        shift_y += STEP[phase] * .30
    pen = Canvas(phase, direction, (shift_x, shift_y))
    {'cap': cap, 'hair': hair, 'face': face, 'cloth': cloth}[part](pen)
    return pen.at_window(slot)
