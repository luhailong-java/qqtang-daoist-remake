"""Export four independent trapped sprites while keeping a common bubble size."""

import argparse
import hashlib
import io
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CAST = (('maomao', 'guan-yu'), ('asha', 'lin-chong'), ('wukong', 'sun-wukong'), ('titan', 'zhao-yun'))
CANVAS = 256
MAX_DIAMETER = 222


def tracked(path, data):
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': hashlib.sha256(data).hexdigest()}


def export(path, data, check):
    if check:
        if path.read_bytes() != data:
            raise ValueError(f'Export differs from replay: {path.name}')
    else:
        path.write_bytes(data)
    return tracked(path, data)


def png(image):
    buffer = io.BytesIO()
    image.save(buffer, format='PNG', optimize=True)
    return buffer.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    master = HERE / 'master-v1.png'
    source = tracked(master, master.read_bytes())
    generation = json.loads((HERE / 'master-v1.png.generation.json').read_bytes())
    if source['sha256'] != generation['sha256'] or generation['route'] != 'builtin' or len(generation['references']) != 4:
        raise ValueError('Unexpected trapped sprite generation record')
    for reference in generation['references']:
        file = ROOT / reference['file']
        if tracked(file, file.read_bytes()) != {key: reference[key] for key in ('file', 'sha256')}:
            raise ValueError(f'Master reference changed: {file.name}')

    cells = []
    with Image.open(master) as atlas:
        if atlas.mode != 'RGBA' or atlas.width != atlas.height or atlas.width % 2:
            raise ValueError('Expected a square transparent 2-by-2 atlas')
        edge = atlas.width // 2
        for index in range(len(CAST)):
            x, y = index % 2 * edge, index // 2 * edge
            cell = atlas.crop((x, y, x + edge, y + edge))
            visible = cell.getchannel('A').point(lambda v: v if v >= 8 else 0)
            bounds = visible.getbbox()
            if not bounds or min(bounds[0], bounds[1], edge - bounds[2], edge - bounds[3]) < 4:
                raise ValueError('A visible sprite crosses the edge of its cell')
            cell.putalpha(visible)
            cells.append((cell.crop(bounds), (x, y, x + edge, y + edge), bounds))

    scale = MAX_DIAMETER / max(max(cell.size) for cell, _, _ in cells)
    preview = Image.new('RGB', (608, 174), '#25473b')
    labels = ImageDraw.Draw(preview)
    manifest, registration = [], []
    for index, ((character, slug), (cell, rect, bounds)) in enumerate(zip(CAST, cells, strict=True)):
        cell = cell.resize(tuple(round(edge * scale) for edge in cell.size), Image.Resampling.LANCZOS)
        frame = Image.new('RGBA', (CANVAS, CANVAS))
        frame.paste(cell, ((CANVAS - cell.width) // 2, (CANVAS - cell.height) // 2))
        if frame.getchannel('A').getextrema() != (0, 255):
            raise ValueError('A trapped sprite lost its transparent or opaque pixels')
        record = export(HERE / (slug + '.png'), png(frame), args.check)
        manifest.append({**record, 'characterId': character, 'appearanceIdentity': slug, 'width': CANVAS, 'height': CANVAS})
        registration.append({**record, 'atlasCellLTRB': rect, 'alpha8CropInCellLTRB': bounds, 'uniformScale': scale})
        point = frame.resize((136, 136), Image.Resampling.LANCZOS)
        preview.paste(point, (index * 152 + 8, 8), point.getchannel('A'))
        labels.text((index * 152 + 76, 151), slug, font=ImageFont.load_default(size=14), fill='#fff0c5', anchor='mt')

    preview_record = export(HERE / 'preview.png', png(preview), args.check)
    for name, data in [('manifest.json', {'schemaVersion': 1, 'state': 'trapped', 'frames': manifest}),
                       ('readback.json', {'source': source, 'registrations': registration, 'preview': preview_record,
                                         'userVisualAccepted': False})]:
        export(HERE / name, (json.dumps(data, indent=2) + '\n').encode(), args.check)
    print(f'{len(manifest)} transparent trapped sprites verified')


if __name__ == '__main__':
    main()
