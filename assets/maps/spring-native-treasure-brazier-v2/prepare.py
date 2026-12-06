"""Export the original fire and vessel painting into five native brazier frames."""

import argparse
from pathlib import Path
import runpy

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
MOTION = runpy.run_path(str(HERE.parent / 'spring-native-production-motion-v1/prepare.py'))
CODEC = MOTION['CODEC']
GEOMETRY = HERE / 'source-geometry.json'
MASTER = HERE / 'master.png'
RECEIPT = HERE / 'master.png.generation.json'
PROMPT = HERE / 'prompt-v1.txt'
REFERENCE_PATHS = [
    'assets/maps/treasure/pieces/10006-treasure-v1.png',
    'assets/maps/treasure/animation-candidates/10006/frames-compatible-x4/frame-002.png',
]
ELEMENT = 10006
SCALE = 4
CELL = 512
WIDTH, BASELINE = 40, 61
VESSEL_HEIGHT = 43
FLAME_WIDTH, FLAME_BOTTOM = 38, 31
ROCKS_START = 35
ALPHA_MAX_AREA_ERROR = 0.12
LANCZOS = Image.Resampling.LANCZOS


def capture_geometry():
    data = MOTION['source_geometry']([ELEMENT])
    entry, = data['items']
    del entry['sharedInstalledFlag'], entry['originalSequence']
    for frame in entry['frames']:
        del frame['art']
    return data


def generation_evidence():
    receipt = MOTION['load'](RECEIPT)
    master = MOTION['evidence'](MASTER)
    if (
        receipt['sha256'] != master['sha256']
        or receipt['output_path'] != master['file']
        or receipt['bytes'] != MASTER.stat().st_size
        or receipt['references'] != REFERENCE_PATHS
        or receipt['used_openai_api_key'] is not True
        or receipt['ok'] is not True
        or receipt['model_requested'] != 'gpt-image-2.6-sunburst'
        or receipt['quality_requested'] != 'max'
        or receipt['background_requested'] != 'transparent'
    ):
        raise ValueError('The original transparent master differs from its generation receipt')
    return {
        'master': master,
        'receipt': MOTION['evidence'](RECEIPT),
        'prompt': MOTION['evidence'](PROMPT),
        'references': [MOTION['evidence'](MOTION['ROOT'] / name) for name in REFERENCE_PATHS],
    }


def master_layers():
    with Image.open(MASTER) as sheet:
        if sheet.mode != 'RGBA' or sheet.size != (3 * CELL, 2 * CELL):
            raise ValueError('Expected six original transparent paintings on an equal cell grid')
        layers, crops = [], []
        for index in range(6):
            x, y = index % 3 * CELL, index // 3 * CELL
            cell = sheet.crop((x, y, x + CELL, y + CELL))
            alpha = cell.getchannel('A').point([0 if a < 12 else a for a in range(256)])
            box = alpha.getbbox()
            if not box or min(box[0], box[1], CELL - box[2], CELL - box[3]) < 12:
                raise ValueError(f'Master cell {index} lacks natural padding for an isolated sprite')
            cell.putalpha(alpha)
            layers.append(cell.crop(box).convert('RGBa'))
            crops.append([box[0] + x, box[1] + y, box[2] + x, box[3] + y])
    return layers, crops


def compose(layers, entry):
    width, height = entry['nativeSize']
    offset_x, offset_y = entry['nativeOffset']
    if width != WIDTH or height + offset_y != BASELINE or offset_x != 0 or entry['aliasOf'] is not None:
        raise ValueError('The source frames must have distinct poses around a fixed 40-pixel-wide foot anchor')
    # Fire enters the opening of the painted bowl. Keep the original vessel at the same world pixel in every frame.
    vessel = layers[0].resize((WIDTH * SCALE, VESSEL_HEIGHT * SCALE), LANCZOS).convert('RGBA')
    flame_height = FLAME_BOTTOM - offset_y
    crown = layers[1 + entry['index']].resize((FLAME_WIDTH * SCALE, flame_height * SCALE), LANCZOS).convert('RGBA')
    frame = Image.new('RGBA', (WIDTH * SCALE, height * SCALE))
    frame.alpha_composite(vessel, (0, (height - VESSEL_HEIGHT) * SCALE))
    frame.alpha_composite(crown, ((WIDTH - FLAME_WIDTH) * SCALE // 2, 0))
    return frame.convert('RGBa').resize((width, height), LANCZOS).convert('RGBA')


def native_frames(source, layers):
    data = bytearray(source['sourceLength'])
    for header in source['headers']:
        start = header['offset']
        literal = bytes.fromhex(header['hex'])
        data[start:start + len(literal)] = literal
    template, _ = CODEC['inspect_native'](bytes(data), metadata_only=True)
    pictures = {}
    for row, entry in zip(template['frames'], source['frames'], strict=True):
        signature = (row['index'], [row['width'], row['height']], row['frameOffset'])
        if signature != (entry['index'], entry['nativeSize'], entry['nativeOffset']) or row['empty']:
            raise ValueError('Native frame metadata differs from its frozen source window')
        pictures[row['index']] = compose(layers, entry)
    native, _, decoded = CODEC['replace_frames'](bytes(data), pictures)
    poses = set()
    anchors = set()
    metrics = []
    for (row, picture), entry in zip(decoded, source['frames'], strict=True):
        coverage = MOTION['coverage'](picture.getchannel('A'))
        for original, now in zip(entry['sourceAlpha'], coverage, strict=True):
            if original['box'] != now['box'] or abs(now['pixels'] / original['pixels'] - 1) > ALPHA_MAX_AREA_ERROR:
                raise ValueError(f'Stored frame {row["index"]} exceeds the original native alpha tolerance')
        rocks = picture.crop((0, ROCKS_START - row['frameOffset'][1], picture.width, picture.height))
        fixed_frame = Image.new('RGBA', (WIDTH, BASELINE))
        fixed_frame.paste(picture, tuple(row['frameOffset']))
        poses.add(MOTION['hash_bytes'](fixed_frame.tobytes()))
        anchors.add(MOTION['hash_bytes'](rocks.tobytes()))
        metrics.append({'index': row['index'], 'sourceAlpha': entry['sourceAlpha'], 'nativeAlpha': coverage})
    if len(poses) != 5 or len(anchors) != 1:
        raise ValueError('Readback must contain five distinct flame poses around one pixel-identical stone base')
    return native, decoded, metrics, anchors.pop()


def export(data, check):
    source, = data['items']
    generation = generation_evidence()
    layers, crops = master_layers()
    native, decoded, metrics, anchor = native_frames(source, layers)
    directory = HERE / str(ELEMENT)
    stored = MOTION['persist'](directory / Path(source['nativePath']).name, native, check)
    cards = Image.new('RGBA', (858, 300), '#263633')
    draw = ImageDraw.Draw(cards)
    frames = []
    for i, (row, picture) in enumerate(decoded):
        frames.append({'index': i, **MOTION['persist_png'](directory / f'frame-{i:02d}.png', picture, check)})
        left = 19 + i * 169
        large = picture.resize((picture.width * 3, picture.height * 3), Image.Resampling.NEAREST)
        cards.alpha_composite(large, (left + 12, 201 - large.height))
        cards.alpha_composite(picture, (left + 52, 276 - picture.height))
        draw.text((left + 2, 186), str(row['index'] + 1), fill='#f1d7a7')
    preview = MOTION['persist_png'](HERE / 'native-contact.png', cards.convert('RGB'), check)
    evidence = MOTION['persist_json'](HERE / 'render-evidence.json', {
        'masterCellCrops': crops,
        'commonNativeWindow': [WIDTH, BASELINE],
        'vesselNativeTop': BASELINE - VESSEL_HEIGHT,
        'flameHeightRule': f'{FLAME_BOTTOM} minus the signed source Y offset',
        'sharedBodyRegionStart': ROCKS_START,
        'sharedDecodedBodySha256': anchor,
        'preview': preview,
        'frames': metrics,
    }, check)
    MOTION['persist_json'](HERE / 'manifest.json', {
        'schemaVersion': 1,
        'sourceGeometry': MOTION['evidence'](GEOMETRY),
        'generation': generation,
        'renderEvidence': evidence,
        'items': [{
            'elementId': ELEMENT,
            'nativePath': source['nativePath'],
            'sourceSha256': source['sourceSha256'],
            **stored,
            'frames': frames,
        }],
        'nativeRuntimeVerified': False,
        'userVisualAccepted': False,
    }, check)
    print('Original brazier verified: five distinct stored flame poses, exact alpha bounds and one fixed stone base.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--capture', action='store_true')
    parser.add_argument('--verify-source', action='store_true')
    options = parser.parse_args()
    if options.capture:
        MOTION['persist_json'](GEOMETRY, capture_geometry(), GEOMETRY.exists())
    geometry = MOTION['load'](GEOMETRY)
    if options.verify_source and capture_geometry() != geometry:
        raise ValueError('The pinned native object archive no longer matches its header-only evidence')
    export(geometry, options.check)
