"""Project a BGRA pet and its separately identified fixed ground shadow."""

from pathlib import Path
import runpy

from PIL import Image


HERE = Path(__file__).resolve().parent
BGRA = runpy.run_path(str(HERE.parent / 'spring-native-pet-growth-plume-penguin-v1/bgra.py'))
BASE = BGRA['BASE']


def windows(cel, _has_shadow):
    body = BASE['primary_bbox'](cel)
    plane = Image.new('L', cel.size)
    plane.putdata([255 if pixel == (0, 0, 0, 102) else 0 for pixel in cel.get_flattened_data()])
    shadow = plane.getbbox()
    if not body or not shadow or body[1] >= shadow[1]:
        raise ValueError('Fixed native body and shadow are not separately traceable')
    return body, shadow


def build(folder, title, route, draw, refs, check, *, flight):
    BGRA['bank'].__globals__['windows'] = windows
    io = BGRA['IO']
    write = io['json_write']

    def save(path, record, replay):
        if path.name == 'art-evidence.json':
            record = {**record, 'groundMotion': not flight, 'separateBodyAndGroundWindows': True}
        return write(path, record, replay)

    io['json_write'] = save
    directions = BGRA['DIRECTIONS']
    BGRA['build'](folder, title, route, draw, refs, check, layout={'stand': 24, 'walk': 24},
                  views={'stand': directions, 'walk': directions}, has_shadow=True)
