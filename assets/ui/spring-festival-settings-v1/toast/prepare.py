"""Export the notification plate and check the contrast of its live text region."""

import argparse
import hashlib
import io
import json
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
CROP = (51, 190, 2123, 518)
SIZE = (768, 122)


def luminance(color):
    values = [value / 255 for value in color]
    linear = [value / 12.92 if value <= .04045 else ((value + .055) / 1.055) ** 2.4 for value in values]
    return sum(component * weight for component, weight in zip(linear, (.2126, .7152, .0722), strict=True))


def write(path, data, check):
    if check:
        if path.read_bytes() != data:
            raise ValueError(f'Export differs from recorded output: {path.name}')
    else:
        path.write_bytes(data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    source = HERE / 'master-v1.png'
    metadata = json.loads(source.with_name(source.name + '.generation.json').read_bytes())
    if hashlib.sha256(source.read_bytes()).hexdigest() != metadata['sha256'] or metadata['route'] != 'builtin':
        raise ValueError('Unexpected notification master')
    with Image.open(source) as image:
        alpha = image.getchannel('A')
        bounds = alpha.point(lambda value: 255 if value >= 8 else 0).getbbox()
        if not bounds or not (CROP[0] < bounds[0] and CROP[1] < bounds[1] and
                              CROP[2] > bounds[2] and CROP[3] > bounds[3]):
            raise ValueError('Notification crop would remove visible artwork')
        output = image.crop(CROP).resize(SIZE, Image.Resampling.LANCZOS)
    text_area = output.crop((76, 18, 692, 104))
    if output.getchannel('A').getextrema() != (0, 255) or text_area.getchannel('A').getextrema()[0] < 250:
        raise ValueError('Notification plate must have a transparent exterior and solid text area')
    foreground = luminance((255, 242, 207))
    light_backdrop = Image.new('RGBA', text_area.size, 'white')
    merged = Image.alpha_composite(light_backdrop, text_area).convert('RGB')
    background = max(luminance(rgb) for rgb in set(merged.get_flattened_data()))
    contrast = (foreground + .05) / (background + .05)
    if contrast < 4.5:
        raise ValueError('Notification plate has insufficient contrast for text')
    target = HERE / 'plate.png'
    buffer = io.BytesIO()
    output.save(buffer, format='PNG', optimize=True)
    png = buffer.getvalue()
    write(target, png, args.check)
    manifest = {'schemaVersion': 1, 'exports': [{
        'id': 'toast', 'file': target.relative_to(ROOT).as_posix(), 'sha256': hashlib.sha256(png).hexdigest(),
        'width': SIZE[0], 'height': SIZE[1], 'sourceCropLTRB': CROP, 'sourceBorderSliceTRBL': [26, 67, 26, 67],
        'textColor': '#fff2cf', 'minimumLabelContrast': round(contrast, 2), 'userVisualAccepted': False,
    }]}
    write(HERE / 'manifest.json', (json.dumps(manifest, indent=2) + '\n').encode(), args.check)
    print(f'Toast plate verified at {contrast:.2f}:1 text contrast')


if __name__ == '__main__':
    main()
