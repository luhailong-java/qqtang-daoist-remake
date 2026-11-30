"""Export the original Spring Festival result badge atlas and its preview."""

import argparse
import hashlib
import io
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


OUTPUT = Path(__file__).resolve().parent
ROOT = OUTPUT.parents[3]
SLICE_BOXES = {
    'victory': ((0, 773), (53, 25, 759, 695), '三尖冠形与金灯'),
    'draw': ((773, 1390), (783, 70, 1377, 653), '圆形浅玉米绢双云环'),
    'defeat': ((1390, 2172), (1414, 152, 2100, 623), '低宽朱砂古铜暖炉与新芽'),
}


def record(file):
    return {'file': file.relative_to(ROOT).as_posix(),
            'sha256': hashlib.sha256(file.read_bytes()).hexdigest()}


def save(file, data, check):
    if check:
        if file.read_bytes() != data:
            raise ValueError(f'Replay differs for {file.name}')
    else:
        file.write_bytes(data)
    return record(file)


def save_png(file, image, check):
    output = io.BytesIO()
    image.save(output, format='PNG')
    return save(file, output.getvalue(), check)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    master_file = OUTPUT / 'master-v1.png'
    source = record(master_file)
    generation_file = OUTPUT / 'master-v1.png.generation.json'
    generation = json.loads(generation_file.read_bytes())
    if generation['sha256'] != source['sha256'] or generation['route'] != 'builtin':
        raise ValueError('Unverified original Spring result master')
    with Image.open(master_file) as opened:
        if opened.mode != 'RGBA' or opened.size != (2172, 724):
            raise ValueError('Unexpected master format')
        master = opened.copy()
    board = Image.new('RGBA', (594, 248), '#efe0c2')
    draw = ImageDraw.Draw(board)
    draw.rectangle((0, 135, board.width, board.height), fill='#234638')
    label = ImageFont.load_default(size=12)
    exports = []
    for column, (name, ((left, right), crop, motif)) in enumerate(SLICE_BOXES.items()):
        column_alpha = master.getchannel('A').crop((left, 0, right, master.height))
        retained = column_alpha.point(lambda n: 255 if n > 1 else 0).getbbox()
        if not (crop[0] < retained[0] + left and crop[1] < retained[1] and
                crop[2] > retained[2] + left and crop[3] > retained[3]):
            raise ValueError(f'Crop intersects retained outline for {name}')
        badge = master.crop(crop)
        badge.putalpha(badge.getchannel('A').point(lambda n: n if n > 1 else 0))
        badge = badge.convert('RGBa')
        badge.thumbnail((470, 470), Image.Resampling.LANCZOS)
        badge = badge.convert('RGBA')
        image = Image.new('RGBA', (512, 512))
        image.alpha_composite(badge, ((512 - badge.width) // 2, (512 - badge.height) // 2))
        if image.getchannel('A').getextrema() != (0, 255):
            raise ValueError(f'Missing true transparent and opaque pixels for {name}')
        item = save_png(OUTPUT / f'{name}.png', image, args.check)
        exports.append({**item, 'id': name, 'size': [512, 512], 'sourceCropLTRB': list(crop),
                        'alphaExtrema': [0, 255], 'motif': motif})
        x = column * 198
        board.alpha_composite(image.resize((100, 100), Image.Resampling.LANCZOS), (x + 49, 18))
        board.alpha_composite(image.resize((64, 64), Image.Resampling.LANCZOS), (x + 67, 156))
        draw.text((x + 99, 124), name.title(), anchor='mm', font=label, fill='#234638')
    preview = save_png(OUTPUT / 'preview.png', board.convert('RGB'), args.check)
    manifest = {'schemaVersion': 1, 'master': source, 'generation': record(generation_file),
                'exports': exports, 'preview': preview, 'userVisualAccepted': False}
    save(OUTPUT / 'manifest.json', (json.dumps(manifest, ensure_ascii=False, indent=2) + '\n').encode(), args.check)
    print(json.dumps(manifest, ensure_ascii=False))


if __name__ == '__main__':
    main()
