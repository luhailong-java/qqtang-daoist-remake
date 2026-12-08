"""Build original celadon orchid spirits for the registered Pet25052 growth route."""

import argparse
from pathlib import Path
import runpy


HERE = Path(__file__).resolve().parent
STAGE = runpy.run_path(str(HERE.parent / 'spring-native-pet-growth-bronze-crab-v1/stage.py'))
ATLAS = runpy.run_path(str(HERE.parent / 'spring-native-pet-growth-pine-lantern-v1/repose.py'))
WARP = runpy.run_path(str(HERE.parent / 'spring-native-pet-growth-amber-owl-v1/warp_pose.py'))
CELLS = {
    (85, 'south'): (0, 0, 512, 465),
    (85, 'east'): (512, 0, 1024, 465),
    (85, 'north'): (1024, 0, 1536, 465),
    (86, 'south'): (0, 465, 512, 1024),
    (86, 'east'): (512, 465, 1024, 1024),
    (86, 'north'): (1024, 465, 1536, 1024),
}
REFERENCES = {
    'celadonGlazeAndFineCloudRims': 'assets/items/surroundings/icons/2380-seven-colour-lotus-seat.png',
    'leafTissueAndNativeCamera': 'assets/native-client-world/spring-native-pet-growth-jade-shoot-hare-v1/74/walk/contact.png',
    'authoredAngles': (HERE / 'master.png').relative_to(STAGE['ROOT']).as_posix(),
}
FROND_LAG = (0, 10, 19, 4, -12, -18)
BULB_TILT = (-2, 4, 9, 2, -5, -9)


def build(check):
    original = WARP['painted_cells'](lambda boxes: ATLAS['atlas'](HERE / 'master.png', boxes), CELLS, True)
    ease = WARP['ease']

    def draw(model, angle, phase, moving, size):
        adult = model == 86
        scale = (1.16 if adult else .79) * (1.10 if moving else .70)
        tilt = BULB_TILT[phase] * scale

        def field(x, y):
            # Crown fronds bend first. Their paired leaves lag apart and the
            # ceramic bowl keeps its anchoring under the floating bulb.
            foliage = ease((.59 - y) / .46)
            edges = ease((abs(x - .50) - .04) / .36)
            opposing = -1 if x < .50 else 1
            leaf = FROND_LAG[(phase + (1 if opposing > 0 else 0)) % 6] * scale
            young_leaf = 1 if adult else .65
            to_base = ease((.80 - y) / .20)
            sway = tilt * to_base + leaf * foliage * (1 + .23 * opposing * edges)
            spring = opposing * leaf * foliage * edges * .30 * young_leaf
            return sway, spring - tilt * (x - .5) * .56 * to_base

        return WARP['remap'](original[model, angle], field)

    STAGE['build'](HERE, 'Original celadon orchid growth for Pet25052', (25052, 85, 86), REFERENCES, draw, check)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    build(parser.parse_args().check)
