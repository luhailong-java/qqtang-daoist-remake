"""Export the four Spring heroes' bubble-placement frames and replay their APNGs."""

import argparse
import json
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
HURT = HERE.parent / 'classics-hurt-directions-v1' / 'prepare.py'
ZHUGE = HERE.parent / 'classics-zhuge-liang-bubble-place-v1' / 'prepare.py'
SHARED = runpy.run_path(str(HURT))
REFERENCE = runpy.run_path(str(ZHUGE))
STANDING = SHARED['STANDING']
SIZE, GROUND = SHARED['SIZE'], SHARED['ANCHOR']
write, png, sha = (SHARED[name] for name in ('write', 'png', 'sha'))
DIRECTIONS = ('e', 'n', 'w', 's')

# Common scale per character and visible source-cell boot coordinates.
REGISTRATION = {
    'guan-yu': (0.350, ((321, 524, 260), (305, 521, 237), (338, 516, 268), (324, 515, 217))),
    'lin-chong': (0.354, ((312, 526, 250), (298, 524, 220), (342, 527, 416), (312, 524, 222))),
    'sun-wukong': (0.365, ((290, 516, 192), (306, 515, 198), (339, 510, 224), (314, 511, 190))),
    'zhao-yun': (0.353, ((334, 528, 272), (260, 528, 182), (335, 504, 267), (309, 499, 218))),
}


def evidence(path):
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': sha(path.read_bytes())}


def add_contact(board, labels, row, slug, pictures):
    top = row * 104
    labels.text((10, top+12), slug, fill='#f8e7c2', font=ImageFont.load_default(size=14))
    for i, (direction, standing, pose) in enumerate(pictures):
        x = 108+i*145
        labels.text((x+68, top+9), direction.upper(), fill='#f8e7c2', anchor='mt')
        if i % 2:
            labels.rectangle((x, top+26, x+136, top+96), fill='#eddfbf')
        ground = top+27+round(68*GROUND[1]/SIZE)
        labels.line((x, ground, x+136, ground), fill='#859884')
        for frame_index, sprite in enumerate((standing, pose)):
            board.alpha_composite(sprite.resize((68, 68), Image.Resampling.LANCZOS),
                                  (x+frame_index*69, top+27))


def build(check):
    characters = []
    board = Image.new('RGBA', (694, 104*len(REGISTRATION)), '#234438')
    labels = ImageDraw.Draw(board)
    for row, (slug, (scale, registrations)) in enumerate(REGISTRATION.items()):
        home = HERE / slug
        master = home / 'master-v1.png'
        source = evidence(master)
        inputs = SHARED['validate_master'](master, source['sha256'])
        frames, pictures = [], []
        atlas = Image.new('RGBA', (2*SIZE, 2*SIZE))
        with Image.open(master) as sheet:
            if sheet.mode != 'RGBA' or sheet.size != (1254, 1254):
                raise ValueError(f'Expected a 1254-square RGBA source for {slug}')
            side = sheet.width // 2
            for i, (direction, (pivot_x, floor_y, boot_x)) in enumerate(zip(DIRECTIONS, registrations, strict=True)):
                col, line = i % 2, i // 2
                rect = (col*side, line*side, (col+1)*side, (line+1)*side)
                pivot, boot = (pivot_x, floor_y), (boot_x, floor_y)
                sprite, source_bounds, bounds = SHARED['normalize'](sheet.crop(rect), pivot, boot, scale)
                if abs(bounds[3]-GROUND[1]) > 3:
                    raise ValueError(f'Sprite baseline has shifted: {slug}/{direction} {bounds}')
                x, y = col*SIZE, line*SIZE
                atlas.paste(sprite, (x, y))
                frame = write(home / f'place-{direction}.png', png(sprite), check)
                stand_path = STANDING / slug / f'{direction}.png'
                with Image.open(stand_path) as original:
                    if original.mode != 'RGBA' or original.size != sprite.size:
                        raise ValueError(f'Incompatible standing frame: {stand_path}')
                    standing = original.copy()
                if standing.tobytes() == sprite.tobytes():
                    raise ValueError(f'Placement artwork duplicates standing: {slug}/{direction}')
                preview = write(home / f'{direction}-place-preview.apng', REFERENCE['motion'](standing, sprite), check)
                stand = evidence(stand_path)
                frames.append({**frame, 'direction': direction.upper(), 'sourceCellLTRB': rect,
                               'sourceAlpha8LTRB': source_bounds, 'frameAlpha16LTRB': bounds,
                               'sourcePivotXY': pivot, 'sourceBootXY': boot, 'atlasRectXYWH': (x, y, SIZE, SIZE),
                               'preview': {**preview, 'order': (stand, frame, stand)}})
                pictures.append((direction, standing, sprite))
        atlas_path = home / 'place-atlas.png'
        atlas_record = write(atlas_path, png(atlas), check)
        with Image.open(atlas_path) as decoded:
            for entry, (_, _, sprite) in zip(frames, pictures, strict=True):
                x, y, w, h = entry['atlasRectXYWH']
                if decoded.crop((x,y,x+w,y+h)).tobytes() != sprite.tobytes():
                    raise ValueError(f'Atlas re-cut differs: {slug}/{entry["direction"]}')
        characters.append({'identity': slug, 'master': source, 'actualInputs': inputs,
                           'sourceScale': scale, 'atlas': atlas_record, 'frames': frames})
        add_contact(board, labels, row, slug, pictures)
    output = {
        'schemaVersion': 1, 'state': 'bubble-place', 'gameEvent': 'bubble-placed',
        'canvasSize': (SIZE, SIZE), 'groundAnchorTopLeftPx': GROUND, 'anchorBottomLeftNormalized': (0.5, 0.125),
        'previewFrameTimesMs': REFERENCE['TIMES'], 'userVisualAccepted': False, 'runtimeAdopted': False,
        'characters': characters, 'dependencies': [evidence(path) for path in (HURT, ZHUGE)],
        'contact': write(HERE / 'place-contact.png', png(board.convert('RGB')), check),
    }
    write(HERE / 'manifest.json', (json.dumps(output, indent=2)+'\n').encode(), check)
    print(f'{len(characters)} heroes, {len(characters)*len(DIRECTIONS)} transparent poses and pixel-exact APNGs')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    build(parser.parse_args().check)
