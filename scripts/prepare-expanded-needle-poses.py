"""Register original two-phase needle sprites in the independent game's existing art plane."""

import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from statistics import median

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
DIRECTIONS = ('e', 'n', 'w', 's')
PHASES = ('ready', 'pin')
ROLES = ('guan-yu', 'lin-chong', 'sun-wukong')
CANVAS = (256, 256)
GROUND = (128, 224)
PLACEMENT_CENTER = (128, 119)
FOOT_EDGE = 214


def record(path, payload=None):
    return {'file': path.relative_to(ROOT).as_posix(),
            'sha256': sha256(path.read_bytes() if payload is None else payload).hexdigest()}


def output(path, data, check):
    if check:
        if path.read_bytes() != data:
            raise ValueError(f'Needle asset proof differs: {path}')
    else:
        path.write_bytes(data)
    return record(path, data)


def png(path, image, check):
    data = BytesIO()
    image.save(data, format='PNG')
    return output(path, data.getvalue(), check)


def silhouette(alpha, cutoff):
    bounds = alpha.point(lambda value: 255 if value >= cutoff else 0).getbbox()
    if not bounds:
        raise ValueError('Needle cell has no solid drawing')
    return bounds


def split(master):
    width, height = master.size
    for row, phase in enumerate(PHASES):
        for col, direction in enumerate(DIRECTIONS):
            cell_box = (width * col // 4, height * row // 2,
                        width * (col+1) // 4, height * (row+1) // 2)
            cell = master.crop(cell_box)
            alpha = cell.getchannel('A')
            cell.putalpha(alpha.point(lambda value: value if value >= 8 else 0))
            visible = silhouette(alpha, 24)
            if any(gap < 2 for gap in (visible[0], visible[1],
                                       cell.width-visible[2], cell.height-visible[3])):
                raise ValueError(f'Drawing touches a cell edge: {phase}-{direction}')
            x0, y0, x1, y1 = visible
            body_band = alpha.crop((x0, y0+round((y1-y0)*0.63), x1, y0+round((y1-y0)*0.83)))
            core = silhouette(body_band, 96)
            center_x = x0 + (core[0] + core[2])/2
            crop = cell.getbbox(alpha_only=True)
            yield phase, direction, cell_box, visible, crop, center_x, cell.crop(crop)


def prepare(role, check):
    folder = ROOT / f'assets/characters/classics-{role}-needle-escape-v1'
    source = folder / 'needle-master.png'
    receipt = folder / 'needle-master.png.generation.json'
    submitted = json.loads(receipt.read_bytes())
    if submitted['sha256'] != record(source)['sha256']:
        raise ValueError('Image result differs from the generation receipt')
    for item in [submitted['prompt'], *submitted['references']]:
        if record(ROOT / item['file'])['sha256'] != item['sha256']:
            raise ValueError(f'Submitted material changed: {item["file"]}')
    with Image.open(source) as master:
        if master.mode != 'RGBA' or not 1.75 <= master.width / master.height <= 2.25:
            raise ValueError('Expected a truly transparent, wide two-row needle sprite sheet')
        cells = list(split(master))
    scale = 190 / median(box[3]-box[1] for _,_,_,box,_,_,_ in cells)
    preview = Image.new('RGBA', (448, 384), '#20453d')
    preview.paste('#f1e2be', (0,224,448,384))
    frames = []
    for index, (phase, direction, cell_box, visible, crop, mid, sprite) in enumerate(cells):
        out = Image.new('RGBA', CANVAS)
        size = tuple(round(length*scale) for length in sprite.size)
        scaled = sprite.resize(size, Image.Resampling.LANCZOS)
        placement = (round(GROUND[0]-(mid-crop[0])*scale), FOOT_EDGE-round((visible[3]-crop[1])*scale))
        if min(placement) < 3 or max(placement[0]+size[0],placement[1]+size[1]) > 253:
            raise ValueError(f'Needle artwork falls outside the gameplay canvas: {phase}-{direction}')
        out.paste(scaled, placement)
        actual = silhouette(out.getchannel('A'), 32)
        if abs(actual[3]-FOOT_EDGE) > 2 or actual[3] >= GROUND[1]:
            raise ValueError(f'Needle pose no longer visibly floats above the existing ground: {phase}-{direction}')
        frame = png(folder / f'{phase}-{direction}.png', out, check)
        frame.update(phase=phase, direction=direction.upper(), size=CANVAS, mode='RGBA',
                     cellLTRB=cell_box, cropInCellLTRB=crop, position=placement,
                     visibleLTRB=actual)
        frames.append(frame)
        x, row = index % 4, index // 4
        for size, origin in ((104, (x*112+4, row*112)), (64, (x*112+24, 224+row*80))):
            preview.alpha_composite(out.resize((size,size),Image.Resampling.LANCZOS), origin)
    if len(set(frame['sha256'] for frame in frames)) != 8:
        raise ValueError('Each ready and pin direction needs its own pixels')
    review = png(folder / 'scale-preview.png', preview, check)
    manifest = {
        'schemaVersion': 1, 'identity': role,
        'artSelector': {'event':'rescued','condition':'playerId === by'},
        'groundAnchorTopLeftPx': GROUND, 'artPlacementCenterTopLeftPx': PLACEMENT_CENTER,
        'previewFrameTimesMs': [110,120], 'frames': frames,
        'source': {**record(source),'receipt': record(receipt),'commonScale': scale,
                   'operation':'Remove alpha values below 8, crop figures by cell and use one shared scale.'},
        'review': review,
    }
    output(folder / 'manifest.json', (json.dumps(manifest, ensure_ascii=False, indent=2)+'\n').encode(), check)
    print(f'{role}: eight distinct held and extended needle poses, reference and canvases verified.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('role', choices=ROLES)
    parser.add_argument('--check', action='store_true')
    options = parser.parse_args()
    prepare(options.role, options.check)
