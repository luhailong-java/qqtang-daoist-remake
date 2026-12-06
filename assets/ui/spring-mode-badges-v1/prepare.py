"""Build and verify six Spring arena mode icons and their small-size comparison."""

import argparse
from itertools import combinations
import json
from pathlib import Path
import runpy

from PIL import Image, ImageChops, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SHARED = runpy.run_path(str(ROOT / 'assets/characters/classics-hurt-directions-v1/prepare.py'))
write, png, sha = (SHARED[key] for key in ('write', 'png', 'sha'))
MASTER = HERE / 'master-v1.png'
MODES = ('classic', 'brawl', 'bun', 'soccer', 'push', 'adventure')
SIZE = 128


def evidence(path):
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': sha(path.read_bytes())}


def normalize(cell):
    alpha = cell.getchannel('A').point(lambda value: max(0, min(255, round((value-80)*255/(250-80)))))
    bounds = alpha.getbbox()
    if not bounds or min(bounds[0], bounds[1], cell.width-bounds[2], cell.height-bounds[3]) < 6:
        raise ValueError(f'Icon crosses an atlas cell boundary: {bounds}')
    cell.putalpha(alpha)
    trimmed = cell.crop(bounds)
    if abs(trimmed.width/trimmed.height-1) > 0.10:
        raise ValueError(f'Round badge is too far off circle: {bounds}')
    trimmed.thumbnail((112,112), Image.Resampling.LANCZOS)
    frame = Image.new('RGBA', (SIZE,SIZE))
    frame.paste(trimmed, ((SIZE-trimmed.width)//2, (SIZE-trimmed.height)//2))
    if frame.getchannel('A').getextrema() != (0,255):
        raise ValueError('Icon export lost its opaque interior or transparency')
    return frame, bounds


def comparison(frames):
    board = Image.new('RGBA', (522, 244), '#234638')
    font = ImageFont.load_default(size=13)
    draw = ImageDraw.Draw(board)
    for col, label in enumerate(MODES):
        draw.text((96+70*col, 8), label, font=font, fill='#f8e7c2', anchor='mt')
    reduced = []
    for row, size in enumerate((32,24,16)):
        y = 26+71*row
        draw.text((8, y+25), f'{size}px', font=font, fill='#f8e7c2')
        for col, frame in enumerate(frames):
            x = 62+70*col
            mini = frame.resize((size,size), Image.Resampling.LANCZOS)
            light = Image.new('RGBA', (size,size), '#eee1bd')
            light.alpha_composite(mini)
            board.alpha_composite(light, (x+(67-size)//2, y))
            board.alpha_composite(mini, (x+(67-size)//2, y+34))
            if size == 16:
                reduced.append(light.convert('L').crop((4,4,12,12)))
    separations = [sum(pixel > 20 for pixel in ImageChops.difference(a,b).get_flattened_data())
                   for a,b in combinations(reduced,2)]
    if min(separations) < 6:
        raise ValueError(f'Two mode glyphs are too similar at 16 pixels: {min(separations)}')
    return board.convert('RGB'), min(separations)


def build(check):
    master = evidence(MASTER)
    initial = MASTER.with_name('master-source.png')
    SHARED['validate_master'](initial, evidence(initial)['sha256'])
    refs = SHARED['validate_master'](MASTER, master['sha256'])
    atlas = Image.new('RGBA', (3*SIZE,2*SIZE))
    records, pictures = [], []
    with Image.open(MASTER) as source:
        if source.mode != 'RGBA':
            raise ValueError('Master must preserve actual alpha')
        for i, mode in enumerate(MODES):
            col, row = i%3, i//3
            cell = (col*source.width//3, row*source.height//2, (col+1)*source.width//3, (row+1)*source.height//2)
            frame, bounds = normalize(source.crop(cell))
            path = write(HERE / f'{mode}.png', png(frame), check)
            pictures.append(frame)
            atlas.paste(frame, (col*SIZE, row*SIZE))
            records.append({**path, 'modeId': mode, 'sourceCellLTRB': cell, 'sourceCellAlphaLTRB': bounds,
                            'atlasRectXYWH': (col*SIZE, row*SIZE, SIZE, SIZE)})
    atlas_path = HERE / 'mode-atlas.png'
    atlas_info = write(atlas_path, png(atlas), check)
    with Image.open(atlas_path) as decoded:
        for record, frame in zip(records,pictures,strict=True):
            x,y,w,h = record['atlasRectXYWH']
            if decoded.crop((x,y,x+w,y+h)).tobytes() != frame.tobytes():
                raise ValueError('Atlas re-cut differs')
    preview, min_delta = comparison(pictures)
    result = {'schemaVersion': 1, 'target': 'mode-filter-mode-labels-and-room-cards',
              'canvasSize': (SIZE,SIZE), 'master': master, 'actualInputs': refs,
              'atlas': atlas_info, 'frames': records, 'preview': write(HERE / 'scale-preview.png', png(preview), check),
              'minGrayGlyphChangedPixels16': min_delta, 'userVisualAccepted': False, 'runtimeAdopted': False}
    write(HERE / 'manifest.json', (json.dumps(result,indent=2)+'\n').encode(), check)
    print(f'6 transparent mode icons, exact atlas and minimum 16-pixel glyph difference {min_delta}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    build(parser.parse_args().check)
