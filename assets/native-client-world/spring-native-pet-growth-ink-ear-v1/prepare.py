"""Build the original matte clay biped growth stages for Pet25908."""

import argparse
from pathlib import Path
import runpy

from PIL import Image

HERE = Path(__file__).resolve().parent
STAGE = runpy.run_path(str(HERE.parent / 'spring-native-pet-growth-bronze-crab-v1/stage.py'))
ATLAS = runpy.run_path(str(HERE.parent / 'spring-native-pet-growth-pine-lantern-v1/repose.py'))
WARP = runpy.run_path(str(HERE.parent / 'spring-native-pet-growth-amber-owl-v1/warp_pose.py'))
CELLS = {
    (115, 'south'): (0, 0, 512, 442),
    (115, 'east'): (512, 0, 1024, 442),
    (115, 'north'): (1024, 0, 1536, 442),
    (116, 'south'): (0, 442, 512, 1024),
    (116, 'east'): (512, 442, 1024, 1024),
    (116, 'north'): (1024, 442, 1536, 1024),
}
REFERENCES = {
    'shortEarsAndWarmReflections': 'assets/items/petcards/icons/28046-jade-night-bat-card.png',
    'clayAndJoinedLimbs': 'assets/creatures/spring-native-jar-cloth-motion-v1/native-contact.png',
    'authoredAngles': (HERE / 'master.png').relative_to(STAGE['ROOT']).as_posix(),
}
STEP = (0, 17, 25, -2, -20, -27)
SWING = (0, 9, 16, 2, -12, -16)
EARS = (3, -4, -8, -2, 6, 9)


def gameplay_levels(sprite):
    # Open the clay midtones in the native-size resolve while keeping the
    # matte black and the original transparent silhouette.
    red, green, blue, alpha = sprite.split()
    curve = [value + round(16 * value * (255 - value) / (108 * 147)) for value in range(256)]
    return Image.merge('RGBA', (red.point(curve), green.point(curve), blue.point(curve), alpha))


def build(check):
    source = WARP['painted_cells'](lambda boxes: ATLAS['atlas'](HERE / 'master.png', boxes), CELLS, True)
    source = {state: gameplay_levels(sprite) for state, sprite in source.items()}
    ease = WARP['ease']
    foot_field = ATLAS['foot_field']

    def draw(model, angle, phase, moving, size):
        grown = model == 116
        side = angle == 'east'
        feet = (.35, .63) if side else (.32, .68)
        pace = STEP[phase] * (1.15 if grown else .91) * (1 if moving else .18)
        swing = SWING[phase] * (1 if moving else .48)

        def deform(x, y):
            lower = ease((y - (.68 if grown else .76)) / .24)
            leg = foot_field(x, feet, .145)
            lift = max(0, leg * pace) * lower
            outer = ease((abs(x - .50) - .23) / .24)
            shoulder = ease((y - .47) / .27) * ease((.87 - y) / .18)
            mitt = outer * shoulder * swing * (1 if grown else .49)
            ear_reach = ease((.36 - x) / .33) if side else outer
            ear = ear_reach * ease((.48 - y) / .40) * EARS[phase]
            sided = 1 if x <= .5 else -1
            head = swing * ease((.70 - y) / .58) * .71
            return pace * leg * lower + mitt * sided + head + ear * .77, -lift + mitt * .60 * sided + ear

        return WARP['remap'](source[model, angle], deform)

    STAGE['build'](HERE, 'Original ink-clay biped growth for Pet25908', (25908, 115, 116),
                   REFERENCES, draw, check)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--check', action='store_true')
    build(cli.parse_args().check)
