"""Register and verify the four authored Sun Wukong bubble-escape poses."""

import argparse
import hashlib
from io import BytesIO
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SIZE = 256
GROUND = (128, 224)
SCALE = .35
STAGES = (
    ('01-crack', 324, (302, 484), 198, {'chest': (343, 335), 'bubbleCenter': (316, 313)}),
    ('02-open', 314, (327, 530), 211, {'chest': (325, 307), 'bubbleCenter': (315, 315)}),
    ('03-land', 320, (397, 540), 224, {'chest': (328, 349), 'bubbleCenter': (324, 487)}),
    ('04-ready', 294, (365, 540), 224, {'chest': (297, 305), 'weaponGrip': (187, 265)}),
)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def describe(path):
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': sha(path.read_bytes())}


def output(path, data, check):
    if check:
        if path.read_bytes() != data:
            raise ValueError(f'Replay differs: {path.name}')
    else:
        path.write_bytes(data)
    return describe(path)


def png(path, image, check):
    stream = BytesIO()
    image.save(stream, 'PNG', optimize=True)
    return output(path, stream.getvalue(), check)


def verified_master(path):
    sidecar = path.with_name(path.name + '.generation.json')
    record = json.loads(sidecar.read_bytes())
    if record['route'] != 'builtin' or describe(path)['sha256'] != record['sha256']:
        raise ValueError('The recorded and actual source raster differ')
    required = [record['prompt'], record['submission'], record['returnedMetadata'], *record['references']]
    for item in required:
        if sha((ROOT / item['file']).read_bytes()) != item['sha256']:
            raise ValueError(f'Generation evidence changed: {item["file"]}')
    return record['references']


def registered(cell, axis_x, boot, bottom, points, scale):
    alpha = cell.getchannel('A').point(lambda value: value if value >= 8 else 0)
    bounds = alpha.getbbox()
    if not bounds or min(bounds[0], bounds[1], cell.width - bounds[2], cell.height - bounds[3]) < 4:
        raise ValueError('The visible source reaches a crop boundary')
    sx, sy = boot
    if alpha.crop((sx - 7, sy - 5, sx + 8, sy + 4)).getextrema()[1] < 192:
        raise ValueError(f'Boot landmark misses its marked silhouette: {boot}')
    cell.putalpha(alpha)
    scaled = cell.resize(tuple(round(n * scale) for n in cell.size), Image.Resampling.LANCZOS)
    left = GROUND[0] - round(axis_x * scale)
    top = bottom - round(sy * scale)
    canvas = Image.new('RGBA', (SIZE, SIZE))
    canvas.paste(scaled, (left, top))
    finished = canvas.getchannel('A')
    if finished.getextrema() != (0, 255) or finished.histogram()[8:] != scaled.getchannel('A').histogram()[8:]:
        raise ValueError('Registration clipped visible pixels or removed transparency')
    attachments = {name: (left + round(x * scale), top + round(y * scale)) for name, (x, y) in points.items()}
    attachments['bootLandmark'] = (left + round(sx * scale), bottom)
    if any(not (0 <= x < SIZE and 0 <= y < SIZE) for x, y in attachments.values()):
        raise ValueError('An exported attachment lies outside the sprite')
    return canvas, attachments


def thumbnail(image):
    return image.resize((128, 128), Image.Resampling.LANCZOS)


def preview(folder, character, sprites, check):
    hold_path = ROOT / 'assets/characters/classics-independent-trapped-v1' / f'{character}.png'
    idle_path = ROOT / 'assets/characters/classics-independent-battle-v1' / character / 's.png'
    with Image.open(hold_path) as hold, Image.open(idle_path) as idle:
        sequence = [hold.convert('RGBA'), *sprites, idle.convert('RGBA')]
    names = ('hold ref', 'rim cracks', 'bubble opens', 'landing', 'ready', 'idle ref')
    panel = Image.new('RGB', (6 * 128, 154), '#21483d')
    draw = ImageDraw.Draw(panel)
    font = ImageFont.load_default(size=11)
    stage_frames = []
    for idx, (sprite, name) in enumerate(zip(sequence, names, strict=True)):
        still = Image.new('RGB', (128, 154), '#21483d')
        caption = ImageDraw.Draw(still)
        caption.line((4, 130, 123, 130), fill='#6c8274')
        caption.text((64, 146), name, anchor='ms', fill='#fbebc6', font=font)
        art = thumbnail(sprite)
        still.paste(art, (0, 18), art.getchannel('A'))
        panel.paste(still, (idx * 128, 0))
        stage_frames.append(still)
    draw.line((0, 2, panel.width, 2), fill='#22463a')
    contact = png(folder / 'escape-preview.png', panel, check)
    stream = BytesIO()
    durations = (270, 100, 110, 120, 160, 310)
    stage_frames[0].save(stream, 'GIF', save_all=True, append_images=stage_frames[1:], loop=0, duration=durations)
    movie = output(folder / 'escape-preview.gif', stream.getvalue(), check)
    return {'contact': contact, 'gif': movie, 'previewDurationMs': durations,
            'endpointInputs': [describe(hold_path), describe(idle_path)]}


def export_escape(folder, character, stages, scale, check, cuts=None):
    source = folder / 'master-v1.png'
    refs = verified_master(source)
    figures, frames = [], []
    atlas = Image.new('RGBA', (len(stages) * SIZE, SIZE))
    with Image.open(source) as image:
        if image.mode != 'RGBA' or image.width < 800 or image.height < 800:
            raise ValueError('Expected a full-resolution 2×2 transparent master')
        top_column, bottom_column, midpoint = cuts or (image.width // 2, image.width // 2, image.height // 2)
        rects = ((0, 0, top_column, midpoint), (top_column, 0, image.width, midpoint),
                 (0, midpoint, bottom_column, image.height), (bottom_column, midpoint, image.width, image.height))
        for idx, ((name, x_axis, boot, bottom, points), rect) in enumerate(zip(stages, rects, strict=True)):
            figure, attachments = registered(image.crop(rect), x_axis, boot, bottom, points, scale)
            figures.append(figure)
            atlas.paste(figure, (idx * SIZE, 0))
            frame = png(folder / (name + '.png'), figure, check)
            frames.append({**frame, 'phase': name, 'size': (SIZE, SIZE), 'sourceCellLTRB': rect,
                           'atlasRectXYWH': (idx * SIZE, 0, SIZE, SIZE), 'sourceRegistration': {'axisX': x_axis, 'boot': boot, **points},
                           'attachmentsTopLeft': attachments, 'groundContact': idx >= 2})
    for idx, figure in enumerate(figures):
        if atlas.crop((idx * SIZE, 0, (idx + 1) * SIZE, SIZE)).tobytes() != figure.tobytes():
            raise ValueError('Atlas re-slicing changed sprite pixels')
    if len({frame['sha256'] for frame in frames}) != len(stages):
        raise ValueError('Found a duplicated motion pose')
    manifest = {'schemaVersion': 1, 'character': character, 'state': 'bubble-escape',
                'groundAnchorTopLeftPx': GROUND, 'pivotBottomLeftNormalized': (.5, .125),
                'source': describe(source), 'imageInputs': refs, 'frames': frames,
                'atlas': {**png(folder / 'escape-4x1.png', atlas, check), 'size': atlas.size},
                'preview': preview(folder, character, figures, check), 'userVisualAccepted': False, 'liveTimingAssigned': False}
    output(folder / 'manifest.json', (json.dumps(manifest, indent=2) + '\n').encode(), check)
    print('4 RGBA poses, atlas cut round-trip, per-frame anchors and 6-pose preview')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    export_escape(HERE, 'sun-wukong', STAGES, SCALE, args.check)


if __name__ == '__main__':
    main()
