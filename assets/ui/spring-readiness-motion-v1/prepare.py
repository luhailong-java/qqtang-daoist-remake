"""Export Spring room readiness acknowledgements and replay their RGBA frames."""

import argparse
from io import BytesIO
import json
from pathlib import Path
import runpy

from PIL import Image, ImageChops, ImageDraw, ImageFont


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
WRITER = ROOT / 'assets/effects/spring-bubble-break-v1/prepare.py'
SHARED = runpy.run_path(str(WRITER))
SOURCE = HERE / 'master-v1.png'
RECEIPT = HERE / 'master-v1.png.generation.json'
BADGES = HERE.parent / 'spring-player-readiness-v1'
REFERENCES = [BADGES / 'ready.png', BADGES / 'not-ready.png',
              ROOT / 'references/image/current-20261127/team-ui-v2.png']
SIZE = 160
BADGE = 128
RESAMPLE = Image.Resampling.LANCZOS
PHASES = (
    ('ready-ack', 'ready', (0, 0), 1.0),
    ('ready-settle', 'ready', (1, 0), 0.76),
    ('cancel-ack', 'not-ready', (0, 1), 1.0),
    ('cancel-settle', 'not-ready', (1, 1), 0.76),
)
CLIPS = {
    'ready': (('not-ready-still', 85), ('ready-ack', 95), ('ready-settle', 85), ('ready-still', 120)),
    'cancel': (('ready-still', 85), ('cancel-ack', 90), ('cancel-settle', 75), ('not-ready-still', 120)),
}


def evidence(path):
    return SHARED['identify'](path, path.read_bytes())


def badge(state):
    with Image.open(BADGES / f'{state}.png') as image:
        if image.mode != 'RGBA' or image.size != (BADGE, BADGE):
            raise ValueError(f'Unexpected readiness badge: {state}')
        canvas = Image.new('RGBA', (SIZE, SIZE))
        margin = (SIZE - BADGE) // 2
        canvas.paste(image, (margin, margin))
        return canvas


def composed(frame, size, color):
    result = Image.new('RGBA', (size, size), color)
    result.alpha_composite(frame.resize((size, size), RESAMPLE))
    return result.convert('RGB')


def changed_pixels(first, second, size):
    difference = ImageChops.difference(composed(first, size, '#204d3e'),
                                      composed(second, size, '#204d3e'))
    pixels = difference.tobytes()
    return sum(max(pixels[index:index + 3]) >= 18 for index in range(0, len(pixels), 3))


def export_phase(source, column, row, strength, existing):
    tile_width, tile_height = source.width // 2, source.height // 2
    box = (column * tile_width, row * tile_height, (column + 1) * tile_width, (row + 1) * tile_height)
    cell = source.crop(box)
    alpha = cell.getchannel('A').point(lambda value: round(value * strength) if value >= 18 else 0)
    bounds = alpha.getbbox()
    if not bounds or min(bounds[0], bounds[1], cell.width - bounds[2], cell.height - bounds[3]) < 10:
        raise ValueError(f'No isolated flourish in quadrant {(column, row)}')
    cell.putalpha(alpha)
    overlay = cell.resize((SIZE, SIZE), RESAMPLE)
    center = (43, 43, 117, 117)
    overlay.paste((0, 0, 0, 0), center)
    frame = Image.alpha_composite(overlay, existing)
    at_room_size = changed_pixels(frame, existing, 24)
    if at_room_size < 4:
        raise ValueError(f'Flourish disappears at the existing 19 px badge size: {(column, row)}')
    if frame.crop(center).tobytes() != existing.crop(center).tobytes():
        raise ValueError('An accent overlays the state glyph')
    return frame, {'sourceRegionLTRB': box, 'nativeInkBoundsInRegionLTRB': bounds,
                   'changedPixelsAt19PxBadge': at_room_size}


def record_animation(name, sequence, frames, check):
    images, durations = zip(*[(frames[frame], duration) for frame, duration in sequence], strict=True)
    buffer = BytesIO()
    images[0].save(buffer, 'PNG', save_all=True, append_images=images[1:], loop=1,
                   duration=durations, blend=0, disposal=0)
    data = buffer.getvalue()
    with Image.open(BytesIO(data)) as animation:
        if animation.n_frames != len(images) or animation.info['loop'] != 1:
            raise ValueError(f'Invalid one-shot: {name}')
        for index, (frame, duration) in enumerate(zip(images, durations, strict=True)):
            animation.seek(index)
            if animation.tobytes() != frame.tobytes() or animation.info['duration'] != duration:
                raise ValueError(f'Preview pixels or timing changed: {name} frame {index}')
    return {**SHARED['write'](HERE / f'{name}-preview.apng', data, check),
            'durationMs': sum(durations), 'frames': sequence, 'reducedMotionFrame': sequence[-1][0]}


def contact_sheet(frames):
    board = Image.new('RGB', (390, 214), '#f8f0d9')
    draw = ImageDraw.Draw(board)
    font = ImageFont.load_default(size=12)
    for row, (name, sequence) in enumerate(CLIPS.items()):
        y = row * 107
        draw.text((12, y + 6), f'{name.capitalize()}  /  38 px and room 19 px badge', font=font, fill='#23483b')
        draw.rectangle((8, y + 23, 381, y + 72), fill='#204d3e')
        for column, (key, _) in enumerate(sequence):
            center = 54 + column * 94
            draw.text((center, y + 100), ('Before', 'Accent', 'Settle', 'After')[column],
                      font=ImageFont.load_default(size=9), fill='#23483b', anchor='mm')
            for edge, top, background in ((48, y + 24, '#204d3e'), (24, y + 72, '#f8f0d9')):
                board.paste(composed(frames[key], edge, background), (center - edge // 2, top))
    return board


def build(check):
    receipt = json.loads(RECEIPT.read_text(encoding='utf-8-sig'))
    source_record = evidence(SOURCE)
    references = [evidence(path) for path in REFERENCES]
    if receipt['sha256'] != source_record['sha256'] or receipt['references'] != [ref['file'] for ref in references]:
        raise ValueError('Generation receipt differs from the exact images and master in this project')
    frames = {f'{state}-still': badge(state) for state in ('ready', 'not-ready')}
    details = {f'{state}-still': {'sourceFrame': evidence(BADGES / f'{state}.png')}
               for state in ('ready', 'not-ready')}
    with Image.open(SOURCE) as master:
        if master.mode != 'RGBA' or master.getchannel('A').getextrema()[0] != 0:
            raise ValueError('Master requires genuine transparent pixels')
        for name, state, cell, strength in PHASES:
            frames[name], details[name] = export_phase(master, *cell, strength, frames[f'{state}-still'])
    atlas = Image.new('RGBA', (3 * SIZE, 2 * SIZE))
    records = {}
    for index, (name, frame) in enumerate(frames.items()):
        x, y = index % 3 * SIZE, index // 3 * SIZE
        atlas.paste(frame, (x, y))
        records[name] = {**SHARED['png'](HERE / f'{name}.png', frame, check),
                         **details[name], 'atlasRectXYWH': (x, y, SIZE, SIZE)}
    atlas_path = HERE / 'readiness-atlas.png'
    atlas_record = SHARED['png'](atlas_path, atlas, check)
    with Image.open(atlas_path) as decoded:
        for name, entry in records.items():
            x, y, width, height = entry['atlasRectXYWH']
            if decoded.crop((x, y, x + width, y + height)).tobytes() != frames[name].tobytes():
                raise ValueError(f'Atlas crop differs: {name}')
    previews = {name: record_animation(name, sequence, frames, check) for name, sequence in CLIPS.items()}
    sheet = SHARED['png'](HERE / 'scale-preview.png', contact_sheet(frames), check)
    manifest = {'schemaVersion': 1, 'source': {**source_record, 'receipt': evidence(RECEIPT),
                'prompt': evidence(HERE / 'prompt-v1.txt'), 'references': references},
                'buildDependencies': [evidence(WRITER)], 'anchorTopLeftPx': (80, 80),
                'nativeBadgeDisplayPx': 19, 'userVisualAccepted': False, 'frames': records,
                'atlas': atlas_record, 'previews': previews, 'scalePreview': sheet}
    SHARED['write'](HERE / 'manifest.json', (json.dumps(manifest, indent=2) + '\n').encode(), check)
    counts = [details[name]['changedPixelsAt19PxBadge'] for name, *_ in PHASES]
    timings = '/'.join(str(previews[name]['durationMs']) for name in CLIPS)
    print(f'6 RGBA frames, exact atlas, 2 one-shot previews ({timings} ms), room-size accent pixels: {counts}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    build(parser.parse_args().check)
