"""Export and verify the original terracotta jar imp state artwork."""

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
MASTER = HERE / 'master-v1.png'
RECEIPT = HERE / 'master-v1.png.generation.json'
ORIGINAL = ROOT / 'assets/maps/exploration/creatures/30005-master-v1.png'
WALK_REF = HERE.parent / 'spring-festival-normal-animation-v1/walk-02.png'
BUMP_REF = HERE.parent / 'spring-festival-normal-bump-v1/bump-02.png'
SIDE, GROUND = 384, (192, 361)
RESAMPLE = Image.Resampling.LANCZOS
POSES = ('idle', 'walk-a', 'walk-b', 'brace', 'bump', 'hurt', 'defeat')
CLIPS = (
    ('idle-static', ('idle',), (0,), False),
    ('walk-preview', ('walk-a', 'walk-b'), (140, 140), True),
    ('bump-preview', ('idle', 'brace', 'bump', 'idle'), (95, 120, 95, 145), False),
    ('hurt-preview', ('idle', 'hurt', 'idle'), (85, 130, 150), False),
    ('defeat-preview', ('idle', 'hurt', 'defeat'), (80, 125, 250), False),
)


def evidence(path):
    return SHARED['identify'](path, path.read_bytes())


def source_record():
    receipt = json.loads(RECEIPT.read_text(encoding='utf-8-sig'))
    master = evidence(MASTER)
    references = [evidence(path) for path in (ORIGINAL, WALK_REF, BUMP_REF)]
    if master['sha256'] != receipt['sha256'] or receipt['references'] != [item['file'] for item in references]:
        raise ValueError('Creature art provenance differs from the actual request')
    return {**master, 'references': references, 'receipt': evidence(RECEIPT),
            'prompt': evidence(HERE / 'prompt-v1.txt')}


def register(raw, point, scale, pose):
    if raw.mode != 'RGBA':
        raise ValueError(f'The source is missing the original alpha channel: {pose}')
    alpha = raw.getchannel('A').point(lambda value: value if value >= 12 else 0)
    source_bounds = alpha.getbbox()
    if not source_bounds or min(source_bounds[0], source_bounds[1], raw.width - source_bounds[2],
                                raw.height - source_bounds[3]) < 16:
        raise ValueError(f'The source art reaches the cell edge: {pose}: {source_bounds}')
    x, y = point
    if y - source_bounds[3] not in range(-4, 5) or not source_bounds[0] <= x < source_bounds[2]:
        raise ValueError(f'Ground point disagrees with the source silhouette: {pose}')
    raw.putalpha(alpha)
    patch = raw.resize(tuple(round(side * scale) for side in raw.size), RESAMPLE)
    origin = tuple(target - round(value * scale) for target, value in zip(GROUND, point, strict=True))
    frame = Image.new('RGBA', (SIDE, SIDE))
    frame.paste(patch, origin)
    drawn = frame.getchannel('A')
    if drawn.histogram()[16:] != patch.getchannel('A').histogram()[16:]:
        raise ValueError(f'Visible pixels are clipped at the destination: {pose}')
    bounds = drawn.point(lambda value: 255 if value >= 16 else 0).getbbox()
    if not bounds or min(bounds[0], bounds[1], SIDE-bounds[2], SIDE-bounds[3]) < 8 or abs(bounds[3]-GROUND[1]) > 4:
        raise ValueError(f'Ground or canvas check failed: {pose}: {bounds}')
    ink = sum(drawn.resize((64, 64), RESAMPLE).histogram()[32:])
    if ink < 80:
        raise ValueError(f'Creature is not discernible at 64 px: {pose}')
    return frame, {'sourceBoundsLTRB': source_bounds, 'sourceGroundXY': point,
                   'visibleBoundsLTRB': bounds, 'visiblePixelsAt64Px': ink, 'sourceScale': scale}


def motion(name, frames, durations, loop, check):
    buffer = BytesIO()
    frames[0].save(buffer, 'PNG', save_all=True, append_images=frames[1:],
                   duration=durations, loop=0 if loop else 1, blend=0, disposal=0)
    data = buffer.getvalue()
    with Image.open(BytesIO(data)) as decoded:
        if decoded.n_frames != len(frames) or decoded.info.get('loop') != (0 if loop else 1):
            raise ValueError(f'Invalid loop or frame count in {name}')
        for index, (frame, duration) in enumerate(zip(frames, durations, strict=True)):
            decoded.seek(index)
            if decoded.tobytes() != frame.tobytes() or decoded.info.get('duration') != duration:
                raise ValueError(f'APNG altered the timing or pixels in {name} frame {index}')
    return SHARED['write'](HERE / f'{name}.apng', data, check)


def diagnostic(frames):
    board = Image.new('RGBA', (868, 234), '#24473e')
    text = ImageDraw.Draw(board)
    font = ImageFont.load_default(size=13)
    text.rectangle((0, 146, 867, 233), fill='#f1dfb9')
    for index, (name, frame) in enumerate(frames.items()):
        x = 62 + 122 * index
        text.text((x, 15), name, font=font, fill='#fbebc8', anchor='mm')
        for size, y, line in ((108, 32, '#648174'), (64, 156, '#baa883')):
            left = x - size // 2
            baseline = y + round(size * GROUND[1] / SIDE)
            text.line((left, baseline, left+size, baseline), fill=line)
            board.alpha_composite(frame.resize((size, size), RESAMPLE), (left, y))
    return board.convert('RGB')


def build(check):
    sources = source_record()
    registration = json.loads((HERE / 'registration.json').read_bytes())
    frames, records = {}, []
    atlas = Image.new('RGBA', (SIDE * 4, SIDE * 2))
    with Image.open(MASTER) as sheet, Image.open(ORIGINAL) as idle:
        if sheet.mode != 'RGBA' or sheet.width * 2 != sheet.height * 3:
            raise ValueError(f'Expected original true-alpha 3×2 art sheet: {sheet.size}')
        w, h = sheet.width // 3, sheet.height // 2
        for index, pose in enumerate(POSES):
            if index == 0:
                source = idle.copy()
                crop = (0, 0, idle.width, idle.height)
                master_record = evidence(ORIGINAL)
            else:
                x, y = (index-1) % 3 * w, (index-1) // 3 * h
                crop = (x, y, x+w, y+h)
                source = sheet.crop(crop)
                master_record = {'file': sources['file'], 'sha256': sources['sha256']}
            params = registration[pose]
            frame, data = register(source, params['groundXY'], params['scale'], pose)
            x, y = index % 4 * SIDE, index // 4 * SIDE
            atlas.paste(frame, (x, y))
            frames[pose] = frame
            records.append({**SHARED['png'](HERE / f'{pose}.png', frame, check), **data,
                            'state': pose, 'source': master_record, 'sourceRegionLTRB': crop,
                            'atlasRectXYWH': (x, y, SIDE, SIDE)})
    if len({frame['sha256'] for frame in records}) != len(POSES):
        raise ValueError('Two distinct monster states reuse the same pixels')
    atlas_path = HERE / 'states-atlas.png'
    atlas_record = SHARED['png'](atlas_path, atlas, check)
    with Image.open(atlas_path) as decoded:
        for record in records:
            x, y, w, h = record['atlasRectXYWH']
            if decoded.crop((x, y, x+w, y+h)).tobytes() != frames[record['state']].tobytes():
                raise ValueError('Atlas is not pixel-exact')
    clips = [{'id': name, 'poses': names, 'timesMs': times, 'loop': loop,
              'preview': motion(name, [frames[pose] for pose in names], times, loop, check) if len(names) > 1 else None}
             for name, names, times, loop in CLIPS]
    manifest = {'schemaVersion': 1, 'projectArtworkId': 30005, 'groundAnchorTopLeftPx': GROUND,
                'source': sources, 'frames': records, 'atlas': atlas_record,
                'buildDependencies': [evidence(WRITER)], 'clips': clips,
                'scalePreview': SHARED['png'](HERE/'scale-preview.png', diagnostic(frames), check),
                'nativePlaybackVerified': False, 'userVisualAccepted': False}
    SHARED['write'](HERE/'manifest.json', (json.dumps(manifest, indent=2) + '\n').encode(), check)
    print('Seven RGBA state sprites, fixed sprite ground, 64 px silhouettes, exact atlas and four previews')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    build(parser.parse_args().check)
