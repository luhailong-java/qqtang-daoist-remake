"""Register bubble capture poses and replay their shared seam with bubble escape."""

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
BUBBLE = (128, 120)
NAMES = ('01-enclose', '02-sealed', '03-lean-left', '04-lean-right')
HOLD_LOOP = (1, 2, 1, 3)
ESCAPE = ('01-crack', '02-open', '03-land', '04-ready')


def identify(path, raw):
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': hashlib.sha256(raw).hexdigest()}


def persist(path, content, check):
    if check and path.read_bytes() != content:
        raise ValueError(f'Replay differs: {path.name}')
    if not check:
        path.write_bytes(content)
    return identify(path, content)


def png(path, image, check):
    stream = BytesIO()
    image.save(stream, 'PNG', optimize=True)
    return persist(path, stream.getvalue(), check)


def provenance(source):
    raw = source.read_bytes()
    record = json.loads(source.with_name(source.name + '.generation.json').read_bytes())
    item = identify(source, raw)
    if record['route'] != 'builtin' or item['sha256'] != record['sha256']:
        raise ValueError('Raw master differs from generation evidence')
    required = [record['prompt'], record['submission'], record['returnedMetadata'], *record['references']]
    for proof in required:
        path = ROOT / proof['file']
        if identify(path, path.read_bytes())['sha256'] != proof['sha256']:
            raise ValueError(f'Changed evidence: {proof["file"]}')
    return item, record['references']


def register(source, box, frame, scale, entering):
    crop = source.crop(box)
    alpha = crop.getchannel('A').point(lambda value: value if value >= 8 else 0)
    bounds = alpha.getbbox()
    if not bounds or min(bounds[0], bounds[1], crop.width-bounds[2], crop.height-bounds[3]) < 4:
        raise ValueError(f'Artwork touches a source cell boundary: {frame}')
    crop.putalpha(alpha)
    anchor = GROUND if entering else BUBBLE
    x, y = frame['axis']
    if not (0 <= x < crop.width and 0 <= y < crop.height):
        raise ValueError('The registration point lies outside the source cell')
    widths = tuple(round(n * scale) for n in crop.size)
    scaled = crop.resize(widths, Image.Resampling.LANCZOS)
    offset = anchor[0] - round(x * scale), anchor[1] - round(y * scale)
    image = Image.new('RGBA', (SIZE, SIZE))
    image.paste(scaled, offset)
    finish = image.getchannel('A')
    if finish.getextrema() != (0, 255) or finish.histogram()[8:] != scaled.getchannel('A').histogram()[8:]:
        raise ValueError(f'Registration clipped visible art: {frame}')
    out_box = finish.point(lambda value: 255 if value >= 16 else 0).getbbox()
    attachment = {'ground': GROUND, 'bubbleCenter': BUBBLE}
    for name, (px, py) in frame['landmarks'].items():
        q = offset[0]+round(px*scale), offset[1]+round(py*scale)
        if not (0 <= q[0] < SIZE and 0 <= q[1] < SIZE):
            raise ValueError(f'Attachment lands outside canvas: {name}')
        attachment[name] = q
    return image, attachment, out_box


def with_background(sprite):
    image = Image.new('RGBA', (128, 137), '#23493c')
    draw = ImageDraw.Draw(image)
    draw.line((5, 112, 122, 112), fill='#6f8274')
    thumb = sprite.resize((128, 128), Image.Resampling.LANCZOS)
    image.alpha_composite(thumb)
    return image.convert('RGB')


def gif_bytes(frames, durations):
    stream = BytesIO()
    frames[0].save(stream, 'GIF', save_all=True, append_images=frames[1:], loop=0, duration=durations)
    raw = stream.getvalue()
    with Image.open(BytesIO(raw)) as animation:
        if animation.n_frames != len(frames):
            raise ValueError('The animation encoder dropped a displayed phase')
        for i, duration in enumerate(durations):
            animation.seek(i)
            if animation.info['duration'] != duration:
                raise ValueError('Encoded frame duration differs from the preview record')
    return raw


def previews(folder, hero, sprites, check):
    idle = ROOT / 'assets/characters/classics-independent-battle-v1' / hero / 's.png'
    escape_dir = HERE.parent / f'classics-{hero}-bubble-escape-v1'
    inputs = [idle, *(escape_dir / (name+'.png') for name in ESCAPE)]
    assets = []
    for path in inputs:
        with Image.open(path) as sprite:
            assets.append(sprite.convert('RGBA'))
    stand, *escape = assets
    full = [stand, sprites[0], *[sprites[i] for i in HOLD_LOOP], sprites[1], *escape, stand]
    lengths = (250, 110, 150, 120, 150, 120, 150, 100, 110, 120, 160, 300)
    labels = ('Stand', 'Enclose', 'Sealed', 'Lean left', 'Center', 'Lean right', 'Center',
              'Crack', 'Open', 'Land', 'Ready', 'Stand')
    board = Image.new('RGB', (6*128, 2*150), '#23493c')
    font = ImageFont.load_default(size=11)
    subtitles = ImageDraw.Draw(board)
    frames = [with_background(sprite) for sprite in full]
    for i, (frame, label) in enumerate(zip(frames, labels, strict=True)):
        x, y = (i % 6)*128, (i // 6)*150
        board.paste(frame, (x, y))
        subtitles.text((x+64, y+142), label, anchor='mm', font=font, fill='#f9ead0')
    cover = png(folder / 'capture-sequence.png', board, check)
    review = persist(folder / 'capture-sequence.gif', gif_bytes(frames, lengths), check)
    hold = [with_background(sprites[i]) for i in HOLD_LOOP]
    hold_ms = (180, 130, 180, 130)
    hold_preview = persist(folder / 'hold-preview.gif', gif_bytes(hold, hold_ms), check)
    return {'contact': cover, 'gif': review, 'previewDurationMs': lengths,
            'holdGif': hold_preview, 'holdLoopPreviewMs': hold_ms,
            'seamInputs': [identify(path, path.read_bytes()) for path in inputs]}


def export_capture(folder, check):
    registration = json.loads((folder/'registration.json').read_bytes())
    hero = registration['identity']
    path = folder/'master-v1.png'
    source, refs = provenance(path)
    cut_a, cut_b, cut_y = registration['cutsTopXBottomXY']
    figures, frame_records = [], []
    atlas = Image.new('RGBA', (4*SIZE, SIZE))
    with Image.open(path) as original:
        if original.mode != 'RGBA':
            raise ValueError('Bubble master must have an alpha channel')
        boxes = ((0,0,cut_a,cut_y), (cut_a,0,original.width,cut_y),
                 (0,cut_y,cut_b,original.height), (cut_b,cut_y,original.width,original.height))
        for i, (name, box, frame) in enumerate(zip(NAMES, boxes, registration['frames'], strict=True)):
            sprite, points, bounds = register(original,box,frame,registration['scale'],i==0)
            figures.append(sprite)
            atlas.paste(sprite,(i*SIZE,0))
            data = png(folder/(name+'.png'),sprite,check)
            frame_records.append({**data, 'id':name, 'size':(SIZE,SIZE), 'sourceCellLTRB':box,
                                  'atlasRectXYWH':(i*SIZE,0,SIZE,SIZE), 'visibleLTRB':bounds,
                                  'landmarksTopLeft':points, 'closedBubble':i!=0})
    for i, figure in enumerate(figures):
        if atlas.crop((i*SIZE,0,(i+1)*SIZE,SIZE)).tobytes()!=figure.tobytes():
            raise ValueError('Atlas round-trip changed sprite pixels')
    if len({row['sha256'] for row in frame_records})!=len(NAMES):
        raise ValueError('Capture phases contain duplicate image data')
    widths = [(row['visibleLTRB'][2]-row['visibleLTRB'][0]) for row in frame_records[1:]]
    if max(widths)-min(widths)>16:
        raise ValueError(f'The closed bubble changes visible width: {widths}')
    overview = {'schemaVersion':1, 'identity':hero, 'source':source, 'imageInputs':refs,
                'groundTopLeftPx':GROUND, 'bubbleCenterTopLeftPx':BUBBLE,
                'atlas':{**png(folder/'capture-atlas.png',atlas,check),'size':atlas.size}, 'frames':frame_records,
                'captureOrder':list(NAMES[:2]),'holdLoopOrder':[NAMES[i] for i in HOLD_LOOP],
                'preview':previews(folder,hero,figures,check), 'userVisualAccepted':False,'liveTimingAssigned':False}
    persist(folder/'manifest.json',(json.dumps(overview,indent=2)+'\n').encode(),check)
    print(f'{hero}: 4 capture/hold RGBA frames, bubble-width spread {max(widths)-min(widths)} px, atlas and full transition replay')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    export_capture(HERE,parser.parse_args().check)


if __name__ == '__main__':
    main()
