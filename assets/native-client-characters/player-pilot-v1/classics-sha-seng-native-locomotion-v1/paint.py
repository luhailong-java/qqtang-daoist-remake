"""Draw Sha Seng's circlet, beard, traveling robes and ring staff on the native grid."""

from pathlib import Path
import runpy


PILOT = Path(__file__).resolve().parents[1]
PAINTER = runpy.run_path(str(PILOT / 'classics-sun-shangxiang-native-locomotion-v1/paint.py'))
Canvas, STEP = PAINTER['Canvas'], PAINTER['STEP']
INK = '#2c2423'
HAIR, HAIR_LIGHT, HAIR_RIM = '#3c322e', '#53443e', '#776052'
BEARD, BEARD_LIGHT = '#50362b', '#79503b'
SAND_SKIN, SKIN, GLOW = '#ab684b', '#da976d', '#f2bc88'
FOG, NAVY, INDIGO = '#55717b', '#334f64', '#263952'
SAND_DARK, SAND, LINEN = '#a87751', '#dab68a', '#f2d6a8'
COPPER, GOLD, GILT = '#995f34', '#d6a363', '#f7d186'
RED, DEEP_RED = '#b24c38', '#77332d'
SHOE_COLORS = {
    'BOOT': '#57433b', 'BOOT_SHADE': '#322a29', 'SOLE': '#27232a',
    'GOLD': '#c09263', 'GOLD_DARK': '#936642', 'SILK_DARK': '#324959',
    'SILK_LIGHT': '#6e8381', 'RED_DARK': '#6d3a31',
}


def circlet(pen, side, rear):
    if side:
        ring = ((34.4, 42), (39.0, 38.7), (45.6, 36.9), (53.8, 37.1), (61.2, 40.1),
                (63.1, 42.1))
        ornament = 57.1, 37.9
    elif rear:
        ring = ((32.2, 41), (39.7, 38.9), (49.8, 37.4), (60.6, 38.9), (67.3, 41.0))
        ornament = 50.1, 38.7
    else:
        ring = ((32.7, 42.0), (39.0, 38.9), (50.0, 36.4), (61.7, 38.4), (67.2, 41.9))
        ornament = 50.0, 37.2
    pen.line(ring, INK, 3.6)
    pen.line(ring, COPPER, 2.7)
    pen.line(tuple((x, y - .48) for x, y in ring), GOLD, 1.25)
    x, y = ornament
    pen.oval((x - 2.15, y - 1.6, x + 2.25, y + 2.45), COPPER, INK, .65)
    pen.oval((x - 1.38, y - .95, x + 1.2, y + 1.4), GILT)
    pen.oval((x - .5, y - .25, x + .48, y + .75), '#b15e37')


def hair(pen):
    side = pen.direction in ('right', 'left')
    rear = pen.direction == 'up'
    sway = STEP[pen.phase]
    if side:
        pen.polygon(((30.7, 37.0), (34.1, 30.7), (43.2, 27.1), (53.9, 27.8), (61.2, 32.6),
                     (63.7, 37.6), (61.2, 43.2), (52.8, 42.4), (46.8, 46.8),
                     (45.5, 54.5), (39.3, 58.2), (36.3 + sway * .42, 60.4),
                     (31.6, 55.3), (31.1, 50.2)), HAIR, INK, 1.6)
        pen.line(((33.6, 36.9), (39.4, 32.5), (47.2, 31.8), (54.7, 32.7), (60.9, 36.6)), HAIR_RIM, 1.22)
        pen.line(((35.2, 46.1), (35.7, 54.7), (38.8 + sway * .38, 55.4)), HAIR_LIGHT, 1.1)
        pen.line(((42.4, 29.2), (47.4, 28.4), (52.0, 29.3)), HAIR_RIM, .74)
        pen.oval((37.3, 26.2, 47.4, 32.1), HAIR, INK, 1)
        circlet(pen, True, False)
        return
    if rear:
        pen.polygon(((36.1, 50.5), (43.0, 51.0), (49.0, 55.2), (57.7, 51.2), (63.4, 51.3),
                     (64.0, 59.6), (61.3, 63.0), (55.6, 63.7), (50.5, 64.4), (44.1, 64.0),
                     (38.7, 63.4), (36.4, 61.1)), HAIR, INK, 1.25)
        pen.polygon(((31.8, 37.0), (36.7, 29.6), (45.4, 27.2), (54.9, 27.2), (63, 30),
                     (68.6, 37.2), (67.6, 53.3), (65.1, 57.7), (60.7, 59.9),
                     (53, 59.4), (49.8, 62.2), (44.8, 59.3), (37.8, 60.3),
                     (33.2, 56.1)), HAIR, INK, 1.45)
        pen.oval((41.3, 23.7, 57.5, 33.6), HAIR, INK, 1.05)
        pen.line(((44.2, 27), (49, 26.1), (54.4, 27.5)), HAIR_RIM, 1.2)
        pen.line(((38, 46), (40.8, 53.7), (45, 56.8), (42.7, 61.0)), HAIR_LIGHT, 1.2)
        pen.line(((52, 46), (52.9 + sway * .38, 52.6), (51.6, 57.8), (51.8, 62.0)), HAIR_RIM, .9)
        pen.line(((62.9, 46), (60.3, 53.7), (56.9, 56.6), (57.5, 60.3)), HAIR_LIGHT, 1.05)
        circlet(pen, False, True)
        return
    pen.polygon(((31.9, 36.7), (37.7, 29.8), (44.8, 26.6), (55.9, 27), (63.1, 30.6),
                 (67.8, 36.5), (68, 48.6), (65.4, 52), (63.8, 45.5), (59.9, 41.8),
                 (52.5, 40.2), (46.9, 40.2), (40.4, 42.1), (36.6, 46), (34.6, 52),
                 (31.9, 48.9)), HAIR, INK, 1.35)
    pen.oval((41, 24.0, 56, 31.9), HAIR, INK, 1.1)
    pen.line(((35, 36.1), (41.4, 33.6), (47.6, 32.5), (55.2, 32.9), (62.7, 35.6)), HAIR_RIM, 1.05)
    pen.line(((44.0, 26.5), (48.4, 25.7), (52.8, 26.4)), HAIR_LIGHT, 1.15)
    circlet(pen, False, False)


def brow_and_eye(pen, x, angle):
    pen.line(((x - 4.9, 44.2 - angle), (x - 1.1, 43.1), (x + 3.9, 44.3 + angle)), BEARD, 1.5)
    pen.oval((x - 3.7, 46.1, x + 3.4, 51.1), '#ffdfab', BEARD, .78)
    pen.oval((x - .5, 46.1, x + 3.0, 50.8), INK)
    pen.oval((x + .6, 46.4, x + 1.45, 47.8), '#fff0c4')


def face(pen):
    side = pen.direction in ('right', 'left')
    if pen.direction == 'up':
        # The native rear face ends at y38. The rear silk, circlet and nape live on hair.
        pen.oval((33.8, 27.2, 67, 42.3), HAIR, INK, 1)
        pen.line(((39.6, 35.5), (48.5, 32.5), (57.5, 33.6), (62, 35.8)), HAIR_RIM, .9)
        return
    if side:
        pen.polygon(((35.7, 37), (43.7, 31), (54.4, 31.7), (61.8, 36.7), (62.5, 46.6),
                     (66.0, 51), (65.9, 54.7), (62.8, 58.5), (58.5, 61.6), (46.8, 62),
                     (41.4, 60.4), (35.7, 53.2)), SAND_SKIN, INK, 1.2)
        pen.oval((39, 34.2, 63.2, 59.6), SKIN)
        pen.oval((47, 36.2, 64.0, 54.9), GLOW)
        pen.oval((40.4, 46.1, 46.5, 54.8), SKIN, SAND_SKIN, .9)
        pen.line(((41.9, 49.3), (44.8, 50.4), (43.1, 53.1)), SAND_SKIN, .78)
        brow_and_eye(pen, 58.2, .15)
        pen.polygon(((42.7, 52.3), (46.9, 55.7), (51.6, 55.7), (57.2, 54.4), (60.4, 53),
                     (64.7, 53.9), (63.8, 55.7), (62.4, 60.2), (58.3, 62.8), (50.0, 63),
                     (46.1, 60.6), (43.4, 60.4)), BEARD, INK, .65)
        pen.line(((49, 58), (55, 59), (60.1, 57.4)), BEARD_LIGHT, .91)
        pen.line(((58.8, 55.7), (63.1, 55.9)), '#c48868', .71)
        return
    for x in (33.4, 66.5):
        pen.oval((x - 2.2, 44.8, x + 2.2, 54.0), SKIN, SAND_SKIN, .8)
    pen.oval((34.0, 31.0, 66.0, 63.6), SAND_SKIN, INK, 1.35)
    pen.oval((36.0, 32.5, 63.8, 60.9), SKIN)
    pen.oval((39.0, 35.5, 61.3, 57.7), GLOW)
    brow_and_eye(pen, 42.8, -.42)
    brow_and_eye(pen, 57.1, .42)
    pen.line(((50.5, 47.6), (48.8, 51.3), (51.6, 51.6)), SAND_SKIN, .85)
    pen.polygon(((36.9, 49.3), (41.2, 54.3), (46.5, 53.4), (49.6, 52.7), (53.3, 53.2),
                 (58.2, 55.0), (62.0, 50.2), (62.3, 55.9), (60.3, 60.4), (55.6, 62.5),
                 (50, 64.3), (43.6, 62.4), (39.5, 60.4), (37.3, 56.3)), BEARD, INK, .72)
    pen.line(((40.9, 57.5), (44.2, 59.0), (49.2, 61.5)), BEARD_LIGHT, .9)
    pen.line(((52.4, 61.7), (56.4, 59.6), (60.3, 56.3)), BEARD_LIGHT, .9)
    pen.line(((46.8, 55.7), (50.0, 56.6), (53.1, 55.7)), '#c48868', .82)


def staff(pen, x, top, swing):
    crown_x = x + swing
    rail = ((crown_x, top + 3.8), (x, top + 10), (x - .18, top + 14.2))
    pen.line(rail, INK, 1.85)
    pen.line(rail, COPPER, 1.18)
    pen.line(((crown_x - .27, top + 4.5), (x - .26, top + 10.2), (x - .43, top + 13.7)), GOLD, .65)
    pen.oval((crown_x - 2.85, top, crown_x + 2.85, top + 5.6), None, INK, 1.65)
    pen.oval((crown_x - 2.59, top + .27, crown_x + 2.59, top + 5.4), None, GOLD, 1.2)
    pen.line(((crown_x - 1.67, top + .85), (crown_x, top + .32), (crown_x + 1.48, top + .95)), GILT, .7)
    pen.line(((crown_x - 2.45, top + 4.25), (crown_x - 2.48, top + 6.0)), GILT, .63)
    pen.line(((crown_x + 2.42, top + 4.15), (crown_x + 2.4, top + 5.92)), GOLD, .58)
    pen.oval((x - 1.3, top + 13.0, x + 1.0, top + 14.6), GOLD, COPPER, .51)


def cloth(pen):
    side = pen.direction in ('right', 'left')
    backward = pen.direction == 'up'
    sway = STEP[pen.phase]
    x0, x1 = (41.5, 59.1) if side else (36.9, 63.0)
    top = 63.45 if side else 65.15
    bottom = 77.8 if side else 79.0
    pen.polygon(((x0 + 1.85, top + .35), (x1 - 1.9, top + .4), (x1 - .25, top + 4.6),
                 (x1 - 1.85, top + 9.0), (x1 - .5, bottom - 1.0), (x1 - 4.7, bottom),
                 (x0 + 3.2, bottom), (x0 + .7, bottom - 1.0), (x0 + 1.8, top + 9.0),
                 (x0, top + 4.5)), INDIGO, INK, 1.05)
    if backward:
        pen.polygon(((x0 + 3.8, top + .8), (x1 - 4.4, top + .6), (x1 - 4.2, top + 6.1),
                     (x1 - 2.4, bottom - 1.6), (x0 + 2.0, bottom - 1.6), (x0 + 3.4, top + 6.6)), NAVY)
        pen.line(((44.5, top + 2), (45.4 + sway * .45, top + 6.8), (44.1 + sway * .35, bottom - 2)), FOG, 1.05)
        pen.line(((55.0, top + 2), (54.1 + sway * .45, top + 6.9), (54.7 + sway * .30, bottom - 2)), INDIGO, 1.0)
    else:
        pen.polygon(((x0 + 4.4, top + 1), (x1 - 5.2, top + .85), (x1 - 5, top + 6.7),
                     (x1 - 2.6, bottom - 1.5), (x0 + 3.15, bottom - 1.3), (x0 + 4.8, top + 6.9)), SAND)
        pen.polygon(((x0 + 3.4, top + 1.3), (x0 + 5.8, top + .65), (x1 - 4.3, top + 5.25),
                     (x1 - 4.5, top + 7.5), (x0 + 3.1, top + 4.0)), LINEN)
        pen.line(((x0 + 4.1, top + 2.6), (x0 + 9.8, top + 4.6), (x1 - 3.9, top + 7.0)), NAVY, 1.55)
        pen.line(((x0 + 4.8, top + 2.4), (x0 + 9.9, top + 4.2), (x1 - 4.3, top + 6.2)), FOG, .73)
        for x, gain in ((x0 + 4.4, .3), (x0 + 7.3, 1.1), (x1 - 7.2, 1.3), (x1 - 4.3, .55)):
            y = top + gain
            pen.oval((x - .87, y - .75, x + .92, y + 1.0), BEARD, INK, .49)
            pen.oval((x - .45, y - .45, x + .4, y + .31), COPPER)
    pen.line(((x0 + 2.1, top + 7.4), (50.0, top + 8.5), (x1 - 1.95, top + 7.4)), DEEP_RED, 2.0)
    pen.line(((x0 + 2.34, top + 7.0), (50.1, top + 8.0), (x1 - 2.05, top + 7.1)), RED, 1)
    if not backward:
        pen.polygon(((49.2, top + 7.9), (52.4, top + 7.3), (52.0 + sway, bottom - 1.95),
                     (49.65 + sway, bottom - 1.15)), DEEP_RED, INK, .45)
        pen.line(((50.95, top + 8.1), (50.7 + sway, bottom - 1.9)), RED, .82)
    pen.line(((x0 + 3.0, bottom - 1.15), (50.1, bottom - .95), (x1 - 3.1, bottom - 1.55)), GOLD, .88)
    x = x1 - 2.6 if side else x1 - 3.6 if backward else x0 + 3.25
    staff(pen, x, top + .2, sway * .28)
    pen.oval((x - 1.15, top + 6.8, x + .9, top + 9.3), SKIN, SAND_SKIN, .55)


def render(part, direction, phase, slot, standing_slot):
    x, y = slot['frameOffset']
    sx, sy = standing_slot['frameOffset']
    sway = STEP[phase] * .28 if part == 'hair' else 0
    pen = Canvas(phase, direction, (x - sx, y - sy + sway))
    {'hair': hair, 'face': face, 'cloth': cloth}[part](pen)
    return pen.at_window(slot)
