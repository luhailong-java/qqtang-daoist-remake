"""Fit original sewn bodies, trailing cloth and attached wing panels to stand and walk."""

import argparse
from pathlib import Path
import runpy

from PIL import Image, ImageChops, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
TAILOR = runpy.run_path(str(HERE.parent / 'spring-native-catalog-apparel-held-fits-v3/prepare.py'))
BASE, GARMENT = TAILOR['BASE'], TAILOR['GARMENT']
TRIM, RESAMPLE = TAILOR['TRIM'], TAILOR['RESAMPLE']
FIT, MOTION = TAILOR['FIT'], TAILOR['MOTION']
PAINT_REAR = BASE['rear_jersey']
NATIVE_SLOTS = GARMENT['slot_art']
NATIVE_SLOTS.__globals__['registered'] = FIT
STEPS = (0, .056, .10, .015, -.057, -.093)
RGB565_ALPHA = [(((value*32 + 127)//255)*255 + 16)//32 for value in range(256)]


def crop_cloth(art, upper=0., lower=.86, start=0., end=1.):
    return TRIM(art.crop((round(art.width*start), round(art.height*upper),
                          round(art.width*end), round(art.height*lower))))


def rear_cloth(art, item_id, formal):
    if item_id == 1256:
        ties = Image.new('RGBA', (120, 120))
        draw = ImageDraw.Draw(ties)
        ribbon = ((10, 1), (21, 1), (23, 26), (37, 32), (45, 40), (47, 55), (60, 63), (60, 89),
                  (46, 103), (44, 118), (12, 118), (12, 99), (5, 96), (5, 56), (10, 39))
        draw.polygon(ribbon, fill='#d68c7b', outline='#a35846', width=3)
        draw.polygon([(119-x,y) for x,y in ribbon], fill='#e2997c', outline='#a35846', width=3)
        draw.rounded_rectangle((29, 61, 91, 89), 9, fill='#eaa58a', outline='#a35846', width=3)
        draw.ellipse((46, 57, 71, 91), fill='#f4b69c', outline='#a35846', width=3)
        draw.line(((19, 12), (18, 34), (38, 50), (53, 66)), fill='#ffdab4', width=4)
        draw.line(((103, 12), (103, 37), (84, 51), (64, 69)), fill='#ffdab4', width=4)
        return TRIM(ties)
    return PAINT_REAR(crop_cloth(art), item_id, formal)


def apron_side(art, near, lifted=False):
    cel = Image.new('RGBA', (180, 126))
    draw = ImageDraw.Draw(cel)
    ribbon = ((12, 13), (29, 17), (34, 37), (55, 42), (64, 51), (59, 65), (44, 70),
              (36, 78), (34, 108), (20, 103), (12, 107), (10, 94), (17, 74), (2, 64), (0, 41))
    draw.polygon(ribbon, fill='#eb9b8b', outline='#a85950', width=4)
    draw.line(((15, 28), (25, 57), (48, 57), (26, 78), (22, 97)), fill='#ffd6a6', width=5)
    if lifted:
        draw.polygon(((9, 56), (42, 42), (69, 48), (98, 56), (98, 68), (44, 69), (6, 77)),
                     fill='#f1a799', outline='#a85950', width=4)
        draw.line(((28, 66), (49, 54), (71, 57), (91, 61)), fill='#ffd6a6', width=4)
        draw.rounded_rectangle((116, 26, 145, 35), radius=4, fill='#eda191', outline='#a85950', width=3)
    strap = ((44, 59), (63, 26), (68, 8), (78, 4), (94, 7), (106, 25))
    draw.line(strap, fill='#ae5b4e', width=11, joint='curve')
    draw.line(strap, fill='#ffd1ae', width=5, joint='curve')
    fabric = crop_cloth(art, .22, .94, .24, .79).resize((111, 112), RESAMPLE)
    mask = Image.new('L', fabric.size)
    dart = ((23, 2), (37, 3), (39, 12), (61, 22), (75, 36), (98, 73), (110, 90), (104, 108),
            (85, 111), (66, 101), (47, 77), (30, 59), (6 if near else 18, 51), (14, 39), (24, 37))
    ImageDraw.Draw(mask).polygon(dart, fill=255)
    fabric.putalpha(ImageChops.multiply(fabric.getchannel('A'), mask))
    cel.alpha_composite(fabric, (69, 14))
    return TRIM(cel)


def rear_ribbons(size, direction, lean, inset):
    width, height = size
    clip = Image.new('RGBA', (width*4, height*4))
    draw = ImageDraw.Draw(clip)
    strand = ((.05, .015), (.075, .125), (.13, .24), (.20+lean*.25, .36), (.31, .53), (.28, .64),
              (.19, .51), (.10, .39), (.045, .24), (.025, .12))
    if direction in (0, 2):
        strand = tuple((x*1.27, y*.67) for x,y in strand)
    else:
        strand = tuple((x+inset, y*(1.13 if inset else 1)) for x,y in strand)
    if direction == 2:
        strand = tuple((1-x, y) for x,y in strand)
    strands = (strand, tuple((1-x, y) for x,y in strand)) if direction in (1, 3) else (strand,)
    for points in strands:
        coords = [(round(x*clip.width), round(y*clip.height)) for x,y in points]
        draw.polygon(coords, fill='#624572', outline='#31243c', width=3)
        draw.line(coords[:5], fill='#ba92c1', width=5, joint='curve')
        draw.line(coords[2:5], fill='#d7ada7', width=2, joint='curve')
    return clip.resize(size, RESAMPLE)


def fit_spellcloth(art, stock, window, direction, lean, squash):
    width, height = stock.size
    references = [MOTION['alpha_mask'](stock, threshold) for threshold in (32, 128)]
    candidates = []
    for attachment in (57, 61, 63):
        start = max(0, min(height-2, attachment - window[1]))
        main = stock.crop((0, start, width, height))
        core = TAILOR['COMPONENTS'](main, 96)[0][1]
        fitted = FIT(art, main.crop(core), lean, squash, 3906)
        for inset in (0, .045, .08):
            result = rear_ribbons(stock.size, direction, lean, inset)
            result.alpha_composite(fitted, (core[0], start + core[1]))
            candidates.append(result)
    return max(candidates, key=lambda result: MOTION['silhouette_score'](references, result))


def bee_wings(size, beat, border):
    width, height = size
    plate = Image.new('RGBA', (width * 4, height * 4))
    draw = ImageDraw.Draw(plate)
    rise = (0, -.026, .018, 0, .026, -.018)[beat]
    upper = ((.42, .45), (.32, .22), (.22, .07), (.13, .018), (.07, .045), (.025, .17),
             (.014, .28), (.052, .40), (.11, .47), (.24, .51), (.34, .50))
    lower = ((.37, .44), (.22, .46), (.10, .52), (.05, .66), (.05, .76), (.095, .86),
             (.17, .885), (.28, .83), (.35, .73), (.41, .60))
    for flip in (False, True):
        for panel in (lower, upper):
            points = [(round((1-x if flip else x)*plate.width), round((y + rise)*plate.height)) for x,y in panel]
            draw.polygon(points, fill=(191, 227, 235, 76), outline=(205, 235, 244, 218), width=border)
            center = points[0]
            for joint in (points[3], points[5], points[7]):
                end = ((center[0]+joint[0]*3)//4, (center[1]+joint[1]*3)//4)
                draw.line((center, end), fill=(232, 247, 248, 116), width=3)
    return plate.resize(size, RESAMPLE)


def fit_bee(art, stock, beat, lean, scale):
    width, height = stock.size
    left, right = round(width*.22), round(width*.79)
    torso = crop_cloth(art, 0, 1, .24, .76)
    core = stock.crop((left, round(height*.21), right, height))
    body = FIT(torso, core, lean, scale, 4128)
    candidates = []
    for border in (4, 5, 7, 8):
        result = bee_wings(stock.size, beat, border)
        result.alpha_composite(body, (left, round(height*.21)))
        candidates.append(result)
    return best_overlap(stock, candidates)


def best_overlap(stock, candidates):
    reference = [MOTION['alpha_mask'](stock, threshold) for threshold in (32, 128)]
    return max(candidates, key=lambda picture: native_overlap(reference, picture))


def native_overlap(reference, picture):
    opacity = picture.getchannel('A').point(RGB565_ALPHA)
    compared = []
    for expected, threshold in zip(reference, (32, 128), strict=True):
        shape = opacity.point(lambda alpha: 255 if alpha >= threshold else 0)
        crossing = ImageChops.darker(expected, shape).histogram()[255]
        area = ImageChops.lighter(expected, shape).histogram()[255]
        compared.append(crossing / max(1, area))
    return min(compared)


def last_fit(picture, stock):
    reference = [MOTION['alpha_mask'](stock, threshold) for threshold in (32, 128)]
    if native_overlap(reference, picture) >= .64:
        return picture
    bounds = picture.getchannel('A').getbbox()
    x0, y0, x1, y1 = bounds
    material = picture.crop(bounds).convert('RGBa')
    candidates = [picture]
    for sx, sy in ((1, 1), (.86, 1), (.93, 1), (1.07, 1), (1.14, 1), (1, .89), (1, 1.11),
                   (1.05, .93), (.95, 1.07)):
        width, height = max(1, round(material.width*sx)), max(1, round(material.height*sy))
        patch = material.resize((width, height), RESAMPLE).convert('RGBA')
        for dx,dy in ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1), (-1, 1), (1, -1), (-1, -1), (1, 1)):
            fitted = Image.new('RGBA', stock.size)
            fitted.alpha_composite(patch, ((x0+x1-width)//2+dx, (y0+y1-height)//2+dy))
            candidates.append(fitted)
    best = max(candidates, key=lambda fitted: native_overlap(reference, fitted))
    for offset in (-18, -9, 9, 18):
        adjusted = best.copy()
        alpha = best.getchannel('A').point(lambda value: max(0, min(255, value + offset)) if value else 0)
        adjusted.putalpha(alpha)
        candidates.append(adjusted)
    return max(candidates, key=lambda fitted: native_overlap(reference, fitted))


def apron_gap(cel, direction, phase):
    if direction not in (0, 2) or phase not in (4, 5):
        return cel
    mask = Image.new('L', (cel.width*4, cel.height*4), 255)
    opening = ((.41, .24), (.57, .24), (.64, .35), (.69, .57), (.49, .56), (.46, .46))
    if direction == 2:
        opening = tuple((1-x,y) for x,y in opening)
    ImageDraw.Draw(mask).polygon([(round(x*mask.width), round(y*mask.height)) for x,y in opening], fill=0)
    shape = cel.copy()
    shape.putalpha(ImageChops.multiply(cel.getchannel('A'), mask.resize(cel.size, RESAMPLE)))
    return shape


def raised_neckline():
    neckline = Image.new('RGBA', (180, 84))
    draw = ImageDraw.Draw(neckline)
    # Separate the lifted red shoulder leaves over the narrow charcoal collar.
    collar = ((4, 42), (36, 35), (60, 28), (78, 33), (91, 44), (117, 36), (142, 30),
              (173, 37), (180, 54), (164, 63), (139, 64), (110, 73), (50, 72), (23, 83), (6, 75))
    draw.polygon(collar, fill='#323748', outline='#422827', width=5)
    draw.line(((10, 61), (51, 61), (76, 58), (105, 62), (135, 54), (173, 52)), fill='#d88d4a', width=5)
    leaf = ((2, 0), (18, 6), (29, 18), (55, 23), (70, 34), (71, 46), (55, 52),
            (23, 46), (8, 30))
    for wing in (leaf, tuple((179-x, y) for x,y in leaf)):
        draw.polygon(wing, fill='#b94c3b', outline='#6f3328', width=5)
        draw.line(wing[:5], fill='#e57f56', width=4, joint='curve')
    return neckline


def fit_candidates(views, stock, lean, scale, item_id):
    fit = TAILOR['fit_apron'] if item_id == 1256 else FIT
    references = [MOTION['alpha_mask'](stock, threshold) for threshold in (32, 128)]
    return max((fit(view, stock, lean, scale, item_id) for view in views),
               key=lambda paint: MOTION['silhouette_score'](references, paint))


def cloth_slots(item_id, meta, stock, atlas, action):
    if item_id in (2364, 2910):
        images, canonical, mirrors, timing = NATIVE_SLOTS(item_id, meta, stock, atlas, action)
        if item_id == 2910 and action == 'walk':
            for index, representative in enumerate(canonical):
                if representative != index:
                    images[index] = images[representative]
                elif index in mirrors:
                    images[index] = ImageOps.mirror(images[mirrors[index]])
                elif index == 23:
                    collar = crop_cloth(atlas[3], 0., .39)
                    panel = TAILOR['fit_robe'](collar, stock[index], -.085, .981, item_id)
                    painted = TAILOR['fit_robe'](raised_neckline(), stock[index], -.085, .981, item_id)
                    images[index] = best_overlap(stock[index], (images[index], panel, painted,
                                                               last_fit(panel, stock[index]),
                                                               last_fit(painted, stock[index])))
                    timing[index]['layer'] = 'raised shoulder and collar'
        return images, canonical, mirrors, timing
    stride, canonical, mirrors = GARMENT['find_slot_aliases'](meta, stock)
    original = atlas[3]
    front = original if item_id == 1256 else crop_cloth(original)
    side = apron_side(original, False) if item_id == 1256 else crop_cloth(front, 0, 1, .07, .91)
    normal = (side, atlas[1], ImageOps.mirror(side), front)
    alt = apron_side(original, True) if item_id == 1256 else crop_cloth(front, 0, 1, .12, .95)
    side_options = (alt, side, front)
    if item_id == 1256:
        side_options = (apron_side(original, True, lifted=True),) + side_options
    options = (side_options, (atlas[1],), tuple(ImageOps.mirror(view) for view in side_options),
               (front, crop_cloth(front, .05, 1)))
    images, timing = {}, {}
    for index, representative in enumerate(canonical):
        if index != representative:
            images[index] = images[representative]
            timing[index] = {'repeatOf': representative}
        elif index in mirrors:
            images[index] = ImageOps.mirror(images[mirrors[index]])
            timing[index] = {'mirrorOf': mirrors[index]}
        else:
            direction, phase = divmod(index, stride)
            lean = STEPS[phase] * (.6 if action == 'stand' else 1)
            scale = (1, .978, 1.044, .956, 1.027, .981)[phase]
            if item_id == 3906:
                info = meta['frames'][index]
                images[index] = fit_spellcloth(normal[direction], stock[index], info['frameOffset'], direction, lean, scale)
            elif item_id == 4128 and direction in (1, 3):
                images[index] = fit_bee(normal[direction], stock[index], phase, lean, scale)
            else:
                images[index] = fit_candidates(options[direction], stock[index], lean, scale, item_id)
            if item_id == 1256:
                gap = apron_gap(images[index], direction, phase)
                if direction in (0, 2) and phase in (4, 5):
                    seam = Image.new('RGBA', (gap.width*4, gap.height*4))
                    stitch = ((.37, .45), (.55, .49), (.62, .52), (.55, .56), (.43, .54))
                    if direction == 2:
                        stitch = tuple((1-x,y) for x,y in stitch)
                    ImageDraw.Draw(seam).polygon([(round(x*seam.width), round(y*seam.height)) for x,y in stitch],
                                                 fill='#e9a184')
                    raised = gap.copy()
                    raised.alpha_composite(seam.resize(gap.size, RESAMPLE))
                    images[index] = best_overlap(stock[index], (images[index], gap, raised,
                                                                   last_fit(raised, stock[index])))
            if item_id in (1256, 4128):
                images[index] = last_fit(images[index], stock[index])
            timing[index] = {'cel': direction, 'lean': lean, 'verticalChange': scale}
    return images, canonical, mirrors, timing


def encode(raw, artwork, rear, item_id, action, mixed_catalog, regions):
    use_existing_fit = item_id in (2364, 2910)
    if use_existing_fit:
        artwork = crop_cloth(artwork)
    return BASE['encode'](raw, artwork, rear, item_id, action, mixed_catalog, regions=use_existing_fit)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback', type=Path)
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    BASE['encode'].__globals__['GARMENT']['slot_art'] = cloth_slots
    build = BASE['build']
    build.__globals__['rear_jersey'] = rear_cloth
    build.__globals__['encode'] = encode
    result = build(args.check, True, True, args.from_readback, custom=HERE)
    if args.fixture:
        BASE['WORLD']['exercise'](*result, args.check)


if __name__ == '__main__':
    main()
