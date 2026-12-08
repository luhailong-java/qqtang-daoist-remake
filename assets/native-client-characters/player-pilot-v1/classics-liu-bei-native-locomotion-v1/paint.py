"""Paint Liu Bei's crown, beard and green court armor in each native facing."""

from pathlib import Path
import runpy


SOURCE = runpy.run_path(str(Path(__file__).resolve().parents[1] / 'classics-sun-shangxiang-native-locomotion-v1/paint.py'))
Canvas, STEP = SOURCE['Canvas'], SOURCE['STEP']
EDGE = '#2d211e'
HAIR, WARM_HAIR, SHEEN = '#392a25', '#4c362d', '#705244'
BEARD, BEARD_LIGHT = '#493127', '#674535'
TAN, SKIN, PEACH = '#bb7658', '#e8a785', '#f7c999'
BRONZE, GOLD, LIGHT_GOLD = '#96603b', '#cfa069', '#f6d58b'
JADE_SHADE, JADE, JADE_LIGHT = '#234b3e', '#4b7f5a', '#83a276'
IVORY, LINEN = '#ead6a8', '#cdb687'
RED, RED_DARK = '#b54936', '#74382d'
BOOT_PEAKS = {
    'BOOT': '#5e412a', 'BOOT_SHADE': '#3a2a23', 'SOLE': '#262026',
    'GOLD': '#c79962', 'GOLD_DARK': '#855739', 'SILK_DARK': '#294b3c',
    'SILK_LIGHT': '#67835f', 'RED_DARK': '#7a392d',
}


def crown(pen, center, profile):
    c = center
    pen.polygon(((c - 8.3, 26), (c - 7.1, 22.5), (c - 4.6, 23), (c - 3.5, 24.3),
                 (c, 22.3), (c + 3.2, 23.8), (c + 5.1, 22.4), (c + 7.0, 23.6),
                 (c + 8.0, 28.5), (c + 7.0, 31.4), (c - 7.0, 31.3)), GOLD, EDGE, 1)
    pen.line(((c - 7.1, 27), (c - 4, 26.2), (c, 25.0), (c + 4, 26.5), (c + 7.0, 26.9)),
             LIGHT_GOLD, 1.25)
    pen.line(((c - 7.1, 30.0), (c, 29.1), (c + 7.0, 29.8)), BRONZE, .9)
    x = c + (1.0 if profile else 0)
    pen.oval((x - 2.3, 24.2, x + 2.45, 30.2), JADE_SHADE, BRONZE, .6)
    pen.oval((x - 1.5, 24.6, x + 1.4, 28.7), JADE)
    pen.oval((x - .8, 25, x + .35, 26.7), JADE_LIGHT)
    pen.oval((c - 6, 24.1, c - 4.6, 26.0), LIGHT_GOLD)
    if not profile:
        pen.oval((c + 4.8, 24.4, c + 6.1, 26.2), LIGHT_GOLD)


def hair(pen):
    side = pen.direction in ('right', 'left')
    sway = STEP[pen.phase]
    if side:
        pen.polygon(((35, 34), (43, 27.5), (55, 27.6), (61, 31.7), (64.2, 35.5), (66.1, 40.4),
                     (64.4, 43.15), (61, 43.4),
                     (56, 41.6), (50, 41.3), (46, 46.0), (44.4, 52.3), (40, 54.4),
                     (34.7 + sway * .42, 52.1), (32.3, 46)), HAIR, EDGE, 1.4)
        pen.polygon(((35.5, 34.8), (45, 29.4), (54, 30), (60, 34), (64.2, 39.7), (61, 41.0), (55, 38),
                     (49, 39), (42, 45), (40, 50.5), (36, 49)), WARM_HAIR)
        pen.line(((37, 37), (41, 33), (49, 31), (55, 33), (58.5, 35)), SHEEN, 1.2)
        pen.line(((38, 45), (38.6 + sway * .52, 50.5)), SHEEN, .75)
        crown(pen, 47, True)
        return
    if pen.direction == 'up':
        pen.oval((33, 26.5, 67.3, 58.8), HAIR, EDGE, 1.5)
        pen.polygon(((34.4, 39), (42.1, 37.3), (58.8, 37.7), (65.5, 39.1),
                     (66.4, 54.1), (62.4, 59.7), (51, 59.0), (42.8, 60.2),
                     (35, 56.0)), WARM_HAIR, HAIR, 1.4)
        pen.line(((36, 39), (42, 35), (50, 33.5), (58, 35), (63, 39)), SHEEN, 1.15)
        for x in (39, 45, 54, 61):
            pen.line(((x, 39.5), (x + sway * .38, 48), (x + sway * .4, 56.6)), HAIR, 1.05)
        pen.line(((43, 54), (50, 56), (57, 54.5)), SHEEN, .67)
        crown(pen, 50, False)
        return
    pen.polygon(((34.4, 37), (39.1, 30.4), (45.2, 28), (54.1, 28), (61.9, 30.3),
                 (66.2, 36.7), (66.8, 43.9), (63.5, 49.4), (61.9, 44), (60.8, 39.9),
                 (54.6, 37.5), (47.4, 38), (40.4, 40.1), (37.2, 49.5), (34.6, 45.0)),
                HAIR, EDGE, 1.45)
    pen.line(((36.4, 38), (40.8, 34.2), (47.2, 32.9), (53.5, 32.7),
              (61.7, 34.8), (64.0, 37.5)), SHEEN, 1.1)
    pen.line(((40.5, 34.9), (44.5, 34.1), (55.1, 33.6)), WARM_HAIR, 1.15)
    crown(pen, 50, False)


def beard(pen, profile):
    if profile:
        pen.polygon(((62, 52.0), (64.8, 52.6), (63.5, 54.5), (60.1, 54.3), (59.5, 53.0)), BEARD)
        pen.polygon(((61.6, 54.8), (64.2, 54.8), (63.6, 57.9), (62.0, 60.2), (60.2, 61.7),
                     (56.9, 60.4), (54.6, 58.6), (54.8, 56.5), (56.9, 57.6), (59.5, 58.0)),
                    BEARD, EDGE, .45)
        pen.line(((58.1, 59.3), (59.7, 60.0), (62.1, 57.8)), BEARD_LIGHT, .65)
        return
    pen.polygon(((48.6, 51.4), (46.6, 51.5), (43.9, 53), (42.8, 55.2), (45, 54.7),
                 (47.5, 53.1), (49.0, 53.3)), BEARD)
    pen.polygon(((51.4, 51.4), (53.4, 51.5), (56.1, 53), (57.2, 55.2), (55, 54.7),
                 (52.5, 53.1), (51.0, 53.3)), BEARD)
    pen.polygon(((46.7, 56.6), (50, 56.1), (53.6, 57.0), (53.1, 59.3), (50.5, 61.8),
                 (49.1, 61.7), (46.5, 59.4)), BEARD, EDGE, .48)
    pen.line(((50.3, 58.1), (50.0, 59.8)), BEARD_LIGHT, .62)


def face(pen):
    side = pen.direction in ('right', 'left')
    if pen.direction == 'up':
        pen.oval((33, 30.3, 67, 61.3), WARM_HAIR, EDGE, 1.4)
        pen.oval((32.5, 46, 38.2, 54.9), TAN, EDGE, .75)
        pen.oval((62, 46, 68.1, 55.0), TAN, EDGE, .75)
        pen.polygon(((44, 56.5), (56, 56.5), (56.1, 61.5), (43.7, 61.5)), TAN, EDGE, .7)
        pen.line(((46, 58.5), (53.7, 58.7)), SKIN, 1.15)
        return
    if side:
        pen.polygon(((35, 38), (42, 32), (55.5, 30), (61, 35), (62.0, 45), (66.0, 49.5),
                     (65.7, 53.4), (63.3, 57.9), (59, 60.1), (50, 60.8),
                     (42, 57.6), (35.2, 50.3)), TAN, EDGE, 1.4)
        pen.oval((39.1, 33, 63.3, 59.2), SKIN)
        pen.polygon(((53, 34.7), (60.2, 36.4), (61.8, 45), (64.4, 49.5), (61.8, 52.4),
                     (56.8, 55), (48.6, 52.5), (48.4, 43)), PEACH)
        pen.oval((39.7, 47, 47.1, 55.3), SKIN, TAN, .8)
        pen.line(((42.0, 50.3), (44.5, 50.6), (43.2, 53)), TAN, .85)
        eyes = (58,)
    else:
        for x in (33.8, 66.2):
            pen.oval((x - 2.4, 43.8, x + 2.4, 53.9), SKIN, TAN, .8)
        pen.oval((34.3, 29.2, 65.7, 62.4), TAN, EDGE, 1.35)
        pen.oval((36.4, 31.0, 63.6, 60.8), SKIN)
        pen.oval((38.8, 34.0, 61.2, 57.1), PEACH)
        eyes = (43.3, 56.8)
    for x in eyes:
        pen.line(((x - 4.2, 42.3), (x - .9, 40.9), (x + 3.1, 41.9)), BEARD, 1.35)
        pen.oval((x - 3.45, 44.4, x + 3.15, 49.9), '#f5e3c2', BEARD, .72)
        pen.oval((x - .7, 44.6, x + 2.8, 49.6), EDGE)
        pen.oval((x + .4, 44.8, x + 1.2, 46.4), '#fff4d0')
    if not side:
        pen.line(((50.1, 47.4), (49.2, 50.4), (51.2, 50.7)), TAN, .8)
    pen.line((((60 if side else 48.3), 55.1), ((63 if side else 51.7), 55.1)), '#93473b', .75)
    beard(pen, side)


def cloth(pen):
    side = pen.direction in ('right', 'left')
    sway = STEP[pen.phase]
    x0, x1 = (41.8, 58.3) if side else (36.7, 63.3)
    pen.polygon(((x0 + 3.0, 61.1), (x1 - 3.5, 61.2), (x1 - .1, 64.5),
                 (x1 - 1.4, 70.5), (x1 + .1, 73.7), (x0 + .6, 73.8),
                 (x0 + 1.5, 70.4), (x0, 64.4)), JADE_SHADE, EDGE, 1.1)
    if pen.direction == 'up':
        pen.polygon(((x0 + 3.3, 61.8), (x1 - 3.8, 61.6), (x1 - 2.7, 68.3),
                     (x1 - 2.0, 73.3), (x0 + 2.3, 73.3), (x0 + 3.1, 68.8)), JADE)
        pen.line(((44, 62), (45.8 + sway * .25, 66.1), (45.4 + sway * .3, 72.8)), JADE_LIGHT, .85)
        pen.line(((55.8, 62.3), (54.7 + sway * .25, 66.2), (55 + sway * .27, 72.9)), JADE_SHADE, 1.1)
    else:
        pen.polygon(((x0 + 5, 62.7), (x1 - 5, 62.6), (x1 - 4, 68.3), (x1 - 3, 73.5),
                     (x0 + 4.6, 73.5), (x0 + 4, 68.4)), IVORY)
        pen.polygon(((x0 + 4.2, 62.0), (x0 + 7, 62.1), (52.4, 67.5),
                     (49.6, 69), (x0 + 3.5, 65.5)), JADE)
        pen.line(((x0 + 5.6, 62.5), (x0 + 8, 64), (51.2, 67.8)), JADE_LIGHT, .86)
        pen.line(((x1 - 4.7, 62.2), (x1 - 7.0, 64.1), (50.7, 66.8)), BRONZE, .8)
    for shoulder in (x0 + 3.1, x1 - 3.0):
        pen.oval((shoulder - 2.6, 62.2, shoulder + 2.55, 66.6), GOLD, BRONZE, .85)
        pen.line(((shoulder - 1.8, 64.1), (shoulder, 63.15), (shoulder + 1.65, 64.15)), LIGHT_GOLD, .76)
        pen.line(((shoulder - 1.7, 65.0), (shoulder -.3, 65.7), (shoulder + 1.6, 65.55)), JADE, 1.2)
        pen.line(((shoulder - 1.0, 65.5), (shoulder + .55, 65.66)), JADE_LIGHT, .72)
    pen.line(((x0 + 2, 70.1), (49.9, 70.7), (x1 - 1.75, 69.8)), RED_DARK, 1.8)
    pen.line(((x0 + 2.1, 69.8), (50.2, 70.2), (x1 - 2.2, 69.4)), RED, .95)
    pen.line(((x0 + 1.3, 73.5), (50, 74.0), (x1 - 1, 73.25)), BRONZE, .83)
    if pen.direction != 'up':
        pen.polygon(((48.9, 69.0), (51.9, 69.4), (51.1 + sway * .48, 73.65), (48.9 + sway * .48, 73.5)),
                    RED_DARK)
        pen.line(((50.4, 69.9), (50.0 + sway * .48, 73.45)), RED, .8)
        # The narrow cloth window holds the dual hilts only where the hands reach them.
        for x in ((x1 - 2.0,) if side else (x0 + 2.2, x1 - 1.9)):
            pen.line(((x + .5, 67.5), (x, 70.4), (x - .65, 72.05)), LINEN, 1)
            pen.line(((x - .85, 69.3), (x + .65, 69.95)), LIGHT_GOLD, .8)


def render(part, direction, phase, slot, standing_slot):
    x, y = slot['frameOffset']
    base_x, base_y = standing_slot['frameOffset']
    sway = STEP[phase] * .34 if part == 'hair' else 0
    pen = Canvas(phase, direction, (x - base_x, y - base_y + sway))
    {'hair': hair, 'face': face, 'cloth': cloth}[part](pen)
    return pen.at_window(slot)
