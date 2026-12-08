"""Export the authored 17021 marker's four native trigger frames."""

import argparse
from pathlib import Path
import re
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
ACTIVE = runpy.run_path(str(HERE.parent / 'spring-native-active-trigger-finish-v1/prepare.py'))
UTIL, PROP, MAP, CODEC, READER, ROOT, ORIGINAL = (
    ACTIVE[name] for name in ('UTIL', 'PROP', 'MAP', 'CODEC', 'READER', 'ROOT', 'ORIGINAL')
)
package, record, digest, read, write, write_png, write_json = (
    ACTIVE[name] for name in ('package', 'record', 'digest', 'read', 'write', 'write_png', 'write_json')
)
PATH = 'object/mapElem/common/elem21_trigger.img'
STANDING = ROOT / 'assets/native-client-bundle/review-v1/manifest.json'
STAGES = ('intact', 'cracked', 'shattered', 'scattered')
SOURCE_SHA = 'f72183b4141f52e9ef7dd3fbcd849319b0d3babeeefb7d770a413c7854988ae0'


def shards(size):
    scale = 4
    image = Image.new('RGBA', tuple(length * scale for length in size))
    pen = ImageDraw.Draw(image)
    pieces = (
        ((18, 0), (22, 1), (23, 5), (18, 6), (16, 3)),
        ((7, 4), (14, 2), (18, 7), (14, 12), (7, 11), (5, 7)),
        ((25, 4), (32, 6), (36, 12), (32, 16), (26, 14), (23, 9)),
        ((2, 13), (8, 12), (12, 19), (9, 27), (4, 25), (0, 19)),
        ((13, 12), (21, 10), (27, 16), (25, 23), (17, 25), (11, 20)),
        ((30, 17), (36, 17), (39, 22), (36, 29), (30, 27), (27, 22)),
        ((3, 29), (11, 26), (17, 31), (16, 37), (8, 39), (2, 35)),
        ((19, 28), (26, 25), (32, 31), (30, 39), (22, 40), (17, 34)),
        ((34, 32), (38, 31), (39, 37), (34, 41), (30, 38)),
        ((13, 39), (18, 37), (23, 40), (21, 45), (16, 45)),
        ((3, 41), (8, 40), (11, 43), (8, 45), (3, 44)),
    )
    faces = ('#dad9c5', '#d2bb87', '#bfc6ba', '#cfc5ac', '#dddccc', '#a6ad9d',
             '#a79066', '#c8ccb8', '#ae8c59', '#c6ad73', '#999683')
    for shape, color in zip(pieces, faces, strict=True):
        center = [sum(point[axis] for point in shape) / len(shape) for axis in range(2)]
        limits = (min(x for x, _ in shape), min(y for _, y in shape))
        ends = (max(x for x, _ in shape), max(y for _, y in shape))
        anchor = tuple(lo if lo == 0 else hi if hi == size[axis] else center[axis]
                       for axis, (lo, hi) in enumerate(zip(limits, ends, strict=True)))
        px = [(round((anchor[0] + (x - anchor[0]) * .78) * scale),
               round((anchor[1] + (y - anchor[1]) * .78) * scale)) for x, y in shape]
        pen.polygon(px, fill='#504b3c')
        cx = sum(x for x, _ in px) / len(px)
        cy = sum(y for _, y in px) / len(px)
        inset = [(round(cx + (x - cx) * .79), round(cy + (y - cy) * .76)) for x, y in px]
        pen.polygon(inset, fill=color)
        pen.line(inset[:3], fill='#f0e1b6', width=3, joint='curve')
    return image.convert('RGBa').resize(size, Image.Resampling.LANCZOS).convert('RGBA')


def build(check):
    (ident, spec, error), = MAP['native_sources']((17021,), independently_registered=True)
    if error or ident != 17021 or [(r['map'], r['count']) for r in spec['mapUses']] != [('field15_8.map', 16)]:
        raise ValueError('The fixed map does not register the 16 marker placements')
    with ZipFile(UTIL['ARCHIVE']) as archive:
        registry = archive.read(UTIL['REGISTRY'])
    registration = re.search(rb'(?ms)^class QQTMapElem17021\b.*?(?=^class |\Z)', registry)
    if not registration or not all(re.search(rb'(?m)^\s*' + prop + rb'\s*=\s*'+ value + rb'\s*$', registration[0])
                                   for prop, value in ((b'imageID', b'17021'), (b'LifeTime', b'3'))):
        raise ValueError('The fixed marker registration changed')
    base, _, entries = package(ORIGINAL)
    rows = {ACTIVE['key'](row['path']): row for row in entries}
    source_path = ACTIVE['key'](PATH)
    if source_path not in spec['otherSourceStates']:
        raise ValueError('The marker trigger bank is outside its native family')
    entry = rows[source_path]
    source, compressed = READER.unpack_resource(base, entry)
    metadata, _ = CODEC['inspect_native'](source, metadata_only=True)
    frames = metadata['frames']
    if (digest(source), metadata['directions'], len(frames), metadata['trailingByteLength']) != (SOURCE_SHA, 1, 4, 0):
        raise ValueError('The fixed trigger bank changed')
    if any(frame['empty'] or frame['pixelMode'] != 3 for frame in frames):
        raise ValueError('The fixed trigger changed its pixel specifications')
    original_images = [CODEC['decode_native_frame'](source, frame) for frame in frames]
    standing, stand_refs = [], []
    originals = {ACTIVE['key'](row['nativePath']): row for row in read(STANDING)['items']}
    for number in (21, 22, 23):
        name = f'object/mapelem/common/elem{number}_stand.img'
        row = originals[name]
        encoded = (ROOT / row['file']).read_bytes()
        if digest(encoded) != row['sha256']:
            raise ValueError(f'The installed-art candidate changed at {name}')
        shape, _ = CODEC['inspect_native'](encoded, metadata_only=True)
        frame, = shape['frames']
        marker = CODEC['decode_native_frame'](encoded, frame)
        native = frames[number - 21]
        if marker.size != original_images[number - 21].size or frame['frameOffset'] != native['frameOffset']:
            raise ValueError(f'The stage anchor changed at {name}')
        standing.append(marker)
        stand_refs.append(record(ROOT / row['file']))
        if number == 21:
            stock, _ = READER.unpack_resource(base, rows[name])
            shape, _ = CODEC['inspect_native'](stock, metadata_only=True)
            stock_cover = CODEC['decode_native_frame'](stock, shape['frames'][0])
            if stock_cover.tobytes() != original_images[0].tobytes():
                raise ValueError('Fixed standing pixels did not match the first trigger frame')
    pictures = standing + [shards(original_images[-1].size)]
    output, after, _ = CODEC['replace_frames'](source, dict(enumerate(pictures)))
    board = Image.new('RGBA', (412, 160), '#2d493e')
    pen = ImageDraw.Draw(board)
    exports, notes, cursor = [], [], 0
    for original, after_frame, old, stage in zip(frames, after['frames'], original_images, STAGES, strict=True):
        i = original['index']
        start = original['pixelDataOffset']
        decoded = CODEC['decode_native_frame'](output, after_frame)
        target = MAP['coverage'](old.getchannel('A'))
        edge, fill = ACTIVE['ALPHA_ERRORS'](target, decoded.getchannel('A'))
        if edge > 1 or fill > .12 or source[cursor:start] != output[cursor:start]:
            raise ValueError(f'Trigger {i} exceeds the native envelope: edge={edge}, fill={fill:.3%}')
        cursor = start + original['pixelByteLength']
        if i == 0 and decoded.tobytes() != standing[0].tobytes():
            raise ValueError('First trigger frame lost continuity with the authored stand')
        exports.append({'index': i, **write_png(HERE / f'trigger-{i:02d}.png', decoded, check)})
        bounds = MAP['coverage'](decoded.getchannel('A'))
        notes.append({'index': i, 'stage': stage, 'offset': original['frameOffset'],
                      'size': list(decoded.size), 'stockAlpha': target, 'authoredAlpha': bounds,
                      'maxEdgeDelta': edge, 'maxFillDelta': fill})
        ox, oy = original['frameOffset']
        x = i * 103
        pen.line((x + 6, 151, x + 96, 151), fill='#547060')
        pen.text((x + 8, 3), stage, fill='#f1dfb8')
        board.alpha_composite(decoded.resize((decoded.width * 2, decoded.height * 2), Image.Resampling.NEAREST),
                              (x + 9 + ox * 2, 15 + oy * 2))
    if len(output) != len(source) or source[cursor:] != output[cursor:]:
        raise ValueError('Original non-pixel DIMG bytes changed')
    payload = write(HERE / 'elem21_trigger.img', output, check)
    art = {'sourceStandings': stand_refs, 'preview': write_png(HERE / 'native-contact.png', board, check),
           'registeredElementId': ident, 'registrySha256': digest(registry),
           'classSha256': digest(registration[0]), 'mapPlacements': spec['mapUses'],
           'frames': notes, 'nativeRuntimeVerified': False}
    write_json(HERE / 'art-evidence.json', art, check)
    common = {'nativePath': PATH, 'sourceSha256': SOURCE_SHA, 'sourcePacked': True, 'sourceLoose': False}
    items = [{**common, **payload, 'frames': exports}]
    contract = [{**common, 'sourcePackageEntry': entry, 'sourceCompressedSha256': compressed,
                 'metadata': metadata}]
    return items, contract


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--check', action='store_true')
    cli.add_argument('--fixture', action='store_true')
    args = cli.parse_args()
    items, contract = build(args.check)
    manifest, source = PROP['overlay'](HERE, ORIGINAL, items, contract, args.check)
    if args.fixture:
        UTIL['fixture'](ORIGINAL, manifest, source, args.check)
    print('Verified four native trigger frames for map element 17021.')


if __name__ == '__main__':
    main()
