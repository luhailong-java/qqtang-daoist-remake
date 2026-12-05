"""Export and replay the four states of the Spring Festival desert wind-bell marker."""

import argparse
import hashlib
from io import BytesIO
import json
from pathlib import Path
import runpy

from PIL import Image, ImageChops, ImageDraw, ImageFont


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
MASTER = HERE / 'master-v1.png'
SAND = ROOT / 'assets/maps/desert/pieces/1001-sand-ground.png'
SHARED = HERE.parent / 'spring-festival-snow-braziers-v1' / 'prepare.py'
ART = runpy.run_path(str(SHARED))
SIZE = ART['SIZE']
ANCHOR = ART['ANCHOR']
STATES = ('intact', 'cracked', 'fallen', 'remnant')
SIZES = (100, 64, 40)


def identity(path, data):
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': hashlib.sha256(data).hexdigest()}


def write(path, data, check):
    if check:
        if path.read_bytes() != data:
            raise ValueError(f'Replay differs: {path.name}')
    else:
        path.write_bytes(data)
    return identity(path, data)


def png(name, image, check):
    stream = BytesIO()
    image.save(stream, 'PNG', optimize=True)
    return {**write(HERE / name, stream.getvalue(), check), 'sizePx': list(image.size)}


def source():
    evidence = json.loads(MASTER.with_suffix('.png.generation.json').read_bytes())
    raw = MASTER.read_bytes()
    master = identity(MASTER, raw)
    if evidence['route'] != 'builtin' or master['sha256'] != evidence['sha256']:
        raise ValueError('Original master differs from the live generation record')
    for record in [evidence['prompt'], evidence['submission'], evidence['returnedMetadata'], *evidence['references']]:
        material = ROOT / record['file']
        if identity(material, material.read_bytes())['sha256'] != record['sha256']:
            raise ValueError(f'Changed generation input: {record["file"]}')
    with Image.open(BytesIO(raw)) as image:
        if image.mode != 'RGBA' or image.getchannel('A').getextrema() != (0, 255):
            raise ValueError('The master must contain clear and opaque RGBA pixels')
        return image.copy(), {**master, 'sizePx': list(image.size), 'imageInputs': evidence['references']}


def preview(sprites):
    board = Image.new('RGB', (498, 267), '#214143')
    ink = ImageDraw.Draw(board)
    font = ImageFont.load_default(size=13)
    titles = ('Intact', 'Cracked', 'Fallen', 'Remnant')
    with Image.open(SAND) as source:
        sand = Image.new('RGBA', source.size, '#edc783')
        sand.alpha_composite(source.convert('RGBA'))
    paper = Image.new('RGBA', (100, 100), '#eee1c9')
    rows = ((100, 34, paper), (64, 144, sand), (40, 219, sand))
    differences = {}
    for size, y, ground in rows:
        ink.text((8, y + size // 2), str(size), font=font, fill='#f6e7c9', anchor='lm')
        samples = [ART['composite_size'](sprite, ground, size) for sprite in sprites]
        for index, (title, sample) in enumerate(zip(titles, samples, strict=True)):
            x = 48 + index * 111
            if size == SIZES[0]:
                ink.text((x + 50, 13), title, font=font, fill='#f6e7c9', anchor='mt')
            board.paste(sample, (x + (100 - size) // 2, y))
        if size < SIZES[0]:
            counts = [ART['changed_pixels'](left, right) for left, right in zip(samples[:-1], samples[1:], strict=True)]
            if min(counts) < 35:
                raise ValueError(f'Adjacent silhouettes are difficult to tell apart at {size} pixels: {counts}')
            differences[str(size)] = counts
    return board, differences


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    check = parser.parse_args().check
    master, evidence = source()
    pieces = list(ART['crop_regions'](master))
    scale = 180 / max(region.width for region, _ in pieces)
    atlas = Image.new('RGBA', (2 * SIZE, 2 * SIZE))
    sprites, records = [], []
    for index, (state, (region, crop)) in enumerate(zip(STATES, pieces, strict=True)):
        sprite, alpha_bounds, offset = ART['align'](region, scale)
        x, y = index % 2 * SIZE, index // 2 * SIZE
        atlas.paste(sprite, (x, y))
        sprites.append(sprite)
        records.append({'state': state, **png(f'desert-windbell-{state}.png', sprite, check), **crop,
                        'atlasRectXYWH': [x, y, SIZE, SIZE], 'alpha8BoundsLTRB': alpha_bounds,
                        'placementXY': offset, 'groundAnchorPxTopLeft': list(ANCHOR)})
        if atlas.crop((x, y, x + SIZE, y + SIZE)).tobytes() != sprite.tobytes():
            raise ValueError(f'Atlas re-slicing changed the sprite: {state}')

    heights = [entry['alpha8BoundsLTRB'][3] - entry['alpha8BoundsLTRB'][1] for entry in records]
    intact, cracked, fallen, remnant = heights
    if abs(cracked - intact) > 6 or not (.45 < fallen / intact < .76 and remnant / intact < .26):
        raise ValueError(f'The silhouette progression does not match the four states: {heights}')
    upright_feet = [frame.getchannel('A').crop((0, 194, 256, 220)) for frame in sprites[:2]]
    if sum(ImageChops.difference(*upright_feet).histogram()[48:]) > 150:
        raise ValueError('The cracked arch foot jumps relative to the intact state')
    opening_samples = [frame.getchannel('A').crop((87, 85, 166, 155)).histogram()[0] for frame in sprites[:2]]
    if min(opening_samples) < 180:
        raise ValueError(f'The door opening does not reveal the ground behind it: {opening_samples}')
    board, differences = preview(sprites)
    manifest = {
        'schemaVersion': 1,
        'artId': 'spring-desert-windbell-marker',
        'source': evidence,
        'exportScale': scale,
        'layout': {'footprintCells': [1, 1], 'groundAnchorPxTopLeft': list(ANCHOR),
                   'pivotNormalizedBottomLeft': [0.5, (SIZE - ANCHOR[1]) / SIZE],
                   'mapPreviewTileSizesPx': [40, 64], 'collisionAndStatePlacementDefinedByHost': True},
        'states': records,
        'atlas': png('desert-windbell-atlas.png', atlas, check),
        'preview': {**png('desert-windbell-preview.png', board, check),
                    'groundImage': identity(SAND, SAND.read_bytes()), 'sizesPx': list(SIZES),
                    'adjacentChangedPixelsAtRgbDelta25': differences},
        'buildDependencies': [identity(SHARED, SHARED.read_bytes())],
        'uprightOpeningAlpha0SamplePx': opening_samples,
        'userVisualAccepted': False,
    }
    payload = json.dumps(manifest, ensure_ascii=False, indent=2).encode('utf-8') + b'\n'
    write(HERE / 'manifest.json', payload, check)
    print(f'4 desert wind-bell RGBA states, exact atlas replay, ground anchor {ANCHOR}, '
          f'heights {heights}, clear arch openings {opening_samples}, small-sand-context differences {differences}')


if __name__ == '__main__':
    main()
