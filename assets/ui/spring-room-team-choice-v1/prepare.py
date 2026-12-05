"""Export the three Spring Festival team choice icons and replay their artwork checks."""

import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ROOM = 'assets/ui/spring-festival-v2/scenes/room/master-v1.png'
TEAM_UI = 'references/image/current-20261127/team-ui-v2.png'
BASE_PATHS = (
    'assets/ui/spring-wardrobe-tryon-states-v1/try-on.png',
    'assets/ui/spring-wardrobe-tryon-states-v1/in-use.png',
    'assets/ui/spring-map-preview-states-v1/ready.png',
)
STATES = (
    ('red-vermilion-bird', 'Red team', 'red', '朱砂朱雀',
     (BASE_PATHS[0], 'assets/ui/spring-festival-v3/scoreboard/team-red.png', ROOM, TEAM_UI)),
    ('blue-jade-fish', 'Blue team', 'blue', '青靛青鱼',
     (BASE_PATHS[1], 'assets/ui/spring-festival-v3/scoreboard/team-blue.png', ROOM, TEAM_UI)),
    ('selected-mark', 'Selected', 'selected', '独立金绢勾选',
     (BASE_PATHS[2], ROOM, TEAM_UI)),
)
SIZE = 128
SIZES = (32, 16)
ART_BADGE = 112
ART_MARK = 104
COMPOSE_MARK_WIDTH = {32: 17, 16: 9}
LANCZOS = Image.Resampling.LANCZOS


def info(path):
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': sha256(path.read_bytes()).hexdigest()}


def store(path, data, check):
    if check:
        if path.read_bytes() != data:
            raise ValueError(f'Replay differs: {path.name}')
    else:
        path.write_bytes(data)
    return info(path)


def store_png(path, image, check):
    output = BytesIO()
    image.save(output, 'PNG', optimize=True)
    return {**store(path, output.getvalue(), check), 'size': list(image.size), 'mode': image.mode}


def artwork(stem, expected):
    raw = HERE / f'{stem}-master-v1.png'
    receipt_file = raw.with_name(raw.name + '.generation.json')
    receipt = json.loads(receipt_file.read_bytes())
    original = info(raw)
    if receipt['route'] != 'builtin' or receipt['sha256'] != original['sha256']:
        raise ValueError(f'Generation hash differs for {raw.name}')
    attached = receipt['references']
    if [entry['file'] for entry in attached] != list(expected):
        raise ValueError(f'Incorrect input set for {raw.name}')
    for entry in (receipt['prompt'], receipt['submission'], receipt['returnedMetadata'], *attached):
        if info(ROOT / entry['file'])['sha256'] != entry['sha256']:
            raise ValueError(f'Changed generation source: {entry["file"]}')
    with Image.open(raw) as image:
        if image.mode != 'RGBA' or image.getchannel('A').getextrema() != (0, 255):
            raise ValueError(f'Genuine transparency required in {raw.name}')
        source = image.copy()
    return source, {**original, 'size': list(source.size), 'imageInputs': attached,
                    'generationReceipt': info(receipt_file)}


def normalized(source, is_mark):
    alpha = source.getchannel('A').point(lambda value: value if value >= 8 else 0)
    bounds = alpha.getbbox()
    if bounds is None or min(bounds[0], bounds[1], source.width - bounds[2], source.height - bounds[3]) < 20:
        raise ValueError('Badge approaches source image limits')
    source.putalpha(alpha)
    patch = source.crop(bounds)
    max_side = ART_MARK if is_mark else ART_BADGE
    patch.thumbnail((max_side, max_side), LANCZOS)
    if not is_mark and min(patch.size) < 98:
        raise ValueError('Badge shape does not match square icon proportion')
    stage = Image.new('RGBA', (SIZE, SIZE))
    stage.paste(patch, tuple((SIZE - side) // 2 for side in patch.size))
    if stage.getchannel('A').getextrema() != (0, 255):
        raise ValueError('The sprite needs transparent and opaque pixels')
    return stage, bounds


def contrast_shape(sprite, size, border):
    thumb = sprite.resize((size, size), LANCZOS)
    region = (border, border, size - border, size - border)
    luma = ImageOps.grayscale(thumb).crop(region).tobytes()
    alpha = thumb.getchannel('A').crop(region).tobytes()
    return {i for i, (lightness, opacity) in enumerate(zip(luma, alpha, strict=True))
            if lightness >= 200 and opacity >= 235}


def atlas_for(frames):
    atlas = Image.new('RGBA', (len(frames) * SIZE, SIZE))
    for index, frame in enumerate(frames):
        atlas.paste(frame, (index * SIZE, 0))
    for index, frame in enumerate(frames):
        if atlas.crop((index * SIZE, 0, (index + 1) * SIZE, SIZE)).tobytes() != frame.tobytes():
            raise ValueError(f'The atlas tile does not match {index}')
    return atlas


def monochrome(img):
    gray = ImageOps.grayscale(img)
    return Image.merge('RGBA', (gray, gray, gray, img.getchannel('A')))


def make_preview(assets):
    sheet = Image.new('RGBA', (590, 285))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default(size=13)
    columns = ('Red team', 'Blue team', 'Mark only', 'Red selected', 'Blue selected')
    themes = (('#2c694d', '#fff3d5', False), ('#fff9e8', '#294b3a', False), ('#3a3a3a', '#eeeef0', True))
    for row, (fill, ink, gray) in enumerate(themes):
        top = row * 95
        draw.rectangle((0, top, sheet.width, top + 94), fill=fill)
        source = [monochrome(item) for item in assets] if gray else assets
        display = (*source, source[0], source[1])
        for col, (title, art) in enumerate(zip(columns, display, strict=True)):
            center = col * 118 + 59
            draw.text((center, top + 75), title, font=font, fill=ink, anchor='mm')
            for size, x in zip(SIZES, (-22, 20), strict=True):
                origin = (center + x - size // 2, top + 39 - size // 2)
                thumb = art.resize((size, size), LANCZOS)
                sheet.alpha_composite(thumb, origin)
                if col >= 3:
                    ms = COMPOSE_MARK_WIDTH[size]
                    mark_at = (origin[0] + size - ms + 1, origin[1] + size - ms + 1)
                    sheet.alpha_composite(source[2].resize((ms, ms), LANCZOS), mark_at)
    return sheet.convert('RGB')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    check = parser.parse_args().check
    sprites, exports = [], []
    for index, (stem, _, state, name, refs) in enumerate(STATES):
        is_mark = state == 'selected'
        source, record = artwork(stem, refs)
        frame, crop = normalized(source, is_mark)
        sprites.append(frame)
        atlas_rect = (index * SIZE, 0, SIZE, SIZE)
        frame_info = store_png(HERE / f'{stem}.png', frame, check)
        exports.append({**frame_info, 'dataTeam': None if is_mark else state,
                        'use': 'selected-overlay' if is_mark else 'team-identity', 'motif': name,
                        'sourceImage': record, 'sourceCropLTRB': crop, 'atlasRectTopLeftXYWH': atlas_rect,
                        'pivotTopLeftPx': [64, 64], 'pivotNormalized': [0.5, 0.5], 'alphaExtrema': [0, 255],
                        'contentLTRB': frame.getchannel('A').getbbox()})
    masks = [contrast_shape(image, 16, 3) for image in sprites[:2]]
    difference = len(masks[0] ^ masks[1])
    if min(map(len, masks)) < 8 or difference < 10:
        raise ValueError(f'16 px grayscale silhouettes are too close: {difference} pixels')
    overlay = len(contrast_shape(sprites[2], 9, 0))
    if overlay < 5:
        raise ValueError('The selected mark washes out at its 9 px overlay size')
    atlas = store_png(HERE / 'team-choice-atlas.png', atlas_for(sprites), check)
    preview = store_png(HERE / 'scale-preview.png', make_preview(sprites), check)
    manifest = {'schemaVersion': 1, 'exports': exports, 'atlas': atlas,
                'preview': {**preview, 'observationSizesPx': SIZES, 'includesGrayscale': True,
                            'overlaySizesPx': [COMPOSE_MARK_WIDTH[size] for size in SIZES]},
                'grayscaleTeamGlyphDifferenceAt16Px': difference, 'brightSelectedPixelsAt9Px': overlay,
                'buildDependencies': [info(Path(__file__).resolve())],
                'externalToolDependencies': ['Python 3.10+', 'Pillow 10.1+'], 'userVisualAccepted': False}
    store(HERE / 'manifest.json', (json.dumps(manifest, ensure_ascii=False, indent=2) + '\n').encode(), check)
    print(f'Three 128 px RGBA icons; 16 px grayscale glyph difference {difference}; 9 px check mark {overlay} bright pixels.')


if __name__ == '__main__':
    main()
