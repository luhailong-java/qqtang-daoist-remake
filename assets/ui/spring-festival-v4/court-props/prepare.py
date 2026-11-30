"""Export the two Spring Lantern Court props from the generated pair atlas."""

import argparse
import hashlib
import io
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
SOURCE = HERE / 'master-v1.png'
FLOOR = ROOT / 'assets/ui/spring-festival-v1/arena/master-v1.png'
SIZE = 256
ART_WIDTH = 232
ANCHOR_Y = 220
RESAMPLE = Image.Resampling.LANCZOS


def record(path, data):
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': hashlib.sha256(data).hexdigest()}


def save(path, data, check):
    if check:
        if path.read_bytes() != data:
            raise ValueError(f'Replay differs: {path.name}')
    else:
        path.write_bytes(data)


def png(image):
    data = io.BytesIO()
    image.save(data, format='PNG', optimize=True)
    return data.getvalue()


def crop_prop(cell):
    alpha = cell.getchannel('A')
    bbox = alpha.point(lambda value: 255 if value >= 4 else 0).getbbox()
    left, top, right, bottom = bbox
    if min(left, top, cell.width - right, cell.height - bottom) < 12:
        raise ValueError('Atlas needs clear separation and transparency around the subject')
    cell.putalpha(alpha.point(lambda value: value if value >= 4 else 0))
    art = cell.crop(bbox)
    height = round(art.height * ART_WIDTH / art.width)
    if height >= ANCHOR_Y or height > 180:
        raise ValueError('Obstacle silhouette is too tall for the court cell')
    art = art.resize((ART_WIDTH, height), RESAMPLE)
    sprite = Image.new('RGBA', (SIZE, SIZE))
    sprite.alpha_composite(art, ((SIZE - art.width) // 2, ANCHOR_Y - height))
    if sprite.getchannel('A').getextrema() != (0, 255):
        raise ValueError('Obstacle export must have both transparent and opaque pixels')
    return sprite, bbox


def preview(sprites):
    card = Image.new('RGBA', (371, 241), '#f7edcf')
    draw = ImageDraw.Draw(card)
    font = ImageFont.load_default(size=13)
    with Image.open(FLOOR) as floor:
        for column, size in enumerate((32, 48, 64)):
            for row, display in enumerate(('Ward stone', 'Gift crate')):
                x, y = 18 + 116 * column, 16 + 107 * row
                draw.text((x, y), f'{display} · {size}px', font=font, fill='#443a29')
                example = (651, 390, 727, 466) if row == 0 else (360, 180, 436, 256)
                ground = floor.crop(example).resize((88, 76), RESAMPLE).convert('RGBA')
                ground.alpha_composite(sprites[row].resize((size, size), RESAMPLE),
                                       ((ground.width - size) // 2, (ground.height - size) // 2))
                card.alpha_composite(ground, (x, y + 22))
    return card.convert('RGB')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    master = record(SOURCE, SOURCE.read_bytes())
    evidence = json.loads((HERE / 'master-v1.png.generation.json').read_bytes())
    if evidence['sha256'] != master['sha256']:
        raise ValueError('Atlas master does not match generation evidence')
    exports, sprites = [], []
    with Image.open(SOURCE) as atlas:
        if atlas.mode != 'RGBA' or atlas.size != (1774, 887):
            raise ValueError('Expected the transparent 1774×887 atlas')
        for index, prop in enumerate(('ward-stone', 'gift-crate')):
            offset = 887 * index
            image, bbox = crop_prop(atlas.crop((offset, 0, offset + 887, 887)))
            path = HERE / f'{prop}.png'
            data = png(image)
            save(path, data, args.check)
            exports.append({'id': prop, **record(path, data), 'size': [SIZE, SIZE],
                            'sourceBoundsLTRB': [bbox[0] + offset, bbox[1],
                                                 bbox[2] + offset, bbox[3]],
                            'groundAnchorXY': [SIZE // 2, ANCHOR_Y],
                            'alphaRange': [0, 255]})
            sprites.append(image)
    contact = HERE / 'scale-preview.png'
    data = png(preview(sprites))
    save(contact, data, args.check)
    manifest = {'schemaVersion': 1, 'master': master, 'exports': exports,
                'actualReferences': evidence['references'],
                'scalePreview': {**record(contact, data), 'floor': record(FLOOR, FLOOR.read_bytes())},
                'userVisualAccepted': False}
    save(HERE / 'manifest.json', (json.dumps(manifest, ensure_ascii=False, indent=2) + '\n').encode(), args.check)
    print(json.dumps(exports))


if __name__ == '__main__':
    main()
