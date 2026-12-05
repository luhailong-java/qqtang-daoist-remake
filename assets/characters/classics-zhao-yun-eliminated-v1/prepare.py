"""Export and replay the four directional Zhao Yun eliminated poses."""

import argparse
import json
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageFont


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SHARED_PATH = HERE.parent / 'classics-hurt-directions-v1' / 'prepare.py'
SHARED = runpy.run_path(str(SHARED_PATH))
SIZE, PIVOT = SHARED['SIZE'], SHARED['ANCHOR']
STANDING = HERE.parent / 'classics-independent-battle-v1' / 'zhao-yun'
SOURCE = HERE / 'master-v1.png'
SCALE = 0.33
RESAMPLE = Image.Resampling.LANCZOS
PHASES = (
    ('e', 'E / Screen right', (344, 574), (275, 426), 'screen-right', 'left'),
    ('n', 'N / Back', (281, 573), (212, 354), 'back', 'right'),
    ('w', 'W / Screen left', (336, 551), (250, 411), 'screen-left', 'left'),
    ('s', 'S / Front', (305, 551), (247, 360), 'front', 'left'),
)


def hash_entry(path):
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': SHARED['sha'](path.read_bytes())}


def source_proof(standing):
    proof = SOURCE.with_name(SOURCE.name + '.generation.json')
    record = json.loads(proof.read_bytes())
    refs = SHARED['validate_master'](SOURCE, record['sha256'])
    submitted = json.loads((ROOT / record['submission']['file']).read_bytes())['input']
    if submitted['transparent_background'] is not True or refs != standing:
        raise ValueError('Generation did not use all four exact battle stance references')
    actual = []
    for path, item, phase in zip(submitted['referenced_image_paths'], refs, PHASES, strict=True):
        if not path.replace('\\', '/').endswith('/' + item['file']):
            raise ValueError(f'Unexpected image input path: {path}')
        actual.append({**item, 'direction': phase[0].upper(), 'actualInputAbsolutePath': path})
    return {**hash_entry(SOURCE), 'generationRecord': hash_entry(proof), 'actualInputs': actual}


def read_stance(path):
    with Image.open(path) as image:
        if image.mode != 'RGBA' or image.size != (SIZE, SIZE):
            raise ValueError(f'Changed standing sprite dimensions or alpha: {path}')
        if image.getchannel('A').getextrema() != (0, 255):
            raise ValueError(f'Standing sprite alpha is not transparent: {path}')
        return image.copy()


def register(raw, rect, align, contact_x):
    cell = raw.crop(rect)
    for x in contact_x:
        support = cell.getchannel('A').crop((x-8, align[1]-11, x+9, align[1]))
        if support.getextrema()[1] < 192:
            raise ValueError(f'Missing near-ground knee or boot in {rect}: {x}')
    sprite, bounds, visible_box = SHARED['normalize'](cell, align, (contact_x[0], align[1]), SCALE)
    alpha = sprite.getchannel('A')
    contacts = [PIVOT[0] - round(align[0]*SCALE) + round(x*SCALE) for x in contact_x]
    for x in contacts:
        if alpha.crop((x-3, PIVOT[1]-5, x+4, PIVOT[1]+1)).getextrema()[1] < 128:
            raise ValueError('Visible knee or planted boot missed the common ground')
    if visible_box[3] != PIVOT[1]:
        raise ValueError('Visible outline changed the common y=224 ground convention')
    return sprite, {'sourceCellLTRB': rect, 'sourceAlpha8BoundsLTRB': bounds, 'sourceAlignmentXY': align,
                    'sourceGroundContactXs': contact_x, 'groundContactXs': contacts,
                    'alpha16BoundsLTRB': visible_box, 'anchorTopLeftPx': PIVOT}


def comparison(frames, standing):
    board = Image.new('RGBA', (776, 339), '#23483d')
    draw = ImageDraw.Draw(board)
    font = ImageFont.load_default(size=13)
    draw.rectangle((0, 206, 775, 338), fill='#f4e5c2')
    for row, (label, size, y, color) in enumerate((
            ('Standing  /  Eliminated', 86, 45, '#f4e5c2'),
            ('64 px pair', 64, 243, '#2e4a39'))):
        for i, ((_, direction, *_), idle, out) in enumerate(zip(PHASES, standing, frames, strict=True)):
            x = i*194 + 97
            draw.text((x, 11 if row == 0 else 217), direction if row == 0 else label,
                      anchor='mt', fill=color, font=font)
            if row == 0:
                draw.text((x, 148), label, anchor='mt', fill=color, font=font)
            start = x - size
            line = y + round(PIVOT[1]*size/SIZE)
            draw.line((start, line, start+size*2, line), fill='#799287' if row == 0 else '#b0a17a')
            for j, art in enumerate((idle, out)):
                board.alpha_composite(art.resize((size, size), RESAMPLE), (start+j*size, y))
    return SHARED['png'](board.convert('RGB'))


def build(check):
    old_paths = [STANDING / f'{phase[0]}.png' for phase in PHASES]
    old_entries = [hash_entry(path) for path in old_paths]
    stand = [read_stance(path) for path in old_paths]
    proof = source_proof(old_entries)
    sheet = Image.new('RGBA', (2*SIZE, 2*SIZE))
    frames, exports = [], []
    write, png = SHARED['write'], SHARED['png']
    with Image.open(SOURCE) as raw:
        if raw.size != (1254, 1254) or raw.mode != 'RGBA' or raw.getchannel('A').getextrema() != (0, 255):
            raise ValueError('A genuinely transparent 2-by-2 tool master is required')
        cell = raw.width//2
        for i, (direction, _, align, contacts, facing, spear) in enumerate(PHASES):
            col, row = i % 2, i // 2
            x, y = col*cell, row*cell
            frame, metadata = register(raw, (x, y, x+cell, y+cell), align, contacts)
            x, y = col*SIZE, row*SIZE
            sheet.paste(frame, (x, y))
            frames.append(frame)
            info = write(HERE / f'eliminated-{direction}.png', png(frame), check)
            exports.append({**info, 'direction': direction.upper(), 'cameraFacing': facing,
                            'spearScreenSide': spear, 'atlasRectXYWH': (x, y, SIZE, SIZE), **metadata})
    if len({entry['sha256'] for entry in exports}) != len(PHASES):
        raise ValueError('Directional sprites must be distinct')
    atlas = HERE / 'eliminated-2x2.png'
    atlas_entry = write(atlas, png(sheet), check)
    with Image.open(atlas) as exported:
        for item, frame in zip(exports, frames, strict=True):
            x, y, w, h = item['atlasRectXYWH']
            if exported.crop((x, y, x+w, y+h)).tobytes() != frame.tobytes():
                raise ValueError('Atlas crop does not reproduce the original directional PNG')
    review = write(HERE / 'standing-and-eliminated.png', comparison(frames, stand), check)
    manifest = {
        'schemaVersion': 1, 'identity': 'zhao-yun', 'state': 'eliminated', 'style': 'original Daoist chibi',
        'canvasWH': (SIZE, SIZE), 'anchorTopLeftPx': PIVOT, 'anchorBottomLeftNormalized': (.5, .125),
        'sourceScale': SCALE, 'source': proof, 'buildDependencies': [hash_entry(SHARED_PATH)],
        'frames': exports, 'atlas': {**atlas_entry, 'size': (2*SIZE, 2*SIZE)},
        'preview': {'contact': review, 'seamInputs': old_entries, 'smallPreviewSizePx': 64},
        'userVisualAccepted': False, 'runtimeVerified': False,
    }
    write(HERE / 'manifest.json', (json.dumps(manifest, ensure_ascii=False, indent=2) + '\n').encode(), check)
    print('4 distinct directional RGBA sprites and two-point support, exact 512x512 atlas and 64px comparison')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    build(parser.parse_args().check)
