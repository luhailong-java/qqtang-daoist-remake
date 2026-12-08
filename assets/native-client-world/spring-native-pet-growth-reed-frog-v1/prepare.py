"""Build original biped reed-drum frogs for Pet25911."""

import argparse
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
STAGE = runpy.run_path(str(HERE.parent / 'spring-native-pet-growth-bronze-crab-v1/stage.py'))
ATLAS = runpy.run_path(str(HERE.parent / 'spring-native-pet-growth-pine-lantern-v1/repose.py'))
WARP = runpy.run_path(str(HERE.parent / 'spring-native-pet-growth-amber-owl-v1/warp_pose.py'))
CELLS = {
    (121, 'south'): (125, 76, 434, 420),
    (121, 'east'): (616, 76, 912, 420),
    (121, 'north'): (1080, 76, 1402, 420),
    (122, 'south'): (49, 436, 522, 1010),
    (122, 'east'): (570, 436, 944, 1010),
    (122, 'north'): (1030, 436, 1485, 1010),
}
REFERENCES = {
    'jadeAmphibianAnatomy': 'assets/creatures/spring-native-bell-crown-frog-role104-v1/native-contact.png',
    'amphibianFeetAndDirection': 'assets/creatures/spring-native-moth-and-toad-shared-role75-111-v1/30063/native-contact.png',
    'authoredAngles': (HERE / 'master.png').relative_to(STAGE['ROOT']).as_posix(),
}
STRIDE = (-3, 19, 27, 5, -21, -28)
WEIGHT = (0, 8, 14, 2, -8, -12)
REEDS = (2, -7, -13, -3, 8, 11)


def build(check):
    source = WARP['painted_cells'](lambda boxes: ATLAS['atlas'](HERE / 'master.png', boxes), CELLS, True)
    ease = WARP['ease']
    limb_field = ATLAS['foot_field']

    def draw(model, angle, phase, moving, size):
        adult = model == 122
        side = angle == 'east'
        centers = (.34, .58) if side else (.27, .72)
        stride = STRIDE[phase] * (1.17 if adult else 1.00) * (1 if moving else .16)
        weight = WEIGHT[phase] * (1 if moving else .37)

        def deform(x, y):
            contact = ease((y - (.69 if adult else .75)) / .29)
            leg = limb_field(x, centers, .16 if side else .14)
            knee = contact * leg * stride
            lift = max(0, leg * stride) * contact * (1.03 if adult else .94)
            arm = ease((abs(x - .5) - .23) / .23) * ease((y - .53) / .15) * ease((.84 - y) / .15)
            arm_swing = (-1 if x < .5 else 1) * weight * arm
            reed_side = x if angle == 'south' else 1 - x
            tips = ease((reed_side - .63) / .30) * ease((.55 - y) / .35) if adult else 0
            sway = REEDS[phase] * tips * (1 if moving else .55)
            body = weight * ease((.76 - y) / .6) * 1.06
            return knee + arm_swing + sway + body, -lift - arm_swing * .78 - sway * .36

        return WARP['remap'](source[model, angle], deform)

    STAGE['build'](HERE, 'Original reed-drum frog growth for Pet25911', (25911, 121, 122),
                   REFERENCES, draw, check)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--check', action='store_true')
    build(cli.parse_args().check)
