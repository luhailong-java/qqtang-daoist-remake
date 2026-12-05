"""Export the two Guan Yu result mid-poses and replay the three-phase previews."""

import argparse
import hashlib
from io import BytesIO
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ENDPOINTS = HERE.parent / 'classics-result-poses-v1' / 'guan-yu'
SIZE = (256, 256)
GROUND = (128, 224)
ALPHA_FLOOR = 8
SCALE = .242
RESAMPLE = Image.Resampling.LANCZOS
DURATIONS = (180, 120, 200)
STATES = (('victory', 525), ('defeat', 441))


def digest(path, data):
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': hashlib.sha256(data).hexdigest()}


def persist(path, content, check):
    if check:
        if path.read_bytes() != content:
            raise ValueError(f'Replay differs: {path.name}')
    else:
        path.write_bytes(content)
    return digest(path, content)


def png(path, image, check):
    output = BytesIO()
    image.save(output, 'PNG', optimize=True)
    return {**persist(path, output.getvalue(), check), 'size': list(image.size), 'mode': image.mode}


def source():
    master = HERE / 'master-v1.png'
    raw = master.read_bytes()
    entry = digest(master, raw)
    record = json.loads(master.with_name(master.name + '.generation.json').read_bytes())
    if record['route'] != 'builtin' or record['sha256'] != entry['sha256']:
        raise ValueError('The preserved master differs from the generation record')
    for evidence in (record['prompt'], record['submission'], record['returnedMetadata'], *record['references']):
        path = ROOT / evidence['file']
        if digest(path, path.read_bytes())['sha256'] != evidence['sha256']:
            raise ValueError(f'Changed image input or evidence: {evidence["file"]}')
    return raw, {**entry, 'size': record['nativeSize']}, record['references']


def normalize(cell, hip_x):
    clean = cell.getchannel('A').point(lambda value: value if value >= ALPHA_FLOOR else 0)
    bounds = clean.getbbox()
    if not bounds or min(bounds[0], bounds[1], cell.width - bounds[2], cell.height - bounds[3]) < 24:
        raise ValueError('Visible paint approaches the source-cell boundary')
    baseline = 803
    if not clean.crop((hip_x - 128, baseline - 5, hip_x + 129, baseline + 2)).getbbox():
        raise ValueError('No paint remains at the sampled boot baseline')
    cell.putalpha(clean)
    scaled = cell.resize(tuple(round(value * SCALE) for value in cell.size), RESAMPLE)
    final = Image.new('RGBA', SIZE)
    offset = GROUND[0] - round(hip_x * SCALE), GROUND[1] - round(baseline * SCALE)
    final.paste(scaled, offset)
    alpha = final.getchannel('A')
    if alpha.getextrema() != (0, 255) or alpha.histogram()[ALPHA_FLOOR:] != scaled.getchannel('A').histogram()[ALPHA_FLOOR:]:
        raise ValueError('The registration lost transparency or clipped visible paint')
    visible = alpha.point(lambda value: 255 if value >= 24 else 0).getbbox()
    if not 172 <= visible[3] - visible[1] <= 178 or abs((visible[3] - 1) - GROUND[1]) > 1:
        raise ValueError(f'Pose scale or ground line differs from the endpoint frames: {visible}')
    return final, visible, (hip_x, baseline)


def preview_frame(sprite):
    image = Image.new('RGBA', (128, 132), '#22483d')
    ImageDraw.Draw(image).line((4, 112, 123, 112), fill='#809184')
    image.alpha_composite(sprite.resize((128, 128), RESAMPLE))
    return image.convert('RGB')


def preview(poses, check):
    board = Image.new('RGB', (456, 304), '#22483d')
    draw = ImageDraw.Draw(board)
    font = ImageFont.load_default(size=12)
    inputs, animations = [], []
    for row, ((name, _), middle) in enumerate(zip(STATES, poses, strict=True)):
        originals = []
        for suffix in ('01', '02'):
            original = ENDPOINTS / f'{name}-{suffix}.png'
            raw = original.read_bytes()
            inputs.append(digest(original, raw))
            with Image.open(BytesIO(raw)) as image:
                if image.mode != 'RGBA' or image.size != SIZE:
                    raise ValueError(f'Endpoint format differs: {original}')
                originals.append(image.copy())
        frames = [preview_frame(image) for image in (originals[0], middle, originals[1])]
        top = row * 152
        draw.text((33, top + 62), name.title(), fill='#ffedc9', font=font, anchor='mm')
        for i, (frame, label) in enumerate(zip(frames, ('Start', 'In-between', 'End'), strict=True)):
            x = 72 + i * 128
            board.paste(frame, (x, top))
            draw.text((x + 64, top + 138), label, fill='#ffedc9', font=font, anchor='mm')
        buffer = BytesIO()
        frames[0].save(buffer, 'GIF', save_all=True, append_images=frames[1:], loop=0, duration=DURATIONS)
        data = buffer.getvalue()
        with Image.open(BytesIO(data)) as movie:
            delays = []
            for i in range(movie.n_frames):
                movie.seek(i)
                delays.append(movie.info['duration'])
            if tuple(delays) != DURATIONS:
                raise ValueError(f'GIF frame count or timing differs: {name}')
        animations.append({**persist(HERE / f'{name}-loop.gif', data, check), 'phaseOrder': [
            f'{name}-01.png', f'{name}-mid.png', f'{name}-02.png'], 'previewDurationMs': list(DURATIONS)})
    return {'contact': png(HERE / 'three-phase-preview.png', board, check),
            'animations': animations, 'seamInputs': inputs}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    check = parser.parse_args().check
    raw, master, refs = source()
    exports, images = [], []
    atlas = Image.new('RGBA', (512, 256))
    with Image.open(BytesIO(raw)) as sheet:
        if sheet.mode != 'RGBA' or sheet.size != (1774, 887):
            raise ValueError('Expected the registered 1774 by 887 RGBA source')
        for i, (name, hip_x) in enumerate(STATES):
            source_box = (i * 887, 0, (i + 1) * 887, 887)
            sprite, bounds, source_point = normalize(sheet.crop(source_box), hip_x)
            images.append(sprite)
            x = i * 256
            atlas.paste(sprite, (x, 0))
            exports.append({**png(HERE / f'{name}-mid.png', sprite, check), 'state': name,
                            'phase': 'between-01-and-02', 'sourceCellLTRB': list(source_box),
                            'sourceRegistrationXY': [source_point[0] + source_box[0], source_point[1]],
                            'atlasRectXYWH': [x, 0, 256, 256], 'visibleLTRB': list(bounds)})
    for i, image in enumerate(images):
        if atlas.crop((i * 256, 0, (i + 1) * 256, 256)).tobytes() != image.tobytes():
            raise ValueError('The atlas cut differs from its corresponding sprite')
    doc = {'schemaVersion': 1, 'identity': 'guan-yu', 'sourceImage': master, 'imageInputs': refs,
           'groundAnchorTopLeftPx': list(GROUND), 'pivotBottomLeftNormalized': [.5, .125],
           'registrationScale': SCALE, 'frames': exports,
           'atlas': png(HERE / 'result-mid-atlas.png', atlas, check), 'preview': preview(images, check),
           'userVisualAccepted': False, 'liveTimingAssigned': False}
    persist(HERE / 'manifest.json', (json.dumps(doc, indent=2, ensure_ascii=False) + '\n').encode(), check)
    print('Guan Yu: 2 RGBA grounded mid-poses, exact atlas re-slice, 2 verified three-phase GIFs')


if __name__ == '__main__':
    main()
