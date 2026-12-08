"""Build original moonflame gourd spirits for the registered Pet25058 growth route."""

import argparse
from pathlib import Path
import runpy


HERE = Path(__file__).resolve().parent
STAGE = runpy.run_path(str(HERE.parent / 'spring-native-pet-growth-bronze-crab-v1/stage.py'))
ATLAS = runpy.run_path(str(HERE.parent / 'spring-native-pet-growth-pine-lantern-v1/repose.py'))
WARP = runpy.run_path(str(HERE.parent / 'spring-native-pet-growth-amber-owl-v1/warp_pose.py'))
CELLS = {
    (97, 'south'): (0, 0, 560, 460),
    (97, 'east'): (560, 0, 970, 460),
    (97, 'north'): (970, 0, 1536, 460),
    (98, 'south'): (0, 460, 560, 1024),
    (98, 'east'): (560, 460, 970, 1024),
    (98, 'north'): (970, 460, 1536, 1024),
}
REFERENCES = {
    'luminousFlameBody': 'assets/items/petcards/icons/28017-light-flame-spirit-card.png',
    'warmGoldAndGourdRibs': 'assets/items/eye-adornments/icons/4421-red-gourd-festival-lantern.png',
    'authoredAngles': (HERE / 'master.png').relative_to(STAGE['ROOT']).as_posix(),
}
CROWN_WAVE = (-9, 7, 18, 8, -7, -19)
TAIL_FLICK = (8, -4, -15, -7, 8, 14)


def build(check):
    original = WARP['painted_cells'](lambda boxes: ATLAS['atlas'](HERE / 'master.png', boxes), CELLS, True)
    ease = WARP['ease']

    def draw(model, angle, phase, moving, size):
        adult = model == 98
        wave = CROWN_WAVE[phase] * (1 if moving else .69)
        sway = TAIL_FLICK[phase] * (1.25 if moving else .66)

        def field(x, y):
            upper = ease((.53 - y) / .42)
            bottom = ease((y - .70) / .28)
            outer = ease((abs(x - .50) - .20) / .27) * ease((y - .45) / .36)
            turn = -1 if x < .5 else 1
            flare = CROWN_WAVE[(phase + (1 if turn > 0 else 0)) % 6] * outer
            # The crown rolls into the draft first. The free ends and the
            # gourd's silk tie follow without shifting its illuminated face.
            curl = wave * upper * (.90 if adult else 1.21)
            bend = sway * bottom * 1.10 + flare * turn * .36
            return curl + bend, wave * (x - .5) * upper * .51 + flare * (.70 if adult else .43)

        return WARP['remap'](original[model, angle], field)

    STAGE['build'](HERE, 'Original moonflame gourd growth for Pet25058', (25058, 97, 98), REFERENCES, draw, check)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    build(parser.parse_args().check)
