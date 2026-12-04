"""Export Lin Chong's lateral airborne poses and replay authored stride cycles."""

import argparse
import hashlib
from io import BytesIO
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
GROUND = (128, 224)
SIZE = 256
NAMES = ('e-air-a', 'e-air-b', 'w-air-a', 'w-air-b')
TIMING = (120, 80, 120, 80)


def describe(path, data):
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': hashlib.sha256(data).hexdigest()}


def write(path, data, check):
    if check:
        if path.read_bytes() != data:
            raise ValueError(f'Replay differs: {path.name}')
    else:
        path.write_bytes(data)
    return describe(path, data)


def png(path, image, check):
    stream = BytesIO()
    image.save(stream, 'PNG', optimize=True)
    return write(path, stream.getvalue(), check)


def provenance(master):
    record = json.loads(master.with_name(master.name + '.generation.json').read_bytes())
    source = describe(master, master.read_bytes())
    if record['route'] != 'builtin' or source['sha256'] != record['sha256']:
        raise ValueError('Raw master differs from the preserved generation evidence')
    files = [record['prompt'], record['submission'], record['returnedMetadata'], *record['references']]
    for reference in files:
        path = ROOT / reference['file']
        if describe(path, path.read_bytes())['sha256'] != reference['sha256']:
            raise ValueError(f'Changed generation input: {reference["file"]}')
    return source, record['references']


def pose(image, box, data, scale):
    cropped = image.crop(box)
    alpha = cropped.getchannel('A').point(lambda value: value if value >= 8 else 0)
    visible = alpha.getbbox()
    if not visible or min(visible[0], visible[1], cropped.width - visible[2], cropped.height - visible[3]) < 4:
        raise ValueError(f'Visible silhouette reaches a source-cell boundary: {box}')
    x, y = data['boot']
    if not (0 <= x < cropped.width and 0 <= y < cropped.height):
        raise ValueError(f'Boot sample is outside its cell: {data}')
    if alpha.crop((x - 7, y - 6, x + 8, y + 5)).getextrema()[1] < 170:
        raise ValueError(f'Boot sample missed the visible shoe: {data}')
    cropped.putalpha(alpha)
    scaled = cropped.resize(tuple(round(n * scale) for n in cropped.size), Image.Resampling.LANCZOS)
    lowest = data['bootTargetY']
    origin = (GROUND[0] - round(data['hipAxisX'] * scale), lowest - round(y * scale))
    rendered = Image.new('RGBA', (SIZE, SIZE))
    rendered.paste(scaled, origin)
    final = rendered.getchannel('A')
    if final.getextrema() != (0, 255) or final.histogram()[8:] != scaled.getchannel('A').histogram()[8:]:
        raise ValueError('The export cropped visible art or lost transparency')
    bounds = final.point(lambda value: 255 if value >= 16 else 0).getbbox()
    if not 160 <= bounds[3] - bounds[1] <= 182:
        raise ValueError(f'Pose height outside the lateral run target: {bounds}')
    if not 10 <= GROUND[1] - lowest <= 14 or bounds[3] > GROUND[1]:
        raise ValueError(f'A shoe or spear end misses the intended airborne clearance: {bounds}')
    return rendered, (origin[0] + round(x * scale), lowest), bounds


def thumb(sprite):
    frame = Image.new('RGBA', (128, 133), '#22483d')
    raster = sprite.convert('RGBA')
    alpha = raster.getchannel('A').point(lambda value: value if value >= 8 else 0)
    raster.putalpha(alpha)
    ImageDraw.Draw(frame).line((4, 112, 123, 112), fill='#809184')
    frame.alpha_composite(raster.resize((128, 128), Image.Resampling.LANCZOS))
    return frame.convert('RGB')


def gif(folder, name, frames, sequence, check):
    buffer = BytesIO()
    frames[0].save(buffer, 'GIF', save_all=True, append_images=frames[1:], loop=0, duration=TIMING)
    raw = buffer.getvalue()
    with Image.open(BytesIO(raw)) as decoder:
        if decoder.n_frames != len(frames):
            raise ValueError(f'An animation frame was dropped: {name}')
        for i, delay in enumerate(TIMING):
            decoder.seek(i)
            if decoder.info['duration'] != delay:
                raise ValueError(f'Preview duration mismatch: {name}')
    return {**write(folder / name, raw, check), 'order': sequence, 'previewDurationMs': TIMING}


def previews(folder, hero, sprites, check):
    panel = Image.new('RGB', (552, 301), '#22483d')
    labels = ImageDraw.Draw(panel)
    font = ImageFont.load_default(size=11)
    inputs, loops = [], []
    for row, direction in enumerate(('e', 'w')):
        contacts = []
        for age in (1, 2):
            path = ROOT / f'assets/characters/classics-independent-run-v{age}' / hero / f'{direction}.png'
            raw = path.read_bytes()
            ref = describe(path, raw)
            inputs.append(ref)
            with Image.open(BytesIO(raw)) as source:
                contacts.append((source.convert('RGBA'), ref['file']))
        first, second = row * 2, row * 2 + 1
        groups = (contacts[0], (sprites[first], f'{NAMES[first]}.png'),
                  contacts[1], (sprites[second], f'{NAMES[second]}.png'))
        frames = [thumb(sprite) for sprite, _ in groups]
        labels.text((25, row * 151 + 45), direction.upper(), font=font, fill='#fbebc6', anchor='mm')
        for index, (frame, caption) in enumerate(zip(frames, ('Contact A', 'Air A', 'Contact B', 'Air B'), strict=True)):
            x, y = 40 + index * 128, row * 151
            panel.paste(frame, (x, y))
            labels.text((x + 64, y + 139), caption, font=font, fill='#fbebc6', anchor='mm')
        loops.append(gif(folder, f'{direction}-loop.gif', frames, [path for _, path in groups], check))
    return {'contact': png(folder / 'run-cycle-preview.png', panel, check), 'loops': loops, 'seamInputs': inputs}


def export(folder, check):
    registration = json.loads((folder / 'registration.json').read_bytes())
    hero = registration['identity']
    draft, draft_refs = provenance(folder / 'master-v1.png')
    source, refs = provenance(folder / 'master-v2.png')
    top_x, bottom_x, split_y = registration['cutsTopXBottomXY']
    frames, sprites = [], []
    atlas = Image.new('RGBA', (SIZE * 2, SIZE * 2))
    with Image.open(folder / 'master-v2.png') as master:
        if master.mode != 'RGBA' or master.getchannel('A').getextrema() != (0, 255):
            raise ValueError('A transparent RGBA master is required')
        rects = ((0, 0, top_x, split_y), (top_x, 0, master.width, split_y),
                 (0, split_y, bottom_x, master.height), (bottom_x, split_y, master.width, master.height))
        for index, (name, box, data) in enumerate(zip(NAMES, rects, registration['poses'], strict=True)):
            sprite, boot, bounds = pose(master, box, data, registration['scale'])
            sprites.append(sprite)
            x, y = (index % 2) * SIZE, (index // 2) * SIZE
            atlas.paste(sprite, (x, y))
            image = png(folder / (name + '.png'), sprite, check)
            frames.append({**image, 'id': name, 'direction': name[0].upper(), 'size': (SIZE, SIZE),
                           'atlasRectXYWH': (x, y, SIZE, SIZE), 'sourceFile': source['file'],
                           'sourceRectLTRB': box, 'visibleLTRB': bounds,
                           'groundAnchorTopLeftPx': GROUND, 'lowestBootSampleTopLeftPx': boot,
                           'bootLiftPx': GROUND[1] - boot[1], 'contact': False})
    for frame, sprite in zip(frames, sprites, strict=True):
        x, y = frame['atlasRectXYWH'][:2]
        if atlas.crop((x, y, x + SIZE, y + SIZE)).tobytes() != sprite.tobytes():
            raise ValueError(f'The atlas re-slice changed pixels: {frame["id"]}')
    if len({frame['sha256'] for frame in frames}) != len(NAMES):
        raise ValueError('Some of the airborne frames contain identical sprite data')
    manifest = {'schemaVersion': 1, 'identity': hero, 'source': source, 'imageInputs': refs,
                'preservedDraft': {**draft, 'imageInputs': draft_refs},
                'frames': frames, 'groundAnchorTopLeftPx': GROUND, 'pivotBottomLeftNormalized': (.5, .125),
                'atlas': {**png(folder / 'run-air-atlas.png', atlas, check), 'size': atlas.size},
                'preview': previews(folder, hero, sprites, check),
                'userVisualAccepted': False, 'liveTimingAssigned': False}
    write(folder / 'manifest.json', (json.dumps(manifest, indent=2) + '\n').encode(), check)
    heights = [frame['visibleLTRB'][3] - frame['visibleLTRB'][1] for frame in frames]
    clearance = [frame['bootLiftPx'] for frame in frames]
    print(f'{hero}: 4 RGBA air poses, heights {heights}, shoe lift {clearance}, atlas and 2 replayable loops')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    export(HERE, parser.parse_args().check)


if __name__ == '__main__':
    main()
