"""Build original growth poses for the registered Pet25907 route."""

import argparse
from pathlib import Path
import runpy


HERE = Path(__file__).resolve().parent
STAGE = runpy.run_path(str(HERE.parent / 'spring-native-pet-growth-bronze-crab-v1/stage.py'))
ATLAS = runpy.run_path(str(HERE.parent / 'spring-native-pet-growth-pine-lantern-v1/repose.py'))
WARP = runpy.run_path(str(HERE.parent / 'spring-native-pet-growth-amber-owl-v1/warp_pose.py'))
CELLS = {
    (113, 'south'): (0, 0, 560, 465),
    (113, 'east'): (560, 0, 970, 465),
    (113, 'north'): (970, 0, 1536, 465),
    (114, 'south'): (0, 465, 560, 1024),
    (114, 'east'): (560, 465, 970, 1024),
    (114, 'north'): (970, 465, 1536, 1024),
}
REFERENCES = {
    'paintedBlushFruitGlaze': 'assets/items/battlefield/masters/25-peach-spirit.png',
    'paperWingArticulation': 'assets/native-client-world/spring-native-pet-growth-ink-lantern-moth-v1/46/walk/contact.png',
    'authoredAngles': (HERE / 'master.png').relative_to(STAGE['ROOT']).as_posix(),
}
LIFT = (-1, 12, 25, 6, -17, -23)
KNOT_LAG = (4, -7, -14, -4, 8, 15)


def build(check):
    poses = WARP['painted_cells'](lambda regions: ATLAS['atlas'](HERE / 'master.png', regions), CELLS, False)
    ease = WARP['ease']

    def draw(model, angle, phase, moving, size):
        adult = model == 114
        side = angle == 'east'
        scale = (1.11 if adult else .86) * (1 if moving else .68)
        top = KNOT_LAG[phase] * scale

        def field(x, y):
            rim = ease((abs(x - .50) - .24) / .24)
            band = ease((y - .40) / .19) * ease((.94 - y) / .27)
            wing = band * (ease((.54 - x) / .40) if side else rim)
            phase_offset = 1 if not side and x > .5 else 0
            flap = LIFT[(phase + phase_offset) % 6] * wing * scale
            bow = ease((.40 - y) / .37)
            return flap * (-.44 if x < .5 else .44) + top * bow, -flap + top * bow * (x - .5) * .42

        return WARP['remap'](poses[model, angle], field)

    STAGE['build'](HERE, 'Original crimson wingfruit growth for Pet25907', (25907, 113, 114), REFERENCES, draw, check)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    build(parser.parse_args().check)
