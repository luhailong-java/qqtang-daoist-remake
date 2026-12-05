"""Export Sun Wukong's two result in-betweens and replay the source-pose seams."""

import argparse
from io import BytesIO
import json
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageFont, ImageSequence


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SHARED_SCRIPT = HERE.parent / 'classics-hurt-directions-v1' / 'prepare.py'
SHARED = runpy.run_path(str(SHARED_SCRIPT))
RESULTS = HERE.parent / 'classics-result-poses-v1' / 'sun-wukong'
SOURCE = HERE / 'master-v1.png'
SIZE, ANCHOR = SHARED['SIZE'], SHARED['ANCHOR']
PHASES = (
    ('victory', (0, 0, 887, 887), (453, 823), (336, 582), 0.234),
    ('defeat', (887, 0, 1774, 887), (437, 823), (328, 561), 0.237),
)
PREVIEW_MS = (190, 130, 320)
RESAMPLE = Image.Resampling.LANCZOS


def identity(file):
    return {'file': file.relative_to(ROOT).as_posix(), 'sha256': SHARED['sha'](file.read_bytes())}


def source_layer(inputs):
    sidecar = SOURCE.with_name(SOURCE.name + '.generation.json')
    record = json.loads(sidecar.read_bytes())
    refs = SHARED['validate_master'](SOURCE, record['sha256'])
    tool_input = json.loads((ROOT / record['submission']['file']).read_bytes())['input']
    if refs != inputs or tool_input['transparent_background'] is not True:
        raise ValueError('Expected the four shipped Sun Wukong result frames as transparent generation inputs')
    paths = [path.replace('\\', '/') for path in tool_input['referenced_image_paths']]
    if len(paths) != len(inputs):
        raise ValueError('Unexpected number of generation inputs')
    for path, entry in zip(paths, inputs, strict=True):
        if not path.endswith('/' + entry['file']):
            raise ValueError(f'Unexpected image input: {path}')
    return {**identity(SOURCE), 'generationRecord': identity(sidecar),
            'actualInputs': [{**entry, 'actualInputAbsolutePath': path}
                             for entry, path in zip(inputs, paths, strict=True)]}


def load_frame(file):
    with Image.open(file) as image:
        if image.mode != 'RGBA' or image.size != (SIZE, SIZE):
            raise ValueError(f'Expected a 256-pixel square RGBA frame: {file.name}')
        if image.getchannel('A').getextrema() != (0, 255):
            raise ValueError(f'Expected genuine alpha: {file.name}')
        return image.copy()


def support_x(alpha, lo, hi):
    # Each window measures the sole silhouette in the bottom nine rows.
    footprint = alpha.crop((lo, 215, hi, 224)).point(lambda pixel: 255 if pixel >= 64 else 0).getbbox()
    if footprint is None or footprint[3] < 8:
        raise ValueError('A boot is missing grounded sole pixels')
    return lo + (footprint[0] + footprint[2] - 1) / 2


def feet(frame):
    alpha = frame.getchannel('A')
    return [support_x(alpha, 82, 126), support_x(alpha, 132, 176)]


def in_between(master, phase, start, end):
    _, rect, align, (left_boot_x, right_boot_x), scale = phase
    cell = master.crop(rect)
    alpha = cell.getchannel('A')
    for x in (left_boot_x, right_boot_x):
        if alpha.crop((x - 12, align[1] - 20, x + 13, align[1] + 1)).getextrema()[1] < 192:
            raise ValueError(f'No source sole found near x={x}')
    frame, bounds, outline = SHARED['normalize'](cell, align, (left_boot_x, align[1]), scale)
    if any(frame.tobytes() == endpoint.tobytes() for endpoint in (start, end)):
        raise ValueError('Intermediate frame duplicates a shipped endpoint')
    centers = feet(frame)
    for endpoint in (feet(start), feet(end)):
        if any(abs(observed - expected) > 3 for observed, expected in zip(centers, endpoint, strict=True)):
            raise ValueError(f'Boots shifted from the shipped endpoints: {centers} vs. {endpoint}')
    if not 223 <= outline[3] <= 228 or not 50 <= outline[1] <= 59:
        raise ValueError(f'Result scale or ground alignment changed: {outline}')
    return frame, {'sourceCellLTRB': rect, 'sourceAlpha8BoundsLTRB': bounds, 'sourceAlignmentXY': align,
                   'sourceBootX': (left_boot_x, right_boot_x), 'sourceScale': scale,
                   'alpha16BoundsLTRB': outline, 'soleSupportX': centers}


def animated(frames):
    output = BytesIO()
    frames[0].save(output, format='PNG', save_all=True, append_images=frames[1:], duration=PREVIEW_MS,
                   loop=0, disposal=0, blend=0, optimize=True)
    content = output.getvalue()
    with Image.open(BytesIO(content)) as replay:
        if replay.n_frames != len(frames):
            raise ValueError('Preview must have all three distinct phases')
        for frame, model, duration in zip(ImageSequence.Iterator(replay), frames, PREVIEW_MS, strict=True):
            if frame.convert('RGBA').tobytes() != model.tobytes() or frame.info['duration'] != duration:
                raise ValueError('Preview changed a shipped pose, intermediate pose or review timing')
    return content


def static_preview(rows):
    board = Image.new('RGBA', (650, 406), '#24463c')
    draw = ImageDraw.Draw(board)
    font = ImageFont.load_default(size=14)
    headings = ('Existing start', 'New in-between', 'Existing finish')
    for index, label in enumerate(headings):
        draw.text((117+index*176, 9), label, fill='#f4e4be', font=font)
    for index, (name, frames) in enumerate(zip(('Victory', 'Defeat'), rows, strict=True)):
        y = 31 + 184*index
        draw.text((12, y+71), name, fill='#f4e4be', font=font)
        for col, frame in enumerate(frames):
            x = 109 + col*176
            line = y + 168*ANCHOR[1]//SIZE
            draw.line((x, line, x+160, line), fill='#5b796a')
            board.alpha_composite(frame.resize((168, 168), RESAMPLE), (x, y))
    return SHARED['png'](board.convert('RGB'))


def build(check):
    write = SHARED['write']
    old_files = [RESULTS / f'{phase[0]}-{index:02d}.png' for phase in PHASES for index in (1, 2)]
    seam_inputs = [identity(path) for path in old_files]
    source = source_layer(seam_inputs)
    atlas = Image.new('RGBA', (2*SIZE, SIZE))
    exports, rows, previews = [], [], []
    with Image.open(SOURCE) as master:
        if master.size != (1774, 887) or master.mode != 'RGBA' or master.getchannel('A').getextrema() != (0, 255):
            raise ValueError('Unexpected source sheet format')
        for index, phase in enumerate(PHASES):
            outcome = phase[0]
            start, end = [load_frame(x) for x in old_files[index*2:index*2+2]]
            frame, placement = in_between(master, phase, start, end)
            image = write(HERE / f'{outcome}-mid.png', SHARED['png'](frame), check)
            rect = (index*SIZE, 0, SIZE, SIZE)
            atlas.paste(frame, rect[:2])
            exports.append({**image, 'outcome': outcome, 'anchorTopLeftPx': ANCHOR,
                            'sheetRectTopLeftPx': rect, **placement})
            row = (start, frame, end)
            rows.append(row)
            preview = write(HERE / f'{outcome}-preview.apng', animated(row), check)
            previews.append({**preview, 'outcome': outcome,
                             'orderedFrames': (seam_inputs[index*2], image, seam_inputs[index*2+1])})
    atlas_data = SHARED['png'](atlas)
    with Image.open(BytesIO(atlas_data)) as imported:
        for entry, row in zip(exports, rows, strict=True):
            x, y, width, height = entry['sheetRectTopLeftPx']
            if imported.crop((x, y, x+width, y+height)).tobytes() != row[1].tobytes():
                raise ValueError('Atlas pixels differ from the independent PNG')
    manifest = {
        'schemaVersion': 1, 'identity': 'sun-wukong', 'style': 'original Daoist chibi',
        'view': 'front', 'canvasWH': (SIZE, SIZE), 'anchorTopLeftPx': ANCHOR,
        'anchorBottomLeftNormalized': (0.5, 0.125), 'source': source,
        'buildDependencies': [identity(SHARED_SCRIPT)], 'frames': exports,
        'atlas': {**write(HERE / 'result-transitions-atlas.png', atlas_data, check), 'size': (512, 256)},
        'preview': {'seamInputs': seam_inputs, 'frameTimesMs': PREVIEW_MS, 'clips': previews,
                    'contact': write(HERE / 'result-transition-contact.png', static_preview(rows), check)},
        'userVisualAccepted': False, 'runtimeVerified': False,
    }
    write(HERE / 'manifest.json', (json.dumps(manifest, ensure_ascii=False, indent=2) + '\n').encode(), check)
    print('2 distinct RGBA in-betweens, locked 256 px soles, exact 512x256 atlas, 2 exact three-frame APNGs')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    build(parser.parse_args().check)
