"""Keep a known BGRA ground-ink plane separate from the pet pose."""

from pathlib import Path
import runpy

from PIL import Image


HERE = Path(__file__).resolve().parent
BGRA = runpy.run_path(str(HERE.parent / 'spring-native-pet-growth-plume-penguin-v1/bgra.py'))
BASE = BGRA['BASE']


def make_windows(ground_rgb):
    signature = (*ground_rgb, 77)

    def windows(cel, _has_shadow):
        body = BASE['primary_bbox'](cel)
        mask = Image.new('L', cel.size)
        mask.putdata([255 if pixel == signature else 0 for pixel in cel.get_flattened_data()])
        shadow = mask.getbbox()
        if not body or not shadow or body[1] >= shadow[1]:
            raise ValueError('Expected a solid pose and its separate ground ink')
        return body, shadow

    return windows


def build(folder, title, route, draw, refs, check, *, ground_rgb):
    BGRA['bank'].__globals__['windows'] = make_windows(ground_rgb)
    directions = BGRA['DIRECTIONS']
    BGRA['build'](folder, title, route, draw, refs, check, layout={'stand': 24, 'walk': 24},
                  views={'stand': directions, 'walk': directions}, has_shadow=True)
