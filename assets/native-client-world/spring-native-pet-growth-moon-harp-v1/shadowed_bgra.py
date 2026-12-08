"""Re-use the fixed BGRA bank with a separate body and shadow for each lineage."""

from pathlib import Path
import runpy

from PIL import Image


HERE = Path(__file__).resolve().parent
BGRA = runpy.run_path(str(HERE.parent / 'spring-native-pet-growth-plume-penguin-v1/bgra.py'))
BASE = BGRA['BASE']


def windows(cel, _has_shadow, flight):
    alpha = cel.getchannel('A')
    opaque = alpha.point(lambda value: 255 if value >= 244 else 0).getbbox()
    if not opaque:
        raise ValueError('Native pet cel lacks a solid pose')
    ground = Image.new('L', cel.size)
    ground_pixels = ground.load()
    pixels = cel.load()
    alpha_pixels = alpha.load()
    for y in range(opaque[3] if flight else max(0, opaque[3] - 16), cel.height):
        for x in range(cel.width):
            r, g, b, a = pixels[x, y]
            if r != g or g != b:
                continue
            if flight:
                ground_pixel = (r == 0 and 0 < a <= 77) or (r in (109, 152) and a == 179)
            else:
                ground_pixel = r == 51 and 0 < a <= 77
            if ground_pixel:
                ground_pixels[x, y] = 255
                alpha_pixels[x, y] = 0
    body = alpha.point(lambda value: 255 if value >= 136 else 0).getbbox()
    shadow = ground.getbbox()
    if not body or not shadow or (flight and shadow[1] <= body[3]):
        raise ValueError('Native body or ground-shadow relation changed')
    return body, shadow


def build(folder, title, route, draw, refs, check, *, flight):
    # Configure local copies of the encoding and fixture helpers for this source only.
    BGRA['bank'].__globals__['windows'] = lambda cel, has_shadow: windows(cel, has_shadow, flight)
    io = BGRA['IO']
    write = io['json_write']

    def save_evidence(path, record, replay):
        if path.name == 'art-evidence.json':
            record = {**record, 'groundMotion': not flight, 'separateBodyAndGroundShadowWindows': True}
        return write(path, record, replay)

    io['json_write'] = save_evidence
    directions = BGRA['DIRECTIONS']
    BGRA['build'](folder, title, route, draw, refs, check, layout={'stand': 24, 'walk': 24},
                  views={'stand': directions, 'walk': directions}, has_shadow=True)
