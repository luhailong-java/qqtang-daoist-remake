"""Export and verify the four-phase Spring Festival sky-bubble effect overlay."""

import argparse
from io import BytesIO
import json
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageFont, ImageSequence


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SHARED_PATH = HERE.parent / 'spring-bubble-break-v1' / 'prepare.py'
SHARED = runpy.run_path(str(SHARED_PATH))
SOURCE = HERE / 'master-v1.png'
BUBBLE = 'assets/effects/bubbles/bomb-1/00.png'
ACTUAL_REFS = {
    BUBBLE: '沿用青玉泡体、暖金边和祥云高光的色泽，检查真实糖泡叠放',
    'assets/effects/spring-festival-player-events-v1/respawn.png': '借鉴现有春节青金云脚和金边转折',
    'assets/effects/spring-bubble-break-v1/04-fade.png': '借鉴薄玉半透明尾迹的退场质感',
}
SIDE = 256
PIVOT = (128, 128)
CONTACT = (128, 196)
RESAMPLE = Image.Resampling.LANCZOS
SCALE = 0.47
ALPHA_FLOOR = 8
PHASES = (
    ('01-cue', 'Landing cue', 80, (316, 424), CONTACT, 0.80),
    ('02-descend', 'Descent', 85, (304, 428), CONTACT, 0.90),
    ('03-contact', 'Ground contact', 90, (316, 409), CONTACT, 1.00),
    ('04-ripple', 'Dissipating ripple', 130, (296, 403), CONTACT, 0.50),
)


def fingerprint(path):
    return SHARED['identify'](path, path.read_bytes())


def generation():
    proof = SOURCE.with_name(SOURCE.name + '.generation.json')
    record = json.loads(proof.read_bytes())
    source = fingerprint(SOURCE)
    if source['sha256'] != record['sha256'] or record['route'] != 'builtin':
        raise ValueError('Original source does not match the tool return')
    for row in (record['prompt'], record['submission'], record['returnedMetadata'], *record['references']):
        if fingerprint(ROOT / row['file'])['sha256'] != row['sha256']:
            raise ValueError(f'Changed source evidence: {row["file"]}')
    submitted = json.loads((ROOT / record['submission']['file']).read_bytes())['input']
    if submitted['transparent_background'] is not True:
        raise ValueError('Image input must request a transparent overlay')
    actual = []
    for path, entry, (file, purpose) in zip(
            submitted['referenced_image_paths'], record['references'], ACTUAL_REFS.items(), strict=True):
        if entry['file'] != file or not path.replace('\\', '/').endswith('/' + file):
            raise ValueError(f'Incorrect submitted input: {path}')
        actual.append({**entry, 'purpose': purpose, 'actualInputAbsolutePath': path})
    return {**source, 'generationRecord': fingerprint(proof), 'actualInputs': actual}


def register(image, rect, align, target, opacity):
    cell = image.crop(rect)
    alpha = cell.getchannel('A')
    bounds = alpha.point(lambda n: 255 if n >= ALPHA_FLOOR else 0).getbbox()
    if not bounds or min(bounds[0], bounds[1], cell.width-bounds[2], cell.height-bounds[3]) < 18:
        raise ValueError('The source effect is missing or touches the cell edge')
    cell.putalpha(alpha.point(lambda n: round(n * opacity) if n >= ALPHA_FLOOR else 0))
    scaled = cell.resize(tuple(round(side*SCALE) for side in cell.size), RESAMPLE)
    offset = tuple(dest - round(src * SCALE) for src, dest in zip(align, target, strict=True))
    out = Image.new('RGBA', (SIDE, SIDE))
    out.paste(scaled, offset)
    alpha = out.getchannel('A')
    box = alpha.point(lambda n: 255 if n >= ALPHA_FLOOR else 0).getbbox()
    if not box or min(box[0], box[1], SIDE-box[2], SIDE-box[3]) < 9 or alpha.getextrema()[0] != 0:
        raise ValueError('Output effect lost transparency or exceeded its visible crop')
    if alpha.histogram()[ALPHA_FLOOR:] != scaled.getchannel('A').histogram()[ALPHA_FLOOR:]:
        raise ValueError('Effect normalization clipped visible pixels')
    if alpha.crop((110, 107, 146, 150)).getextrema() != (0, 0):
        raise ValueError('Effect is covering the core of the underlying jade bubble')
    thumbnail = out.resize((48, 48), RESAMPLE).getchannel('A')
    small_pixels = sum(thumbnail.histogram()[32:])
    if small_pixels < 30:
        raise ValueError('Effect loses its shape when previewed over a 32px tile')
    x, y = rect[:2]
    return out, {'sourceCellLTRB': rect, 'sourceAnchorXY': (x+align[0], y+align[1]),
                 'sourceAlphaBoundsLTRB': (x+bounds[0], y+bounds[1], x+bounds[2], y+bounds[3]),
                 'paintedContactXY': target, 'visibleLTRB': box, 'peakAlpha': alpha.getextrema()[1],
                 'visiblePixelsIn48pxPreview': small_pixels, 'opacityScale': opacity}


def contact(frames, bubble):
    board = Image.new('RGBA', (624, 310), '#23473c')
    draw = ImageDraw.Draw(board)
    draw.rectangle((0, 137, 623, 309), fill='#f5e7c6')
    text = ImageFont.load_default(size=13)
    draw.text((10, 58), 'Effect only', fill='#f4e5c5', font=text)
    draw.text((10, 179), '64px tile', fill='#28463a', font=text)
    draw.text((10, 264), '32px tile', fill='#28463a', font=text)
    for index, ((_, label, _, _, _, _), frame) in enumerate(zip(PHASES, frames, strict=True)):
        x = 154 + index*130
        draw.text((x, 12), label, fill='#f4e5c5', font=text, anchor='mt')
        board.alpha_composite(frame.resize((104, 104), RESAMPLE), (x-52, 28))
        for tile, y in ((64, 187), (32, 266)):
            side = round(tile*1.5)
            base = round(tile*74/64)
            half = tile//2
            draw.rectangle((x-half, y-half, x+half-1, y+half-1), outline='#c4b48b')
            board.alpha_composite(bubble.resize((base, base), RESAMPLE), (x-base//2, y-base//2))
            board.alpha_composite(frame.resize((side, side), RESAMPLE), (x-side//2, y-side//2))
    return board.convert('RGB')


def animation(frames, check):
    stream = BytesIO()
    delays = [row[2] for row in PHASES]
    frames[0].save(stream, 'PNG', save_all=True, append_images=frames[1:], loop=1, duration=delays,
                   disposal=0, blend=0, optimize=True)
    payload = stream.getvalue()
    with Image.open(BytesIO(payload)) as decoded:
        if decoded.n_frames != len(frames) or decoded.info['loop'] != 1:
            raise ValueError('Expected a single playback of all phases')
        for step, (actual, expected, duration) in enumerate(
                zip(ImageSequence.Iterator(decoded), frames, delays, strict=True), start=1):
            if actual.convert('RGBA').tobytes() != expected.tobytes() or actual.info['duration'] != duration:
                raise ValueError(f'APNG pixels or timing differ in step {step}')
    return {**SHARED['write'](HERE / 'landing-preview.apng', payload, check), 'playCount': 1,
            'frameDurationMs': delays, 'totalDurationMs': sum(delays)}


def build(check):
    source = generation()
    atlas = Image.new('RGBA', (SIDE*len(PHASES), SIDE))
    frames, entries = [], []
    with Image.open(SOURCE) as image:
        if image.size != (1254, 1254) or image.mode != 'RGBA' or image.getchannel('A').getextrema() != (0, 255):
            raise ValueError('Unexpected input format or missing native source alpha')
        cell = image.width//2
        for index, (slug, label, duration, align, target, opacity) in enumerate(PHASES):
            x, y = (index % 2)*cell, (index // 2)*cell
            frame, metadata = register(image, (x, y, x+cell, y+cell), align, target, opacity)
            rect = (index*SIDE, 0, SIDE, SIDE)
            atlas.paste(frame, rect[:2])
            frames.append(frame)
            entry = SHARED['png'](HERE / f'{slug}.png', frame, check)
            entries.append({**entry, 'phase': label, 'previewDurationMs': duration, 'atlasRectXYWH': rect,
                            **metadata})
    if len({entry['sha256'] for entry in entries}) != len(entries) or entries[-1]['peakAlpha'] >= 160:
        raise ValueError('Frames must be distinct and the terminal ripple must fade')
    atlas_path = HERE / 'landing-atlas.png'
    atlas_entry = SHARED['png'](atlas_path, atlas, check)
    with Image.open(atlas_path) as decoded:
        for frame, entry in zip(frames, entries, strict=True):
            x, y, w, h = entry['atlasRectXYWH']
            if decoded.crop((x, y, x+w, y+h)).tobytes() != frame.tobytes():
                raise ValueError('A complete atlas slice differs from the exported frame')
    with Image.open(ROOT / BUBBLE) as bubble:
        review = SHARED['png'](HERE / 'scale-preview.png', contact(frames, bubble.convert('RGBA')), check)
    manifest = {
        'schemaVersion': 1, 'effect': 'spring-sky-bubble-landing', 'style': 'original Daoist chibi Spring Festival',
        'event': 'sky-bubble', 'eventCoordinates': ('x', 'y'), 'anchorMeaning': 'event tile center',
        'anchorOrigin': 'top-left, positive y down', 'tileCenterXY': PIVOT, 'pivotNormalized': (0.5, 0.5),
        'paintedGroundContactXY': CONTACT, 'canvasWH': (SIDE, SIDE), 'sourceScale': SCALE,
        'source': source, 'buildDependencies': [fingerprint(SHARED_PATH)], 'frames': entries, 'atlas': atlas_entry,
        'preview': {'contact': review, 'animation': animation(frames, check), 'tileSizesPx': (64, 32),
                    'seamInputs': [fingerprint(ROOT / BUBBLE)]},
        'userVisualAccepted': False, 'runtimeVerified': False,
    }
    SHARED['write'](HERE / 'manifest.json', (json.dumps(manifest, ensure_ascii=False, indent=2) + '\n').encode(), check)
    print(f'4 RGBA overlays, exact 1024x256 atlas and 385 ms APNG; 32px tile visibility { [entry["visiblePixelsIn48pxPreview"] for entry in entries] }')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    build(parser.parse_args().check)
