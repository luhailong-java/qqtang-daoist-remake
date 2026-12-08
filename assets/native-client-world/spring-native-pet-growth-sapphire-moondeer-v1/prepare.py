"""Build original growth poses for the registered Pet25057 route."""

import argparse
from pathlib import Path
import runpy


HERE = Path(__file__).resolve().parent
STAGE = runpy.run_path(str(HERE.parent / 'spring-native-pet-growth-bronze-crab-v1/stage.py'))
ATLAS = runpy.run_path(str(HERE.parent / 'spring-native-pet-growth-pine-lantern-v1/repose.py'))
WARP = runpy.run_path(str(HERE.parent / 'spring-native-pet-growth-amber-owl-v1/warp_pose.py'))
CELLS = {
    (95, 'south'): (0, 0, 470, 380),
    (95, 'east'): (470, 0, 1050, 380),
    (95, 'north'): (1050, 0, 1536, 380),
    (96, 'south'): (0, 380, 470, 1024),
    (96, 'east'): (470, 380, 1050, 1024),
    (96, 'north'): (1050, 380, 1536, 1024),
}
REFERENCES = {
    'fawnGaitAndNativeAngles': 'assets/native-client-world/spring-native-pet-growth-moonbud-deer-v1/38/walk/contact.png',
    'sapphireBlueFacetAccents': 'assets/items/footprints/icons/4722-sapphire-starbursts.png',
    'authoredAngles': (HERE / 'master.png').relative_to(STAGE['ROOT']).as_posix(),
}
STRIDE = (0, 15, 24, 1, -16, -25)
CROWN = (0, 8, 16, 3, -9, -15)
TAIL = (-3, 7, 18, 6, -10, -17)


def build(check):
    poses = WARP['painted_cells'](lambda regions: ATLAS['atlas'](HERE / 'master.png', regions), CELLS, True)
    ease, feet = WARP['ease'], ATLAS['foot_field']

    def draw(model, angle, phase, moving, size):
        mature = model == 96
        side = angle == 'east'
        centers = (.31, .41, .67, .77) if side else (.30, .43, .57, .70)
        advance = STRIDE[phase] * (.92 if mature else .75) * (1 if moving else .18)
        swing = CROWN[phase] * (1.03 if moving else .58)
        ribbon = TAIL[(phase + 1) % 6] * (1.16 if mature else .75)

        def field(x, y):
            lower = ease((y - .69) / .29)
            foot = feet(x, centers, .075)
            mast = ease((.43 - y) / .41)
            neck = ease((.62 - y) / .52)
            near_tail = ease((.57 - x) / .46) if side else ease((abs(x - .5) - .08) / .30)
            tail = near_tail * ease((y - .42) / .22) * ease((.84 - y) / .23)
            return advance * foot * lower + swing * (mast + neck * .22) + ribbon * tail * .51, \
                   -max(0, advance * foot) * lower + ribbon * tail + swing * (x - .5) * .55 * mast

        return WARP['remap'](poses[model, angle], field)

    STAGE['build'](HERE, 'Original sapphire moon deer growth for Pet25057', (25057, 95, 96), REFERENCES, draw, check)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    build(parser.parse_args().check)
