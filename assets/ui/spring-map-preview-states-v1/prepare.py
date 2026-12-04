"""Export and verify the three Spring Festival map-preview badges."""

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
    ('loading', 'Loading', 'ivory ellipsis on amber'),
    ('ready', 'Preview ready', 'ivory check on jade'),
    ('failed', 'Load failed', 'ivory exclamation on vermilion'),
)
SIZE = 128
ART_SIZE = 112
PREVIEW_SIZES = (32, 24, 16)
GLYPH_REGION = (4, 5, 12, 13)
GLYPH_LUMA = 190
RESAMPLE = Image.Resampling.LANCZOS


def identify(path, data):
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': sha256(data).hexdigest()}


def persist(path, data, check):
    if check and path.read_bytes() != data:
        raise ValueError(f'Replay differs: {path.name}')
    if not check:
        path.write_bytes(data)
    return identify(path, data)


def export_image(path, image, check):
    stream = BytesIO()
    image.save(stream, 'PNG', optimize=True)
    return {**persist(path, stream.getvalue(), check), 'size': image.size, 'mode': image.mode}


def load_source():
    master = HERE / 'master-v1.png'
    manifest = json.loads(master.with_suffix('.png.generation.json').read_bytes())
    actual = identify(master, master.read_bytes())
    if manifest['route'] != 'builtin' or actual['sha256'] != manifest['sha256']:
        raise ValueError('The raw sheet differs from its generation record')
    proofs = [manifest['prompt'], manifest['submission'], manifest['returnedMetadata'], *manifest['references']]
    for evidence in proofs:
        if sha256((ROOT / evidence['file']).read_bytes()).hexdigest() != evidence['sha256']:
            raise ValueError(f'Changed source or reference: {evidence["file"]}')
    return master, {**actual, 'size': manifest['nativeSize']}, manifest['references']


def cut_badges(master):
    with Image.open(master) as sheet:
        if sheet.mode != 'RGBA' or sheet.width % 2 or sheet.height % 2:
            raise ValueError('Expected a 2 × 2 RGBA source sheet')
        width, height = sheet.width // 2, sheet.height // 2
        cells = []
        for x, y in ((0, 0), (width, 0), (0, height), (width, height)):
            cell = sheet.crop((x, y, x + width, y + height))
            alpha = cell.getchannel('A').point(lambda p: p if p >= 8 else 0)
            bounds = alpha.getbbox()
            cell.putalpha(alpha)
            cells.append((cell, bounds, x, y))
    if any(bounds is None for _, bounds, _, _ in cells[:3]) or cells[-1][1] is not None:
        raise ValueError('The atlas must contain three badges and a clear fourth cell')
    scale = ART_SIZE / max(max(r - l, b - t) for _, (l, t, r, b), _, _ in cells[:3])
    for cell, (l, t, r, b), x, y in cells[:3]:
        if min(l, t, width - r, height - b) < 24:
            raise ValueError('A badge touches the isolation margin of its source cell')
        dims = round((r - l) * scale), round((b - t) * scale)
        patch = cell.crop((l, t, r, b)).resize(dims, RESAMPLE)
        sprite = Image.new('RGBA', (SIZE, SIZE))
        sprite.paste(patch, tuple((SIZE - n) // 2 for n in dims))
        if sprite.getchannel('A').getextrema() != (0, 255):
            raise ValueError('The exported badge must retain transparent and opaque pixels')
        yield sprite, (x + l, y + t, x + r, y + b)


def grayscale(sprite):
    gray = ImageOps.grayscale(sprite)
    return Image.merge('RGBA', (gray, gray, gray, sprite.getchannel('A')))


def tiny_mask(sprite):
    sample = sprite.resize((16, 16), RESAMPLE)
    luma = ImageOps.grayscale(sample).crop(GLYPH_REGION)
    return {i for i, value in enumerate(luma.tobytes()) if value >= GLYPH_LUMA}


def make_preview(sprites):
    image = Image.new('RGBA', (576, 276))
    draw = ImageDraw.Draw(image)
    font = ImageFont.load_default(size=13)
    themes = (('#20523f', '#fff0c7', False), ('#faf3e2', '#294b3b', False), ('#393939', '#eeeeef', True))
    for row, (bg, fg, monochrome) in enumerate(themes):
        top = row * 92
        draw.rectangle((0, top, 575, top + 91), fill=bg)
        for col, ((_, label, _), sprite) in enumerate(zip(STATES, sprites, strict=True)):
            center = col * 192 + 96
            visible = grayscale(sprite) if monochrome else sprite
            draw.text((center, top + 71), label, fill=fg, font=font, anchor='mm')
            for size, x in zip(PREVIEW_SIZES, (-44, 0, 37), strict=True):
                image.alpha_composite(visible.resize((size, size), RESAMPLE),
                                      (center + x - size // 2, top + 38 - size // 2))
    return image.convert('RGB')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    check = parser.parse_args().check
    master, original, references = load_source()
    cuts = list(cut_badges(master))
    sprites = [sprite for sprite, _ in cuts]
    masks = [tiny_mask(sprite) for sprite in sprites]
    contrast = min(len(a ^ b) for a, b in combinations(masks, 2))
    if min(map(len, masks)) < 6 or contrast < 8:
        raise ValueError('At 16 px the foreground glyphs are too light or too similar')
    exports = []
    for (state, _, symbol), (sprite, crop) in zip(STATES, cuts, strict=True):
        entry = export_image(HERE / f'{state}.png', sprite, check)
        exports.append({**entry, 'state': state, 'glyph': symbol,
                        'pivotTopLeftPx': [64, 64], 'pivotNormalized': [.5, .5],
                        'alphaExtrema': [0, 255], 'sourceCropLTRB': crop, 'contentBoxLTRB': sprite.getchannel('A').getbbox()})
    preview = export_image(HERE / 'scale-preview.png', make_preview(sprites), check)
    manifest = {'schemaVersion': 1, 'sourceImage': original, 'imageInputs': references,
                'exports': exports, 'preview': {**preview, 'observationSizesPx': PREVIEW_SIZES, 'hasGrayscaleRow': True},
                'glyphCropAt16': GLYPH_REGION, 'glyphLumaThreshold': GLYPH_LUMA,
                'minPairwiseBrightGlyphDifferencePxAt16': contrast, 'userVisualAccepted': False}
    persist(HERE / 'manifest.json', (json.dumps(manifest, indent=2) + '\n').encode(), check)
    print(f'Three 128 px RGBA map-preview states, distinct glyphs at 16 px (minimum {contrast} different pixels).')


if __name__ == '__main__':
    main()
