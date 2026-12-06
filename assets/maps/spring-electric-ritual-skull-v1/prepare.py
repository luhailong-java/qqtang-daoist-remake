"""Export three original electric altar states in the retained map prop windows."""

import argparse
from io import BytesIO
import json
from pathlib import Path
import runpy

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TOOLS = HERE.parent / 'spring-blue-ritual-brazier-v1/prepare.py'
ART = runpy.run_path(str(TOOLS))
WRITER = ART['WRITER']
META = ROOT / 'references/qqtang-map-data/motion-contract/metadata-batches/batch-05/entry-1591-elem28_stand.metadata.json'
LAYOUT = HERE / 'source-layout.json'
MASTER = HERE / 'master-v1.png'
RECEIPT = HERE / 'master-v1.png.generation.json'
INPUTS = (HERE.parent / 'common/pieces/17028-electric-ritual-skull.png', ART['LANTERN'])
PHASES = (
    ('paired', (1, 0), (135, 76), (92, 190), 370),
    ('branching', (0, 1), (144, 99), (92, 199), 230),
    ('surge', (1, 1), (142, 115), (92, 218), 280),
)


def make_preview(frames, check):
    durations = [phase[-1] for phase in PHASES]
    encoded = BytesIO()
    frames[0].save(encoded, 'PNG', save_all=True, append_images=frames[1:],
                   duration=durations, loop=0, disposal=0, blend=0)
    data = encoded.getvalue()
    with Image.open(BytesIO(data)) as animation:
        if animation.n_frames != len(frames) or animation.info.get('loop') != 0:
            raise ValueError('The preview requires all electric phases')
        for i, (frame, duration) in enumerate(zip(frames, durations, strict=True)):
            animation.seek(i)
            if animation.tobytes() != frame.tobytes() or animation.info.get('duration') != duration:
                raise ValueError('An electric preview frame or hold time changed')
    return {**WRITER['write'](HERE / 'ambient-preview.apng', data, check),
            'previewFrameDurationsMs': durations}


def terrain_preview(frames):
    board = Image.new('RGBA', (530, 434), '#253a36')
    labels = ImageDraw.Draw(board)
    for i, phase in enumerate(PHASES):
        labels.text((172 + i * 128, 12), phase[0].title(), fill='#f2e4c4', anchor='mt')
    for i, (name, source) in enumerate(ART['GROUND']):
        with Image.open(source) as raster:
            ground = raster.convert('RGBA')
        for tile, top in ((64, 24 + i * 194), (40, 151 + i * 194)):
            labels.text((8, top + 28), f'{name} {tile}px', fill='#f2e4c4')
            size = (round(44 * tile / 40), 2 * tile)
            for j, frame in enumerate(frames):
                at = (172 + j * 128 - size[0] // 2, top)
                board.alpha_composite(ground.resize(size, ART['RESAMPLE']), at)
                board.alpha_composite(frame.resize(size, ART['RESAMPLE']), at)
    return board.convert('RGB')


def export(check):
    evidence = ART['evidence']
    layout = json.loads(LAYOUT.read_bytes())
    meta = json.loads(META.read_bytes())
    dimg = meta['dimg']
    source_frames = dimg['frames']
    extents = [(r['width'], r['height'], *r['frameOffset']) for r in source_frames]
    if (meta['candidateElementIds'] != [17028] or layout['elementId'] != 17028
            or meta['resourcePath'] != layout['candidatePath']
            or dimg['declaredCanvas'] != [44, 80] or dimg['directions'] != 1
            or extents != [(42, 55, 2, 17), (42, 56, 1, 15), (38, 59, 4, 15)]
            or meta['encodedRasterGroupCount'] != 3 or any(row['empty'] for row in source_frames)):
        raise ValueError('Unexpected 17028 map metadata')

    source = evidence(MASTER)
    refs = [evidence(path) for path in INPUTS]
    receipt = json.loads(RECEIPT.read_bytes())
    if (receipt['sha256'] != source['sha256'] or receipt['output_path'] != source['file']
            or receipt['references'] != [r['file'] for r in refs]):
        raise ValueError('Generation receipt does not match the original art and its inputs')

    canvas = (176, 320)
    atlas = Image.new('RGBA', (canvas[0] * len(PHASES), canvas[1]))
    frames, records = [], []
    with Image.open(MASTER) as master:
        if master.mode != 'RGBA' or master.width != master.height or master.width % 2:
            raise ValueError('Expected a square four-cell transparent master')
        body, body_source = ART['cut'](master, (0, 0), (122, 194))
        body_anchor = (92, 277)
        core = ART['at_anchor'](body, canvas, body_anchor)
        for i, ((name, grid, size, anchor, _), row) in enumerate(zip(PHASES, source_frames, strict=True)):
            arc, arc_source = ART['cut'](master, grid, size)
            display = ART['at_anchor'](arc, canvas, anchor)
            display.alpha_composite(core)
            ART['check_core'](core, display)
            box = ART['box_in_canvas'](row)
            frame = display.crop(box)
            alpha = frame.getchannel('A')
            left, top, right, bottom = alpha.getbbox()
            if (min(left, top, frame.width - right, frame.height - bottom) < 2
                    or alpha.histogram()[1:] != display.getchannel('A').histogram()[1:]):
                raise ValueError(f'Authored electric phase was clipped: {name}')
            frames.append(display)
            atlas_x = i * canvas[0]
            atlas.paste(display, (atlas_x, 0))
            records.append({
                **WRITER['png'](HERE / f'{i:02d}-{name}.png', frame, check),
                'previewPhaseName': name, 'sourceFrameIndex': row['index'],
                'sourceFrameOffsetRaw': row['frameOffset'],
                'sourceNativeSize': [row['width'], row['height']],
                'sourcePixelMode': row['pixelMode'], 'arcSource': arc_source,
                'atlasNativeWindowLTRB': [box[0] + atlas_x, box[1], box[2] + atlas_x, box[3]],
            })

    atlas_path = HERE / 'ambient-atlas.png'
    atlas_record = WRITER['png'](atlas_path, atlas, check)
    with Image.open(atlas_path) as decoded:
        for entry in records:
            with Image.open(ROOT / entry['file']) as frame:
                if decoded.crop(entry['atlasNativeWindowLTRB']).tobytes() != frame.tobytes():
                    raise ValueError('Atlas recut differs from the released window')
    logical = [f.resize((44, 80), ART['RESAMPLE']).tobytes() for f in frames]
    differences = [sum(a != b for a, b in zip(l, r, strict=True))
                   for l, r in zip(logical, logical[1:] + logical[:1], strict=True)]
    if min(differences) < 35:
        raise ValueError('The electric phases converge at native resolution')

    inputs = [evidence(path) for _, path in ART['GROUND']]
    manifest = {
        'schemaVersion': 1, 'elementId': 17028, 'scope': 'Original electric ambient map art',
        'source': {**source, 'receipt': evidence(RECEIPT), 'prompt': evidence(HERE / 'prompt-v1.txt'),
                   'references': refs, 'bodySource': body_source},
        'sourceLayout': evidence(LAYOUT), 'motionMetadata': evidence(META),
        'sourceCandidatePath': meta['resourcePath'], 'declaredCanvasRaw': dimg['declaredCanvas'],
        'sourceMapElemOffsetRaw': layout['mapElemOffsetRaw'], 'footprintCells': layout['footprintCells'],
        'gridAttrRaw': layout['gridAttr'], 'sourceLifeTime': layout['lifeTime'],
        'sourceCanMove': layout['canMove'], 'usedByMaps': layout['usedByMaps'], 'density': 4,
        'offlineBodyFootAnchor4x': body_anchor, 'sourceRuntimeAnchorVerified': False,
        'sourceFrameDurationMs': None, 'sourceDirectionOrder': None, 'sourceLoopPolicy': None,
        'frames': records, 'atlas': atlas_record, 'logicalScaleAdjacentDifferenceBytes': differences,
        'animation': make_preview(frames, check),
        'terrainPreview': WRITER['png'](HERE / 'terrain-preview.png', terrain_preview(frames), check),
        'previewInputs': inputs, 'buildDependencies': [evidence(TOOLS), evidence(ART['HELPER'])],
        'userVisualAccepted': False,
    }
    WRITER['write'](HERE / 'manifest.json', (json.dumps(manifest, indent=2) + '\n').encode(), check)
    print(f'17028 exact windows, shared body, atlas recut and APNG verified; differences at 44×80: {differences}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    export(parser.parse_args().check)
