"""Bind the owned model-2 companion painting to its native hopping animation."""

import argparse
from math import cos, hypot, sin
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
WORLD = runpy.run_path(str(HERE.parent / 'spring-native-featured-bubbles-second-v1/prepare.py'))
FIRST = runpy.run_path(str(HERE.parent / 'spring-native-featured-bubbles-first-v1/prepare.py'))
AUDIT = runpy.run_path(str(HERE / 'audit.py'))
IO, CODEC = WORLD['IO'], WORLD['CODEC']
SOURCE = 'assets/native-client-ui/extra-icons-v1/painted-cells/class-018.png'
SOURCE_SHA = '01f6e5bc970edf9f2c56837ed4caaaa7d8aacfb87d374d9dbcc479abf494f03f'
SIDES = ('east', 'north', 'west', 'south')


def blank(size):
    return Image.new('RGBA', size)


def smooth_mask(size, circle, blur):
    mask = Image.new('L', size)
    ImageDraw.Draw(mask).ellipse(circle, fill=255)
    return mask.filter(ImageFilter.GaussianBlur(blur))


def base_projection():
    """Project the cub's own face and fur onto the front, side, and rear cel."""
    path = WORLD['verified']({'file': SOURCE, 'sha256': SOURCE_SHA})
    with Image.open(path) as image:
        alpha = image.getchannel('A').point(lambda a: max(0, (a-28)*255//227))
        im = image.copy()
        im.putalpha(alpha)
        front = im.crop(alpha.getbbox())
    width, height = front.size
    # The outer cheek strip excludes eyes, muzzle and pendant. It supplies
    # repeatable fur strands for the reprojected part of the round silhouette.
    swatch = front.crop((round(width*.14), round(height*.48), round(width*.22), round(height*.76)))
    swatch = swatch.filter(ImageFilter.GaussianBlur(.9))
    texture = swatch.load()
    fur = blank(front.size)
    material = fur.load()
    for y in range(height):
        v = y / (height-1)
        for x in range(width):
            u = x / (width-1)
            tx = int((x*.61+y*.15+5*sin(y/7)) % swatch.width)
            ty = int((y*.75+x*.12+4*cos(x/9)) % swatch.height)
            r, g, b, _ = texture[tx, ty]
            shine = max(0, 1 - hypot((u-.33)*1.62, (v-.36)*1.80))
            shadow = max(0, hypot((u-.47)*1.65, (v-.38)*1.50)-.45)
            s = int(45*shine-34*shadow)
            material[x, y] = (min(255, r+s//3), min(245, g+s), min(234, b+s), 255)
    fur = fur.filter(ImageFilter.GaussianBlur(.8))
    front_alpha = front.getchannel('A')
    cover = smooth_mask(front.size, (width*.11, height*.29, width*.89, height*1.12), 4)
    fur.putalpha(ImageChops.multiply(front_alpha, cover))
    north = front.copy()
    north.alpha_composite(fur)
    north.putalpha(front_alpha)

    # A near-side view keeps the eyes and muzzle on the right of the turning
    # silhouette. The rest of the volume uses the same reprojected fur.
    east = north.copy()
    face_mask = smooth_mask(front.size, (width*.47, height*.33, width*.86, height*.96), 3)
    face = front.copy()
    face.putalpha(ImageChops.multiply(front_alpha, face_mask))
    crop = face.getchannel('A').getbbox()
    face = face.crop(crop)
    reduced = face.convert('RGBa').resize((round(face.width*.82), face.height), Image.Resampling.LANCZOS).convert('RGBA')
    east.alpha_composite(reduced, (round(width*.52), crop[1]))
    east.putalpha(front_alpha)
    return {'east': east, 'north': north, 'south': front}


def body_window(image):
    """Locate the largest solid-shape component, excluding the hop shadow."""
    w, h = image.size
    alpha = image.getchannel('A').load()
    points = {(x, y) for y in range(h) for x in range(w) if alpha[x, y] >= 140}
    largest = []
    while points:
        queue = [points.pop()]
        component = queue.copy()
        while queue:
            x, y = queue.pop()
            for n in ((x+1,y), (x-1,y), (x,y+1), (x,y-1)):
                if n in points:
                    points.remove(n)
                    queue.append(n)
                    component.append(n)
        if len(component) > len(largest):
            largest = component
    if not largest:
        raise ValueError('Native pet is missing a visible body')
    xx, yy = zip(*largest, strict=True)
    return (min(xx), min(yy), max(xx)+1, max(yy)+1)


def fit(cel, stock, motion_phase):
    x1, y1, x2, y2 = body_window(stock)
    w, h = x2-x1, y2-y1
    small = cel.convert('RGBa').resize((w, h), Image.Resampling.LANCZOS).convert('RGBA')
    small = FIRST['move_glint'](small, motion_phase % 4)
    result = blank(stock.size)
    if stock.height - y2 >= 3:
        result = FIRST['shadow'](stock.size, max(10, round(w*.79)), min(6, stock.height-y2))
    result.alpha_composite(small, (x1, y1))
    return result


def record_bank(raw, action, cels, check):
    n = 16 if action == 'stand' else 24
    metadata, _ = CODEC['inspect_native'](raw, metadata_only=True)
    if (metadata['version'], metadata['frameCount'], metadata['directions'], metadata['declaredCanvas'],
        metadata['trailingByteLength']) != (65536, n, 4, [100, 100], 0):
        raise ValueError('Fixed model-2 envelope changed')
    stocks = [CODEC['decode_native_frame'](raw, f) for f in metadata['frames']]
    aliases = FIRST['aliases'](stocks)
    stride = n // 4
    frames = {}
    for i, stock in enumerate(stocks):
        d, phase = divmod(i, stride)
        if aliases[i] != i:
            frames[i] = frames[aliases[i]]
        elif d == 2:
            mate = i - stride*2
            if stock.size != stocks[mate].size or ImageOps.mirror(stocks[mate]).tobytes() != stock.tobytes():
                raise ValueError('Fixed pet east/west mirror changed')
            frames[i] = ImageOps.mirror(frames[mate])
        else:
            frames[i] = fit(cels[SIDES[d]], stock, phase)
    encoded, after, decoded = CODEC['replace_frames'](raw, frames)
    if FIRST['aliases']([pic for _, pic in decoded]) != aliases:
        raise ValueError('Rendered pet timing aliases differ')
    if IO['framing'](raw, metadata['frames']) != IO['framing'](encoded, after['frames']):
        raise ValueError('Rendered pet nonpixel headers differ')
    folder = HERE / 'model-2' / action
    preview = Image.new('RGB', (stride*112, 4*116), '#334b3a')
    draw = ImageDraw.Draw(preview)
    outputs = []
    for i, (slot, image) in enumerate(decoded):
        target = Image.new('RGBA', (100, 100), '#446250')
        target.alpha_composite(image, tuple(slot['frameOffset']))
        x, y = i%stride*112, i//stride*116
        preview.paste(target, (x+4, y+14))
        draw.text((x+4,y+2), f'{SIDES[i//stride]} {i}', fill='#fff2ca')
        outputs.append({'index': i, **IO['png_write'](folder / f'{i:02}.png', image, check)})
    contact = IO['png_write'](folder / 'contact.png', preview, check)
    native = f'object/pet/pet2_{action}.img'
    pin = {'nativePath': native, 'sourceSha256': IO['digest'](raw), 'sourcePacked': False, 'sourceLoose': True}
    graphic = IO['write'](folder / Path(native).name, encoded, check)
    return {**pin, **graphic, 'frames': outputs, 'contact': contact}, {**pin, 'metadata': metadata}


def build(check):
    prefix = AUDIT['PREFIX']
    with ZipFile(WORLD['SHARED']['ARCHIVE']) as archive:
        inputs = AUDIT['audited_inputs'](archive)
        levels = AUDIT['levels'](inputs['config/PetCfg.ini'])
        model_routes = {pet_type: route for pet_type, route in levels.items() if route.get(7) == 2}
        if set(model_routes) != {25001, 25002, 25003, 25004}:
            raise ValueError('Configured model-2 type association changed')
        worlds = AUDIT['world_records'](archive, model_routes, {})
        indexed_model = next(row for row in worlds if row['modelId'] == 2)
        if any(tuple(path['sourceSha256ByLane']) != ('loose',) for path in indexed_model['paths']):
            raise ValueError('Model 2 has an unexpected packed lane')
        cels = base_projection()
        bank, contracts, original = [], [], {}
        for action in ('stand', 'walk'):
            native = f'object/pet/pet2_{action}.img'
            raw = archive.read(prefix + native)
            item, contract = record_bank(raw, action, cels, check)
            bank.append(item)
            contracts.append(contract)
            original[native] = raw
    target = HERE / 'overlay'
    contract = IO['json_write'](target / 'source-contract.json', {'schemaVersion': 1, 'items': contracts}, check)
    route = IO['json_write'](target / 'route-evidence.json', {
        'modelTypes': model_routes, 'art': IO['record'](ROOT / SOURCE),
        'provenance': IO['record'](ROOT / (SOURCE + '.provenance.json')),
        'artMethod': 'Reuse exact original model-indexed painting; near-side/rear reproject cheek fur and antique pink light',
        'inputs': AUDIT['PINS']}, check)
    manifest = target / 'manifest.json'
    record = IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': __doc__,
                           'sourceContract': contract, 'routeEvidence': route, 'items': bank}, check)
    WORLD['exercise'](manifest, record, original, bank, check)
    print(f'{len(bank)} companion paths and {sum(len(item["frames"]) for item in bank)} frames verified')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    build(args.check)
