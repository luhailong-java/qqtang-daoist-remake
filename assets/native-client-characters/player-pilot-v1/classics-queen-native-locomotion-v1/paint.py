"""Draw the project's Queen of Women's Kingdom in four original native directions."""

from pathlib import Path
import runpy


PILOT = Path(__file__).resolve().parent.parent
Cel = runpy.run_path(str(PILOT / 'classics-xiao-qiao-native-locomotion-v1/paint.py'))['Cel']
DIRECTIONS = ('right', 'up', 'left', 'down')
SWAY = (0, -4, -6, 0, 4, 6)
SWATCHES = {
    'darkHair': (574, 476), 'midHair': (636, 488), 'gold': (779, 288),
    'goldLight': (856, 797), 'skin': (833, 664), 'ivory': (1047, 991),
    'rose': (714, 1048), 'jade': (806, 867), 'royalRed': (873, 1034),
}
ACCENTS = {
    'ink': '#412b27', 'hairGlint': '#8a6555', 'hairDeep': '#312620', 'goldEdge': '#995c29',
    'goldSoft': '#ebba6d', 'cream': '#f7dfbe', 'white': '#fff5e7', 'jadeLight': '#9ecba0',
    'jadeDeep': '#385a44', 'skinShade': '#d78b6b', 'cheek': '#f2ad8d', 'roseShade': '#a65550',
    'roseLight': '#f5b7a7', 'pupil': '#36241c', 'iris': '#835033', 'brow': '#5e392c',
}


def palette(master):
    colors = ACCENTS.copy()
    for name, point in SWATCHES.items():
        red, green, blue, alpha = master.getpixel(point)
        if alpha < 224:
            raise ValueError(f'The Queen master changed at its {name} swatch')
        colors[name] = (red, green, blue)
    return colors


def flower(cel, x, y):
    for dx, dy in ((-5, -3), (0, -7), (5, -3), (4, 3), (-4, 3)):
        cel.oval((x+dx-3, y+dy-2, x+dx+3, y+dy+3), 'cream', 'goldEdge', 1)
    cel.oval((x-3, y-2, x+3, y+3), 'jadeLight', 'goldSoft', 1)


def hair(cel, direction, phase):
    sway = SWAY[phase]
    if direction == 'right':
        bun = (10, 4, 64, 64)
        shape = [(8, 34), (24, 19), (51, 13), (76, 21), (90, 38), (94, 47), (87, 47), (77, 39),
                 (65, 37), (54, 45), (47, 59), (44, 78), (34+sway, 91), (17, 93), (10, 76), (5, 55)]
        rolls = [(9, 48), (22, 55), (36, 52), (48, 43), (55, 30), (70, 27), (82, 33)]
        ribbons = [(18, 67), (12+sway, 83), (19+sway, 96), (34+sway, 92)]
        anchor = (18, 39)
    elif direction == 'left':
        bun = (37, 4, 91, 61)
        shape = [(9, 44), (16, 28), (34, 16), (56, 13), (79, 20), (92, 35), (96, 53), (93, 75),
                 (87+sway, 90), (71+sway, 94), (57, 80), (53, 63), (45, 48), (35, 40), (24, 40), (14, 51)]
        rolls = [(16, 35), (32, 28), (46, 30), (61, 46), (72, 51), (84, 49), (91, 41)]
        ribbons = [(81, 67), (87+sway, 82), (81+sway, 95), (66+sway, 94)]
        anchor = (83, 46)
    elif direction == 'up':
        bun = (23, 3, 77, 60)
        shape = [(6, 46), (15, 29), (35, 17), (63, 16), (85, 28), (94, 45), (94, 69),
                 (87+sway, 87), (73+sway, 91), (58+sway, 88), (43+sway, 89), (23+sway, 92), (8, 75)]
        rolls = [(10, 46), (25, 37), (39, 36), (50, 43), (61, 35), (77, 37), (90, 48)]
        ribbons = [(62, 64), (74+sway, 78), (86+sway, 90), (72+sway, 98)]
        anchor = (28, 34)
    else:
        bun = (15, 3, 71, 58)
        shape = [(7, 42), (19, 25), (36, 17), (57, 17), (78, 26), (90, 44), (92, 67), (87, 84),
                 (78+sway, 88), (78, 75), (82, 61), (78, 48), (68, 38), (54, 41), (49, 47),
                 (44, 42), (31, 39), (20, 50), (17, 63), (22, 79), (18+sway, 92), (9, 82)]
        rolls = [(11, 48), (28, 33), (43, 33), (49, 40), (57, 33), (72, 34), (87, 48)]
        ribbons = [(20, 66), (11+sway, 78), (12+sway, 98), (27+sway, 93)]
        anchor = (19, 40)
    cel.oval(bun, 'hairDeep', 'ink', 3)
    left, top, right, bottom = bun
    cel.oval((left+7, top+5, right-9, bottom-9), 'midHair')
    cel.polygon(ribbons, 'rose', 'roseShade', 2)
    cel.line(ribbons[:3], 'cream', 3)
    cel.polygon(shape, 'darkHair', 'ink', 3)
    if direction == 'up':
        for x, y in ((26, 50), (50, 42), (73, 49)):
            cel.line([(x, y), (x-4+sway//2, y+15), (x-12+sway, y+30)], 'midHair', 6)
            cel.line([(x-2, y+1), (x-5+sway//2, y+14), (x-10+sway, y+23)], 'hairGlint', 2)
    cel.line(rolls, 'midHair', 7)
    cel.line([(x, y-3) for x, y in rolls], 'hairGlint', 2)
    band = [(x, y-12) for x, y in rolls[1:-1]]
    cel.line(band, 'goldEdge', 4)
    cel.line([(x, y-1) for x, y in band], 'gold', 2)
    flower(cel, *anchor)


def cap(cel, direction, phase):
    center = {'right': 61, 'up': 48, 'left': 38, 'down': 50}[direction]
    bow = (0, 2, 2 if direction in ('right', 'left') else 4, 0, -2, -4)[phase]
    if direction == 'up':
        cel.polygon([(10, 69), (20, 58), (29, 50+bow), (39, 21), (49, 29), (62, 14), (67, 40),
                     (78, 52), (91, 67), (80, 87), (48, 90), (20, 85)], 'goldEdge', 'ink', 3)
        cel.line([(17, 73), (34, 67), (52, 73), (71, 64), (83, 72)], 'goldLight', 9)
        cel.oval((43, 47, 57, 69), 'jadeDeep', 'goldSoft', 2)
        return
    points = [(9, 75), (16, 62), (31, 57), (25, 49), (16, 28), (21, 17+bow), (32, 29),
              (45, 38), (center-8, 56), (center, 34), (center+4, 21), (center+15, 26),
              (center+8, 33), (center+8, 54), (78, 37), (84, 22-bow), (91, 35), (85, 59),
              (94, 72), (80, 89), (center, 94), (23, 87)]
    cel.polygon(points, 'gold', 'goldEdge', 4)
    cel.line([(22, 28), (32, 42), (42, 48), (center-5, 65)], 'goldLight', 5)
    cel.line([(86, 31), (79, 45), (70, 50), (center+8, 65)], 'goldSoft', 4)
    cel.oval((center-12, 59, center+12, 87), 'jadeDeep', 'goldLight', 3)
    cel.oval((center-10, 61, center+10, 82), 'jade')
    cel.oval((center-6+bow, 63, center+1+bow, 69), 'jadeLight')


def visage(cel, direction, phase):
    drift = (0, 2, -3, 1, 4, -1)[phase]
    if direction == 'up':
        cel.oval((6, 29, 94, 89), 'skinShade', 'ink', 2)
        cel.oval((19, 38, 82, 92), 'skin')
        cel.line([(21, 48), (32+drift, 56), (64, 54), (79, 48)], 'midHair', 4)
        return
    contour = {'right': [(8, 45),(19, 22),(38, 12),(64, 12),(82, 23),(90, 43),(92, 52),(99, 59),
                         (94, 66),(88, 81),(73, 91),(53, 93),(32, 89),(17, 79),(9, 65)],
               'left': [(9, 47),(17, 25),(36, 14),(61, 12),(81, 23),(91, 41),(92, 65),(82, 80),
                        (67, 90),(46, 94),(27, 91),(13, 81),(7, 64),(1, 60),(7, 54)],
               'down': [(8, 42),(17, 24),(34, 15),(65, 15),(81, 24),(92, 43),(93, 67),
                        (86, 82),(72, 91),(49, 94),(27, 91),(13, 82),(7, 66)]}[direction]
    cel.polygon(contour, 'skinShade', 'ink', 2)
    center = {'right': 60, 'left': 39, 'down': 50}[direction]
    cel.oval((center-31, 22, center+30, 89), 'skin')
    eye_points = {'right': (73,), 'left': (26,), 'down': (34, 67)}[direction]
    y = 62+drift
    for x in eye_points:
        cel.line([(x-8, y-13), (x-3, y-16), (x+6, y-15), (x+8, y-12)], 'brow', 2)
        cel.oval((x-8, y+10, x+7, y+16), 'cheek')
        if phase == 3:
            cel.line([(x-8, y), (x-2, y+3), (x+6, y+1)], 'ink', 3)
        else:
            cel.oval((x-9, y-8, x+9, y+8), 'white', 'ink', 1)
            cel.line([(x-9, y-3), (x-5, y-7), (x+6, y-7), (x+8, y-9)], 'ink', 2)
            cel.oval((x-3, y-7, x+6, y+8), 'iris')
            cel.oval((x, y-5, x+5, y+3), 'pupil')
            cel.oval((x+1, y-5, x+4, y-2), 'white')
    jewel = {'right': 82, 'left': 18, 'down': 50}[direction]
    cel.polygon([(jewel-4, 40), (jewel, 33), (jewel+4, 40), (jewel, 46)], 'royalRed')
    if direction == 'down':
        cel.polygon([(jewel-8, 39), (jewel-5, 46), (jewel-9, 43)], 'royalRed')
        cel.polygon([(jewel+8, 39), (jewel+5, 46), (jewel+9, 43)], 'royalRed')
    mouth = {'right': 78, 'left': 21, 'down': 50}[direction]
    cel.line([(mouth-5, 81+drift), (mouth, 84+drift), (mouth+5, 81+drift)], 'roseShade', 2)
    for x in ({'right': (21,), 'left': (80,), 'down': (12, 88)}[direction]):
        cel.oval((x-3, 72, x+3, 78), 'goldLight', 'goldEdge', 1)
        cel.oval((x-4, 78, x+4, 92), 'jade', 'goldEdge', 1)
        cel.oval((x-2, 80, x+1, 85), 'jadeLight')


def robe(cel, direction, phase):
    sway = SWAY[phase]
    cel.polygon([(10, 83), (15, 44), (23, 25), (37, 15), (62, 14), (77, 25), (84, 48),
                 (91, 79), (78+sway, 92), (66+sway, 97), (26+sway, 95)], 'rose', 'roseShade', 3)
    cel.polygon([(30, 60), (37, 44), (64, 43), (72, 63), (65+sway, 91), (36+sway, 91)],
                'ivory', 'goldSoft', 2)
    if direction == 'up':
        cel.line([(25, 33), (38, 25), (65, 25), (76, 34)], 'goldLight', 6)
        cel.line([(20, 63), (42, 70), (59, 69), (79, 59)], 'jadeDeep', 7)
        cel.polygon([(50, 67), (69, 60), (75, 70), (67, 75), (72+sway, 88), (56, 77),
                     (44, 90), (40, 77), (27, 74), (35, 62)], 'jade', 'jadeDeep', 2)
    else:
        sleeve = [(20, 28), (39, 26), (49, 45), (43, 66), (23+sway, 83), (15, 73)]
        if direction == 'left':
            sleeve = [(74, 26), (61, 26), (53, 45), (56, 64), (74+sway, 86), (85, 77)]
        cel.polygon(sleeve, 'ivory', 'goldSoft', 3)
        cel.line([(30, 52), (48, 61), (64, 59), (77, 52)], 'jadeDeep', 9)
        cel.oval((43, 52, 57, 68), 'jade', 'goldLight', 3)
        cel.line([(44, 67), (44+sway, 84)], 'royalRed', 4)
        cel.line([(55, 67), (55+sway, 83)], 'royalRed', 4)
        hand = {'right': 69, 'left': 28, 'down': 72}[direction]
        cel.line([(hand-7, 69), (hand+4, 44), (hand+7, 30)], 'goldEdge', 9)
        cel.line([(hand-7, 68), (hand+4, 44), (hand+7, 30)], 'jade', 5)
        for dx, dy in ((-6, 0), (0, -5), (7, 0)):
            cel.oval((hand+dx, 26+dy, hand+12+dx, 42+dy), 'jadeLight', 'goldSoft', 2)
        cel.oval((hand-6, 50, hand+3, 62), 'skin', 'skinShade', 1)
    cel.line([(20+sway, 83), (34+sway, 90), (66+sway, 89), (82+sway, 81)], 'goldLight', 4)


def shoes(cel, direction, phase):
    x_positions = {'right': ((39, 59), (23, 74), (26, 69), (39, 59), (25, 73), (32, 70)),
                   'left': ((39, 59), (25, 76), (31, 72), (39, 59), (24, 72), (30, 68)),
                   'up': ((31, 70), (28, 71), (33, 67), (31, 70), (37, 65), (34, 70)),
                   'down': ((30, 69), (29, 68), (33, 66), (30, 69), (36, 63), (33, 66))}[direction]
    lift = (0, -13, -22, 0, 14, 21)[phase]
    toes = {'right': (4, 9), 'left': (-9, -4), 'up': (0, 0), 'down': (-1, 2)}[direction]
    soles = [(x_positions[phase][0], 83+min(0,lift), toes[0]),
             (x_positions[phase][1], 83-max(0,lift), toes[1])]
    for x, y, toe in sorted(soles,key=lambda boot:boot[1]):
        cel.polygon([(x-13,y-32),(x+8,y-34),(x+14,y-21),(x+21+toe,y-12),(x+16+toe,y+4),
                     (x-14,y+6),(x-18,y-5)], 'jadeDeep', 'ink', 3)
        cel.polygon([(x-9,y-29),(x+7,y-30),(x+12,y-17),(x+6,y-9),(x-9,y-7)], 'jade')
        cel.line([(x-12,y-20),(x,y-23),(x+11,y-18)], 'gold', 6)
        cel.line([(x-14,y+1),(x+14+toe,y)], 'goldEdge', 6)
        cel.oval((x+toe-3,y-13,x+toe+10,y-4), 'goldLight', 'goldSoft', 2)


def draw(part, direction, phase, colors):
    cel = Cel(colors)
    {'hair': hair, 'face': visage, 'cloth': robe, 'leg': shoes, 'cap': cap}[part](cel, direction, phase)
    return cel.image
