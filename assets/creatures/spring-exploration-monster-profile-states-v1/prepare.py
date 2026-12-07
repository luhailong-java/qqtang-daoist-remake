"""Pack distinct left and right original poses and compare all four artwork views."""

import argparse
from io import BytesIO
from itertools import groupby
import json
from pathlib import Path
import runpy

from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageOps


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REAR = runpy.run_path(str(HERE.parent / 'spring-exploration-monster-rear-states-v1/prepare.py'))
IO = REAR['SHARED']
SIDE, GROUND, STATES = REAR['SIDE'], REAR['GROUND'], REAR['STATES']
ALPHA_FLOOR, RESAMPLE = REAR['ALPHA_FLOOR'], REAR['RESAMPLE']
VIEWS = ('left-profile', 'right-profile')

# Each entry stores column cuts and hand-reviewed actor origin and contact marks.
# The y coordinates are local to the source row. Contact x is separate from the root x.
REGISTRATION = {
    'jar': (
        (1.09, (0, 322, 622, 920, 1206, 1554, 1863, 2172), (
            (157, 313, 171), (471, 316, 436), (771, 316, 726), (1060, 313, 1007),
            (1389, 313, 1358), (1694, 313, 1689), (2019, 322, 2000),
        )),
        (1.09, (0, 304, 605, 901, 1215, 1560, 1837, 2172), (
            (174, 314, 161), (455, 317, 487), (753, 316, 795), (1064, 313, 1013),
            (1380, 314, 1323), (1695, 312, 1703), (2009, 320, 2025),
        )),
    ),
    'rhino': (
        (1.09, (0, 319, 621, 919, 1222, 1578, 1835, 2172), (
            (182, 320, 204), (477, 318, 471), (773, 319, 766), (1083, 320, 1022),
            (1399, 318, 1375), (1692, 319, 1700), (1995, 319, 2008),
        )),
        (1.09, (0, 322, 631, 917, 1221, 1580, 1843, 2172), (
            (166, 309, 194), (472, 307, 436), (777, 307, 794), (1066, 308, 997),
            (1394, 308, 1280), (1702, 307, 1719), (2020, 308, 1994),
        )),
    ),
}


def load_inputs(name):
    master = HERE / f'{name}-master.png'
    prompt = HERE / f'{name}-prompt.txt'
    receipt = master.with_suffix('.png.generation.json')
    generation = json.loads(receipt.read_bytes())
    evidence = REAR['evidence']
    if generation['output'] != evidence(master) or generation['prompt'] != evidence(prompt):
        raise ValueError(f'{name} source pixels or prompt do not match their generation receipt')
    companion_views = {}
    for view, reference in zip(('front-three-quarter', 'rear-three-quarter'), generation['references'], strict=True):
        path = ROOT / reference['file']
        if evidence(path)['sha256'] != reference['sha256']:
            raise ValueError(f'{name} accepted reference changed: {reference["file"]}')
        with Image.open(path) as atlas:
            if atlas.size != (4 * SIDE, 2 * SIDE) or atlas.mode != 'RGBA':
                raise ValueError(f'{name} reference is not a registered front or rear atlas')
            companion_views[view] = tuple(atlas.crop(REAR['rect_for'](atlas, index)) for index in range(len(STATES)))
    with Image.open(master) as sheet:
        if sheet.size != (2172, 724) or sheet.mode != 'RGBA' or generation['evidence']['nativeSize'] != list(sheet.size):
            raise ValueError(f'{name} source dimensions or mode changed')
        source = {**evidence(master), 'size': list(sheet.size), 'receipt': evidence(receipt),
                  'prompt': evidence(prompt), 'references': generation['references']}
        return sheet.copy(), source, companion_views


def register(sheet, region, scale, mark):
    left, top, right, bottom = region
    cell = REAR['remove_alpha_noise'](sheet.crop(region))
    bounds = cell.getchannel('A').getbbox()
    origin_x, origin_y, contact_x = mark
    contact_y = origin_y - 2
    if not bounds or REAR['mark_sample'](cell, (contact_x - left, contact_y)) < 128:
        raise ValueError(f'Missing contact at {(contact_x, top + contact_y)} in {region}')
    x0, y0, x1, y1 = bounds
    if min(x0, y0, right - left - x1, bottom - top - y1) < 4:
        raise ValueError(f'Source art touches the crop boundary: {region} {bounds}')
    placement = (GROUND[0] + round((left + x0 - origin_x) * scale),
                 GROUND[1] + round((y0 - origin_y) * scale))
    size = (round((x1 - x0) * scale), round((y1 - y0) * scale))
    if min(*placement, SIDE - placement[0] - size[0], SIDE - placement[1] - size[1]) < 8:
        raise ValueError(f'Registered art lacks 8 px clearance: {region} {placement} {size}')
    frame = Image.new('RGBA', (SIDE, SIDE))
    frame.paste(cell.crop(bounds).resize(size, RESAMPLE), placement)
    frame = REAR['remove_alpha_noise'](frame)
    alpha = frame.getchannel('A')
    visible = alpha.getbbox()
    anchor_sample = (GROUND[0] + round((contact_x - origin_x) * scale),
                     GROUND[1] + round((contact_y - origin_y) * scale))
    if abs(visible[3] - GROUND[1]) > 3 or REAR['mark_sample'](frame, anchor_sample) < 128:
        raise ValueError(f'Registered art misses its ground line: {region} {visible}')
    native_sizes = {str(px): sum(alpha.resize((px, px), RESAMPLE).histogram()[128:]) for px in (64, 112)}
    if native_sizes['64'] < 850:
        raise ValueError(f'Sprite silhouette became too small at 64 px: {region}')
    return frame, {'sourceRegionLTRB': list(region), 'sourceOriginXY': [origin_x, top + origin_y],
                   'sourceContactXY': [contact_x, top + contact_y], 'visibleBoundsLTRB': list(visible),
                   'visibleContactXY': list(anchor_sample), 'opaquePixelsByPreviewSize': native_sizes}


def build_atlas(name, view, row, sheet, check):
    scale, cuts, marks = REGISTRATION[name][row]
    row_height = sheet.height // 2
    atlas = Image.new('RGBA', (4 * SIDE, 2 * SIDE))
    frames, entries = [], []
    for index, (left, right, state, mark) in enumerate(zip(cuts[:-1], cuts[1:], STATES, marks, strict=True)):
        region = (left, row * row_height, right, (row + 1) * row_height)
        frame, entry = register(sheet, region, scale, mark)
        x, y = index % 4 * SIDE, index // 4 * SIDE
        atlas.paste(frame, (x, y))
        frames.append(frame)
        entries.append({'state': state, **entry, 'atlasRectXYWH': [x, y, SIDE, SIDE]})
    if len({frame.getchannel('A').tobytes() for frame in frames}) != len(STATES):
        raise ValueError(f'{name} {view} repeats a pose silhouette')
    # Compare legs and lower silhouette at the 112-pixel review scale with a shared root.
    walk_a, walk_b = [frame.getchannel('A').resize((112, 112), RESAMPLE).crop((0, 79, 112, 107))
                      .point(lambda value: 255 if value >= 128 else 0) for frame in frames[1:3]]
    changed = ImageChops.difference(walk_a, walk_b).histogram()[255]
    union = ImageChops.lighter(walk_a, walk_b).histogram()[255]
    if changed < union * .1:
        raise ValueError(f'{name} {view} walking silhouettes are too similar below the waist')
    if atlas.crop((3 * SIDE, SIDE, 4 * SIDE, 2 * SIDE)).getchannel('A').getbbox():
        raise ValueError(f'{name} {view} uses the reserved blank atlas cell')
    atlas_info = IO['png'](HERE / f'{name}-{view}-atlas.png', atlas, check)
    return tuple(frames), {'view': view, 'scale': scale, 'atlas': atlas_info, 'frames': entries,
                           'walkLowerSilhouette112px': {'changedPixels': changed, 'unionPixels': union}}


def replay(name, frames, check):
    timings = REAR['CREATURES'][name]['timings']
    timed_states = [(state, duration) for (_, states, _), beats in zip(REAR['CLIPS'], timings, strict=True)
                    for state, duration in zip(states, beats, strict=True)]
    paired = {}
    side = 112
    for state, left, right in zip(STATES, frames[VIEWS[0]], frames[VIEWS[1]], strict=True):
        image = Image.new('RGBA', (2 * side, side))
        image.paste(left.resize((side, side), RESAMPLE), (0, 0))
        image.paste(right.resize((side, side), RESAMPLE), (side, 0))
        paired[state] = image
    sequence = [(paired[state], sum(duration for _, duration in group))
                for state, group in groupby(timed_states, key=lambda item: item[0])]
    images, duration = zip(*sequence, strict=True)
    stream = BytesIO()
    images[0].save(stream, 'PNG', save_all=True, append_images=images[1:], duration=duration, loop=1, disposal=0, blend=0)
    payload = stream.getvalue()
    with Image.open(BytesIO(payload)) as decoded:
        if decoded.n_frames != len(images) or decoded.info.get('loop') != 1:
            raise ValueError(f'{name} preview frame count or playback count changed')
        for i, (image, ms) in enumerate(sequence):
            decoded.seek(i)
            if decoded.tobytes() != image.tobytes() or decoded.info.get('duration') != ms:
                raise ValueError(f'{name} preview pixels or duration changed in frame {i}')
    return {**IO['write'](HERE / f'{name}-profiles-preview.apng', payload, check),
            'encodedFrames': len(images), 'durationMs': sum(duration)}


def review_board(actors, size):
    cell_width = max(size, 104) + 8
    row_height = size + 32
    view_order = ('front-three-quarter', *VIEWS, 'rear-three-quarter')
    board = Image.new('RGBA', (7 * cell_width, 8 * row_height))
    draw = ImageDraw.Draw(board)
    font = ImageFont.load_default(size=13)
    for actor, (name, views) in enumerate(actors.items()):
        for row, view in enumerate(view_order):
            y = (actor * len(view_order) + row) * row_height
            background, line, ink = ('#233b37', '#5b7468', '#fcf2dc') if row % 2 == 0 else ('#eee2ca', '#b9a78d', '#42362b')
            draw.rectangle((0, y, board.width, y + row_height - 1), fill=background)
            draw.text((8, y + 5), f'{name.upper()} / {view} / {size} PX', font=font, fill=ink)
            baseline = y + 19 + round(size * GROUND[1] / SIDE)
            draw.line((8, baseline, board.width - 8, baseline), fill=line)
            for col, (state, frame) in enumerate(zip(STATES, views[view], strict=True)):
                center = col * cell_width + cell_width // 2
                board.alpha_composite(frame.resize((size, size), RESAMPLE), (center - size // 2, y + 19))
                draw.text((center, baseline + 4), state, font=font, fill=ink, anchor='mt')
    return board.convert('RGB')


def build(check):
    creatures, views_for_review = [], {}
    for name in REGISTRATION:
        sheet, source, frames = load_inputs(name)
        atlases = []
        for row, view in enumerate(VIEWS):
            frames[view], item = build_atlas(name, view, row, sheet, check)
            atlases.append(item)
        for left, right in zip(frames[VIEWS[0]], frames[VIEWS[1]], strict=True):
            if ImageOps.mirror(left).tobytes() == right.tobytes():
                raise ValueError(f'{name} opposite profile is mirrored')
        views_for_review[name] = frames
        identity = REAR['CREATURES'][name]
        creatures.append({'projectArtworkId': identity['catalogId'], 'name': identity['name'],
                          'source': source, 'views': atlases, 'preview': replay(name, frames, check)})
    reviews = {str(size): IO['png'](HERE / f'four-view-{size}px.png', review_board(views_for_review, size), check)
               for size in (64, 112)}
    manifest = {'schemaVersion': 1, 'assetScope': 'original artwork views and offline review',
                'frameSize': [SIDE, SIDE], 'groundAnchorTopLeftPx': list(GROUND),
                'sourceAlphaFloor': ALPHA_FLOOR, 'creatures': creatures, 'scaleReviews': reviews}
    payload = (json.dumps(manifest, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
    IO['write'](HERE / 'manifest.json', payload, check)
    print('Verified 4 profile atlases, 28 poses, 2 paired APNGs, and 4-view reviews at 64 and 112 px.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='compare rebuilt bytes with committed artwork')
    build(parser.parse_args().check)
