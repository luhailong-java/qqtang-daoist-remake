"""Cut and verify the Spring Festival jade ward activation sequence."""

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
HELD = HERE.parent / 'spring-festival-v1/held-shield.png'
STONE = ROOT / 'assets/ui/spring-festival-v4/court-props/ward-stone.png'
HERO = ROOT / 'assets/characters/classics-independent-battle-v1/sun-wukong/s.png'
SIDE, CENTER, OPENING = 256, 128, 72
RESAMPLE = Image.Resampling.LANCZOS
PHASES = (
    ('01-arrive', 'Jade arcs', (0, 0), 208, 70),
    ('02-close', 'Close gaps', (1, 0), 219, 75),
    ('03-latch', 'Latch', (0, 1), 226, 80),
    ('04-held', 'Held', None, 226, 95),
)


def evidence(path):
    return SHARED['identify'](path, path.read_bytes())


def verify_source():
    receipt = json.loads(RECEIPT.read_text(encoding='utf-8-sig'))
    master = evidence(MASTER)
    inputs = [evidence(path) for path in (HELD, STONE)]
    if receipt['sha256'] != master['sha256'] or receipt['references'] != [item['file'] for item in inputs]:
        raise ValueError('The ward source differs from its image generation receipt')
    return {**master, 'receipt': evidence(RECEIPT), 'prompt': evidence(HERE / 'prompt-v1.txt'),
            'references': inputs}


def cut(source, cell, diameter):
    column, row = cell
    width, height = source.width // 2, source.height // 2
    region = (column * width, row * height, (column + 1) * width, (row + 1) * height)
    tile = source.crop(region)
    alpha = tile.getchannel('A').point(lambda value: value if value >= 12 else 0)
    bounds = alpha.getbbox()
    if not bounds or min(bounds[0], bounds[1], width - bounds[2], height - bounds[3]) < 18:
        raise ValueError(f'Ward painting lacks adequate transparent padding: {cell}')
    tile.putalpha(alpha)
    patch = tile.crop(bounds)
    scale = diameter / max(patch.size)
    patch = patch.resize(tuple(round(value * scale) for value in patch.size), RESAMPLE)
    frame = Image.new('RGBA', (SIDE, SIDE))
    frame.paste(patch, ((SIDE - patch.width) // 2, (SIDE - patch.height) // 2))
    return frame, {'sourceRegionLTRB': region, 'sourceBoundsInRegionLTRB': bounds,
                   'targetDiameterPx': diameter}


def clear_opening(frame):
    alpha = frame.getchannel('A')
    pixels = alpha.load()
    cleared = 0
    for y in range(CENTER - OPENING, CENTER + OPENING + 1):
        for x in range(CENTER - OPENING, CENTER + OPENING + 1):
            if (x - CENTER) ** 2 + (y - CENTER) ** 2 <= OPENING ** 2 and pixels[x, y]:
                if pixels[x, y] >= 32:
                    raise ValueError('Painted jade intrudes into the ward opening')
                pixels[x, y] = 0
                cleared += 1
    frame.putalpha(alpha)
    return cleared


def preview(frames, check):
    buffer = BytesIO()
    times = [row[-1] for row in PHASES]
    frames[0].save(buffer, 'PNG', save_all=True, append_images=frames[1:],
                   duration=times, loop=1, disposal=0, blend=0)
    payload = buffer.getvalue()
    with Image.open(BytesIO(payload)) as decoded:
        if decoded.info.get('loop') != 1 or decoded.n_frames != len(frames):
            raise ValueError('The APNG must play the four phases once')
        for index, (duration, frame) in enumerate(zip(times, frames, strict=True)):
            decoded.seek(index)
            if decoded.info.get('duration') != duration or decoded.tobytes() != frame.tobytes():
                raise ValueError(f'APNG timing or pixels differ at phase {index + 1}')
    return {**SHARED['write'](HERE / 'shield-activation-preview.apng', payload, check),
            'durationMs': sum(times)}


def contact(frames, hero):
    board = Image.new('RGBA', (564, 275), '#29483e')
    draw = ImageDraw.Draw(board)
    draw.rectangle((0, 128, 563, 274), fill='#f1e0bc')
    font = ImageFont.load_default(size=12)
    for size, y in ((98, 24), (64, 144), (32, 231)):
        dark = y < 128
        draw.text((9, y + 6), f'{size} px', font=font, fill='#f8edce' if dark else '#29483e')
        for index, (ward, (_, label, _, _, _)) in enumerate(zip(frames, PHASES, strict=True)):
            center = 118 + index * 121
            if dark:
                draw.text((center, 13), label, font=font, fill='#f8edce', anchor='mm')
            else:
                figure = round(size * 0.72)
                board.alpha_composite(hero.resize((figure, figure), RESAMPLE),
                                      (center - figure // 2, y + (size - figure) // 2))
            board.alpha_composite(ward.resize((size, size), RESAMPLE), (center - size // 2, y))
    return board.convert('RGB')


def build(check):
    source = verify_source()
    atlas = Image.new('RGBA', (SIDE * len(PHASES), SIDE))
    frames, details, area = [], [], []
    with Image.open(MASTER) as original, Image.open(HELD) as held:
        if original.mode != 'RGBA' or original.getchannel('A').getextrema()[0] != 0:
            raise ValueError('Generation master lacks true transparency')
        if held.mode != 'RGBA' or held.size != (SIDE, SIDE):
            raise ValueError('Held ward is not a 256 px RGBA sprite')
        for index, (name, _, cell, diameter, duration) in enumerate(PHASES):
            if cell is None:
                frame, extra = held.copy(), {'sourceFrame': evidence(HELD)}
            else:
                frame, extra = cut(original, cell, diameter)
            trimmed = clear_opening(frame)
            if cell is None and trimmed:
                raise ValueError('Held ward must stay pixel-exact')
            alpha = frame.getchannel('A')
            box = alpha.getbbox()
            if not box or min(box[0], box[1], SIDE - box[2], SIDE - box[3]) < 8:
                raise ValueError(f'Ward is cropped or transparent: {name}')
            visible = sum(alpha.resize((32, 32), RESAMPLE).histogram()[40:])
            if visible < 24:
                raise ValueError(f'Ward vanishes at 32 px: {name}')
            area.append(sum(alpha.histogram()[96:]))
            x = index * SIDE
            atlas.paste(frame, (x, 0))
            frames.append(frame)
            details.append({**SHARED['png'](HERE / f'{name}.png', frame, check), **extra,
                            'durationMs': duration, 'atlasRectXYWH': (x, 0, SIDE, SIDE),
                            'visibleBoundsLTRB': box, 'visiblePixelsAt32Px': visible,
                            'openingEdgeNoiseClearedPx': trimmed})
    if not (area[0] < area[1] < area[2]):
        raise ValueError(f'Arcs must grow visibly until the latch: {area}')
    atlas_path = HERE / 'shield-activation-atlas.png'
    atlas_record = SHARED['png'](atlas_path, atlas, check)
    with Image.open(atlas_path) as decoded:
        for row, frame in zip(details, frames, strict=True):
            x, y, width, height = row['atlasRectXYWH']
            if decoded.crop((x, y, x + width, y + height)).tobytes() != frame.tobytes():
                raise ValueError('Atlas cut disagrees with the standalone sprite')
    with Image.open(HERO) as figure:
        scale_record = SHARED['png'](HERE / 'scale-preview.png', contact(frames, figure.convert('RGBA')), check)
    manifest = {'schemaVersion': 1, 'trigger': {'event': 'pickup', 'item': 'shield'},
                'anchorTopLeftPx': (CENTER, CENTER), 'clearOpeningRadiusPx': OPENING,
                'anchorBottomLeftNormalized': (0.5, 0.5),
                'source': source, 'buildDependencies': [evidence(WRITER), evidence(HERO)],
                'frames': details, 'atlas': atlas_record, 'preview': preview(frames, check),
                'scalePreview': scale_record, 'userVisualAccepted': False}
    SHARED['write'](HERE / 'manifest.json', (json.dumps(manifest, indent=2) + '\n').encode(), check)
    print(f'Four ward phases with true alpha, clear r={OPENING}, exact held frame and atlas, 320 ms APNG; '
          f'32 px visible pixels: {[row["visiblePixelsAt32Px"] for row in details]}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    build(parser.parse_args().check)
