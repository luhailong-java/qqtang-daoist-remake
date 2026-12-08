"""Export individually drawn festive garment angles and fit their native motion."""

import argparse
from functools import partial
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


def atlas(here, rows, source_sha, alpha_floor, crop_alpha, check, row_edges, margin):
    source = here / 'master.png'
    if IO['digest'](source.read_bytes()) != source_sha:
        raise ValueError('Original generated garment atlas differs')
    with Image.open(source) as master:
        if master.mode != 'RGBA' or master.size != (1086, 1448):
            raise ValueError('Unexpected original atlas dimensions or alpha mode')
        drawings, frames = {}, []
        for row, item in enumerate(rows):
            cells = []
            for column, heading in enumerate(('east', 'north', 'south')):
                left = column * 362
                top, bottom = row_edges[row:row+2]
                crop = (left, top, left + 362, bottom)
                cell = master.crop(crop)
                alpha = cell.getchannel('A')
                box = alpha.point(lambda value: 255 if value >= crop_alpha else 0).getbbox()
                if not box or min(box[0], box[1], cell.width-box[2], cell.height-box[3]) < margin:
                    raise ValueError(f'{item}: garment overlaps its source cell edge')
                cell.putalpha(alpha.point(lambda value: 0 if value < alpha_floor else value))
                garment = cell.crop(box)
                cells.append(garment)
                saved = IO['png_write'](here/'views'/str(item)/f'{heading}.png', garment, check)
                frames.append({'itemId': item, 'heading': heading, 'atlasCell': crop, 'alphaCrop': box, **saved})
            east, north, south = cells
            drawings[item] = [east, north, ImageOps.mirror(east), south]
    record = {'actualGeneration': IO['record'](here/'generation.json'), 'master': IO['record'](source),
              'alphaFloor':alpha_floor, 'cropAlpha':crop_alpha, 'cels': frames}
    IO['json_write'](here/'cel-evidence.json', record, check)
    return drawings


def subregion(picture, rectangle):
    return picture.crop(tuple(round(value*size) for value,size in zip(
        rectangle, (*picture.size, *picture.size), strict=True)))


def artwork_piece(paint, original, item, y_fraction, primary, lean, squash):
    opacity = original.getchannel('A').getextrema()[1]
    if opacity < 64 or not primary and max(original.size) <= 8:
        tile = Image.new('RGBA', original.size)
        w, h = original.size
        palette = {2152:'#ffda86', 2278:'#ed9ab2', 2365:'#d7aedf', 4427:'#e4b879',
                   1256:'#f2ae9d',2240:'#f7d889',2988:'#f8edb2',4319:'#e5c995',
                   1891:'#9ccfe5',2279:'#e5a1ba',4320:'#e8e3d8',4567:'#fedc90',
                   1249:'#fff4d7',2511:'#efcd7e',4349:'#ceb9e4',4350:'#c3ecff',
                   2280:'#aedcf8',3943:'#efbd78',3958:'#9dbfc4',4126:'#e7cb9d'}
        tone = (*ImageColor.getrgb(palette[item]), opacity)
        ImageDraw.Draw(tile).polygon(((w//2, 0), (w-1,h//2),(w//2,h-1),(0,h//2)), fill=tone)
        return tile
    whole = ((0,0,1,1), (.10,.08,.90,.78), (.16,.20,.89,.90), (.18,.37,.81,.98))
    hem = ((0,.37,1,.88), (0,.45,1,.94), (.11,.46,.89,.96), (.17,.51,.87,.98))
    upper = ((.06,.01,.71,.48), (.23,.06,.78,.46), (.24,.19,.91,.64), (.15,.12,.79,.52))
    windows = (hem+whole if primary and item in (2152, 2365, 2988) else whole+upper if primary else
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


def align_decoded(paint, original, lean, squash, item, quantized):
    material = windowed_art(paint, original, lean, squash, item)
    if not quantized:
        return material
    lut = [(((value*32+127)//255)*255+16)//32 for value in range(256)]
    reference = [MOTION['alpha_mask'](original, level) for level in (32, 128)]

    def overlap(picture):
        decoded = picture.copy()
        decoded.putalpha(picture.getchannel('A').point(lut))
        return MOTION['silhouette_score'](reference, decoded)

    best = overlap(material), material
    if best[0] >= .60:
        return material
    x0,y0,x1,y1 = material.getchannel('A').getbbox()
    body = material.crop((x0,y0,x1,y1)).convert('RGBa')
    for sx,sy in ((1,1),(.95,1.03),(1.04,.95),(.96,.96),(1.05,1.04),(.91,1.02)):
        width,height = max(1,round(body.width*sx)), max(1,round(body.height*sy))
        scaled = body.resize((width,height), Image.Resampling.LANCZOS).convert('RGBA')
        for dx,dy in ((0,0),(1,0),(-1,0),(0,1),(0,-1),(2,0),(-2,0),(-1,1),(1,1),(-1,-1),(1,-1)):
            x,y = (x0+x1-width)//2+dx, y1-height+dy
            if min(x,y)<0 or x+width>original.width or y+height>original.height:
                continue
            adjusted = Image.new('RGBA', original.size)
            adjusted.alpha_composite(scaled,(x,y))
            score = overlap(adjusted)
            if score > best[0]:
                best = score,adjusted
    return best[1]


def main(here=HERE, rows=ROWS, source_sha=SOURCE_SHA256, alpha_floor=24, crop_alpha=48,
         normalize=False, panel_views=None, row_edges=(0, 362, 724, 1086, 1448), margin=12):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback', type=Path)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    args = parser.parse_args()
    views = atlas(here, rows, source_sha, alpha_floor, crop_alpha, args.check, row_edges, margin)
    if panel_views is not None:
        views = panel_views(views, args.check)
    original_encode = BASE['encode']
    slots = GARMENT['slot_art'].__globals__

    def encode(raw, artwork, rear, item, action, mixed_catalog, regions):
        if normalize:
            metadata, _ = BASE['CODEC']['inspect_native'](raw, metadata_only=True)
            rgb565 = all(row['pixelMode'] == 3 for row in metadata['frames'])
            slots['registered'] = partial(align_decoded, quantized=rgb565)
        return original_encode(raw, artwork, rear, item, action, mixed_catalog, False, views=views[item])

    def rendered_rear(artwork, item, formal):
        return views[item][1]

    build = BASE['build']
    build.__globals__.update(encode=encode, rear_jersey=rendered_rear)
    slots['registered'] = windowed_art
    output = build(args.check, True, True, args.from_readback, regions=True, custom=here)
    if args.fixture:
        BASE['WORLD']['exercise'](*output, args.check)


if __name__ == '__main__':
    main()
