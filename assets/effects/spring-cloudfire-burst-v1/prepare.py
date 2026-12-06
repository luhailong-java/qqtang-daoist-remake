"""Export original Spring cloudfire phases around the existing peak frame."""

import argparse
from io import BytesIO
import json
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageFont


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
WRITER = HERE.parent / 'spring-bubble-break-v1' / 'prepare.py'
SHARED = runpy.run_path(str(WRITER))
MASTER = HERE / 'master-v1.png'
RECEIPT = HERE / 'master-v1.png.generation.json'
PEAK = HERE.parent / 'spring-festival-v1' / 'burst.png'
LANTERN = ROOT / 'assets/ui/spring-festival-v1/ornaments/lantern.png'
SIDE = 256
RESAMPLE = Image.Resampling.LANCZOS
PHASES = (
    ('01-ignite', 'Ignition', 55, (0, 0), 102, 1.0),
    ('02-peak', 'Peak', 75, None, None, 1.0),
    ('03-disperse', 'Dispersal', 85, (1, 0), 220, 1.0),
    ('04-embers', 'Embers', 120, (0, 1), 190, 0.7),
)


def evidence(path):
    return SHARED['identify'](path, path.read_bytes())


def check_source():
    receipt = json.loads(RECEIPT.read_text(encoding='utf-8-sig'))
    record = evidence(MASTER)
    inputs = [evidence(path) for path in (PEAK, LANTERN)]
    if receipt['sha256'] != record['sha256']:
        raise ValueError('Source image differs from its generation receipt')
    if receipt['references'] != [item['file'] for item in inputs]:
        raise ValueError('Generation receipt does not bind the expected reference images')
    return {**record, 'receipt': evidence(RECEIPT), 'prompt': evidence(HERE / 'prompt-v1.txt'),
            'references': inputs}


def frame_from_cell(source, coordinate, diameter, opacity):
    column, row = coordinate
    cell_size = source.width // 2, source.height // 2
    x, y = column * cell_size[0], row * cell_size[1]
    region = (x, y, x + cell_size[0], y + cell_size[1])
    cell = source.crop(region)
    alpha = cell.getchannel('A').point(lambda opacity: opacity if opacity >= 12 else 0)
    bounds = alpha.getbbox()
    if not bounds or min(bounds[0], bounds[1], cell.width - bounds[2], cell.height - bounds[3]) < 16:
        raise ValueError(f'Painted pixels approach the source cell boundary: {coordinate}')
    cell.putalpha(alpha)
    patch = cell.crop(bounds)
    scale = diameter / max(patch.size)
    patch = patch.resize(tuple(round(side * scale) for side in patch.size), RESAMPLE)
    if opacity < 1:
        patch.putalpha(patch.getchannel('A').point(lambda value: round(value * opacity)))
    frame = Image.new('RGBA', (SIDE, SIDE))
    frame.paste(patch, ((SIDE - patch.width) // 2, (SIDE - patch.height) // 2))
    return frame, {'sourceRegionLTRB': region, 'nativeInkBoundsInRegionLTRB': bounds}


def build_preview(frames, check):
    output = BytesIO()
    durations = [phase[2] for phase in PHASES]
    frames[0].save(output, 'PNG', save_all=True, append_images=frames[1:],
                   duration=durations, loop=1, blend=0, disposal=0)
    payload = output.getvalue()
    with Image.open(BytesIO(payload)) as decoded:
        if decoded.n_frames != len(frames) or decoded.info.get('loop') != 1:
            raise ValueError('Preview must show all phases once')
        for index, (frame, duration) in enumerate(zip(frames, durations, strict=True)):
            decoded.seek(index)
            if decoded.info.get('duration') != duration or decoded.tobytes() != frame.tobytes():
                raise ValueError(f'Preview pixels or duration differ at phase {index + 1}')
    return {**SHARED['write'](HERE / 'burst-preview.apng', payload, check), 'durationMs': sum(durations)}


def diagnostic(frames):
    board = Image.new('RGBA', (612, 250), '#28453c')
    labels = ImageDraw.Draw(board)
    labels.rectangle((0, 138, 611, 249), fill='#f1e1bf')
    font = ImageFont.load_default(size=13)
    for size, y in ((96, 33), (64, 142), (32, 214)):
        labels.text((12, y + 6), f'{size} px', font=font,
                    fill='#fff1cf' if y < 138 else '#28453c')
        for index, (phase, frame) in enumerate(zip(PHASES, frames, strict=True)):
            center = 126 + 132 * index
            if size == 96:
                labels.text((center, 17), phase[1], font=font, fill='#fff1cf', anchor='mm')
            board.alpha_composite(frame.resize((size, size), RESAMPLE), (center - size // 2, y))
    return board.convert('RGB')


def build(check):
    source = check_source()
    atlas = Image.new('RGBA', (SIDE * len(PHASES), SIDE))
    frames, records = [], []
    with Image.open(MASTER) as sheet, Image.open(PEAK) as peak:
        if sheet.mode != 'RGBA' or sheet.getchannel('A').getextrema()[0] != 0:
            raise ValueError('Expected a true-alpha generation master')
        if peak.mode != 'RGBA' or peak.size != (SIDE, SIDE):
            raise ValueError('Existing peak must be a 256 px RGBA sprite')
        for index, (name, _, duration, slot, diameter, opacity) in enumerate(PHASES):
            if slot is None:
                frame, data = peak.copy(), {'sourceFrame': evidence(PEAK)}
            else:
                frame, data = frame_from_cell(sheet, slot, diameter, opacity)
            alpha = frame.getchannel('A')
            visible = alpha.point(lambda opacity: 255 if opacity >= 16 else 0).getbbox()
            if not visible or min(visible[0], visible[1], SIDE-visible[2], SIDE-visible[3]) < 8:
                raise ValueError(f'Frame is empty or reaches the canvas edge: {name}')
            sample = alpha.resize((32, 32), RESAMPLE)
            pixel_count = sum(sample.histogram()[32:])
            if pixel_count < 8:
                raise ValueError(f'Frame disappears at 32 px: {name}')
            frames.append(frame)
            offset = index * SIDE
            atlas.paste(frame, (offset, 0))
            record = SHARED['png'](HERE / f'{name}.png', frame, check)
            records.append({**record, **data, 'durationMs': duration, 'inkBoundsLTRB': visible,
                            'visiblePixelsAt32Px': pixel_count, 'atlasRectXYWH': (offset, 0, SIDE, SIDE)})
    coverage = [sum(frame.getchannel('A').histogram()[96:]) for frame in frames]
    if not (coverage[1] > coverage[2] > coverage[3] and coverage[1] > coverage[0]):
        raise ValueError('Cloudfire must have a readable peak and progressively disperse')
    atlas_path = HERE / 'burst-atlas.png'
    atlas_record = SHARED['png'](atlas_path, atlas, check)
    with Image.open(atlas_path) as decoded:
        for entry, frame in zip(records, frames, strict=True):
            x, y, width, height = entry['atlasRectXYWH']
            if decoded.crop((x, y, x + width, y + height)).tobytes() != frame.tobytes():
                raise ValueError('Atlas does not match the source frames')
    manifest = {'schemaVersion': 1, 'anchorTopLeftPx': (128, 128), 'anchorBottomLeftNormalized': (0.5, 0.5),
                'source': source, 'buildDependency': evidence(WRITER), 'frames': records,
                'atlas': atlas_record, 'preview': build_preview(frames, check),
                'scalePreview': SHARED['png'](HERE / 'scale-preview.png', diagnostic(frames), check),
                'userVisualAccepted': False}
    SHARED['write'](HERE / 'manifest.json', (json.dumps(manifest, indent=2) + '\n').encode(), check)
    print(f'Four RGBA phases, exact peak and atlas, 335 ms APNG, 32 px coverage: '
          f'{[row["visiblePixelsAt32Px"] for row in records]}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    build(parser.parse_args().check)
