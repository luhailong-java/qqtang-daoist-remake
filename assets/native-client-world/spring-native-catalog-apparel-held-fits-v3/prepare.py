"""Build original skirt, armor, robe and knotted bib front, side and rear cels."""

import argparse
from pathlib import Path
import runpy

from PIL import Image, ImageChops, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
FITTING = runpy.run_path(str(HERE.parent / 'spring-native-catalog-apparel-held-fits-v2/prepare.py'))
COMPONENTS = runpy.run_path(str(HERE.parent / 'spring-native-catalog-apparel-held-fits-v1/prepare.py'))['islands']
BASE, GARMENT = FITTING['BASE'], FITTING['GARMENT']
TRIM, RESAMPLE = FITTING['TRIM'], FITTING['RESAMPLE']
FIT = FITTING['fitted']
MOTION = BASE['MOTION']
PAINT_REAR = BASE['rear_jersey']
SWAY = (0, .055, .085, 0, -.055, -.085)
PALETTES = {2988: ('#9973ac', '#f5c9d8', '#fff0d8'), 4350: ('#639ab8', '#b9e1eb', '#f1f9f1')}


def cut(picture, boundary):
    w, h = picture.size
    mask = Image.new('L', picture.size)
    ImageDraw.Draw(mask).polygon([(round(x*w), round(y*h)) for x, y in boundary], fill=255)
    result = picture.copy()
    result.putalpha(ImageChops.multiply(result.getchannel('A'), mask))
    return TRIM(result)


def front_cloth(picture, item_id):
    if item_id == 2988:
        return TRIM(picture.crop((0, 0, picture.width, round(picture.height * .83))))
    return picture


def side_cloth(picture, item_id):
    if item_id == 4350:
        return cut(picture, ((.20, .04), (.89, .02), (1, .46), (.91, .86), (.60, 1), (.36, .90), (0, .68)))
    if item_id == 4427:
        return TRIM(picture.crop((round(picture.width * .12), 0, round(picture.width * .78), picture.height)))
    if item_id == 4567:
        return cut(picture, ((0, .33), (.34, .27), (.45, 0), (.72, 0), (.74, .18), (.97, .31),
                             (1, 1), (.48, .92), (.40, .66), (0, .61)))
    return picture


def ties(wide=False):
    picture = Image.new('RGBA', (180, 80))
    draw = ImageDraw.Draw(picture)
    dark, cloth, seam = '#936437', '#e4b36d', '#ffe4ab'
    draw.polygon(((0, 29), (19, 32), (55, 37), (77, 34), (101, 34), (126, 37), (162, 32), (179, 27),
                  (169, 48), (117, 54), (65, 53), (11, 48)), fill=cloth, outline=dark, width=3)
    left = ((41, 10), (51, 1), (64, 0), (78, 17), (90, 33), (70, 43), (57, 37)) if wide else (
        (42, 12), (55, 4), (75, 17), (90, 33), (70, 43), (59, 37))
    right = tuple((180-x, y) for x, y in left)
    for points in (left, right, ((83, 41), (98, 46), (70, 79), (52, 67)),
                   ((102, 44), (87, 47), (113, 79), (131, 66))):
        draw.polygon(points, fill=cloth, outline=dark, width=4)
    draw.ellipse((75, 29, 107, 56), fill=cloth, outline=dark, width=4)
    draw.line(((64, 20), (79, 34), (97, 39), (115, 20)), fill=seam, width=5)
    return picture


def rear_cloth(picture, item_id, formal):
    if item_id == 4567:
        return ties()
    return PAINT_REAR(front_cloth(picture, item_id), item_id, formal)


def deco_tile(size, colors, opacity):
    w, h = size
    tile = Image.new('RGBA', (w*4, h*4))
    draw = ImageDraw.Draw(tile)
    outer, silk, reflection = [color + f'{opacity:02x}' for color in colors]
    draw.polygon(((0, h*2), (w*2, 0), (w*4-1, h*2), (w*2, h*4-1)), fill=outer)
    draw.polygon(((w, h*2), (w*2, 1), (w*3, h*2), (w*2, h*3)), fill=silk)
    draw.point((w*2, h), fill=reflection)
    return tile.resize(size, RESAMPLE)


def fit_with_decoration(art, stock, lean, scale, item_id):
    core = COMPONENTS(stock, 96)[0][1]
    result = Image.new('RGBA', stock.size)
    result.alpha_composite(FIT(art, stock.crop(core), lean, scale, item_id), core[:2])
    for _, (x0, y0, x1, y1), _ in COMPONENTS(stock, 32):
        if min(x1, core[2]) > max(x0, core[0]) and min(y1, core[3]) > max(y0, core[1]):
            continue
        patch = stock.getchannel('A').crop((x0, y0, x1, y1))
        strength = 190 if patch.getextrema()[1] >= 128 else 90
        result.alpha_composite(deco_tile((x1-x0, y1-y0), PALETTES[item_id], strength), (x0, y0))
    return result


def fit_robe(art, stock, lean, scale, item_id):
    core = COMPONENTS(stock, 96)[0][1]
    result = Image.new('RGBA', stock.size)
    result.alpha_composite(FIT(art, stock.crop(core), lean, scale, item_id), core[:2])
    return result


def fit_apron(art, stock, lean, scale, item_id):
    body = FIT(art, stock, lean, scale, item_id)
    reference = [MOTION['alpha_mask'](stock, threshold) for threshold in (32, 128)]
    best, score = body, MOTION['silhouette_score'](reference, body)
    if score >= .64:
        return body
    # Adjust upper strap and hem independently for the narrow side and tie banks.
    for neck in (-.12, -.06, 0, .06, .12):
        for hem in (-.12, -.06, 0, .06, .12):
            for rise in (-1, 0, 1):
                shape = Image.new('RGBA', body.size)
                for y in range(body.height):
                    ratio = y / max(1, body.height-1)
                    taper = 1 - abs(ratio-.5)*2
                    offset = round((neck*(1-ratio) + hem*ratio)*(1-taper)*body.width)
                    shape.alpha_composite(body.crop((0, y, body.width, y+1)), (offset, y+rise))
                trial = MOTION['silhouette_score'](reference, shape)
                if trial > score:
                    best, score = shape, trial
    return best


def fit_ties(art, stock, lean, scale, item_id):
    reference = [MOTION['alpha_mask'](stock, threshold) for threshold in (32, 128)]
    narrow = fit_apron(art, stock, lean, scale, item_id)
    broad = fit_apron(ties(wide=True), stock, lean, scale, item_id)
    candidates = [narrow, broad]
    for face in (narrow, broad):
        for vertical in (-1, 1):
            ribbon = Image.new('RGBA', face.size)
            ribbon.alpha_composite(face, (0, vertical))
            ribbon.alpha_composite(face)
            candidates.append(ribbon)
    return max(candidates, key=lambda candidate: MOTION['silhouette_score'](reference, candidate))


def slots(item_id, meta, stock, atlas, action):
    stride, canonical, mirrors = GARMENT['find_slot_aliases'](meta, stock)
    front = front_cloth(atlas[3], item_id)
    side = side_cloth(front, item_id)
    directions = (side, atlas[1], ImageOps.mirror(side), front)
    fit = {2988: fit_with_decoration, 4350: fit_with_decoration, 4427: fit_robe, 4567: fit_apron}[item_id]
    images, timing = {}, {}
    for index, source in enumerate(canonical):
        if index != source:
            images[index] = images[source]
            timing[index] = {'repeatOf': source}
            continue
        if index in mirrors:
            images[index] = ImageOps.mirror(images[mirrors[index]])
            timing[index] = {'mirrorOf': mirrors[index]}
            continue
        direction, phase = divmod(index, stride)
        lean = SWAY[phase] * (.56 if action == 'stand' else 1)
        scale = (1, .979, 1.036, .96, 1.028, .983)[phase]
        render = fit_ties if item_id == 4567 and direction == 1 else fit
        images[index] = render(directions[direction], stock[index], lean, scale, item_id)
        timing[index] = {'cel': direction, 'lean': lean, 'verticalChange': scale}
    return images, canonical, mirrors, timing


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback', type=Path)
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    BASE['encode'].__globals__['GARMENT']['slot_art'] = slots
    build = BASE['build']
    build.__globals__['rear_jersey'] = rear_cloth
    output = build(args.check, True, True, args.from_readback, custom=HERE)
    if args.fixture:
        BASE['WORLD']['exercise'](*output, args.check)


if __name__ == '__main__':
    main()
