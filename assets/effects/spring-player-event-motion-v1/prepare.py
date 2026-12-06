"""Export Spring damage, rescue, and respawn cue animations."""

import argparse
from io import BytesIO
import json
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageFont


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
WRITER = HERE.parent / 'spring-bubble-break-v1/prepare.py'
SHARED = runpy.run_path(str(WRITER))
MASTER = HERE / 'master-v1.png'
RECEIPT = HERE / 'master-v1.png.generation.json'
HERO = ROOT / 'assets/characters/classics-independent-battle-v1/sun-wukong/s.png'
PEAKS = HERE.parent / 'spring-festival-player-events-v1'
SIDE = 256
RESAMPLE = Image.Resampling.LANCZOS
EVENTS = (
    ('damage', (55, 80, 95), 43, -37, 0),
    ('rescued', (100, 145, 225), 95, -15, 56),
    ('respawn', (110, 165, 265), 105, 0, 28),
)
PHASES = ('01-enter', '02-peak', '03-release')
CUTS = (
    (((140, 129), 1.0), ((138, 115), 1.0)),
    (((132, 121), 1.28), ((125, 116), 1.30)),
    (((113, 128), 1.0), ((118, 111), 1.0)),
)


def evidence(path):
    return SHARED['identify'](path, path.read_bytes())


def source_record():
    receipt = json.loads(RECEIPT.read_text(encoding='utf-8-sig'))
    record = evidence(MASTER)
    inputs = [evidence(PEAKS / f'{event[0]}.png') for event in EVENTS]
    if record['sha256'] != receipt['sha256'] or receipt['references'] != [item['file'] for item in inputs]:
        raise ValueError('Generation receipt differs from the master or the three intended references')
    return {**record, 'references': inputs, 'receipt': evidence(RECEIPT),
            'prompt': evidence(HERE / 'prompt-v1.txt')}


def crop(sheet, column, row, opacity):
    w, h = sheet.width // 3, sheet.height // 2
    region = (w * column, h * row, w * (column + 1), h * (row + 1))
    cell = sheet.crop(region)
    alpha = cell.getchannel('A').point(lambda value: value if value >= 12 else 0)
    bounds = alpha.getbbox()
    if not bounds or min(bounds[0], bounds[1], w - bounds[2], h - bounds[3]) < 14:
        raise ValueError(f'Painted event pixels spill across the source cell {column}, {row}: {bounds}')
    cell.putalpha(alpha.point(lambda value: round(value * opacity)))
    pivot, scale = CUTS[column][row]
    output_size = round(SIDE * scale)
    patch = cell.resize((output_size, output_size), RESAMPLE)
    result = Image.new('RGBA', (SIDE, SIDE))
    result.paste(patch, tuple(SIDE // 2 - round(value * scale) for value in pivot))
    if result.getchannel('A').histogram()[16:] != patch.getchannel('A').histogram()[16:]:
        raise ValueError('The registration clips meaningful pixels')
    return result, {'sourceRegionLTRB': region, 'sourceInkBoundsInRegion': bounds,
                    'registrationIn256PxCell': {'pivot': pivot, 'scale': scale}}


def verify_frame(frame, size, clear, name):
    if frame.mode != 'RGBA' or frame.size != (SIDE, SIDE):
        raise ValueError(f'Invalid sprite canvas: {name}')
    alpha = frame.getchannel('A')
    bounds = alpha.getbbox()
    if not bounds or min(bounds[0], bounds[1], SIDE - bounds[2], SIDE - bounds[3]) < 6:
        raise ValueError(f'Empty or clipped event frame: {name}')
    if clear:
        center = SIDE // 2
        pixels = alpha.load()
        highest = max(pixels[x, y] for y in range(center - clear, center + clear + 1)
                      for x in range(center - clear, center + clear + 1)
                      if (x - center) ** 2 + (y - center) ** 2 <= clear ** 2)
        if highest >= 16:
            raise ValueError(f'Visible paint in the player opening of {name}: {highest}')
    screen_ink = sum(alpha.resize((size, size), RESAMPLE).histogram()[32:])
    if screen_ink < 20:
        raise ValueError(f'Event effect is too faint at {size} px: {name}')
    return {'inkBoundsLTRB': bounds, 'visiblePixelsAtDisplaySize': screen_ink}


def animation(name, frames, durations, check):
    buffer = BytesIO()
    frames[0].save(buffer, 'PNG', save_all=True, append_images=frames[1:],
                   duration=durations, loop=1, disposal=0, blend=0)
    data = buffer.getvalue()
    with Image.open(BytesIO(data)) as decoded:
        if decoded.n_frames != len(frames) or decoded.info.get('loop') != 1:
            raise ValueError(f'{name} preview must have exactly one full cycle')
        for index, (frame, duration) in enumerate(zip(frames, durations, strict=True)):
            decoded.seek(index)
            if decoded.tobytes() != frame.tobytes() or decoded.info.get('duration') != duration:
                raise ValueError(f'{name} preview frame {index + 1} differs from the source')
    return SHARED['write'](HERE / f'{name}-preview.apng', data, check)


def diagnostic(rows, player):
    board = Image.new('RGBA', (728, 445), '#28453c')
    label = ImageDraw.Draw(board)
    font = ImageFont.load_default(size=13)
    for index, (event, frames) in enumerate(zip(EVENTS, rows, strict=True)):
        name, durations, size, shift, _ = event
        y = 28 + 138 * index
        label.rectangle((372, y - 8, 725, y + 125), fill='#f1e3c6')
        label.text((8, y + 8), name, fill='#fff0d0', font=font)
        label.text((8, y + 26), str(sum(durations)) + ' ms', fill='#fff0d0', font=font)
        for phase, frame in enumerate(frames):
            x = 107 + 106 * phase
            board.alpha_composite(frame.resize((104, 104), RESAMPLE), (x - 52, y + 6))
            x = 431 + 116 * phase
            figure = 64
            mid = y + 70
            board.alpha_composite(player.resize((figure, figure), RESAMPLE), (x - figure // 2, mid - figure // 2))
            board.alpha_composite(frame.resize((size, size), RESAMPLE), (x - size // 2, mid + shift - size // 2))
    return board.convert('RGB')


def build(check):
    inputs = source_record()
    atlas = Image.new('RGBA', (SIDE * 3, SIDE * 3))
    rows, detail = [], []
    with Image.open(MASTER) as sheet:
        if sheet.mode != 'RGBA' or sheet.width * 2 != sheet.height * 3:
            raise ValueError(f'Expected a true-alpha 3-by-2 sheet, got {sheet.size} {sheet.mode}')
        for index, (event, durations, size, shift, clear) in enumerate(EVENTS):
            with Image.open(PEAKS / f'{event}.png') as peak:
                frames = [crop(sheet, index, 0, 1.0),
                          (peak.copy(), {'sourceFrame': evidence(PEAKS / f'{event}.png')}),
                          crop(sheet, index, 1, 0.68)]
            sprites, records = [], []
            for phase, (name, (frame, source), duration) in enumerate(zip(PHASES, frames, durations, strict=True)):
                metrics = verify_frame(frame, size, clear, f'{event}/{name}')
                x, y = phase * SIDE, index * SIDE
                atlas.paste(frame, (x, y))
                sprites.append(frame)
                records.append({**SHARED['png'](HERE / f'{event}-{name}.png', frame, check), **source, **metrics,
                                'atlasRectXYWH': (x, y, SIDE, SIDE), 'durationMs': duration})
            rows.append(sprites)
            detail.append({'event': event, 'durationMs': sum(durations), 'displaySizePx': size,
                           'offsetYPx': shift, 'checkedCenterRadiusPx': clear, 'frames': records,
                           'preview': animation(event, sprites, durations, check)})
    atlas_path = HERE / 'cue-atlas.png'
    atlas_record = SHARED['png'](atlas_path, atlas, check)
    with Image.open(atlas_path) as decoded:
        for event, frames in zip(detail, rows, strict=True):
            for row, frame in zip(event['frames'], frames, strict=True):
                x, y, width, height = row['atlasRectXYWH']
                if decoded.crop((x, y, x + width, y + height)).tobytes() != frame.tobytes():
                    raise ValueError('Atlas does not reproduce the standalone frame')
    with Image.open(HERO) as player:
        scale_preview = SHARED['png'](HERE / 'scale-preview.png', diagnostic(rows, player), check)
    manifest = {'schemaVersion': 1, 'source': inputs, 'anchorTopLeftPx': (128, 128),
                'buildDependencies': [evidence(WRITER), evidence(HERO)],
                'events': detail, 'atlas': atlas_record, 'scalePreview': scale_preview, 'userVisualAccepted': False}
    SHARED['write'](HERE / 'manifest.json', (json.dumps(manifest, indent=2) + '\n').encode(), check)
    print('9 verified true-alpha frames; exact 3×3 atlas and APNG timing at 230/470/540 ms')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    build(parser.parse_args().check)
