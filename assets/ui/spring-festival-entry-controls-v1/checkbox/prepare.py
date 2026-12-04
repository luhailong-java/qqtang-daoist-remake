"""Extract and verify the four Spring Festival checkbox state sprites."""

import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
SIZE = (179, 157)
MINIMUM_MARGIN = 8
ALPHA_FLOOR = 8
RESAMPLE = Image.Resampling.LANCZOS
STATES = (
    ('checkbox-off', False, False),
    ('checkbox-on', True, False),
    ('checkbox-disabled-off', False, True),
    ('checkbox-disabled-on', True, True),
)


def identify(path, data):
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': sha256(data).hexdigest()}


def persist(path, data, check):
    if check:
        if path.read_bytes() != data:
            raise ValueError(f'Replay differs: {path.name}')
    else:
        path.write_bytes(data)
    return identify(path, data)


def write_png(path, image, check):
    buffer = BytesIO()
    image.save(buffer, 'PNG', optimize=True)
    return {**persist(path, buffer.getvalue(), check), 'size': list(image.size)}


def verified_source():
    master = HERE / 'master-v1.png'
    record_path = master.with_name(master.name + '.generation.json')
    record = json.loads(record_path.read_bytes())
    source = identify(master, master.read_bytes())
    if record['route'] != 'builtin' or record['sha256'] != source['sha256']:
        raise ValueError('The checkbox master does not match its original generation record')
    evidence = [record['prompt'], record['submission'], record['returnedMetadata'], *record['references']]
    for item in evidence:
        path = ROOT / item['file']
        if sha256(path.read_bytes()).hexdigest() != item['sha256']:
            raise ValueError(f'Changed image input or evidence: {item["file"]}')
    return master, source, record, identify(record_path, record_path.read_bytes())


def crop_sprite(source, index):
    col, row = index % 2, index // 2
    left, top = col * source.width // 2, row * source.height // 2
    right, bottom = (col + 1) * source.width // 2, (row + 1) * source.height // 2
    cell = source.crop((left, top, right, bottom))
    alpha = cell.getchannel('A').point(lambda value: value if value >= ALPHA_FLOOR else 0)
    box = alpha.getbbox()
    if not box or min(box[0], box[1], cell.width - box[2], cell.height - box[3]) < MINIMUM_MARGIN:
        raise ValueError(f'Checkbox artwork is clipped or touching another state: {STATES[index][0]}')
    cell.putalpha(alpha)
    cell = cell.crop(box)

    cell.thumbnail((SIZE[0] - 34, SIZE[1] - 22), RESAMPLE)
    offset = tuple((canvas - artwork) // 2 for canvas, artwork in zip(SIZE, cell.size, strict=True))
    sprite = Image.new('RGBA', SIZE)
    sprite.paste(cell, offset)
    if sprite.getchannel('A').getextrema() != (0, 255):
        raise ValueError(f'Checkbox requires transparent edges and an opaque center: {STATES[index][0]}')
    return sprite, [left + box[0], top + box[1], left + box[2], top + box[3]]


def proof(sprites):
    colors = ('#f5e3bd', '#254a3b')
    texts = ('Empty', 'Checked', 'Disabled empty', 'Disabled checked')
    canvas = Image.new('RGBA', (640, 264))
    labels = ImageFont.load_default(size=13)
    draw = ImageDraw.Draw(canvas)
    for i, (background, ink) in enumerate(zip(colors, ('#234637', '#f8e7be'), strict=True)):
        y = 132 * i
        draw.rectangle((0, y, 639, y + 131), fill=background)
        for j, (sprite, text) in enumerate(zip(sprites, texts, strict=True)):
            x = 160 * j + 80
            draw.text((x, y + 16), text, anchor='mm', font=labels, fill=ink)
            canvas.alpha_composite(sprite.resize((92, 81), RESAMPLE), (x - 46, y + 24))
            canvas.alpha_composite(sprite.resize((23, 20), RESAMPLE), (x - 11, y + 104))
    return canvas


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    master, source, record, provenance = verified_source()
    pieces = []
    exports = []
    with Image.open(master) as image:
        if image.mode != 'RGBA' or image.getchannel('A').getextrema() != (0, 255):
            raise ValueError('Expected a transparent atlas with painted opaque surfaces')
        for i, (name, selected, disabled) in enumerate(STATES):
            sprite, bbox = crop_sprite(image, i)
            pieces.append(sprite)
            item = write_png(HERE / f'{name}.png', sprite, args.check)
            exports.append({**item, 'checked': selected, 'disabled': disabled,
                            'alphaExtrema': [0, 255], 'sourceCropLTRB': bbox,
                            'contentBoxLTRB': list(sprite.getchannel('A').getbbox())})
    if len({row['sha256'] for row in exports}) != len(STATES):
        raise ValueError('Checkbox states do not have unique rasters')
    sample = write_png(HERE / 'checkbox-proof.png', proof(pieces), args.check)
    manifest = {'schemaVersion': 1, 'sourceImage': source, 'generationRecord': provenance,
                'imageInputs': record['references'], 'exports': exports, 'preview': sample,
                'userVisualAccepted': False}
    persist(HERE / 'manifest.json', (json.dumps(manifest, indent=2) + '\n').encode(), args.check)
    print(f'{len(exports)} unique RGBA checkbox states, {SIZE[0]} × {SIZE[1]}')


if __name__ == '__main__':
    main()
