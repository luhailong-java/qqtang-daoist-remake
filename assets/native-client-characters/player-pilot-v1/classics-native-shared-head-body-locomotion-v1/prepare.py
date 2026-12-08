"""Make original neutral paint for the shared native head1 and body1 slots."""

import argparse
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageFilter, ImageOps


HERE = Path(__file__).resolve().parent
PILOT = HERE.parent
SHARED = runpy.run_path(str(PILOT / 'classics-native-shared-foot-locomotion-v1/prepare.py'))
ROOT, SOURCE, IO, NATIVE, READER, ENGINE, FIXTURE, GUAN, ACTIONS, DIRECTIONS = (
    SHARED[key] for key in ('ROOT', 'SOURCE', 'IO', 'NATIVE', 'READER', 'ENGINE', 'FIXTURE', 'GUAN', 'ACTIONS',
                            'DIRECTIONS')
)
PARTS = ('head', 'body')
PHASE_SHIFT = (0, -2, -3, 1, 2, 4)


def asset_path(part, action):
    return f'object/{part}/{part}1_{action}.img'


def blend(start, end, fraction):
    return tuple(round(a + (b-a) * fraction) for a, b in zip(start, end, strict=True))


def head(facing, phase):
    size = 112
    tint = Image.new('RGBA', (size, size))
    pen = ImageDraw.Draw(tint)
    shift = PHASE_SHIFT[phase]
    core = (239, 190, 154)
    neck = (209, 154, 121)
    forehead = (249, 207, 176)
    for y in range(size):
        shade = blend(forehead, core, y / 45) if y < 45 else blend(core, neck, (y-45) / (size-45))
        pen.line((0, y, size, y), fill=(*shade, 255))
    if facing == 1:
        pen.ellipse((18, 21, 95, 98), fill='#e6b392')
        pen.ellipse((25, 16, 89, 85), fill='#edbc9b')
        pen.ellipse((40+shift, 73, 72+shift, 112), fill='#daa080')
    elif facing == 3:
        pen.ellipse((18, 22, 95, 94), fill='#f1c19f')
        pen.ellipse((32+shift, 18, 81+shift, 58), fill='#f5c7a6')
        pen.ellipse((37+shift, 83, 76+shift, 108), fill='#e1ad8d')
    else:
        center = 67 if facing == 0 else 45
        pen.ellipse((center-32, 25, center+35, 91), fill='#efbe9b')
        pen.ellipse((center-23+shift, 25, center+29+shift, 63), fill='#f4c6a5')
        pen.ellipse((center-25, 78, center+20, 107), fill='#dfaa89')
    ears = ((12, 53),) if facing == 0 else ((100, 53),) if facing == 2 else ((8, 49), (104, 49))
    for x, y in ears:
        pen.ellipse((x-12, y-13, x+12, y+14), fill='#dfac8d')
        pen.ellipse((x-9, y-10, x+9, y+11), fill='#eabb9d')
        pen.ellipse((x-4, y-3+shift//2, x+5, y+7+shift//2), fill='#d9a181')
        pen.arc((x-7, y-8, x+8, y+8), 192, 300, fill='#efc4a6', width=2)
    return tint


def body(facing, phase):
    size = 112
    tint = Image.new('RGBA', (size, size))
    pen = ImageDraw.Draw(tint)
    shift = PHASE_SHIFT[phase]
    shoulders, hem = (230, 201, 173), (174, 149, 126)
    midpoint = (212, 185, 157)
    for y in range(size):
        shade = blend(shoulders, midpoint, y / 48) if y < 48 else blend(midpoint, hem, (y-48) / (size-48))
        pen.line((0, y, size, y), fill=(*shade, 255))
    center = (63, 55, 49, 56)[facing]
    if facing == 1:
        collar = [(center-25, 7), (center-10, 17), (center+9, 18), (center+25, 8)]
        fold = [(center-7, 37), (center-8+shift, 70), (center-13+shift, 98)]
    elif facing == 3:
        collar = [(center-29, 5), (center-15, 12), (center+3, 29), (center+20, 13), (center+28, 8)]
        fold = [(center+3, 34), (center-2+shift, 64), (center+2+shift, 96)]
    else:
        step = 1 if facing == 0 else -1
        collar = [(center-21*step, 9), (center-5*step, 17), (center+19*step, 25)]
        fold = [(center+3*step, 33), (center+shift, 59), (center+4*step+shift, 105)]
    pen.line(collar, fill='#e5cbb0', width=6, joint='curve')
    pen.line([(x, y+4) for x, y in collar], fill='#d8baa1', width=3, joint='curve')
    pen.line(fold, fill='#c7ab91', width=4, joint='curve')
    pen.line([(x+3, y-1) for x, y in fold], fill='#d4ba9e', width=2, joint='curve')
    return tint


def paint(part, baseline, facing, phase):
    brush = head if part == 'head' else body
    wash = brush(facing, phase).filter(ImageFilter.GaussianBlur(3 if part == 'head' else 1.5))
    original = wash.resize(baseline.size, Image.Resampling.LANCZOS)
    # Attach the original colors to the engine's existing undercut opacity.
    # Neither costume alignment nor the source boundary depends on the new colors.
    original.putalpha(baseline.getchannel('A'))
    return original


def build_frame_bank(raw, part, action, check):
    source, _ = NATIVE['inspect_native'](raw, metadata_only=True)
    frames = source['frames']
    if ((source['frameCount'], source['directions'], source['declaredCanvas']) != (ACTIONS[action], 4, [100, 100])
            or any(f['pixelMode'] != 3 or f['empty'] for f in frames)):
        raise ValueError(f'Fixed native slot dimensions changed for {part}/{action}')
    originals = [NATIVE['decode_native_frame'](raw, frame) for frame in frames]
    aliases = GUAN['alias_groups'](frames)
    span = len(frames)//4
    mirrors = {aliases[i+2*span]: aliases[i] for i in range(span)
               if (ImageOps.mirror(originals[i]).size == originals[i+2*span].size
                   and ImageOps.mirror(originals[i]).tobytes() == originals[i+2*span].tobytes())}
    drawn = {}
    for first in sorted(set(aliases)):
        if first in mirrors:
            drawn[first] = ImageOps.mirror(drawn[mirrors[first]])
        else:
            drawn[first] = paint(part, originals[first], *divmod(first, span))
    payload, _, output = NATIVE['replace_frames'](raw, {i: drawn[first] for i, first in enumerate(aliases)})
    result, _ = NATIVE['inspect_native'](payload, metadata_only=True)
    result_aliases = GUAN['alias_groups'](result['frames'])
    if IO['framing'](payload, result['frames']) != IO['framing'](raw, frames) or result_aliases != aliases:
        raise ValueError(f'Headers or repeat groups differ for {part}/{action}: {result_aliases}')
    if any(ImageOps.mirror(output[r][1]).tobytes() != output[l][1].tobytes() for l, r in mirrors.items()):
        raise ValueError(f'Existing mirrored positions were split for {part}/{action}')
    proof, previews = [], []
    dest = HERE / 'frames' / part / action
    for i, (slot, picture) in enumerate(output):
        alpha = picture.getchannel('A').tobytes()
        if (alpha != originals[i].getchannel('A').tobytes()
                or result['frames'][i]['encodedPixelSha256'] == frames[i]['encodedPixelSha256']):
            raise ValueError(f'Contact mask or drawing changed unexpectedly at {part}/{action}/{i}')
        previews.append({'index': i, **IO['png_write'](dest / f'{i:02}.png', picture, check)})
        proof.append({'index': i, 'offset': slot['frameOffset'], 'frameSize': [slot['width'], slot['height']],
                      'alphaSha256': IO['digest'](alpha)})
    return payload, source, previews, output, {'aliases': aliases, 'mirrorPairs': mirrors, 'frames': proof}


def review_art(output, check):
    width, height = 98, 87
    poster = Image.new('RGBA', (7*width, 8*height), '#34443e')
    label = ImageDraw.Draw(poster)
    for row, part in enumerate(PARTS):
        for facing in range(4):
            for col in range(7):
                action = 'stand' if col == 0 else 'walk'
                frame = facing if col == 0 else facing*6+col-1
                slot, tile = output[part, action][frame]
                art = Image.new('RGBA', (100, 100))
                art.alpha_composite(tile, tuple(slot['frameOffset']))
                x,y = col*width,(4*row+facing)*height
                card = art.crop((28, 26, 72, 78)).resize((67, 74), Image.Resampling.NEAREST)
                label.rectangle((x+15, y, x+81, y+73), fill='#a5947f')
                poster.alpha_composite(card,(x+15,y))
                label.text((x+4,y+74), f'{part} {DIRECTIONS[facing]} {col}', fill='#f4e5cb')
    return IO['png_write'](HERE / 'native-contact.png', poster, check)


def build(base, check):
    stock, stock_idx, fixed = ENGINE['indexed'](SOURCE)
    package, idx, active = (stock, stock_idx, fixed) if base == SOURCE else ENGINE['indexed'](base)
    rows, sources, output, route = [], [], {}, {}
    for part in PARTS:
        for action in ACTIONS:
            path = asset_path(part, action)
            original, _ = READER.unpack_resource(stock, fixed[path])
            payload, compressed = READER.unpack_resource(package, active[path])
            if payload != original:
                raise ValueError(f'The registered shared bank already changes {path}')
            binary, source, pngs, cels, proof = build_frame_bank(original, part, action, check)
            record = {'nativePath': path, 'sourceSha256': IO['digest'](original), 'sourcePacked': True, 'sourceLoose': False}
            model = IO['write'](HERE / 'native' / Path(path).name, binary, check)
            rows.append({**record, **model, 'frames': pngs})
            sources.append({**record, 'sourcePackageEntry': active[path], 'sourceCompressedSha256': compressed,
                            'metadata': source})
            output[part, action], route[path] = cels, proof
    folder = HERE / ('shared-head-body-stock-v1' if base == SOURCE else 'shared-head-body-snapshot-v1')
    contract = {'schemaVersion': 1, 'sourceArchiveSha256': READER.ARCHIVE_SHA256, 'items': sources,
                'sourcePackage': {'sha256': IO['digest'](package)}, 'sourceIndex': {'sha256': IO['digest'](idx)}}
    source_proof = IO['json_write'](folder/'source-contract.json', contract, check)
    geometry = IO['json_write'](HERE/'render-evidence.json', {'schemaVersion': 1, 'routes': route,
                                'nativeRuntimeVerified': False, 'userVisualAccepted': False}, check)
    manifest = folder/'manifest.json'
    IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': __doc__, 'items': rows, 'sourceContract': source_proof,
                               'geometry': geometry, 'preview': review_art(output, check),
                               'nativeRuntimeVerified': False,'userVisualAccepted': False}, check)
    return manifest, contract


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--base-data', type=Path, default=SOURCE)
    cli.add_argument('--check', action='store_true')
    cli.add_argument('--fixture', action='store_true')
    args = cli.parse_args()
    base = args.base_data.resolve(strict=True)
    manifest, contract = build(base, args.check)
    if args.fixture:
        FIXTURE['fixture'](base, manifest, contract, args.check)
    print('Shared head and body: 4 original DIMG paths, 56 native positions and exact opacity.')


if __name__ == '__main__':
    main()
