"""Export and verify four original push-mode crate travel cues."""

import argparse
import json
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageFont


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
WRITER = HERE.parent / 'spring-bubble-break-v1' / 'prepare.py'
SHARED = runpy.run_path(str(WRITER))
MASTER = HERE / 'master-v1.png'
RECEIPT = HERE / 'master-v1.png.generation.json'
FLOOR = ROOT / 'assets/ui/spring-festival-v1/arena/master-v1.png'
CRATE = ROOT / 'assets/ui/spring-festival-v4/court-props/gift-crate.png'
REFERENCES = (
    CRATE,
    ROOT / 'assets/maps/spring-festival-gift-crate-break-v1/debris.png',
    HERE.parent / 'spring-bubble-kick-trails-v1' / 'kick-e.png',
)
SIDE = 256
CENTER = SIDE // 2
RESAMPLE = Image.Resampling.LANCZOS
DIRECTIONS = (
    ('east', (1, 0)),
    ('north', (0, -1)),
    ('west', (-1, 0)),
    ('south', (0, 1)),
)


def evidence(path):
    return SHARED['identify'](path, path.read_bytes())


def check_source():
    receipt = json.loads(RECEIPT.read_text(encoding='utf-8-sig'))
    source = evidence(MASTER)
    references = [evidence(path) for path in REFERENCES]
    if receipt['sha256'] != source['sha256']:
        raise ValueError('Source image differs from the generation receipt')
    if receipt['references'] != [entry['file'] for entry in references]:
        raise ValueError('Generation receipt does not bind the expected reference art')
    return {**source, 'receipt': evidence(RECEIPT), 'prompt': evidence(HERE / 'prompt-v1.txt'),
            'references': references}


def register(sheet, cell, direction):
    quadrant = sheet.crop(cell)
    alpha = quadrant.getchannel('A').point(lambda value: value if value >= 12 else 0)
    bounds = alpha.getbbox()
    if not bounds:
        raise ValueError(f'Missing visible paint in source cell: {cell}')
    left, top, right, bottom = bounds
    if min(left, top, quadrant.width - right, quadrant.height - bottom) < 12:
        raise ValueError(f'Artwork approaches a sheet seam: {cell}')
    width, height = right - left, bottom - top
    dx, dy = direction
    major, minor = (width, height) if dx else (height, width)
    if major < minor * 1.25:
        raise ValueError(f'Painted orientation does not match movement {direction}: {bounds}')
    quadrant.putalpha(alpha)
    span = 210 if dx else 186
    scale = span / major
    patch = quadrant.crop(bounds).resize((round(width * scale), round(height * scale)), RESAMPLE)
    frame = Image.new('RGBA', (SIDE, SIDE))
    frame.paste(patch, ((SIDE - patch.width) // 2, (SIDE - patch.height) // 2))
    small = frame.resize((32, 32), RESAMPLE).getchannel('A')
    visible = sum(small.histogram()[56:])
    if visible < 36:
        raise ValueError(f'Trail is too faint at 32 pixels: {direction}')
    negative = (0, 0, CENTER, SIDE) if dx else (0, 0, SIDE, CENTER)
    positive = (CENTER, 0, SIDE, SIDE) if dx else (0, CENTER, SIDE, SIDE)
    paint = frame.getchannel('A')
    asymmetry = (dx or dy) * (sum(paint.crop(positive).tobytes()) - sum(paint.crop(negative).tobytes()))
    if asymmetry <= 0:
        raise ValueError(f'Dense and tapered dust ends disagree with movement: {direction}')
    return frame, {'sourceRegionLTRB': cell, 'sourceVisibleLTRBInRegion': bounds,
                   'visiblePixelsAt32Px': visible, 'leadingMinusTrailingAlphaMass': asymmetry}


def context(floor, box, frames):
    label_width = 104
    width = 4 * 204 + label_width
    board = Image.new('RGBA', (width, 428), '#29463d')
    labels = ImageDraw.Draw(board)
    font = ImageFont.load_default(size=14)
    base = floor.convert('RGBA').crop((600, 380, 800, 580))
    for name, y in (('Isolated', 69), ('Push / 32 px', 168), ('Shot / 64 px', 320)):
        labels.text((12, y), name, font=font, fill='#ffedc6', anchor='lm')
    for index, ((name, (dx, dy)), frame) in enumerate(zip(DIRECTIONS, frames, strict=True)):
        x = label_width + index * 204
        labels.text((x + 98, 19), name.capitalize(), font=font, fill='#ffedc6', anchor='mm')
        board.alpha_composite(frame.resize((88, 88), RESAMPLE), (x + 54, 30))
        for tile_size, y, distance in ((32, 120, 1), (64, 224, 2)):
            strip = base.resize((3 * tile_size, 3 * tile_size), RESAMPLE)
            dest_x, dest_y = 1 + dx, 1 + dy
            dust = frame.resize((tile_size, tile_size), RESAMPLE)
            crate = box.resize((tile_size, tile_size), RESAMPLE)
            for step in range(distance, 0, -1):
                origin = ((dest_x - dx * step) * tile_size, (dest_y - dy * step) * tile_size)
                strip.alpha_composite(dust, origin)
            strip.alpha_composite(crate, (dest_x * tile_size, dest_y * tile_size))
            board.alpha_composite(strip, (x + 98 - strip.width // 2, y))
    return board.convert('RGB')


def build(check):
    source = check_source()
    with Image.open(MASTER) as sheet:
        if sheet.mode != 'RGBA' or sheet.getchannel('A').getextrema()[0] != 0:
            raise ValueError('Source master must have true transparency')
        width, height = sheet.width // 2, sheet.height // 2
        cells = [(x, y, x + width, y + height) for y in (0, height) for x in (0, width)]
        frames = [register(sheet, cell, direction)
                  for cell, (_, direction) in zip(cells, DIRECTIONS, strict=True)]
    atlas = Image.new('RGBA', (SIDE * len(frames), SIDE))
    records = []
    for index, ((name, direction), (frame, metrics)) in enumerate(zip(DIRECTIONS, frames, strict=True)):
        x = SIDE * index
        atlas.paste(frame, (x, 0))
        records.append({**SHARED['png'](HERE / f'trail-{name}.png', frame, check), **metrics,
                        'movementDeltaXY': direction, 'atlasRectXYWH': (x, 0, SIDE, SIDE)})
    if len({row['sha256'] for row in records}) != len(frames):
        raise ValueError('Direction frames must remain distinct')
    atlas_path = HERE / 'box-movement-atlas.png'
    strip_record = SHARED['png'](atlas_path, atlas, check)
    with Image.open(atlas_path) as decoded:
        for index, (frame, _) in enumerate(frames):
            x = SIDE * index
            if decoded.crop((x, 0, x + SIDE, SIDE)).tobytes() != frame.tobytes():
                raise ValueError(f'Atlas changed trail {index + 1}')
    with Image.open(FLOOR) as floor, Image.open(CRATE) as crate:
        panel = context(floor, crate.convert('RGBA'), [image for image, _ in frames])
    manifest = {
        'schemaVersion': 1, 'anchorTopLeftPx': (128, 128), 'anchorBottomLeftNormalized': (0.5, 0.5),
        'binding': {'mode': 'push', 'events': ('box-pushed', 'box-shot'), 'coordinateFields': ('from', 'to'),
                    'pathCells': 'From inclusive and to exclusive, only with cardinal nonzero displacement',
                    'layer': 'ground', 'logicalCellSizePx': 64},
        'source': source, 'buildDependency': evidence(WRITER), 'previewInputs': [evidence(FLOOR)],
        'frames': records, 'atlas': strip_record,
        'contextPreview': SHARED['png'](HERE / 'scale-preview.png', panel, check),
        'userVisualAccepted': False,
    }
    SHARED['write'](HERE / 'manifest.json', (json.dumps(manifest, indent=2) + '\n').encode(), check)
    print('4 distinct RGBA trails, exact atlas, and dense ends matching motion; '
          f'32 px coverage {[row["visiblePixelsAt32Px"] for row in records]}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    build(parser.parse_args().check)
