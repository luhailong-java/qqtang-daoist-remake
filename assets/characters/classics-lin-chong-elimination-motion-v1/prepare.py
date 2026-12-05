"""Export Lin Chong's four elimination transitions and replay the three-phase previews."""

import argparse
from io import BytesIO
import json
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageFont


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
NORMALIZER = HERE.parent / 'classics-hurt-directions-v1' / 'prepare.py'
ART = runpy.run_path(str(NORMALIZER))
SIZE, GROUND = ART['SIZE'], ART['ANCHOR']
DIRECTIONS = ART['DIRECTIONS']
STANDING = HERE.parent / 'classics-independent-battle-v1' / 'lin-chong'
FINAL = HERE.parent / 'classics-lin-chong-eliminated-v1'
PHASE_LABELS = ('Standing', 'Buckling', 'Kneeling')
FACING = ('E · Right', 'N · Back', 'W · Left', 'S · Front')
PANELS = ('en', 'ws')
TIMING_MS = (320, 180, 600)
MARKERS = {'ground': '#fff1d1', 'grip': '#fdb174', 'frontFoot': '#68e1cf', 'spearButt': '#e3aeef'}


def identity(path, data):
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': ART['sha'](data)}


def export(name, data, check):
    path = HERE / name
    if check:
        if path.read_bytes() != data:
            raise ValueError(f'Replay differs: {name}')
    else:
        path.write_bytes(data)
    return identity(path, data)


def endpoint(path, reference):
    data = path.read_bytes()
    if identity(path, data) != reference:
        raise ValueError(f'Preview input differs from generation input: {path.name}')
    with Image.open(BytesIO(data)) as old:
        if old.mode != 'RGBA' or old.size != (SIZE, SIZE) or old.getchannel('A').getextrema() != (0, 255):
            raise ValueError(f'Unexpected preview endpoint format: {path.name}')
        return old.copy()


def art_panel(rows, titles):
    side, pitch = 132, 150
    panel = Image.new('RGB', (690, 25 + 140 * len(rows)), '#243e3b')
    ink = ImageDraw.Draw(panel)
    font = ImageFont.load_default(size=14)
    for column, facing in enumerate(FACING):
        ink.text((90 + column * pitch + side // 2, 7), facing, anchor='mt', font=font, fill='#f5e8d0')
    for row, (sprites, label) in enumerate(zip(rows, titles, strict=True)):
        y = 27 + row * 140
        ink.text((12, y + 68), label, font=font, fill='#f5e8d0')
        for column, sprite in enumerate(sprites):
            x = 90 + column * pitch
            ground = y + round(GROUND[1] * side / SIZE)
            ink.line((x, ground, x + side, ground), fill='#7e9a8a')
            thumb = sprite.resize((side, side), Image.Resampling.LANCZOS)
            panel.paste(thumb, (x, y), thumb.getchannel('A'))
    return panel


def motion_preview(rows):
    plates = [art_panel([row], [label]) for row, label in zip(rows, PHASE_LABELS, strict=True)]
    stream = BytesIO()
    plates[0].save(stream, 'PNG', save_all=True, append_images=plates[1:], loop=0, duration=TIMING_MS)
    data = stream.getvalue()
    with Image.open(BytesIO(data)) as decoded:
        if decoded.n_frames != len(PHASE_LABELS) or decoded.info.get('loop') != 0:
            raise ValueError('The preview must contain three distinct looping frames')
        for index, (plate, duration) in enumerate(zip(plates, TIMING_MS, strict=True)):
            decoded.seek(index)
            if decoded.tobytes() != plate.tobytes() or decoded.info.get('duration') != duration:
                raise ValueError(f'Preview pixel or duration mismatch in frame {index}')
    return data


def attachment_panel(sprites, markers):
    padding, pitch = 12, 262
    panel = Image.new('RGB', (4 * pitch + 2 * padding, 306), '#243e3b')
    ink = ImageDraw.Draw(panel)
    font = ImageFont.load_default(size=15)
    for index, (name, color) in enumerate(MARKERS.items()):
        x = padding + index * pitch
        ink.ellipse((x, 7, x + 8, 15), fill=color)
        ink.text((x + 14, 4), {'ground': 'Ground pivot', 'grip': 'Spear grip', 'frontFoot': 'Supporting boot',
                               'spearButt': 'Spear ferrule'}[name], font=font, fill='#f5e8d0')
    for column, (sprite, points, facing) in enumerate(zip(sprites, markers, FACING, strict=True)):
        x, y = padding + column * pitch, 31
        ink.text((x + SIZE // 2, 25), facing, anchor='mt', font=font, fill='#f5e8d0')
        ink.line((x, y + GROUND[1], x + SIZE, y + GROUND[1]), fill='#7e9a8a')
        panel.paste(sprite, (x, y), sprite.getchannel('A'))
        for label, (m_x, m_y) in points.items():
            cx, cy = x + m_x, y + m_y
            ink.ellipse((cx - 4, cy - 4, cx + 4, cy + 4), fill='#172926', outline=MARKERS[label], width=2)
    return panel


def register(cell, setup):
    pivot, points, scale = setup['pivotXY'], setup['pointsXY'], setup['scale']
    if set(points) != set(MARKERS) - {'ground'}:
        raise ValueError('Required source landmarks are missing')
    sprite, source_bounds, bounds = ART['normalize'](cell, pivot, points['frontFoot'], scale)
    origin = tuple(g - round(p * scale) for g, p in zip(GROUND, pivot, strict=True))
    exported_points = {'ground': GROUND}
    alpha = sprite.getchannel('A')
    for label, (x, y) in points.items():
        if not (0 <= x < cell.width and 0 <= y < cell.height):
            raise ValueError(f'Source landmark is out of frame: {label}')
        ex, ey = origin[0] + round(x * scale), origin[1] + round(y * scale)
        if alpha.crop((ex - 2, ey - 3, ex + 3, ey + 3)).getextrema()[1] < 192:
            raise ValueError(f'Missing opaque art at the {label} landmark {(ex, ey)}')
        exported_points[label] = (ex, ey)
    if alpha.getextrema() != (0, 255) or not 221 <= bounds[3] <= 227:
        raise ValueError('Lost transparency or shared ground registration')
    return sprite, source_bounds, bounds, origin, exported_points


def crown_top(sprite):
    crown = sprite.getchannel('A').crop((114, 0, 143, 184)).point(lambda value: 255 if value >= 16 else 0).getbbox()
    if not crown:
        raise ValueError('Missing body in the central silhouette')
    return crown[1]


def load_masters(setup):
    masters, references, receipt = {}, [], []
    for name in PANELS:
        record = setup['masters'][name]
        path = HERE / f'master-{name}-v1.png'
        raw = path.read_bytes()
        attached = ART['validate_master'](path, record['sha256'])
        if len(attached) != 4:
            raise ValueError(f'Missing generation input or incorrect references for {name}')
        references.extend(attached)
        with Image.open(BytesIO(raw)) as source:
            if source.mode != 'RGBA' or source.size != tuple(record['sizePx']) or source.width % 2:
                raise ValueError(f'Expected the exact transparent 2x1 master for {name}')
            masters[name] = source.copy()
        receipt.append({**identity(path, raw), 'sizePx': record['sizePx'], 'directions': tuple(name.upper()),
                        'mode': 'RGBA', 'imageInputs': attached})
    return masters, references, receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    check = parser.parse_args().check
    registration = HERE / 'registration.json'
    setup = json.loads(registration.read_bytes())
    masters, references, receipt = load_masters(setup)
    atlas = Image.new('RGBA', (2 * SIZE, 2 * SIZE))
    frames, seams, stand, mid, final, marks = [], [], [], [], [], []
    for index, direction in enumerate(DIRECTIONS):
        start, end = references[2 * index:2 * index + 2]
        first = endpoint(STANDING / f'{direction}.png', start)
        last = endpoint(FINAL / f'eliminated-{direction}.png', end)
        seams.extend(({**start, 'direction': direction.upper(), 'phase': 'standing'},
                      {**end, 'direction': direction.upper(), 'phase': 'eliminated'}))
        col, row = index % 2, index // 2
        source = masters[PANELS[row]]
        w = source.width // 2
        rect = (col * w, 0, (col + 1) * w, source.height)
        source_setup = setup['directions'][direction]
        sprite, source_bounds, visible, translation, points = register(source.crop(rect), source_setup)
        crown_y = [crown_top(pose) for pose in (first, sprite, last)]
        if not crown_y[0] + 3 <= crown_y[1] <= crown_y[2] - 3:
            raise ValueError(f'Midpoint crown is not between the existing poses in {direction}: {crown_y}')
        x, y = col * SIZE, row * SIZE
        atlas.paste(sprite, (x, y))
        if atlas.crop((x, y, x + SIZE, y + SIZE)).tobytes() != sprite.tobytes():
            raise ValueError(f'Atlas changed the pixels of direction {direction}')
        data = export(f'elimination-mid-{direction}.png', ART['png'](sprite), check)
        frames.append({**data, 'direction': direction.upper(), 'sizePx': sprite.size, 'atlasRectXYWH': (x, y, SIZE, SIZE),
                       'masterFile': receipt[row]['file'], 'sourceCellLTRB': rect, 'sourceAlpha8BoxLTRB': source_bounds,
                       'visibleAlpha16BoxLTRB': visible, 'resizeScale': source_setup['scale'], 'translationFromScaledCellXY': translation,
                       'sourcePivotCellRelativePx': source_setup['pivotXY'], 'sourceLandmarksCellRelativePx': source_setup['pointsXY'],
                       'landmarksTopLeftPx': points,
                       'landmarkOffsetsFromGroundPxXY': {label: (x - GROUND[0], y - GROUND[1])
                                                         for label, (x, y) in points.items() if label != 'ground'},
                       'centralCrownTopYStandingMidFinal': crown_y})
        stand.append(first)
        mid.append(sprite)
        final.append(last)
        marks.append(points)
    if len({frame['sha256'] for frame in frames}) != len(DIRECTIONS):
        raise ValueError('At least two directions duplicate the same art')
    sheet = export('elimination-mid-atlas.png', ART['png'](atlas), check)
    phases = (stand, mid, final)
    preview = export('direction-comparison.png', ART['png'](art_panel(phases, PHASE_LABELS)), check)
    markings = export('attachment-check.png', ART['png'](attachment_panel(mid, marks)), check)
    motion = export('elimination-motion-preview.apng', motion_preview(phases), check)
    proof = {
        'schemaVersion': 1, 'identity': 'lin-chong', 'combatState': 'elimination-transition', 'framesAddedPerDirection': 1,
        'anchorTopLeftPx': GROUND, 'anchorBottomLeftNormalized': (0.5, 0.125),
        'masters': receipt,
        'registration': identity(registration, registration.read_bytes()), 'imageInputs': references,
        'buildDependencies': [identity(NORMALIZER, NORMALIZER.read_bytes())], 'frames': frames,
        'atlas': {**sheet, 'width': atlas.width, 'height': atlas.height, 'mode': 'RGBA'},
        'preview': {**preview, 'markers': markings, 'apng': motion, 'seamInputs': seams, 'frameMs': TIMING_MS},
        'productionTimingAssigned': False, 'userVisualAccepted': False,
    }
    export('manifest.json', (json.dumps(proof, indent=2) + '\n').encode('utf-8'), check)
    print(f'Four Lin Chong transitions, exact atlas slices, 8 proven endpoints, RGBA landpoints, 3 APNG phases. '
          f'Crown progress {[frame["centralCrownTopYStandingMidFinal"] for frame in frames]}')


if __name__ == '__main__':
    main()
