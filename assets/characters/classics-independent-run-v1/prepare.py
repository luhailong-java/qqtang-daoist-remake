"""Register approved-for-preview running poses on the independent 256px character canvas."""

import argparse
from contextlib import ExitStack
import hashlib
import io
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
STANDING = HERE.parent / 'classics-independent-battle-v1'
ALTERNATE = HERE.parent / 'classics-independent-run-v2'
DIRECTIONS = ('E', 'N', 'W', 'S')
ANCHOR = (128, 224)
SIZE = 256


def record(path, data):
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': hashlib.sha256(data).hexdigest()}


def save(path, data, check):
    if check:
        if path.read_bytes() != data:
            raise ValueError(f'Running pose differs from replay: {path.name}')
    else:
        path.write_bytes(data)
    return record(path, data)


def png(image):
    data = io.BytesIO()
    image.save(data, format='PNG', optimize=True)
    return data.getvalue()


def safe_box(alpha, threshold):
    return alpha.point(lambda value: 255 if value >= threshold else 0).getbbox()


def frame_at(image, rect, foot, scale, body_x=None):
    cell = image.crop(rect)
    alpha = cell.getchannel('A')
    bounds = safe_box(alpha, 16)
    if not bounds or min(bounds[0], bounds[1], cell.width-bounds[2], cell.height-bounds[3]) < 4:
        raise ValueError('Running silhouette touches its source cell edge')
    x, y = foot
    boots = alpha.crop((max(0, x-50), max(0, y-7), min(cell.width, x+51), min(cell.height, y+5)))
    if boots.getextrema()[1] < 192:
        raise ValueError('Missing visible ground contact near the inspected supporting boot')
    resized = cell.resize((round(cell.width*scale), round(cell.height*scale)), Image.Resampling.LANCZOS)
    alignment_x = x if body_x is None else body_x
    position = (ANCHOR[0]-round(alignment_x*resized.width/cell.width), ANCHOR[1]-round(y*resized.height/cell.height))
    frame = Image.new('RGBA', (SIZE, SIZE))
    frame.paste(resized, position)
    actual = frame.getchannel('A')
    if actual.histogram()[8:] != resized.getchannel('A').histogram()[8:]:
        raise ValueError('Common character anchor clips the running silhouette')
    if actual.getextrema() != (0, 255):
        raise ValueError('Running pose lost true transparency')
    return frame, safe_box(actual, 16)


def preview(poses, compare_with):
    width, row_height = 680, 112
    canvas = Image.new('RGB', (width, row_height*len(poses)), '#f4e5c5')
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.load_default(size=12)
    for row, (hero, images) in enumerate(poses):
        top = row*row_height
        draw.text((14, top+7), hero, fill='#2a4d40', font=font)
        draw.rectangle((0, top+26, width, top+111), fill='#23473c')
        for index, (direction, frame) in enumerate(zip(DIRECTIONS, images, strict=True)):
            x, y = 125+index*132, top+27
            draw.text((x+16, top+7), direction, fill='#2a4d40', font=font)
            with Image.open(compare_with/hero/(direction.lower()+'.png')) as idle:
                first = idle.resize((62, 62), Image.Resampling.LANCZOS)
            stride = frame.resize((62, 62), Image.Resampling.LANCZOS)
            ground = y+round(62*ANCHOR[1]/SIZE)
            draw.line((x, ground, x+122, ground), fill='#748679')
            canvas.paste(first, (x, y), first.getchannel('A'))
            canvas.paste(stride, (x+62, y), stride.getchannel('A'))
    return canvas


def animated_preview(poses):
    images = []
    for phase in range(2):
        canvas = Image.new('RGB', (570, 116*len(poses)), '#23473c')
        draw = ImageDraw.Draw(canvas)
        font = ImageFont.load_default(size=13)
        for row, (hero, variants) in enumerate(poses):
            top = row*116
            draw.text((16, top+12), hero, fill='#f4e5c5', font=font)
            for index, direction in enumerate(DIRECTIONS):
                x, y = 123+index*108, top+17
                draw.text((x+36, top+4), direction, fill='#f4e5c5', font=font)
                if phase == 0:
                    with Image.open(HERE/hero/(direction.lower()+'.png')) as original:
                        frame = original.resize((90, 90), Image.Resampling.LANCZOS)
                else:
                    frame = variants[index].resize((90, 90), Image.Resampling.LANCZOS)
                ground = y+round(90*ANCHOR[1]/SIZE)
                draw.line((x, ground, x+89, ground), fill='#748679')
                canvas.paste(frame, (x, y), frame.getchannel('A'))
        images.append(canvas)
    data = io.BytesIO()
    images[0].save(data, format='GIF', save_all=True, append_images=images[1:], duration=260, loop=0)
    return data.getvalue()


def load_source(stack, master, expected_sha):
    source = record(master, master.read_bytes())
    metadata = json.loads(master.with_name(master.name+'.generation.json').read_bytes())
    if source['sha256'] != expected_sha or source['sha256'] != metadata['sha256'] or metadata['route'] != 'builtin':
        raise ValueError('Running source differs from the inspected image')
    for image_input in metadata['references']:
        local = ROOT/image_input['file']
        if record(local, local.read_bytes())['sha256'] != image_input['sha256']:
            raise ValueError('Running source reference changed')
    image = stack.enter_context(Image.open(master))
    if image.mode != 'RGBA':
        raise ValueError('Expected RGBA artwork')
    return source, image


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--alternate', action='store_true')
    args = parser.parse_args()
    directory = ALTERNATE if args.alternate else HERE
    selection = json.loads((directory/'registration.json').read_bytes())
    standing = json.loads((STANDING/'manifest.json').read_bytes())['frames']
    identities = {frame['appearanceIdentity']: frame['characterId'] for frame in standing}
    frames, proof, poses = [], [], []
    for hero, setup in selection.items():
        if hero not in identities:
            raise ValueError('Unknown running pose identity')
        pictures = []
        with ExitStack() as stack:
            primary_source, primary = load_source(stack, directory/hero/'master-v1.png', setup['sha256'])
            if primary.width != primary.height or primary.width % 2 != 0:
                raise ValueError('Expected a square 2-by-2 RGBA master')
            size = primary.width//2
            for index, (direction, origin) in enumerate(zip(DIRECTIONS, setup['sourceRoots'], strict=True)):
                source, image, scale = primary_source, primary, setup['scale']
                x, y = (index%2)*size, (index//2)*size
                rect = (x, y, x+size, y+size)
                if alternate := setup.get('sourceOverrides', {}).get(direction):
                    source, image = load_source(stack, directory/hero/alternate['master'], alternate['sha256'])
                    rect = (0, 0, image.width, image.height)
                    scale = alternate['scale']
                body_x = setup['sourceBodyX'][index] if args.alternate else None
                frame, bounds = frame_at(image, rect, origin, scale, body_x)
                file = directory/hero/(direction.lower()+'.png')
                entry = save(file, png(frame), args.check)
                frames.append({**entry, 'characterId': identities[hero], 'appearanceIdentity': hero,
                               'direction': direction, 'width': SIZE, 'height': SIZE, 'anchor': ANCHOR})
                proof.append({**entry, 'master': source, 'cellLTRB': rect, 'sourceFootXY': origin,
                              'visibleBoundsAlpha16LTRB': bounds, 'wholeFrameScale': scale})
                if args.alternate:
                    proof[-1]['sourceBodyX'] = body_x
                pictures.append(frame)
        poses.append((hero, pictures))
    comparison, name = (HERE, 'two-strides.png') if args.alternate else (STANDING, 'stand-and-stride.png')
    visual = save(directory/name, png(preview(poses, comparison)), args.check)
    readback = {'schemaVersion': 1, 'registrations': proof, 'preview': visual, 'fullRunCycle': False,
                'nativeRegistration': False, 'userVisualAccepted': False}
    if args.alternate:
        readback['animatedPreview'] = save(directory/'two-stride-loop.gif', animated_preview(poses), args.check)
        readback['previewFrameMs'] = 260
    for name, data in (('manifest.json', {'schemaVersion': 1, 'frames': frames}),
                       ('readback.json', readback)):
        save(directory/name, (json.dumps(data, indent=2)+'\n').encode(), args.check)
    print(f'{len(frames)} running poses verified')


if __name__ == '__main__':
    main()
