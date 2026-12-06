"""Export and replay three original cyan seal variants across four source positions."""

import argparse
from io import BytesIO
import json
from pathlib import Path
import runpy

from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageOps


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
HELPER = ROOT / 'assets/effects/spring-bubble-break-v1/prepare.py'
WRITER = runpy.run_path(str(HELPER))
META = ROOT / 'references/qqtang-map-data/motion-contract/metadata-batches/batch-05/entry-1592-elem29_stand.metadata.json'
LAYOUT = HERE / 'source-layout.json'
MASTER = HERE / 'master-v1.png'
RECEIPT = HERE / 'master-v1.png.generation.json'
SEAL = HERE.parent / 'common/pieces/17029-cyan-five-point-seal.png'
GOLD = HERE.parent / 'spring-festival-mountain-strength-seal-v1/strength-seal-resting.png'
BACKGROUNDS = (('Field grass', HERE.parent / 'field/pieces/6001-field-v1.png'),
               ('Bun moss', HERE.parent / 'bun/pieces/8028-moss-ground.png'))
DENSITY = 4
RESAMPLE = Image.Resampling.LANCZOS
PHASES = (('broad', (0, 0), 196), ('mid', (1, 0), 181), ('quiet', (0, 1), 157))
DURATIONS = (360, 200, 260, 200)


def evidence(path):
    return WRITER['identify'](path, path.read_bytes())


def load_metadata():
    metadata = json.loads(META.read_bytes())
    source = metadata['dimg']
    layout = json.loads(LAYOUT.read_bytes())
    if (metadata['candidateElementIds'] != [17029] or source['directions'] != 1
            or source['declaredCanvas'] != [52, 52] or layout['candidatePath'] != metadata['resourcePath']):
        raise ValueError('Unexpected map prop source metadata')
    order = {index: group['representativeFrameIndex'] for group in metadata['sameRasterAndOffsetGroups']
             for index in group['frameIndices']}
    if order != {0: 0, 1: 1, 2: 2, 3: 1}:
        raise ValueError('The four source positions must retain the exact 3→1 alias')
    rows = source['frames']
    if len(rows) != len(order) or any(row['empty'] for row in rows):
        raise ValueError('Unexpected source slots')
    reference, alias = rows[1], rows[3]
    fields = ('encodedPixelSha256', 'pixelMode', 'width', 'height', 'frameOffset')
    if any(reference[field] != alias[field] for field in fields):
        raise ValueError('Source positions 1 and 3 fail identity or placement validation')
    return metadata, layout, rows, order


def load_receipt():
    receipt = json.loads(RECEIPT.read_text(encoding='utf-8-sig'))
    record = evidence(MASTER)
    references = [evidence(path) for path in (SEAL, GOLD)]
    if (receipt['sha256'] != record['sha256']
            or receipt['references'] != [ref['file'] for ref in references]):
        raise ValueError('Master or actual images fail generation receipt verification')
    return {**record, 'receipt': evidence(RECEIPT), 'references': references,
            'prompt': evidence(HERE / 'prompt-v1.txt')}


def size_and_center(row):
    w, h = row['width'], row['height']
    x, y = row['frameOffset']
    return (w * DENSITY, h * DENSITY), ((2*x+w) * DENSITY//2, (2*y+h) * DENSITY//2)


def isolate(sheet, grid, diameter):
    width, height = sheet.width // 2, sheet.height // 2
    x, y = grid[0] * width, grid[1] * height
    cell = sheet.crop((x, y, x + width, y + height))
    alpha = cell.getchannel('A').point(lambda value: value if value >= 14 else 0)
    box = alpha.getbbox()
    if not box or min(box[0], box[1], width-box[2], height-box[3]) < 18:
        raise ValueError(f'Painted accent is missing or clipped at {grid}')
    cell.putalpha(alpha)
    patch = cell.crop(box)
    patch.thumbnail((diameter, diameter), RESAMPLE)
    return patch, {'sourceCellLTRB': (x, y, x + width, y + height), 'sourceVisibleBoundsInCell': box,
                   'targetAccentSizePx': patch.size}


def stamp(target, layer):
    target.alpha_composite(layer, ((target.width - layer.width)//2, (target.height - layer.height)//2))


def thumb_comparison(frames, core):
    board = Image.new('RGBA', (720, 334), '#26473d')
    labels = ImageDraw.Draw(board)
    font = ImageFont.load_default(size=13)
    for col, name in enumerate(('Original core', 'Slot 0', 'Slot 1 / 3', 'Slot 2')):
        labels.text((151 + 155 * col, 16), name, font=font, fill='#f2e4c6', anchor='mm')
    display_rows = ((64, 28), (40, 119), (64, 181), (40, 272))
    for row, (tile, top) in enumerate(display_rows):
        name, path = BACKGROUNDS[row//2]
        with Image.open(path) as source:
            square = ImageOps.fit(source.convert('RGBA'), (tile, tile), method=RESAMPLE)
        # Show the 52px extent around a centered 40px tile as context.
        canvas = round(52 * tile / 40)
        ground = Image.new('RGBA', (tile*2, tile*2))
        for x, y in ((0, 0), (0, tile), (tile, 0), (tile, tile)):
            ground.paste(square, (x, y))
        inset = (tile*2 - canvas)//2
        ground = ground.crop((inset, inset, inset + canvas, inset + canvas))
        labels.text((9, top + 20), f'{name} {tile}px', font=font, fill='#f2e4c6')
        for col, frame in enumerate((core, *frames)):
            center = 151 + 155 * col
            left = center - canvas//2
            board.alpha_composite(ground, (left, top))
            board.alpha_composite(frame.resize((canvas, canvas), RESAMPLE), (left, top))
    return board.convert('RGB')


def compare(left, right):
    channels = [band.tobytes() for band in ImageChops.difference(left, right).split()]
    return sum(any(pixel) for pixel in zip(*channels, strict=True))


def animation(frames, check):
    buffer = BytesIO()
    frames[0].save(buffer, 'PNG', save_all=True, append_images=frames[1:], loop=0,
                   duration=DURATIONS, disposal=0, blend=0)
    data = buffer.getvalue()
    with Image.open(BytesIO(data)) as decoded:
        if decoded.n_frames != len(frames) or decoded.info.get('loop') != 0:
            raise ValueError('Loop missed a source slot')
        for index, (frame, duration) in enumerate(zip(frames, DURATIONS, strict=True)):
            decoded.seek(index)
            if decoded.tobytes() != frame.tobytes() or decoded.info['duration'] != duration:
                raise ValueError('APNG replay changed the order, pixels, or timing')
    return {**WRITER['write'](HERE / 'seal-preview.apng', data, check), 'previewFrameDurationsMs': DURATIONS}


def export(check):
    metadata, layout, native, alias = load_metadata()
    source = load_receipt()
    wide = metadata['dimg']['declaredCanvas'][0] * DENSITY
    canvas = (wide, wide)
    atlas = Image.new('RGBA', (wide * len(PHASES), wide))
    unique_records, frames = [], []
    centers = {size_and_center(row)[1] for row in native}
    if centers != {(84, 80)}:
        raise ValueError('Native width and raw offsets no longer share one preview center')
    with Image.open(SEAL) as base, Image.open(MASTER) as sheet:
        if sheet.mode != 'RGBA' or sheet.width != sheet.height or sheet.width % 2 or base.mode != 'RGBA':
            raise ValueError('Expected true-alpha production art and an even 2×2 master')
        core = base.resize((143, 143), RESAMPLE)
        core_frame = Image.new('RGBA', canvas)
        stamp(core_frame, core)
        for index, (name, grid, diameter) in enumerate(PHASES):
            accent, placement = isolate(sheet, grid, diameter)
            size, _ = size_and_center(native[index])
            output = Image.new('RGBA', size)
            stamp(output, accent)
            stamp(output, core)
            ink = output.getchannel('A').getbbox()
            if not ink or min(ink[0], ink[1], size[0]-ink[2], size[1]-ink[3]) < 3:
                raise ValueError(f'Phase {name} does not fit its exact native extent')
            window = ((wide - size[0])//2, (wide - size[1])//2)
            frame = Image.new('RGBA', canvas)
            frame.paste(output, window)
            opaque = core_frame.getchannel('A').point(lambda value: 255 if value == 255 else 0)
            delta = ImageChops.difference(frame.convert('RGB'), core_frame.convert('RGB'))
            preserved = Image.new('RGB', canvas)
            preserved.paste(delta, mask=opaque)
            if preserved.getbbox() is not None:
                raise ValueError('The opaque original five-point seal changed between positions')
            frames.append(frame)
            rect = (index * wide + window[0], window[1],
                    index*wide + window[0] + size[0], window[1] + size[1])
            atlas.paste(frame, (index * wide, 0))
            unique_records.append({**WRITER['png'](HERE / f'0{index}-{name}.png', output, check),
                                   'atlasNativeWindowLTRB': rect, 'sourcePhase': placement})
    atlas_path = HERE / 'seal-atlas.png'
    atlas_record = WRITER['png'](atlas_path, atlas, check)
    with Image.open(atlas_path) as decoded:
        for entry in unique_records:
            with Image.open(ROOT / entry['file']) as frame:
                if decoded.crop(entry['atlasNativeWindowLTRB']).tobytes() != frame.tobytes():
                    raise ValueError('Atlas recut differs from standalone native window')
    logical = [frame.resize((52, 52), RESAMPLE) for frame in frames]
    difference = [compare(logical[i], logical[j]) for i, j in ((0, 1), (1, 2), (2, 0))]
    if min(difference) < 15:
        raise ValueError('Painted phase edges are too similar at logical size')
    positions = []
    for row in native:
        index = row['index']
        target = alias[index]
        positions.append({'sourceFrameIndex': index, 'aliasOf': None if target == index else target,
                          'sourceFrameOffsetRaw': row['frameOffset'], 'sourcePixelMode': row['pixelMode'],
                          'sourceNativeSize': [row['width'], row['height']], 'export': unique_records[target]})
    manifest = {'schemaVersion': 1, 'elementId': 17029, 'source': source,
                'sourceLayout': evidence(LAYOUT), 'motionMetadata': evidence(META),
                'sourceCandidatePath': metadata['resourcePath'], 'footprintCells': layout['footprintCells'],
                'sourceMapElemOffsetRaw': layout['mapElemOffsetRaw'], 'gridAttrRaw': layout['gridAttr'],
                'sourceLifeTime': layout['lifeTime'], 'sourceCanMove': layout['canMove'],
                'usedByMaps': layout['usedByMaps'], 'declaredCanvasRaw': metadata['dimg']['declaredCanvas'],
                'sourceOriginOfPreviewCanvasRaw': native[0]['frameOffset'],
                'authoredCommonCenterInRelativeLayoutRaw': (21, 20), 'nativeRuntimeAnchorVerified': False,
                'sourceFrameDurationMs': None, 'sourceDirectionOrder': None, 'sourceLoopPolicy': None,
                'density': DENSITY, 'positions': positions, 'atlas': atlas_record,
                'logicalScalePairwiseDifferencePixels': difference,
                'animation': animation([frames[alias[i]] for i in range(len(native))], check),
                'terrainPreview': WRITER['png'](HERE / 'scale-preview.png', thumb_comparison(frames, core_frame), check),
                'previewInputs': [evidence(path) for _, path in BACKGROUNDS],
                'buildDependencies': [evidence(HELPER), evidence(META)], 'userVisualAccepted': False}
    WRITER['write'](HERE / 'manifest.json', (json.dumps(manifest, ensure_ascii=False, indent=2) + '\n').encode(), check)
    print(f'Three unique native windows across four positions, slot 3 exact alias of 1; logical phase differences {difference}; exact atlas and APNG')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    export(parser.parse_args().check)
