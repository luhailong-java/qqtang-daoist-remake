"""Reproduce the Guan Yu UI portrait from the adopted transparent master."""

import argparse
import hashlib
import io
import json
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]


def record(path, data):
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': hashlib.sha256(data).hexdigest()}


def write(path, data, check):
    if check:
        if path.read_bytes() != data:
            raise ValueError(f'Portrait replay differs: {path.name}')
    else:
        path.write_bytes(data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    source = HERE / 'master-v1.png'
    master = record(source, source.read_bytes())
    evidence = json.loads((HERE / 'master-v1.png.generation.json').read_bytes())
    if evidence['sha256'] != master['sha256']:
        raise ValueError('Master does not match generation evidence')
    with Image.open(source) as image:
        if image.mode != 'RGBA' or image.size != (1254, 1254):
            raise ValueError('Unexpected Guan Yu master format')
        portrait = image.resize((512, 512), Image.Resampling.LANCZOS)
        alpha = portrait.getchannel('A')
        if alpha.getextrema() != (0, 255):
            raise ValueError('Portrait lacks transparent and opaque pixels')
        bounds = alpha.point(lambda value: 255 if value >= 16 else 0).getbbox()
        if min(bounds[0], bounds[1], 512-bounds[2], 512-bounds[3]) < 8:
            raise ValueError('Visible silhouette extends to the canvas edge')
        data = io.BytesIO()
        portrait.save(data, format='PNG', optimize=True)
    output = HERE / 'portrait.png'
    write(output, data.getvalue(), args.check)
    manifest = {'schemaVersion': 1, 'id': 'guan-yu', 'portrait': {**record(output, data.getvalue()),
                'size': [512, 512], 'mode': 'RGBA', 'boundsAtAlpha16LTRB': bounds},
                'master': master, 'references': evidence['references'], 'userVisualAccepted': False}
    write(HERE / 'manifest.json', (json.dumps(manifest, indent=2) + '\n').encode(), args.check)
    print(json.dumps(manifest['portrait']))


if __name__ == '__main__':
    main()
