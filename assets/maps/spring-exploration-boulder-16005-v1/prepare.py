"""Export the original exploration boulder's four evidenced frame windows."""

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
METADATA = ROOT / 'references/qqtang-map-data/motion-contract/metadata-batches/batch-04/entry-1794-elem5_stand.metadata.json'
CONTEXT = HERE.parent / 'exploration/animation-candidates/16005/source-context.json'
LAYOUT = HERE / 'source-layout.json'
MASTER = HERE / 'master-v1.png'
RECEIPT = HERE / 'master-v1.png.generation.json'
STONE = HERE.parent / 'exploration/pieces/16005-exploration-v1.png'
SOIL = HERE.parent / 'exploration/pieces/16010-exploration-v1.png'
LAWN = HERE.parent / 'field/pieces/6001-field-v1.png'
DENSITY = 4
RESAMPLE = Image.Resampling.LANCZOS
NATIVE = ((42, 41, 11, 6), (56, 41, 3, 7), (59, 43, 1, 6), (59, 41, 0, 9))
PREVIEW_DURATIONS = (400, 320, 320, 320)
PREVIEW_CENTER_X = 32
PREVIEW_BASE_Y = 47


def evidence(path):
    return WRITER['identify'](path, path.read_bytes())


def contract():
    metadata = json.loads(METADATA.read_bytes())
    dimg = metadata['dimg']
    context = json.loads(CONTEXT.read_bytes())
    layout = json.loads(LAYOUT.read_bytes())
    rows = dimg['frames']
    native = tuple((row['width'], row['height'], *row['frameOffset']) for row in rows)
    source_offsets_match = all(
        slot['sourceFrameSize'] == [row['width'], row['height']]
        and slot['sourceFrameOffset'] == row['frameOffset']
        and slot['exactVisibleAliasOfFrameIndex'] is None
        and not slot['structuralEmpty']
        for slot, row in zip(context['sourceFrames'], rows, strict=True)
    )
    if (metadata['candidateElementIds'] != [16005] or context['elementId'] != 16005
            or layout['elementId'] != 16005 or layout['candidatePath'] != metadata['resourcePath']
            or dimg['declaredCanvas'] != [60, 50] or dimg['directions'] != 1 or native != NATIVE
            or any(row['empty'] for row in rows) or not source_offsets_match):
        raise ValueError('The four independent source windows could no longer be verified')
    if (context['combinedRenderOrigin'] is not None or context['nativeStateSemantics'] is not None
            or any(value is not None for value in metadata['semantics'].values())
            or layout['usedByMapCount'] != 0 or layout['usedByMaps'] != [] or not layout['referenceOnly']
            or layout['footprintCells'] != [1, 1] or layout['gridAttr'] != [0]
            or layout['mapElemOffsetRaw'] != [1, 0]):
        raise ValueError('The extracted art-only map contract has changed')
    if context['currentOwnMaster']['sha256'] != evidence(STONE)['sha256']:
        raise ValueError('The first frame must use the already recorded original project asset')
    return dimg, rows, layout


def source_record():
    receipt = json.loads(RECEIPT.read_text(encoding='utf-8-sig'))
    record = evidence(MASTER)
    references = [evidence(path) for path in (STONE, SOIL)]
    if receipt['sha256'] != record['sha256'] or receipt['references'] != [ref['file'] for ref in references]:
        raise ValueError('The generated master or actual source reference paths have changed')
    return {**record, 'receipt': evidence(RECEIPT), 'references': references,
            'prompt': evidence(HERE / 'prompt-v1.txt')}


def isolate(sheet, grid, row):
    edge = sheet.width // 2
    left, top = grid[0] * edge, grid[1] * edge
    rect = (left, top, left + edge, top + edge)
    cell = sheet.crop(rect)
    alpha = cell.getchannel('A').point(lambda value: value if value >= 13 else 0)
    bounds = alpha.getbbox()
    if not bounds or min(bounds[0], bounds[1], edge-bounds[2], edge-bounds[3]) < 16:
        raise ValueError(f'Incomplete or clipped generated boulder at {grid}')
    cell.putalpha(alpha)
    patch = cell.crop(bounds)
    width, height = row['width'] * DENSITY, row['height'] * DENSITY
    raw_x, raw_y = row['frameOffset']
    baseline = min(height - 4, (PREVIEW_BASE_Y - raw_y) * DENSITY)
    patch.thumbnail((width - 12, baseline - 8), RESAMPLE)
    target_x = (PREVIEW_CENTER_X - raw_x) * DENSITY - patch.width // 2
    x = min(width - patch.width - 4, max(4, target_x))
    y = baseline - patch.height
    image = Image.new('RGBA', (width, height))
    image.paste(patch, (x, y))
    return image, {'sourceCellLTRB': rect, 'sourceInkBoundsLTRB': bounds,
                   'artPlacementInExportXY': (x, y), 'resampledPatchSize': patch.size}


def difference(a, b):
    channels = [band.tobytes() for band in ImageChops.difference(a, b).split()]
    return sum(any(pixel) for pixel in zip(*channels, strict=True))


def playback(frames, check):
    buffer = BytesIO()
    frames[0].save(buffer, 'PNG', save_all=True, append_images=frames[1:], loop=1,
                   duration=PREVIEW_DURATIONS, disposal=0, blend=0)
    data = buffer.getvalue()
    with Image.open(BytesIO(data)) as decoded:
        if decoded.n_frames != len(frames) or decoded.info['loop'] != 1:
            raise ValueError('The APNG must play each source position once')
        for index, (frame, timing) in enumerate(zip(frames, PREVIEW_DURATIONS, strict=True)):
            decoded.seek(index)
            if decoded.tobytes() != frame.tobytes() or decoded.info['duration'] != timing:
                raise ValueError(f'The offline playback changed frame {index}')
    return WRITER['write'](HERE / 'boulder-preview.apng', data, check)


def contact(frames):
    board = Image.new('RGBA', (682, 355), '#24473d')
    draw = ImageDraw.Draw(board)
    font = ImageFont.load_default(size=13)
    for index, name in enumerate(('0  Existing boulder', '1  Original variation', '2  Original variation', '3  Original variation')):
        draw.text((151 + 148 * index, 13), name, font=font, fill='#faebc9', anchor='mm')
    for surface_name, path, tile, y in (('Soil 64 px', SOIL, 64, 32), ('Field 64 px', LAWN, 64, 140),
                                        ('Field 40 px', LAWN, 40, 250)):
        width, height = round(60 * tile / 40), round(50 * tile / 40)
        with Image.open(path) as surface:
            texture = ImageOps.fit(surface.convert('RGBA'), (tile, tile), method=RESAMPLE)
        ground = Image.new('RGBA', (2*tile, 2*tile))
        for x, yy in ((0, 0), (0, tile), (tile, 0), (tile, tile)):
            ground.paste(texture, (x, yy))
        background = ImageOps.fit(ground, (width, height), method=RESAMPLE)
        draw.text((8, y + 24), surface_name, font=font, fill='#faebc9')
        for index, frame in enumerate(frames):
            composed = background.copy()
            composed.alpha_composite(frame.resize((width, height), RESAMPLE))
            board.alpha_composite(composed, (151 + 148 * index - width // 2, y))
    return board.convert('RGB')


def export(check):
    dimg, native, layout = contract()
    provenance = source_record()
    canvas = tuple(value * DENSITY for value in dimg['declaredCanvas'])
    atlas = Image.new('RGBA', (canvas[0] * len(native), canvas[1]))
    positions, preview_frames = [], []
    with Image.open(STONE) as stone, Image.open(MASTER) as sheet:
        if stone.mode != 'RGBA' or sheet.mode != 'RGBA' or sheet.size != (1024, 1024):
            raise ValueError('The existing stone and 1024×1024 master must have true alpha')
        if sheet.getchannel('A').crop((512, 512, 1024, 1024)).getextrema()[1] >= 13:
            raise ValueError('The fourth quadrant of the master must stay empty')
        for index, row in enumerate(native):
            shape = (row['width'] * DENSITY, row['height'] * DENSITY)
            if index == 0:
                image, paint = stone.copy(), {'originalProjectSprite': evidence(STONE), 'resampled': False}
            else:
                image, paint = isolate(sheet, ((index-1) % 2, (index-1) // 2), row)
            alpha = image.getchannel('A')
            bounds = alpha.getbbox()
            if image.size != shape or alpha.getextrema() != (0, 255) or not bounds:
                raise ValueError(f'Frame {index} does not exactly match its 4× native frame extent')
            if index and min(bounds[0], bounds[1], shape[0]-bounds[2], shape[1]-bounds[3]) < 2:
                raise ValueError(f'Repaint {index} has art clipped at the transparent window')
            x, y = (value * DENSITY for value in row['frameOffset'])
            canvas_image = Image.new('RGBA', canvas)
            canvas_image.paste(image, (x, y))
            preview_frames.append(canvas_image)
            offset = index * canvas[0]
            atlas.paste(canvas_image, (offset, 0))
            positions.append({'sourceFrameIndex': index, 'sourceFrameOffsetRaw': row['frameOffset'],
                              'sourceNativeSize': [row['width'], row['height']], 'sourcePixelMode': row['pixelMode'],
                              'atlasNativeWindowLTRB': (offset+x, y, offset+x+shape[0], y+shape[1]), 'paint': paint,
                              **WRITER['png'](HERE / f'{index:02d}-boulder.png', image, check)})
    with Image.open(STONE) as original, Image.open(HERE / '00-boulder.png') as copied:
        if copied.tobytes() != original.tobytes():
            raise ValueError('The first image differs from the existing original project sprite')
    atlas_path = HERE / 'boulder-atlas.png'
    atlas_record = WRITER['png'](atlas_path, atlas, check)
    with Image.open(atlas_path) as atlas_image:
        for entry in positions:
            with Image.open(ROOT / entry['file']) as output:
                if atlas_image.crop(entry['atlasNativeWindowLTRB']).tobytes() != output.tobytes():
                    raise ValueError('Atlas re-cut differs from the exact native frame window')
    logical = [frame.resize(tuple(dimg['declaredCanvas']), RESAMPLE) for frame in preview_frames]
    differences = [difference(logical[i], logical[j]) for i in range(len(logical)) for j in range(i)]
    if min(differences) < 20:
        raise ValueError('Two original positions are indistinct at native scale')
    manifest = {'schemaVersion': 1, 'elementId': 16005, 'source': provenance,
                'sourceLayout': evidence(LAYOUT), 'sourceMetadata': evidence(METADATA),
                'sourceContext': evidence(CONTEXT), 'sourceCandidatePath': layout['candidatePath'],
                'footprintCells': layout['footprintCells'], 'gridAttrRaw': layout['gridAttr'],
                'sourceMapElemOffsetRaw': layout['mapElemOffsetRaw'], 'sourceLifeTimeRaw': layout['lifeTime'],
                'sourceCanMoveRaw': layout['canMove'], 'usedByMaps': layout['usedByMaps'],
                'sourceDeclaredCanvasRaw': dimg['declaredCanvas'], 'nativePlaybackVerified': False,
                'sourceDirectionOrder': None, 'sourceFrameDurationMs': None, 'sourceLoopPolicy': None,
                'sourceStateSemantics': None, 'combinedRenderOrigin': None, 'density': DENSITY,
                'previewRegistration': {'stoneCenterRawX': PREVIEW_CENTER_X, 'baseRawY': PREVIEW_BASE_Y},
                'positions': positions, 'atlas': atlas_record, 'logicalDifferences': differences,
                'preview': playback(preview_frames, check), 'previewFrameDurationsMs': PREVIEW_DURATIONS,
                'contactPreview': WRITER['png'](HERE / 'scale-preview.png', contact(preview_frames), check),
                'buildDependencies': [evidence(HELPER), evidence(METADATA), evidence(CONTEXT), evidence(LAWN)],
                'userVisualAccepted': False}
    WRITER['write'](HERE / 'manifest.json', (json.dumps(manifest, ensure_ascii=False, indent=2) + '\n').encode(), check)
    print(f'Four exact 4× native windows, original first frame, exact atlas/APNG, logical differences {differences}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    export(parser.parse_args().check)
