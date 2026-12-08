"""Paint the gilded jade-heart toy mount's three independent views."""

from itertools import product
from pathlib import Path
import runpy

from PIL import Image, ImageChops, ImageOps


HERE = Path(__file__).resolve().parent
ART = runpy.run_path(str(HERE.parent / 'spring-native-flame-blade-and-illusion-staff-v1/prepare.py'))
Sprite, PROPS, MOTION, FIT, MASK, segment = (ART[key] for key in (
    'Sprite', 'PROPS', 'MOTION', 'FIT', 'MASK', 'segment'))
OUTLINE, BRONZE, GOLD, LIGHT = '#594336', '#a66b39', '#d9a74c', '#ffe0a1'
JADE, JADE_EDGE, TRACK = '#329778', '#215c50', '#54453d'


def carriage(size, direction, beat):
    if direction == 2:
        return ImageOps.mirror(carriage(size, 0, beat))
    paint = Sprite(size)
    width, height = size

    def at(point):
        x, y = point
        return x * width / 52, y * height / 80

    def poly(points, color):
        paint.polygon(tuple(at(p) for p in points), color)

    def oval(x, y, rx, ry, color, edge=None):
        paint.oval(at((x, y)), rx * width / 52, ry * height / 80, color, edge, 1.2)

    def line(points, color, weight=1):
        paint.line(tuple(at(p) for p in points), color, weight)

    side = direction == 0
    if side:
        oval(25, 70, 24.5, 9, TRACK, OUTLINE)
        oval(25, 69, 21, 6.9, BRONZE, GOLD)
        for x in (8, 18, 28, 38):
            oval(x, 69, 4.1, 4.4, OUTLINE, LIGHT)
            oval(x, 69, 1.65, 1.65, GOLD)
            line(((x - 1.7, 69 + beat % 2), (x + 1.1, 68 - beat % 2)), LIGHT, .8)
        poly(((1, 60), (6, 47), (24, 40), (43, 44), (48, 62), (38, 68), (5, 66)), OUTLINE)
        poly(((3, 60), (7, 49), (24, 42), (42, 46), (46, 60), (35, 64), (6, 64)), GOLD)
        poly(((10, 53), (24, 45), (33, 51), (34, 61), (9, 61)), BRONZE)
        line(((7, 53), (15, 48), (25, 45), (39, 49)), LIGHT, 1.3)
        oval(36, 57, 6.3, 4.6, JADE_EDGE, GOLD)
        oval(35.3, 55.8, 3.1, 1.8, JADE)
        pivot, muzzle = at((14, 26)), at((45, 8))
        barrel = lambda t, offset=0: segment(pivot, muzzle, t, offset)
        paint.polygon(tuple(barrel(t, s) for t, s in ((.04,-5),(.92,-5),(1,-4),(1,4),(.92,5),(.04,5))), OUTLINE)
        paint.polygon(tuple(barrel(t, s) for t, s in ((.10,-4),(.91,-4),(.99,-3),(.99,3),(.89,4),(.10,4))), GOLD)
        paint.line((barrel(.14,-2.55),barrel(.92,-2.55)), LIGHT, 1.1)
        for t in (.03,.38,.79,.98):
            paint.line((barrel(t,-4.15),barrel(t,4.15)), BRONZE, 2.1)
            paint.line((barrel(t+.026,-4),barrel(t+.026,4)), LIGHT, .8)
        oval(12, 26, 11, 12.5, GOLD, OUTLINE)
        oval(10.2, 27.4, 6.2, 6.9, JADE_EDGE, LIGHT)
        oval(10, 26, 3.7, 3.4, JADE)
    else:
        for x in (6, 46):
            oval(x, 69, 5.8, 10.4, TRACK, OUTLINE)
            line(((x - 3, 68), (x + 3, 68), (x + 2.3, 72), (x - 2.6, 72)), BRONZE, 1.1)
        poly(((11, 54), (15, 43), (26, 39), (37, 43), (41, 54), (43, 70),
              (36, 77), (14, 77), (9, 70)), OUTLINE)
        poly(((12, 54), (17, 44), (26, 42), (35, 44), (40, 54), (41, 70),
              (36, 74), (15, 74), (11, 70)), GOLD)
        line(((14, 56), (20, 50), (26, 48), (32, 50), (38, 56)), LIGHT, 1.35)
        oval(26, 65, 9, 6.5, JADE_EDGE, BRONZE)
        oval(26, 64, 6.4, 4.2, JADE, LIGHT)
        for x in (16, 36):
            oval(x, 69, 1.55, 1.55, LIGHT)
        oval(26, 33, 10.5, 7.3, GOLD, OUTLINE)
        poly(((21, 2), (31, 2), (32, 12), (34, 22), (35, 32), (30, 36),
              (22, 36), (17, 32), (18, 22), (20, 12)), OUTLINE)
        poly(((22, 3), (30, 3), (31, 13), (33, 23), (33, 31), (28, 34),
              (24, 34), (19, 31), (19, 24), (21, 13)), GOLD)
        for y, spread in ((10, 5.8), (20, 7), (29, 8)):
            line(((26 - spread, y), (26 + spread, y)), BRONZE, 2)
            line(((26 - spread+.6, y-1), (26 + spread-.4, y-1)), LIGHT, .85)
        oval(26, 7, 5.1, 5.5, BRONZE if direction == 1 else '#9b413f', LIGHT)
        if direction == 1:
            oval(26, 26, 4.4, 3.6, JADE_EDGE, LIGHT)
            oval(25.4, 24.9, 1.75, 1.35, JADE)
        else:
            poly(((23, 6), (24, 4.5), (26, 5.3), (28, 4.5), (29, 6), (26, 9)), '#ff9979')
    return paint.finish()


def fit(_art, source, row, _item, direction, beat, limits, cache):
    reference = [MASK(source, level) for level in MOTION['LEVELS']]
    bounds = reference[0].getbbox()
    if bounds is None:
        return Image.new('RGBA', source.size), {'projection': 'transparent slot'}
    x, y, right, bottom = bounds
    width, height = right - x, bottom - y
    key = (direction, beat, width, height)
    if key not in cache:
        cache[key] = carriage((width, height), direction, beat)
    art = cache[key]
    alpha = source.getchannel('A')
    cap = Image.new('L', source.size, 255)
    for _, level, face, _ in limits:
        original = alpha.point(lambda value: 255 if value >= level else 0)
        exposed = ImageChops.multiply(face, ImageChops.invert(original))
        cap = ImageChops.darker(cap, exposed.point(lambda value: level - 15 if value else 255))
    best = None
    for dx, dy in product((0, -1, 1, -2, 2), repeat=2):
        frame = Image.new('RGBA', source.size)
        frame.alpha_composite(art, (x + dx, y + dy))
        frame.putalpha(ImageChops.darker(frame.getchannel('A'), cap))
        score = FIT['evaluate'](frame, reference, limits, row['pixelMode'])
        if score is not None and (best is None or score > best[0]):
            best = score, frame, (dx, dy)
    if best is None or best[0] < .48:
        raise ValueError(f'Frame {row["index"]}: painted carriage overlap {best[0] if best else 0:.3f}')
    score, frame, offset = best
    return frame, {'projection': 'independent gilded carriage, jade plates and carved wheels',
                   'silhouetteScore': round(score, 4), 'offset': offset}


if __name__ == '__main__':
    MOTION['render'].__globals__['choose_pose'] = fit
    PROPS['main'](HERE, (3939,), __doc__)
