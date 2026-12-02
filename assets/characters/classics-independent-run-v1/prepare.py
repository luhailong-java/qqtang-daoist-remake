"""Register approved-for-preview running poses on the independent 256px character canvas."""

import argparse
import hashlib
import io
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
STANDING = HERE.parent / 'classics-independent-battle-v1'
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


def frame_at(image, rect, foot, scale):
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
    position = (ANCHOR[0]-round(x*resized.width/cell.width), ANCHOR[1]-round(y*resized.height/cell.height))
    frame = Image.new('RGBA', (SIZE, SIZE))
    frame.paste(resized, position)
    actual = frame.getchannel('A')
    if actual.histogram()[8:] != resized.getchannel('A').histogram()[8:]:
        raise ValueError('Common character anchor clips the running silhouette')
    if actual.getextrema() != (0, 255):
        raise ValueError('Running pose lost true transparency')
    return frame, safe_box(actual, 16)


def preview(poses):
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
            with Image.open(STANDING/hero/(direction.lower()+'.png')) as idle:
                first = idle.resize((62, 62), Image.Resampling.LANCZOS)
            stride = frame.resize((62, 62), Image.Resampling.LANCZOS)
            ground = y+round(62*ANCHOR[1]/SIZE)
            draw.line((x, ground, x+122, ground), fill='#748679')
            canvas.paste(first, (x, y), first.getchannel('A'))
            canvas.paste(stride, (x+62, y), stride.getchannel('A'))
    return canvas


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    selection = json.loads((HERE/'registration.json').read_bytes())
    standing = json.loads((STANDING/'manifest.json').read_bytes())['frames']
    identities = {frame['appearanceIdentity']: frame['characterId'] for frame in standing}
    frames, proof, poses = [], [], []
    for hero, setup in selection.items():
        if hero not in identities:
            raise ValueError('Unknown running pose identity')
        master = HERE/hero/'master-v1.png'
        source = record(master, master.read_bytes())
        metadata = json.loads(master.with_name(master.name+'.generation.json').read_bytes())
        if source['sha256'] != setup['sha256'] or source['sha256'] != metadata['sha256'] or metadata['route'] != 'builtin':
            raise ValueError('Running source differs from the inspected image')
        for image_input in metadata['references']:
            local = ROOT/image_input['file']
            if record(local, local.read_bytes())['sha256'] != image_input['sha256']:
                raise ValueError('Running source reference changed')
        pictures = []
        with Image.open(master) as image:
            if image.mode != 'RGBA' or image.width != image.height or image.width % 2 != 0:
                raise ValueError('Expected a 2-by-2 square RGBA artwork')
            size = image.width//2
            for index, (direction, origin) in enumerate(zip(DIRECTIONS, setup['sourceRoots'], strict=True)):
                x, y = (index%2)*size, (index//2)*size
                rect = (x, y, x+size, y+size)
                frame, bounds = frame_at(image, rect, origin, setup['scale'])
                file = HERE/hero/(direction.lower()+'.png')
                entry = save(file, png(frame), args.check)
                frames.append({**entry, 'characterId': identities[hero], 'appearanceIdentity': hero,
                               'direction': direction, 'width': SIZE, 'height': SIZE, 'anchor': ANCHOR})
                proof.append({**entry, 'master': source, 'cellLTRB': rect, 'sourceFootXY': origin,
                              'visibleBoundsAlpha16LTRB': bounds, 'wholeFrameScale': setup['scale']})
                pictures.append(frame)
        poses.append((hero, pictures))
    visual = save(HERE/'stand-and-stride.png', png(preview(poses)), args.check)
    for name, data in (('manifest.json', {'schemaVersion': 1, 'frames': frames}),
                       ('readback.json', {'schemaVersion': 1, 'registrations': proof, 'preview': visual,
                                         'fullRunCycle': False, 'nativeRegistration': False, 'userVisualAccepted': False})):
        save(HERE/name, (json.dumps(data, indent=2)+'\n').encode(), args.check)
    print(f'{len(frames)} running poses verified')


if __name__ == '__main__':
    main()
