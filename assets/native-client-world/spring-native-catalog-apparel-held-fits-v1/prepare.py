"""Draw separate fitted cloth, loose charms and rear panels for three original body garments."""

import argparse
from pathlib import Path
import runpy

from PIL import Image, ImageChops, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
FINISH = runpy.run_path(str(HERE.parent / 'spring-native-catalog-apparel-fit-finishes-v1/prepare.py'))
BASE, GARMENT = FINISH['BASE'], FINISH['GARMENT']
NATIVE_SLOTS = GARMENT['slot_art']
NATIVE_SLOTS.__globals__['registered'] = FINISH['align']
PAINT_REAR = BASE['rear_jersey']
RESAMPLE = Image.Resampling.LANCZOS
STRIDE_SWAY = (0, .06, .10, .02, -.06, -.10)


def islands(image, threshold=64):
    alpha = image.getchannel('A')
    pending = {(x, y) for y in range(alpha.height) for x in range(alpha.width)
               if alpha.getpixel((x, y)) >= threshold}
    components = []
    while pending:
        seed = min(pending)
        pending.remove(seed)
        queue = [seed]
        for x, y in queue:
            for neighbor in ((x-1, y), (x+1, y), (x, y-1), (x, y+1)):
                if neighbor in pending:
                    pending.remove(neighbor)
                    queue.append(neighbor)
        cols, rows = zip(*queue, strict=True)
        components.append((len(queue), (min(cols), min(rows), max(cols)+1, max(rows)+1), queue))
    return sorted(components, key=lambda row: (-row[0], row[1]))


def masked_cell(image, vertices):
    mask = Image.new('L', image.size)
    ImageDraw.Draw(mask).polygon([(round(x * image.width), round(y * image.height))
                                 for x, y in vertices], fill=255)
    result = image.copy()
    result.putalpha(ImageChops.multiply(image.getchannel('A'), mask))
    return BASE['MOTION']['BACK']['trim'](result)


def cut_garment(image, item_id):
    if item_id == 2278:
        # Source heart drops sit beside the rose-petal skirt and float independently.
        img_mask = Image.new('L', image.size)
        body_island = islands(image)[0]
        ImageDraw.Draw(img_mask).point(body_island[2], fill=255)
        body = image.copy()
        body.putalpha(ImageChops.multiply(image.getchannel('A'), img_mask))
        body = BASE['MOTION']['BACK']['trim'](body)
        charms = (image.crop((0, 21, 42, 129)), image.crop((233, 20, 268, 115)))
    elif item_id == 2280:
        # The four ice charms and the inventory illustration's decorative shoes are outside the cloth cut.
        body = masked_cell(image, ((0, 0), (1, 0), (1, .46), (.77, .47), (.84, .83), (.56, .91),
                                   (.43, .91), (.16, .83), (.24, .45), (0, .46)))
        charms = (image.crop((4, 106, 31, 138)), image.crop((203, 100, 231, 136)))
    else:
        body = image
        charms = ()
    return body, charms


def owned_icon_cell(item_id):
    catalog = BASE['IO']['read'](BASE['ROOT'] / 'assets/native-client-ui/cladorn-extra-v1/manifest.json')
    icon = next(record for record in catalog['items'] if record['itemId'] == item_id)
    frame = icon['frames'][0]
    record = {key: frame[key] for key in ('file', 'sha256')}
    with Image.open(BASE['WORLD']['verified'](record)) as decoded:
        picture = BASE['MOTION']['BACK']['trim'](decoded.convert('RGBA'))
    return picture, record


def build_rear(artwork, item_id, formal):
    if item_id == 3958:
        body, _ = owned_icon_cell(item_id)
    else:
        body, _ = cut_garment(artwork, item_id)
    return PAINT_REAR(body, item_id, formal)


def build_view(picture, width, height):
    return picture.convert('RGBa').resize((width, height), RESAMPLE).convert('RGBA')


def local_cell(picture, stock, sway, squash, item_id, ornaments):
    if not ornaments:
        return FINISH['align'](picture, stock, sway, squash, item_id)
    components = islands(stock)
    _, bounds, _ = components[0]
    left, top, right, bottom = bounds
    output = Image.new('RGBA', stock.size)
    body = FINISH['align'](picture, stock.crop(bounds), sway, squash, item_id)
    output.alpha_composite(body, (left, top))
    # Register independent owned drops in the native side/vertical banks. Only
    # the bounding rectangles and order inform placement. The visible pixels
    # always come from the two owned pieces, fitted to each frame's window.
    for _, (x0, y0, x1, y1), _ in components[1:]:
        width, height = x1-x0, y1-y0
        if width < 2 or height < 2:
            continue
        tile = ornaments[int(x0 >= (left + right) / 2)]
        output.alpha_composite(build_view(tile, width, height), (x0, y0))
    return output


def slots(item_id, metadata, originals, atlas, action):
    if item_id == 3958:
        return NATIVE_SLOTS(item_id, metadata, originals, atlas, action)
    stride, canonical, mirrors = GARMENT['find_slot_aliases'](metadata, originals)
    front, ornaments = cut_garment(atlas[3], item_id)
    back = atlas[1]
    side = front.crop((round(front.width * .10), 0, round(front.width * .95), front.height))
    views = (side, back, ImageOps.mirror(side), front)
    result, timing = {}, {}
    for i, representative in enumerate(canonical):
        if representative != i:
            result[i] = result[representative]
            timing[i] = {'repeatOf': representative}
        elif i in mirrors:
            result[i] = ImageOps.mirror(result[mirrors[i]])
            timing[i] = {'mirrorOf': mirrors[i]}
        else:
            direction, phase = divmod(i, stride)
            lean = STRIDE_SWAY[phase] * (.58 if action == 'stand' else 1)
            scale = 1 + (0, -.025, .036, -.04, .026, -.018)[phase]
            result[i] = local_cell(views[direction], originals[i], lean, scale, item_id, ornaments)
            timing[i] = {'cel': direction, 'lean': lean, 'verticalChange': scale}
    return result, canonical, mirrors, timing


def encode(raw, artwork, rear, item_id, action, mixed_catalog, regions):
    if item_id == 3958:
        artwork, record = owned_icon_cell(item_id)
        payload, metadata, frames, evidence = BASE['encode'](raw, artwork, rear, item_id, action,
                                                              mixed_catalog, regions=True)
        return payload, metadata, frames, {**evidence, 'normalizedOriginalIcon': record}
    return BASE['encode'](raw, artwork, rear, item_id, action, mixed_catalog, regions=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback', type=Path)
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    # All modifications are scoped to the independent module instances loaded here.
    BASE['encode'].__globals__['GARMENT']['slot_art'] = slots
    build = BASE['build']
    build.__globals__['encode'] = encode
    build.__globals__['rear_jersey'] = build_rear
    output = build(args.check, True, True, args.from_readback, custom=HERE)
    if args.fixture:
        BASE['WORLD']['exercise'](*output, args.check)


if __name__ == '__main__':
    main()
