"""Export and verify the shared four-frame jade bubble break effect."""

import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SIDE = 256
PIVOT = (128, 128)
SCALE = .4
ALPHA_FLOOR = 8
MEASUREMENT_ALPHA = 24
STEPS = (('01-crack', 'Crack', 70), ('02-open', 'Open', 75),
         ('03-shards', 'Shards', 90), ('04-fade', 'Fade', 105))


def identify(path, payload):
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': sha256(payload).hexdigest()}


def write(path, payload, check):
    if check:
        if path.read_bytes() != payload:
            raise ValueError(f'Replay differs: {path.name}')
    else:
        path.write_bytes(payload)
    return identify(path, payload)


def png(path, image, check):
    stream = BytesIO()
    image.save(stream, 'PNG', optimize=True)
    return {**write(path, stream.getvalue(), check), 'size': list(image.size), 'mode': image.mode}


def checked_master():
    master = HERE / 'master-v1.png'
    meta = json.loads(master.with_name(master.name + '.generation.json').read_bytes())
    info = identify(master, master.read_bytes())
    if info['sha256'] != meta['sha256'] or meta['route'] != 'builtin':
        raise ValueError('Master differs from its recorded generation')
    for record in [meta['prompt'], meta['submission'], meta['returnedMetadata'], *meta['references']]:
        if sha256((ROOT / record['file']).read_bytes()).hexdigest() != record['sha256']:
            raise ValueError(f'Changed image input or evidence: {record["file"]}')
    return master, {**info, 'size': meta['nativeSize']}, meta['references']


def register(source, box):
    cell = source.crop(box)
    alpha = cell.getchannel('A')
    bounds = alpha.point(lambda p: 255 if p >= MEASUREMENT_ALPHA else 0).getbbox()
    if not bounds or min(bounds[0], bounds[1], cell.width - bounds[2], cell.height - bounds[3]) < 24:
        raise ValueError('Substantial source pixels are missing or reach the source cell boundary')
    center = ((bounds[0] + bounds[2]) // 2, (bounds[1] + bounds[3]) // 2)
    cell.putalpha(alpha.point(lambda p: p if p >= ALPHA_FLOOR else 0))
    scaled = cell.resize((round(cell.width * SCALE), round(cell.height * SCALE)), Image.Resampling.LANCZOS)
    output = Image.new('RGBA', (SIDE, SIDE))
    target_x = PIVOT[0] - round(center[0] * scaled.width / cell.width)
    target_y = PIVOT[1] - round(center[1] * scaled.height / cell.height)
    output.paste(scaled, (target_x, target_y))
    current_alpha = output.getchannel('A')
    if current_alpha.histogram()[ALPHA_FLOOR:] != scaled.getchannel('A').histogram()[ALPHA_FLOOR:]:
        raise ValueError('Visible effect pixels were clipped during anchor registration')
    if current_alpha.crop((96, 96, 160, 160)).getextrema() != (0, 0):
        raise ValueError('Rendered effect center is not fully transparent')
    content = current_alpha.point(lambda p: 255 if p >= ALPHA_FLOOR else 0).getbbox()
    if min(content[0], content[1], SIDE - content[2], SIDE - content[3]) < 15:
        raise ValueError('Visible output content is too near the canvas edge')
    metrics = {'sourceRegionLTRB': box, 'sourcePivotTopLeftPx': (box[0] + center[0], box[1] + center[1]),
               'contentBoxLTRBAtAlpha8': content, 'transparentCenterLTRB': (96, 96, 160, 160),
               'alphaExtrema': current_alpha.getextrema(), 'alphaPixelCount16': sum(current_alpha.histogram()[16:])}
    return output, metrics


def contact_sheet(frames):
    board = Image.new('RGBA', (576, 312))
    draw = ImageDraw.Draw(board)
    face = ImageFont.load_default(size=12)
    for row, (bg, fg) in enumerate((('#23453d', '#fff0d1'), ('#f5e6c2', '#24463d'))):
        y = row * 156
        draw.rectangle((0, y, board.width - 1, y + 155), fill=bg)
        for col, ((_, label, _), frame) in enumerate(zip(STEPS, frames, strict=True)):
            x = 144 * col + 72
            sample = frame.resize((120, 120), Image.Resampling.LANCZOS)
            board.alpha_composite(sample, (x - 60, y + 9))
            draw.text((x, y + 140), label, fill=fg, font=face, anchor='mm')
    return board.convert('RGB')


def animation(frames, check):
    output = BytesIO()
    durations = [life for _, _, life in STEPS]
    frames[0].save(output, 'PNG', save_all=True, append_images=frames[1:], loop=0,
                   duration=durations, disposal=0, blend=0)
    payload = output.getvalue()
    with Image.open(BytesIO(payload)) as decoded:
        if decoded.n_frames != len(frames):
            raise ValueError('Animation preview lost a frame')
        for number, frame in enumerate(frames):
            decoded.seek(number)
            if decoded.tobytes() != frame.tobytes() or decoded.info['duration'] != durations[number]:
                raise ValueError(f'Preview replay changed frame {number + 1}')
    return {**write(HERE / 'bubble-break-preview.apng', payload, check),
            'frameDurationMs': durations, 'previewLoop': True}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--check', action='store_true')
    args = cli.parse_args()
    master, source, references = checked_master()
    with Image.open(master) as raw:
        if raw.mode != 'RGBA' or raw.getchannel('A').getextrema() != (0, 255):
            raise ValueError('Expected a genuine transparent RGBA source')
        x = (0, (raw.width + 1) // 2, raw.width)
        y = (0, (raw.height + 1) // 2, raw.height)
        boxes = [(x[col], y[row], x[col + 1], y[row + 1]) for row in range(2) for col in range(2)]
        records = [register(raw, bounds) for bounds in boxes]
    frames = [sprite for sprite, _ in records]
    counts = [metrics['alphaPixelCount16'] for _, metrics in records]
    if not counts[0] > counts[1] > counts[2] > counts[3] > 0 or records[-1][1]['alphaExtrema'][1] > 150:
        raise ValueError('The effect must lose material and reach a softly transparent final frame')
    atlas = Image.new('RGBA', (SIDE * len(STEPS), SIDE))
    entries = []
    for number, ((name, _, life), (frame, metrics)) in enumerate(zip(STEPS, records, strict=True)):
        rect = (number * SIDE, 0, SIDE, SIDE)
        atlas.paste(frame, rect[:2])
        entries.append({**png(HERE / f'{name}.png', frame, args.check), **metrics, 'state': name,
                        'rectTopLeftXYWH': rect, 'previewDurationMs': life})
    for index, image in enumerate(frames):
        rect = (index * SIDE, 0, (index + 1) * SIDE, SIDE)
        if atlas.crop(rect).tobytes() != image.tobytes():
            raise ValueError(f'Atlas slice {index + 1} differs from individual frame')
    manifest = {'schemaVersion': 1, 'sourceImage': source, 'imageInputs': references,
                'pivotTopLeftPx': PIVOT, 'pivotNormalized': (.5, .5), 'positiveY': 'down',
                'sourceScale': SCALE, 'sourceAlphaFloor': ALPHA_FLOOR, 'frames': entries,
                'atlas': png(HERE / 'bubble-break-4x1.png', atlas, args.check),
                'scalePreview': png(HERE / 'scale-preview.png', contact_sheet(frames), args.check),
                'animationPreview': animation(frames, args.check), 'userVisualAccepted': False}
    write(HERE / 'manifest.json', (json.dumps(manifest, indent=2) + '\n').encode(), args.check)
    print(f'Four 256px RGBA bubble frames, transparent centers and exact atlas/APNG playback; visible coverage {counts}.')


if __name__ == '__main__':
    main()
