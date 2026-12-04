"""Export and replay the cardinal hurt sprites, trimless sheets, and art preview."""

import argparse
import hashlib
import io
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
STANDING = HERE.parent / 'classics-independent-battle-v1'
CAST = ('guan-yu', 'lin-chong', 'sun-wukong', 'zhao-yun')
DIRECTIONS = ('e', 'n', 'w', 's')
SIZE = 256
ANCHOR = (128, 224)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def png(image):
    data = io.BytesIO()
    image.save(data, format='PNG', optimize=True)
    return data.getvalue()


def write(path, data, check):
    if check:
        if path.read_bytes() != data:
            raise ValueError(f'Replay differs: {path.relative_to(HERE)}')
    else:
        path.write_bytes(data)
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': sha(data)}


def validate_master(path, expected):
    source = json.loads(path.with_name(path.name + '.generation.json').read_bytes())
    if source['sha256'] != expected or sha(path.read_bytes()) != expected or source['route'] != 'builtin':
        raise ValueError(f'Untracked image generation: {path}')
    for item in [source['prompt'], source['submission'], source['returnedMetadata'], *source['references']]:
        if sha((ROOT / item['file']).read_bytes()) != item['sha256']:
            raise ValueError(f'Changed evidence: {item["file"]}')
    return [{'file': item['file'], 'sha256': item['sha256']} for item in source['references']]


def normalize(cell, source_xy, boot_xy, scale):
    alpha = cell.getchannel('A').point(lambda value: value if value >= 8 else 0)
    bounds = alpha.getbbox()
    if not bounds or min(bounds[0], bounds[1], cell.width-bounds[2], cell.height-bounds[3]) < 4:
        raise ValueError('A visible source silhouette reaches its cell edge')
    x, y = boot_xy
    if not (0 <= x < cell.width and 0 <= y < cell.height):
        raise ValueError('Boot sample is outside its source cell')
    support = alpha.crop((max(0, x-12), max(0, y-8), min(cell.width, x+13), min(cell.height, y+6)))
    if support.getextrema()[1] < 192:
        raise ValueError(f'No visible boot contact near {boot_xy}')
    cell.putalpha(alpha)
    scaled = cell.resize(tuple(round(side*scale) for side in cell.size), Image.Resampling.LANCZOS)
    rendered = Image.new('RGBA', (SIZE, SIZE))
    offset = tuple(target-round(source*scale) for target, source in zip(ANCHOR, source_xy, strict=True))
    rendered.paste(scaled, offset)
    finished = rendered.getchannel('A')
    if finished.getextrema() != (0, 255) or finished.histogram()[8:] != scaled.getchannel('A').histogram()[8:]:
        raise ValueError('Normalization clipped the visible art or removed transparency')
    out_bounds = finished.point(lambda value: 255 if value >= 16 else 0).getbbox()
    if not 135 <= out_bounds[3]-out_bounds[1] <= 199:
        raise ValueError(f'Unexpected visual height after registration: {out_bounds}')
    return rendered, bounds, out_bounds


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    data = json.loads((HERE / 'registration.json').read_bytes())
    if not data or set(data).difference(CAST):
        raise ValueError('Unexpected export cast')
    fonts = ImageFont.load_default(size=13)
    contact = Image.new('RGB', (780, 116 * len(data)), '#23473c')
    labels = ImageDraw.Draw(contact)
    exports = []
    for row, slug in enumerate(hero for hero in CAST if hero in data):
        registration = data[slug]
        home = HERE / slug
        master = home / 'master-v1.png'
        attachment_records = validate_master(master, registration['sha256'])
        atlas = Image.new('RGBA', (2*SIZE, 2*SIZE))
        frames = []
        with Image.open(master) as source:
            if source.mode != 'RGBA' or source.width != source.height or source.width % 2:
                raise ValueError('Expected a square 2-by-2 RGBA master')
            side = source.width // 2
            for index, (direction, boot, align_x) in enumerate(zip(DIRECTIONS, registration['bootXY'], registration['alignmentX'], strict=True)):
                col, line = index % 2, index // 2
                x, y = col*side, line*side
                rect = (x, y, x+side, y+side)
                sprite, bounds, out_bounds = normalize(source.crop(rect), (align_x, boot[1]), boot, registration['scale'])
                frame = write(home / f'hurt-{direction}.png', png(sprite), args.check)
                frame.update({'direction': direction.upper(), 'width': SIZE, 'height': SIZE, 'anchorTopLeftPx': ANCHOR,
                              'sheetRectTopLeftPx': (col*SIZE, line*SIZE, SIZE, SIZE), 'sourceCellLTRB': rect,
                              'sourceVisibleLTRB': bounds, 'frameVisibleLTRB': out_bounds, 'sourceBootXY': boot,
                              'sourceAlignmentX': align_x})
                frames.append(frame)
                atlas.paste(sprite, (col*SIZE, line*SIZE))
                panel_x, panel_y = 121+index*162, 22+row*116
                ground = panel_y+round(78*ANCHOR[1]/SIZE)
                labels.text((panel_x+56, row*116+4), direction.upper(), fill='#f4e5c5', font=fonts)
                labels.line((panel_x, ground, panel_x+155, ground), fill='#748679')
                with Image.open(STANDING / slug / (direction + '.png')) as standing:
                    miniature = standing.resize((78, 78), Image.Resampling.LANCZOS)
                contact.paste(miniature, (panel_x, panel_y), miniature.getchannel('A'))
                miniature = sprite.resize((78, 78), Image.Resampling.LANCZOS)
                contact.paste(miniature, (panel_x+78, panel_y), miniature.getchannel('A'))
        for frame in frames:
            x, y, w, h = frame['sheetRectTopLeftPx']
            if sha(png(atlas.crop((x, y, x+w, y+h)))) != frame['sha256']:
                raise ValueError('Atlas slicing does not round-trip to the independent PNG')
        labels.text((12, row*116+8), slug, fill='#f4e5c5', font=fonts)
        sheet = write(home / 'hurt-2x2.png', png(atlas), args.check)
        exports.append({'identity': slug, 'master': {'file': master.relative_to(ROOT).as_posix(), 'sha256': registration['sha256']},
                        'references': attachment_records, 'atlas': {**sheet, 'width': 512, 'height': 512}, 'frames': frames})
    proof = {'schemaVersion': 1, 'state': 'hurt', 'framesPerDirection': 1, 'anchorTopLeftPx': ANCHOR,
             'anchorBottomLeftNormalized': [0.5, 0.125], 'characters': exports,
             'preview': write(HERE / 'standing-and-hurt.png', png(contact), args.check), 'userVisualAccepted': False}
    write(HERE / 'manifest.json', (json.dumps(proof, indent=2)+'\n').encode(), args.check)
    print(f'{len(exports)*4} directions, {len(exports)} exact atlas round-trips')


if __name__ == '__main__':
    main()
