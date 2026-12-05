"""Export Zhuge Liang's westbound run airborne poses and replay his four-phase stride."""

import argparse
from io import BytesIO
import json
from pathlib import Path
import runpy

from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageSequence


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
EXPORTER = HERE.parent / 'classics-lin-chong-e-w-air-phases-v1' / 'prepare.py'
ART = runpy.run_path(str(EXPORTER))
CONTACTS = HERE.parent / 'classics-zhuge-liang-run-v1'
GUIDE = EXPORTER.parent
SIZE, GROUND = ART['SIZE'], ART['GROUND']
TIMING = (90, 70, 90, 70)
PHASES = ('w-air-a', 'w-air-b')
LABELS = ('Contact 01', 'Air A', 'Contact 02', 'Air B')
VIEWS = (124, 64, 40, 24)


def evidence(path):
    return ART['describe'](path, path.read_bytes())


def alpha_box(sprite):
    alpha = sprite.getchannel('A')
    if sprite.mode != 'RGBA' or alpha.getextrema() != (0, 255):
        raise ValueError('Expected opaque paint and transparent pixels')
    return alpha.point(lambda value: 255 if value >= 16 else 0).getbbox()


def frame_points(source, mark):
    rect = mark['cellLTRB']
    scale, hip, low = mark['scale'], mark['hipAxisX'], mark['lowestSole']
    attachment = mark['landmarksCellXY']
    if attachment[mark['lowestSoleId']] != low:
        raise ValueError('The lowest boot sample disagrees with its named landmark')
    alpha = source.crop(rect).getchannel('A')
    for name, point in attachment.items():
        if point is not None and alpha.getpixel(tuple(point)) < 170:
            raise ValueError(f'Visible {name} landmark misses its painted feature: {point}')
    frame, lower_sole, bounds = ART['pose'](
        source, rect, {'hipAxisX': hip, 'boot': low, 'bootTargetY': mark['lowestSoleTargetY']}, scale)
    gap = GROUND[1] - bounds[3]
    if not 5 <= gap <= 14:
        raise ValueError(f'Frame should show airborne foot clearance, has {gap}px')
    offset = GROUND[0] - round(hip * scale), lower_sole[1] - round(low[1] * scale)
    points = {name: (tuple(axis + round(v * scale) for axis, v in zip(offset, point, strict=True))
                     if point is not None else None) for name, point in attachment.items()}
    rendered = frame.getchannel('A')
    for name, point in points.items():
        if point is not None and rendered.getpixel(point) < 160:
            raise ValueError(f'Normalized {name} misses its visible paint: {point}')
    if points['fanGrip'] is not None and points['fanGrip'][0] >= GROUND[0]:
        raise ValueError('The fan grip has switched to the trailing side')
    if points['nearSole'] is not None and points['farSole'] is not None:
        leading = mark['visuallyLeadingLeg'] + 'Sole'
        other = 'farSole' if leading == 'nearSole' else 'nearSole'
        if points[leading][0] >= points[other][0] - 4:
            raise ValueError('The leading toe is indistinct from the trailing toe')
    return frame, {
        'sourceRectLTRB': rect, 'sourceScale': scale, 'sourceHipAxisX': hip,
        'sourceLandmarksCellXY': attachment, 'landmarksFrameTopLeftXY': points,
        'landmarkOffsetsFromGroundXY': {name: (tuple(v - base for v, base in zip(point, GROUND, strict=True))
                                               if point is not None else None) for name, point in points.items()},
        'visibleBoundsLTRB': bounds, 'lowestSoleTopLeftXY': lower_sole,
        'visibleBottomGapPx': gap, 'soleSampleGapPx': GROUND[1] - lower_sole[1],
    }


def four_phase_apng(frames):
    stream = BytesIO()
    frames[0].save(stream, 'PNG', save_all=True, append_images=frames[1:], duration=TIMING,
                   loop=0, disposal=0, blend=0, optimize=True)
    payload = stream.getvalue()
    with Image.open(BytesIO(payload)) as decoded:
        if decoded.info['loop'] != 0 or decoded.n_frames != len(LABELS):
            raise ValueError('Expected a true four-phase running loop')
        for wanted, got, delay in zip(frames, ImageSequence.Iterator(decoded), TIMING, strict=True):
            if wanted.tobytes() != got.tobytes() or got.info['duration'] != delay:
                raise ValueError('APNG changed the image or phase time')
    return payload


def comparison(frames):
    panel = Image.new('RGBA', (560, 323), '#25473b')
    draw = ImageDraw.Draw(panel)
    font = ImageFont.load_default(size=13)
    for column, label in enumerate(LABELS):
        draw.text((104 + 126 * column, 12), label, fill='#ffefcb', font=font, anchor='mt')
    for y, size in zip((32, 167, 245, 295), VIEWS, strict=True):
        draw.text((7, y + size // 2), str(size), fill='#ffefcb', font=font, anchor='lm')
        for column, sprite in enumerate(frames):
            x = 104 + 126 * column - size // 2
            ground = y + round(size * GROUND[1] / SIZE)
            draw.line((x, ground, x + size - 1, ground), fill='#7a9185')
            panel.alpha_composite(sprite.resize((size, size), Image.Resampling.LANCZOS), (x, y))
    return panel.convert('RGB')


def reduced_differences(frames):
    qa = {}
    for size in VIEWS[1:]:
        thumbs = [frame.resize((size, size), Image.Resampling.LANCZOS).getchannel('A') for frame in frames]
        counts = [sum(ImageChops.difference(a, thumbs[(i + 1) % len(thumbs)]).histogram()[32:])
                  for i, a in enumerate(thumbs)]
        if min(counts) < 4:
            raise ValueError(f'The four-phase stride merges at {size}px: {counts}')
        qa[str(size)] = counts
    return qa


def build(check):
    audit_path = HERE / 'registration.json'
    audit = json.loads(audit_path.read_bytes())
    endpoints = [CONTACTS / 'run-w-01.png', CONTACTS / 'run-w-02.png']
    guides = [GUIDE / 'w-air-a.png', GUIDE / 'w-air-b.png']
    project_inputs = [evidence(path) for path in [*endpoints, *guides]]
    receipts, masters = {}, {}
    for name, dimensions in audit['masterSizes'].items():
        path = HERE / name
        source, actual = ART['provenance'](path)
        observed = [{key: item[key] for key in ('file', 'sha256')} for item in actual]
        expected = project_inputs if name == 'master-v1.png' else [*project_inputs, evidence(HERE / 'master-v1.png')]
        if observed != expected:
            raise ValueError(f'Missing direct westward ground or airborne provenance: {name}')
        receipts[name] = {**source, 'sizePx': dimensions, 'imageInputs': actual}
        with Image.open(path) as master:
            if master.size != tuple(dimensions):
                raise ValueError(f'Wrong native master size: {name}')
            alpha_box(master)
            masters[name] = master.copy()
    previous = []
    for path in endpoints:
        with Image.open(path) as contact:
            if contact.size != (SIZE, SIZE) or not 222 <= alpha_box(contact)[3] <= 226:
                raise ValueError(f'Expected grounded RGBA contact frame: {path.name}')
            previous.append(contact.copy())
    atlas = Image.new('RGBA', (2 * SIZE, SIZE))
    frames, new = [], []
    for index, name in enumerate(PHASES):
        mark = audit['poses'][name]
        if mark['visuallyLeadingLeg'] != ('near', 'far')[index]:
            raise ValueError('The visually leading leg must switch between the two air phases')
        frame, landmarks = frame_points(masters[mark['master']], mark)
        atlas.paste(frame, (index * SIZE, 0))
        frames.append({**ART['png'](HERE / f'{name}.png', frame, check), **landmarks,
                       'phase': name[-1].upper(), 'visuallyLeadingLeg': mark['visuallyLeadingLeg'],
                       'poseReadback': mark['poseReadback'], 'contact': False,
                       'sizePx': frame.size, 'mode': frame.mode, 'sourceFile': receipts[mark['master']]['file'],
                       'atlasRectXYWH': (index * SIZE, 0, SIZE, SIZE)})
        new.append(frame)
    atlas_file = HERE / 'run-air-atlas.png'
    atlas_record = ART['png'](atlas_file, atlas, check)
    if frames[0]['sha256'] == frames[1]['sha256']:
        raise ValueError('The two airborne sprites contain identical pixels')
    with Image.open(atlas_file) as decoded:
        for index, frame in enumerate(new):
            if decoded.crop((index * SIZE, 0, (index + 1) * SIZE, SIZE)).tobytes() != frame.tobytes():
                raise ValueError('Atlas re-cut changed the independent frame')
    sequence = previous[0], new[0], previous[1], new[1]
    record = {
        'schemaVersion': 1, 'identity': 'zhuge-liang', 'direction': 'W', 'source': list(receipts.values()),
        'registration': evidence(audit_path), 'groundAnchorTopLeftPx': GROUND, 'anchorBottomLeftNormalized': (0.5, 0.125),
        'frames': frames, 'atlas': {**atlas_record, 'sizePx': atlas.size}, 'buildDependencies': [evidence(EXPORTER)],
        'preview': {'seamInputs': project_inputs[:2], 'frameTimesMs': TIMING,
                    'order': [project_inputs[0]['file'], frames[0]['file'], project_inputs[1]['file'], frames[1]['file']],
                    'animation': ART['write'](HERE / 'w-run-loop.apng', four_phase_apng(sequence), check),
                    'contact': ART['png'](HERE / 'run-cycle-preview.png', comparison(sequence), check),
                    'smallAlphaDelta32PxCounts': reduced_differences(sequence)},
        'userVisualAccepted': False, 'liveTimingAssigned': False,
    }
    ART['write'](HERE / 'manifest.json', (json.dumps(record, indent=2) + '\n').encode(), check)
    print(f'Zhuge Liang W: two airborne phases and exact atlas cuts; visible gaps '
          f'{[entry["visibleBottomGapPx"] for entry in frames]} px; four APNG phases.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    build(parser.parse_args().check)
