"""Paint jade frog and twin-lantern parade rovers for their native four-direction mounts."""

import argparse
import math
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
OPEN_WHEEL = runpy.run_path(str(HERE.parent / 'spring-native-open-wheel-cars-v1/prepare.py'))
BASE = OPEN_WHEEL['BASE']
VEHICLES = {3988: 48, 4289: 53}
IRON = '#202f2b'
JADE_DARK = '#184d45'
JADE = '#39876b'
JADE_LIGHT = '#83bc70'
GOLD_DARK = '#99602a'
GOLD = '#e2ad49'
GOLD_LIGHT = '#ffdb7e'
IVORY = '#fff0bb'
TRACK = '#253e3a'
TRACK_EDGE = '#698678'


class Canvas:
    def __init__(self):
        self.image = Image.new('RGBA', (416, 256))
        self.draw = ImageDraw.Draw(self.image)

    def line(self, points, color, weight=1):
        self.draw.line([(round(x * 4), round(y * 4)) for x, y in points],
                       fill=color, width=max(1, round(weight * 4)), joint='curve')

    def polygon(self, points, color, edge=IRON, weight=1.2):
        self.draw.polygon([(round(x * 4), round(y * 4)) for x, y in points], fill=color)
        if edge:
            self.line((*points, points[0]), edge, weight)

    def oval(self, rect, color, edge=None, weight=1):
        self.draw.ellipse(tuple(round(x * 4) for x in rect), fill=color, outline=edge,
                          width=max(1, round(weight * 4)))

    def lamp(self, x, y, rx, ry, glow, size=1):
        self.oval((x-rx,y-ry,x+rx,y+ry), GOLD_DARK, IRON, size)
        self.oval((x-rx*.81,y-ry*.83,x+rx*.81,y+ry*.83), GOLD, GOLD_LIGHT, size)
        self.oval((x-rx*.60,y-ry*.62,x+rx*.60,y+ry*.62), glow, JADE_DARK, size*.9)
        self.oval((x-rx*.38,y-ry*.38,x-rx*.03,y-ry*.02), IVORY)

    def track_side(self, x, y, w, h, beat, wheels):
        self.polygon(((x,y+7),(x+7,y+1),(x+w-12,y),(x+w-3,y+4),(x+w,y+h-9),
                      (x+w-7,y+h-2),(x+11,y+h),(x+3,y+h-5)), TRACK, IRON, 1.8)
        self.polygon(((x+7,y+6),(x+w-10,y+5),(x+w-5,y+8),(x+w-10,y+h-5),
                      (x+10,y+h-5),(x+5,y+h-10)), IRON, TRACK_EDGE, 1.2)
        for ix, radius in wheels:
            center_x, center_y = x+w*ix, y+h*.53
            self.oval((center_x-radius,center_y-radius,center_x+radius,center_y+radius),
                      '#314649', TRACK_EDGE, 1.1)
            self.oval((center_x-radius*.70,center_y-radius*.70,center_x+radius*.70,center_y+radius*.70),
                      JADE_DARK, GOLD, 1.1)
            angle = math.tau * (beat + 1) / 6
            self.line(((center_x, center_y),
                       (center_x+math.cos(angle)*radius*.46, center_y+math.sin(angle)*radius*.46)),
                      GOLD_LIGHT, 1.2)
            self.oval((center_x-1.5,center_y-1.5,center_x+1.5,center_y+1.5), GOLD_DARK)
        for offset in range(11+(beat % 3), w-7, 7):
            self.line(((x+offset,y+h-3),(x+offset+2,y+h-5)), TRACK_EDGE, 1)

    def track_end(self, x, y, w, h, beat, lean=0):
        self.polygon(((x+lean,y),(x+w-2+lean,y-2),(x+w,y+h-5),(x+w-3,y+h),
                      (x+2,y+h),(x,y+h-4)), TRACK, IRON, 1.7)
        for strip in range(5+(beat%3), h-3, 5):
            self.line(((x+2,y+strip),(x+w-3,y+strip-1)), TRACK_EDGE, 1.3)
        self.line(((x+3+lean,y+3),(x+4,y+h-5)), JADE_DARK, 1.9)

    def scallop(self, x, y, width, height):
        spans = ((x-width,y),(x-width*.80,y-height*.54),(x-width*.53,y-height*.74),
                 (x-width*.29,y-height*.46),(x,y-height),(x+width*.29,y-height*.46),
                 (x+width*.53,y-height*.74),(x+width*.80,y-height*.54),(x+width,y))
        self.line(spans, GOLD_DARK, 2.6)
        self.line(spans, GOLD_LIGHT, 1)


def frog(direction, beat):
    canvas = Canvas()
    oval, poly, line, lamp = canvas.oval, canvas.polygon, canvas.line, canvas.lamp
    oval((3,48,101,63), (23,45,40,95))
    if direction in (0, 2):
        canvas.track_side(17,40,83,17,beat, ((.20,5),(.55,5),(.85,5)))
        poly(((5,34),(12,25),(26,23),(29,19),(46,19),(58,22),(66,17),(78,16),
              (91,22),(97,31),(99,43),(88,47),(17,48),(7,41)), JADE_DARK)
        poly(((7,34),(15,27),(35,26),(58,25),(71,19),(83,19),(93,27),(95,35),
              (85,42),(61,41),(43,37),(15,42)), JADE)
        poly(((11,36),(30,29),(48,29),(60,31),(73,34),(91,35),(91,40),(80,48),
              (17,48),(10,43)), JADE, GOLD_DARK, 1.5)
        poly(((38,33),(50,29),(64,30),(74,33),(87,32),(88,39),(78,45),(65,44),
              (53,41),(43,43),(34,40)), IVORY, GOLD_DARK, 1.5)
        line(((12,40),(29,39),(44,44),(58,45),(72,46)), GOLD_LIGHT, 1.35)
        line(((8,34),(18,29),(35,27),(53,27)), JADE_LIGHT, 1.7)
        oval((66,11,89,31), GOLD_DARK, IRON, 1.5)
        oval((68,12,87,30), GOLD, GOLD_LIGHT, 1)
        oval((70,14,85,28), IVORY, JADE_DARK)
        oval((74,16,83,27), '#493223')
        oval((79,16,82,20), '#fffbe1')
        oval((87,31,94,36), '#f6a178', GOLD_DARK)
        lamp(22,37,4.5,4.2,'#56b48d')
        # A high outer pipe is kept at the back corner clear of the opening.
        poly(((6,24),(3,19),(8,13),(22,10),(26,15),(24,20),(15,23)), GOLD, GOLD_DARK)
        line(((6,18),(20,12)), GOLD_LIGHT, 1.4)
        oval((19,10,28,20), GOLD_LIGHT, GOLD_DARK)
        oval((21,12,26,18), JADE_DARK, IRON, .7)
        canvas.track_side(7,44,87,17,beat, ((.16,6),(.36,5),(.58,5),(.83,6)))
    else:
        canvas.track_end(6,30,22,30,beat,3)
        canvas.track_end(76,30,22,30,beat,-3)
        poly(((15,34),(29,24),(42,22),(63,22),(75,25),(89,34),(88,46),(78,55),
              (28,56),(17,49)), JADE_DARK, IRON, 1.8)
        poly(((19,33),(33,29),(44,29),(53,26),(62,29),(73,29),(85,33),(84,47),
              (75,51),(29,51),(19,47)), JADE, GOLD_DARK, 1.45)
        if direction == 3:
            for x in (28, 76):
                oval((x-10,15,x+10,33), GOLD_DARK, IRON, 1.2)
                oval((x-8,17,x+8,31), IVORY, GOLD_LIGHT)
                oval((x-4,20,x+4,29), '#4a3422')
                oval((x+1,20,x+3,23), '#fffbe1')
                oval((x-11,36,x-4,40), '#f5a37b', GOLD_DARK)
            poly(((25,42),(38,39),(46,34),(58,34),(66,39),(79,42),(76,46),(66,47),
                  (36,47),(28,46)), IVORY, GOLD_DARK)
            canvas.scallop(52,49,25,5)
            lamp(52,48,5,4,'#6bc29b')
        else:
            poly(((24,29),(35,22),(69,22),(80,29),(75,36),(28,36)), GOLD_DARK)
            poly(((28,29),(39,25),(65,25),(76,29),(71,34),(33,34)), JADE_DARK, GOLD_LIGHT, 1.1)
            for x in (38, 46, 54, 62):
                line(((x,28),(x+4,32)), JADE_LIGHT, 1.15)
            poly(((28,42),(38,39),(66,39),(76,42),(73,49),(31,49)), '#2e6753', GOLD_DARK)
            lamp(34,45,5,4,'#de824f')
            lamp(70,45,5,4,'#de824f')
            canvas.scallop(52,47,13,4)
        line(((23+beat,52),(29+beat,52)), JADE_LIGHT, 1.2)
    return ImageOps.mirror(canvas.image) if direction == 2 else canvas.image


def twin(direction, beat):
    canvas = Canvas()
    oval, poly, line, lamp = canvas.oval, canvas.polygon, canvas.line, canvas.lamp
    oval((1,51,103,62), (26,47,44,92))
    light = ('#7bc796','#9ce2aa','#b4ecd2','#94d7ab','#75bf90','#6aaa87')[beat]
    if direction in (0, 2):
        canvas.track_side(4,44,83,14,beat, ((.18,5),(.46,4),(.73,5)))
        poly(((3,40),(8,33),(20,29),(74,30),(90,33),(99,39),(101,48),(88,53),
              (13,53),(3,48)), GOLD_DARK)
        poly(((7,39),(20,34),(39,32),(55,34),(73,33),(89,36),(96,42),(87,46),
              (16,47),(7,44)), GOLD, GOLD_LIGHT, .9)
        poly(((13,37),(30,34),(40,37),(37,41),(22,42),(13,41)), JADE, GOLD_DARK, .9)
        poly(((66,36),(77,35),(87,37),(89,41),(77,43),(66,40)), JADE, GOLD_DARK, .9)
        oval((18,20,66,40), GOLD_DARK, IRON, 1.5)
        oval((20,20,64,36), GOLD, GOLD_LIGHT, 1)
        poly(((25,25),(37,21),(51,22),(56,25),(53,27),(40,27),(30,30)), '#f7c765')
        oval((32,23,52,30), JADE, GOLD_DARK)
        line(((33,24),(44,24),(48,26)), JADE_LIGHT, 1)
        for x,y,length in ((57,21,40),(51,30,41)):
            poly(((x,y-3),(x+length-6,y-4),(x+length,y-2),(x+length,y+3),
                  (x+length-7,y+5),(x,y+4)), JADE_DARK, IRON, 1.2)
            poly(((x+2,y-2),(x+length-4,y-2),(x+length-4,y+1),
                  (x+3,y+2)), JADE, None)
            for stop in (x+10,x+length-10):
                line(((stop,y-3),(stop+1,y+4)), GOLD, 2.7)
                line(((stop-1,y-2),(stop,y)), GOLD_LIGHT, 1)
            lamp(x+length-1,y,4,4.8,light,.68)
        canvas.track_side(9,45,89,16,beat, ((.14,6),(.32,4),(.49,4),(.66,4),(.83,6)))
        canvas.scallop(31,39,8,3)
    else:
        canvas.track_end(4,35,24,25,beat,3)
        canvas.track_end(76,35,24,25,beat,-3)
        poly(((16,34),(27,26),(39,24),(66,24),(77,26),(89,34),(89,46),(78,55),
              (25,55),(15,46)), GOLD_DARK, IRON, 1.7)
        poly(((18,35),(30,30),(38,34),(65,34),(73,30),(86,35),(84,46),(75,51),
              (28,51),(20,46)), GOLD, GOLD_LIGHT, 1.1)
        if direction == 3:
            oval((22,14,82,42), GOLD_DARK, IRON, 1.7)
            oval((25,16,79,38), GOLD, GOLD_LIGHT, 1)
            for x in (37, 67):
                oval((x-13,16,x+13,33), JADE_DARK, GOLD_LIGHT, 1)
                lamp(x,28,9,9,light)
            canvas.scallop(52,50,22,5)
            lamp(52,49,4.5,3.5,'#5eae83')
        else:
            poly(((24,29),(35,19),(69,19),(80,29),(74,36),(29,36)), GOLD, GOLD_LIGHT)
            poly(((31,28),(39,23),(65,23),(72,28),(69,34),(35,34)), JADE_DARK, GOLD_DARK)
            for x in (40, 47, 54, 61):
                line(((x,26),(x+1,31)), JADE_LIGHT, 1.2)
            poly(((26,43),(35,39),(69,39),(78,43),(76,48),(28,48)), JADE_DARK, GOLD_DARK)
            lamp(36,44,5,4,'#d89452')
            lamp(68,44,5,4,'#d89452')
            line(((48+beat,46),(51+beat,46)), GOLD_LIGHT, 1.25)
    return ImageOps.mirror(canvas.image) if direction == 2 else canvas.image


def paint(item, direction, beat):
    return (frog if item == 3988 else twin)(direction, beat)


def register(view, original, beat, checks, mode, item):
    return OPEN_WHEEL['register'](view, original, beat, checks, mode, item, painter=paint)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback', type=Path)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    args = parser.parse_args()
    build = BASE['build']
    build.__globals__.update(HERE=HERE, ITEMS=VEHICLES, local_fit=register,
                             distinct_views=lambda _item, _icon: tuple(range(4)), __doc__=__doc__)
    result = build(args.from_readback, args.check)
    if len(result[3]) != 2 * len(VEHICLES):
        parser.exit(1, 'Every rover must retain both native motion routes.\n')
    if args.fixture:
        BASE['CAP']['exercise'](*result, args.check)


if __name__ == '__main__':
    main()
