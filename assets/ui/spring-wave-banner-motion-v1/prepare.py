"""Export Spring adventure notification backplates and preview live wave labels."""

import argparse
from io import BytesIO
import json
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageFont, ImageStat


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
WRITER = ROOT / 'assets/effects/spring-bubble-break-v1/prepare.py'
SHARED = runpy.run_path(str(WRITER))
SOURCE = HERE / 'master-v1.png'
RECEIPT = HERE / 'master-v1.png.generation.json'
UI = HERE.parent
BADGES = tuple(UI / f'spring-adventure-wave-badges-v1/wave-{rank}.png' for rank in range(1, 4))
REFERENCES = (UI / 'spring-festival-v3/scoreboard/timer.png',
              UI / 'spring-festival-v5/dialog/panel.png', BADGES[2])
SIZE = (768, 176)
RESAMPLE = Image.Resampling.LANCZOS
SAFE = (199, 82, 588, 121)
ICON = (91, 57, 88, 88)
PHASES = (('01-folded', 75), ('02-unfurl', 100), ('03-settled', 620))
DEMO = (('Wave 1', '2 monsters'), ('Wave 2', '3 monsters'), ('Wave 3 - Boss', '3 monsters'))


def evidence(path):
    return SHARED['identify'](path, path.read_bytes())


def phase(master, index):
    y0, y1 = (master.height * edge // len(PHASES) for edge in (index, index + 1))
    area = (0, y0, master.width, y1)
    cell = master.crop(area)
    alpha = cell.getchannel('A').point(lambda value: value if value >= 18 else 0)
    bounds = alpha.getbbox()
    if not bounds or min(bounds[0], bounds[1], cell.width - bounds[2], cell.height - bounds[3]) < 12:
        raise ValueError(f'Banner touches source row edge: {index + 1}')
    cell.putalpha(alpha)
    ink = cell.crop(bounds)
    ink.thumbnail((716, 152), RESAMPLE)
    frame = Image.new('RGBA', SIZE)
    frame.paste(ink, ((SIZE[0] - ink.width) // 2, (SIZE[1] - ink.height) // 2))
    reserve = frame.crop(SAFE)
    if reserve.getchannel('A').getextrema()[0] < 230:
        raise ValueError(f'The live text area is not safely opaque: {index + 1}')
    if reserve.convert('L').getextrema()[1] > 119:
        raise ValueError(f'Unexpected bright pattern in the live text safe area: {index + 1}')
    return frame, {'sourceRegionLTRB': area, 'nativeInkBoundsInRegionLTRB': bounds,
                   'outputInkBoundsLTRB': frame.getchannel('A').getbbox(),
                   'safeAreaGrayMean': round(ImageStat.Stat(reserve.convert('L')).mean[0], 1)}


def demo(frame, crest, labels):
    frame = frame.copy()
    frame.alpha_composite(crest.resize(ICON[2:], RESAMPLE), ICON[:2])
    draw = ImageDraw.Draw(frame)
    for label, x, size, color in zip(labels, (SAFE[0], 440), (35, 27), ('#fff1d0', '#f2e2ba'), strict=True):
        font = ImageFont.load_default(size=size)
        position = (x, (SAFE[1] + SAFE[3]) // 2)
        bounds = draw.textbbox(position, label, font=font, anchor='lm')
        if bounds[2] > SAFE[2] or bounds[1] < SAFE[1] or bounds[3] > SAFE[3]:
            raise ValueError(f'Preview copy overruns the live text safe area: {label}')
        draw.text(position, label, font=font, fill=color, anchor='lm')
    return frame


def animation(rank, frames, check):
    durations = [duration for _, duration in PHASES]
    path = HERE / f'wave-{rank}-preview.apng'
    buffer = BytesIO()
    frames[0].save(buffer, 'PNG', save_all=True, append_images=frames[1:], loop=1,
                   duration=durations, disposal=0, blend=0)
    data = buffer.getvalue()
    with Image.open(BytesIO(data)) as replay:
        if replay.n_frames != len(frames) or replay.info['loop'] != 1:
            raise ValueError('Expected a single flight of three banner poses')
        for index, (frame, duration) in enumerate(zip(frames, durations, strict=True)):
            replay.seek(index)
            if replay.tobytes() != frame.tobytes() or replay.info['duration'] != duration:
                raise ValueError(f'Wave {rank} preview changed at pose {index + 1}')
    return SHARED['write'](path, data, check)


def build(check):
    receipt = json.loads(RECEIPT.read_text(encoding='utf-8-sig'))
    source = evidence(SOURCE)
    references = [evidence(path) for path in REFERENCES]
    if receipt['sha256'] != source['sha256'] or receipt['references'] != [ref['file'] for ref in references]:
        raise ValueError('Banner master or original reference paths differ from the generation receipt')
    frames, entries = [], []
    atlas = Image.new('RGBA', (SIZE[0], SIZE[1] * len(PHASES)))
    with Image.open(SOURCE) as master:
        if master.mode != 'RGBA' or master.getchannel('A').getextrema()[0] != 0:
            raise ValueError('Expected actual transparent image in source master')
        for index, (name, duration) in enumerate(PHASES):
            frame, metrics = phase(master, index)
            frames.append(frame)
            y = index * SIZE[1]
            atlas.paste(frame, (0, y))
            entries.append({**SHARED['png'](HERE / f'{name}.png', frame, check), **metrics,
                            'durationMs': duration, 'atlasRectXYWH': (0, y, *SIZE)})
    if len({entry['sha256'] for entry in entries}) != len(PHASES):
        raise ValueError('A fold, unfurl or settled pose duplicated another frame')
    atlas_path = HERE / 'wave-banner-atlas.png'
    atlas_record = SHARED['png'](atlas_path, atlas, check)
    with Image.open(atlas_path) as decoded:
        for entry, frame in zip(entries, frames, strict=True):
            x, y, width, height = entry['atlasRectXYWH']
            if decoded.crop((x, y, x + width, y + height)).tobytes() != frame.tobytes():
                raise ValueError('Banner atlas differs from the production plate')
    sheet = Image.new('RGBA', (390, 354), '#f5e7c8')
    headings = ImageDraw.Draw(sheet)
    headings.text((18, 10), 'Wave notifications   /   320 px preview', fill='#274837',
                  font=ImageFont.load_default(size=14))
    rank_previews = []
    for index, (path, labels) in enumerate(zip(BADGES, DEMO, strict=True)):
        with Image.open(path) as crest:
            if crest.mode != 'RGBA' or crest.size != (128, 128):
                raise ValueError(f'Unexpected wave crest at {path.name}')
            composite = [demo(frame, crest, labels) for frame in frames]
        rank = index + 1
        rank_previews.append({'wave': rank, 'badge': evidence(path), 'preview': animation(rank, composite, check)})
        y = 34 + 108 * index
        headings.rectangle((18, y, 372, y + 91), fill='#294a3f' if rank != 2 else '#d8c7a2')
        sheet.alpha_composite(composite[-1].resize((320, round(320 * SIZE[1] / SIZE[0])), RESAMPLE), (35, y + 9))
    sheet_record = SHARED['png'](HERE / 'scale-preview.png', sheet.convert('RGB'), check)
    manifest = {'schemaVersion': 1, 'source': {**source, 'receipt': evidence(RECEIPT),
                'prompt': evidence(HERE / 'prompt-v1.txt'), 'references': references},
                'buildDependencies': [evidence(WRITER), *(evidence(path) for path in BADGES)],
                'trigger': {'event': 'wave', 'fields': ['wave', 'monsters']},
                'anchorTopLeftPx': (384, 88), 'badgeSlotXYWH': ICON, 'textSafeLTRB': SAFE,
                'frames': entries, 'atlas': atlas_record, 'previews': rank_previews,
                'scalePreview': sheet_record, 'reducedMotionFrame': '03-settled.png',
                'durationMs': sum(duration for _, duration in PHASES), 'userVisualAccepted': False}
    SHARED['write'](HERE / 'manifest.json', (json.dumps(manifest, indent=2) + '\n').encode(), check)
    print('3 RGBA plates, exact atlas, protected live-label region and 3 verified 795 ms APNG previews')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    build(parser.parse_args().check)
