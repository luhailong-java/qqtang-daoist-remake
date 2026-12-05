"""Export and verify the two Spring Festival wardrobe card status icons."""

import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
STATES = (
    ('in-use', 'In use', True, '使用中', 'ivory cross-collar robe on pine jade'),
    ('try-on', 'Try on', False, '免费试穿', 'ivory dressing mirror on dark cinnabar'),
)
CANVAS = 128
ART_SIZE = 112
SIZES = (32, 24, 15)
RESAMPLE = Image.Resampling.LANCZOS


def digest(path):
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': sha256(path.read_bytes()).hexdigest()}


def persist(path, content, check):
    if check:
        if path.read_bytes() != content:
            raise ValueError(f'Replay differs: {path.name}')
    else:
        path.write_bytes(content)
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': sha256(content).hexdigest()}


def png(path, image, check):
    buffer = BytesIO()
    image.save(buffer, 'PNG', optimize=True)
    return {**persist(path, buffer.getvalue(), check), 'size': list(image.size), 'mode': image.mode}


def source(state):
    master = HERE / f'{state}-master-v1.png'
    source_sha = digest(master)
    record = json.loads(master.with_name(master.name + '.generation.json').read_bytes())
    if record['route'] != 'builtin' or record['sha256'] != source_sha['sha256']:
        raise ValueError(f'The master differs from its original generation record: {master.name}')
    evidence = (record['prompt'], record['submission'], record['returnedMetadata'], *record['references'])
    for item in evidence:
        if digest(ROOT / item['file'])['sha256'] != item['sha256']:
            raise ValueError(f'Changed image input or evidence: {item["file"]}')
    return master, {**source_sha, 'size': record['nativeSize'], 'imageInputs': record['references']}


def sprite_from(master):
    with Image.open(master) as original:
        if original.mode != 'RGBA':
            raise ValueError(f'Expected native source alpha: {master.name}')
        alpha = original.getchannel('A')
        if alpha.getextrema() != (0, 255):
            raise ValueError(f'Expected a transparent exterior and opaque badge: {master.name}')
        alpha = alpha.point(lambda p: p if p >= 8 else 0)
        box = alpha.getbbox()
        if not box or min(box[0], box[1], original.width - box[2], original.height - box[3]) < 24:
            raise ValueError(f'Visible paint approaches the master border: {master.name}')
        image = original.copy()
        image.putalpha(alpha)
        patch = image.crop(box)
    patch.thumbnail((ART_SIZE, ART_SIZE), RESAMPLE)
    if min(patch.size) < 96:
        raise ValueError(f'The shape is too far from square: {master.name}')
    sprite = Image.new('RGBA', (CANVAS, CANVAS))
    sprite.paste(patch, tuple((CANVAS - side) // 2 for side in patch.size))
    if sprite.getchannel('A').getextrema() != (0, 255):
        raise ValueError('Export lost transparency or opaque badge pixels')
    return sprite, box


def bright_glyph(sprite):
    tile = sprite.resize((15, 15), RESAMPLE)
    luma = ImageOps.grayscale(tile).crop((3, 3, 12, 12)).tobytes()
    alpha = tile.getchannel('A').crop((3, 3, 12, 12)).tobytes()
    return {i for i, (l, a) in enumerate(zip(luma, alpha, strict=True)) if l >= 205 and a >= 245}


def preview(sprites):
    out = Image.new('RGBA', (384, 276))
    draw = ImageDraw.Draw(out)
    font = ImageFont.load_default(size=13)
    stops = (('#2c694d', '#fff1c9'), ('#fff9e8', '#355e4c'), ('#393939', '#eeeeef'))
    for row, (bg, fg) in enumerate(stops):
        top = row * 92
        draw.rectangle((0, top, 383, top + 91), fill=bg)
        for i, (sprite, state) in enumerate(zip(sprites, STATES, strict=True)):
            x = 192 * i + 96
            if row == 2:
                gray = ImageOps.grayscale(sprite)
                sprite = Image.merge('RGBA', (gray, gray, gray, sprite.getchannel('A')))
            draw.text((x, top + 71), state[1], fill=fg, font=font, anchor='mm')
            for size, offset in zip(SIZES, (-44, 0, 37), strict=True):
                tile = sprite.resize((size, size), RESAMPLE)
                out.alpha_composite(tile, (x + offset - size // 2, top + 38 - size // 2))
    return out.convert('RGB')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    check = parser.parse_args().check
    sprites, exports = [], []
    for state, _, selected, label, motif in STATES:
        master, origin = source(state)
        sprite, crop = sprite_from(master)
        sprites.append(sprite)
        icon = png(HERE / f'{state}.png', sprite, check)
        exports.append({**icon, 'state': state, 'selectedSkin': selected, 'label': label, 'motif': motif,
                        'pivotTopLeftPx': [64, 64], 'pivotNormalized': [.5, .5], 'alphaExtrema': [0, 255],
                        'sourceCropLTRB': crop, 'contentBoxLTRB': sprite.getchannel('A').getbbox(),
                        'sourceImage': origin})
    first, second = map(bright_glyph, sprites)
    difference = len(first ^ second)
    if min(len(first), len(second)) < 7 or difference < 8:
        raise ValueError('At 15 px, the two icon centers need distinct bright silhouettes')
    sample = png(HERE / 'scale-preview.png', preview(sprites), check)
    payload = {'schemaVersion': 1, 'exports': exports, 'preview': {**sample, 'observationSizesPx': SIZES,
                                                                  'hasGrayscaleRow': True},
               'brightGlyphDifferentPixelsAt15': difference, 'userVisualAccepted': False}
    persist(HERE / 'manifest.json', (json.dumps(payload, indent=2, ensure_ascii=False) + '\n').encode(), check)
    print(f'Two 128 px RGBA wardrobe states, distinct 15 px grayscale glyphs ({difference} different pixels).')


if __name__ == '__main__':
    main()
