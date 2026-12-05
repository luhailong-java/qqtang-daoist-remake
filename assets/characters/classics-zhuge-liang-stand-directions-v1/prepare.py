"""Export the original Zhuge Liang standing turnaround on the common battle pivot."""

import argparse
from io import BytesIO
import json
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageFont


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
NORMALIZER = HERE.parent / 'classics-hurt-directions-v1' / 'prepare.py'
SHARED = runpy.run_path(str(NORMALIZER))
SIZE, GROUND = SHARED['SIZE'], SHARED['ANCHOR']
SCALE = 0.314
MASTER = HERE / 'master-v1.png'
REFERENCE_ROOT = HERE.parent / 'classics-independent-battle-v1' / 'zhao-yun'
SOURCE_DIRECTIONS = (
    ('e', (320, 580), (319, 578), (413, 351)),
    ('n', (316, 578), (266, 576), None),
    ('w', (302, 580), (310, 578), (216, 345)),
    ('s', (307, 578), (248, 576), (375, 345)),
)


def evidence(path):
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': SHARED['sha'](path.read_bytes())}


def build(check):
    write = SHARED['write']
    record = MASTER.with_name(MASTER.name + '.generation.json')
    source_record = json.loads(record.read_bytes())
    refs = SHARED['validate_master'](MASTER, source_record['sha256'])
    design = HERE.parent / 'classics-masters-v1' / 'zhuge-liang' / 'master-v1.png'
    actual_inputs = [evidence(design), *(evidence(REFERENCE_ROOT / f'{direction}.png')
                     for direction, *_ in SOURCE_DIRECTIONS)]
    if refs != actual_inputs:
        raise ValueError('Zhuge Liang master or direction guide does not match the submission')
    atlas = Image.new('RGBA', (2*SIZE, 2*SIZE))
    panel = Image.new('RGB', (640, 258), '#24463b')
    draw = ImageDraw.Draw(panel)
    font = ImageFont.load_default(size=15)
    exports, originals = [], []
    with Image.open(MASTER) as original:
        if original.mode != 'RGBA' or original.size != (1254, 1254):
            raise ValueError('Expected a square 1254-pixel true-alpha source sheet')
        for index, (direction, align, boot, fan) in enumerate(SOURCE_DIRECTIONS):
            column, row = index % 2, index // 2
            left, top = column*627, row*627
            region = (left, top, left+627, top+627)
            cell = original.crop(region)
            frame, silhouette, content = SHARED['normalize'](cell, align, boot, SCALE)
            if not 49 <= content[1] <= 53 or not 222 <= content[3] <= 226:
                raise ValueError(f'Direction changed the shared body scale or baseline: {direction} {content}')
            grip = None
            if fan is not None:
                px, py = fan
                if cell.getchannel('A').getpixel(fan) < 192:
                    raise ValueError(f'Fan pivot is outside the visible grip: {direction}')
                grip = (GROUND[0] + round(px*SCALE) - round(align[0]*SCALE),
                        GROUND[1] + round(py*SCALE) - round(align[1]*SCALE))
            x, y = column*SIZE, row*SIZE
            atlas.paste(frame, (x, y))
            output = write(HERE / f'{direction}.png', SHARED['png'](frame), check)
            exports.append({**output, 'direction': direction.upper(), 'sourceCellLTRB': region,
                            'sourceAlpha8BoundsLTRB': silhouette, 'sourceAlignmentXY': align,
                            'sourceBootXY': boot, 'sourceFanGripXY': fan, 'fanGripTopLeftPx': grip,
                            'alpha16BoundsLTRB': content, 'sheetRectTopLeftPx': (x, y, SIZE, SIZE)})
            originals.append(frame.tobytes())
            for side, preview_y in ((132, 23), (40, 173)):
                thumb = frame.resize((side, side), Image.Resampling.LANCZOS)
                preview_x = index*160 + (160 - side)//2
                line_y = preview_y + round(side*GROUND[1]/SIZE)
                draw.line((preview_x-3, line_y, preview_x+side+3, line_y), fill='#7b9a84')
                panel.paste(thumb, (preview_x, preview_y), thumb.getchannel('A'))
            draw.text((index*160+80, 235), direction.upper(), fill='#fae9bf', font=font, anchor='mt')
    if len(set(originals)) != len(exports):
        raise ValueError('A direction was duplicated')
    atlas_bytes = SHARED['png'](atlas)
    with Image.open(BytesIO(atlas_bytes)) as decoded:
        for entry, frame in zip(exports, originals, strict=True):
            x, y, width, height = entry['sheetRectTopLeftPx']
            if decoded.crop((x, y, x+width, y+height)).tobytes() != frame:
                raise ValueError(f'Atlas differs for {entry["direction"]}')
    manifest = {
        'schemaVersion': 1, 'identity': 'zhuge-liang', 'action': 'stand', 'canvasWH': (SIZE, SIZE),
        'anchorTopLeftPx': GROUND, 'anchorBottomLeftNormalized': (0.5, 0.125), 'scale': SCALE,
        'source': {**evidence(MASTER), 'generationRecord': evidence(record), 'actualInputs': refs},
        'buildDependencies': [evidence(NORMALIZER)], 'frames': exports,
        'atlas': {**write(HERE / 'stand-atlas.png', atlas_bytes, check), 'size': (512, 512)},
        'preview': write(HERE / 'direction-preview.png', SHARED['png'](panel), check),
        'userVisualAccepted': False,
    }
    write(HERE / 'manifest.json', (json.dumps(manifest, indent=2) + '\n').encode(), check)
    print('Zhuge Liang: 4 distinct 256 px standing directions, exact 512 px atlas and shared ground pivot')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    build(parser.parse_args().check)
