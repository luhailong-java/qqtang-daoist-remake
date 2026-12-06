"""Register and replay the original Cloudhorn Rhino state sprites."""

import argparse
from io import BytesIO
import json
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageFont


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
WRITER = ROOT / 'assets/effects/spring-bubble-break-v1/prepare.py'
SHARED = runpy.run_path(str(WRITER))
CATALOG = ROOT / 'assets/maps/exploration/creatures/boss-extension/art.json'
ORIGINAL = CATALOG.parent / '30014-master-v1.png'
MASTER = HERE / 'master-v1.png'
RECEIPT = HERE / 'master-v1.png.generation.json'
REGISTRATION = HERE / 'registration.json'
REFERENCES = (
    ORIGINAL,
    HERE.parent / 'spring-festival-boss-movement-v1/walk-03.png',
    HERE.parent / 'spring-festival-boss-bump-v1/bump-02.png',
    HERE.parent / 'spring-festival-boss-hit-v1/hit-01.png',
    HERE.parent / 'spring-festival-boss-defeat-v1/defeat-04.png',
)
STATES = ('stand', 'walk-a', 'walk-b', 'anticipate', 'contact', 'hit', 'defeated')
CLIPS = (
    ('walk', ('walk-a', 'walk-b'), (160, 160), 0),
    ('contact', ('stand', 'anticipate', 'contact', 'stand'), (105, 150, 105, 160), 1),
    ('hit', ('stand', 'hit', 'stand'), (100, 120, 155), 1),
    ('defeat', ('stand', 'hit', 'defeated'), (100, 110, 300), 1),
)
SIDE = 384
ANCHOR = (192, 361)
INK_THRESHOLD = 16
RESAMPLE = Image.Resampling.LANCZOS


def evidence(path):
    return SHARED['identify'](path, path.read_bytes())


def metadata():
    receipt = json.loads(RECEIPT.read_text(encoding='utf-8-sig'))
    master = evidence(MASTER)
    refs = [evidence(path) for path in REFERENCES]
    if master['sha256'] != receipt['sha256'] or receipt['references'] != [ref['file'] for ref in refs]:
        raise ValueError('Master or actual reference set differs from the generation record')
    catalog = json.loads(CATALOG.read_bytes())
    identity, = (item for item in catalog['masters'] if item['entityId'] == 30014)
    if (identity['entityClass'], identity['file'], identity['sha256']) != ('boss', refs[0]['file'], refs[0]['sha256']):
        raise ValueError('Original boss identity or stand source changed')
    source = {**master, 'receipt': evidence(RECEIPT), 'prompt': evidence(HERE / 'prompt-v1.txt'),
              'references': refs}
    return identity, source


def paint(cell, entry, scale):
    alpha = cell.getchannel('A').point(lambda value: value if value >= INK_THRESHOLD else 0)
    source_box = alpha.getbbox()
    if not source_box:
        raise ValueError('An empty image cannot be a state sprite')
    cx, cy = entry['visibleGroundContact']
    if not 4 <= cx < cell.width-4 or not 4 <= cy < cell.height-4:
        raise ValueError('Ground sample is outside the original image')
    local_alpha = alpha.crop((cx-4, cy-4, cx+5, cy+5))
    if local_alpha.getextrema()[1] < 128:
        raise ValueError(f'Ground mark does not touch the opaque original silhouette: {(cx, cy)}')
    cell.putalpha(alpha)
    scaled = cell.resize(tuple(round(dim * scale) for dim in cell.size), RESAMPLE)
    shift = tuple(target - round(value * scale) for target, value in zip(ANCHOR, entry['ground'], strict=True))
    out = Image.new('RGBA', (SIDE, SIDE))
    out.paste(scaled, shift)
    resulting_alpha = out.getchannel('A')
    visible = resulting_alpha.point(lambda value: 255 if value >= INK_THRESHOLD else 0).getbbox()
    if (not visible or visible[3] not in range(ANCHOR[1]-2, ANCHOR[1]+4)
            or min(visible[0], visible[1], SIDE-visible[2], SIDE-visible[3]) < 4
            or resulting_alpha.histogram()[INK_THRESHOLD:] != scaled.getchannel('A').histogram()[INK_THRESHOLD:]):
        raise ValueError(f'Ground registration shifted or clipped visible pixels: {visible}')
    return out, {'scale': scale, 'sourceInkBoundsLTRB': source_box, 'sourceGroundXY': entry['ground'],
                 'sourceVisibleGroundContactXY': entry['visibleGroundContact'], 'frameInkBoundsLTRB': visible}


def clip(name, sources, durations, loops, sprites, check):
    frames = [sprites[state] for state in sources]
    out = BytesIO()
    frames[0].save(out, 'PNG', save_all=True, append_images=frames[1:], blend=0, disposal=0,
                   loop=loops, duration=durations)
    payload = out.getvalue()
    with Image.open(BytesIO(payload)) as replay:
        if replay.n_frames != len(frames) or replay.info.get('loop') != loops:
            raise ValueError(f'Unexpected number of frames or loops in {name}')
        for index, (frame, duration) in enumerate(zip(frames, durations, strict=True)):
            replay.seek(index)
            if replay.info.get('duration') != duration or replay.tobytes() != frame.tobytes():
                raise ValueError(f'{name} playback changes timing or pixels in frame {index + 1}')
    return {**SHARED['write'](HERE / f'{name}-preview.apng', payload, check),
            'states': sources, 'durationMs': durations, 'loop': loops}


def contact_sheet(sprites):
    panel = Image.new('RGBA', (984, 255), '#24443d')
    draw = ImageDraw.Draw(panel)
    font = ImageFont.load_default(size=12)
    draw.rectangle((0, 151, 983, 254), fill='#f1e2bb')
    draw.text((8, 65), '112 px', fill='#efe1ba', font=font)
    draw.text((8, 202), '64 px', fill='#24443d', font=font)
    for idx, state in enumerate(STATES):
        center = 116 + idx * 134
        draw.text((center, 15), state, font=font, fill='#efe1ba', anchor='mt')
        for size, y, grid in ((112, 28, '#779689'), (64, 168, '#a89d84')):
            baseline = y + round(ANCHOR[1] * size / SIDE)
            draw.line((center-52, baseline, center+52, baseline), fill=grid)
            panel.alpha_composite(sprites[state].resize((size, size), RESAMPLE), (center-size//2, y))
    return panel.convert('RGB')


def build(check):
    identity, source = metadata()
    data = json.loads(REGISTRATION.read_bytes())
    sprites, frames = {}, []
    atlas = Image.new('RGBA', (4 * SIDE, 2 * SIDE))
    with Image.open(ORIGINAL) as original, Image.open(MASTER) as master:
        if original.mode != 'RGBA' or master.mode != 'RGBA' or master.size != (1024, 1536):
            raise ValueError(f'Unexpected transparent source geometry: {master.mode} {master.size}')
        for index, state in enumerate(STATES):
            if state == 'stand':
                region = (0, 0, *original.size)
                cell = original.crop(region)
                scale = data['standingScale']
            else:
                slot = index - 1
                x, y = slot % 2 * 512, slot // 2 * 512
                region = (x, y, x + 512, y + 512)
                cell = master.crop(region)
                scale = data['sheetScale']
            sprite, measurements = paint(cell, data[state], scale)
            x, y = index % 4 * SIDE, index // 4 * SIDE
            atlas.paste(sprite, (x, y))
            frames.append({**SHARED['png'](HERE / f'{state}.png', sprite, check), **measurements,
                           'state': state, 'sourceRegionLTRB': region, 'atlasRectXYWH': (x, y, SIDE, SIDE)})
            sprites[state] = sprite
    if len({row['sha256'] for row in frames}) != len(STATES):
        raise ValueError('Two poses export identical pixels')
    atlas_path = HERE / 'state-atlas.png'
    atlas_record = SHARED['png'](atlas_path, atlas, check)
    with Image.open(atlas_path) as decoded:
        for row in frames:
            x, y, w, h = row['atlasRectXYWH']
            if decoded.crop((x, y, x+w, y+h)).tobytes() != sprites[row['state']].tobytes():
                raise ValueError(f'Atlas round trip differs for {row["state"]}')
    manifest = {'schemaVersion': 1, 'projectOriginalName': identity['projectOriginalChineseIdentityName'],
                'catalogEntityId': 30014, 'catalogEntityClass': 'boss', 'catalog': evidence(CATALOG),
                'source': source, 'registration': evidence(REGISTRATION), 'anchorTopLeftPx': ANCHOR,
                'anchorBottomLeftNormalized': (0.5, 23 / 384), 'frames': frames, 'atlas': atlas_record,
                'previews': [clip(*spec, sprites, check) for spec in CLIPS],
                'scalePreview': SHARED['png'](HERE / 'scale-preview.png', contact_sheet(sprites), check),
                'buildDependencies': [evidence(WRITER)], 'userVisualAccepted': False,
                'runtimeAdopted': False, 'originalDirectionAndTimingVerified': False}
    SHARED['write'](HERE / 'manifest.json', (json.dumps(manifest, indent=2, ensure_ascii=False) + '\n').encode(), check)
    print('7 distinct 384px RGBA states, common visible ground axis, exact atlas and 4 APNG replays')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    build(parser.parse_args().check)
