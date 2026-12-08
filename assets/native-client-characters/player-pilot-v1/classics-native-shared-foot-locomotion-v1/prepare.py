"""Draw neutral original boots for the compiled foot1 and foot2 stance and walk windows."""

import argparse
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
PILOT = HERE.parent
COMMON = runpy.run_path(str(PILOT / 'classics-wukong-native-locomotion-v1/prepare.py'))
ROOT, SOURCE, IO, NATIVE, READER, WALK, ENGINE, FIXTURE = (
    COMMON[key] for key in ('ROOT', 'SOURCE', 'IO', 'NATIVE', 'READER', 'WALK', 'ENGINE', 'FIXTURE')
)
GUAN = WALK['GUAN']
ACTIONS = {'stand': 4, 'walk': 24}
DIRECTIONS = ('right', 'up', 'left', 'down')


def supported_boxes(baseline, facing):
    alpha = baseline.getchannel('A')
    pending = {(x, y) for y in range(alpha.height) for x in range(alpha.width) if alpha.getpixel((x, y)) >= 32}
    boxes = []
    while pending:
        connected = [min(pending)]
        pending.remove(connected[0])
        for x, y in connected:
            for point in ((x-1, y), (x+1, y), (x, y-1), (x, y+1)):
                if point in pending:
                    pending.remove(point)
                    connected.append(point)
        if len(connected) > 2:
            xx, yy = zip(*connected, strict=True)
            boxes.append((min(xx), min(yy), max(xx)+1, max(yy)+1))
    bridge = len(boxes) == 1 and facing in (1, 3) and boxes[0][2] - boxes[0][0] >= 14
    if bridge:
        left, top, right, bottom = boxes[0]
        center = (left + right) // 2
        boxes = [(left, top, center-1, bottom), (center+1, top, right, bottom)]
    if len(boxes) not in (1, 2):
        raise ValueError(f'Unexpected number of native foot contact shapes: {boxes}')
    return sorted(boxes), bridge


def paint(baseline, facing, phase, bank):
    scale = 7
    art = Image.new('RGBA', tuple(x * scale for x in baseline.size))
    pen = ImageDraw.Draw(art)
    boxes, bridge = supported_boxes(baseline, facing)
    thread, boot, fold, welt = ('#625448', '#403633', '#352c2a', '#605043') if bank == 1 else (
        '#5d5144', '#3d3431', '#30292a', '#574c42')

    def polygon(box, points, fill):
        left, top, right, bottom = box
        pen.polygon([(round((left + x * (right - left)) * scale),
                      round((top + y * (bottom - top)) * scale)) for x, y in points], fill=fill)

    if bridge:
        x0, y0, _, _ = boxes[0]
        _, _, x1, y1 = boxes[1]
        polygon((x0, y0, x1, y1), ((.24, .02), (.75, .02), (.70, .30), (.29, .30)), fold)

    for box in boxes:
        if facing in (0, 2):
            sole = ((0, .18), (.24, 0), (.61, 0), (.68, .21), (.74, .42), (.94, .49),
                    (.99, .69), (.99, .87), (.83, .98), (.12, .98), (0, .81))
            folds = ((.06, .23), (.21, .17), (.30, .55), (.46, .56), (.52, .66), (.04, .68))
            cuff = ((.12, .12), (.56, .10), (.60, .25), (.18, .31))
            rim = ((.04, .76), (.95, .75), (.96, .92), (.06, .95))
            if facing == 2:
                sole, folds, cuff, rim = (tuple((1-x, y) for x, y in shape) for shape in (sole, folds, cuff, rim))
        elif facing == 1:
            sole = ((.13, .04), (.84, .04), (.93, .24), (.98, .78), (.90, .95),
                    (.13, .98), (.04, .79), (.06, .24))
            folds = ((.12, .25), (.34, .20), (.39, .69), (.60, .80), (.58, .92), (.08, .86))
            cuff = ((.20, .15), (.75, .12), (.73, .24), (.18, .28))
            rim = ((.17, .76), (.85, .76), (.89, .93), (.14, .93))
        else:
            sole = ((.16, .02), (.84, .02), (.93, .28), (.99, .64), (.89, .91),
                    (.76, .98), (.19, .98), (.06, .90), (.02, .66), (.07, .28))
            folds = ((.09, .38), (.24, .31), (.30, .60), (.44, .71), (.38, .94), (.11, .86))
            cuff = ((.15, .14), (.79, .12), (.77, .30), (.13, .30))
            rim = ((.07, .77), (.92, .77), (.87, .94), (.12, .94))
        polygon(box, sole, boot)
        polygon(box, folds, fold)
        polygon(box, cuff, thread)
        polygon(box, rim, welt)
        if phase in (1, 4):
            polygon(box, ((.44, .32), (.64, .32), (.66, .49), (.48, .51)), thread)
        elif phase in (2, 5):
            polygon(box, ((.47, .42), (.64, .41), (.66, .53), (.51, .56)), thread)
    ink = art.convert('RGBa').resize(baseline.size, Image.Resampling.LANCZOS).convert('RGBA')
    painted = list(ink.get_flattened_data())
    opaque_ink = [index for index, entry in enumerate(painted) if entry[3] >= 96]
    if not opaque_ink:
        raise ValueError('The original boot drawing did not cover any usable pixels')
    # The fixed opacity is the interface where interchangeable shoes overlap the
    # body. Project the new paint through that geometry without reading its RGB.
    pixels = []
    for index, opacity in enumerate(baseline.getchannel('A').tobytes()):
        if not opacity:
            pixels.append((0, 0, 0, 0))
            continue
        x, y = index % ink.width, index // ink.width
        source = (index if painted[index][3] >= 96 else min(opaque_ink,
                  key=lambda i: (i % ink.width-x)**2 + (i // ink.width-y)**2))
        pixels.append((*painted[source][:3], opacity))
    ink.putdata(pixels)
    return ink, boxes


def frame_area(picture):
    return sum(picture.getchannel('A').histogram()[32:])


def build_asset(raw, action, bank, check):
    meta, _ = NATIVE['inspect_native'](raw, metadata_only=True)
    frames = meta['frames']
    if ((meta['frameCount'], meta['directions'], meta['declaredCanvas']) != (ACTIONS[action], 4, [100, 100])
            or any(slot['empty'] or slot['pixelMode'] != 3 for slot in frames)):
        raise ValueError(f'Fixed native geometry differs for foot{bank} {action}')
    native = [NATIVE['decode_native_frame'](raw, slot) for slot in frames]
    span = len(frames) // 4
    aliases = GUAN['alias_groups'](frames)
    mirrors = {aliases[i+2*span]: aliases[i] for i in range(span)
               if ImageOps.mirror(native[i]).size == native[i+2*span].size
               and ImageOps.mirror(native[i]).tobytes() == native[i+2*span].tobytes()}
    drawings, feet = {}, {}
    for first in sorted(set(aliases)):
        art, boots = paint(native[first], *divmod(first, span), bank)
        drawings[first] = ImageOps.mirror(drawings[mirrors[first]]) if first in mirrors else art
        feet[first] = boots
    binary, _, output = NATIVE['replace_frames'](raw, {i: drawings[phase] for i, phase in enumerate(aliases)})
    next_meta, _ = NATIVE['inspect_native'](binary, metadata_only=True)
    actual_aliases = GUAN['alias_groups'](next_meta['frames'])
    if (IO['framing'](binary, next_meta['frames']) != IO['framing'](raw, frames)
            or actual_aliases != aliases):
        raise ValueError(f'Native frame headers or repeat groups differ for foot{bank} {action}: {actual_aliases}')
    for left, right in mirrors.items():
        if ImageOps.mirror(output[right][1]).tobytes() != output[left][1].tobytes():
            raise ValueError(f'Native matching left/right phase was split on foot{bank} {action}')
    source_area, records = [], []
    folder = HERE / 'frames' / f'foot{bank}' / action
    for index, (slot, art) in enumerate(output):
        before, after = native[index], art
        if before.getchannel('A').tobytes() != after.getchannel('A').tobytes():
            raise ValueError(f'Foot contact opacity shifted for foot{bank} {action} {index}')
        if frames[index]['encodedPixelSha256'] == next_meta['frames'][index]['encodedPixelSha256']:
            raise ValueError(f'Old paint survives on foot{bank} {action} {index}')
        saved = IO['png_write'](folder / f'{index:02}.png', art, check)
        records.append({'index': index, **saved})
        source_area.append({'index': index, 'offset': slot['frameOffset'], 'slotWindow': [slot['width'], slot['height']],
                            'footExtents': feet[aliases[index]], 'visibleA32': frame_area(after)})
    return binary, meta, records, output, {'aliases': aliases, 'mirrors': mirrors, 'frames': source_area}


def contact(clips, check):
    tile_width, tile_height = 96, 73
    poster = Image.new('RGBA', (7*tile_width, 8*tile_height), '#2f403c')
    pen = ImageDraw.Draw(poster)
    for bank in (1, 2):
        for direction in range(4):
            for column in range(7):
                action = 'stand' if column == 0 else 'walk'
                index = direction if column == 0 else direction*6+column-1
                slot, art = clips[bank, action][index]
                tile = Image.new('RGBA', (100, 100))
                tile.alpha_composite(art, tuple(slot['frameOffset']))
                x, y = tile_width*column, tile_height*(4*(bank-1)+direction)
                image = tile.crop((33, 65, 67, 85)).resize((85, 50), Image.Resampling.NEAREST)
                pen.rectangle((x+5, y, x+89, y+49), fill='#ae9e87')
                poster.alpha_composite(image, (x+5, y))
                pen.text((x+2, y+53), f'{bank} {DIRECTIONS[direction]} {action} {max(0,column-1)}', fill='#f0e0be')
    return IO['png_write'](HERE / 'native-contact.png', poster, check)


def build(base, check):
    pristine, pristine_idx, original = ENGINE['indexed'](SOURCE)
    package, index, entries = (pristine, pristine_idx, original) if base == SOURCE else ENGINE['indexed'](base)
    items, sources, pictures, proofs = [], [], {}, {}
    for action in ACTIONS:
        for bank in (1, 2):
            path = f'object/foot/foot{bank}_{action}.img'
            raw, _ = READER.unpack_resource(pristine, original[path])
            current, stream = READER.unpack_resource(package, entries[path])
            if current != raw:
                raise ValueError(f'A prior batch already modifies {path}')
            binary, geometry, frames, output, details = build_asset(raw, action, bank, check)
            common = {'nativePath': path, 'sourceSha256': IO['digest'](raw), 'sourcePacked': True, 'sourceLoose': False}
            item = IO['write'](HERE / 'native' / Path(path).name, binary, check)
            items.append({**common, **item, 'frames': frames})
            sources.append({**common, 'sourcePackageEntry': entries[path], 'sourceCompressedSha256': stream,
                            'metadata': geometry})
            pictures[bank, action], proofs[path] = output, details
    report = IO['json_write'](HERE / 'render-evidence.json', {'schemaVersion': 1, 'assetWindows': proofs,
                              'nativeRuntimeVerified': False, 'userVisualAccepted': False}, check)
    folder = HERE / ('shared-foot-stock-v1' if base == SOURCE else 'shared-foot-snapshot-v1')
    contract = {'schemaVersion': 1, 'sourceArchiveSha256': READER.ARCHIVE_SHA256, 'items': sources,
                'sourcePackage': {'sha256': IO['digest'](package)}, 'sourceIndex': {'sha256': IO['digest'](index)}}
    proof = IO['json_write'](folder / 'source-contract.json', contract, check)
    manifest = folder / 'manifest.json'
    IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': __doc__, 'items': items, 'sourceContract': proof,
                               'geometry': report, 'preview': contact(pictures, check), 'nativeRuntimeVerified': False,
                               'userVisualAccepted': False}, check)
    return manifest, contract


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-data', type=Path, default=SOURCE)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    args = parser.parse_args()
    base = args.base_data.resolve(strict=True)
    manifest, contract = build(base, args.check)
    if args.fixture:
        FIXTURE['fixture'](base, manifest, contract, args.check)
    print('Shared neutral footwear: 4 original DIMG paths, 56 nonempty native foot positions.')


if __name__ == '__main__':
    main()
