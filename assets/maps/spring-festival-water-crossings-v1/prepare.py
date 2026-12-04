"""Export and replay the Spring Festival lotus water crossing from its original atlas."""

import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
WATER = ROOT / 'assets/maps/water/pieces/5001-water-ground-v2.png'
MASTER = HERE / 'master-v1.png'
SIZE = 256
ANCHOR = (128, 128)
ALPHA_FLOOR = 8
RESAMPLE = Image.Resampling.LANCZOS
STATES = ('stable', 'stepped', 'sinking', 'ripples')
# The top-row marks follow the painted vein centers, then the receding water rings.
REGISTRATION = ((355, 325), (930, 337), (356, 986), (917, 1011))
PREVIEW_DURATIONS = (420, 180, 200, 260)


def identity(path, data=None):
    content = path.read_bytes() if data is None else data
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': sha256(content).hexdigest()}


def output(path, data, check):
    if check:
        if path.read_bytes() != data:
            raise ValueError(f'Replay differs: {path.name}')
    else:
        path.write_bytes(data)
    return identity(path, data)


def store_raster(name, image, check, **options):
    buffer = BytesIO()
    image.save(buffer, 'PNG', optimize=True, **options)
    return {**output(HERE / name, buffer.getvalue(), check), 'size': list(image.size)}


def load_source():
    provenance = json.loads(MASTER.with_suffix('.png.generation.json').read_bytes())
    source = identity(MASTER)
    if provenance['route'] != 'builtin' or provenance['sha256'] != source['sha256']:
        raise ValueError('Original atlas failed recorded identity')
    for entry in [provenance['prompt'], provenance['submission'], provenance['returnedMetadata'],
                  *provenance['references']]:
        if identity(ROOT / entry['file'])['sha256'] != entry['sha256']:
            raise ValueError(f'Source evidence changed: {entry["file"]}')
    with Image.open(MASTER) as opened:
        if opened.mode != 'RGBA' or opened.getchannel('A').getextrema() != (0, 255):
            raise ValueError('Expected a genuine transparent RGBA atlas')
        image = opened.copy()
    return image, {**source, 'size': list(image.size), 'imageInputs': provenance['references']}


def crop_regions(atlas):
    x, y = atlas.width // 2, atlas.height // 2
    quadrants = ((0, 0, x, y), (x, 0, atlas.width, y),
                 (0, y, x, atlas.height), (x, y, atlas.width, atlas.height))
    for rect in quadrants:
        image = atlas.crop(rect)
        alpha = image.getchannel('A').point(lambda value: value if value >= ALPHA_FLOOR else 0)
        box = alpha.getbbox()
        if not box:
            raise ValueError(f'Missing visible content in {rect}')
        l, t, r, b = box
        if min(l, t, image.width - r, image.height - b) < 24:
            raise ValueError(f'Art meets a source cell border in {rect}')
        image.putalpha(alpha)
        yield image.crop(box), (rect[0] + l, rect[1] + t, rect[0] + r, rect[1] + b), rect


def render(region, source_box, source_anchor, scale):
    target_size = tuple(round(d * scale) for d in region.size)
    offset = tuple(destination - round((point - start) * scale)
                   for destination, point, start in zip(ANCHOR, source_anchor, source_box[:2], strict=True))
    if any(start < 12 or start + extent > SIZE - 12
           for start, extent in zip(offset, target_size, strict=True)):
        raise ValueError(f'Placement exceeds one-cell art margin: {target_size} at {offset}')
    canvas = Image.new('RGBA', (SIZE, SIZE))
    canvas.paste(region.resize(target_size, RESAMPLE), offset)
    alpha = canvas.getchannel('A')
    if alpha.getextrema()[0] != 0 or alpha.getextrema()[1] < 200:
        raise ValueError('Unexpected sprite transparency range')
    return canvas, offset, alpha


def background(water, sprite, size):
    tile = water.resize((size, size), RESAMPLE)
    return Image.alpha_composite(tile, sprite.resize((size, size), RESAMPLE)).convert('RGB')


def preview(water, sprites):
    result = Image.new('RGB', (522, 278), '#15393e')
    draw = ImageDraw.Draw(result)
    font = ImageFont.load_default(size=14)
    sizes = ((102, 38), (64, 151), (40, 229))
    for size, row in sizes:
        draw.text((13, row + size // 2), str(size), font=font, anchor='lm', fill='#f8e9c5')
    for index, (name, sprite) in enumerate(zip(STATES, sprites, strict=True)):
        center = 101 + 115 * index
        draw.text((center, 12), name.title(), font=font, anchor='mt', fill='#f8e9c5')
        for size, row in sizes:
            result.paste(background(water, sprite, size), (center - size // 2, row))
    return result


def changed_pixels(left, right):
    difference = ImageChops.difference(left, right)
    red, green, blue = difference.split()
    max_channel = ImageChops.lighter(ImageChops.lighter(red, green), blue)
    return sum(max_channel.histogram()[18:])


def verify_animation(path):
    with Image.open(path) as animation:
        actual_ms = []
        for index in range(animation.n_frames):
            animation.seek(index)
            actual_ms.append(round(animation.info['duration']))
        if actual_ms != list(PREVIEW_DURATIONS):
            raise ValueError(f'Encoded animation timing differs: {actual_ms}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    check = parser.parse_args().check
    master, source = load_source()
    pieces = list(crop_regions(master))
    scale = 211 / max(piece.width for piece, _, _ in pieces)
    sprites, exports = [], []
    sheet = Image.new('RGBA', (SIZE * 2, SIZE * 2))
    for index, (state, (piece, box, rect), source_anchor) in enumerate(
            zip(STATES, pieces, REGISTRATION, strict=True)):
        sprite, offset, alpha = render(piece, box, source_anchor, scale)
        sprites.append(sprite)
        x, y = index % 2 * SIZE, index // 2 * SIZE
        sheet.paste(sprite, (x, y))
        record = store_raster(f'lotus-crossing-{state}.png', sprite, check)
        exports.append({'state': state, **record, 'source': source['file'], 'sourceCellLTRB': rect,
                        'sourceAlpha8BoundsLTRB': box, 'sourceAnchorPx': source_anchor,
                        'uniformScale': scale, 'canvasOffsetXY': offset,
                        'atlasRectXYWH': (x, y, SIZE, SIZE), 'alphaRange': alpha.getextrema(),
                        'bodyAlpha128Pixels': sum(alpha.histogram()[128:])})
    for record, sprite in zip(exports, sprites, strict=True):
        x, y, width, height = record['atlasRectXYWH']
        if sheet.crop((x, y, x + width, y + height)).tobytes() != sprite.tobytes():
            raise ValueError(f'Atlas round-trip differs for {record["state"]}')
    stable, stepped, sinking, ripples = [record['bodyAlpha128Pixels'] for record in exports]
    if not (stepped >= stable * .95 and sinking < stable * .65 and ripples < sinking * .25):
        raise ValueError('Phase opacity masks do not communicate a retreating lotus leaf')
    with Image.open(WATER) as opened:
        water = opened.convert('RGBA')
    thumbnail = [background(water, sprite, 40) for sprite in sprites]
    difference = [changed_pixels(a, b) for a, b in zip(thumbnail, thumbnail[1:])]
    if min(difference) < 15:
        raise ValueError(f'Ground thumbnails do not distinguish the phases: {difference}')
    water_preview = [background(water, sprite, 112) for sprite in sprites]
    playback = store_raster('water-crossing-preview.apng', water_preview[0], check, save_all=True,
                            append_images=water_preview[1:], duration=PREVIEW_DURATIONS, loop=1)
    verify_animation(HERE / 'water-crossing-preview.apng')
    contact = store_raster('water-crossings-preview.png', preview(water, sprites), check)
    atlas = store_raster('lotus-crossing-atlas.png', sheet, check)
    manifest = {'schemaVersion': 1, 'artId': 'spring-lotus-crossing', 'sourceImage': source,
                'exports': exports, 'atlas': atlas,
                'anchor': {'tileFootprintCells': [1, 1], 'waterPlanePxTopLeft': ANCHOR,
                           'normalizedTopLeft': [.5, .5], 'normalizedBottomLeft': [.5, .5]},
                'preview': {'contact': contact, 'playback': playback, 'groundImage': identity(WATER),
                            'frameDurationsMsForPreviewOnly': PREVIEW_DURATIONS,
                            'differencePixelsAt40pxByAdjacentPair': difference},
                'visualApprovedByUser': False}
    output(HERE / 'manifest.json', (json.dumps(manifest, indent=2) + '\n').encode(), check)
    print(f'Four single-cell RGBA phases, identical atlas replay, 40px phase differences {difference}, and exact APNG timing')


if __name__ == '__main__':
    main()
