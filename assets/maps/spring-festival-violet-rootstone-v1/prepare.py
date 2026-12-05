"""Export the four plum-sprout rootstone states and their native-scale map previews."""

import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageFont


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
HELPER = HERE.parent / 'spring-festival-snow-braziers-v1' / 'prepare.py'
ART = runpy.run_path(str(HELPER))
MASTER = HERE / 'master-v1.png'
GROUND = {
    'Mine brick': HERE.parent / 'mine' / 'pieces' / '4056-mine-v1.png',
    'Trail slate': HERE.parent / 'pve' / 'pieces' / '18212-painted-region-v1.png',
}
STATES = ('intact', 'cracked', 'fallen', 'remnant')
SIZE, ANCHOR = (160, 228), (80, 211)
PREVIEW_SIZES = (64, 40)
TIMING = (540, 220, 320, 560)
RESAMPLE = Image.Resampling.LANCZOS


def evidence(path):
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': sha256(path.read_bytes()).hexdigest()}


def emit(name, raw, check):
    path = HERE / name
    if check:
        if path.read_bytes() != raw:
            raise ValueError(f'Replay differs: {name}')
    else:
        path.write_bytes(raw)
    return evidence(path)


def png(name, image, check):
    buffer = BytesIO()
    image.save(buffer, format='PNG', optimize=True)
    return {**emit(name, buffer.getvalue(), check), 'sizePx': image.size, 'mode': image.mode}


def source():
    proof = json.loads(MASTER.with_suffix('.png.generation.json').read_bytes())
    original = evidence(MASTER)
    if proof['route'] != 'builtin' or original['sha256'] != proof['sha256'] or len(proof['references']) != 4:
        raise ValueError('The original sheet does not match its submitted source record')
    for item in [proof['prompt'], proof['submission'], proof['returnedMetadata'], *proof['references']]:
        if evidence(ROOT / item['file'])['sha256'] != item['sha256']:
            raise ValueError(f'Changed image input or metadata: {item["file"]}')
    with Image.open(MASTER) as image:
        if image.mode != 'RGBA' or image.getchannel('A').getextrema() != (0, 255):
            raise ValueError('Expected opaque paint and true clear alpha')
        return image.copy(), {**original, 'sizePx': image.size, 'imageInputs': proof['references']}


def source_cells(master, split):
    x, y = split
    rectangles = ((0, 0, x, y), (x, 0, master.width, y),
                  (0, y, x, master.height), (x, y, master.width, master.height))
    for rect in rectangles:
        region = master.crop(rect)
        alpha = region.getchannel('A').point(lambda value: value if value >= 8 else 0)
        bounds = alpha.getbbox()
        if not bounds or min(bounds[0], bounds[1], region.width-bounds[2], region.height-bounds[3]) < 24:
            raise ValueError(f'Missing paint or unsafe source cut: {rect}')
        region.putalpha(alpha)
        yield region.crop(bounds), {'sourceCellLTRB': rect,
                                    'sourceAlpha8BoxLTRB': (bounds[0]+rect[0], bounds[1]+rect[1],
                                                           bounds[2]+rect[0], bounds[3]+rect[1])}


def register(region, scale, center):
    dimensions = tuple(round(side * scale) for side in region.size)
    placement = (ANCHOR[0] - round(center * scale), ANCHOR[1] - dimensions[1])
    if min(*placement, SIZE[0] - placement[0] - dimensions[0]) < 4:
        raise ValueError('The full sprite does not fit into the registered export canvas')
    sprite = Image.new('RGBA', SIZE)
    sprite.paste(region.resize(dimensions, RESAMPLE), placement)
    alpha = sprite.getchannel('A')
    bounds = alpha.point(lambda value: 255 if value >= 8 else 0).getbbox()
    if alpha.getextrema() != (0, 255) or not bounds or abs(bounds[3] - ANCHOR[1]) > 1:
        raise ValueError('The frame lacks real transparency or touches the wrong baseline')
    return sprite, bounds, placement


def map_sample(sprite, ground, tile):
    expanded = Image.new('RGBA', (3 * tile, 3 * tile), '#bac3bc')
    background = ground.resize((tile, tile), RESAMPLE)
    for y in range(3):
        for x in range(3):
            expanded.alpha_composite(background, (x * tile, y * tile))
    half = tile // 2
    image = expanded.crop((half, half, half + 2 * tile, half + 2 * tile))
    scale = tile / (40 * 4)
    prop = sprite.resize(tuple(round(n * scale) for n in SIZE), RESAMPLE)
    image.alpha_composite(prop, (half, round(1.65 * tile) - round(ANCHOR[1] * scale)))
    return image.convert('RGB')


def preview(frames):
    sheet = Image.new('RGB', (654, 468), '#273e3c')
    ink = ImageDraw.Draw(sheet)
    font = ImageFont.load_default(size=14)
    for index, state in enumerate(STATES):
        ink.text((151 + 143 * index, 8), state.title(), font=font, anchor='mt', fill='#f0e4c9')
    y, tracks, audit = 24, [], {}
    for label, path in GROUND.items():
        with Image.open(path) as tile_source:
            ground = tile_source.convert('RGBA')
        audit[label] = {}
        for tile in PREVIEW_SIZES:
            ink.text((8, y + tile - 12), f'{label}\n{tile}px', font=font, fill='#f0e4c9')
            samples = [map_sample(frame, ground, tile) for frame in frames]
            for index, sample in enumerate(samples):
                sheet.paste(sample, (151 + 143 * index - tile, y))
            differences = [ART['changed_pixels'](a, b) for a, b in zip(samples[:-1], samples[1:], strict=True)]
            if min(differences) < 25:
                raise ValueError(f'Adjacent phases merge on {label} at {tile}px: {differences}')
            audit[label][str(tile)] = differences
            if tile == PREVIEW_SIZES[0]:
                tracks.append(samples)
            y += 2 * tile + 9
    return sheet, tracks, audit


def animation(tracks):
    side = 2 * PREVIEW_SIZES[0]
    panels = []
    for state in zip(*tracks, strict=True):
        panel = Image.new('RGB', (len(state) * side, side))
        for i, sample in enumerate(state):
            panel.paste(sample, (i * side, 0))
        panels.append(panel)
    buffer = BytesIO()
    panels[0].save(buffer, 'PNG', save_all=True, append_images=panels[1:], duration=TIMING, loop=1)
    raw = buffer.getvalue()
    with Image.open(BytesIO(raw)) as decoded:
        if decoded.n_frames != len(STATES) or decoded.info.get('loop') != 1:
            raise ValueError('Expected the complete one-shot break preview')
        for i, (panel, time) in enumerate(zip(panels, TIMING, strict=True)):
            decoded.seek(i)
            if decoded.tobytes() != panel.tobytes() or decoded.info.get('duration') != time:
                raise ValueError(f'APNG changed phase {i}')
    return raw


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    check = parser.parse_args().check
    audit_path = HERE / 'registration.json'
    setup = json.loads(audit_path.read_bytes())
    master, original = source()
    parts = list(source_cells(master, setup['splitXY']))
    scale = min(142 / max(part.width for part, _ in parts), 191 / max(part.height for part, _ in parts))
    atlas = Image.new('RGBA', (2 * SIZE[0], 2 * SIZE[1]))
    frames, sprites = [], []
    for index, (state, (raw, crop)) in enumerate(zip(STATES, parts, strict=True)):
        center = setup['centerXInTrimmedRegion'][state]
        sprite, bounds, translation = register(raw, scale, center)
        x, y = index % 2 * SIZE[0], index // 2 * SIZE[1]
        atlas.paste(sprite, (x, y))
        if atlas.crop((x, y, x + SIZE[0], y + SIZE[1])).tobytes() != sprite.tobytes():
            raise ValueError(f'Atlas recut differs for {state}')
        frames.append({**png(f'rootstone-{state}.png', sprite, check), **crop, 'state': state,
                       'atlasRectXYWH': (x, y, *SIZE), 'groundAnchorPxTopLeft': ANCHOR,
                       'registeredAlpha8BoxLTRB': bounds, 'trimmedSourceCenterX': center, 'placementXY': translation})
        sprites.append(sprite)
    heights = [r['registeredAlpha8BoxLTRB'][3] - r['registeredAlpha8BoxLTRB'][1] for r in frames]
    intact, cracked, fallen, remnant = heights
    if not (cracked > intact * .74 and .28 < fallen / intact < .83 and remnant / intact < .37):
        raise ValueError(f'Intact, cracked, fallen and ground fragments do not read progressively: {heights}')
    board, tracks, differences = preview(sprites)
    manifest = {
        'schemaVersion': 1, 'artId': 'spring-violet-rootstone', 'source': original, 'sourceScale': scale,
        'registration': evidence(audit_path), 'states': frames, 'atlas': png('rootstone-atlas.png', atlas, check),
        'layout': {'referenceElementId': 17048, 'referenceFrameCount': 4, 'referenceFirstFrameSizePx': (40, 57),
                   'referenceElementOffsetRaw': (0, 17), 'referenceFirstFrameOffsetRaw': (0, 0),
                   'referenceGridAttrRaw': (0,), 'referenceLifeTimeRaw': 1, 'footprintCells': (1, 1),
                   'sourceMapGridPx': 40, 'groundAnchorPxTopLeft': ANCHOR,
                   'pivotNormalizedBottomLeft': (0.5, (SIZE[1] - ANCHOR[1]) / SIZE[1])},
        'buildDependencies': [evidence(HELPER)],
        'preview': {**png('rootstone-contact.png', board, check),
                    'apng': emit('rootstone-preview.apng', animation(tracks), check),
                    'seamInputs': [evidence(path) for path in GROUND.values()], 'tileSizesPx': PREVIEW_SIZES,
                    'frameMs': TIMING, 'adjacentChangedPixelsAtRgbDelta25': differences},
        'registeredVisibleHeightsPx': heights, 'liveTimingAssigned': False, 'userVisualAccepted': False,
    }
    emit('manifest.json', (json.dumps(manifest, indent=2) + '\n').encode('utf-8'), check)
    print(f'Four true RGBA rootstones, exact atlas, clear height sequence {heights}, and 64/40px map deltas {differences}')


if __name__ == '__main__':
    main()
