"""Export and verify the three Spring Festival room-seat states."""

import argparse
from hashlib import sha256
from io import BytesIO
from itertools import combinations
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
STATES = (
    ('host', 'Room host', 'amber pavilion'),
    ('ready', 'Ready', 'jade check'),
    ('not-ready', 'Not ready', 'slate hourglass'),
)
CANVAS = 128
ART_SIZE = 112
PREVIEW_SIZES = (32, 24, 16)
RESAMPLE = Image.Resampling.LANCZOS


def info(path, data):
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': sha256(data).hexdigest()}


def persist(path, data, check):
    if check:
        if path.read_bytes() != data:
            raise ValueError(f'Replay differs: {path.name}')
    else:
        path.write_bytes(data)
    return info(path, data)


def export_png(path, image, check):
    buffer = BytesIO()
    image.save(buffer, 'PNG', optimize=True)
    return {**persist(path, buffer.getvalue(), check), 'size': list(image.size), 'mode': image.mode}


def source():
    master = HERE / 'master-v1.png'
    source_info = info(master, master.read_bytes())
    record = json.loads(master.with_name(master.name + '.generation.json').read_bytes())
    if record['route'] != 'builtin' or record['sha256'] != source_info['sha256']:
        raise ValueError('The source differs from its original generation record')
    for evidence in [record['prompt'], record['submission'], record['returnedMetadata'], *record['references']]:
        if sha256((ROOT / evidence['file']).read_bytes()).hexdigest() != evidence['sha256']:
            raise ValueError(f'Changed image input or evidence: {evidence["file"]}')
    return master, {**source_info, 'size': record['nativeSize']}, record['references']


def slice_sheet(master):
    with Image.open(master) as sheet:
        if sheet.mode != 'RGBA' or sheet.width % 2 or sheet.height % 2:
            raise ValueError('Expected an evenly divisible 2 × 2 RGBA source')
        width, height = sheet.width // 2, sheet.height // 2
        pieces = []
        for x, y in ((0, 0), (width, 0), (0, height), (width, height)):
            cell = sheet.crop((x, y, x + width, y + height))
            clean = cell.getchannel('A').point(lambda p: p if p >= 8 else 0)
            bounds = clean.getbbox()
            cell.putalpha(clean)
            pieces.append((cell, bounds, x, y))
    if any(not bounds for _, bounds, _, _ in pieces[:3]) or pieces[-1][1] is not None:
        raise ValueError('Expected three complete badges followed by an empty cell')

    scale = ART_SIZE / max(max(box[2] - box[0], box[3] - box[1]) for _, box, _, _ in pieces[:3])
    for cell, box, x, y in pieces[:3]:
        if min(box[0], box[1], width - box[2], height - box[3]) < 24:
            raise ValueError('Visible source paint approaches an adjoining cell')
        size = round((box[2] - box[0]) * scale), round((box[3] - box[1]) * scale)
        patch = cell.crop(box).resize(size, RESAMPLE)
        sprite = Image.new('RGBA', (CANVAS, CANVAS))
        sprite.paste(patch, tuple((CANVAS - side) // 2 for side in size))
        if sprite.getchannel('A').getextrema() != (0, 255):
            raise ValueError('An output badge must keep transparent and fully opaque pixels')
        yield sprite, (x + box[0], y + box[1], x + box[2], y + box[3])


def grayscale(sprite):
    gray = ImageOps.grayscale(sprite)
    return Image.merge('RGBA', (gray, gray, gray, sprite.getchannel('A')))


def tiny_glyph(sprite):
    sample = sprite.resize((16, 16), RESAMPLE)
    luma = ImageOps.grayscale(sample).crop((3, 4, 13, 12))
    return {index for index, value in enumerate(luma.tobytes()) if value >= 212}


def scale_preview(sprites):
    board = Image.new('RGBA', (576, 276))
    draw = ImageDraw.Draw(board)
    font = ImageFont.load_default(size=13)
    backgrounds = (
        ('#20523f', '#fff0c7', False),
        ('#faf3e2', '#294b3b', False),
        ('#393939', '#eeeeef', True),
    )
    for row, (bg, fg, gray) in enumerate(backgrounds):
        top = row * 92
        draw.rectangle((0, top, 575, top + 91), fill=bg)
        for col, ((_, label, _), sprite) in enumerate(zip(STATES, sprites, strict=True)):
            x = 192 * col + 96
            art = grayscale(sprite) if gray else sprite
            draw.text((x, top + 71), label, fill=fg, font=font, anchor='mm')
            for size, offset in zip(PREVIEW_SIZES, (-44, 0, 37), strict=True):
                board.alpha_composite(art.resize((size, size), RESAMPLE), (x + offset - size // 2, top + 38 - size // 2))
    return board.convert('RGB')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    master, master_info, inputs = source()
    cuts = list(slice_sheet(master))
    sprites = [sprite for sprite, _ in cuts]
    masks = [tiny_glyph(sprite) for sprite in sprites]
    difference = min(len(a ^ b) for a, b in combinations(masks, 2))
    if min(map(len, masks)) < 7 or difference < 8:
        raise ValueError('At 16 px the three icon centers need distinct bright silhouettes')
    exports = []
    for (name, _, motif), (sprite, crop) in zip(STATES, cuts, strict=True):
        file = export_png(HERE / f'{name}.png', sprite, args.check)
        exports.append({**file, 'state': name, 'motif': motif, 'pivotTopLeftPx': [64, 64],
                        'pivotNormalized': [.5, .5], 'alphaExtrema': [0, 255], 'sourceCropLTRB': crop,
                        'contentBoxLTRB': sprite.getchannel('A').getbbox()})
    preview = export_png(HERE / 'scale-preview.png', scale_preview(sprites), args.check)
    manifest = {'schemaVersion': 1, 'sourceImage': master_info, 'imageInputs': inputs, 'exports': exports,
                'preview': {**preview, 'observationSizesPx': PREVIEW_SIZES, 'hasGrayscaleRow': True},
                'minPairwiseBrightGlyphDifferencePxAt16': difference, 'userVisualAccepted': False}
    persist(HERE / 'manifest.json', (json.dumps(manifest, indent=2) + '\n').encode(), args.check)
    print(f'Three 128 px RGBA room-seat states, distinct glyphs at 16 px (minimum {difference} different pixels).')


if __name__ == '__main__':
    main()
