"""Build low-floating original nightstone spirits for Pet25903."""

import argparse
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
STAGE = runpy.run_path(str(HERE.parent / 'spring-native-pet-growth-bronze-crab-v1/stage.py'))
ATLAS = runpy.run_path(str(HERE.parent / 'spring-native-pet-growth-pine-lantern-v1/repose.py'))
WARP = runpy.run_path(str(HERE.parent / 'spring-native-pet-growth-amber-owl-v1/warp_pose.py'))
CELLS = {
    (105, 'south'): (45, 15, 510, 407),
    (105, 'east'): (610, 15, 943, 407),
    (105, 'north'): (1000, 15, 1495, 407),
    (106, 'south'): (42, 442, 551, 992),
    (106, 'east'): (603, 442, 942, 992),
    (106, 'north'): (985, 442, 1505, 992),
}
REFERENCES = {
    'carvedStoneAndWarmInlay': 'assets/maps/spring-festival-violet-rootstone-v1/master-v1.png',
    'celestialJadeMetalWork': 'assets/items/surroundings/icons/3905-star-gourd-flight-pod.png',
    'authoredAngles': (HERE / 'master.png').relative_to(STAGE['ROOT']).as_posix(),
}
MANTLE = (-7, 10, 21, 4, -15, -22)
LEAN = (0, 4, 11, 5, -6, -9)


def build(check):
    source = WARP['painted_cells'](lambda boxes: ATLAS['atlas'](HERE / 'master.png', boxes), CELLS, True)
    ease = WARP['ease']

    def draw(model, angle, phase, moving, size):
        adult = model == 106
        side = angle == 'east'
        gyre = LEAN[phase] * (1.30 if moving else .63)
        scale = (1.25 if adult else .84) * (1.15 if moving else .67)

        def deform(x, y):
            # The side fin hinges behind the core while the frontal and rear
            # poses keep two visually independent panels of the stone mantle.
            reach = ease((.52 - x) / .42) if side else ease((abs(x - .5) - .21) / .24)
            hinge = reach * ease((y - .51) / .33)
            hinge_phase = (phase + (1 if adult else 0)) % 6 if x > .5 and not side else phase
            flap = MANTLE[hinge_phase] * scale * hinge
            outer = -1 if x < .5 else 1
            return gyre * (.69 - y) * 2.2 + outer * abs(flap) * .31, flap + gyre * (x - .5) * .66

        return WARP['remap'](source[model, angle], deform)

    STAGE['build'](HERE, 'Original nightstone spirit growth for Pet25903', (25903, 105, 106),
                   REFERENCES, draw, check)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--check', action='store_true')
    build(cli.parse_args().check)
