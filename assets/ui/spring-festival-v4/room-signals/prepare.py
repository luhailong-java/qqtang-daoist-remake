"""Export and verify the three transparent Spring Festival room signals."""

import argparse
import hashlib
import io
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
ITEMS = (
    ('ready', 0, 698, 'Jade gourd and cinnabar knot'),
    ('playing', 698, 1386, 'Cinnabar drum and gold mallet'),
    ('full', 1386, 2172, 'Gold lock and jade seat plaques'),
)
SIZE = 256
RESAMPLE = Image.Resampling.LANCZOS


def digest(path, data=None):
    if data is None:
        data = path.read_bytes()
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': hashlib.sha256(data).hexdigest()}


def write(path, data, check):
    if check:
        if path.read_bytes() != data:
            raise ValueError(f'Export bytes differ: {path.name}')
    else:
        path.write_bytes(data)


def png(image):
    stream = io.BytesIO()
    image.save(stream, 'PNG', optimize=True)
    return stream.getvalue()


def export_tile(image, left, right):
    tile = image.crop((left, 0, right, image.height))
    alpha = tile.getchannel('A').point(lambda n: n if n >= 4 else 0)
    x0, y0, x1, y1 = alpha.getbbox()
    if min(x0, y0, tile.width - x1, tile.height - y1) < 10:
        raise ValueError('Visible motif is too close to its slice boundary')
    tile.putalpha(alpha)
    tile = tile.crop((x0, y0, x1, y1))
    tile.thumbnail((216, 216), RESAMPLE)
    output = Image.new('RGBA', (SIZE, SIZE))
    output.alpha_composite(tile, ((SIZE - tile.width) // 2, (SIZE - tile.height) // 2))
    if output.getchannel('A').getextrema() != (0, 255):
        raise ValueError('Export must include true transparency and opaque paint')
    sample = output.resize((40, 40), RESAMPLE)
    if sum(sample.getchannel('A').histogram()[128:]) < 360:
        raise ValueError('Too little solid silhouette at 40 pixels')
    return output, [left + x0, y0, left + x1, y1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    source = HERE / 'master-v1.png'
    master = digest(source)
    generation = HERE / 'master-v1.png.generation.json'
    evidence = json.loads(generation.read_bytes())
    if master['sha256'] != evidence['sha256']:
        raise ValueError('Source master changed since generation evidence')

    proof = Image.new('RGBA', (444, 176), '#193c31')
    draw = ImageDraw.Draw(proof)
    draw.rectangle((0, 0, proof.width, 87), fill='#f6e9cc')
    font = ImageFont.load_default(size=12)
    exports = []
    with Image.open(source) as image:
        if image.mode != 'RGBA' or image.size != (2172, 724):
            raise ValueError('Unexpected generated sheet geometry')
        for index, (name, left, right, motif) in enumerate(ITEMS):
            tile, crop_bounds = export_tile(image, left, right)
            path = HERE / f'{name}.png'
            data = png(tile)
            write(path, data, args.check)
            exports.append({**digest(path, data), 'id': name, 'size': list(tile.size),
                            'sourceCropLTRB': crop_bounds, 'alphaExtrema': [0, 255], 'motif': motif})
            for y, ink in ((0, '#29493b'), (88, '#f8edd3')):
                draw.text((index * 148 + 15, y + 8), f'{name}  40 / 56 px', font=font, fill=ink)
                proof.alpha_composite(tile.resize((40, 40), RESAMPLE), (index * 148 + 15, y + 35))
                proof.alpha_composite(tile.resize((56, 56), RESAMPLE), (index * 148 + 75, y + 27))

    preview = HERE / 'room-signals-40-56.png'
    preview_data = png(proof.convert('RGB'))
    write(preview, preview_data, args.check)
    manifest = {'schemaVersion': 1, 'master': master, 'generation': digest(generation),
                'exports': exports, 'preview': digest(preview, preview_data),
                'userVisualAccepted': False}
    write(HERE / 'manifest.json', (json.dumps(manifest, indent=2) + '\n').encode(), args.check)
    print(json.dumps({'exports': exports, 'check': args.check}))


if __name__ == '__main__':
    main()
