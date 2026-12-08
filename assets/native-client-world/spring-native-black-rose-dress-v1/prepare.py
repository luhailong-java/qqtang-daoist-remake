"""Install the rose-silk dress in the declared frames and the legacy hem planes."""

import argparse
from pathlib import Path
import runpy
from types import SimpleNamespace
from zipfile import ZipFile

from PIL import Image, ImageOps


HERE = Path(__file__).resolve().parent
ATLAS = runpy.run_path(str(HERE.parent / 'spring-native-catalog-drawn-garment-views-v1/prepare.py'))
BASE, GARMENT, IO, MOTION = (ATLAS[key] for key in ('BASE', 'GARMENT', 'IO', 'MOTION'))
FORMAT = SimpleNamespace(**BASE['CODEC'])
LEGACY = runpy.run_path(str(BASE['ROOT'] / 'scripts/native-legacy-apparel-envelope.py'))
STAND, WALK, PINS = (LEGACY[key] for key in ('STAND', 'WALK', 'PINS'))
ITEM = 2279
ITEM_ART = HERE.parent / 'spring-native-catalog-festival-textile-turns-v1'


def verify_source(path, raw):
    if IO['digest'](raw) != PINS[path]['sha256']:
        raise ValueError(f'Fixed rose dress source changed: {path}')
    return LEGACY['inspect_physical'](path, raw, FORMAT)


def artwork():
    files = IO['read'](ITEM_ART / 'cel-evidence.json')['cels']
    cuts = {}
    for reference in files:
        if reference['itemId'] != ITEM:
            continue
        path = BASE['ROOT'] / reference['file']
        if IO['digest'](path.read_bytes()) != reference['sha256']:
            raise ValueError(f'Painted rose dress angle changed: {path}')
        with Image.open(path) as picture:
            cuts[reference['heading']] = picture.convert('RGBA')
    east, north, south = (cuts[heading] for heading in ('east', 'north', 'south'))
    return east, north, ImageOps.mirror(east), south


def appended_paint(views, check):
    with ZipFile(BASE['SHARED']['ARCHIVE']) as archive:
        raw = archive.read(BASE['SHARED']['PREFIX'] + WALK)
    _, frames = verify_source(WALK, raw)
    art = []
    for frame in frames:
        stock = FORMAT.decode_native_frame(raw, frame)
        picture = ATLAS['windowed_art'](views[3], stock, 0, 1, ITEM)
        reference = [MOTION['alpha_mask'](stock, level) for level in (32, 128)]
        score = MOTION['silhouette_score'](reference, picture)
        if score < .60:
            raise ValueError(f'Rose dress hem silhouette at appended frame {frame["index"]} ({score:.3f})')
        record = IO['png_write'](HERE / 'appended' / f'{frame["index"]}.png', picture, check)
        art.append((FORMAT.encode_pixels(picture, 8), {'index': frame['index'], 'alphaOverlap': score, **record}))
    return art


def build(args):
    views = artwork()
    appended = appended_paint(views, args.check)
    render = BASE['encode']
    GARMENT['slot_art'].__globals__['registered'] = ATLAS['windowed_art']

    def encode(raw, icon, rear, item, action, mixed, regions):
        path = STAND if action == 'stand' else WALK
        original, frames = verify_source(path, raw)
        pin = PINS[path]
        end = pin['parsedByteLength']
        front, _, images, evidence = render(raw[:end], icon, rear, item, action, mixed, views=views)
        output = bytearray(raw)
        output[:end] = front
        output[end:pin['fragmentEnd']] = appended[0][0][pin['fragmentOffset']:]
        for frame, (pixels, _) in zip(frames, appended[:len(frames)], strict=True):
            start = frame['pixelDataOffset']
            output[start:start+frame['pixelByteLength']] = pixels
        output = bytes(output)
        evidence['appendedPlanes'] = [record for _, record in appended] if frames else []
        evidence['partialPlane'] = {'byteOffset': end, 'width': 43, 'height': 30,
                                    'planeByteOffset': pin['fragmentOffset'],
                                    'byteLength': pin['fragmentEnd']-end, 'authoredFrom': appended[0][1]}
        return output, original, images, evidence

    BASE['build'].__globals__.update(encode=encode, rear_jersey=lambda *_: views[1])
    result = BASE['build'](args.check, True, True, args.from_readback, regions=True, custom=HERE)
    if args.fixture:
        BASE['WORLD']['exercise'](*result, args.check)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--from-readback', type=Path)
    build(parser.parse_args())
