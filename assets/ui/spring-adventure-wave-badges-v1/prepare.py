"""Export and verify the three Spring Festival adventure-wave UI badges."""

import argparse
from functools import reduce
from itertools import combinations
import json
from math import cos, pi, sin
from pathlib import Path
import runpy

from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageOps


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SHARED_PATH = HERE.parent / 'spring-map-preview-states-v1' / 'prepare.py'
SHARED = runpy.run_path(str(SHARED_PATH))
CANVAS, DIAMETER = 128, 112
PIVOT = (64, 64)
MASTER = HERE / 'master-v1.png'
RESAMPLE = Image.Resampling.LANCZOS
WAVES = (('wave-1', 'Single lantern', 2, False), ('wave-2', 'Paired lanterns', 3, False),
         ('wave-3', 'Bronze dragon boss', 3, True))
INPUTS = {
    'assets/creatures/spring-festival-v1/normal.png': '团子灯灵的短脚、圆身和冠珠轮廓',
    'assets/creatures/spring-festival-v1/boss.png': '盘龙铜灯兽的展角、云脸和短兽鼻',
    'assets/ui/spring-map-preview-states-v1/ready.png': '春节小徽章的深玉底、暖白符号和浅金描边',
    'assets/ui/spring-festival-v2/results/victory.png': '春节界面的暖金高光和灯饰材质',
}


def file_record(path):
    return SHARED['identify'](path, path.read_bytes())


def source_proof():
    sidecar = MASTER.with_name(MASTER.name + '.generation.json')
    generation = json.loads(sidecar.read_bytes())
    source = file_record(MASTER)
    if source['sha256'] != generation['sha256'] or generation['route'] != 'builtin':
        raise ValueError('Source does not match its image-generation record')
    for item in (generation['prompt'], generation['submission'], generation['returnedMetadata'], *generation['references']):
        if file_record(ROOT / item['file'])['sha256'] != item['sha256']:
            raise ValueError(f'Evidence changed: {item["file"]}')
    params = json.loads((ROOT / generation['submission']['file']).read_bytes())['input']
    if params['transparent_background'] is not True:
        raise ValueError('Transparency was not requested')
    actual = []
    for path, item, (file, purpose) in zip(
            params['referenced_image_paths'], generation['references'], INPUTS.items(), strict=True):
        if item['file'] != file or not path.replace('\\', '/').endswith('/' + file):
            raise ValueError(f'Unexpected reference image: {path}')
        actual.append({**item, 'purpose': purpose, 'actualInputAbsolutePath': path})
    return {**source, 'generationRecord': file_record(sidecar), 'actualInputs': actual}


def normalized(source, rect):
    cell = source.crop(rect)
    alpha = cell.getchannel('A').point(lambda n: n if n >= 8 else 0)
    box = alpha.getbbox()
    if not box or min(box[0], box[1], cell.width-box[2], cell.height-box[3]) < 24:
        raise ValueError('A badge touches its source cell edge')
    cell.putalpha(alpha)
    art = cell.crop(box)
    scale = DIAMETER/max(art.size)
    piece = art.resize(tuple(round(n*scale) for n in art.size), RESAMPLE)
    sprite = Image.new('RGBA', (CANVAS, CANVAS))
    sprite.paste(piece, tuple((CANVAS-size)//2 for size in piece.size))
    x, y = rect[:2]
    return sprite, {'sourceCellLTRB': rect, 'sourceAlpha8BoundsLTRB': (x+box[0], y+box[1], x+box[2], y+box[3]),
                    'sourceScale': scale}


def match_outline(sprites):
    # Intersect registered raster alphas so no export includes pixels outside another badge's round rim.
    alpha = reduce(ImageChops.darker, (sprite.getchannel('A') for sprite in sprites))
    if alpha.getextrema() != (0, 255) or alpha.crop((32, 32, 96, 96)).getextrema()[0] < 250:
        raise ValueError('The circular badge must have transparent corners and a solid interior')
    radii = []
    for step in range(48):
        angle = 2*pi*step/48
        samples = (r for r in range(60) if alpha.getpixel((
            round(63.5+r*cos(angle)), round(63.5+r*sin(angle)))) >= 128)
        radii.append(max(samples))
    if not 53 <= min(radii) <= max(radii) <= 56 or max(radii)-min(radii) > 2:
        raise ValueError(f'Export does not have a shared circular rim: {min(radii)}, {max(radii)}')
    for sprite in sprites:
        sprite.putalpha(alpha)
    return {'boundsLTRB': alpha.getbbox(), 'alphaSha256': SHARED['identify'](MASTER, alpha.tobytes())['sha256'],
            'radiusRangePxAtAlpha128': (min(radii), max(radii))}


def glyph_runs(grid, y, lo, hi, threshold):
    bright = [x for x in range(lo, hi) if grid.getpixel((x, y)) >= threshold]
    return 1 + sum(right-left > 1 for left, right in zip(bright, bright[1:])) if bright else 0


def small_checks(sprites):
    result = {}
    for size in (32, 16):
        thumbs = [ImageOps.grayscale(sprite.resize((size, size), RESAMPLE)) for sprite in sprites]
        margin, center = size//5, size//2
        rows = range(center-size//16, center+size//16+1)
        for grid, expected in zip(thumbs[:2], (1, 2), strict=True):
            if any(glyph_runs(grid, y, margin, size-margin, 175) != expected for y in rows):
                raise ValueError(f'One and two lanterns merge at {size}px')
        split = max(thumbs[1].getpixel((x, y)) for y in rows for x in (center-1, center))
        single = min(thumbs[0].getpixel((x, y)) for y in rows for x in (center-1, center))
        if single-split < 65:
            raise ValueError(f'Center gap lacks grayscale contrast at {size}px')
        masks = [{idx for idx, value in enumerate(grid.crop((margin, margin, size-margin, size-margin)).tobytes())
                  if value >= 175} for grid in thumbs]
        changed = min(len(left ^ right) for left, right in combinations(masks, 2))
        if changed < 12:
            raise ValueError(f'Small glyphs are too similar at {size}px')
        result[str(size)] = {'glyphRunsWave1Wave2': (1, 2), 'minimumPairwiseDifferencePx': changed,
                             'minSingleCenterLuma': single, 'maxDoubleGapLuma': split, 'lumaThreshold': 175}
    return result


def review(sprites):
    board = Image.new('RGBA', (570, 317))
    draw = ImageDraw.Draw(board)
    font = ImageFont.load_default(size=13)
    themes = (('#234a3a', '#fff0cc', False), ('#faecd0', '#28473a', False), ('#343434', '#eee', True))
    for index, (bg, fg, gray) in enumerate(themes):
        top = index*104
        draw.rectangle((0, top, board.width-1, top+103), fill=bg)
        for column, ((_, name, _, _), sprite) in enumerate(zip(WAVES, sprites, strict=True)):
            x = column*190+95
            visible = SHARED['grayscale'](sprite) if gray else sprite
            draw.text((x, top+76), name, anchor='mm', fill=fg, font=font)
            for size, offset in ((64, -44), (32, 19), (16, 58)):
                sample = visible.resize((size, size), RESAMPLE)
                board.alpha_composite(sample, (x+offset-size//2, top+39-size//2))
    draw.rectangle((0, 312, 569, 316), fill='#343434')
    return board.convert('RGB')


def build(check):
    provenance = source_proof()
    with Image.open(MASTER) as raw:
        if raw.mode != 'RGBA' or raw.size != (2172, 724) or raw.getchannel('A').getextrema() != (0, 255):
            raise ValueError('Expected the untouched transparent 3x1 master')
        assets = [normalized(raw, (i*724, 0, (i+1)*724, 724)) for i in range(3)]
    sprites = [sprite for sprite, _ in assets]
    boundary = match_outline(sprites)
    readability = small_checks(sprites)
    export = SHARED['export_image']
    atlas = Image.new('RGBA', (3*CANVAS, CANVAS))
    exports = []
    for index, ((slug, description, total, boss), (sprite, record)) in enumerate(zip(WAVES, assets, strict=True)):
        rect = (index*CANVAS, 0, CANVAS, CANVAS)
        atlas.paste(sprite, rect[:2])
        entry = export(HERE / f'{slug}.png', sprite, check)
        exports.append({**entry, **record, 'wave': index+1, 'glyph': description, 'monstersAtSpawn': total,
                        'containsBoss': boss, 'atlasRectXYWH': rect})
    atlas_file = HERE / 'wave-badges-atlas.png'
    atlas_entry = export(atlas_file, atlas, check)
    with Image.open(atlas_file) as decoded:
        for sprite, entry in zip(sprites, exports, strict=True):
            x, y, w, h = entry['atlasRectXYWH']
            if decoded.crop((x, y, x+w, y+h)).tobytes() != sprite.tobytes():
                raise ValueError('Atlas cut does not restore badge bytes')
    manifest = {
        'schemaVersion': 1, 'effect': 'adventure wave UI badges', 'event': 'wave', 'eventField': 'wave',
        'canvasWH': (CANVAS, CANVAS), 'anchorTopLeftPx': PIVOT, 'normalizedAnchor': (.5, .5),
        'source': provenance, 'buildDependencies': [file_record(SHARED_PATH)], 'commonAlphaBoundary': boundary,
        'numericWaveTextProvidedByClient': True, 'exports': exports, 'atlas': atlas_entry,
        'preview': {**export(HERE / 'scale-preview.png', review(sprites), check), 'commonViewSizesPx': (64, 32, 16),
                    'grayGlyphChecks': readability},
        'userVisualAccepted': False, 'runtimeVerified': False,
    }
    SHARED['persist'](HERE / 'manifest.json', (json.dumps(manifest, ensure_ascii=False, indent=2)+'\n').encode(), check)
    print(f'3 RGBA wave badges with identical circular alpha; 32/16px grayscale separability {readability}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    build(parser.parse_args().check)
