"""Export compact runtime images for the Spring character gallery and records pages."""

import argparse
import hashlib
import io
import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / 'assets/ui/spring-festival-v3'
ILLUSTRATIONS = {'gallery': (768, 'RGB'), 'records': (384, 'RGBA')}


def record(file, data):
    return {'file': file.relative_to(ROOT).as_posix(), 'sha256': hashlib.sha256(data).hexdigest()}


def save(file, data, check):
    if check:
        if file.read_bytes() != data:
            raise ValueError(f'Runtime illustration differs: {file}')
    else:
        file.write_bytes(data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    exports = []
    for group, (size, mode) in ILLUSTRATIONS.items():
        folder = FOLDER / group
        master = folder / 'master-v1.png'
        master_record = record(master, master.read_bytes())
        generation = json.loads((folder / 'master-v1.png.generation.json').read_bytes())
        if any(master_record[key] != generation[key] for key in master_record):
            raise ValueError(f'Generation record differs from master: {group}')
        with Image.open(master) as image:
            if image.mode != mode or image.size != (1254, 1254):
                raise ValueError(f'Unexpected canvas for {group}')
            export = image.resize((size, size), Image.Resampling.LANCZOS)
            if mode == 'RGBA' and export.getchannel('A').getextrema() != (0, 255):
                raise ValueError('Records artwork must include transparent and opaque pixels')
            data = io.BytesIO()
            export.save(data, format='PNG', optimize=True)
        output = folder / 'runtime.png'
        save(output, data.getvalue(), args.check)
        exports.append({**record(output, data.getvalue()), 'size': [size, size], 'mode': mode,
                        'source': master_record})
    manifest = {'schemaVersion': 1, 'operation': 'Full canvas Lanczos resize', 'exports': exports}
    save(FOLDER / 'illustrations.json', (json.dumps(manifest, indent=2) + '\n').encode(), args.check)


if __name__ == '__main__':
    main()
