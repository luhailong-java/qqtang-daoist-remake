"""Export landscape launch backgrounds and verify their actual source images."""

import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageFont


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
WORDMARK = ROOT / 'assets/ui/spring-festival-v6/logo_spring.png'
LOADING = HERE.parent / 'loading'
PROGRESS_INPUTS = (LOADING / 'progress-track.png', LOADING / 'progress-fill.png')
PRESETS = (
    ('startup-4x3', (800, 600), .5, .88),
    ('startup-16x9', (1600, 900), .5, .88),
    ('startup-20x9', (1600, 720), .11, .94),
)


def identify(path, data):
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': sha256(data).hexdigest()}


def save(path, data, check):
    if check:
        if path.read_bytes() != data:
            raise ValueError(f'Replay differs: {path.name}')
    else:
        path.write_bytes(data)
    return identify(path, data)


def png(path, image, check):
    stream = BytesIO()
    image.save(stream, 'PNG', optimize=True)
    return {**save(path, stream.getvalue(), check), 'size': list(image.size), 'mode': image.mode}


def evidence():
    master = HERE / 'master-v1.png'
    record_path = master.with_name(master.name + '.generation.json')
    record = json.loads(record_path.read_bytes())
    original = identify(master, master.read_bytes())
    if record['route'] != 'builtin' or record['sha256'] != original['sha256']:
        raise ValueError('The startup master differs from its original generation record')
    for item in [record['prompt'], record['submission'], record['returnedMetadata'], *record['references']]:
        if sha256((ROOT / item['file']).read_bytes()).hexdigest() != item['sha256']:
            raise ValueError(f'Changed input or evidence: {item["file"]}')
    return master, {**original, 'size': record['nativeSize']}, record['references']


def crop_for(source, size, vertical_position):
    width, height = source.size
    out_w, out_h = size
    crop_w = min(width, round(height * out_w / out_h))
    crop_h = min(height, round(width * out_h / out_w))
    left = (width - crop_w) // 2
    top = round((height - crop_h) * vertical_position)
    box = left, top, left + crop_w, top + crop_h
    return source.crop(box).resize(size, Image.Resampling.LANCZOS), list(box)


def proof(pictures):
    preview = Image.new('RGB', (752, 572), '#183631')
    font = ImageFont.load_default(size=12)
    draw = ImageDraw.Draw(preview)
    progress = runpy.run_path(str(LOADING / 'prepare.py'))
    with Image.open(WORDMARK) as image:
        full_wordmark = image.convert('RGBA')
    with Image.open(PROGRESS_INPUTS[0]) as image:
        track = image.copy()
    with Image.open(PROGRESS_INPUTS[1]) as image:
        fill = image.copy()
    layout = (('4:3', (16, 29), 288), ('16:9', (320, 29), 416), ('20:9', (96, 304), 560))
    for (title, xy, width), figure, (*_, progress_y) in zip(layout, pictures, PRESETS, strict=True):
        screen = figure.copy()
        screen.thumbnail((width, 252), Image.Resampling.LANCZOS)
        mark = full_wordmark.copy()
        mark.thumbnail((round(screen.width * .53), round(screen.height * .31)), Image.Resampling.LANCZOS)
        screen.paste(mark, ((screen.width - mark.width) // 2, round(screen.height * .08)), mark.getchannel('A'))
        rail_width = round(figure.width * .44)
        rail = Image.alpha_composite(progress['expand'](track, rail_width), progress['layer'](fill, rail_width, 60))
        scale = screen.width / figure.width
        rail = rail.resize((round(rail.width * scale), round(rail.height * scale)), Image.Resampling.LANCZOS)
        screen.paste(rail, ((screen.width - rail.width) // 2, round(screen.height * progress_y - rail.height / 2)),
                     rail.getchannel('A'))
        preview.paste(screen, xy)
        draw.text((xy[0], xy[1] - 16), title, fill='#f6e5c4', font=font)
    return preview


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    master, source, refs = evidence()
    figures, exports = [], []
    with Image.open(master) as raw:
        if raw.width <= raw.height or raw.convert('RGBA').getchannel('A').getextrema() != (255, 255):
            raise ValueError('Expected an opaque landscape master')
        original = raw.convert('RGB')
        for name, size, vertical_position, progress_y in PRESETS:
            image, crop = crop_for(original, size, vertical_position)
            figures.append(image)
            exports.append({**png(HERE / f'{name}.png', image, args.check), 'sourceCropLTRB': crop,
                            'previewProgress': {'centerX': .5, 'centerY': progress_y, 'width': .44}})
    preview = png(HERE / 'startup-layout-preview.png', proof(figures), args.check)
    manifest = {'schemaVersion': 1, 'sourceImage': source, 'imageInputs': refs, 'outputs': exports,
                'preview': {**preview, 'completionPercent': 60,
                            'imageInputs': [identify(path, path.read_bytes()) for path in (WORDMARK, *PROGRESS_INPUTS)]},
                'previewWordmark': {'centerX': .5, 'topY': .08, 'maxWidth': .53, 'maxHeight': .31},
                'userVisualAccepted': False}
    save(HERE / 'manifest.json', (json.dumps(manifest, indent=2) + '\n').encode(), args.check)
    print(f'{len(exports)} opaque startup crops with verified source and layout preview')


if __name__ == '__main__':
    main()
