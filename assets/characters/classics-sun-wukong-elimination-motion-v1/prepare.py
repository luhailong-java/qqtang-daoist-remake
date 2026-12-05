"""Export Sun Wukong's four crouching in-betweens and replay each complete seam."""

import argparse
from io import BytesIO
import json
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageFont, ImageSequence


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
NORMALIZER = HERE.parent / 'classics-hurt-directions-v1' / 'prepare.py'
SHARED = runpy.run_path(str(NORMALIZER))
STANDING = HERE.parent / 'classics-independent-battle-v1' / 'sun-wukong'
ELIMINATED = HERE.parent / 'classics-sun-wukong-eliminated-v1'
SOURCE = HERE / 'master-v2.png'
REJECTED = HERE / 'master-v1.png'
SIZE, GROUND = SHARED['SIZE'], SHARED['ANCHOR']
SCALE = 0.309
PREVIEW_MS = (150, 125, 280)
# Directions are register points in each original cell, before resampling.
REGISTRATION = (
    ('e', (348, 564), ((259, 555), (422, 550)), (279, 431)),
    ('n', (309, 560), ((214, 550), (410, 551)), (208, 430)),
    ('w', (323, 529), ((275, 514), (418, 517)), (230, 400)),
    ('s', (317, 529), ((227, 517), (420, 518)), (206, 400)),
)


def evidence(path):
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': SHARED['sha'](path.read_bytes())}


def load_export(file):
    with Image.open(file) as image:
        if image.mode != 'RGBA' or image.size != (SIZE, SIZE):
            raise ValueError(f'Expected a 256-pixel square RGBA endpoint: {file}')
        return image.copy()


def outline(image):
    alpha = image.getchannel('A')
    if alpha.getextrema() != (0, 255):
        raise ValueError('Expected real transparent and opaque pixels')
    return alpha.point(lambda value: 255 if value >= 16 else 0).getbbox()


def source_evidence(path):
    record = path.with_name(path.name + '.generation.json')
    metadata = json.loads(record.read_bytes())
    refs = SHARED['validate_master'](path, metadata['sha256'])
    return {**evidence(path), 'generationRecord': evidence(record), 'inputs': refs}


def animation(frames):
    buffer = BytesIO()
    frames[0].save(buffer, 'PNG', save_all=True, append_images=frames[1:], loop=0, blend=0,
                   disposal=0, duration=PREVIEW_MS, optimize=True)
    content = buffer.getvalue()
    with Image.open(BytesIO(content)) as decoded:
        for expected, actual, ms in zip(frames, ImageSequence.Iterator(decoded), PREVIEW_MS, strict=True):
            if expected.tobytes() != actual.tobytes() or actual.info['duration'] != ms:
                raise ValueError('The APNG altered a reference frame or the review cadence')
    return content


def draw_row(panel, index, direction, frames):
    y = 31 + 142*index
    draw = ImageDraw.Draw(panel)
    draw.text((24, y+63), direction.upper(), font=ImageFont.load_default(size=15), fill='#fbe9bf')
    for col, frame in enumerate(frames):
        x = 64 + 148*col
        ground_y = y + round(136*GROUND[1]/SIZE)
        draw.line((x-1, ground_y, x+137, ground_y), fill='#789785')
        thumb = frame.resize((136, 136), Image.Resampling.LANCZOS)
        panel.paste(thumb, (x, y), thumb.getchannel('A'))


def register(cell, pivot, boots, grip):
    alpha = cell.getchannel('A')
    for x, y in boots:
        if alpha.crop((x-7, y-7, x+8, y+4)).getextrema()[1] < 192:
            raise ValueError(f'Source boot is outside the registered support area: {(x, y)}')
    if alpha.getpixel(grip) < 192:
        raise ValueError('Staff point misses the visible holding hand')
    frame, source_bounds, actual_bounds = SHARED['normalize'](cell, pivot, boots[0], SCALE)
    dx, dy = [target-round(source*SCALE) for target, source in zip(GROUND, pivot, strict=True)]
    positions = [tuple(offset+round(value*SCALE) for offset, value in zip((dx, dy), point, strict=True))
                 for point in (*boots, grip)]
    return frame, source_bounds, actual_bounds, positions


def build(check):
    write = SHARED['write']
    start_paths = [STANDING / f'{direction}.png' for direction, *_ in REGISTRATION]
    finish_paths = [ELIMINATED / f'eliminated-{direction}.png' for direction, *_ in REGISTRATION]
    endpoints = [evidence(path) for pair in zip(start_paths, finish_paths, strict=True) for path in pair]
    source = source_evidence(SOURCE)
    retired = source_evidence(REJECTED)
    final_refs = [endpoints[index] for index in (0, 3, 4, 7)] + [evidence(ELIMINATED/'master-v1.png')]
    if source['inputs'] != final_refs or retired['inputs']:
        raise ValueError('Generation inputs differ from the documented actual attachments')
    panel = Image.new('RGB', (514, 603), '#24453b')
    caption = ImageDraw.Draw(panel)
    for col, heading in enumerate(('Existing stand', 'New crouch', 'Existing finish')):
        caption.text((130+148*col, 8), heading, font=ImageFont.load_default(size=14), fill='#fbe9bf', anchor='mt')
    atlas = Image.new('RGBA', (2*SIZE, 2*SIZE))
    exports, previews, rendered = [], [], []
    with Image.open(SOURCE) as master:
        if master.mode != 'RGBA' or master.size != (1312, 1199):
            raise ValueError('Expected the unchanged painted two-by-two RGBA sheet')
        for index, (direction, pivot, boots, grip) in enumerate(REGISTRATION):
            col, row = index % 2, index // 2
            left, top = col*656, row*600
            region = (left, top, left+656, min(top+600, master.height))
            start = load_export(start_paths[index])
            end = load_export(finish_paths[index])
            frame, source_bounds, bounds, (near, far, staff) = register(master.crop(region), pivot, boots, grip)
            # The hat sits lower than standing and above the fixed kneeling endpoint.
            tops = (outline(start)[1], bounds[1], outline(end)[1])
            if not tops[0]+8 <= tops[1] <= tops[2]-8 or not 223 <= bounds[3] <= 225:
                raise ValueError(f'A visible crouch phase or the shared floor is missing: {direction}')
            x, y = col*SIZE, row*SIZE
            atlas.paste(frame, (x, y))
            asset = write(HERE/f'crouch-{direction}.png', SHARED['png'](frame), check)
            exports.append({**asset, 'direction': direction.upper(), 'sheetRectTopLeftPx': (x, y, SIZE, SIZE),
                            'sourceCellLTRB': region, 'sourceAlpha8BoundsLTRB': source_bounds,
                            'sourcePivotXY': pivot, 'sourceBootsXY': boots, 'sourceStaffXY': grip,
                            'visibleBoundsLTRB': bounds, 'bootSupportsXY': (near, far), 'staffGripXY': staff,
                            'threePhaseSilhouetteTopsY': tops})
            rendered.append(frame.tobytes())
            frames = (start, frame, end)
            draw_row(panel, index, direction, frames)
            preview = write(HERE/f'{direction}-preview.apng', animation(frames), check)
            previews.append({**preview, 'direction': direction.upper(),
                             'orderedFrames': (endpoints[2*index], asset, endpoints[2*index+1])})
    if len(set(rendered)) != len(REGISTRATION):
        raise ValueError('Two direction sprites are identical')
    packed = SHARED['png'](atlas)
    with Image.open(BytesIO(packed)) as decoded:
        for export, expected in zip(exports, rendered, strict=True):
            x, y, width, height = export['sheetRectTopLeftPx']
            if decoded.crop((x, y, x+width, y+height)).tobytes() != expected:
                raise ValueError(f'Atlas changed {export["direction"]}')
    manifest = {
        'schemaVersion': 1, 'identity': 'sun-wukong', 'action': 'eliminated', 'canvasWH': (SIZE, SIZE),
        'anchorTopLeftPx': GROUND, 'anchorBottomLeftNormalized': (0.5, 0.125), 'scale': SCALE,
        'source': source,
        'rejectedSource': {**retired, 'reason': 'No tool attachments were recorded, and palette and staff deviated'},
        'buildDependencies': [evidence(NORMALIZER)], 'frames': exports,
        'atlas': {**write(HERE/'crouch-atlas.png', packed, check), 'size': (512, 512)},
        'preview': {'seamInputs': endpoints, 'frameTimesMs': PREVIEW_MS, 'clips': previews,
                    'contact': write(HERE/'motion-contact.png', SHARED['png'](panel), check)},
        'userVisualAccepted': False,
    }
    write(HERE/'manifest.json', (json.dumps(manifest, indent=2)+'\n').encode(), check)
    print('Sun Wukong: 4 true-alpha crouch frames, exact atlas cuts and 4 three-phase APNG replays')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    build(parser.parse_args().check)
