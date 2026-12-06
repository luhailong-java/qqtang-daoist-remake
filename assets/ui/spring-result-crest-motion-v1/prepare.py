"""Build the original three-result crest reveals without altering their final artwork."""

import argparse
from io import BytesIO
import json
from pathlib import Path
import runpy

from PIL import Image, ImageChops, ImageDraw, ImageFont


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
HELPER = ROOT / 'assets/effects/spring-bubble-break-v1/prepare.py'
WRITER = runpy.run_path(str(HELPER))
MASTER = HERE / 'master-v1.png'
RECEIPT = HERE / 'master-v1.png.generation.json'
EXISTING = HERE.parent / 'spring-festival-v2' / 'results'
SIDE = 512
RESAMPLE = Image.Resampling.LANCZOS
OUTCOMES = (
    ('victory', 'Victory', 249, 9),
    ('draw', 'Draw', 259, 0),
    ('defeat', 'Try again', 307, 5),
)
PHASES = (
    ('01-appear', 'Appear', 55, 0.84, 0.88, 0.62),
    ('02-open', 'Open', 65, 0.92, 1.00, 1.00),
    ('03-ease', 'Ease', 75, 0.98, 1.02, 0.48),
    ('04-rest', 'Rest', 140, 1.00, 1.00, 0.00),
)


def fingerprint(path):
    return WRITER['identify'](path, path.read_bytes())


def verify_source():
    metadata = json.loads(RECEIPT.read_text(encoding='utf-8-sig'))
    source = fingerprint(MASTER)
    references = [fingerprint(EXISTING / f'{name}.png') for name, _, _, _ in OUTCOMES]
    received = [item['file'] if isinstance(item, dict) else item for item in metadata['references']]
    if metadata['sha256'] != source['sha256'] or received != [item['file'] for item in references]:
        raise ValueError('The source image or its three references do not match the generation receipt')
    if metadata['route'] == 'openai_images_api' and not (
            metadata['used_openai_api_key'] and metadata['model_requested'] == 'gpt-image-2.6-sunburst'
            and metadata['quality_requested'] == 'max' and metadata['background_requested'] == 'transparent'):
        raise ValueError('Unexpected result crest generation settings')
    return {**source, 'generationRecord': fingerprint(RECEIPT),
            'prompt': fingerprint(HERE / 'prompt-v1.txt'), 'references': references}


def flourish(sheet, index):
    cell_w, cell_h = sheet.width // 2, sheet.height // 2
    left, top = index % 2 * cell_w, index // 2 * cell_h
    region = left, top, left + cell_w, top + cell_h
    cell = sheet.crop(region)
    alpha = cell.getchannel('A').point(lambda n: n if n >= 14 else 0)
    bounds = alpha.getbbox()
    if not bounds or min(bounds[0], bounds[1], cell.width - bounds[2], cell.height - bounds[3]) < 18:
        raise ValueError(f'Missing flourish or too little transparent padding in cell {index + 1}')
    cell.putalpha(alpha)
    content = cell.crop(bounds)
    # Use a common maximum shoulder width and cap tall marks so they stay local to the badge.
    width = 474
    height = min(176, round(width * content.height / content.width))
    content = content.resize((width, height), RESAMPLE)
    return content, {'sourceRegionLTRB': region, 'sourceInkBoundsInRegionLTRB': bounds,
                     'renderedFlourishWH': [width, height]}


def paint(crest, ornament, phase, center_y, lift):
    _, _, _, badge_scale, ornament_scale, opacity = phase
    if opacity == 0:
        return crest.copy(), None
    frame = Image.new('RGBA', crest.size)
    badge_width = round(SIDE * badge_scale)
    badge = crest.resize((badge_width, badge_width), RESAMPLE)
    step_offset = round(lift * (1 - badge_scale) / (1 - PHASES[0][3]))
    badge_position = ((SIDE - badge_width) // 2, (SIDE - badge_width) // 2 + step_offset)
    accent = ornament.resize(tuple(round(n * ornament_scale) for n in ornament.size), RESAMPLE)
    accent.putalpha(accent.getchannel('A').point(lambda n: round(n * opacity) if n >= 12 else 0))
    center = ((SIDE - accent.width) // 2, center_y - accent.height // 2)
    if min(*center, SIDE - center[0] - accent.width, SIDE - center[1] - accent.height) < 8:
        raise ValueError('Flourish would touch a frame edge')
    frame.alpha_composite(accent, center)
    frame.alpha_composite(badge, badge_position)
    badge_only = Image.new('RGBA', crest.size)
    badge_only.alpha_composite(badge, badge_position)
    return frame, badge_only


def distinguish(frame, baseline, size, color):
    result = Image.new('RGBA', (size, size), color)
    reference = result.copy()
    result.alpha_composite(frame.resize((size, size), RESAMPLE))
    reference.alpha_composite(baseline.resize((size, size), RESAMPLE))
    r, g, b = ImageChops.difference(result.convert('RGB'), reference.convert('RGB')).split()
    signal = ImageChops.lighter(ImageChops.lighter(r, g), b)
    return sum(signal.histogram()[9:])


def replay(outcome, frames, check):
    stream = BytesIO()
    durations = [phase[2] for phase in PHASES]
    frames[0].save(stream, 'PNG', save_all=True, append_images=frames[1:], loop=1,
                   duration=durations, disposal=0, blend=0)
    payload = stream.getvalue()
    with Image.open(BytesIO(payload)) as decoded:
        if decoded.n_frames != len(frames) or decoded.info.get('loop') != 1:
            raise ValueError(f'{outcome} preview must play one full reveal')
        for index, (frame, duration) in enumerate(zip(frames, durations, strict=True)):
            decoded.seek(index)
            if decoded.info['duration'] != duration or decoded.tobytes() != frame.tobytes():
                raise ValueError(f'{outcome} preview differs in frame {index + 1}')
    return {**WRITER['write'](HERE / f'{outcome}-preview.apng', payload, check),
            'durationMs': sum(durations), 'playCount': 1}


def review(frame_sets):
    board = Image.new('RGBA', (815, 874), '#f1e4c8')
    draw = ImageDraw.Draw(board)
    font = ImageFont.load_default(size=14)
    draw.rectangle((0, 486, 814, 873), fill='#27473c')
    for column, (_, label, *_rest) in enumerate(PHASES):
        for y, shade in ((13, '#294539'), (496, '#f5e8c9')):
            draw.text((208 + 165 * column, y), label, font=font, fill=shade, anchor='mt')
    for row, ((_, label, *_rest), frames) in enumerate(zip(OUTCOMES, frame_sets, strict=True)):
        for size, y, shade in ((144, 107 + 148 * row, '#294539'), (112, 571 + 122 * row, '#f5e8c9')):
            draw.text((15, y), f'{label} / {size} px', font=font, fill=shade, anchor='lm')
            for column, frame in enumerate(frames):
                x = 208 + 165 * column
                board.alpha_composite(frame.resize((size, size), RESAMPLE), (x - size // 2, y - size // 2))
    return board.convert('RGB')


def build(check):
    source = verify_source()
    atlas = Image.new('RGBA', (SIDE * len(PHASES), SIDE * len(OUTCOMES)))
    clips, all_frames, cells = [], [], []
    with Image.open(MASTER) as sheet:
        if sheet.mode != 'RGBA' or sheet.getchannel('A').getextrema()[0] != 0:
            raise ValueError('The generated sheet must contain real alpha')
        for row, (name, _, center_y, lift) in enumerate(OUTCOMES):
            crest_path = EXISTING / f'{name}.png'
            with Image.open(crest_path) as image:
                if image.mode != 'RGBA' or image.size != (SIDE, SIDE):
                    raise ValueError(f'Original {name} crest no longer has the expected format')
                crest = image.copy()
            ornament, origin = flourish(sheet, row)
            frames, entries = [], []
            for column, phase in enumerate(PHASES):
                slug, step, duration, *_ = phase
                frame, baseline = paint(crest, ornament, phase, center_y, lift)
                rect = (column * SIDE, row * SIDE, SIDE, SIDE)
                atlas.paste(frame, rect[:2])
                cells.append((rect, frame))
                frames.append(frame)
                signal = None
                if baseline is not None:
                    signal = distinguish(frame, baseline, 64, '#f1e4c8')
                elif frame.tobytes() != crest.tobytes():
                    raise ValueError(f'{name} final pose must equal its reduced motion still')
                record = WRITER['png'](HERE / f'{name}-{slug}.png', frame, check)
                entries.append({**record, 'phase': step, 'durationMs': duration, 'atlasRectXYWH': rect,
                                'accentPixelsAt64Px': signal})
            if len({entry['sha256'] for entry in entries}) != len(PHASES) or entries[1]['accentPixelsAt64Px'] < 24:
                raise ValueError(f'{name} reveal lacks distinct, readable accent frames')
            all_frames.append(frames)
            clips.append({'id': name, 'stillAndReducedMotion': fingerprint(crest_path), 'flourish': origin,
                          'frames': entries, 'animation': replay(name, frames, check)})
    atlas_path = HERE / 'crest-motion-atlas.png'
    atlas_record = WRITER['png'](atlas_path, atlas, check)
    with Image.open(atlas_path) as decoded:
        for (x, y, width, height), frame in cells:
            if decoded.crop((x, y, x + width, y + height)).tobytes() != frame.tobytes():
                raise ValueError('Atlas split must recover all 12 phases')
    manifest = {'schemaVersion': 1, 'component': 'match result crest',
                'anchorTopLeftPx': [256, 256], 'anchorBottomLeftNormalized': [0.5, 0.5],
                'source': source, 'buildDependencies': [fingerprint(HELPER)],
                'clips': clips, 'atlas': atlas_record,
                'preview': {**WRITER['png'](HERE / 'scale-preview.png', review(all_frames), check),
                            'layoutSizesPx': [144, 112], 'smallestMeasuredSizePx': 64},
                'userVisualAccepted': False, 'runtimeVerified': False}
    WRITER['write'](HERE / 'manifest.json', (json.dumps(manifest, indent=2) + '\n').encode(), check)
    print('3 × 4 RGBA phases, exact result stills and atlas, 335 ms one-shot APNGs, peak 64 px '
          f'accent pixels {[clip["frames"][1]["accentPixelsAt64Px"] for clip in clips]}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    build(parser.parse_args().check)
