"""Reproduce the nine-slice runtime export from the original painted dialog."""
import argparse
import hashlib
import io
import json
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
CROP = (48, 84, 1488, 932)


def record(path, data):
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': hashlib.sha256(data).hexdigest()}


def save(path, data, check):
    if check:
        if path.read_bytes() != data:
            raise ValueError(f'Export replay differs: {path.name}')
    else:
        path.write_bytes(data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    master = HERE / 'master-v1.png'
    source = record(master, master.read_bytes())
    generation = json.loads((HERE / 'master-v1.png.generation.json').read_bytes())
    if generation['sha256'] != source['sha256']:
        raise ValueError('Master differs from generation evidence')
    with Image.open(master) as image:
        if image.mode != 'RGBA' or image.size != (1536, 1024):
            raise ValueError('Unexpected dialog source canvas')
        art = image.crop(CROP).resize((720, 424), Image.Resampling.LANCZOS)
    alpha = art.getchannel('A')
    if max(alpha.getpixel(point) for point in ((0, 0), (719, 0), (0, 423), (719, 423))) > 2:
        raise ValueError('Dialog output corners should be transparent')
    if alpha.crop((100, 84, 620, 340)).getextrema()[0] < 245:
        raise ValueError('Dialog text area should be effectively opaque')
    buffer = io.BytesIO()
    art.save(buffer, format='PNG', optimize=True)
    output = HERE / 'panel.png'
    save(output, buffer.getvalue(), args.check)
    entry = {**record(output, buffer.getvalue()), 'width': 720, 'height': 424,
             'sourceCropLTRB': CROP, 'sourceBorderSliceTRBL': [76, 86, 76, 86],
             'sourceTextSafeLTRB': [100, 84, 620, 340], 'source': source}
    manifest = {'schemaVersion': 1, 'exports': [entry], 'userVisualAccepted': False}
    save(HERE / 'manifest.json', (json.dumps(manifest, indent=2) + '\n').encode(), args.check)


if __name__ == '__main__':
    main()
