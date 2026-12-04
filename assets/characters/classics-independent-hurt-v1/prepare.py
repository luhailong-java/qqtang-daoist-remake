"""Register the four hurt sprites with the existing independent actor anchor."""

import argparse
import hashlib
import io
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
STANDING = HERE.parent / 'classics-independent-battle-v1'
CANVAS = 256
ANCHOR = (128, 224)
# Each source quadrant has an inspected belt axis and two heel regions. The
# lower solid heel determines the ground line, independent of the held weapon.
SLOTS = (
    ('maomao', 'guan-yu', 392, (306, 493), 0.298),
    ('asha', 'lin-chong', 396, (303, 483), 0.308),
    ('wukong', 'sun-wukong', 371, (253, 488), 0.307),
    ('titan', 'zhao-yun', 400, (306, 486), 0.297),
)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def visible_box(alpha, threshold=16):
    return alpha.point(lambda value: 255 if value >= threshold else 0).getbbox()


def write(path, data, check):
    if check:
        if path.read_bytes() != data:
            raise ValueError(f'Replayed bytes differ: {path.name}')
    else:
        path.write_bytes(data)
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': digest(data)}


def png(image):
    buffer = io.BytesIO()
    image.save(buffer, format='PNG', optimize=True)
    return buffer.getvalue()


def register(cell, belt, heels, scale):
    alpha = cell.getchannel('A')
    bounds = visible_box(alpha)
    if not bounds or min(bounds[0], bounds[1], cell.width - bounds[2], cell.height - bounds[3]) < 8:
        raise ValueError('Hurt silhouette touches a quadrant edge')
    heel_levels = []
    bottom_band = cell.height - 70
    for heel in heels:
        region = visible_box(alpha.crop((heel-20, bottom_band, heel+21, cell.height)), 192)
        if not region:
            raise ValueError('Registered heel has no solid source pixels')
        heel_levels.append(bottom_band + region[3] - 1)
    baseline = max(heel_levels)
    new_size = (round(cell.width * scale), round(cell.height * scale))
    resized = cell.resize(new_size, Image.Resampling.LANCZOS)
    offset = (ANCHOR[0] - round(belt * new_size[0] / cell.width),
              ANCHOR[1] - round(baseline * new_size[1] / cell.height))
    output = Image.new('RGBA', (CANVAS, CANVAS))
    output.paste(resized, offset)
    rendered_alpha = output.getchannel('A')
    if rendered_alpha.getextrema() != (0, 255) or rendered_alpha.histogram()[8:] != resized.getchannel('A').histogram()[8:]:
        raise ValueError('Final canvas clips visible pixels or loses transparency')
    actual = visible_box(rendered_alpha)
    if not actual or abs(actual[3] - ANCHOR[1]) > 4:
        raise ValueError('Unexpected rendered baseline')
    return output, bounds, actual, heel_levels


def comparison(exports):
    canvas = Image.new('RGB', (928, 163), '#214338')
    pen = ImageDraw.Draw(canvas)
    font = ImageFont.load_default(size=14)
    for index, (identity, active, hurt) in enumerate(exports):
        x = index * 232 + 5
        pen.text((x+110, 11), identity, fill='#f7e9c8', font=font, anchor='mt')
        y = 27
        floor = y + round(110 * ANCHOR[1] / CANVAS)
        pen.line((x, floor, x+219, floor), fill='#8aa394')
        for slot, image in enumerate((active, hurt)):
            rendered = image.resize((110, 110), Image.Resampling.LANCZOS)
            canvas.paste(rendered, (x+slot*110, y), rendered.getchannel('A'))
        pen.text((x+54, 145), 'Standing', fill='#f7e9c8', font=font, anchor='mt')
        pen.text((x+166, 145), 'Hurt', fill='#f7e9c8', font=font, anchor='mt')
    return canvas


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    master = HERE / 'master-v1.png'
    metadata = json.loads(master.with_name(master.name + '.generation.json').read_bytes())
    if metadata['route'] != 'builtin' or metadata['sha256'] != digest(master.read_bytes()):
        raise ValueError('Unexpected source master')
    for input_image in metadata['references']:
        if digest((ROOT / input_image['file']).read_bytes()) != input_image['sha256']:
            raise ValueError('A reference image changed')

    runtime, proof, comparisons = [], [], []
    with Image.open(master) as atlas:
        if atlas.mode != 'RGBA' or atlas.width != atlas.height or atlas.width % 2:
            raise ValueError('Expected a square two-by-two RGBA master')
        edge = atlas.width // 2
        for i, (character, identity, belt, heels, scale) in enumerate(SLOTS):
            x, y = i % 2 * edge, i // 2 * edge
            tile = (x, y, x+edge, y+edge)
            frame, source_bounds, final_bounds, heel_levels = register(atlas.crop(tile), belt, heels, scale)
            provenance = write(HERE / (identity + '.png'), png(frame), args.check)
            runtime.append({**provenance, 'characterId': character, 'appearanceIdentity': identity,
                            'width': CANVAS, 'height': CANVAS, 'anchor': ANCHOR})
            proof.append({**provenance, 'sourceQuadrantLTRB': tile, 'sourceBeltX': belt, 'sourceHeelX': heels,
                          'sourceHeelY': heel_levels, 'sourceAlpha16LTRB': source_bounds,
                          'outputAlpha16LTRB': final_bounds, 'scale': scale})
            idle = STANDING / identity / 's.png'
            with Image.open(idle) as standing:
                comparisons.append((identity, standing.copy(), frame))

    preview = write(HERE / 'preview.png', png(comparison(comparisons)), args.check)
    readback = {'schemaVersion': 1, 'source': {'file': metadata['file'], 'sha256': metadata['sha256']},
                'preview': preview, 'view': 'front-three-quarter', 'frames': proof,
                'userVisualAccepted': False, 'nativeRegistration': False}
    for name, record in (('manifest.json', {'schemaVersion': 1, 'state': 'hurt', 'frames': runtime}),
                         ('readback.json', readback)):
        write(HERE / name, (json.dumps(record, indent=2) + '\n').encode(), args.check)
    print(f'Verified {len(runtime)} hurt sprites with actor anchor {ANCHOR}')


if __name__ == '__main__':
    main()
