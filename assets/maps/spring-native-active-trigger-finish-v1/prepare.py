
"""Export the original water mechanism and hiding sprites into their native trigger sequences."""

import argparse
from pathlib import Path
import re
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
CART = runpy.run_path(str(HERE.parent / 'spring-native-final-carts-break-v1/prepare.py'))
RAIL, FIT, PROP, MAP, UTIL, CODEC, READER, ROOT, ORIGINAL, key = (
    CART[name] for name in ('RAIL', 'FIT', 'PROP', 'MAP', 'UTIL', 'CODEC', 'READER', 'ROOT', 'ORIGINAL', 'key')
)
package, record, digest, read, write, write_png, write_json = (
    UTIL[name] for name in ('package', 'record', 'digest', 'read', 'write', 'write_png', 'write_json')
)
ALPHA_ERRORS = CART['alpha_error']
STANDING = (ROOT / 'assets/native-client-bundle/review-v1/manifest.json',
            HERE.parent / 'spring-native-frequent-props-v1/manifest.json')
ATLAS = {'water-burst': (2, 2), 'leaf-hide': (3, 2), 'water-hide': (3, 1)}
STAGES = {5020: ('water-burst', (0, 1, 2, 3)), 16112: ('leaf-hide', (0, 1, 0, 1, 3, 4, 4)),
          5010: ('water-hide', (0, 1, 0, 2, 1))}
ALIAS = 15010
DONOR = 5010


def registration(registry, ident):
    match = re.search(rb'(?ms)^class QQTMapElem%d\b.*?(?=^class |\Z)' % ident, registry)
    prop, val = ('canDoSpecial', 8) if ident == 5020 else ('canHide', 1)
    if not match:
        raise ValueError(f'Missing map object registry class {ident}')
    line = match[0]
    for field, expected in (('imageID', ident), (prop, val)):
        found = re.findall(rb'(?m)^\s*' + field.encode() + rb'\s*=\s*(-?\d+)\s*$', line)
        if found != [str(expected).encode()]:
            raise ValueError(f'Missing registry action flag for {ident}: {field}={expected}')
    return {'class': f'QQTMapElem{ident}', 'classSha256': digest(line), 'imageID': ident, prop: val}


def standing_art(paths, base_data):
    approved = {key(item['nativePath']): item
                for receipt in STANDING for item in read(receipt)['items'] if key(item['nativePath']) in paths.values()}
    use_active_base = base_data.resolve() != ORIGINAL.resolve()
    if use_active_base:
        packed, _, rows = package(base_data)
        index = {key(row['path']): row for row in rows}
    result = {}
    for ident, stem in paths.items():
        art = approved[stem]
        native = ROOT / art['file']
        encoded = native.read_bytes()
        if digest(encoded) != art['sha256']:
            raise ValueError(f'Owned standing file changed: {ident}')
        if use_active_base and READER.unpack_resource(packed, index[stem])[0] != encoded:
            raise ValueError(f'Pinned base lacks owned standing file: {ident}')
        result[ident] = (encoded, record(native))
    return result


def authored_poses(ident, stock_bytes, frames, tiles):
    tag, stages = STAGES[ident]
    columns, _ = ATLAS[tag]
    output, evidence, previous = {}, [], {}
    for frame, cell in zip(frames, stages, strict=True):
        n = frame['index']
        stock = CODEC['decode_native_frame'](stock_bytes, frame)
        stock_area = MAP['coverage'](stock.getchannel('A'))
        r, c = divmod(cell, columns)
        if cell in previous:
            old_position, old_stock, template = previous[cell]
            if old_stock != (stock.size, stock.tobytes()):
                raise ValueError(f'{ident} repeats incongruent native poses {old_position}/{n}')
            result, trace = output[old_position], {**template, 'repeatsFrame': old_position}
        else:
            options = {'additional_radii': (-12,-16,-20,-26,-32)}
            result, trace = FIT['authored_window'](tiles[tag][r][c], stock, **options)
            previous[cell] = (n, (stock.size, stock.tobytes()), trace)
        output[n] = result
        evidence.append({**trace, 'stockAlpha': stock_area})
    encoded, _, _ = CODEC['replace_frames'](stock_bytes, output)
    return encoded, evidence


def build(check, client, base_data):
    targets = (*STAGES, ALIAS)
    tiles, receipts = RAIL['capture_masters'](HERE, ATLAS)
    stock, _, rows = package(ORIGINAL)
    index = {key(row['path']): row for row in rows}
    with ZipFile(UTIL['ARCHIVE']) as archive:
        registry = archive.read(UTIL['REGISTRY'])
    specs = {}
    for ident, spec, error in MAP['native_sources'](targets, independently_registered=True):
        if error or not any(p['count'] for p in spec['mapUses']):
            raise ValueError(f'{ident} has no independently registered map placement: {error}')
        specs[ident] = spec
    if client:
        MAP['verify_live_maps']({'items': list(specs.values())}, client)

    stands = {ident: key(spec['nativePath']) for ident,spec in specs.items()}
    owned = standing_art(stands, base_data)
    board = Image.new('RGBA', (7 * 112, len(targets) * 142), '#2b443a')
    labels = ImageDraw.Draw(board)
    tracks, items, contracts, donor = [], [], [], None
    for line, ident in enumerate(targets):
        stand = stands[ident]
        trigger = stand.removesuffix('_stand.img') + '_trigger.img'
        if trigger not in specs[ident]['otherSourceStates']:
            raise ValueError(f'The original standing path has no trigger sibling for {ident}')
        entry = index[trigger]
        before, compressed = READER.unpack_resource(stock, entry)
        md, _ = CODEC['inspect_native'](before, metadata_only=True)
        frames = md['frames']
        if any(f['pixelMode'] != 3 or f['empty'] for f in frames):
            raise ValueError(f'Unsupported trigger frame for {ident}')
        if ident == ALIAS:
            donor_stand_native, _ = READER.unpack_resource(stock, index[stands[DONOR]])
            alias_stand_native, _ = READER.unpack_resource(stock, index[stand])
            if before != donor[0] or donor_stand_native != alias_stand_native or owned[DONOR][0] != owned[ident][0]:
                raise ValueError('The practice stone shelter no longer shares the original and owned water assets')
            output = donor[1]
            trace = [{'stockAlpha': f['stockAlpha'], 'exactOriginalAliasOf': donor[3], 'donorFrame': n}
                     for n, f in enumerate(donor[2])]
        else:
            output, trace = authored_poses(ident, before, frames, tiles)

        native, _ = CODEC['inspect_native'](output, metadata_only=True)
        common = {'nativePath': entry['path'].replace('\\', '/'), 'sourceSha256': digest(before),
                  'sourcePacked': True, 'sourceLoose': False}
        payload = write(HERE / str(ident) / Path(trigger).name, output, check)
        exports, previous = [], 0
        for f, orig, frame_trace in zip(native['frames'], frames, trace, strict=True):
            n, start = f['index'], f['pixelDataOffset']
            pixels = CODEC['decode_native_frame'](output, f)
            alpha = pixels.getchannel('A')
            edge, fill = ALPHA_ERRORS(frame_trace['stockAlpha'], alpha)
            if (edge > 1 or fill > .12 or f['frameOffset'] != orig['frameOffset']
                    or output[previous:start] != before[previous:start]):
                raise ValueError(f'Trigger readback did not match envelope: {ident}/{n}')
            previous = start + f['pixelByteLength']
            frame_trace.update(index=n, nativeOffset=f['frameOffset'],
                               nativeAlpha=MAP['coverage'](alpha), maxEdgeDelta=edge, maxFillDelta=fill)
            exports.append({'index': n, **write_png(HERE / str(ident) / f'trigger-{n:02d}.png', pixels, check)})
            x, y = n * 112, line * 142
            scale = 2 if pixels.width <= 54 and pixels.height <= 65 else 1
            view = pixels.resize((pixels.width * scale,pixels.height * scale), Image.Resampling.NEAREST)
            board.alpha_composite(view,(x + (112 - view.width)//2,y + 135 - view.height))
            labels.text((x+4,y+5),f'{ident} / {n}',fill='#f9e9c4')
        if len(output) != len(before) or output[previous:] != before[previous:]:
            raise ValueError(f'Trailing bytes differ for {ident}')
        items.append({**common, **payload, 'frames': exports})
        if ident == DONOR:
            donor = (before, output, trace, payload)
        contracts.append({**common, 'sourcePackageEntry': entry, 'sourceCompressedSha256': compressed, 'metadata': md})
        tracks.append({'elementId': ident, 'nativePath': common['nativePath'], 'standing': owned[ident][1],
                       'triggerRegistration': registration(registry, ident),
                       'placements': specs[ident]['mapUses'], 'frames': trace})

    contact = write_png(HERE / 'native-contact.png', board, check)
    evidence = write_json(HERE / 'art-evidence.json', {'schemaVersion': 1, 'contact': contact,
                          'generation': receipts, 'registryPath': UTIL['REGISTRY'],
                          'registrySha256': digest(registry), 'tracks': tracks}, check)
    write_json(HERE / 'manifest.json', {'schemaVersion': 1, 'evidence': evidence, 'items': items}, check)
    return items, contracts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--verify-client-maps', type=Path)
    parser.add_argument('--base-data', type=Path, default=ORIGINAL)
    parser.add_argument('--overlay', choices=('active-trigger-fixture-v1', 'active-trigger-live-v1'),
                        default='active-trigger-fixture-v1')
    args = parser.parse_args()
    items, contracts = build(args.check, args.verify_client_maps, args.base_data)
    manifest, contract = PROP['overlay'](HERE / args.overlay, args.base_data, items, contracts, args.check)
    if args.fixture:
        UTIL['fixture'](args.base_data, manifest, contract, args.check)
    print(f"Verified {len(items)} original trigger sequences and {sum(len(row['frames']) for row in items)} poses.")


if __name__ == '__main__':
    main()
