"""Export and independently replay the original Spring fire-row phases."""

import argparse
from io import BytesIO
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
REFERENCES = (
    HERE.parent / 'spring-cloudfire-burst-v1' / '03-disperse.png',
    ROOT / 'assets/ui/spring-festival-v1/ornaments/lantern.png',
)
SIDE = 256
GROUND = 168
WIDTH = 232
ALPHA_FLOOR = 12
RESAMPLE = Image.Resampling.LANCZOS
PHASES = (
    ('01-lit', 'Lit', 110),
    ('02-rise', 'Rise', 155),
    ('03-active', 'Active', 365),
    ('04-cooling', 'Cooling', 220),
)


def evidence(path):
    return SHARED['identify'](path, path.read_bytes())


def source_metadata():
    receipt = json.loads(RECEIPT.read_text(encoding='utf-8-sig'))
    source = evidence(MASTER)
    references = [evidence(path) for path in REFERENCES]
    if receipt['sha256'] != source['sha256']:
        raise ValueError('The original master differs from the recorded API response')
    if receipt['references'] != [entry['file'] for entry in references]:
        raise ValueError('Generation receipt does not bind the two actual image inputs')
    return {**source, 'receipt': evidence(RECEIPT), 'prompt': evidence(HERE / 'prompt-v1.txt'),
            'references': references}


def extract(source, cell):
    quadrant = source.crop(cell)
    alpha = quadrant.getchannel('A').point(lambda value: value if value >= ALPHA_FLOOR else 0)
    bounds = alpha.getbbox()
    if not bounds:
        raise ValueError('A source quadrant is empty')
    left, top, right, bottom = bounds
    if min(left, top, quadrant.width - right, quadrant.height - bottom) < 10:
        raise ValueError(f'Painted content reaches a quadrant edge: {cell}')
    width, height = right - left, bottom - top
    if width < 1.75 * height:
        raise ValueError(f'Fire row source phase is not a low horizontal strip: {cell}')
    quadrant.putalpha(alpha)
    patch = quadrant.crop(bounds).resize((WIDTH, round(height * WIDTH / width)), RESAMPLE)
    image = Image.new('RGBA', (SIDE, SIDE))
    image.paste(patch, ((SIDE - WIDTH) // 2, GROUND - patch.height))
    rendered_alpha = image.getchannel('A')
    pixels = sum(rendered_alpha.resize((32, 32), RESAMPLE).histogram()[60:])
    if pixels < 45:
        raise ValueError(f'Fire row is not readable at 32 pixels: {cell}')
    return image, {'sourceRegionLTRB': cell, 'sourceVisibleLTRBInRegion': bounds,
                   'renderedVisibleLTRB': rendered_alpha.getbbox(), 'alpha60PixelsAt32': pixels}


def preview(floor, frames):
    # The independent map uses a 17x13 source view and 64 logical pixels per cell.
    projected = floor.convert('RGBA').resize((17 * 64, 13 * 64), RESAMPLE)
    crop = projected.crop((5 * 64, 5 * 64, 12 * 64, 6 * 64))
    scales = (32, 64, 84)
    gap = 16
    label_width = 86
    row_height = 96
    board = Image.new('RGBA', (label_width + sum(7 * scale + gap for scale in scales),
                               30 + len(frames) * row_height), '#29443b')
    labels = ImageDraw.Draw(board)
    font = ImageFont.load_default(size=13)
    x = label_width
    for scale in scales:
        labels.text((x, 12), f'{scale} px / cell', anchor='lm', font=font, fill='#fff0cd')
        backdrop = crop.resize((7 * scale, scale), RESAMPLE)
        for row, (phase, frame) in enumerate(zip(PHASES, frames, strict=True)):
            y = 30 + row * row_height
            if scale == scales[0]:
                labels.text((13, y + 43), phase[1], anchor='lm', font=font, fill='#fff0cd')
            layer = backdrop.copy()
            sprite = frame.resize((scale, scale), RESAMPLE)
            for column in (1, 2, 3, 5):
                layer.alpha_composite(sprite, (column * scale, 0))
            for column in (0, 4, 6):
                cell = (column * scale, 0, (column + 1) * scale, scale)
                if layer.crop(cell).tobytes() != backdrop.crop(cell).tobytes():
                    raise ValueError('Fire paint leaked into a safe cell')
            board.alpha_composite(layer, (x, y + (84 - scale) // 2))
        x += 7 * scale + gap
    return board.convert('RGB')


def animation(frames, check):
    durations = [phase[2] for phase in PHASES]
    if sum(durations) != 850:
        raise ValueError('Art preview must occupy exactly the existing fire-row lifetime')
    data = BytesIO()
    frames[0].save(data, 'PNG', save_all=True, append_images=frames[1:], duration=durations,
                   loop=1, disposal=0, blend=0)
    payload = data.getvalue()
    with Image.open(BytesIO(payload)) as decoded:
        if decoded.n_frames != len(frames) or decoded.info['loop'] != 1:
            raise ValueError('APNG must replay four frames once')
        for index, (frame, duration) in enumerate(zip(frames, durations, strict=True)):
            decoded.seek(index)
            if decoded.info['duration'] != duration or decoded.tobytes() != frame.tobytes():
                raise ValueError(f'APNG changed pixels or duration at frame {index + 1}')
    return {**SHARED['write'](HERE / 'fire-row-preview.apng', payload, check),
            'durationMs': sum(durations)}


def build(check):
    source = source_metadata()
    with Image.open(MASTER) as sheet:
        if sheet.mode != 'RGBA' or sheet.getchannel('A').getextrema()[0] != 0:
            raise ValueError('Master must be a genuinely transparent RGBA image')
        width, height = sheet.width // 2, sheet.height // 2
        boxes = [(x, y, x + width, y + height) for y in (0, height) for x in (0, width)]
        extracted = [extract(sheet, cell) for cell in boxes]
    frames = [image for image, _ in extracted]
    atlas = Image.new('RGBA', (SIDE * len(frames), SIDE))
    entries = []
    for index, ((name, _, duration), (frame, metrics)) in enumerate(zip(PHASES, extracted, strict=True)):
        left = index * SIDE
        atlas.paste(frame, (left, 0))
        if atlas.crop((left, 0, left + SIDE, SIDE)).tobytes() != frame.tobytes():
            raise ValueError(f'Atlas slice differs from source sprite: {name}')
        entries.append({**SHARED['png'](HERE / f'{name}.png', frame, check), **metrics,
                        'durationMs': duration, 'atlasRectXYWH': (left, 0, SIDE, SIDE)})
    if len({entry['sha256'] for entry in entries}) != len(frames):
        raise ValueError('Each fire row phase must use distinct painted pixels')
    with Image.open(FLOOR) as floor:
        panel = preview(floor, frames)
    document = {
        'schemaVersion': 1, 'anchorTopLeftPx': (128, 128), 'visualGroundYPx': GROUND,
        'anchorBottomLeftNormalized': (0.5, 0.5),
        'binding': {'mode': 'push', 'event': 'fire-row', 'blastType': 'fire', 'hazardLifetimeMs': 850,
                    'logicalCellSizePx': 64},
        'source': source, 'buildDependency': evidence(WRITER),
        'previewInputs': [evidence(FLOOR)], 'frames': entries,
        'atlas': SHARED['png'](HERE / 'fire-row-atlas.png', atlas, check),
        'preview': animation(frames, check),
        'rowContext': SHARED['png'](HERE / 'row-context.png', panel, check),
        'userVisualAccepted': False,
    }
    SHARED['write'](HERE / 'manifest.json', (json.dumps(document, indent=2) + '\n').encode(), check)
    counts = [entry['alpha60PixelsAt32'] for entry in entries]
    print(f'4 distinct RGBA phases, 850 ms APNG, atlas pixel match, 32 px coverage {counts}; safe cells unchanged')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    build(parser.parse_args().check)
