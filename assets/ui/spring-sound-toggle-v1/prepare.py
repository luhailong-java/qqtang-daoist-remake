"""Export the original painted sound-toggle badges and test small glyph visibility."""

import argparse
import json
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageFont, ImageOps


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
UI_EXPORTER = HERE.parent / 'spring-network-states-v1' / 'prepare.py'
SHARED = runpy.run_path(str(UI_EXPORTER))
STATES = (('sound-on', 'Sound on', True), ('muted', 'Muted', False))
CANVAS = 128
SCALES = (32, 24, 16)
RESAMPLE = Image.Resampling.LANCZOS


def evidence(path):
    return SHARED['file_info'](path, path.read_bytes())


def split(master):
    if master.mode != 'RGBA' or master.size != (1774, 887):
        raise ValueError('Expected the exact two-cell RGBA master sheet')
    for index in range(len(STATES)):
        x = index*887
        piece = master.crop((x, 0, x+887, 887))
        alpha = piece.getchannel('A').point(lambda value: value if value >= 8 else 0)
        box = alpha.getbbox()
        if alpha.getextrema() != (0, 255) or min(box[0], box[1], 887-box[2], 887-box[3]) < 40:
            raise ValueError('The badge requires both opaque paint and an ample transparent edge')
        patch = piece.copy()
        patch.putalpha(alpha)
        patch = patch.crop(box)
        patch.thumbnail((112, 112), RESAMPLE)
        if min(patch.size) < 106:
            raise ValueError('The badge shape must remain close to circular')
        sprite = Image.new('RGBA', (CANVAS, CANVAS))
        sprite.paste(patch, tuple((CANVAS-side)//2 for side in patch.size))
        yield sprite, (x+box[0], box[1], x+box[2], box[3])


def preview(sprites):
    board = Image.new('RGBA', (426, 237))
    draw = ImageDraw.Draw(board)
    font = ImageFont.load_default(size=14)
    for row, (bg, fg, use_gray) in enumerate((('#265741', '#fff0cf', False),
                                              ('#fcf2db', '#284c3b', False),
                                              ('#353636', '#f4f1e9', True))):
        y = row*79
        draw.rectangle((0, y, 425, y+78), fill=bg)
        for col, (spec, sprite) in enumerate(zip(STATES, sprites, strict=True)):
            x = 213*col + 106
            if use_gray:
                sprite = SHARED['monochrome'](sprite)
            for size, dx in zip(SCALES, (-53, 0, 50), strict=True):
                art = sprite.resize((size, size), RESAMPLE)
                board.alpha_composite(art, (x+dx-size//2, y+32-size//2))
            draw.text((x, y+58), spec[1], font=font, fill=fg, anchor='mm')
    return board.convert('RGB')


def build(check):
    master = HERE/'master-v1.png'
    result_record = master.with_name(master.name+'.generation.json')
    data = json.loads(result_record.read_bytes())
    if evidence(master)['sha256'] != data['sha256'] or data['route'] != 'builtin':
        raise ValueError('The master does not match the generation record')
    for attachment in (data['prompt'], data['submission'], data['returnedMetadata'], *data['references']):
        if evidence(ROOT/attachment['file'])['sha256'] != attachment['sha256']:
            raise ValueError('Changed generation input: '+attachment['file'])
    if len(data['references']) != 3:
        raise ValueError('The three actual reference images are required')
    with Image.open(master) as source:
        exports = list(split(source))
    sprites = [sprite for sprite, _ in exports]
    masks = []
    for sprite in sprites:
        interior = ImageOps.grayscale(sprite.resize((16, 16), RESAMPLE)).crop((3, 3, 13, 13))
        masks.append({index for index, light in enumerate(interior.tobytes()) if light >= 205})
    a, b = masks
    difference = len(a ^ b)
    if min(len(a), len(b)) < 8 or difference < 11:
        raise ValueError('Muted and active glyphs should differ in grayscale at 16 pixels')
    records = []
    for (name, _, audio_enabled), (sprite, source_box) in zip(STATES, exports, strict=True):
        saved = SHARED['export_png'](HERE/f'{name}.png', sprite, check)
        records.append({**saved, 'state': name, 'audioEnabled': audio_enabled, 'pivotTopLeftPx': (64, 64),
                        'pivotNormalized': (0.5, 0.5), 'sourceCropLTRB': source_box,
                        'alphaBoundsLTRB': sprite.getchannel('A').getbbox()})
    panel = SHARED['export_png'](HERE/'scale-preview.png', preview(sprites), check)
    manifest = {
        'schemaVersion': 1, 'source': {**evidence(master), 'generationRecord': evidence(result_record),
                                      'actualInputs': data['references']},
        'buildDependencies': [evidence(UI_EXPORTER)], 'exports': records,
        'preview': {**panel, 'sizesPx': SCALES, 'hasGrayscaleRow': True,
                    'glyphMaskDifferenceAt16Px': difference}, 'userVisualAccepted': False,
    }
    SHARED['write'](HERE/'manifest.json', (json.dumps(manifest, indent=2)+'\n').encode(), check)
    print(f'2 true-alpha 128 px sound states and distinct 16 px grayscale silhouettes ({difference} px)')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    build(parser.parse_args().check)
