"""Export the original 17024 mask and three ambient flame states."""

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
META = ROOT / 'references/qqtang-map-data/motion-contract/metadata-batches/batch-04/entry-1587-elem24_stand.metadata.json'
LAYOUT = HERE / 'source-layout.json'
MASTER = HERE / 'master-v1.png'
RECEIPT = HERE / 'master-v1.png.generation.json'
BASE = HERE.parent / 'common/pieces/17024-blue-ritual-skull.png'
LANTERN = ROOT / 'assets/ui/spring-festival-v1/ornaments/lantern.png'
GROUND = (('Town stone', HERE.parent / 'town/pieces/3053-stone-floor.png'),
          ('Mine stone', HERE.parent / 'mine/pieces/4003-mine-v1.png'))
RESAMPLE = Image.Resampling.LANCZOS
DENSITY = 4
ANCHORED_BODY = (96, 281)
# Values below are authored preview offsets in the declared 4× canvas.
PHASES = (('low', (1, 0), (134, 68), (88, 152), 380),
          ('mid', (0, 1), (140, 86), (88, 154), 260),
          ('high', (1, 1), (132, 100), (91, 167), 300))


def evidence(path):
    return WRITER['identify'](path, path.read_bytes())


def load_contract():
    data = json.loads(META.read_bytes())
    layout = json.loads(LAYOUT.read_bytes())
    if data['candidateElementIds'] != [17024] or data['resourcePath'] != layout['candidatePath']:
        raise ValueError('The metadata record must describe this candidate prop')
    frames = data['dimg']['frames']
    if (data['dimg']['declaredCanvas'] != [44, 80] or data['dimg']['directions'] != 1
            or len(frames) != len(PHASES) or data['encodedRasterGroupCount'] != len(PHASES)
            or any(row['empty'] for row in frames)):
        raise ValueError('Expected three distinct encoded frame positions in one declared direction')
    canvas = tuple(value * DENSITY for value in data['dimg']['declaredCanvas'])
    return data, layout, frames, canvas


def load_receipt():
    receipt = json.loads(RECEIPT.read_text(encoding='utf-8-sig'))
    master = evidence(MASTER)
    references = [evidence(path) for path in (BASE, LANTERN)]
    if (receipt['sha256'] != master['sha256']
            or receipt['references'] != [record['file'] for record in references]):
        raise ValueError('Generation receipt does not match the artwork or its actual inputs')
    return {**master, 'receipt': evidence(RECEIPT), 'references': references,
            'prompt': evidence(HERE / 'prompt-v1.txt')}


def cut(sheet, grid, size):
    w, h = sheet.width // 2, sheet.height // 2
    x, y = grid[0] * w, grid[1] * h
    cell = sheet.crop((x, y, x + w, y + h))
    alpha = cell.getchannel('A').point(lambda value: value if value >= 14 else 0)
    box = alpha.getbbox()
    if not box or min(box[0], box[1], w - box[2], h - box[3]) < 18:
        raise ValueError(f'Missing complete, independently padded artwork at {grid}')
    cell.putalpha(alpha)
    layer = cell.crop(box)
    scale = min(size[0] / layer.width, size[1] / layer.height)
    layer = layer.resize((round(layer.width * scale), round(layer.height * scale)), RESAMPLE)
    details = {'sourceCellLTRB': (x, y, x + w, y + h), 'sourceInkBoundsInCell': box,
               'layerSizePx': layer.size}
    return layer, details


def at_anchor(layer, canvas, anchor):
    x, y = anchor
    framed = Image.new('RGBA', canvas)
    framed.paste(layer, (x - layer.width // 2, y - layer.height))
    if framed.getchannel('A').histogram()[14:] != layer.getchannel('A').histogram()[14:]:
        raise ValueError('Preview registration clips authored pixels')
    return framed


def box_in_canvas(row):
    x, y = row['frameOffset']
    return tuple(value * DENSITY for value in (x, y, x + row['width'], y + row['height']))


def check_core(core, frame):
    selection = core.getchannel('A').point(lambda value: 255 if value == 255 else 0)
    difference = ImageChops.difference(frame.convert('RGB'), core.convert('RGB'))
    unchanged = Image.new('RGB', core.size)
    unchanged.paste(difference, mask=selection)
    if selection.getbbox() is None or unchanged.getbbox() is not None:
        raise ValueError('The solid bronze prop shifts or changes color between flame states')


def diagnostic(frames):
    board = Image.new('RGBA', (674, 468), '#28473e')
    labels = ImageDraw.Draw(board)
    font = ImageFont.load_default(size=13)
    for (name, _grid, _size, _point, _ms), x in zip(PHASES, (154, 344, 534), strict=True):
        labels.text((x, 16), name.title(), font=font, fill='#f2e4c4', anchor='mm')
    backgrounds = []
    for name, path in GROUND:
        with Image.open(path) as img:
            backgrounds.append((name, img.convert('RGBA')))
    for row, (name, ground) in enumerate(backgrounds):
        for tile, top in ((64, 28 + row * 221), (40, 162 + row * 221)):
            labels.text((10, top + 35), f'{name} {tile}px', font=font, fill='#f2e4c4')
            size = (round(44 * tile / 40), round(80 * tile / 40))
            for frame, x in zip(frames, (154, 344, 534), strict=True):
                left = x - size[0] // 2
                background = ground.resize((size[0], size[1]), RESAMPLE)
                board.alpha_composite(background, (left, top))
                board.alpha_composite(frame.resize(size, RESAMPLE), (left, top))
    return board.convert('RGB')


def animation(frames, check):
    durations = tuple(row[-1] for row in PHASES)
    stream = BytesIO()
    frames[0].save(stream, 'PNG', save_all=True, append_images=frames[1:],
                   loop=0, duration=durations, disposal=0, blend=0)
    binary = stream.getvalue()
    with Image.open(BytesIO(binary)) as decoded:
        if decoded.n_frames != len(frames) or decoded.info.get('loop') != 0:
            raise ValueError('Ambient animation requires one independently painted frame per phase')
        for index, (frame, duration) in enumerate(zip(frames, durations, strict=True)):
            decoded.seek(index)
            if decoded.tobytes() != frame.tobytes() or decoded.info.get('duration') != duration:
                raise ValueError('Preview pixels or timings differ')
    return {**WRITER['write'](HERE / 'ambient-preview.apng', binary, check),
            'previewFrameDurationsMs': durations}


def export(check):
    contract, layout, native_frames, canvas = load_contract()
    source = load_receipt()
    atlas = Image.new('RGBA', (canvas[0] * len(PHASES), canvas[1]))
    frames, records = [], []
    with Image.open(MASTER) as sheet:
        if sheet.mode != 'RGBA' or sheet.width != sheet.height or sheet.width % 2:
            raise ValueError('Expected a square four-cell transparent master')
        body, body_source = cut(sheet, (0, 0), (132, 177))
        core = at_anchor(body, canvas, ANCHORED_BODY)
        for index, ((name, grid, size, anchor, _), native) in enumerate(zip(PHASES, native_frames, strict=True)):
            flame, flame_source = cut(sheet, grid, size)
            aligned = at_anchor(flame, canvas, anchor)
            aligned.alpha_composite(core)
            check_core(core, aligned)
            box = box_in_canvas(native)
            trimmed = aligned.crop(box)
            alpha = trimmed.getchannel('A')
            ink = alpha.getbbox()
            if (not ink or min(ink[0], ink[1], trimmed.width - ink[2], trimmed.height - ink[3]) < 2
                    or alpha.histogram()[14:] != aligned.getchannel('A').histogram()[14:]):
                raise ValueError(f'Authored phase does not fit complete source frame window: {name}')
            frames.append(aligned)
            x = index * canvas[0]
            atlas.paste(aligned, (x, 0))
            records.append({**WRITER['png'](HERE / f'0{index + 1}-{name}.png', trimmed, check),
                            'previewPhaseName': name, 'sourceFrameIndex': native['index'],
                            'sourceNativeSize': [native['width'], native['height']],
                            'sourceFrameOffsetRaw': native['frameOffset'],
                            'sourcePixelMode': native['pixelMode'], 'flameSource': flame_source,
                            'declaredCanvasCropLTRB4x': box})
    atlas_path = HERE / 'ambient-atlas.png'
    atlas_record = WRITER['png'](atlas_path, atlas, check)
    with Image.open(atlas_path) as decoded:
        for index, (frame, entry) in enumerate(zip(frames, records, strict=True)):
            x, y, r, b = entry['declaredCanvasCropLTRB4x']
            atlas_bounds = (x + index * canvas[0], y, r + index * canvas[0], b)
            if decoded.crop(atlas_bounds).tobytes() != frame.crop((x, y, r, b)).tobytes():
                raise ValueError('Atlas recut differs from its exact native window')
            entry['atlasNativeWindowLTRB'] = atlas_bounds
    differences = [sum(a != b for a, b in zip(left.resize((44, 80), RESAMPLE).tobytes(),
                                              right.resize((44, 80), RESAMPLE).tobytes(), strict=True))
                   for left, right in zip(frames, [*frames[1:], frames[0]], strict=True)]
    if min(differences) < 35:
        raise ValueError('The three flame states converge at logical scale')
    info = {'schemaVersion': 1, 'elementId': 17024, 'scope': 'original ambient map art',
            'source': source, 'sourceLayout': evidence(LAYOUT), 'motionMetadata': evidence(META),
            'sourceCandidatePath': contract['resourcePath'], 'declaredCanvasRaw': contract['dimg']['declaredCanvas'],
            'sourceMapElemOffsetRaw': layout['mapElemOffsetRaw'], 'footprintCells': layout['footprintCells'],
            'gridAttrRaw': layout['gridAttr'], 'sourceLifeTime': layout['lifeTime'], 'sourceCanMove': layout['canMove'],
            'usedByMaps': layout['usedByMaps'], 'density': DENSITY, 'bodySource': body_source,
            'offlineBodyFootAnchor4x': ANCHORED_BODY, 'sourceRuntimeAnchorVerified': False,
            'sourceFrameDurationMs': None, 'sourceDirectionOrder': None, 'sourceLoopPolicy': None,
            'frames': records, 'atlas': atlas_record, 'logicalScaleAdjacentDifferenceBytes': differences,
            'animation': animation(frames, check),
            'terrainPreview': WRITER['png'](HERE / 'terrain-preview.png', diagnostic(frames), check),
            'previewInputs': [evidence(path) for _, path in GROUND],
            'buildDependencies': [evidence(HELPER), evidence(META)], 'userVisualAccepted': False}
    WRITER['write'](HERE / 'manifest.json', (json.dumps(info, ensure_ascii=False, indent=2) + '\n').encode(), check)
    print(f'Three exact 4× native windows and raw offsets, stable bronze core, logical phase differences {differences}, exact atlas and APNG')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    export(parser.parse_args().check)
