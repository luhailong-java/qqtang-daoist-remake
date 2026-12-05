"""Export four fixed-footing peachwood lamp phases and replay their map previews."""

import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import runpy

from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageStat


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SHARED = HERE.parent / 'spring-festival-snow-braziers-v1' / 'prepare.py'
MAP_ART = runpy.run_path(str(SHARED))
MASTER = HERE / 'master-v1.png'
MASTER_SHA256 = 'c8b73fc61a42ebc3771c4266c51b732b47ea4785339fe6e518c2249e811f5a60'
GROUND = {
    'Field grass': HERE.parent / 'sculpture' / 'pieces' / '12005-painted-grass.png',
    'Snow path': HERE.parent / 'snow' / 'pieces' / '2049-snow-v1.png',
}
SIZE = (144, 236)
ANCHOR = (72, 220)
RESAMPLE = Image.Resampling.LANCZOS
PHASES = ('dormant', 'rising', 'glowing', 'waning')
PREVIEW_MS = (340, 200, 380, 250)
PREVIEW_SIZES = (64, 40)


def identity(path, data):
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': sha256(data).hexdigest()}


def export(name, data, check):
    path = HERE / name
    if check:
        if path.read_bytes() != data:
            raise ValueError(f'Replay differs: {name}')
    else:
        path.write_bytes(data)
    return identity(path, data)


def png(name, image, check):
    stream = BytesIO()
    image.save(stream, format='PNG', optimize=True)
    return {**export(name, stream.getvalue(), check), 'sizePx': image.size}


def load_source():
    data = MASTER.read_bytes()
    original = identity(MASTER, data)
    generation = json.loads(MASTER.with_suffix('.png.generation.json').read_bytes())
    if original['sha256'] != MASTER_SHA256 or generation['sha256'] != MASTER_SHA256 or generation['route'] != 'builtin':
        raise ValueError('Original master differs from its recorded generation')
    for source in [generation['prompt'], generation['submission'], generation['returnedMetadata'], *generation['references']]:
        if sha256((ROOT / source['file']).read_bytes()).hexdigest() != source['sha256']:
            raise ValueError(f'Input has changed: {source["file"]}')
    with Image.open(BytesIO(data)) as image:
        if image.mode != 'RGBA' or image.size != (1168, 1346) or image.getchannel('A').getextrema() != (0, 255):
            raise ValueError('Expected the original true-alpha master')
        return image.copy(), {**original, 'sizePx': image.size, 'imageInputs': generation['references']}


def register(region, scale):
    alpha = region.getchannel('A')
    foot_box = alpha.crop((0, round(region.height * .9), region.width, region.height)).getbbox()
    if not foot_box:
        raise ValueError('Missing opaque base support in source')
    foot_center = (foot_box[0] + foot_box[2]) / 2
    width, height = (round(side * scale) for side in region.size)
    offset = (ANCHOR[0] - round(foot_center * scale), ANCHOR[1] - height)
    if min(offset[0], offset[1], SIZE[0] - offset[0] - width) < 2:
        raise ValueError('Alignment would clip the painted lantern')
    frame = Image.new('RGBA', SIZE)
    frame.paste(region.resize((width, height), RESAMPLE), offset)
    final_alpha = frame.getchannel('A')
    bbox = final_alpha.point(lambda value: 255 if value >= 8 else 0).getbbox()
    foot_alpha = final_alpha.crop((ANCHOR[0] - 14, ANCHOR[1] - 5, ANCHOR[0] + 14, ANCHOR[1]))
    if final_alpha.getextrema() != (0, 255) or not bbox or bbox[3] != ANCHOR[1] or foot_alpha.getextrema()[1] < 192:
        raise ValueError('Missing transparency or ground contact at the shared anchor')
    return frame, bbox, offset


def context_sample(sprite, ground, tile_size):
    canvas = Image.new('RGBA', (3 * tile_size, 3 * tile_size), '#c8cabe')
    pixels = ground.resize((tile_size, tile_size), RESAMPLE)
    for row in range(3):
        for column in range(3):
            canvas.alpha_composite(pixels, (column * tile_size, row * tile_size))
    half_tile = tile_size // 2
    canvas = canvas.crop((half_tile, half_tile, half_tile + 2 * tile_size, half_tile + 2 * tile_size))
    scale = tile_size / (40 * 4)
    reduced = sprite.resize(tuple(round(side * scale) for side in SIZE), RESAMPLE)
    placed = (tile_size - round(ANCHOR[0] * scale), round(1.66 * tile_size) - round(ANCHOR[1] * scale))
    canvas.alpha_composite(reduced, placed)
    return canvas.convert('RGB')


def review(sprites):
    panel = Image.new('RGB', (654, 468), '#243b3c')
    labels = ImageDraw.Draw(panel)
    font = ImageFont.load_default(size=13)
    for index, title in enumerate(PHASES):
        labels.text((151 + index * 143, 7), title.title(), anchor='mt', fill='#f6e6c6', font=font)
    current_y = 24
    animation_columns = []
    qa = {}
    for label, ground_path in GROUND.items():
        with Image.open(ground_path) as substrate:
            center = (substrate.height - substrate.width) // 2
            ground = substrate.crop((0, center, substrate.width, center + substrate.width)).convert('RGBA')
        qa[label] = {}
        for tile_size in PREVIEW_SIZES:
            labels.text((8, current_y + tile_size - 7), f'{label}\n{tile_size} px', fill='#f6e6c6', font=font)
            samples = [context_sample(sprite, ground, tile_size) for sprite in sprites]
            for index, sample in enumerate(samples):
                panel.paste(sample, (151 + index * 143 - tile_size, current_y))
            current_y += 2 * tile_size + 9
            if tile_size == PREVIEW_SIZES[0]:
                animation_columns.append(samples)
            differences = [MAP_ART['changed_pixels'](samples[index], samples[(index + 1) % len(samples)])
                           for index in range(len(samples))]
            if min(differences) < 20:
                raise ValueError(f'Adjacent lamp phases merge on {label} at {tile_size}px: {differences}')
            qa[label][str(tile_size)] = differences
    return panel, animation_columns, qa


def review_animation(columns):
    plates = []
    side = 2 * PREVIEW_SIZES[0]
    for phases in zip(*columns, strict=True):
        plate = Image.new('RGB', (side * len(phases), side))
        for index, phase in enumerate(phases):
            plate.paste(phase, (index * side, 0))
        plates.append(plate)
    stream = BytesIO()
    plates[0].save(stream, format='PNG', save_all=True, append_images=plates[1:], duration=PREVIEW_MS, loop=0)
    result = stream.getvalue()
    with Image.open(BytesIO(result)) as readback:
        if readback.n_frames != len(plates) or readback.info.get('loop') != 0:
            raise ValueError('Preview must contain four looping phases')
        for index, (plate, milliseconds) in enumerate(zip(plates, PREVIEW_MS, strict=True)):
            readback.seek(index)
            if readback.tobytes() != plate.tobytes() or readback.info.get('duration') != milliseconds:
                raise ValueError(f'Preview pixels or timing changed in phase {index}')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    check = parser.parse_args().check
    master, source = load_source()
    regions = list(MAP_ART['crop_regions'](master))
    scale = min(126 / max(region.width for region, _ in regions), 198 / max(region.height for region, _ in regions))
    atlas = Image.new('RGBA', (2 * SIZE[0], 2 * SIZE[1]))
    sprites, frames = [], []
    for index, (phase, (region, crop)) in enumerate(zip(PHASES, regions, strict=True)):
        frame, bounds, offset = register(region, scale)
        x, y = index % 2 * SIZE[0], index // 2 * SIZE[1]
        atlas.paste(frame, (x, y))
        if atlas.crop((x, y, x + SIZE[0], y + SIZE[1])).tobytes() != frame.tobytes():
            raise ValueError(f'Atlas does not cut back to phase {phase}')
        sprites.append(frame)
        frames.append({'state': phase, **png(f'way-lamp-{phase}.png', frame, check), **crop,
                       'groundAnchorPxTopLeft': ANCHOR, 'atlasRectXYWH': (x, y, *SIZE),
                       'alpha8BoundsLTRB': bounds, 'placementXY': offset})

    masks = [sprite.getchannel('A').point(lambda value: 255 if value >= 128 else 0) for sprite in sprites]
    silhouette_changes = [ImageChops.difference(masks[0], mask).histogram()[255] for mask in masks[1:]]
    if max(silhouette_changes) > masks[0].histogram()[255] * .065:
        raise ValueError(f'The stone base or lantern silhouette jumps across phases: {silhouette_changes}')
    window_luminance = [round(ImageStat.Stat(sprite.crop((45, 104, 87, 137)).convert('L')).mean[0], 1) for sprite in sprites]
    if not window_luminance[0] < window_luminance[1] < window_luminance[3] < window_luminance[2]:
        raise ValueError(f'Lamp chamber does not read as dormant/rising/glowing/waning: {window_luminance}')

    panel, animation, small_check = review(sprites)
    sheet = png('way-lamp-atlas.png', atlas, check)
    contact = png('way-lamp-contact.png', panel, check)
    play = export('way-lamp-preview.apng', review_animation(animation), check)
    preview_inputs = [identity(path, path.read_bytes()) for path in GROUND.values()]
    proof = {
        'schemaVersion': 1, 'artId': 'spring-peachwood-way-lamp', 'source': source, 'sourceScale': scale,
        'layout': {'referenceElementId': 17052, 'referenceFrameCount': 4, 'referenceFrameSizePx': (36, 59),
                   'referenceElementOffsetRaw': (2, 28), 'referenceFirstFrameOffsetRaw': (1, 0),
                   'footprintCells': (1, 1), 'sourceMapGridPx': 40, 'groundAnchorPxTopLeft': ANCHOR,
                   'pivotNormalizedBottomLeft': (0.5, (SIZE[1] - ANCHOR[1]) / SIZE[1])},
        'buildDependencies': [identity(SHARED, SHARED.read_bytes())], 'states': frames, 'atlas': sheet,
        'preview': {**contact, 'seamInputs': preview_inputs, 'apng': play, 'tileSizesPx': PREVIEW_SIZES,
                    'previewFrameMs': PREVIEW_MS, 'adjacentChangedPixelsAtRgbDelta25': small_check},
        'silhouetteChangedPixelsAgainstDormantAtAlpha128': silhouette_changes,
        'meanWindowLuminance': window_luminance, 'productionTimingAssigned': False, 'userVisualAccepted': False,
    }
    export('manifest.json', (json.dumps(proof, indent=2) + '\n').encode('utf-8'), check)
    print(f'Four true-alpha RGBA phases and exact atlas cuts, shared anchoring {ANCHOR}, '
          f'silhouette changes {silhouette_changes}, window luminance {window_luminance}, 64/40px checks {small_check}')


if __name__ == '__main__':
    main()
