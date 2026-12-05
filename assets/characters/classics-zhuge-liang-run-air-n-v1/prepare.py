"""Export and replay Zhuge Liang's north-facing running in-betweens."""

import argparse
from io import BytesIO
import json
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageFont, ImageSequence


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SHARED_PATH = HERE.parent / 'classics-hurt-directions-v1' / 'prepare.py'
SHARED = runpy.run_path(str(SHARED_PATH))
ORIGINAL = HERE.parent / 'classics-zhuge-liang-run-v1'
MOTION_REF = HERE.parent / 'classics-lin-chong-s-n-air-phases-v1'
MASTER = HERE / 'master-v1.png'
GROUND_FILES = (ORIGINAL / 'run-n-01.png', ORIGINAL / 'run-n-02.png')
INPUTS = (*GROUND_FILES, MOTION_REF / 'n-air-a.png', MOTION_REF / 'n-air-b.png')
PROOF_POINTS = ('screenLeftSole', 'screenRightSole', 'fanGrip')
SIZE, PIVOT = SHARED['SIZE'], SHARED['ANCHOR']
SCALE = 0.257
TIMINGS = (90, 70, 90, 70)
RESAMPLE = Image.Resampling.LANCZOS
REGISTRATION = (
    ('n-air-a', 460, 11, ((402, 653), (506, 765), (329, 417)), 'right'),
    ('n-air-b', 430, 12, ((362, 765), (476, 627), (302, 417)), 'left'),
)


def hash_entry(path):
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': SHARED['sha'](path.read_bytes())}


def proof():
    sidecar = MASTER.with_name(MASTER.name + '.generation.json')
    result = json.loads(sidecar.read_bytes())
    refs = SHARED['validate_master'](MASTER, result['sha256'])
    params = json.loads((ROOT / result['submission']['file']).read_bytes())['input']
    if refs != [hash_entry(p) for p in INPUTS] or params['transparent_background'] is not True:
        raise ValueError('Wrong attachments or transparency in source generation')
    actual = []
    for item, path in zip(refs, params['referenced_image_paths'], strict=True):
        if not path.replace('\\', '/').endswith('/' + item['file']):
            raise ValueError(f'Unexpected submitted file: {path}')
        actual.append({**item, 'actualInputAbsolutePath': path})
    return {**hash_entry(MASTER), 'generationRecord': hash_entry(sidecar), 'actualInputs': actual}


def load_frame(path):
    with Image.open(path) as raw:
        if raw.mode != 'RGBA' or raw.size != (SIZE, SIZE) or raw.getchannel('A').getextrema() != (0, 255):
            raise ValueError(f'Unexpected grounding frame format: {path}')
        return raw.copy()


def register(raw, rect, align, clearance, points, lower_side):
    cell = raw.crop(rect)
    visible = cell.getchannel('A').point(lambda value: value if value >= 8 else 0)
    box = visible.getbbox()
    if not box or min(box[0], box[1], cell.width-box[2], cell.height-box[3]) < 12:
        raise ValueError('Visible paint too near the edge of the source cell')
    cell.putalpha(visible)
    cropped = cell.crop(box)
    scaled = cropped.resize(tuple(round(dimension*SCALE) for dimension in cropped.size), RESAMPLE)
    x = PIVOT[0] - round((align-box[0])*SCALE)
    y = PIVOT[1] - clearance - scaled.height
    sprite = Image.new('RGBA', (SIZE, SIZE))
    sprite.paste(scaled, (x, y))
    output = sprite.getchannel('A')
    bounds = output.point(lambda n: 255 if n >= 16 else 0).getbbox()
    real_clearance = PIVOT[1] - bounds[3]
    if output.getextrema()[0] != 0 or output.getextrema()[1] < 250 or not 5 <= real_clearance <= 14:
        raise ValueError('The actual lower boot should be 5–14px above the common ground')
    if output.histogram()[8:] != scaled.getchannel('A').histogram()[8:]:
        raise ValueError('Visible paint was clipped during ground registration')
    landmarks = {name: (x+round((cx-box[0])*SCALE), y+round((cy-box[1])*SCALE))
                 for name, (cx, cy) in zip(PROOF_POINTS, points, strict=True)}
    for name, (px, py) in landmarks.items():
        if output.crop((px-2, py-2, px+3, py+3)).getextrema()[1] < 192:
            raise ValueError(f'{name} does not touch visible art')
    left, right, grip = landmarks.values()
    low, high = (right, left) if lower_side == 'right' else (left, right)
    if not left[0] < right[0] or low[1] - high[1] < 12 or not 5 <= PIVOT[1] - low[1] <= 14:
        raise ValueError('Expected readable opposing stride and both feet clear of the ground')
    if grip[0] >= PIVOT[0]:
        raise ValueError('The fan should remain on screen left in the back view')
    return sprite, {'sourceCellLTRB': rect, 'sourceAlpha8BoundsLTRB': box, 'sourceFrameCenterX': align,
                    'cropPlacementTopLeftPx': (x, y), 'frameAlpha16BoundsLTRB': bounds,
                    'lowestSoleClearancePxAtAlpha16': real_clearance, 'lowerSoleScreenSide': lower_side,
                    'sourceCellLandmarks': dict(zip(PROOF_POINTS, points, strict=True)),
                    'frameTopLeftLandmarks': landmarks, 'landmarkOffsetsFromGroundXY': {
                        name: (px-PIVOT[0], py-PIVOT[1]) for name, (px, py) in landmarks.items()}}


def animation(frames):
    data = BytesIO()
    frames[0].save(data, format='PNG', save_all=True, append_images=frames[1:], duration=TIMINGS,
                   loop=0, disposal=0, blend=0, optimize=True)
    content = data.getvalue()
    with Image.open(BytesIO(content)) as replay:
        if replay.n_frames != len(frames) or replay.info['loop'] != 0:
            raise ValueError('Expected four looping phases')
        for observed, expected, delay in zip(ImageSequence.Iterator(replay), frames, TIMINGS, strict=True):
            if observed.convert('RGBA').tobytes() != expected.tobytes() or observed.info['duration'] != delay:
                raise ValueError('The preview changed source pixels or frame duration')
    return content


def review(frames):
    board = Image.new('RGBA', (666, 341), '#244639')
    draw = ImageDraw.Draw(board)
    font = ImageFont.load_default(size=13)
    labels = ('Ground 01', 'Air A', 'Ground 02', 'Air B')
    for index, (label, art) in enumerate(zip(labels, frames, strict=True)):
        center = 126+index*146
        draw.text((center, 10), label, fill='#f1e5be', anchor='mt', font=font)
        for side, y, fg in ((120, 29, '#e4d4a9'), (64, 169, '#355142'), (32, 265, '#355142')):
            if index == 0 and side == 64:
                draw.rectangle((0, 157, 665, 340), fill='#f4e5c1')
            if index == 0:
                draw.text((12, y+side//2), f'{side}px', fill=fg, font=font)
            x = center-side//2
            line = y+round(PIVOT[1]*side/SIZE)
            draw.line((x, line, x+side, line), fill=fg)
            board.alpha_composite(art.resize((side, side), RESAMPLE), (x, y))
    return SHARED['png'](board.convert('RGB'))


def build(check):
    write, png = SHARED['write'], SHARED['png']
    source = proof()
    atlas = Image.new('RGBA', (2*SIZE, SIZE))
    frames, entries = [], []
    with Image.open(MASTER) as raw:
        if raw.size != (1774, 887) or raw.mode != 'RGBA' or raw.getchannel('A').getextrema() != (0, 255):
            raise ValueError('Expected the original 2×1 transparent source')
        for i, (slug, align, clearance, points, lower_side) in enumerate(REGISTRATION):
            x = i*887
            frame, item = register(raw, (x, 0, x+887, 887), align, clearance, points, lower_side)
            frames.append(frame)
            rect = (i*SIZE, 0, SIZE, SIZE)
            atlas.paste(frame, rect[:2])
            entries.append({**write(HERE / f'{slug}.png', png(frame), check), 'phase': slug,
                            'atlasRectXYWH': rect, **item})
    atlas_path = HERE / 'run-air-n-atlas.png'
    exported_atlas = write(atlas_path, png(atlas), check)
    with Image.open(atlas_path) as restored:
        for frame, item in zip(frames, entries, strict=True):
            x, y, w, h = item['atlasRectXYWH']
            if restored.crop((x, y, x+w, y+h)).tobytes() != frame.tobytes():
                raise ValueError('Atlas slice does not reproduce the corresponding PNG')
    grounds = tuple(load_frame(path) for path in GROUND_FILES)
    replay = (grounds[0], frames[0], grounds[1], frames[1])
    if len({art.tobytes() for art in replay}) != len(replay):
        raise ValueError('All phases must be distinct')
    seams = tuple(hash_entry(path) for path in GROUND_FILES)
    manifest = {
        'schemaVersion': 1, 'identity': 'zhuge-liang', 'direction': 'N', 'phase': 'run airborne',
        'canvasWH': (SIZE, SIZE), 'anchorTopLeftPx': PIVOT, 'anchorBottomLeftNormalized': (.5, .125), 'sourceScale': SCALE,
        'source': source, 'buildDependencies': [hash_entry(SHARED_PATH)], 'frames': entries,
        'atlas': {**exported_atlas, 'size': (2*SIZE, SIZE)},
        'preview': {'seamInputs': seams, 'orderedFrames': (seams[0], entries[0], seams[1], entries[1]),
                    'frameDurationMs': TIMINGS, 'durationMs': sum(TIMINGS), 'loop': True,
                    'animation': write(HERE / 'run-n-loop.apng', animation(replay), check),
                    'contact': write(HERE / 'run-n-scale-preview.png', review(replay), check)},
        'userVisualAccepted': False, 'runtimeVerified': False,
    }
    write(HERE / 'manifest.json', (json.dumps(manifest, ensure_ascii=False, indent=2) + '\n').encode(), check)
    print('2 north-facing RGBA air poses, opposing boots, exact 512x256 atlas and 320ms 4-phase loop')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    build(parser.parse_args().check)
