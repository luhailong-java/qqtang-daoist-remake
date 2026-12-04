"""Export the Spring Festival water obstacle states and verify their sources."""

import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
WATER = ROOT / 'assets/maps/water/pieces/5001-water-ground-v2.png'
SIZE = 256
ANCHOR = (128, 220)
STATES = ('intact', 'cracked', 'broken', 'remnant')
RESAMPLE = Image.Resampling.LANCZOS


def identify(path, data):
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': sha256(data).hexdigest()}


def write(path, data, check):
    if check:
        if path.read_bytes() != data:
            raise ValueError(f'Replay differs: {path.name}')
    else:
        path.write_bytes(data)
    return identify(path, data)


def save_png(name, image, check):
    output = BytesIO()
    image.save(output, 'PNG', optimize=True)
    return {**write(HERE / name, output.getvalue(), check), 'size': list(image.size)}


def load_master(filename):
    source = HERE / filename
    data = identify(source, source.read_bytes())
    meta = source.with_name(filename + '.generation.json')
    provenance = json.loads(meta.read_bytes())
    if provenance['sha256'] != data['sha256'] or provenance['route'] != 'builtin':
        raise ValueError(f'Source differs from its recorded generation: {source.name}')
    for entry in [provenance['prompt'], provenance['submission'], provenance['returnedMetadata'],
                  *provenance['references']]:
        if sha256((ROOT / entry['file']).read_bytes()).hexdigest() != entry['sha256']:
            raise ValueError(f'Changed source dependency: {entry["file"]}')
    with Image.open(source) as opened:
        if opened.mode != 'RGBA' or opened.getchannel('A').getextrema() != (0, 255):
            raise ValueError(f'Expected original art with genuine alpha: {source.name}')
        return opened.copy(), {**data, 'size': list(opened.size), 'imageInputs': provenance['references']}


def sprite_region(source, rect):
    region = source.crop(rect)
    alpha = region.getchannel('A')
    bounds = alpha.point(lambda value: 255 if value >= 8 else 0).getbbox()
    if not bounds:
        raise ValueError(f'Missing opaque art: {rect}')
    left, top, right, bottom = bounds
    if min(left, top, region.width - right, region.height - bottom) < 20:
        raise ValueError(f'Sprite exceeds the expected source gutter: {rect}')
    region.putalpha(alpha.point(lambda value: value if value >= 8 else 0))
    return region.crop(bounds), [left + rect[0], top + rect[1], right + rect[0], bottom + rect[1]]


def center_and_align(region, scale):
    width, height = (round(dimension * scale) for dimension in region.size)
    if width >= SIZE or height >= ANCHOR[1]:
        raise ValueError(f'Sprite exceeds the target canvas: {width}x{height}')
    output = Image.new('RGBA', (SIZE, SIZE))
    offset = (ANCHOR[0] - width // 2, ANCHOR[1] - height)
    output.alpha_composite(region.resize((width, height), RESAMPLE), offset)
    alpha = output.getchannel('A')
    if alpha.getextrema() != (0, 255):
        raise ValueError('Original transparency or opacity was lost')
    box = alpha.point(lambda value: 255 if value >= 8 else 0).getbbox()
    if abs(box[3] - ANCHOR[1]) > 1 or abs(box[0] + box[2] - ANCHOR[0] * 2) > 2:
        raise ValueError(f'Export alignment drifts: {box}')
    return output, box, offset


def preview(sprites):
    card = Image.new('RGB', (493, 267), '#163b3c')
    draw = ImageDraw.Draw(card)
    font = ImageFont.load_default(size=14)
    scales = ((100, 34), (64, 143), (40, 218))
    for size, y in scales:
        draw.text((9, y + size // 2), str(size), anchor='lm', fill='#f9e6bc', font=font)
    with Image.open(WATER) as source:
        ground = source.convert('RGBA')
    for index, (state, sprite) in enumerate(zip(STATES, sprites, strict=True)):
        x = 48 + index * 110
        draw.text((x + 50, 13), state.title(), anchor='mt', fill='#f9e6bc', font=font)
        large = Image.new('RGBA', (scales[0][0], scales[0][0]), '#eadcbb')
        large.alpha_composite(sprite.resize(large.size, RESAMPLE))
        card.paste(large, (x, scales[0][1]))
        for size, y in scales[1:]:
            tile = ground.resize((size, size), RESAMPLE)
            tile.alpha_composite(sprite.resize((size, size), RESAMPLE))
            card.paste(tile, (x + (large.width - size) // 2, y))
    return card


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    atlas, atlas_source = load_master('master-v1.png')
    remnant, remnant_source = load_master('remnant-master-v1.png')
    if atlas.width != atlas.height or atlas.width % 2:
        raise ValueError(f'Expected a square 2x2 atlas, got {atlas.size}')
    cell = atlas.width // 2
    rects = [(0, 0, cell, cell), (cell, 0, cell * 2, cell), (0, cell, cell, cell * 2)]
    regions = [sprite_region(atlas, rect) for rect in rects]
    main_scale = 180 / max(region.width for region, _ in regions)
    debris = sprite_region(remnant, (0, 0, remnant.width, remnant.height))
    pieces = [*regions, debris]
    scales = [main_scale] * len(regions) + [166 / debris[0].width]
    sources = [atlas_source] * len(regions) + [remnant_source]
    sprites, exports = [], []
    for index, (state, (region, source_bounds), scale, source) in enumerate(
        zip(STATES, pieces, scales, sources, strict=True)
    ):
        sprite, bounds, offset = center_and_align(region, scale)
        sprites.append(sprite)
        output = save_png(f'lotus-pier-stone-{state}.png', sprite, args.check)
        exports.append({'id': state, **output, 'source': source['file'], 'sourceBoundsLTRB': source_bounds,
                        'uniformScale': scale, 'canvasPlacementXY': list(offset), 'groundAnchorXY': list(ANCHOR),
                        'alpha8BoundsLTRB': list(bounds), 'alphaRange': [0, 255], 'stateIndex': index})
    opaque_heights = [item['alpha8BoundsLTRB'][3] - item['alpha8BoundsLTRB'][1] for item in exports]
    intact, cracked, broken, residual = opaque_heights
    if abs(intact - cracked) > 4 or broken > intact * .73 or residual > intact * .22:
        raise ValueError(f'Visual silhouettes do not express the four obstruction stages: {opaque_heights}')
    if len({item['sha256'] for item in exports}) != len(STATES):
        raise ValueError('Obstacle states must be visually distinct')
    contact = save_png('water-states-preview.png', preview(sprites), args.check)
    report = {'schemaVersion': 1, 'artId': 'spring-lotus-pier-stone', 'sourceImages': [atlas_source, remnant_source],
              'exports': exports, 'preview': {**contact, 'groundImage': identify(WATER, WATER.read_bytes()),
                                              'independentTilePreviewPx': 64, 'sourceMapTilePreviewPx': 40},
              'layout': {'footprintCells': [1, 1], 'tileRelativeXY': [0, 0], 'groundAnchorPxTopLeft': list(ANCHOR),
                         'groundAnchorNormalizedTopLeft': [.5, 220 / 256],
                         'groundAnchorNormalizedBottomLeft': [.5, 36 / 256],
                         'hostOwnsCollisionAndStateTiming': True},
              'visualApprovedByUser': False}
    write(HERE / 'manifest.json', (json.dumps(report, indent=2) + '\n').encode(), args.check)
    print(f'{len(exports)} unique RGBA states at 256 px, one-cell footprint, height progression {opaque_heights}; preview at 64 and 40 px')


if __name__ == '__main__':
    main()
