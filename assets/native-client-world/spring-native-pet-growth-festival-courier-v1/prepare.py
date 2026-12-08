"""Build the original two-age festival pouch couriers for Pet25909."""

import argparse
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
STAGE = runpy.run_path(str(HERE.parent / 'spring-native-pet-growth-bronze-crab-v1/stage.py'))
ATLAS = runpy.run_path(str(HERE.parent / 'spring-native-pet-growth-pine-lantern-v1/repose.py'))
WARP = runpy.run_path(str(HERE.parent / 'spring-native-pet-growth-amber-owl-v1/warp_pose.py'))
CELLS = {
    (117, 'south'): (0, 0, 512, 430),
    (117, 'east'): (512, 0, 1024, 430),
    (117, 'north'): (1024, 0, 1536, 430),
    (118, 'south'): (0, 430, 512, 1024),
    (118, 'east'): (512, 430, 1024, 1024),
    (118, 'north'): (1024, 430, 1536, 1024),
}
REFERENCES = {
    'humanStepsAndDirection': 'assets/native-client-world/spring-native-pet-growth-lotus-toddler-v1/34/walk/contact.png',
    'clothEmbroideryAndPouchConstruction': 'assets/native-client-world/spring-native-adventure-award-sack-v1/master.png',
    'authoredAngles': (HERE / 'master.png').relative_to(STAGE['ROOT']).as_posix(),
}
STRIDE = (-2, 19, 27, 0, -20, -26)
WEIGHT = (0, 8, 14, 2, -9, -13)
POUCH = (-4, 5, 13, 9, -5, -14)


def fit_shadow_sample(artwork, original):
    fitted = STAGE['fit'](artwork, original)
    _, shadow = STAGE['source_boxes'](original)
    if shadow is not None:
        left, top, right, bottom = shadow
        # The 117 north step includes a single-pixel low-alpha contact. A
        # degenerate ellipse paints nothing there, so retain a new sample.
        if (right - left, bottom - top) == (1, 1) and fitted.getpixel((left, top))[3] == 0:
            fitted.putpixel((left, top), (27, 53, 39, 79))
    return fitted


def build(check):
    source = WARP['painted_cells'](lambda boxes: ATLAS['atlas'](HERE / 'master.png', boxes), CELLS, True)
    ease = WARP['ease']
    foot_field = ATLAS['foot_field']

    def draw(model, angle, phase, moving, size):
        pose = source[model, angle]
        if not moving:
            return pose
        adult = model == 118
        side = angle == 'east'
        feet = (.43, .66) if side else (.34, .66)
        stride = STRIDE[phase] * (1.12 if adult else .93)
        gait = WEIGHT[phase]
        pouch_on_left = side or (angle == 'north' and not adult)

        def deform(x, y):
            lower = ease((y - .73) / .24)
            leg = foot_field(x, feet, .14)
            lift = max(0, leg * stride) * lower
            temple = ease((.63 - y) / .53)
            pouch_side = 1 - x if pouch_on_left else x
            hem = ease((pouch_side - .52) / .37) * ease((y - .50) / .15) * ease((.91 - y) / .17)
            cargo = POUCH[phase] * hem * (1.20 if adult else .80)
            sleeve = ease((abs(x - .5) - .16) / .22) * ease((y - .50) / .18) * ease((.82 - y) / .13)
            sleeve_swing = gait * sleeve * (-1 if x < .5 else 1)
            return stride * leg * lower + gait * temple * .71 + cargo * .65 + sleeve_swing * .61, -lift + cargo - sleeve_swing * .51

        return WARP['remap'](pose, deform)

    STAGE['render'].__globals__['fit'] = fit_shadow_sample
    STAGE['build'](HERE, 'Original festival pouch courier growth for Pet25909', (25909, 117, 118),
                   REFERENCES, draw, check)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--check', action='store_true')
    build(cli.parse_args().check)
