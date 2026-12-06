"""Export and replay the four Spring Festival bubble placement ripple poses."""

import argparse
from io import BytesIO
import json
from pathlib import Path
import runpy

from PIL import Image, ImageChops, ImageDraw, ImageFont


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
HELPER = HERE.parent / 'spring-bubble-break-v1' / 'prepare.py'
WRITER = runpy.run_path(str(HELPER))
MASTER = HERE / 'master-v1.png'
RECEIPT = HERE / 'master-v1.png.generation.json'
BUBBLE = ROOT / 'assets/effects/bubbles/bomb-1/00.png'
RIPPLE = HERE.parent / 'spring-sky-bubble-landing-v1' / '04-ripple.png'
COURT = ROOT / 'assets/ui/spring-festival-v1/arena/master-v1.png'
SIDE = 256
ANCHOR = (128, 128)
GROUND = (128, 200)
CLEAR_BUBBLE_CORE = (80, 76, 176, 161)
RESAMPLE = Image.Resampling.LANCZOS
ALPHA_FLOOR = 12
PHASES = (
    ('01-onset', 'Onset', 50, 148, 0.76),
    ('02-pulse', 'Pulse', 65, 214, 1.00),
    ('03-release', 'Release', 75, 222, 0.85),
    ('04-tail', 'Tail', 105, 228, 0.66),
)


def fingerprint(path):
    return WRITER['identify'](path, path.read_bytes())


def generation():
    metadata = json.loads(RECEIPT.read_text(encoding='utf-8-sig'))
    source = fingerprint(MASTER)
    references = [fingerprint(path) for path in (BUBBLE, RIPPLE)]
    received_paths = [item['file'] if isinstance(item, dict) else item for item in metadata['references']]
    if metadata['sha256'] != source['sha256'] or received_paths != [item['file'] for item in references]:
        raise ValueError('The source or the two supplied references differ from the generation receipt')
    if metadata['route'] == 'openai_images_api' and not (
            metadata['used_openai_api_key'] and metadata['background_requested'] == 'transparent'
            and metadata['model_requested'] == 'gpt-image-2.6-sunburst'
            and metadata['quality_requested'] == 'max'):
        raise ValueError('Unexpected image API generation settings')
    return {**source, 'generationRecord': fingerprint(RECEIPT),
            'prompt': fingerprint(HERE / 'prompt-v1.txt'), 'references': references}


def register(sheet, index, width, opacity):
    cell_w, cell_h = sheet.width // 2, sheet.height // 2
    left, top = index % 2 * cell_w, index // 2 * cell_h
    region = left, top, left + cell_w, top + cell_h
    cell = sheet.crop(region)
    alpha = cell.getchannel('A').point(lambda n: n if n >= ALPHA_FLOOR else 0)
    bounds = alpha.getbbox()
    if not bounds or min(bounds[0], bounds[1], cell.width - bounds[2], cell.height - bounds[3]) < 24:
        raise ValueError(f'Phase {index + 1} has missing art or insufficient transparent source padding')
    cell.putalpha(alpha)
    patch = cell.crop(bounds)
    # Bring the tall ignition loop into the same shallow plane as the other poses.
    height = round(width * min(patch.height / patch.width, 0.40))
    patch = patch.resize((width, height), RESAMPLE)
    patch.putalpha(patch.getchannel('A').point(lambda n: round(n * opacity) if n >= ALPHA_FLOOR else 0))
    offset = GROUND[0] - width // 2, GROUND[1] - height // 2
    if min(*offset, SIDE - offset[0] - width, SIDE - offset[1] - height) < 8:
        raise ValueError(f'Phase {index + 1} approaches the output canvas edge')
    sprite = Image.new('RGBA', (SIDE, SIDE))
    sprite.paste(patch, offset)
    alpha = sprite.getchannel('A')
    if alpha.crop(CLEAR_BUBBLE_CORE).getbbox() or alpha.getextrema()[0] != 0:
        raise ValueError(f'Phase {index + 1} covers the bubble body')
    small = alpha.resize((48, 48), RESAMPLE)
    pixels = sum(small.histogram()[32:])
    if pixels < 14:
        raise ValueError(f'Phase {index + 1} disappears over a 32 px tile')
    return sprite, {'sourceRegionLTRB': region, 'sourceInkBoundsInRegionLTRB': bounds,
                    'scaledArtWH': (width, height),
                    'inkBoundsLTRB': alpha.getbbox(), 'peakAlpha': alpha.getextrema()[1],
                    'smallPreviewInkPixels': pixels}


def floor_patch():
    with Image.open(COURT) as image:
        return image.convert('RGBA').crop((1063, 395, 1283, 615))


def tile_composite(frame, bubble, court, tile):
    side = tile * 3 // 2
    bubble_size = round(tile * 74 / 64)
    base = court.resize((side + 4, side + 4), RESAMPLE)
    result = base.copy()
    bubble_pixels = bubble.resize((bubble_size, bubble_size), RESAMPLE)
    bubble_position = ((base.width - bubble_size) // 2, (base.height - bubble_size) // 2)
    base.alpha_composite(bubble_pixels, bubble_position)
    result.alpha_composite(frame.resize((side, side), RESAMPLE), (2, 2))
    result.alpha_composite(bubble_pixels, bubble_position)
    channels = ImageChops.difference(result.convert('RGB'), base.convert('RGB')).split()
    delta = ImageChops.lighter(ImageChops.lighter(channels[0], channels[1]), channels[2])
    return result, sum(delta.histogram()[10:])


def preview(frames):
    board = Image.new('RGBA', (674, 318), '#29483e')
    labels = ImageDraw.Draw(board)
    font = ImageFont.load_default(size=13)
    labels.text((10, 70), 'Ripple only', font=font, fill='#f7ebce')
    labels.text((10, 166), '64 px tile', font=font, fill='#f7ebce')
    labels.text((10, 263), '32 px tile', font=font, fill='#f7ebce')
    court = floor_patch()
    ink_counts = {'64': [], '32': []}
    with Image.open(BUBBLE) as bubble:
        bubble = bubble.convert('RGBA')
        for index, (phase, frame) in enumerate(zip(PHASES, frames, strict=True)):
            center = 158 + 140 * index
            labels.text((center, 13), phase[1], font=font, fill='#f7ebce', anchor='mt')
            board.alpha_composite(frame.resize((98, 98), RESAMPLE), (center - 49, 25))
            for tile, y in ((64, 179), (32, 273)):
                composed, pixels = tile_composite(frame, bubble, court, tile)
                ink_counts[str(tile)].append(pixels)
                board.alpha_composite(composed, (center - composed.width // 2, y - composed.height // 2))
    if min(ink_counts['32']) < 12:
        raise ValueError(f'The actual bubble masks too much of the effect: {ink_counts}')
    return board.convert('RGB'), ink_counts


def animation(frames, check):
    stream = BytesIO()
    durations = [phase[2] for phase in PHASES]
    frames[0].save(stream, 'PNG', save_all=True, append_images=frames[1:], loop=1,
                   duration=durations, disposal=0, blend=0, optimize=True)
    payload = stream.getvalue()
    with Image.open(BytesIO(payload)) as decoded:
        if decoded.n_frames != len(frames) or decoded.info.get('loop') != 1:
            raise ValueError('Expected one complete APNG playback')
        for index, (frame, duration) in enumerate(zip(frames, durations, strict=True)):
            decoded.seek(index)
            if decoded.info['duration'] != duration or decoded.tobytes() != frame.tobytes():
                raise ValueError(f'APNG pixel or timing mismatch in phase {index + 1}')
    return {**WRITER['write'](HERE / 'placement-preview.apng', payload, check),
            'playCount': 1, 'totalDurationMs': sum(durations)}


def build(check):
    source = generation()
    atlas = Image.new('RGBA', (SIDE * len(PHASES), SIDE))
    frames, entries = [], []
    with Image.open(MASTER) as sheet:
        if sheet.mode != 'RGBA' or sheet.getchannel('A').getextrema()[0] != 0:
            raise ValueError('Expected true alpha in the image API output')
        for index, (name, label, duration, width, opacity) in enumerate(PHASES):
            sprite, metrics = register(sheet, index, width, opacity)
            rect = index * SIDE, 0, SIDE, SIDE
            atlas.paste(sprite, rect[:2])
            frames.append(sprite)
            entries.append({**WRITER['png'](HERE / f'{name}.png', sprite, check), **metrics,
                            'phase': label, 'previewDurationMs': duration, 'atlasRectXYWH': rect})
    if len({entry['sha256'] for entry in entries}) != len(PHASES):
        raise ValueError('Placement ripple must contain four unique phases')
    if not entries[0]['peakAlpha'] < entries[1]['peakAlpha'] or entries[-1]['peakAlpha'] >= 173:
        raise ValueError('Expected a bright primary pulse and a faded tail')
    atlas_path = HERE / 'placement-atlas.png'
    atlas_record = WRITER['png'](atlas_path, atlas, check)
    with Image.open(atlas_path) as decoded:
        for frame, entry in zip(frames, entries, strict=True):
            x, y, w, h = entry['atlasRectXYWH']
            if decoded.crop((x, y, x + w, y + h)).tobytes() != frame.tobytes():
                raise ValueError('Atlas slice differs from the exported phase')
    contact, painted = preview(frames)
    manifest = {
        'schemaVersion': 1, 'effect': 'spring-bubble-placement-pulse', 'event': 'bubble-placed',
        'eventCoordinates': ('x', 'y'), 'drawLayer': 'behind bubble',
        'anchorTopLeftPx': ANCHOR, 'anchorBottomLeftNormalized': (0.5, 0.5),
        'paintedGroundCenterTopLeftPx': GROUND, 'clearBubbleCoreLTRB': CLEAR_BUBBLE_CORE,
        'source': source, 'buildDependencies': [fingerprint(HELPER)],
        'frames': entries, 'atlas': atlas_record,
        'preview': {'animation': animation(frames, check), 'tileSizesPx': (64, 32),
                    'seamInputs': [fingerprint(BUBBLE), fingerprint(COURT)],
                    'visibleBeyondBubblePx': painted,
                    'contact': WRITER['png'](HERE / 'scale-preview.png', contact, check)},
        'userVisualAccepted': False, 'runtimeVerified': False,
    }
    WRITER['write'](HERE / 'manifest.json', (json.dumps(manifest, indent=2) + '\n').encode(), check)
    print('4 unique RGBA phases, clear bubble core, pixel-exact atlas and 295 ms one-shot APNG. '
          f'32 px tile visible over terrain and behind bubble: {painted["32"]}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    build(parser.parse_args().check)
