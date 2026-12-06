"""Produce full-body wardrobe preview art using the original poses as placement guides."""

import argparse
import hashlib
from io import BytesIO
import json
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SIZE = (512, 512)
GROUND = 448
BASES = ROOT / 'assets/characters/classics-independent-battle-v1'
SHEETS = {
    'guardians': (620, 625, ('guan-yu', 'lin-chong')),
    'champions': (620, 586, ('sun-wukong', 'zhao-yun')),
}


def record(path, content=None):
    data = path.read_bytes() if content is None else content
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': hashlib.sha256(data).hexdigest()}


def publish(path, data, check):
    if check:
        if path.read_bytes() != data:
            raise ValueError(f'Wardrobe export differs: {path}')
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    return record(path, data)


def png(path, image, check):
    data = BytesIO()
    image.save(data, 'PNG', optimize=True)
    return publish(path, data.getvalue(), check)


def alpha_box(image):
    return image.getchannel('A').point(lambda alpha: 255 if alpha >= 16 else 0).getbbox()


def export_frame(master, region, base):
    tile = master.crop(region)
    ink = alpha_box(tile)
    if ink is None or ink[0] <= 2 or ink[1] <= 2 or ink[2] >= tile.width - 2 or ink[3] >= tile.height - 2:
        raise ValueError(f'Missing pose or an overlap across the atlas cells: {region} {ink}')
    left, top, right, bottom = ink
    clip = tile.crop((left - 2, top - 2, right + 2, bottom + 2))
    original = alpha_box(base)
    goal_height = 2 * (original[3] - original[1])
    factor = min(goal_height / (bottom - top), 402 / clip.width)
    to_size = (round(clip.width * factor), round(clip.height * factor))
    resized = clip.convert('RGBa').resize(to_size, Image.Resampling.LANCZOS).convert('RGBA')
    measurement = alpha_box(resized)
    x = round((SIZE[0] - measurement[0] - measurement[2]) / 2)
    y = GROUND - measurement[3]
    out = Image.new('RGBA', SIZE)
    out.paste(resized, (x, y))
    left_out, top_out, right_out, bottom_out = alpha_box(out)
    if bottom_out != GROUND or min(left_out, top_out, 512 - right_out) < 20:
        raise ValueError('Wardrobe pose has an incompatible placement')
    return out, list(ink), [x, y, *to_size]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    check = parser.parse_args().check
    frames = []
    overview = Image.new('RGB', (840, 788), '#f3e7cc')
    labels = ImageDraw.Draw(overview)
    for group, (split_x, split_y, identities) in SHEETS.items():
        source = HERE / f'{group}-master.png'
        receipt = HERE / (source.name + '.generation.json')
        source_data = record(source)
        generation = json.loads(receipt.read_bytes())
        if any(source_data[k] != generation[k] for k in source_data):
            raise ValueError('Wardrobe master no longer matches its actual generation receipt')
        with Image.open(source) as image:
            master = image.copy()
        if master.size != (1254, 1254) or master.mode != 'RGBA':
            raise ValueError('Unexpected output dimensions or alpha')
        for row, slug in enumerate(identities):
            base = BASES / slug / 's.png'
            with Image.open(base) as picture:
                stand = picture.copy()
            y = (0, split_y, master.height)
            x = (0, split_x, master.width)
            rendered = []
            for col, skin in enumerate(('sunset', 'moon')):
                region = (x[col], y[row], x[col + 1], y[row + 1])
                result, ink, position = export_frame(master, region, stand)
                entry = {
                    **png(HERE / slug / f'{skin}.png', result, check),
                    'identity': slug, 'skin': skin, 'width': SIZE[0], 'height': SIZE[1],
                    'derivedFrom': {**source_data, 'generation': record(receipt)},
                    'placementReference': record(base),
                    'operation': {'sourceCellLTRB': list(region), 'sourceInkLTRBInCell': ink,
                                  'targetXYWH': position, 'groundTopLeftPx': [256, GROUND],
                                  'newModelGeneration': False},
                }
                frames.append(entry)
                rendered.append(result)
            display_row = (0 if group == 'guardians' else 2) + row
            for col, pose in enumerate([stand, *rendered]):
                x0, y0 = col * 280, display_row * 197
                if col == 2:
                    labels.rectangle((x0, y0, x0 + 279, y0 + 196), fill='#244136')
                miniature = pose.convert('RGBa').resize((170, 170), Image.Resampling.LANCZOS).convert('RGBA')
                overview.paste(miniature, (x0 + 55, y0 + 12), miniature)
                labels.text((x0 + 12, y0 + 177), slug + ' ' + ('original', 'sunset', 'moon')[col],
                            fill='#f8eed6' if col == 2 else '#274136')
    manifest = {'schemaVersion': 1, 'frames': frames, 'preview': png(HERE / 'contact.png', overview, check)}
    publish(HERE / 'manifest.json', (json.dumps(manifest, ensure_ascii=False, indent=2) + '\n').encode(), check)
    print(f'{len(frames)} wardrobe PNGs matched their source, transparency, and placement')


if __name__ == '__main__':
    main()
