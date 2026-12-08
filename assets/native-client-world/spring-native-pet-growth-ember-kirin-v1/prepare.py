"""Build original growth poses for the registered Pet25030 route."""

import argparse
from pathlib import Path
import runpy


HERE = Path(__file__).resolve().parent
STAGE = runpy.run_path(str(HERE.parent / 'spring-native-pet-growth-bronze-crab-v1/stage.py'))
ATLAS = runpy.run_path(str(HERE.parent / 'spring-native-pet-growth-pine-lantern-v1/repose.py'))
WARP = runpy.run_path(str(HERE.parent / 'spring-native-pet-growth-amber-owl-v1/warp_pose.py'))
CELLS = {
    (49, 'south'): (0, 0, 440, 420),
    (49, 'east'): (440, 0, 1000, 420),
    (49, 'north'): (1000, 0, 1536, 420),
    (50, 'south'): (0, 420, 440, 1024),
    (50, 'east'): (440, 420, 1000, 1024),
    (50, 'north'): (1000, 420, 1536, 1024),
}
REFERENCES = {
    'quadrupedGaitAndNativePerspective': 'assets/native-client-world/spring-native-pet-growth-frost-colt-v1/124/walk/contact.png',
    'emberColorAndSoftFlameEdges': 'assets/native-client-effects/flames-own-v1/single-phase-masters/F021-v1.png',
    'authoredAngles': (HERE / 'master.png').relative_to(STAGE['ROOT']).as_posix(),
}
STRIDE = (0, 14, 24, 3, -17, -24)
MANE = (-5, 9, 18, 4, -13, -19)
TAIL = (5, -9, -16, -1, 10, 17)


def build(check):
    poses = WARP['painted_cells'](lambda regions: ATLAS['atlas'](HERE / 'master.png', regions), CELLS, True)
    ease, feet = WARP['ease'], ATLAS['foot_field']

    def draw(model, angle, phase, moving, size):
        mature = model == 50
        side = angle == 'east'
        centers = (.29, .43, .66, .80) if side else (.27, .42, .59, .73)
        stride = STRIDE[phase] * (1.10 if mature else .80) * (1 if moving else .18)
        mane = MANE[phase] * (1 if moving else .68)
        tail = TAIL[(phase + 1) % 6] * (1 if mature else .81)

        def field(x, y):
            lower = ease((y - .71) / .28)
            foot = feet(x, centers, .090)
            crown = ease((.63 - y) / .47)
            trail = ease((.52 - x) / .40) if side else ease((abs(x - .5) - .08) / .34)
            fan = trail * ease((.84 - y) / .42)
            lift = max(0, foot * stride) * lower
            return stride * foot * lower + mane * crown * .86 + tail * fan * .47, \
                   -lift + mane * crown * (x - .5) * .85 + tail * fan

        return WARP['remap'](poses[model, angle], field)

    STAGE['build'](HERE, 'Original ember qilin growth for Pet25030', (25030, 49, 50), REFERENCES, draw, check)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    build(parser.parse_args().check)
