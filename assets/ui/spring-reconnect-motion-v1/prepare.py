"""Export Spring connection-status motions with stationary original glyphs."""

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
ICONS = HERE.parent / 'spring-network-states-v1'
REFERENCES = (ICONS / 'reconnecting.png', ICONS / 'online.png',
              ROOT / 'references/image/current-20261127/team-ui-v2.png')
SIZE = 164
BADGE = 128
CENTRE = (49, 49, 115, 115)
RESAMPLE = Image.Resampling.LANCZOS
ORBITS = (('retry-n', (0, 0), (82, 24)), ('retry-se', (1, 0), (134, 112)),
          ('retry-sw', (0, 1), (30, 112)))
CLIPS = {
    'retry': ((('retry-n', 210), ('retry-se', 210), ('retry-sw', 210)), 0),
    'recovered': ((('online-ack', 145), ('online-still', 135)), 1),
}


def evidence(path):
    return SHARED['identify'](path, path.read_bytes())


def still(path):
    with Image.open(path) as badge:
        if badge.mode != 'RGBA' or badge.size != (BADGE, BADGE):
            raise ValueError(f'Unexpected source badge: {path.name}')
        margin = (SIZE - BADGE) // 2
        sprite = Image.new('RGBA', (SIZE, SIZE))
        sprite.paste(badge, (margin, margin))
        return sprite


def isolate(sheet, slot):
    width, height = sheet.width // 2, sheet.height // 2
    x, y = slot[0] * width, slot[1] * height
    box = (x, y, x + width, y + height)
    cell = sheet.crop(box)
    alpha = cell.getchannel('A').point(lambda value: value if value >= 18 else 0)
    bounds = alpha.getbbox()
    if not bounds or min(bounds[0], bounds[1], width - bounds[2], height - bounds[3]) < 12:
        raise ValueError(f'Unclear source quadrant boundary: {slot}')
    cell.putalpha(alpha)
    return cell, {'sourceRegionLTRB': box, 'nativeInkBoundsInRegionLTRB': bounds}


def at_size(frame, badge_display, color):
    edge = round(badge_display * SIZE / BADGE)
    canvas = Image.new('RGBA', (edge, edge), color)
    canvas.alpha_composite(frame.resize((edge, edge), RESAMPLE))
    return canvas.convert('RGB')


def visible_change(first, second, color):
    delta = ImageChops.difference(at_size(first, 16, color), at_size(second, 16, color)).tobytes()
    return sum(max(delta[i:i + 3]) >= 18 for i in range(0, len(delta), 3))


def apply_accent(cell, badge, center=None):
    if center is None:
        layer = cell.resize((SIZE, SIZE), RESAMPLE)
    else:
        accent = cell.crop(cell.getchannel('A').getbbox())
        accent.thumbnail((34, 29), RESAMPLE)
        layer = Image.new('RGBA', (SIZE, SIZE))
        layer.paste(accent, (center[0] - accent.width // 2, center[1] - accent.height // 2))
    layer.paste((0, 0, 0, 0), CENTRE)
    sprite = Image.alpha_composite(layer, badge)
    if sprite.crop(CENTRE).tobytes() != badge.crop(CENTRE).tobytes():
        raise ValueError('The new accent altered the static glyph center')
    coverage = [visible_change(sprite, badge, bg) for bg in ('#204d3e', '#f7edd6')]
    if min(coverage) < 4:
        raise ValueError(f'Accent disappears at 16px on one of the two interface backgrounds: {coverage}')
    return sprite, coverage


def animation(name, sequence, repeat, frames, check):
    images = [frames[key] for key, _ in sequence]
    durations = [duration for _, duration in sequence]
    buffer = BytesIO()
    images[0].save(buffer, 'PNG', save_all=True, append_images=images[1:], loop=repeat,
                   duration=durations, disposal=0, blend=0)
    stream = buffer.getvalue()
    with Image.open(BytesIO(stream)) as replay:
        if replay.n_frames != len(images) or replay.info['loop'] != repeat:
            raise ValueError(f'Bad playback mode: {name}')
        for index, (frame, duration) in enumerate(zip(images, durations, strict=True)):
            replay.seek(index)
            if replay.info['duration'] != duration or replay.tobytes() != frame.tobytes():
                raise ValueError(f'Playback timing or frame pixels differ: {name} #{index + 1}')
    return {**SHARED['write'](HERE / f'{name}-preview.apng', stream, check),
            'frames': sequence, 'loop': 'indefinite' if repeat == 0 else 'once',
            'durationMs': sum(durations)}


def contact_sheet(frames):
    sheet = Image.new('RGB', (490, 177), '#f7edd6')
    draw = ImageDraw.Draw(sheet)
    draw.rectangle((8, 34, 481, 97), fill='#204d3e')
    draw.text((12, 9), 'Connection recovery   /   24 and 16 px glyphs', fill='#204d3e',
              font=ImageFont.load_default(size=14))
    labels = ('Online', 'Retry still', 'North', 'South-east', 'South-west', 'Recovered', 'Lost')
    order = ('online-still', 'reconnecting-still', 'retry-n', 'retry-se', 'retry-sw', 'online-ack', 'connection-lost-still')
    for index, (name, label) in enumerate(zip(order, labels, strict=True)):
        x = 43 + index * 67
        large = at_size(frames[name], 24, '#204d3e')
        small = at_size(frames[name], 16, '#f7edd6')
        sheet.paste(large, (x - large.width // 2, 50))
        sheet.paste(small, (x - small.width // 2, 113))
        draw.text((x, 148), label, fill='#204d3e', font=ImageFont.load_default(size=10), anchor='mm')
    return sheet


def build(check):
    receipt = json.loads(RECEIPT.read_text(encoding='utf-8-sig'))
    source = evidence(SOURCE)
    references = [evidence(path) for path in REFERENCES]
    if receipt['sha256'] != source['sha256'] or receipt['references'] != [item['file'] for item in references]:
        raise ValueError('Generator receipt and original source or reference paths differ')
    frames, metrics = {}, {}
    for state in ('online', 'reconnecting', 'connection-lost'):
        path = ICONS / f'{state}.png'
        frames[f'{state}-still'] = still(path)
        metrics[f'{state}-still'] = {'sourceFrame': evidence(path)}
    with Image.open(SOURCE) as sheet:
        if sheet.mode != 'RGBA' or sheet.getchannel('A').getextrema()[0] != 0:
            raise ValueError('Expected a genuine-alpha source master')
        for name, slot, center in ORBITS:
            cell, info = isolate(sheet, slot)
            frames[name], coverage = apply_accent(cell, frames['reconnecting-still'], center)
            metrics[name] = {**info, 'accentCenterTopLeftPx': center, 'changedAt16PxDarkAndLight': coverage}
        cell, info = isolate(sheet, (1, 1))
        frames['online-ack'], coverage = apply_accent(cell, frames['online-still'])
        metrics['online-ack'] = {**info, 'changedAt16PxDarkAndLight': coverage}
    loop_keys = [key for key, _ in CLIPS['retry'][0]]
    for index, key in enumerate(loop_keys):
        previous = loop_keys[index - 1]
        if visible_change(frames[previous], frames[key], '#204d3e') < 7:
            raise ValueError(f'Orbit timing steps are indistinct: {previous} to {key}')
    atlas = Image.new('RGBA', (4 * SIZE, 2 * SIZE))
    entries = {}
    for index, (name, frame) in enumerate(frames.items()):
        x, y = index % 4 * SIZE, index // 4 * SIZE
        atlas.paste(frame, (x, y))
        entries[name] = {**SHARED['png'](HERE / f'{name}.png', frame, check),
                         **metrics[name], 'atlasRectXYWH': (x, y, SIZE, SIZE)}
    atlas_path = HERE / 'reconnect-atlas.png'
    atlas_record = SHARED['png'](atlas_path, atlas, check)
    with Image.open(atlas_path) as decoded:
        for name, record in entries.items():
            x, y, width, height = record['atlasRectXYWH']
            if decoded.crop((x, y, x + width, y + height)).tobytes() != frames[name].tobytes():
                raise ValueError(f'Atlas crop differs from standalone frame: {name}')
    clips = {name: animation(name, sequence, loop, frames, check) for name, (sequence, loop) in CLIPS.items()}
    manifest = {'schemaVersion': 1, 'source': {**source, 'receipt': evidence(RECEIPT),
                'prompt': evidence(HERE / 'prompt-v1.txt'), 'references': references},
                'buildDependencies': [evidence(WRITER), evidence(ICONS / 'connection-lost.png')],
                'anchorTopLeftPx': (82, 82), 'frames': entries, 'atlas': atlas_record, 'clips': clips,
                'reducedMotionFrames': {'retry': 'reconnecting-still', 'recovered': 'online-still'},
                'scalePreview': SHARED['png'](HERE / 'scale-preview.png', contact_sheet(frames), check),
                'userVisualAccepted': False}
    SHARED['write'](HERE / 'manifest.json', (json.dumps(manifest, indent=2) + '\n').encode(), check)
    counts = [entry['changedAt16PxDarkAndLight'] for entry in entries.values() if 'changedAt16PxDarkAndLight' in entry]
    print(f'7 RGBA frames, exact atlas, 630 ms retry loop, 280 ms return, 16px accent pixels: {counts}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    build(parser.parse_args().check)
