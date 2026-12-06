"""Export the four original Spring bun-objective event cues."""

import argparse
from itertools import combinations
import json
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageFont, ImageOps


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
WRITER = HERE.parent / 'spring-bubble-break-v1' / 'prepare.py'
SHARED = runpy.run_path(str(WRITER))
MASTER = HERE / 'master-v1.png'
RECEIPT = HERE / 'master-v1.png.generation.json'
FLOOR = ROOT / 'assets/ui/spring-festival-v1/arena/master-v1.png'
BUN = ROOT / 'assets/runtime/battle-props-20261112/bun.png'
REFERENCES = (
    BUN,
    HERE.parent / 'spring-festival-player-events-v1' / 'rescued.png',
    ROOT / 'assets/ui/spring-festival-v1/ornaments/lantern.png',
)
SIDE = 256
CENTER = SIDE // 2
ALPHA_FLOOR = 12
CLEAR = 28
OUTPUT_PADDING = 7
RESAMPLE = Image.Resampling.LANCZOS
STATES = (
    ('bun-taken', 'Take', 'player', ('playerId', 'team')),
    ('bun-dropped', 'Drop', 'event-cell', ('playerId', 'team', 'x', 'y')),
    ('bun-returned', 'Recover', 'player', ('playerId', 'team')),
    ('bun-delivered', 'Deliver', 'scoring-team-base', ('playerId', 'team', 'score')),
)


def evidence(path):
    return SHARED['identify'](path, path.read_bytes())


def check_source():
    receipt = json.loads(RECEIPT.read_text(encoding='utf-8-sig'))
    source = evidence(MASTER)
    references = [evidence(path) for path in REFERENCES]
    if receipt['sha256'] != source['sha256']:
        raise ValueError('Source art differs from the recorded generation')
    if receipt['references'] != [entry['file'] for entry in references]:
        raise ValueError('Generation receipt does not bind all expected image inputs')
    return {**source, 'receipt': evidence(RECEIPT), 'prompt': evidence(HERE / 'prompt-v1.txt'),
            'references': references}


def register(sheet, cell):
    quadrant = sheet.crop(cell)
    alpha = quadrant.getchannel('A').point(lambda value: value if value >= ALPHA_FLOOR else 0)
    bounds = alpha.getbbox()
    if not bounds:
        raise ValueError(f'No visible art in source cell {cell}')
    left, top, right, bottom = bounds
    if min(left, top, quadrant.width - right, quadrant.height - bottom) < 3:
        raise ValueError(f'Artwork is clipped by a source cell edge: {cell}')
    quadrant.putalpha(alpha)
    size = SIDE - 2 * OUTPUT_PADDING
    image = Image.new('RGBA', (SIDE, SIDE))
    image.paste(quadrant.resize((size, size), RESAMPLE), (OUTPUT_PADDING, OUTPUT_PADDING))
    alpha = image.getchannel('A').point(lambda value: value if value >= 4 else 0)
    image.putalpha(alpha)
    left, top, right, bottom = alpha.getbbox()
    if min(left, top, SIDE - right, SIDE - bottom) < OUTPUT_PADDING:
        raise ValueError(f'Cue export lacks a transparent outer margin: {cell}')
    center = alpha.crop((CENTER - CLEAR, CENTER - CLEAR, CENTER + CLEAR, CENTER + CLEAR))
    if center.getbbox():
        raise ValueError(f'Cropped art covers the cue center: {cell}')
    small = alpha.resize((32, 32), RESAMPLE).point(lambda value: 255 if value >= 56 else 0)
    visible = small.histogram()[-1]
    if visible < 42:
        raise ValueError(f'Artwork disappears at 32 pixels: {cell}')
    return image, small, {'sourceRegionLTRB': cell, 'sourceVisibleLTRBInRegion': bounds,
                          'renderedVisibleLTRB': alpha.getbbox(), 'visiblePixelsAt32Px': visible}


def preview(floor, bun, frames):
    board = Image.new('RGBA', (736, 390), '#28463d')
    label = ImageDraw.Draw(board)
    font = ImageFont.load_default(size=13)
    crop = floor.convert('RGBA').crop((580, 390, 820, 630))
    stone = crop.resize((142, 230), RESAMPLE)
    for text, y in (('Art 112 px', 85), ('Court 64 px', 174), ('Court 32 px', 231),
                    ('Mono 32 px', 279), ('Drop context', 343)):
        label.text((12, y), text, anchor='lm', font=font, fill='#fff0cf')
    for index, (state, frame) in enumerate(zip(STATES, frames, strict=True)):
        x = 185 + index * 151
        label.text((x, 18), state[1], anchor='mm', font=font, fill='#fff0cf')
        board.alpha_composite(frame.resize((112, 112), RESAMPLE), (x - 56, 28))
        board.alpha_composite(stone, (x - 71, 147))
        board.alpha_composite(frame.resize((64, 64), RESAMPLE), (x - 32, 151))
        small = frame.resize((32, 32), RESAMPLE)
        board.alpha_composite(small, (x - 16, 215))
        gray = ImageOps.grayscale(small).convert('RGBA')
        gray.putalpha(small.getchannel('A'))
        board.alpha_composite(gray, (x - 16, 263))
        if state[0] == 'bun-dropped':
            board.alpha_composite(bun.resize((64, 64), RESAMPLE), (x - 32, 313))
            board.alpha_composite(frame.resize((52, 52), RESAMPLE), (x - 26, 290))
    return board.convert('RGB')


def build(check):
    source = check_source()
    with Image.open(MASTER) as sheet:
        if sheet.mode != 'RGBA' or sheet.getchannel('A').getextrema()[0] != 0:
            raise ValueError('Master is not true-alpha RGBA')
        width, height = sheet.width // 2, sheet.height // 2
        cells = [(x, y, x + width, y + height) for y in (0, height) for x in (0, width)]
        records = [register(sheet, cell) for cell in cells]
    masks = [mask.tobytes() for _, mask, _ in records]
    differences = [sum(a != b for a, b in zip(first, second, strict=True))
                   for first, second in combinations(masks, 2)]
    if min(differences) < 18:
        raise ValueError('At least two cues have silhouettes too similar at 32 pixels')
    atlas = Image.new('RGBA', (SIDE * len(STATES), SIDE))
    entries = []
    frames = []
    for index, ((event, _, anchor, keys), (frame, _, fields)) in enumerate(zip(STATES, records, strict=True)):
        x = index * SIDE
        atlas.paste(frame, (x, 0))
        frames.append(frame)
        entries.append({**SHARED['png'](HERE / f'{event}.png', frame, check), **fields,
                        'event': event, 'anchor': anchor, 'eventFields': keys,
                        'atlasRectXYWH': (x, 0, SIDE, SIDE)})
    atlas_path = HERE / 'bun-cues-atlas.png'
    atlas_record = SHARED['png'](atlas_path, atlas, check)
    with Image.open(atlas_path) as decoded:
        for index, frame in enumerate(frames):
            if decoded.crop((index * SIDE, 0, (index + 1) * SIDE, SIDE)).tobytes() != frame.tobytes():
                raise ValueError(f'Atlas changed frame {index + 1}')
    with Image.open(FLOOR) as floor, Image.open(BUN) as bun:
        panel = preview(floor, bun.convert('RGBA'), frames)
    manifest = {
        'schemaVersion': 1, 'mode': 'bun', 'anchorTopLeftPx': (128, 128),
        'anchorBottomLeftNormalized': (0.5, 0.5), 'clearCenterHalfExtentPx': CLEAR,
        'source': source, 'buildDependency': evidence(WRITER), 'previewInputs': [evidence(FLOOR)],
        'frames': entries, 'atlas': atlas_record,
        'scalePreview': SHARED['png'](HERE / 'scale-preview.png', panel, check),
        'minSilhouettePixelDifferenceAt32Px': min(differences), 'userVisualAccepted': False,
    }
    SHARED['write'](HERE / 'manifest.json', (json.dumps(manifest, indent=2) + '\n').encode(), check)
    print(f'4 RGBA objective cues, clear central 56 px square, exact atlas; '
          f'32 px coverage {[entry["visiblePixelsAt32Px"] for entry in entries]}, '
          f'minimum silhouette difference {min(differences)} pixels')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    build(parser.parse_args().check)
