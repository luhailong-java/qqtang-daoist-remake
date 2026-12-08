"""Paint the native horn rover with four-direction seat registration."""

import argparse
from pathlib import Path
import runpy

from PIL import Image, ImageOps


HERE = Path(__file__).resolve().parent
ROVERS = runpy.run_path(str(HERE.parent / 'spring-native-frog-and-twin-lantern-rovers-v1/prepare.py'))
BASE = ROVERS['BASE']
Canvas = ROVERS['Canvas']
IRON = ROVERS['IRON']
GOLD_DARK = ROVERS['GOLD_DARK']
GOLD = ROVERS['GOLD']
GOLD_LIGHT = ROVERS['GOLD_LIGHT']
JADE_DARK = ROVERS['JADE_DARK']
JADE = ROVERS['JADE']
JADE_LIGHT = ROVERS['JADE_LIGHT']
IVORY = ROVERS['IVORY']
VEHICLES = {4290: 54}
BEACON = ('#69e5c6','#a2ffe5','#c1fff0','#9af2dc','#77ddc2','#5dc5af')
EMBER = ('#d58352','#f9c473','#fce2a1','#f0ac60','#e99558','#c9734d')


def horn(direction, beat):
    c = Canvas()
    oval, poly, line, lamp = c.oval, c.polygon, c.line, c.lamp
    oval((2,51,102,63),(24,40,39,102))
    deep = '#234d44'
    green = '#466f51'
    glow = EMBER[beat]
    if direction in (0, 2):
        c.track_side(6,43,82,14,beat,((.21,5),(.50,5),(.80,5)))
        poly(((4,39),(11,32),(17,30),(20,23),(34,18),(49,19),(62,23),(74,26),
              (87,30),(98,36),(100,45),(91,49),(9,51),(3,45)), deep,IRON,1.6)
        poly(((6,39),(17,33),(32,32),(48,27),(68,29),(78,32),(90,35),(93,40),
              (84,46),(24,47),(10,45)), green,GOLD_DARK,1.5)
        line(((8,43),(19,42),(31,46),(57,44),(80,45),(94,41)),GOLD,2.05)
        poly(((18,22),(9,19),(4,15),(3,10),(8,13),(16,14),(24,12),(31,8),
              (33,10),(30,17),(23,22)), GOLD_DARK)
        poly(((17,19),(10,17),(6,14),(12,15),(20,15),(28,12),(26,16),(22,19)),
             GOLD_LIGHT,None)
        poly(((17,32),(22,23),(34,20),(49,23),(55,27),(67,27),(65,33),(57,39),
              (43,42),(31,41)), deep,GOLD_DARK)
        c.scallop(40,37,16,6)
        lamp(49,32,7,7,glow)
        poly(((56,21),(67,19),(89,20),(97,18),(101,22),(101,31),(97,35),
              (89,33),(67,33),(55,31)),GOLD_DARK,IRON,1.3)
        poly(((59,23),(68,21),(91,23),(96,23),(96,29),(90,30),(69,30),(58,28)),
             JADE,GOLD_LIGHT,1.1)
        line(((69,21),(70,31)),GOLD,2)
        line(((85,23),(86,30)),GOLD_DARK,1.4)
        oval((94,19,103,34),GOLD_LIGHT,GOLD_DARK,1.3)
        oval((96,21,102,32),deep,IRON,1.05)
        line(((100,24),(101,27),(100,29)),glow,1.15)
        c.track_side(7,46,88,15,beat,((.17,6),(.37,4.6),(.57,4.3),(.79,5.4)))
    else:
        c.track_end(6,35,22,25,beat,2)
        c.track_end(76,35,22,25,beat,-2)
        poly(((13,39),(23,29),(32,26),(40,22),(64,22),(73,26),(81,29),(91,39),
              (88,49),(76,55),(28,55),(16,49)), deep,IRON,1.65)
        for sign in (-1,1):
            pts=lambda points: tuple((52+sign*x,y) for x,y in points)
            poly(pts(((18,35),(25,25),(33,23),(39,19),(41,13),(43,16),
                      (43,23),(38,29),(27,33),(26,38))),GOLD_DARK,IRON,1.1)
            line(pts(((22,31),(29,27),(37,23),(41,17))),GOLD_LIGHT,1.5)
        poly(((20,42),(30,35),(41,34),(48,30),(56,30),(63,34),(74,35),(84,42),
              (77,50),(27,50)),green,GOLD_DARK,1.7)
        if direction == 3:
            oval((36,19,68,47),GOLD_DARK,IRON,1.5)
            oval((39,21,65,45),GOLD,GOLD_LIGHT,1.35)
            oval((43,24,61,42),deep,IRON,1.35)
            oval((46,27,58,39),'#152f2b',JADE_DARK,1.2)
            line(((48,29),(45,32),(45,35)),glow,1.35)
            lamp(30,42,5,5,glow,.85)
            lamp(74,42,5,5,glow,.85)
            c.scallop(52,51,14,4)
        else:
            poly(((24,35),(32,26),(41,23),(63,23),(72,26),(80,35),(77,41),(27,41)),
                 JADE_DARK,GOLD_DARK,1.2)
            poly(((34,31),(40,28),(64,28),(70,31),(65,37),(39,37)),'#172d29',GOLD)
            for x in (43,49,55,61):
                line(((x,30),(x,35)),green,1.5)
            lamp(32,45,4,3.25,glow,.76)
            lamp(72,45,4,3.25,glow,.76)
            c.scallop(52,50,12,4)
        line(((20+beat,52),(24+beat,52)), GOLD_LIGHT,1.1)
    return ImageOps.mirror(c.image) if direction == 2 else c.image


def paint(item, direction, beat):
    return horn(direction, beat)


def register(view, original, beat, checks, mode, item):
    base_register = ROVERS['OPEN_WHEEL']['register']
    if item != 4290 or view not in (0, 2):
        return base_register(view, original, beat, checks, mode, item, painter=paint)

    # The native side canvas has one stray four-pixel seam in an otherwise empty upper area.
    # Register the moving chassis independently while preserving the complete native frame table.
    if original.size != (82, 88):
        raise ValueError('Unexpected native horn rover side dimensions')
    alpha = original.getchannel('A')
    cap = 45
    upper = alpha.crop((0, 0, original.width, cap))
    support, bounds, area = BASE['alpha_box'](upper, 32)
    expected_x = 81 if view == 0 else 0
    if area != 4 or bounds != (expected_x, 0, expected_x+1, 4):
        raise ValueError('The sparse native side seam differs')
    if any(BASE['WARDROBE']['overlap'](support, face.crop((0, 0, original.width, cap)))
           for _, face, _, _, _ in checks):
        raise ValueError('The upper seam is part of a rider exposure window')
    rect = (0, cap, original.width, original.height)
    local_checks = [(level, face.crop(rect), torso.crop(rect), face_cap, torso_area)
                    for level, face, torso, face_cap, torso_area in checks]
    picture, evidence = base_register(view, original.crop(rect), beat, local_checks, mode, item, painter=paint)
    full = Image.new('RGBA', original.size)
    full.alpha_composite(picture, (0, cap))
    return full, {**evidence, 'fitOriginY': cap, 'nativeSideSize': original.size,
                  'removedCornerSeam': bounds}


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
