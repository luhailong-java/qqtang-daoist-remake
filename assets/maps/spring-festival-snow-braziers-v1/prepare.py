"""Export and replay the original Spring Festival snow brazier states."""

import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
MASTER = HERE / 'master-v1.png'
SNOW = ROOT / 'assets/maps/snow/pieces/2013-snow-v1.png'
SIZE = 256
ANCHOR = (128, 220)
ALPHA_FLOOR = 8
RESAMPLE = Image.Resampling.LANCZOS
STATES = ('lit', 'damaged', 'broken', 'remnant')
PREVIEW_SIZES = (100, 64, 40)


def identity(path, data):
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': sha256(data).hexdigest()}


def persist(path, data, check):
    if check:
        if path.read_bytes() != data:
            raise ValueError(f'Replay differs: {path.name}')
    else:
        path.write_bytes(data)
    return identity(path, data)


def png(name, image, check):
    stream = BytesIO()
    image.save(stream, 'PNG', optimize=True)
    return {**persist(HERE / name, stream.getvalue(), check), 'sizePx': list(image.size)}


def load_source():
    source = identity(MASTER, MASTER.read_bytes())
    evidence = json.loads(MASTER.with_suffix('.png.generation.json').read_bytes())
    if evidence['route'] != 'builtin' or source['sha256'] != evidence['sha256']:
        raise ValueError('The original atlas differs from the generation record')
    for entry in [evidence['prompt'], evidence['submission'], evidence['returnedMetadata'],
                  *evidence['references']]:
        raw = (ROOT / entry['file']).read_bytes()
        if sha256(raw).hexdigest() != entry['sha256']:
            raise ValueError(f'Changed source dependency: {entry["file"]}')
    with Image.open(MASTER) as opened:
        if opened.mode != 'RGBA' or opened.getchannel('A').getextrema() != (0, 255):
            raise ValueError('Expected genuine transparent RGBA in the original atlas')
        return opened.copy(), {**source, 'sizePx': list(opened.size), 'imageInputs': evidence['references']}


def crop_regions(master):
    x, y = master.width // 2, master.height // 2
    cells = ((0, 0, x, y), (x, 0, master.width, y),
             (0, y, x, master.height), (x, y, master.width, master.height))
    for cell in cells:
        region = master.crop(cell)
        original_alpha = region.getchannel('A')
        discarded = sum(original_alpha.histogram()[1:ALPHA_FLOOR])
        alpha = original_alpha.point(lambda value: value if value >= ALPHA_FLOOR else 0)
        bounds = alpha.getbbox()
        if not bounds:
            raise ValueError(f'Missing sprite in source cell {cell}')
        left, top, right, bottom = bounds
        if min(left, top, region.width - right, region.height - bottom) < 24:
            raise ValueError(f'Material alpha touches its source cell boundary: {cell}')
        region.putalpha(alpha)
        yield region.crop(bounds), {
            'sourceCellLTRB': list(cell),
            'sourceBoundsLTRB': [left + cell[0], top + cell[1], right + cell[0], bottom + cell[1]],
            'discardedAlpha1To7Pixels': discarded,
        }


def align(region, scale):
    width, height = (round(dimension * scale) for dimension in region.size)
    if width >= SIZE or height >= ANCHOR[1]:
        raise ValueError(f'Sprite would be clipped at the shared anchor: {width}×{height}')
    offset = (ANCHOR[0] - width // 2, ANCHOR[1] - height)
    frame = Image.new('RGBA', (SIZE, SIZE))
    frame.paste(region.resize((width, height), RESAMPLE), offset)
    alpha = frame.getchannel('A')
    if alpha.getextrema() != (0, 255):
        raise ValueError('The sprite lost opaque content or transparency')
    box = alpha.point(lambda value: 255 if value >= ALPHA_FLOOR else 0).getbbox()
    if abs(box[3] - ANCHOR[1]) > 1 or abs(box[0] + box[2] - 2 * ANCHOR[0]) > 2:
        raise ValueError(f'The export misses the common footprint anchor: {box}')
    return frame, list(box), list(offset)


def composite_size(sprite, ground, size):
    canvas = ground.resize((size, size), RESAMPLE)
    canvas.alpha_composite(sprite.resize((size, size), RESAMPLE))
    return canvas.convert('RGB')


def changed_pixels(first, second):
    difference = ImageChops.difference(first, second)
    red, green, blue = difference.split()
    strongest = ImageChops.lighter(ImageChops.lighter(red, green), blue)
    return sum(strongest.histogram()[25:])


def paint_preview(sprites):
    board = Image.new('RGB', (498, 267), '#1d3940')
    draw = ImageDraw.Draw(board)
    font = ImageFont.load_default(size=14)
    titles = ('Lit', 'Damaged', 'Broken', 'Remnant')
    with Image.open(SNOW) as source:
        snow_ground = Image.new('RGBA', source.size, '#d9ecec')
        snow_ground.alpha_composite(source.convert('RGBA'))
    plain = Image.new('RGBA', (100, 100), '#ecdfc6')
    rows = tuple(zip(PREVIEW_SIZES, (34, 144, 219), strict=True))
    for size, y in rows:
        draw.text((8, y + size // 2), str(size), anchor='lm', fill='#f7eccc', font=font)
    for index, (title, sprite) in enumerate(zip(titles, sprites, strict=True)):
        x = 48 + 111 * index
        draw.text((x + 50, 13), title, anchor='mt', fill='#f7eccc', font=font)
        for size, y in rows:
            ground = plain if size == 100 else snow_ground
            board.paste(composite_size(sprite, ground, size), (x + (100 - size) // 2, y))
    differences = {}
    for size in PREVIEW_SIZES[1:]:
        samples = [composite_size(sprite, snow_ground, size) for sprite in sprites]
        counts = [changed_pixels(a, b) for a, b in zip(samples[:-1], samples[1:], strict=True)]
        if min(counts) < 35:
            raise ValueError(f'Adjacent states are too similar at {size} px: {counts}')
        differences[str(size)] = counts
    return board, differences


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    check = parser.parse_args().check
    master, source = load_source()
    regions = list(crop_regions(master))
    scale = 180 / max(region.width for region, _ in regions)
    figures, exports = [], []
    atlas = Image.new('RGBA', (2 * SIZE, 2 * SIZE))
    for index, (state, (region, crop)) in enumerate(zip(STATES, regions, strict=True)):
        figure, bounds, offset = align(region, scale)
        x, y = index % 2 * SIZE, index // 2 * SIZE
        atlas.paste(figure, (x, y))
        figures.append(figure)
        exports.append({'state': state, **png(f'snow-brazier-{state}.png', figure, check), **crop,
                        'atlasRectXYWH': [x, y, SIZE, SIZE], 'alpha8BoundsLTRB': bounds,
                        'placementXY': offset, 'groundAnchorPxTopLeft': list(ANCHOR)})
        if atlas.crop((x, y, x + SIZE, y + SIZE)).tobytes() != figure.tobytes():
            raise ValueError(f'The packed atlas changed sprite pixels: {state}')
    heights = [record['alpha8BoundsLTRB'][3] - record['alpha8BoundsLTRB'][1] for record in exports]
    lit, damaged, broken, remnant = heights
    if damaged >= lit * .83 or broken >= lit * .86 or remnant >= lit * .22:
        raise ValueError(f'The silhouettes do not show the designed damage states: {heights}')
    intact_feet, damaged_feet = [frame.getchannel('A').crop((0, 208, 256, 220)) for frame in figures[:2]]
    feet_difference = ImageChops.difference(intact_feet, damaged_feet).histogram()
    if sum(feet_difference[49:]) > 95:
        raise ValueError('The feet drift between the two upright states')
    board, differences = paint_preview(figures)
    preview = png('snow-braziers-preview.png', board, check)
    manifest = {
        'schemaVersion': 1,
        'artId': 'spring-snow-brazier',
        'source': source,
        'exportScale': scale,
        'atlas': png('snow-brazier-atlas.png', atlas, check),
        'states': exports,
        'preview': {**preview, 'groundImage': identity(SNOW, SNOW.read_bytes()),
                    'tileSizesPx': list(PREVIEW_SIZES), 'adjacentChangedPixelsAtRgbDelta25': differences},
        'layout': {'footprintCells': [1, 1], 'groundAnchorPxTopLeft': list(ANCHOR),
                   'pivotNormalizedBottomLeft': [0.5, 36 / SIZE], 'sourceMapTilePreviewPx': 40,
                   'collisionAndTimingDefinedByHost': True},
        'visualApprovedByUser': False,
    }
    persist(HERE / 'manifest.json', (json.dumps(manifest, indent=2) + '\n').encode(), check)
    print(f'4 snow brazier RGBA states, heights {heights}, one-cell anchor {ANCHOR}, '
          f'40/64 px review {differences}, exact atlas replay.')


if __name__ == '__main__':
    main()
