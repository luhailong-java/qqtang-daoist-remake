"""Export individually drawn festive garment angles and fit their native motion."""

import argparse
from pathlib import Path
import runpy

from PIL import Image, ImageColor, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
REFIT = runpy.run_path(str(HERE.parent / 'spring-native-catalog-apparel-fit-finishes-v1/prepare.py'))
BASE, GARMENT = (REFIT[key] for key in ('BASE', 'GARMENT'))
IO = BASE['IO']
MOTION = BASE['MOTION']
BACK = runpy.run_path(str(HERE.parent / 'spring-native-catalog-held-backpack-cels-v1/prepare.py'))
ROWS = (2152, 2278, 2365, 4427)
SOURCE_SHA256 = '307d528922a72c53a86f07ef9a71c0cef30db9010e675689bfb7cbe0d945b0d5'


def atlas(check):
    source = HERE / 'master.png'
    if IO['digest'](source.read_bytes()) != SOURCE_SHA256:
        raise ValueError('Original generated garment atlas differs')
    with Image.open(source) as master:
        if master.mode != 'RGBA' or master.size != (1086, 1448):
            raise ValueError('Unexpected original atlas dimensions or alpha mode')
        drawings, frames = {}, []
        for row, item in enumerate(ROWS):
            cells = []
            for column, heading in enumerate(('east', 'north', 'south')):
                left, top = column * 362, row * 362
                crop = (left, top, left + 362, top + 362)
                cell = master.crop(crop)
                alpha = cell.getchannel('A')
                box = alpha.point(lambda value: 255 if value >= 48 else 0).getbbox()
                if not box or min(box[0], box[1], 362-box[2], 362-box[3]) < 12:
                    raise ValueError(f'{item}: garment overlaps its source cell edge')
                cell.putalpha(alpha.point(lambda value: 0 if value < 24 else value))
                garment = cell.crop(box)
                cells.append(garment)
                saved = IO['png_write'](HERE/'views'/str(item)/f'{heading}.png', garment, check)
                frames.append({'itemId': item, 'heading': heading, 'atlasCell': crop, 'alphaCrop': box, **saved})
            east, north, south = cells
            drawings[item] = [east, north, ImageOps.mirror(east), south]
    record = {'actualGeneration': IO['record'](HERE/'generation.json'), 'master': IO['record'](source), 'cels': frames}
    IO['json_write'](HERE/'cel-evidence.json', record, check)
    return drawings


def subregion(picture, rectangle):
    return picture.crop(tuple(round(value*size) for value,size in zip(
        rectangle, (*picture.size, *picture.size), strict=True)))


def artwork_piece(paint, original, item, y_fraction, primary, lean, squash):
    opacity = original.getchannel('A').getextrema()[1]
    if opacity < 64 or not primary and max(original.size) <= 8:
        tile = Image.new('RGBA', original.size)
        w, h = original.size
        palette = {2152:'#ffda86', 2278:'#ed9ab2', 2365:'#d7aedf', 4427:'#e4b879'}
        tone = (*ImageColor.getrgb(palette[item]), opacity)
        ImageDraw.Draw(tile).polygon(((w//2, 0), (w-1,h//2),(w//2,h-1),(0,h//2)), fill=tone)
        return tile
    whole = ((0,0,1,1), (.10,.08,.90,.78), (.16,.20,.89,.90), (.18,.37,.81,.98))
    hem = ((0,.37,1,.88), (0,.45,1,.94), (.11,.46,.89,.96), (.17,.51,.87,.98))
    upper = ((.06,.01,.71,.48), (.23,.06,.78,.46), (.24,.19,.91,.64), (.15,.12,.79,.52))
    windows = (hem+whole if primary and item in (2152, 2365) else whole+upper if primary else
               upper if y_fraction < .48 else hem)
    ref = [MOTION['alpha_mask'](original, threshold) for threshold in (32, 128)]
    best = None
    for rectangle in windows:
        section = subregion(paint, rectangle)
        if not section.getchannel('A').getbbox():
            continue
        try:
            proposed = REFIT['align'](section, original, lean, squash, item)
        except ValueError:
            continue
        score = MOTION['silhouette_score'](ref, proposed)
        if best is None or score > best[0]:
            best = score, proposed
    return best[1] if best else Image.new('RGBA', original.size)


def windowed_art(paint, original, lean, squash, item):
    whole = REFIT['align'](paint, original, lean, squash, item)
    ref = [MOTION['alpha_mask'](original, threshold) for threshold in (32, 128)]
    whole_score = MOTION['silhouette_score'](ref, whole)
    if whole_score >= .60:
        return whole
    segments = BACK['component_layout'](ref[0])
    if not segments:
        return whole
    board = Image.new('RGBA', original.size)
    for i, region in enumerate(segments):
        x0,y0,x1,y1 = region['box']
        center = ((y0+y1)/2)/original.height
        piece = artwork_piece(paint, original.crop((x0,y0,x1,y1)), item, center, i==0, lean, squash)
        board.alpha_composite(piece, (x0,y0))
    return board if MOTION['silhouette_score'](ref, board) > whole_score else whole


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback', type=Path)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    args = parser.parse_args()
    views = atlas(args.check)
    original_encode = BASE['encode']

    def encode(raw, artwork, rear, item, action, mixed_catalog, regions):
        return original_encode(raw, artwork, rear, item, action, mixed_catalog, False, views=views[item])

    def rendered_rear(artwork, item, formal):
        return views[item][1]

    build = BASE['build']
    build.__globals__.update(encode=encode, rear_jersey=rendered_rear)
    GARMENT['slot_art'].__globals__['registered'] = windowed_art
    output = build(args.check, True, True, args.from_readback, regions=True, custom=HERE)
    if args.fixture:
        BASE['WORLD']['exercise'](*output, args.check)


if __name__ == '__main__':
    main()
