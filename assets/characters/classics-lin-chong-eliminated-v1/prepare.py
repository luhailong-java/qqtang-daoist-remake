"""Export and check Lin Chong's four in-match elimination directions."""

import argparse
from io import BytesIO
import json
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageFont


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
NORMALIZER = HERE.parent / 'classics-hurt-directions-v1' / 'prepare.py'
SHARED = runpy.run_path(str(NORMALIZER))
SIZE = SHARED['SIZE']
ANCHOR = SHARED['ANCHOR']
DIRECTIONS = SHARED['DIRECTIONS']
STANDING = HERE.parent / 'classics-independent-battle-v1' / 'lin-chong'
FACING = {'e': 'Right', 'n': 'Back', 'w': 'Left', 's': 'Front'}


def identity(path, data):
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': SHARED['sha'](data)}


def export(name, data, check):
    path = HERE / name
    if check:
        if path.read_bytes() != data:
            raise ValueError(f'Replay differs: {name}')
    else:
        path.write_bytes(data)
    return identity(path, data)


def visible_alpha(shape):
    return shape.getchannel('A').point(lambda value: 255 if value >= 16 else 0)


def costume_top(shape):
    crown_column = visible_alpha(shape).crop((114, 0, 143, ANCHOR[1]))
    box = crown_column.getbbox()
    if not box:
        raise ValueError('Missing costume in the central column')
    return box[1]


def compare(standing, eliminated):
    panel = Image.new('RGB', (704, 334), '#253d3c')
    labels = ImageDraw.Draw(panel)
    font = ImageFont.load_default(size=14)
    side = 136
    for column, direction in enumerate(DIRECTIONS):
        x = 91 + 151 * column
        labels.text((x + side // 2, 8), f'{direction.upper()} · {FACING[direction]}',
                    anchor='mt', font=font, fill='#f5e8cf')
        for y, frame in ((30, standing[column]), (181, eliminated[column])):
            floor = y + round(side * ANCHOR[1] / SIZE)
            labels.line((x, floor, x + side, floor), fill='#789281')
            thumb = frame.resize((side, side), Image.Resampling.LANCZOS)
            panel.paste(thumb, (x, y), thumb.getchannel('A'))
    for row, name in enumerate(('Standing', 'Eliminated')):
        labels.text((13, 87 + row * 151), name, fill='#f5e8cf', font=font)
    return panel


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    check = parser.parse_args().check
    registration_path = HERE / 'registration.json'
    setup = json.loads(registration_path.read_bytes())
    master = HERE / 'master-v1.png'
    references = SHARED['validate_master'](master, setup['sha256'])
    master_bytes = master.read_bytes()
    atlas = Image.new('RGBA', (SIZE * 2, SIZE * 2))
    comparisons, frames, standing, eliminated = [], [], [], []
    with Image.open(BytesIO(master_bytes)) as source:
        if source.mode != 'RGBA' or source.size != tuple(setup['sourceSize']) or source.width % 2 or source.height % 2:
            raise ValueError('Expected the intact transparent 2x2 source sheet')
        if source.getchannel('A').getextrema() != (0, 255):
            raise ValueError('Elimination source lost its transparent or opaque pixels')
        cell_w, cell_h = source.width // 2, source.height // 2
        for index, direction in enumerate(DIRECTIONS):
            standing_path = STANDING / f'{direction}.png'
            stand_bytes = standing_path.read_bytes()
            guide = identity(standing_path, stand_bytes)
            if guide != references[index]:
                raise ValueError(f'The comparison image differs from the submitted {direction} reference')
            comparisons.append({**guide, 'direction': direction.upper()})
            with Image.open(BytesIO(stand_bytes)) as old:
                if old.mode != 'RGBA' or old.size != (SIZE, SIZE):
                    raise ValueError(f'Unexpected standing source size in direction {direction}')
                standing.append(old.copy())
            column, row = index % 2, index // 2
            rect = (column * cell_w, row * cell_h, (column + 1) * cell_w, (row + 1) * cell_h)
            pose = setup['directions'][direction]
            pivot, contact, scale = pose['pivotXY'], pose['contactXY'], pose['scale']
            sprite, source_visible, visible = SHARED['normalize'](source.crop(rect), pivot, contact, scale)
            contact_x, contact_y = [root + round((point - ref) * scale)
                                    for root, point, ref in zip(ANCHOR, contact, pivot, strict=True)]
            alpha = sprite.getchannel('A')
            if alpha.getextrema() != (0, 255) or not 221 <= visible[3] <= 227:
                raise ValueError(f'The exported {direction} sprite lost transparency or ground contact')
            sample = alpha.crop((contact_x - 3, contact_y - 4, contact_x + 4, contact_y + 3))
            if sample.getextrema()[1] < 180:
                raise ValueError(f'The exported support point is off the {direction} sprite')
            drop = costume_top(sprite) - costume_top(standing[-1])
            if drop < 18:
                raise ValueError(f'Elimination does not read distinctly from standing in direction {direction}: {drop}px')
            eliminated.append(sprite)
            x, y = column * SIZE, row * SIZE
            atlas.paste(sprite, (x, y))
            if atlas.crop((x, y, x + SIZE, y + SIZE)).tobytes() != sprite.tobytes():
                raise ValueError(f'Atlas changes pixels in direction {direction}')
            frame = export(f'eliminated-{direction}.png', SHARED['png'](sprite), check)
            frames.append({**frame, 'direction': direction.upper(), 'facing': FACING[direction], 'sizePx': sprite.size,
                           'anchorTopLeftPx': ANCHOR, 'supportTopLeftPx': (contact_x, contact_y),
                           'sourceRectLTRB': rect, 'sourceAlpha8BoxLTRB': source_visible, 'frameAlpha16BoxLTRB': visible,
                           'atlasRectXYWH': (x, y, SIZE, SIZE), 'sourceScale': scale, 'crownColumnDropPx': drop,
                           'sourcePivotCellRelativePx': pivot, 'sourceSupportCellRelativePx': contact})

    if len(set(frame['sha256'] for frame in frames)) != len(DIRECTIONS):
        raise ValueError('At least two directions have duplicate artwork')
    sheet = export('eliminated-atlas.png', SHARED['png'](atlas), check)
    preview = export('direction-comparison.png', SHARED['png'](compare(standing, eliminated)), check)
    proof = {
        'schemaVersion': 1, 'identity': 'lin-chong', 'combatState': 'eliminated', 'keyframesPerDirection': 1,
        'anchorTopLeftPx': ANCHOR, 'anchorBottomLeftNormalized': (0.5, 0.125),
        'master': {**identity(master, master_bytes), 'mode': 'RGBA', 'sizePx': setup['sourceSize']},
        'registration': identity(registration_path, registration_path.read_bytes()), 'imageInputs': references,
        'buildDependencies': [identity(NORMALIZER, NORMALIZER.read_bytes())], 'frames': frames,
        'atlas': {**sheet, 'mode': 'RGBA', 'width': atlas.width, 'height': atlas.height},
        'preview': {**preview, 'seamInputs': comparisons}, 'productionDurationAssigned': False,
        'userVisualAccepted': False,
    }
    export('manifest.json', (json.dumps(proof, indent=2) + '\n').encode('utf-8'), check)
    print(f'Four distinct Lin Chong eliminated RGBA frames, four exact cuts, anchor {ANCHOR}, '
          f'central silhouette drops {[frame["crownColumnDropPx"] for frame in frames]} px')


if __name__ == '__main__':
    main()
