"""Export and verify 17027's three original flame poses in the declared frame windows."""

import argparse
from io import BytesIO
import json
from pathlib import Path
import runpy

from PIL import Image, ImageChops, ImageDraw, ImageFont


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
HELPER = ROOT / 'assets/effects/spring-bubble-break-v1/prepare.py'
WRITER = runpy.run_path(str(HELPER))
META = ROOT / 'references/qqtang-map-data/motion-contract/metadata-batches/batch-05/entry-1590-elem27_stand.metadata.json'
LAYOUT = HERE / 'source-layout.json'
MASTER = HERE / 'master-v1.png'
RECEIPT = HERE / 'master-v1.png.generation.json'
REFS = (
    HERE.parent / 'common/pieces/17027-flame-ritual-skull.png',
    ROOT / 'assets/ui/spring-festival-v1/ornaments/lantern.png',
)
GROUNDS = (
    ('Town stone', HERE.parent / 'town/pieces/3053-stone-floor.png'),
    ('Mine stone', HERE.parent / 'mine/pieces/4003-mine-v1.png'),
)
DENSITY = 4
LOGICAL_SIZE = (44, 80)
CANVAS = tuple(value * DENSITY for value in LOGICAL_SIZE)
RESAMPLE = Image.Resampling.LANCZOS
BODY = ((0, 0), (133, 185), (90, 277))
# Phase order, centering and durations are authored for the offline preview.
PHASES = (
    ('low', (1, 0), (143, 71), (90, 160), 340),
    ('lean', (0, 1), (141, 97), (87, 160), 240),
    ('crest', (1, 1), (145, 101), (93, 156), 290),
)
EXPECTED_WINDOWS = ((1, 7, 42, 64), (2, 7, 41, 64), (2, 11, 41, 60))


def evidence(path):
    return WRITER['identify'](path, path.read_bytes())


def load_source():
    layout = json.loads(LAYOUT.read_bytes())
    source = json.loads(META.read_bytes())
    dimg = source['dimg']
    frames = dimg['frames']
    windows = tuple((*row['frameOffset'], row['width'], row['height']) for row in frames)
    if (layout['elementId'] != 17027 or source['candidateElementIds'] != [17027]
            or layout['candidatePath'] != source['resourcePath']
            or tuple(dimg['declaredCanvas']) != LOGICAL_SIZE or dimg['directions'] != 1
            or dimg['frameCount'] != len(PHASES) or windows != EXPECTED_WINDOWS
            or source['encodedRasterGroupCount'] != len(PHASES)
            or source['sameRasterAndOffsetGroupCount'] != len(PHASES)
            or any(row['empty'] for row in frames)):
        raise ValueError('17027 source framing no longer matches the three distinct nonempty windows')
    return layout, source, frames


def generation_record():
    receipt = json.loads(RECEIPT.read_bytes())
    master = evidence(MASTER)
    references = [evidence(path) for path in REFS]
    if (receipt['sha256'] != master['sha256'] or receipt['output_path'] != master['file']
            or receipt['references'] != [ref['file'] for ref in references]
            or receipt['model_requested'] != 'gpt-image-2.6-sunburst'
            or receipt['quality_requested'] != 'max'):
        raise ValueError('Generation receipt does not match the actual artwork or requested inputs')
    return {**master, 'receipt': evidence(RECEIPT), 'references': references,
            'prompt': evidence(HERE / 'prompt-v1.txt')}


def register(sheet, grid, max_size, foot):
    cell_side = sheet.width // 2
    x, y = (part * cell_side for part in grid)
    region = (x, y, x + cell_side, y + cell_side)
    cell = sheet.crop(region)
    cell.putalpha(cell.getchannel('A').point(lambda value: value if value >= 14 else 0))
    box = cell.getbbox()
    if not box or min(box[0], box[1], cell_side - box[2], cell_side - box[3]) < 20:
        raise ValueError(f'Expected isolated art with transparent padding in sheet cell {grid}')
    layer = cell.crop(box)
    scale = min(max_size[0] / layer.width, max_size[1] / layer.height)
    layer = layer.resize((round(layer.width * scale), round(layer.height * scale)), RESAMPLE)
    left, top = foot[0] - layer.width // 2, foot[1] - layer.height
    framed = Image.new('RGBA', CANVAS)
    framed.paste(layer, (left, top))
    if framed.getchannel('A').histogram()[14:] != layer.getchannel('A').histogram()[14:]:
        raise ValueError(f'The authored preview anchor clips source cell {grid}')
    return framed, {'sourceCellLTRB': region, 'sourceInkBoundsInCell': box,
                    'layerSizePx': layer.size, 'previewLayerOrigin4x': (left, top)}


def compose(body, flame, native):
    x, y = native['frameOffset']
    box = tuple(value * DENSITY for value in (x, y, x + native['width'], y + native['height']))
    scene = Image.alpha_composite(flame, body)
    solid = body.getchannel('A').point(lambda p: 255 if p == 255 else 0)
    difference = ImageChops.difference(scene.convert('RGB'), body.convert('RGB'))
    if not solid.getbbox() or ImageChops.multiply(difference, solid.convert('RGB')).getbbox():
        raise ValueError('The solid prop shifts or changes color across phases')
    window = scene.crop(box)
    alpha = window.getchannel('A')
    ink = alpha.point(lambda p: p if p >= 14 else 0).getbbox()
    if (not ink or min(ink[0], ink[1], window.width - ink[2], window.height - ink[3]) < 3
            or alpha.histogram()[1:] != scene.getchannel('A').histogram()[1:]):
        raise ValueError(f'The original artwork does not fit complete source window {native["index"]}')
    return scene, window, box


def preview_board(frames):
    board = Image.new('RGBA', (604, 473), '#263f35')
    text = ImageDraw.Draw(board)
    font = ImageFont.load_default(size=14)
    centers = (169, 336, 503)
    for phase, center in zip(PHASES, centers, strict=True):
        text.text((center, 14), phase[0].title(), font=font, fill='#f4e5bd', anchor='mm')
    for row, (name, path) in enumerate(GROUNDS):
        with Image.open(path) as picture:
            ground = picture.convert('RGBA')
        for tile, top in ((64, 27 + row * 219), (40, 162 + row * 219)):
            text.text((12, top + 37), f'{name} {tile}px', font=font, fill='#f4e5bd')
            size = tuple(round(part * tile / 40) for part in LOGICAL_SIZE)
            backdrop = ground.resize(size, RESAMPLE)
            for frame, center in zip(frames, centers, strict=True):
                pos = (center - size[0] // 2, top)
                board.alpha_composite(backdrop, pos)
                board.alpha_composite(frame.resize(size, RESAMPLE), pos)
    return board.convert('RGB')


def animation(frames, check):
    durations = [phase[-1] for phase in PHASES]
    stream = BytesIO()
    frames[0].save(stream, 'PNG', save_all=True, append_images=frames[1:], loop=0,
                   duration=durations, disposal=0, blend=0)
    payload = stream.getvalue()
    with Image.open(BytesIO(payload)) as decoded:
        if decoded.n_frames != len(frames) or decoded.info.get('loop') != 0:
            raise ValueError('APNG frame count or loop differs from offline design')
        for index, (frame, duration) in enumerate(zip(frames, durations, strict=True)):
            decoded.seek(index)
            if decoded.tobytes() != frame.tobytes() or decoded.info.get('duration') != duration:
                raise ValueError('APNG round-trip changes original pixels or authored timing')
    return {**WRITER['write'](HERE / 'ambient-preview.apng', payload, check),
            'previewFrameDurationsMs': durations}


def export(check):
    layout, source, native_frames = load_source()
    generation = generation_record()
    atlas = Image.new('RGBA', (CANVAS[0] * len(PHASES), CANVAS[1]))
    frames, records = [], []
    with Image.open(MASTER) as sheet:
        if sheet.mode != 'RGBA' or sheet.size != (1024, 1024):
            raise ValueError('Expected a 1024x1024 transparent four-cell master')
        body, body_source = register(sheet, *BODY)
        for index, (phase, native) in enumerate(zip(PHASES, native_frames, strict=True)):
            name, grid, size, foot, _ = phase
            flame, flame_source = register(sheet, grid, size, foot)
            scene, window, box = compose(body, flame, native)
            frames.append(scene)
            atlas_left = index * CANVAS[0]
            atlas.paste(scene, (atlas_left, 0))
            atlas_window = (atlas_left + box[0], box[1], atlas_left + box[2], box[3])
            records.append({**WRITER['png'](HERE / f'{index + 1:02}-{name}.png', window, check),
                            'previewPhaseName': name, 'sourceFrameIndex': native['index'],
                            'sourceNativeSize': [native['width'], native['height']],
                            'sourceFrameOffsetRaw': native['frameOffset'],
                            'sourcePixelMode': native['pixelMode'],
                            'sourceEncodedPixelSha256': native['encodedPixelSha256'],
                            'declaredCanvasCropLTRB4x': box, 'atlasNativeWindowLTRB': atlas_window,
                            'flameSource': flame_source})
    atlas_record = WRITER['png'](HERE / 'ambient-atlas.png', atlas, check)
    with Image.open(HERE / 'ambient-atlas.png') as decoded:
        for entry in records:
            with Image.open(ROOT / entry['file']) as standalone:
                if decoded.crop(entry['atlasNativeWindowLTRB']).tobytes() != standalone.tobytes():
                    raise ValueError('Atlas recut differs from a standalone source-framed PNG')

    logical = [frame.resize(LOGICAL_SIZE, RESAMPLE).tobytes() for frame in frames]
    differences = [sum(a != b for a, b in zip(first, second, strict=True))
                   for first, second in zip(logical, (*logical[1:], logical[0]), strict=True)]
    if min(differences) < 120:
        raise ValueError('Original flame phases lose their visual separation at 1x')
    manifest = {
        'schemaVersion': 1, 'elementId': 17027, 'scope': 'offline original flame-prop artwork',
        'source': generation, 'sourceLayout': evidence(LAYOUT), 'motionMetadata': evidence(META),
        'sourceCandidatePath': source['resourcePath'], 'declaredCanvasRaw': LOGICAL_SIZE,
        'sourceMapElemOffsetRaw': layout['mapElemOffsetRaw'], 'footprintCells': layout['footprintCells'],
        'gridAttrRaw': layout['gridAttr'], 'sourceLifeTime': layout['lifeTime'],
        'sourceCanMove': layout['canMove'], 'usedByMaps': layout['usedByMaps'],
        'sourceEncodedFrameAliases': source['repeatedEncodedRasterGroups'],
        'sourceDeclaredDirections': source['dimg']['directions'], 'density': DENSITY,
        'bodySource': body_source, 'offlineBodyFootAnchor4x': BODY[2],
        'sourceRuntimeAnchorVerified': False, 'sourceFrameDurationMs': None,
        'sourceDirectionOrder': None, 'sourceLoopPolicy': None, 'sourceActivation': None,
        'frames': records, 'atlas': atlas_record, 'logicalScaleAdjacentDifferenceBytes': differences,
        'animation': animation(frames, check),
        'terrainPreview': WRITER['png'](HERE / 'terrain-preview.png', preview_board(frames), check),
        'previewInputs': [evidence(path) for _, path in GROUNDS],
        'buildDependencies': [evidence(HELPER), evidence(META)], 'userVisualAccepted': False,
    }
    WRITER['write'](HERE / 'manifest.json', (json.dumps(manifest, ensure_ascii=False, indent=2) + '\n').encode(), check)
    print(f'Three 4x source windows, fixed prop body, 1x phase differences {differences}, atlas and APNG round-trips')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    export(parser.parse_args().check)
