"""Register the original strength medallion states in the three exact source windows."""

import argparse
from io import BytesIO
import json
from pathlib import Path
import runpy

from PIL import Image


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
HELPER = ROOT / 'assets/effects/spring-bubble-break-v1/prepare.py'
WRITER = runpy.run_path(str(HELPER))
META = ROOT / 'references/qqtang-map-data/motion-contract/metadata-batches/batch-04/entry-1588-elem25_stand.metadata.json'
LAYOUT = HERE / 'source-layout.json'
ART = HERE.parent / 'spring-festival-mountain-strength-seal-v1/manifest.json'
DENSITY = 4
DURATIONS = [480, 320, 420]


def evidence(path):
    return WRITER['identify'](path, path.read_bytes())


def export(check):
    metadata = json.loads(META.read_bytes())
    dimg = metadata['dimg']
    layout = json.loads(LAYOUT.read_bytes())
    rows = dimg['frames']
    windows = [(r['width'], r['height'], *r['frameOffset']) for r in rows]
    if (metadata['candidateElementIds'] != [17025] or layout['elementId'] != 17025
            or metadata['resourcePath'] != layout['candidatePath'] or dimg['directions'] != 1
            or dimg['declaredCanvas'] != [111, 88] or metadata['encodedRasterGroupCount'] != 3
            or windows != [(40, 40, 2, 7), (84, 73, -22, -17), (111, 88, -36, -32)]
            or any(row['empty'] for row in rows)):
        raise ValueError('Unexpected 17025 frame inventory')
    states = json.loads(ART.read_bytes())['states']
    if [state['state'] for state in states] != ['resting', 'gathering', 'peak']:
        raise ValueError('Expected the three original medallion states')

    # The medallion holds the first state's location in the common preview space.
    # The source's signed frame offsets are stored unchanged.
    registered_at = rows[0]['frameOffset']
    union_x = min(x for _, _, x, _ in windows)
    union_y = min(y for _, _, _, y in windows)
    canvas = tuple(side * DENSITY for side in dimg['declaredCanvas'])
    atlas = Image.new('RGBA', (canvas[0] * len(rows), canvas[1]))
    frames, records = [], []
    for index, (record, row, (width, height, x, y)) in enumerate(zip(states, rows, windows, strict=True)):
        path = ROOT / record['file']
        if evidence(path)['sha256'] != record['sha256']:
            raise ValueError('Original medallion pixels differ from their source manifest')
        with Image.open(path) as src:
            if src.mode != 'RGBA' or src.size != (160, 160) or src.getchannel('A').getbbox() is None:
                raise ValueError('Expected a complete transparent 160×160 medallion')
            native = Image.new('RGBA', (width * DENSITY, height * DENSITY))
            position = ((registered_at[0] - x) * DENSITY, (registered_at[1] - y) * DENSITY)
            if any(start < 0 or start + size > extent
                   for start, size, extent in zip(position, src.size, native.size, strict=True)):
                raise ValueError('The registered art would be clipped')
            native.paste(src, position)
            if native.crop((*position, position[0] + src.width, position[1] + src.height)).tobytes() != src.tobytes():
                raise ValueError('The padded frame changed original art')

        preview = Image.new('RGBA', canvas)
        px, py = (x - union_x) * DENSITY, (y - union_y) * DENSITY
        if px + native.width > canvas[0] or py + native.height > canvas[1]:
            raise ValueError('A frame exceeds the signed-coordinate preview canvas')
        preview.paste(native, (px, py))
        frames.append(preview)
        atlas.paste(preview, (index * canvas[0], 0))
        atlas_x = index * canvas[0] + px
        records.append({
            **WRITER['png'](HERE / f"{index:02d}-{record['state']}.png", native, check),
            'sourceArt': evidence(path), 'sourceFrameIndex': row['index'],
            'sourcePixelMode': row['pixelMode'], 'sourceNativeSize': [width, height],
            'sourceFrameOffsetRaw': row['frameOffset'], 'originalArtTopLeftInFrame4x': position,
            'atlasNativeWindowLTRB': [atlas_x, py, atlas_x + native.width, py + native.height],
        })

    atlas_path = HERE / 'strength-seal-atlas.png'
    atlas_record = WRITER['png'](atlas_path, atlas, check)
    with Image.open(atlas_path) as decoded:
        for record in records:
            with Image.open(ROOT / record['file']) as native:
                if native.tobytes() != decoded.crop(record['atlasNativeWindowLTRB']).tobytes():
                    raise ValueError('The exact native window did not survive atlas reconstruction')

    encoded = BytesIO()
    frames[0].save(encoded, 'PNG', save_all=True, append_images=frames[1:], duration=DURATIONS,
                   loop=0, disposal=0, blend=0)
    preview = encoded.getvalue()
    with Image.open(BytesIO(preview)) as decoded:
        if decoded.n_frames != len(rows) or decoded.info.get('loop') != 0:
            raise ValueError('Preview must contain three distinct medallion states')
        for index, (frame, duration) in enumerate(zip(frames, DURATIONS, strict=True)):
            decoded.seek(index)
            if decoded.tobytes() != frame.tobytes() or decoded.info.get('duration') != duration:
                raise ValueError('APNG registration, pixels or preview duration changed')

    manifest = {
        'schemaVersion': 1, 'elementId': 17025, 'scope': 'Exact-window adapters for original strength medallion art',
        'originalArtManifest': evidence(ART), 'sourceLayout': evidence(LAYOUT),
        'motionMetadata': evidence(META), 'sourceCandidatePath': metadata['resourcePath'],
        'declaredCanvasRaw': dimg['declaredCanvas'], 'sourceDirections': dimg['directions'],
        'sourceMapElemOffsetRaw': layout['mapElemOffsetRaw'], 'footprintCells': layout['footprintCells'],
        'gridAttrRaw': layout['gridAttr'], 'usedByMaps': layout['usedByMaps'], 'density': DENSITY,
        'previewCanvasRawTopLeft': [union_x, union_y], 'previewArtPositionRaw': registered_at,
        'sourceRuntimeAnchorVerified': False, 'sourceFrameDurationMs': None, 'sourceLoopPolicy': None,
        'frames': records, 'atlas': atlas_record, 'animation': {
            **WRITER['write'](HERE / 'strength-seal-preview.apng', preview, check),
            'previewDurationsMs': DURATIONS,
        }, 'buildDependencies': [evidence(HELPER)], 'userVisualAccepted': False,
    }
    WRITER['write'](HERE / 'manifest.json', (json.dumps(manifest, indent=2) + '\n').encode(), check)
    print('17025 three signed native windows, untouched art pixels, atlas recut and APNG verified')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    export(parser.parse_args().check)
