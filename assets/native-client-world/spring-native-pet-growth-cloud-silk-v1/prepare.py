"""Build two original hovering cloud-silk spirits for Pet25049."""

import argparse
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
AIR = runpy.run_path(str(HERE.parent / 'spring-native-pet-growth-ink-lantern-moth-v1/air.py'))
ATLAS = runpy.run_path(str(HERE.parent / 'spring-native-pet-growth-pine-lantern-v1/repose.py'))
WARP = runpy.run_path(str(HERE.parent / 'spring-native-pet-growth-amber-owl-v1/warp_pose.py'))
CELLS = {
    (79, 'south'): (0, 0, 512, 447),
    (79, 'east'): (512, 0, 1024, 447),
    (79, 'north'): (1024, 0, 1536, 447),
    (80, 'south'): (0, 447, 512, 1024),
    (80, 'east'): (512, 447, 1024, 1024),
    (80, 'north'): (1024, 447, 1536, 1024),
}
REFERENCES = {
    'handpaintedSilkAndFacialLight': 'assets/characters/runtime/lotus-healer.png',
    'apricotLavenderAndTrailingCloth': 'assets/items/footprints/icons/2567-fairy-wisps.png',
    'authoredAngles': (HERE / 'master.png').relative_to(AIR['ROOT']).as_posix(),
}
TRAIL = (-3, -12, -20, -4, 9, 17)
TORSO = (0, 4, 9, 1, -5, -9)


def build(check):
    source = WARP['painted_cells'](lambda boxes: ATLAS['atlas'](HERE / 'master.png', boxes), CELLS, True)
    ease = WARP['ease']

    def draw(model, angle, phase, moving):
        tall = model == 80
        side = angle == 'east'
        scale = (1.24 if tall else .76) * (1 if moving else .65)
        pitch = TORSO[phase] * (1 if moving else .62)

        def deform(x, y):
            # Pale scarf tips cross the wide part of the native silhouette
            # while the upper body and silk hem each follow a slower beat.
            reach = ease((.54 - x) / .50) if side else ease((abs(x - .5) - .13) / .35)
            scarf = reach * ease((y - .37) / .21)
            lag = 1 if x > .5 and not side else 0
            cloth = TRAIL[(phase + lag) % 6] * scarf * scale
            hem = ease((y - .72) / .23) * (1 - min(1, abs(x - .50) * 2))
            reach_sign = -1 if x < .5 else 1
            drift = pitch * (1 - y) * 1.32
            return drift + reach_sign * cloth * .47 - pitch * hem * .31, cloth + pitch * hem * .47

        return WARP['remap'](source[model, angle], deform)

    AIR['build'](HERE, 'Original cloud-silk spirit growth for Pet25049', (25049, 79, 80),
                 draw, REFERENCES, check)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--check', action='store_true')
    build(cli.parse_args().check)
