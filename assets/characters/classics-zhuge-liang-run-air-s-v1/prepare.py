"""Register Zhuge Liang's two facing-camera airborne frames and replay the four-phase stride."""

import argparse
from io import BytesIO
import json
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageFont, ImageSequence


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
EXPORTER = HERE.parent/'classics-sun-wukong-s-n-air-phases-v1'/'prepare.py'
SHARED = runpy.run_path(str(EXPORTER))
CONTACTS = HERE.parent/'classics-zhuge-liang-run-v1'
GUIDE = HERE.parent/'classics-zhao-yun-s-n-air-phases-v1'
MASTER = HERE/'master-v1.png'
SIZE, GROUND = SHARED['SIZE'], SHARED['GROUND']
TIMING = (90, 70, 90, 70)
REGISTRATION = (
    ('s-air-a', 0.25, 458, (512, 720), (354, 645), (550, 493)),
    ('s-air-b', 0.235, 431, (376, 763), (496, 655), (529, 496)),
)


def evidence(path):
    return SHARED['describe'](path, path.read_bytes())


def alpha_box(sprite):
    alpha = sprite.getchannel('A')
    if alpha.getextrema() != (0, 255):
        raise ValueError('Expected opaque paint and transparent pixels')
    return alpha.point(lambda value: 255 if value >= 16 else 0).getbbox()


def frame_points(source, box, scale, hip, low, rear, grip):
    cell = source.crop(box).getchannel('A')
    for mark in (low, rear, grip):
        if cell.getpixel(mark) < 192:
            raise ValueError(f'Visible source landmark missed its paint: {mark}')
    frame, lead_sole, bounds = SHARED['pose'](
        source, box, {'hipAxisX': hip, 'boot': low, 'bootTargetY': 212}, scale)
    lift = GROUND[1]-bounds[3]
    if not 5 <= lift <= 14:
        raise ValueError(f'Frame needs visible ground clearance, got {lift}')
    offset = GROUND[0]-round(hip*scale), lead_sole[1]-round(low[1]*scale)
    other_sole, fan = [tuple(axis+round(n*scale) for axis, n in zip(offset, point, strict=True))
                       for point in (rear, grip)]
    if frame.getchannel('A').getpixel(fan) < 192:
        raise ValueError('Transferred fan point is outside the painted hand')
    return frame, {'sourceRectLTRB': box, 'sourceScale': scale, 'sourceHipAxisX': hip,
                   'sourceLandmarks': {'leadSole': low, 'rearSole': rear, 'fanGrip': grip},
                   'leadSoleTopLeftPx': lead_sole, 'rearSoleTopLeftPx': other_sole,
                   'fanGripTopLeftPx': fan, 'visibleBottomGapPx': lift, 'visibleLTRB': bounds}


def four_phase_apng(frames):
    data = BytesIO()
    frames[0].save(data, 'PNG', save_all=True, append_images=frames[1:], duration=TIMING,
                   loop=0, disposal=0, blend=0, optimize=True)
    payload = data.getvalue()
    with Image.open(BytesIO(payload)) as decoded:
        if decoded.info['loop'] != 0:
            raise ValueError('The running preview must loop')
        for wanted, got, delay in zip(frames, ImageSequence.Iterator(decoded), TIMING, strict=True):
            if wanted.tobytes() != got.tobytes() or got.info['duration'] != delay:
                raise ValueError('APNG changed the image or phase time')
    return payload


def preview(frames):
    panel = Image.new('RGBA', (510, 197), '#25473b')
    draw = ImageDraw.Draw(panel)
    font = ImageFont.load_default(size=13)
    headings = ('Contact A', 'Air A', 'Contact B', 'Air B')
    for i, (label, sprite) in enumerate(zip(headings, frames, strict=True)):
        column = 126*i
        draw.text((column+64, 8), label, fill='#ffefcb', font=font, anchor='mt')
        for size, y in ((124, 27), (40, 151)):
            x = column+64-size//2
            ground = y+round(size*GROUND[1]/SIZE)
            draw.line((x, ground, x+size-1, ground), fill='#7a9185')
            panel.alpha_composite(sprite.resize((size, size), Image.Resampling.LANCZOS), (x, y))
    return panel.convert('RGB')


def build(check):
    source, actual = SHARED['provenance'](MASTER)
    contacts = [CONTACTS/'run-s-01.png', CONTACTS/'run-s-02.png']
    guides = [GUIDE/'s-air-a.png', GUIDE/'s-air-b.png']
    declared = [evidence(path) for path in [*contacts, *guides]]
    if [{key: item[key] for key in ('file', 'sha256')} for item in actual] != declared:
        raise ValueError('The recorded reference list changed')
    previous = []
    for path in contacts:
        with Image.open(path) as contact:
            if contact.mode != 'RGBA' or contact.size != (SIZE, SIZE) or not 222 <= alpha_box(contact)[3] <= 226:
                raise ValueError('Expected a published grounded RGBA contact frame')
            previous.append(contact.copy())
    atlas = Image.new('RGBA', (2*SIZE, SIZE))
    entries, new = [], []
    with Image.open(MASTER) as original:
        if original.mode != 'RGBA' or original.size != (1774, 887):
            raise ValueError('Expected the exact original two-cell transparent sheet')
        for idx, (name, scale, hip, low, rear, grip) in enumerate(REGISTRATION):
            rect = (idx*887, 0, (idx+1)*887, 887)
            frame, marks = frame_points(original, rect, scale, hip, low, rear, grip)
            atlas.paste(frame, (idx*SIZE, 0))
            entries.append({**SHARED['png'](HERE/f'{name}.png', frame, check), **marks,
                            'leadOnScreen': ('right', 'left')[idx], 'contact': False,
                            'atlasRectXYWH': (idx*SIZE, 0, SIZE, SIZE)})
            new.append(frame)
    a, b = (entry['leadSoleTopLeftPx'][0] for entry in entries)
    if not b < GROUND[0] < a:
        raise ValueError('The visible leading boot must switch sides')
    atlas_file = HERE/'run-air-atlas.png'
    atlas_record = SHARED['png'](atlas_file, atlas, check)
    with Image.open(atlas_file) as decoded:
        for idx, frame in enumerate(new):
            if decoded.crop((idx*SIZE, 0, (idx+1)*SIZE, SIZE)).tobytes() != frame.tobytes():
                raise ValueError('Atlas re-cut changed the standalone frames')
    sequence = previous[0], new[0], previous[1], new[1]
    record = {
        'schemaVersion': 1, 'identity': 'zhuge-liang', 'direction': 'S', 'source': source,
        'actualInputs': actual, 'groundAnchorTopLeftPx': GROUND, 'anchorBottomLeftNormalized': (0.5, 0.125),
        'frames': entries, 'atlas': {**atlas_record, 'size': atlas.size},
        'buildDependencies': [evidence(EXPORTER)],
        'preview': {'seamInputs': declared[:2], 'frameTimesMs': TIMING,
                    'sequence': [declared[0], entries[0], declared[1], entries[1]],
                    'animation': SHARED['write'](HERE/'s-run-loop.apng', four_phase_apng(sequence), check),
                    'contact': SHARED['png'](HERE/'run-cycle-preview.png', preview(sequence), check)},
        'userVisualAccepted': False,
    }
    SHARED['write'](HERE/'manifest.json', (json.dumps(record, indent=2)+'\n').encode(), check)
    gaps = [entry['visibleBottomGapPx'] for entry in entries]
    print(f'Zhuge Liang S: 2 RGBA airborne phases, swapped lead boots, floor gaps {gaps} px and 4-frame APNG')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    build(parser.parse_args().check)
