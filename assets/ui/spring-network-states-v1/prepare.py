"""Export and verify three Spring Festival network indicators."""

import argparse
from hashlib import sha256
from io import BytesIO
from itertools import combinations
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
STATES = ('online', 'reconnecting', 'connection-lost')
CANVAS = 128
ART_SIZE = 110
ALPHA_FLOOR = 8
RESAMPLE = Image.Resampling.LANCZOS


def file_info(path, data):
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': sha256(data).hexdigest()}


def write(path, data, check):
    if check:
        if path.read_bytes() != data:
            raise ValueError(f'Replay differs: {path.name}')
    else:
        path.write_bytes(data)
    return file_info(path, data)


def export_png(path, sprite, check):
    stream = BytesIO()
    sprite.save(stream, 'PNG', optimize=True)
    return {**write(path, stream.getvalue(), check), 'size': list(sprite.size), 'mode': sprite.mode}


def master_evidence():
    master = HERE / 'master-v1.png'
    record_path = master.with_name(master.name + '.generation.json')
    record = json.loads(record_path.read_bytes())
    info = file_info(master, master.read_bytes())
    if info['sha256'] != record['sha256'] or record['route'] != 'builtin':
        raise ValueError('Master differs from its recorded generation')
    for item in [record['prompt'], record['submission'], record['returnedMetadata'], *record['references']]:
        actual = sha256((ROOT / item['file']).read_bytes()).hexdigest()
        if actual != item['sha256']:
            raise ValueError(f'Changed image input or evidence: {item["file"]}')
    return master, {**info, 'size': record['nativeSize']}, record['references']


def split_master(image):
    if image.mode != 'RGBA' or image.width % 2 or image.height % 2:
        raise ValueError('Expected an evenly divisible RGBA source sheet')
    width, height = image.width // 2, image.height // 2
    cells, bounds = [], []
    for row in range(2):
        for col in range(2):
            x, y = col * width, row * height
            piece = image.crop((x, y, x + width, y + height))
            alpha = piece.getchannel('A').point(lambda p: p if p >= ALPHA_FLOOR else 0)
            piece.putalpha(alpha)
            cells.append((piece, x, y))
            bounds.append(alpha.getbbox())
    if None in bounds[:3] or bounds[3] is not None:
        raise ValueError('Expected one object in the first three source cells and an empty fourth cell')
    outer = (min(box[0] for box in bounds[:3]), min(box[1] for box in bounds[:3]),
             max(box[2] for box in bounds[:3]), max(box[3] for box in bounds[:3]))
    if min(outer[0], outer[1], width - outer[2], height - outer[3]) < 24:
        raise ValueError('Visible source pixels reach a cell edge')
    scaled_width = outer[2] - outer[0]
    scaled_height = outer[3] - outer[1]
    scale = ART_SIZE / max(scaled_width, scaled_height)
    target = round(scaled_width * scale), round(scaled_height * scale)
    for piece, x, y in cells[:3]:
        value = piece.crop(outer).resize(target, RESAMPLE)
        result = Image.new('RGBA', (CANVAS, CANVAS))
        result.paste(value, ((CANVAS - value.width) // 2, (CANVAS - value.height) // 2))
        if result.getchannel('A').getextrema() != (0, 255):
            raise ValueError('Output requires both transparent pixels and fully opaque paint')
        yield result, (x + outer[0], y + outer[1], x + outer[2], y + outer[3])


def monochrome(sprite):
    gray = ImageOps.grayscale(sprite)
    return Image.merge('RGBA', (gray, gray, gray, sprite.getchannel('A')))


def glyph_coverage(sprite):
    tiny = sprite.resize((16, 16), RESAMPLE)
    center = ImageOps.grayscale(tiny).crop((3, 3, 13, 12))
    return {i for i, value in enumerate(center.tobytes()) if value >= 219}


def preview(sprites):
    board = Image.new('RGBA', (576, 321))
    draw = ImageDraw.Draw(board)
    font = ImageFont.load_default(size=13)
    for row, (bg, fg, use_gray) in enumerate((
        ('#20523f', '#f8e8c4', False),
        ('#faf3e2', '#294b3b', False),
        ('#373737', '#eeeee9', True),
    )):
        y = row * 107
        draw.rectangle((0, y, 575, y + 106), fill=bg)
        for col, (state, art) in enumerate(zip(('Online', 'Reconnecting', 'Connection lost'), sprites, strict=True)):
            x = 192 * col + 96
            if use_gray:
                art = monochrome(art)
            for size, shift in ((44, -42), (24, 5), (16, 39)):
                sample = art.resize((size, size), RESAMPLE)
                board.alpha_composite(sample, (x + shift - size // 2, y + 41 - size // 2))
            draw.text((x, y + 79), state, fill=fg, font=font, anchor='mm')
    return board.convert('RGB')


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--check', action='store_true')
    args = cli.parse_args()
    master, source, references = master_evidence()
    with Image.open(master) as image:
        entries = list(split_master(image))
    sprites = [sprite for sprite, _ in entries]
    masks = [glyph_coverage(sprite) for sprite in sprites]
    differences = [len(a ^ b) for a, b in combinations(masks, 2)]
    if min(map(len, masks)) < 8 or min(differences) < 11:
        raise ValueError('Network symbols need distinct bright glyph silhouettes at 16 pixels')
    exports = []
    for name, (sprite, source_crop) in zip(STATES, entries, strict=True):
        export = export_png(HERE / f'{name}.png', sprite, args.check)
        exports.append({**export, 'state': name, 'pivotTopLeftPx': [64, 64], 'pivotNormalized': [.5, .5],
                        'contentBoxLTRB': sprite.getchannel('A').getbbox(),
                        'sourceCropLTRB': source_crop, 'alphaExtrema': [0, 255]})
    board = export_png(HERE / 'scale-preview.png', preview(sprites), args.check)
    manifest = {'schemaVersion': 1, 'sourceImage': source, 'imageInputs': references, 'exports': exports,
                'preview': {**board, 'observationSizesPx': [44, 24, 16], 'hasGrayscaleRow': True},
                'minimumPairwiseGlyphMaskDifferenceAt16Px': min(differences),
                'userVisualAccepted': False}
    write(HERE / 'manifest.json', (json.dumps(manifest, indent=2) + '\n').encode(), args.check)
    print(f'Three 128px RGBA network states with distinct 16px glyphs ({min(differences)} pixels minimum).')


if __name__ == '__main__':
    main()
