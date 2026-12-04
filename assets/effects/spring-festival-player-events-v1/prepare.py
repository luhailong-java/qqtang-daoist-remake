"""Export the three transparent Spring player effect cells."""

import argparse
import hashlib
import io
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
IDS = ('damage', 'rescued', 'respawn')
SIZE = 256


def digest(data):
    return hashlib.sha256(data).hexdigest()


def export(path, data, check):
    if check:
        if path.read_bytes() != data:
            raise ValueError(f'Export differs from replay: {path}')
    else:
        path.write_bytes(data)
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': digest(data)}


def png(image):
    stream = io.BytesIO()
    image.save(stream, 'PNG', optimize=True)
    return stream.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    master = HERE / 'master-v1.png'
    record = json.loads((HERE / 'master-v1.png.generation.json').read_bytes())
    if digest(master.read_bytes()) != record['sha256'] or record['route'] != 'builtin' or len(record['references']) != 3:
        raise ValueError('Unexpected effect master or generation record')
    for item in record['references']:
        if digest((ROOT / item['file']).read_bytes()) != item['sha256']:
            raise ValueError(f'Changed effect reference: {item["file"]}')

    preview = Image.new('RGB', (342, 128), '#23473c')
    labels = ImageDraw.Draw(preview)
    exports = []
    with Image.open(master) as sheet:
        if sheet.mode != 'RGBA' or sheet.width != sheet.height or sheet.width % 2:
            raise ValueError('Expected square true-alpha master')
        edge = sheet.width // 2
        for index, name in enumerate(IDS):
            x, y = index % 2 * edge, index // 2 * edge
            rect = (x, y, x + edge, y + edge)
            cell = sheet.crop(rect)
            alpha = cell.getchannel('A').point(lambda a: a if a >= 8 else 0)
            bounds = alpha.getbbox()
            if not bounds or min(bounds[0], bounds[1], edge - bounds[2], edge - bounds[3]) < 8:
                raise ValueError(f'Effect reaches its cell edge: {name}')
            cell.putalpha(alpha)
            sprite = cell.crop(bounds)
            sprite.thumbnail((232, 232), Image.Resampling.LANCZOS)
            frame = Image.new('RGBA', (SIZE, SIZE))
            frame.paste(sprite, ((SIZE - sprite.width) // 2, (SIZE - sprite.height) // 2))
            alpha = frame.getchannel('A')
            if alpha.getextrema() != (0, 255) or (name != 'damage' and alpha.getpixel((128, 128)) != 0):
                raise ValueError(f'Effect lost true transparency or clear center: {name}')
            exports.append({'id': name, **export(HERE / (name + '.png'), png(frame), args.check),
                            'width': SIZE, 'height': SIZE, 'sourceCellLTRB': rect, 'sourceBoundsLTRB': bounds})
            mini = frame.resize((92, 92), Image.Resampling.LANCZOS)
            preview.paste(mini, (index * 114 + 11, 8), mini.getchannel('A'))
            labels.text((index * 114 + 57, 108), name, fill='#fff0c5', anchor='mt', font=ImageFont.load_default(size=12))
    preview_record = export(HERE / 'preview.png', png(preview), args.check)
    manifest = {'schemaVersion': 1, 'exports': exports, 'preview': preview_record, 'userVisualAccepted': False}
    export(HERE / 'manifest.json', (json.dumps(manifest, indent=2) + '\n').encode(), args.check)
    print(f'{len(exports)} player event sprites verified')


if __name__ == '__main__':
    main()
