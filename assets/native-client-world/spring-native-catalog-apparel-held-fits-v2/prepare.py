"""Fit three original winter garments into their registered four-direction clothing banks."""

import argparse
from pathlib import Path
import runpy

from PIL import Image, ImageChops, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
FINISH = runpy.run_path(str(HERE.parent / 'spring-native-catalog-apparel-fit-finishes-v1/prepare.py'))
BASE, GARMENT = FINISH['BASE'], FINISH['GARMENT']
PAINT_REAR = BASE['rear_jersey']
MOTION = BASE['MOTION']
TRIM = MOTION['BACK']['trim']
RESAMPLE = Image.Resampling.LANCZOS


def garment_cut(image, item_id, direction):
    if item_id == 2240:
        # The lower cuffs finish above the separately worn actor boots.
        return TRIM(image.crop((0, 0, image.width, round(image.height * .85))))
    width, height = image.size
    mask = Image.new('L', image.size)
    draw = ImageDraw.Draw(mask)
    if direction == 'side':
        # Keep the far shoulder and let the visible sleeve fall toward the rear.
        border = ((0, 0), (1, 0), (1, .48), (.70, .57), (.58, .66),
                  (.52, .81), (.40, 1), (0, 1))
        draw.polygon([(round(x * width), round(y * height)) for x, y in border], 255)
    else:
        # Separate the two front panels beneath the brooch.
        draw.rectangle((0, 0, width, height), fill=255)
        opening = ((.46, .51), (.55, .51), (.60, .69), (.67, .92), (.69, 1),
                   (.32, 1), (.34, .88), (.42, .64))
        draw.polygon([(round(x * width), round(y * height)) for x, y in opening], 0)
    body = image.copy()
    body.putalpha(ImageChops.multiply(image.getchannel('A'), mask))
    return TRIM(body)


def build_rear(artwork, item_id, formal):
    if item_id == 2240:
        return PAINT_REAR(garment_cut(artwork, item_id, 'back'), item_id, formal)
    back = PAINT_REAR(artwork, item_id, formal)
    width, height = artwork.size
    # The source cloak's side weave supplies the continuous cloth on the rear.
    # Keep the fur collar and pale hem at the boundaries of the stitch.
    patch_y = round(height * .39)
    left, right = round(width * .29), round(width * .73)
    fabric = artwork.crop((round(width * .22), patch_y, round(width * .40), round(height * .93)))
    fabric = fabric.resize((right-left, height-patch_y), RESAMPLE)
    alpha = Image.new('L', fabric.size)
    for y in range(alpha.height):
        fade = min(1, y / max(1, alpha.height * .09), (alpha.height - y) / max(1, alpha.height * .08))
        for x in range(alpha.width):
            opacity = min(1, x / max(1, alpha.width * .14), (alpha.width - x) / max(1, alpha.width * .14))
            alpha.putpixel((x, y), round(255 * fade * opacity))
    fabric.putalpha(ImageChops.multiply(fabric.getchannel('A'), alpha))
    back.alpha_composite(fabric, (left, patch_y))
    return back


def fitted(image, original, lean, squash, item_id):
    base = FINISH['align'](image, original, lean, squash, item_id)
    reference = [MOTION['alpha_mask'](original, threshold) for threshold in (32, 128)]
    best = base
    score = MOTION['silhouette_score'](reference, best)
    if score >= .63:
        return best
    bounds = base.getchannel('A').getbbox()
    left, top, right, bottom = bounds
    material = base.crop(bounds).convert('RGBa')
    for sx, sy in ((.86, 1), (.92, 1), (1, .86), (1, .92), (1.12, 1), (1.08, 1.08)):
        width, height = max(1, round(material.width * sx)), max(1, round(material.height * sy))
        picture = material.resize((width, height), RESAMPLE).convert('RGBA')
        for dx, dy in FINISH['OFFSETS']:
            x = (left + right - width) // 2 + dx
            y = (top + bottom - height) // 2 + dy
            if min(x, y) < 0 or x + width > original.width or y + height > original.height:
                continue
            candidate = Image.new('RGBA', original.size)
            candidate.alpha_composite(picture, (x, y))
            candidate_score = MOTION['silhouette_score'](reference, candidate)
            if candidate_score > score:
                best, score = candidate, candidate_score
    return best


def winter_slots(item_id, metadata, originals, atlas, action):
    side = garment_cut(atlas[3], item_id, 'side')
    front = garment_cut(atlas[3], item_id, 'front')
    frames, canonical, mirrors, timing = BASE_SLOTS(item_id, metadata, originals,
                                                    (side, atlas[1], ImageOps.mirror(side), front), action)
    if item_id != 4320:
        return frames, canonical, mirrors, timing
    # The near shoulder lifts twice in the frontal stride. Keep the opening
    # between the swept shoulder piece and the loose satin front panel.
    for index, source in enumerate(canonical):
        if index != source:
            frames[index] = frames[source]
        elif index in mirrors:
            frames[index] = ImageOps.mirror(frames[mirrors[index]])
        elif index in (20, 23):
            cel = frames[index].copy()
            width, height = cel.size
            mask = Image.new('L', (width * 4, height * 4), 255)
            bounds = (.14, .23, .35, .70)
            if index == 23:
                bounds = (1-bounds[2], bounds[1], 1-bounds[0], bounds[3])
            ImageDraw.Draw(mask).ellipse(tuple(round(value * extent) for value, extent in zip(
                bounds, (*mask.size, *mask.size), strict=True)), fill=0)
            cut = mask.resize(cel.size, RESAMPLE)
            cel.putalpha(ImageChops.multiply(cel.getchannel('A'), cut))
            frames[index] = cel
            timing[index]['shoulderLift'] = 'left' if index == 20 else 'right'
    return frames, canonical, mirrors, timing


BASE_SLOTS = GARMENT['slot_art']


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback', type=Path)
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    BASE_SLOTS.__globals__['registered'] = fitted
    BASE['encode'].__globals__['GARMENT']['slot_art'] = winter_slots
    build = BASE['build']
    build.__globals__['rear_jersey'] = build_rear
    output = build(args.check, True, True, args.from_readback, custom=HERE)
    if args.fixture:
        BASE['WORLD']['exercise'](*output, args.check)


if __name__ == '__main__':
    main()
