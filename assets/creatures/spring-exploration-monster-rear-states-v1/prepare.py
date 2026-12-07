"""Register and replay the two original rear-view creature sprite sheets."""

import argparse
from io import BytesIO
from itertools import groupby
import json
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageFont


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SHARED = runpy.run_path(str(ROOT / 'assets/effects/spring-bubble-break-v1/prepare.py'))
SIDE = 384
GROUND = (192, 361)
ALPHA_FLOOR = 12
RESAMPLE = Image.Resampling.LANCZOS
STATES = ('stand', 'walk-a', 'walk-b', 'anticipate', 'contact', 'hit', 'defeated')
CREATURES = {
    'jar': {
        'catalogId': 30005,
        'name': '赤陶罐妖',
        'view': 'rear three-quarter, facing screen left',
        'scale': .88,
        'registration': (
            ((217, 403), (200, 401)), ((218, 401), (245, 399)),
            ((222, 406), (218, 405)), ((217, 405), (152, 403)),
            ((247, 397), (174, 395)), ((214, 397), (219, 395)),
            ((217, 403), (222, 401)),
        ),
        'timings': ((140, 140), (95, 120, 95, 145), (85, 130, 150), (80, 125, 250)),
    },
    'rhino': {
        'catalogId': 30014,
        'name': '云角玉犀',
        'view': 'rear three-quarter, facing screen right',
        'scale': .90,
        'registration': (
            ((212, 401), (253, 399)), ((202, 401), (230, 399)),
            ((204, 401), (203, 399)), ((211, 397), (123, 395)),
            ((233, 392), (107, 390)), ((242, 379), (190, 377)),
            ((206, 381), (190, 379)),
        ),
        'timings': ((160, 160), (105, 150, 105, 160), (100, 120, 155), (100, 110, 300)),
    },
}
CLIPS = (
    ('walk', ('walk-a', 'walk-b'), True),
    ('attack', ('stand', 'anticipate', 'contact', 'stand'), False),
    ('hit', ('stand', 'hit', 'stand'), False),
    ('defeat', ('stand', 'hit', 'defeated'), False),
)


def evidence(path):
    return SHARED['identify'](path, path.read_bytes())


def load_source(name):
    master = HERE / f'{name}-master.png'
    receipt = master.with_suffix('.png.generation.json')
    prompt = HERE / f'{name}-prompt.txt'
    record = json.loads(receipt.read_bytes())
    if record['output'] != evidence(master) or record['prompt'] != evidence(prompt):
        raise ValueError(f'{name}: generation receipt differs from source files')
    for ref in record['references']:
        info = evidence(ROOT / ref['file'])
        if info['sha256'] != ref['sha256']:
            raise ValueError(f'{name}: artwork reference changed: {ref["file"]}')
    with Image.open(master) as image:
        if (list(image.size) != record['evidence']['nativeSize'] or image.mode != 'RGBA'):
            raise ValueError(f'{name}: source dimensions or mode changed')
        metadata = {
            **evidence(master), 'size': list(image.size), 'receipt': evidence(receipt),
            'prompt': evidence(prompt), 'references': record['references'],
        }
        return image.copy(), metadata


def rect_for(sheet, index):
    column, row = index % 4, index // 4
    return (column * sheet.width // 4, row * sheet.height // 2,
            (column + 1) * sheet.width // 4, (row + 1) * sheet.height // 2)


def mark_sample(image, point):
    x, y = point
    return image.getchannel('A').crop((x - 2, y - 2, x + 3, y + 3)).getextrema()[1]


def remove_alpha_noise(image):
    alpha = image.getchannel('A').point(lambda value: value if value >= ALPHA_FLOOR else 0)
    # Also discard meaningless RGB values that were stored in fully transparent pixels.
    clean = Image.new('RGBA', image.size)
    clean.paste(image, mask=alpha.point(lambda value: 255 if value else 0))
    clean.putalpha(alpha)
    return clean


def register(sheet, index, scale, origin, contact):
    region = rect_for(sheet, index)
    cell = remove_alpha_noise(sheet.crop(region))
    bounds = cell.getchannel('A').getbbox()
    if bounds is None or mark_sample(cell, contact) < 128:
        raise ValueError(f'Source state {index} has no valid contact at {contact}')
    left, top, right, bottom = bounds
    if min(left, top, cell.width - right, cell.height - bottom) < 3:
        raise ValueError(f'Source state {index} touches a neighboring cell')
    crop = cell.crop(bounds)
    target_size = round(crop.width * scale), round(crop.height * scale)
    paste_x = GROUND[0] + round((left - origin[0]) * scale)
    paste_y = GROUND[1] + round((top - origin[1]) * scale)
    if min(paste_x, paste_y, SIDE - paste_x - target_size[0], SIDE - paste_y - target_size[1]) < 8:
        raise ValueError(f'Registered state {index} has less than eight pixels of clearance')
    frame = Image.new('RGBA', (SIDE, SIDE))
    frame.paste(crop.resize(target_size, RESAMPLE), (paste_x, paste_y))
    frame = remove_alpha_noise(frame)
    frame_alpha = frame.getchannel('A')
    ink = frame_alpha.getbbox()
    contact_x = GROUND[0] + round((contact[0] - origin[0]) * scale)
    contact_y = GROUND[1] + round((contact[1] - origin[1]) * scale)
    if abs(ink[3] - GROUND[1]) > 2 or mark_sample(frame, (contact_x, contact_y)) < 128:
        raise ValueError(f'Registered state {index} misses its ground line')
    at_64 = frame_alpha.resize((64, 64), RESAMPLE)
    opaque_64 = sum(at_64.histogram()[128:])
    if opaque_64 < 920:
        raise ValueError(f'Registered state {index} is too small at 64 px')
    left, top = region[:2]
    return frame, {
        'state': STATES[index],
        'regionLTRB': list(region),
        'sourceOriginXY': [left + origin[0], top + origin[1]],
        'sourceContactXY': [left + contact[0], top + contact[1]],
        'visibleBoundsLTRB': list(ink),
        'visibleContactXY': [contact_x, contact_y],
        'opaquePixelsAt64Px': opaque_64,
        'atlasRectXYWH': [(index % 4) * SIDE, (index // 4) * SIDE, SIDE, SIDE],
    }


def replay(name, frames, timings, check):
    timed_states = []
    clips = []
    for (clip_name, states, loop), duration in zip(CLIPS, timings, strict=True):
        clips.append({'clip': clip_name, 'frames': states, 'durationMs': duration, 'loop': loop})
        timed_states.extend(zip(states, duration, strict=True))
    # Consecutive clips can share a standing pose at their boundary. APNG combines those holds.
    sequence = [(frames[STATES.index(state)], sum(duration for _, duration in group))
                for state, group in groupby(timed_states, key=lambda item: item[0])]
    rendered, durations = zip(*sequence, strict=True)
    stream = BytesIO()
    rendered[0].save(stream, 'PNG', save_all=True, append_images=rendered[1:], duration=durations,
                     loop=1, disposal=0, blend=0)
    payload = stream.getvalue()
    with Image.open(BytesIO(payload)) as preview:
        if preview.n_frames != len(rendered) or preview.info.get('loop') != 1:
            raise ValueError(f'{name}: invalid preview length or playback count')
        for index, (frame, duration) in enumerate(sequence):
            preview.seek(index)
            if preview.info.get('duration') != duration or preview.tobytes() != frame.tobytes():
                raise ValueError(f'{name}: preview changed pixels or timing in frame {index}')
    return {**SHARED['write'](HERE / f'{name}-preview.apng', payload, check),
            'encodedFrames': len(sequence), 'clips': clips}


def review_board(rear, front):
    width, row_height = 7 * 114, 142
    rows = (
        ('JAR / REAR', rear[0], 112, '#243c39', '#566d64', '#faf2d9'),
        ('JAR / REAR', rear[0], 64, '#e8dac3', '#bbab92', '#483b2d'),
        ('JAR / FRONT', front[0], 64, '#e8dac3', '#bbab92', '#483b2d'),
        ('RHINO / REAR', rear[1], 112, '#243c39', '#566d64', '#faf2d9'),
        ('RHINO / REAR', rear[1], 64, '#e8dac3', '#bbab92', '#483b2d'),
        ('RHINO / FRONT', front[1], 64, '#e8dac3', '#bbab92', '#483b2d'),
    )
    board = Image.new('RGBA', (width, len(rows) * row_height))
    draw = ImageDraw.Draw(board)
    font = ImageFont.load_default(size=13)
    for row, (label, frames, size, background, line, ink) in enumerate(rows):
        y = row * row_height
        draw.rectangle((0, y, width - 1, y + row_height - 1), fill=background)
        draw.text((7, y + 5), f'{label} / {size} PX', font=font, fill=ink)
        baseline = y + 22 + round(size * GROUND[1] / SIDE)
        draw.line((7, baseline, width - 7, baseline), fill=line)
        for col, (state, frame) in enumerate(zip(STATES, frames, strict=True)):
            x = col * 114 + 57
            draw.text((x, baseline + 4), state, font=font, fill=ink, anchor='mt')
            board.alpha_composite(frame.resize((size, size), RESAMPLE), (x - size // 2, y + 22))
    return board.convert('RGB')


def build(check):
    manifest = {
        'schemaVersion': 1, 'assetScope': 'original artwork, offline animation preview',
        'frameSize': [SIDE, SIDE], 'groundAnchorTopLeftPx': list(GROUND),
        'sourceAlphaFloor': ALPHA_FLOOR, 'creatures': [],
    }
    rear, front = [], []
    for name, info in CREATURES.items():
        sheet, source = load_source(name)
        if remove_alpha_noise(sheet.crop(rect_for(sheet, 7))).getchannel('A').getbbox():
            raise ValueError(f'{name}: reserved source cell is not empty')
        registered = [register(sheet, index, info['scale'], origin, contact)
                      for index, (origin, contact) in enumerate(info['registration'])]
        frames, registration = zip(*registered, strict=True)
        if len({frame.getchannel('A').tobytes() for frame in frames}) != len(STATES):
            raise ValueError(f'{name}: duplicate state silhouette')
        atlas = Image.new('RGBA', (4 * SIDE, 2 * SIDE))
        for frame, entry in registered:
            atlas.paste(frame, tuple(entry['atlasRectXYWH'][:2]))
        atlas_info = SHARED['png'](HERE / f'{name}-rear-atlas.png', atlas, check)
        preview = replay(name, frames, info['timings'], check)
        with Image.open(ROOT / source['references'][0]['file']) as reference:
            front.append(tuple(reference.crop(rect_for(reference, index)) for index in range(7)))
        rear.append(frames)
        manifest['creatures'].append({
            'projectArtworkId': info['catalogId'], 'name': info['name'], 'view': info['view'],
            'source': source, 'scale': info['scale'], 'frames': registration,
            'atlas': atlas_info, 'preview': preview,
        })
    manifest['scaleReview'] = SHARED['png'](HERE / 'scale-review.png', review_board(rear, front), check)
    payload = (json.dumps(manifest, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
    SHARED['write'](HERE / 'manifest.json', payload, check)
    print('Verified 2 RGBA atlases / 14 distinct states / 2 APNGs / 8 preview clips')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='compare rebuilt bytes with the files on disk')
    build(parser.parse_args().check)
