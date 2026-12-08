"""Fit original mounted vehicle views while preserving an open rider seat."""

import argparse
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageEnhance, ImageOps


HERE = Path(__file__).resolve().parent
BASE = runpy.run_path(str(HERE.parent / 'spring-native-surroundings-next-v1/prepare.py'))
OPEN_COCKPIT = runpy.run_path(str(HERE.parent / 'spring-native-open-wheel-cars-v1/prepare.py'))['register']
IO = BASE['IO']
ITEMS = {1480: 11, 1762: 17, 2066: 22, 2993: 37}
MASTER = '0e42b2888ff8c847eadabf2ae3363d98191861d1a532c6edaee49301b6f430a4'
COLUMN_EDGES = ((0, 362, 724, 1086), (0, 394, 714, 1086),
                (0, 394, 724, 1086), (0, 371, 720, 1086))


def original_views(check, here=HERE, items=ITEMS, master_sha=MASTER, columns=COLUMN_EDGES, adapt=None):
    source = here / 'master.png'
    if IO['digest'](source.read_bytes()) != master_sha:
        raise ValueError('Original mounted vehicle atlas changed')
    frames, artwork = [], {}
    with Image.open(source) as master:
        if master.mode != 'RGBA' or master.size != (1086, 1448):
            raise ValueError('Original mounted vehicle atlas dimensions or alpha changed')
        for row, item in enumerate(items):
            views = []
            y = row*362
            edges = columns[row]
            for index, heading in enumerate(('east', 'north', 'south')):
                bounds = (edges[index], y, edges[index+1], y+362)
                image = master.crop(bounds)
                alpha = image.getchannel('A')
                box = alpha.point(lambda a: 255 if a >= 144 else 0).getbbox()
                if not box or min(box[0], box[1], image.width-box[2], image.height-box[3]) < 6:
                    raise ValueError(f'{item}/{heading}: vehicle touches another atlas cell')
                image.putalpha(alpha.point(lambda a: 0 if a < 90 else a))
                cel = image.crop(box)
                entry = IO['png_write'](here/'views'/str(item)/f'{heading}.png', cel, check)
                frames.append({'itemId': item, 'direction': heading, 'cell': bounds, 'crop': box, **entry})
                if item in (1480, 2993):
                    cel = seat_rim(cel, item, index)
                    panel = IO['png_write'](here/'panels'/str(item)/f'{heading}.png', cel, check)
                    frames[-1]['closedLowerHull'] = panel
                if adapt is not None:
                    cel = adapt(cel, item, index)
                    panel = IO['png_write'](here/'panels'/str(item)/f'{heading}.png', cel, check)
                    frames[-1]['nativeArtwork'] = panel
                views.append(cel)
            east, north, south = views
            artwork[item] = (east, north, ImageOps.mirror(east), south)
    IO['json_write'](here/'cel-evidence.json', {'master': IO['record'](source),
                     'actualGeneration': IO['record'](here/'generation.json'), 'views': frames}, check)
    return artwork


def seat_rim(cel, item, direction):
    color, shade = ('#4e7558', '#203b31') if item == 1480 else ('#d68c84', '#925254')
    width, height = cel.size
    lacquer = Image.new('RGBA', cel.size)
    pen = ImageDraw.Draw(lacquer)
    # Screen-space torso retention calls for a proper front lip below the seat.
    left, right = (.23, .79) if direction == 0 else (.24, .76)
    top = .28 if item == 1480 else .26
    bounds = (int(width*left), int(height*top), int(width*right), int(height*.66))
    pen.rounded_rectangle(bounds, radius=round(height*.11), fill=color, outline='#b37a4e', width=5)
    pen.rounded_rectangle((bounds[0]+7,bounds[1]+7,bounds[2]-7,bounds[3]-4), radius=round(height*.09),
                          outline=shade, width=3)
    x0, y0, x1, _ = bounds
    pen.arc((x0+6,y0+4,x1-6,y0+round(height*.23)), 199, 340, fill='#f3cb86', width=4)
    lacquer.alpha_composite(cel)
    return lacquer


def place_vehicle(painted_view, stock, phase, checks, mode, item):
    direction, view = painted_view
    try:
        return BASE['local_fit'](view, stock, phase, checks, mode, item)
    except ValueError:
        # The elevated trim can enter an already exposed part of the rider's
        # face. Keep those exact pixels clear through the approved cockpit fit.
        shaded = ImageEnhance.Brightness(view.convert('RGB')).enhance(BASE['PHASE_LIGHT'][phase]).convert('RGBA')
        shaded.putalpha(view.getchannel('A'))
        return OPEN_COCKPIT(direction, stock, phase, checks, mode, item, painter=lambda *_: shaded)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback', type=Path)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    args = parser.parse_args()
    artwork = original_views(args.check)
    build = BASE['build']
    build.__globals__.update(HERE=HERE, ITEMS=ITEMS, distinct_views=lambda item, _icon: tuple(enumerate(artwork[item])),
                             local_fit=place_vehicle, __doc__=__doc__)
    result = build(args.from_readback, args.check)
    if not result[3]:
        parser.exit(1, 'No painted rider vehicle passed the native view requirements.\n')
    if args.fixture:
        BASE['CAP']['exercise'](*result, args.check)
