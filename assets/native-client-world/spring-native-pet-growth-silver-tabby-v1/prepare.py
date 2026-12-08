"""Build two original silver tabby spirits for Pet25051."""

import argparse
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
STAGE = runpy.run_path(str(HERE.parent / 'spring-native-pet-growth-bronze-crab-v1/stage.py'))
ATLAS = runpy.run_path(str(HERE.parent / 'spring-native-pet-growth-pine-lantern-v1/repose.py'))
WARP = runpy.run_path(str(HERE.parent / 'spring-native-pet-growth-amber-owl-v1/warp_pose.py'))
CELLS = {
    (83, 'south'): (0, 0, 450, 500),
    (83, 'east'): (450, 0, 1060, 500),
    (83, 'north'): (1060, 0, 1536, 500),
    (84, 'south'): (0, 500, 450, 1024),
    (84, 'east'): (450, 500, 1060, 1024),
    (84, 'north'): (1060, 500, 1536, 1024),
}
REFERENCES = {
    'silverCoatAndEars': 'assets/items/petcards/icons/28037-qingtuan-cat-fortune-card.png',
    'felineGaitAndNativeCamera': 'assets/native-client-world/spring-native-pet-growth-dumpling-cat-v1/60/walk/contact.png',
    'authoredAngles': (HERE / 'master.png').relative_to(STAGE['ROOT']).as_posix(),
}
STRIDE = (0, 15, 24, 2, -17, -25)
TAIL = (-3, 10, 15, 4, -11, -18)
HEAD = (1, 4, 7, 3, -5, -8)


def build(check):
    source = WARP['painted_cells'](lambda boxes: ATLAS['atlas'](HERE / 'master.png', boxes), CELLS, True)
    ease = WARP['ease']
    foot_field = ATLAS['foot_field']

    def draw(model, angle, phase, moving, size):
        grown = model == 84
        side = angle == 'east'
        feet = (.29, .43, .68, .81) if side else (.24, .38, .64, .77)
        pace = STRIDE[phase] * (1.20 if grown else .99) * (1 if moving else .20)
        head = HEAD[phase] * (1 if moving else .53)
        flick = TAIL[phase] * (1.10 if grown else .72)

        def deform(x, y):
            lower = ease((y - .71) / .26)
            paw = foot_field(x, feet, .09)
            lift = max(0, paw * pace) * lower
            whiskers = ease((x - .54) / .43) if side else ease((.65 - y) / .56)
            tail_reach = ease((.39 - x) / .36) if side else ease((x - .65) / .29)
            tip = tail_reach * ease((.73 - y) / .36) * flick
            if angle == 'south':
                tip *= .32
            sway = head * whiskers * ease((.83 - y) / .52)
            return pace * paw * lower + sway + tip * .57, -lift + tip - sway * .42

        return WARP['remap'](source[model, angle], deform)

    STAGE['build'](HERE, 'Original silver tabby growth for Pet25051', (25051, 83, 84),
                   REFERENCES, draw, check)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--check', action='store_true')
    build(cli.parse_args().check)
