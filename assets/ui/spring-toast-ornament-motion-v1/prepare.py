"""Export Spring notice plate ornaments while preserving the live label area."""

import argparse
from io import BytesIO
import json
from pathlib import Path
import runpy

from PIL import Image, ImageChops, ImageDraw, ImageFont


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
WRITER = ROOT / 'assets/effects/spring-bubble-break-v1/prepare.py'
SHARED = runpy.run_path(str(WRITER))
PLATE = HERE.parent / 'spring-festival-settings-v1/toast/plate.png'
TIMER = HERE.parent / 'spring-festival-v3/scoreboard/timer.png'
MASTER = HERE / 'master-v1.png'
RECEIPT = HERE / 'master-v1.png.generation.json'
WIDTH, HEIGHT = 768, 122
LEFT_CAP, TOP_CAP = 67, 26
TEXT_REGION = (LEFT_CAP, TOP_CAP, WIDTH - LEFT_CAP, HEIGHT - TOP_CAP)
DURATIONS = (140, 2880, 180)
RESAMPLE = Image.Resampling.LANCZOS


def evidence(path):
    return SHARED['identify'](path, path.read_bytes())


def source_record():
    receipt = json.loads(RECEIPT.read_text(encoding='utf-8-sig'))
    master = evidence(MASTER)
    refs = [evidence(path) for path in (PLATE, TIMER)]
    if receipt['sha256'] != master['sha256'] or receipt['references'] != [item['file'] for item in refs]:
        raise ValueError('Master or reference inputs differ from the generation receipt')
    return {**master, 'references': refs, 'receipt': evidence(RECEIPT),
            'prompt': evidence(HERE / 'prompt-v1.txt')}


def decorate(plate, sheet, row, span, opacity):
    output = plate.copy()
    width, height = sheet.width // 2, sheet.height // 2
    placements = []
    for column, center in enumerate((38, WIDTH - 38)):
        x, y = column * width, row * height
        region = (x, y, x + width, y + height)
        cell = sheet.crop(region)
        alpha = cell.getchannel('A').point(lambda value: round(value * opacity) if value >= 12 else 0)
        bbox = alpha.getbbox()
        if not bbox or min(bbox[0], bbox[1], width-bbox[2], height-bbox[3]) < 20:
            raise ValueError(f'Missing or clipped floral accent in {region}')
        cell.putalpha(alpha)
        patch = cell.crop(bbox)
        scale = span / max(patch.size)
        patch = patch.resize(tuple(round(side * scale) for side in patch.size), RESAMPLE)
        origin = (center - patch.width // 2, (HEIGHT - patch.height) // 2)
        output.alpha_composite(patch, origin)
        placements.append({'sourceRegionLTRB': region, 'sourceBoundsInRegionLTRB': bbox,
                           'displayOriginXY': origin, 'displaySize': patch.size})
    return output, placements


def sliced(image, width, height):
    source_x = (0, LEFT_CAP, WIDTH - LEFT_CAP, WIDTH)
    source_y = (0, TOP_CAP, HEIGHT - TOP_CAP, HEIGHT)
    target_x = (0, 21, width - 21, width)
    target_y = (0, 9, height - 9, height)
    output = Image.new('RGBA', (width, height))
    for row in range(3):
        for col in range(3):
            patch = image.crop((source_x[col], source_y[row], source_x[col+1], source_y[row+1]))
            size = (target_x[col+1] - target_x[col], target_y[row+1] - target_y[row])
            output.paste(patch.resize(size, RESAMPLE), (target_x[col], target_y[row]))
    return output


def diagnostic(frames):
    panel = Image.new('RGBA', (678, 244), '#f2e3c4')
    draw = ImageDraw.Draw(panel)
    font = ImageFont.load_default(size=12)
    draw.text((10, 12), 'Phase', font=font, fill='#25473c')
    draw.text((72, 12), '320 px', font=font, fill='#25473c')
    draw.text((415, 12), '160 px', font=font, fill='#25473c')
    for index, (name, frame) in enumerate(zip(('Enter', 'Hold', 'Exit'), frames, strict=True)):
        y = 42 + 65 * index
        draw.text((10, y+15), name, font=font, fill='#25473c')
        for x, width in ((72, 320), (415, 160)):
            panel.alpha_composite(sliced(frame, width, 42), (x, y))
            draw.text((x+width//2, y+21), 'Message area', font=font, fill='#fff2cf', anchor='mm')
    return panel.convert('RGB')


def build(check):
    source = source_record()
    with Image.open(PLATE) as plate, Image.open(MASTER) as sheet:
        if plate.mode != 'RGBA' or plate.size != (WIDTH, HEIGHT) or sheet.mode != 'RGBA':
            raise ValueError('Unexpected plate or master sprite configuration')
        enter, enter_sources = decorate(plate, sheet, 0, 46, 1.0)
        leave, leave_sources = decorate(plate, sheet, 1, 39, 0.73)
        frames = [enter, plate.copy(), leave]
    atlas = Image.new('RGBA', (WIDTH, HEIGHT * 3))
    records, difference = [], []
    middle = frames[1].crop(TEXT_REGION).tobytes()
    reference = sliced(frames[1], 160, 42)
    for index, (name, frame, duration, placements) in enumerate(zip(
            ('enter', 'hold', 'exit'), frames, DURATIONS, (enter_sources, [], leave_sources), strict=True)):
        if frame.crop(TEXT_REGION).tobytes() != middle:
            raise ValueError('Painted ornaments alter the dynamic text area')
        sample = sliced(frame, 160, 42)
        red, green, blue, alpha = ImageChops.difference(sample, reference).split()
        changes = ImageChops.lighter(ImageChops.lighter(red, green), ImageChops.lighter(blue, alpha))
        changed = sample.width * sample.height - changes.histogram()[0]
        difference.append(changed)
        atlas.paste(frame, (0, index * HEIGHT))
        records.append({**SHARED['png'](HERE/f'{name}.png', frame, check), 'durationMs': duration,
                        'atlasRectXYWH': (0, index * HEIGHT, WIDTH, HEIGHT),
                        'sourcePlacements': placements, 'changedPixelsAt160Px': changed})
    if difference[0] < 20 or difference[2] < 20 or difference[0] <= difference[2]:
        raise ValueError(f'Entry and exit must remain distinct at small UI sizes: {difference}')
    atlas_path = HERE / 'notice-atlas.png'
    atlas_record = SHARED['png'](atlas_path, atlas, check)
    with Image.open(atlas_path) as saved:
        for index, frame in enumerate(frames):
            if saved.crop((0, index*HEIGHT, WIDTH, (index+1)*HEIGHT)).tobytes() != frame.tobytes():
                raise ValueError('Toast atlas recut changed sprite bytes')
    stream = BytesIO()
    frames[0].save(stream, 'PNG', save_all=True, append_images=frames[1:], duration=DURATIONS,
                   loop=1, disposal=0, blend=0)
    preview = stream.getvalue()
    with Image.open(BytesIO(preview)) as saved:
        if saved.n_frames != 3 or saved.info.get('loop') != 1:
            raise ValueError('Toast preview must play each frame once')
        for index, (frame, time) in enumerate(zip(frames, DURATIONS, strict=True)):
            saved.seek(index)
            if saved.info.get('duration') != time or saved.tobytes() != frame.tobytes():
                raise ValueError('Toast preview timing or pixels changed')
    manifest = {'schemaVersion': 1, 'source': source, 'frames': records, 'atlas': atlas_record,
                'buildDependencies': [evidence(WRITER)], 'sourceBorderSliceTRBL': (26, 67, 26, 67),
                'protectedLabelRegionLTRB': TEXT_REGION, 'reducedMotionSource': evidence(PLATE),
                'preview': SHARED['write'](HERE/'notice-preview.apng', preview, check),
                'scalePreview': SHARED['png'](HERE/'scale-preview.png', diagnostic(frames), check),
                'durationMs': sum(DURATIONS), 'userVisualAccepted': False}
    SHARED['write'](HERE/'manifest.json', (json.dumps(manifest, indent=2) + '\n').encode(), check)
    print(f'3 exact nine-slice plates, protected labels, 3200 ms preview, 160 px accent pixels: {difference}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    build(parser.parse_args().check)
