"""Export both pause emblems onto matching centered RGBA canvases."""

import argparse
import hashlib
import io
import json
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOURCE = HERE / 'master-v1.png'
PANEL = ROOT / 'assets/ui/spring-festival-v5/dialog/panel.png'
LOCAL_CROP = (52, 62, 836, 846)
SIDE = 256
ALPHA_FLOOR = 8


def file_digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, data, check):
    if check:
        if path.read_bytes() != data:
            raise ValueError(f'Export differs from replay: {path.name}')
    else:
        path.write_bytes(data)
    return {
        'file': path.relative_to(ROOT).as_posix(),
        'sha256': hashlib.sha256(data).hexdigest(),
    }


def png(image):
    buffer = io.BytesIO()
    image.save(buffer, format='PNG', optimize=True)
    return buffer.getvalue()


def preview(icons):
    with Image.open(PANEL) as panel:
        sheet = panel.resize((480, 224), Image.Resampling.LANCZOS)
    draw = ImageDraw.Draw(sheet)
    for x, icon, role in zip((120, 360), icons, ('ROOM OWNER', 'GUEST'), strict=True):
        draw.text((x, 27), role, fill='#274437', anchor='mm')
        for y, size in ((44, 88), (145, 52)):
            image = icon.resize((size, size), Image.Resampling.LANCZOS)
            sheet.alpha_composite(image, dest=(x - size//2, y))
        draw.text((x + 45, 166), '52 px', fill='#274437', anchor='lm')
    return sheet


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    sidecar = SOURCE.with_name(SOURCE.name + '.generation.json')
    evidence = json.loads(sidecar.read_bytes())
    if evidence['route'] != 'builtin' or file_digest(SOURCE) != evidence['sha256']:
        raise ValueError('Unexpected pause master')
    for reference in evidence['references']:
        if file_digest(ROOT / reference['file']) != reference['sha256']:
            raise ValueError(f"Source reference changed: {reference['file']}")
    exports = []
    icons = []
    with Image.open(SOURCE) as master:
        if master.mode != 'RGBA' or master.size != (1774, 887):
            raise ValueError('Expected a wide two-tile RGBA master')
        for tile, name in enumerate(('resume', 'wait')):
            offset = tile * master.height
            alpha = master.crop((offset, 0, offset + master.height, master.height)).getchannel('A')
            bounds = alpha.point(lambda value: value if value >= ALPHA_FLOOR else 0).getbbox()
            x0, y0, x1, y1 = LOCAL_CROP
            if not bounds or not (x0 < bounds[0] and y0 < bounds[1] and x1 > bounds[2] and y1 > bounds[3]):
                raise ValueError(f'Crop would remove visible artwork: {name}')
            crop = (x0 + offset, y0, x1 + offset, y1)
            piece = master.crop(crop)
            piece.putalpha(piece.getchannel('A').point(lambda value: value if value >= ALPHA_FLOOR else 0))
            icon = Image.new('RGBA', (SIDE, SIDE))
            icon.paste(piece.resize((236, 236), Image.Resampling.LANCZOS), (10, 10))
            alpha = icon.getchannel('A')
            if alpha.getextrema() != (0, 255) or not (195 <= alpha.getbbox()[3] - alpha.getbbox()[1] <= 240):
                raise ValueError(f'Unexpected alpha or size in pause illustration: {name}')
            record = save(HERE / f'{name}.png', png(icon), args.check)
            exports.append({
                'id': name, **record, 'width': SIDE, 'height': SIDE, 'alphaExtrema': list(alpha.getextrema()),
                'sourceCropLTRB': crop, 'masterSourceAlphaFloor': ALPHA_FLOOR,
            })
            icons.append(icon)
    proof = save(HERE / 'scale-preview.png', png(preview(icons)), args.check)
    manifest = {
        'schemaVersion': 1, 'exports': exports, 'scalePreview': proof,
        'source': {'file': SOURCE.relative_to(ROOT).as_posix(), 'sha256': evidence['sha256']},
        'userVisualAccepted': False,
    }
    save(HERE / 'manifest.json', (json.dumps(manifest, indent=2) + '\n').encode(), args.check)
    for record in exports:
        print(record['file'], record['sha256'], f'{SIDE}x{SIDE}', record['alphaExtrema'])


if __name__ == '__main__':
    main()
