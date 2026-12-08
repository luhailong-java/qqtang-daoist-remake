"""Build original growth poses for the registered Pet25056 route."""

import argparse
from pathlib import Path
import runpy


HERE = Path(__file__).resolve().parent
STAGE = runpy.run_path(str(HERE.parent / 'spring-native-pet-growth-bronze-crab-v1/stage.py'))
ATLAS = runpy.run_path(str(HERE.parent / 'spring-native-pet-growth-pine-lantern-v1/repose.py'))
WARP = runpy.run_path(str(HERE.parent / 'spring-native-pet-growth-amber-owl-v1/warp_pose.py'))
CELLS = {
    (93, 'south'): (0, 0, 512, 427),
    (93, 'east'): (512, 0, 1024, 427),
    (93, 'north'): (1024, 0, 1536, 427),
    (94, 'south'): (0, 427, 512, 1024),
    (94, 'east'): (512, 427, 1024, 1024),
    (94, 'north'): (1024, 427, 1536, 1024),
}
REFERENCES = {
    'harePoseAndNativeAngles': 'assets/native-client-world/spring-native-pet-growth-jade-shoot-hare-v1/74/walk/contact.png',
    'satinAndGoldBrocade': 'assets/native-client-world/spring-native-adventure-award-sack-v1/master.png',
    'authoredAngles': (HERE / 'master.png').relative_to(STAGE['ROOT']).as_posix(),
}
STEP = (0, 15, 22, 1, -16, -21)
EAR_SWAY = (-6, 7, 16, 5, -9, -16)
BUNDLE = (1, -8, -14, -5, 9, 15)


def build(check):
    poses = WARP['painted_cells'](lambda regions: ATLAS['atlas'](HERE / 'master.png', regions), CELLS, True)
    ease = WARP['ease']
    feet = ATLAS['foot_field']

    def draw(model, angle, phase, moving, size):
        adult = model == 94
        side = angle == 'east'
        stride = STEP[phase] * (1 if moving else .14)
        ears = EAR_SWAY[phase] * (.97 if moving else .61)
        lag = BUNDLE[(phase + 1) % 6] * (1 if moving else .71)
        feet_centers = (.52, .72) if side else (.39, .60)

        def field(x, y):
            leg = ease((y - .84) / .15)
            toe = feet(x, feet_centers, .10)
            tuft = ease((.46 - y) / .40)
            rim = ease((abs(x - .50) - .16) / .30)
            bundle = rim * ease((y - .46) / .36) if adult else rim * ease((.67 - y) / .48)
            side_sway = lag * bundle
            return stride * toe * leg * .73 + ears * tuft + side_sway * .81, \
                   -max(0, stride * toe) * leg + ears * tuft * (x - .5) * .38 + side_sway * .55

        return WARP['remap'](poses[model, angle], field)

    STAGE['build'](HERE, 'Original indigo herb hare growth for Pet25056', (25056, 93, 94), REFERENCES, draw, check)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    build(parser.parse_args().check)
