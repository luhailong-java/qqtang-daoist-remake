"""Export Zhao Yun's original held-needle and release hand poses."""

import argparse
from io import BytesIO
import json
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageFont


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
WRITER = ROOT / 'assets/effects/spring-bubble-break-v1/prepare.py'
SHARED = runpy.run_path(str(WRITER))
STANDING = HERE.parent / 'classics-independent-battle-v1/zhao-yun'
TRAPPED = HERE.parent / 'classics-independent-trapped-v1/zhao-yun.png'
NEEDLE = ROOT / 'assets/runtime/battle-props-20261112/needle.png'
BLOCKING = HERE / 'pin-blocking-v1.png'
DIRECTIONS = ('e', 'n', 'w', 's')
PHASES = ('ready', 'pin')
SIDE, GROUND, POSE_CENTER = 256, (128, 224), (128, 119)
TIMES, SOURCE_SCALE = (110, 120), 0.49
RESAMPLE = Image.Resampling.LANCZOS


def evidence(path):
    return SHARED['identify'](path, path.read_bytes())


def source_record(phase):
    native = HERE / f'{phase}-master-v1.png'
    receipt_path = native.with_name(native.name + '.generation.json')
    receipt = json.loads(receipt_path.read_text(encoding='utf-8-sig'))
    source = evidence(native)
    standing_inputs = [evidence(STANDING / f'{direction}.png') for direction in DIRECTIONS]
    standing_inputs.extend(evidence(path) for path in (TRAPPED, NEEDLE))
    inputs = standing_inputs if phase == 'ready' else [evidence(BLOCKING), evidence(NEEDLE)]
    if receipt['sha256'] != source['sha256'] or receipt['references'] != [item['file'] for item in inputs]:
        raise ValueError(f'Unmatched master or actual generation input for {phase}')
    result = {**source, 'references': inputs, 'receipt': evidence(receipt_path),
              'prompt': evidence(HERE / f'{phase}-prompt-v1.txt')}
    if phase == 'pin':
        prior_path = BLOCKING.with_name(BLOCKING.name + '.generation.json')
        prior = json.loads(prior_path.read_text(encoding='utf-8-sig'))
        if prior['sha256'] != inputs[0]['sha256'] or prior['references'] != [ref['file'] for ref in standing_inputs]:
            raise ValueError('Missing or altered blocking reference provenance')
        result['blockingDraft'] = {**inputs[0], 'references': standing_inputs, 'receipt': evidence(prior_path),
                                   'prompt': evidence(HERE / 'pin-blocking-prompt-v1.txt')}
    return native, result


def register(art, point):
    alpha = art.getchannel('A').point(lambda value: value if value >= 12 else 0)
    native_bounds = alpha.getbbox()
    if not native_bounds or min(native_bounds[0], native_bounds[1],
                                art.width-native_bounds[2], art.height-native_bounds[3]) < 12:
        raise ValueError(f'Unusable cell bounds: {native_bounds}')
    art.putalpha(alpha)
    patch = art.resize(tuple(round(size * SOURCE_SCALE) for size in art.size), RESAMPLE)
    reference = tuple(target - round(value * SOURCE_SCALE) for target, value in
                      zip(POSE_CENTER, point, strict=True))
    frame = Image.new('RGBA', (SIDE, SIDE))
    frame.paste(patch, reference)
    drawn = frame.getchannel('A')
    if drawn.histogram()[16:] != patch.getchannel('A').histogram()[16:]:
        raise ValueError('Visible art clipped during registration')
    bounds = drawn.point(lambda value: 255 if value >= 16 else 0).getbbox()
    if not bounds or min(bounds[0], bounds[1], SIDE-bounds[2]) < 10 or bounds[3] >= GROUND[1] - 6:
        raise ValueError(f'Suspended pose reaches the boundary or the ground: {bounds}')
    pixels = sum(drawn.resize((64, 64), RESAMPLE).histogram()[32:])
    if pixels < 160:
        raise ValueError('Character disappears at game-scale size')
    return frame, {'sourceVisibleLTRB': native_bounds, 'sourceBodyCoordinateXY': point,
                   'visibleLTRB': bounds, 'visiblePixelsAt64Px': pixels}


def preview(frames, name, check):
    buffer = BytesIO()
    frames[0].save(buffer, 'PNG', save_all=True, append_images=frames[1:],
                   duration=TIMES, loop=1, blend=0, disposal=0)
    payload = buffer.getvalue()
    with Image.open(BytesIO(payload)) as decoded:
        if decoded.n_frames != len(frames) or decoded.info.get('loop') != 1:
            raise ValueError(f'Wrong still count or repeat mode for {name}')
        for index, (frame, time) in enumerate(zip(frames, TIMES, strict=True)):
            decoded.seek(index)
            if decoded.tobytes() != frame.tobytes() or decoded.info.get('duration') != time:
                raise ValueError(f'Playback changed the image or timing: {name}/{index}')
    return SHARED['write'](HERE / f'{name}-needle-preview.apng', payload, check)


def board(poses):
    canvas = Image.new('RGBA', (650, 338), '#24473e')
    labels = ImageDraw.Draw(canvas)
    typeface = ImageFont.load_default(size=13)
    labels.rectangle((0, 244, 649, 337), fill='#f2e4c4')
    radius = 110
    for index, direction in enumerate(DIRECTIONS):
        x = 125 + index * 143
        labels.text((x, 17), direction.upper(), font=typeface, fill='#fff0cc', anchor='mm')
        for phase_index, phase in enumerate(PHASES):
            y = 27 + 109 * phase_index
            if index == 0:
                labels.text((8, y+47), phase, font=typeface, fill='#fff0cc')
            # The ring marks the approximate review aperture and is never exported.
            labels.ellipse((x-radius//2, y, x+radius//2-1, y+radius-1), outline='#729586')
            canvas.alpha_composite(poses[phase, direction].resize((110, 110), RESAMPLE),
                                   (x-55, y))
        for i, phase in enumerate(PHASES):
            canvas.alpha_composite(poses[phase, direction].resize((64, 64), RESAMPLE),
                                   (x-64+i*64, 260))
    labels.text((8, 250), '64 px', font=typeface, fill='#24473e')
    return canvas.convert('RGB')


def build(check):
    registration = json.loads((HERE / 'registration.json').read_bytes())
    poses, frames, sources = {}, [], []
    atlas = Image.new('RGBA', (SIDE * len(DIRECTIONS), SIDE * len(PHASES)))
    for index, phase in enumerate(PHASES):
        path, record = source_record(phase)
        sources.append(record)
        with Image.open(path) as sheet:
            if sheet.mode != 'RGBA' or sheet.width != sheet.height or sheet.width % 2:
                raise ValueError(f'Expected a true-alpha four-pose sheet: {phase}')
            cell = sheet.width // 2
            for col, direction in enumerate(DIRECTIONS):
                left, top = col % 2 * cell, col // 2 * cell
                crop = (left, top, left + cell, top + cell)
                frame, metrics = register(sheet.crop(crop), registration[phase][direction])
                x, y = col * SIDE, index * SIDE
                atlas.paste(frame, (x, y))
                poses[phase, direction] = frame
                frames.append({**SHARED['png'](HERE/f'{phase}-{direction}.png', frame, check), **metrics,
                               'phase': phase, 'direction': direction.upper(), 'sourceRegionLTRB': crop,
                               'atlasRectXYWH': (x, y, SIDE, SIDE)})
    if len({row['sha256'] for row in frames}) != len(frames):
        raise ValueError('Duplicate art used across phases or directions')
    atlas_path = HERE / 'needle-escape-atlas.png'
    atlas_record = SHARED['png'](atlas_path, atlas, check)
    with Image.open(atlas_path) as decoded:
        for row in frames:
            x, y, w, h = row['atlasRectXYWH']
            if decoded.crop((x, y, x+w, y+h)).tobytes() != poses[row['phase'], row['direction'].lower()].tobytes():
                raise ValueError('Atlas is not exact')
    replays = [preview([poses[p, direction] for p in PHASES], direction, check) for direction in DIRECTIONS]
    manifest = {'schemaVersion': 1, 'identity': 'zhao-yun', 'artSelector': {'event': 'rescued',
                'condition': 'playerId === by'}, 'groundAnchorTopLeftPx': GROUND,
                'artPlacementCenterTopLeftPx': POSE_CENTER, 'sources': sources, 'frames': frames,
                'previewFrameTimesMs': TIMES, 'replays': replays, 'atlas': atlas_record,
                'scalePreview': SHARED['png'](HERE / 'scale-preview.png', board(poses), check),
                'buildDependencies': [evidence(WRITER)], 'runtimeVerified': False, 'userVisualAccepted': False}
    SHARED['write'](HERE / 'manifest.json', (json.dumps(manifest, indent=2) + '\n').encode(), check)
    print('8 distinct suspended RGBA poses, exact 1024x512 atlas and 4 playback clips; 64 px silhouettes verified')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    build(parser.parse_args().check)
