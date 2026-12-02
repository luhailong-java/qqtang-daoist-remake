"""Register the four already-painted standing directions to the independent game's ground root."""

import argparse
import hashlib
import io
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BOARD = 1254
CELL = BOARD // 2
DISPLAY = 256
ANCHOR = (128, 224)
DIRECTIONS = ('E', 'N', 'W', 'S')
DIRECTION_NAMES = ('right', 'back', 'left', 'front')
ART = 'assets/characters/classics-turnarounds-v1'
LIN = 'assets/native-client-characters/player-pilot-v1/classics-production-plan-20261129'
HEROES = (
    {
        'hero': 'guan-yu', 'character': 'maomao',
        'master': f'{ART}/guan-yu/turnaround-v1.png',
        'sha256': '8199a52807ab7719e6ddfe72c6a6745e41bf0e310fdff23098f20033a9f0bd38',
        'semantic': f'{ART}/guan-yu/audit-v1/semantic-readback-20261130.json',
        'scale': 0.345, 'sourceRoots': ((358, 561), (279, 559), (296, 558), (316, 554)),
    },
    {
        'hero': 'lin-chong', 'character': 'asha',
        'master': f'{LIN}/future-mothers/lin-chong-four-views-v1.png',
        'sha256': '79b6934958c54f6c1ce0d765b7144e583c590943edb53797088440ed08de47e6',
        'semantic': None,
        'scale': 0.315, 'sourceRoots': ((382, 576), (261, 574), (347, 577), (296, 575)),
    },
    {
        'hero': 'sun-wukong', 'character': 'wukong',
        'master': f'{ART}/sun-wukong/turnaround-v2.png',
        'sha256': '700ea425f02e75d69105fd59bf1c41085d6462ef475a271cb40d800b50b526ae',
        'semantic': f'{ART}/sun-wukong/audit-v2/semantic-readback-20261130.json',
        'scale': 0.385, 'sourceRoots': ((357, 541), (294, 540), (312, 527), (291, 527)),
    },
    {
        'hero': 'zhao-yun', 'character': 'titan',
        'master': 'assets/characters/classics-independent-battle-v1/zhao-yun/turnaround-v1.png',
        'sha256': 'fd4aac67460082559523fc6ed312474b9c691d6dbe35170b42c49beb302896aa',
        'semantic': 'assets/characters/classics-independent-battle-v1/zhao-yun/semantic-readback.json',
        'scale': 0.335, 'sourceRoots': ((378, 581), (265, 578), (320, 569), (291, 569)),
    },
)


def record(path, data):
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': hashlib.sha256(data).hexdigest()}


def save(path, data, check):
    if check:
        if path.read_bytes() != data:
            raise ValueError(f'Replay bytes differ: {path.relative_to(ROOT)}')
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    return record(path, data)


def image_bytes(image):
    png = io.BytesIO()
    image.save(png, format='PNG', optimize=True)
    return png.getvalue()


def threshold_box(image, threshold):
    return image.getchannel('A').point(lambda value: 255 if value >= threshold else 0).getbbox()


def verify_source(source, spec):
    data = source.read_bytes()
    registered = record(source, data)
    if registered['sha256'] != spec['sha256']:
        raise ValueError(f"Changed identity drawing: {spec['hero']}")
    generation = Path(str(source) + '.generation.json')
    generation_data = json.loads(generation.read_bytes())
    if generation_data['sha256'] != spec['sha256'] or generation_data['route'] != 'builtin':
        raise ValueError('Source generation record mismatch')
    if spec['semantic']:
        proof = json.loads((ROOT / spec['semantic']).read_bytes())
        if (not proof['referenceIdentityAndDirectionSemanticsAcceptable']
                or proof['rawMaster']['sha256'] != spec['sha256']
                or tuple(proof['actualFacingOrder']) != DIRECTION_NAMES):
            raise ValueError('Direction evidence mismatch')
    for ref in generation_data['references']:
        reference = ROOT / ref['file']
        if record(reference, reference.read_bytes())['sha256'] != ref['sha256']:
            raise ValueError(f'Changed image input: {ref["file"]}')
    return data, registered, record(generation, generation.read_bytes())


def render_frame(cell, source_anchor, scale):
    if cell.mode != 'RGBA' or cell.size != (CELL, CELL) or cell.getchannel('A').getextrema() != (0, 255):
        raise ValueError('Expected one complete transparent 627px direction')
    visible = threshold_box(cell, 16)
    if any(value <= 0 for value in (visible[0], visible[1], CELL-visible[2], CELL-visible[3])):
        raise ValueError('Visible paint meets its source cell edge')
    source_x, source_y = source_anchor
    near_boots = cell.getchannel('A').crop((source_x-90, source_y-6, source_x+90, source_y+4))
    if near_boots.getextrema()[1] < 192:
        raise ValueError('The recorded boot baseline has no visible contact nearby')
    size = round(CELL * scale)
    resized = cell.resize((size, size), Image.Resampling.LANCZOS)
    x = ANCHOR[0] - round(source_x * size / CELL)
    y = ANCHOR[1] - round(source_y * size / CELL)
    frame = Image.new('RGBA', (DISPLAY, DISPLAY))
    frame.paste(resized, (x, y))
    before = resized.getchannel('A').histogram()
    after = frame.getchannel('A').histogram()
    if before[8:] != after[8:] or frame.getchannel('A').getextrema() != (0, 255):
        raise ValueError('Display root would clip visible paint or lose transparency')
    if min(ANCHOR[1] - threshold_box(frame, 16)[1], 256 - ANCHOR[1]) < 24:
        raise ValueError('Display registration leaves insufficient head or foot room')
    return frame, {'sourceRoot': source_anchor, 'resizedSquare': size, 'pasteXY': [x, y],
                   'visibleMarginAlpha16LTRB': threshold_box(frame, 16),
                   'croppedSamplesBelowAlpha8': sum(before[1:8]) - sum(after[1:8])}


def preview(frames):
    width, height = 520, 120 * len(frames)
    canvas = Image.new('RGB', (width, height), '#f5e8cd')
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.load_default(size=13)
    for row, (hero, poses) in enumerate(frames):
        dy = row * 120
        draw.rectangle((0, dy + 23, width, dy + 119), fill='#25473d')
        draw.text((12, dy + 4), hero, font=font, fill='#25473d')
        for index, (direction, frame) in enumerate(zip(DIRECTIONS, poses, strict=True)):
            size = 88
            x, y = 57 + index * 110, dy + 25
            draw.text((x+35, dy + 4), direction, font=font, fill='#25473d')
            sample = frame.resize((size, size), Image.Resampling.LANCZOS)
            line = y + round(size * ANCHOR[1] / DISPLAY)
            center = x + size // 2
            draw.line((x, line, x+size, line), fill='#627b66')
            draw.line((center, line-3, center, line+3), fill='#d5bd80')
            canvas.paste(sample, (x, y), sample.getchannel('A'))
    return canvas


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    frames, checks, thumbs = [], [], []
    for hero in HEROES:
        data, source, generation = verify_source(ROOT / hero['master'], hero)
        with Image.open(io.BytesIO(data)) as board:
            if board.mode != 'RGBA' or board.size != (BOARD, BOARD):
                raise ValueError('Unexpected painted board dimensions')
            views = []
            for index, (direction, source_anchor) in enumerate(zip(DIRECTIONS, hero['sourceRoots'], strict=True)):
                x, y = (index % 2) * CELL, (index // 2) * CELL
                rect = (x, y, x + CELL, y + CELL)
                frame, transform = render_frame(board.crop(rect), source_anchor, hero['scale'])
                output = HERE / hero['hero'] / (direction.lower() + '.png')
                target = save(output, image_bytes(frame), args.check)
                frames.append({**target, 'characterId': hero['character'], 'appearanceIdentity': hero['hero'],
                               'direction': direction, 'width': DISPLAY, 'height': DISPLAY, 'anchor': ANCHOR})
                checks.append({**target, 'master': source, 'masterGeneration': generation,
                               'cellIndex': index, 'sourceCellLTRB': rect, **transform})
                views.append(frame)
            thumbs.append((hero['hero'], views))
    contact = save(HERE / 'direction-preview.png', image_bytes(preview(thumbs)), args.check)
    for filename, value in (
        ('manifest.json', {'schemaVersion': 1, 'frames': frames}),
        ('verification.json', {'schemaVersion': 1, 'directionOrder': DIRECTIONS, 'frames': checks,
                               'preview': contact, 'continuousAnimationComplete': False,
                               'nativeRegistration': False, 'userVisualAccepted': False}),
    ):
        save(HERE / filename, (json.dumps(value, ensure_ascii=False, indent=2)+'\n').encode(), args.check)
    print(f'Verified {len(frames)} independent 256px facing frames')


if __name__ == '__main__':
    main()
