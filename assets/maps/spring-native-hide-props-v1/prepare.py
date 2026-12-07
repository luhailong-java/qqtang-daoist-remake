
"""Install original trigger poses for eight placed concealment props."""

import argparse
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
FIRST = runpy.run_path(str(HERE.parent / 'spring-native-active-trigger-finish-v1/prepare.py'))
RAIL, FIT, PROP, MAP, UTIL, CODEC, READER, ROOT, ORIGINAL, key = (
    FIRST[name] for name in ('RAIL', 'FIT', 'PROP', 'MAP', 'UTIL', 'CODEC', 'READER', 'ROOT', 'ORIGINAL', 'key')
)
package, record, digest, read, write, write_png, write_json = (
    UTIL[name] for name in ('package', 'record', 'digest', 'read', 'write', 'write_png', 'write_json')
)
ATLAS = {'desert-flowers': (3, 2), 'shrine-kiosk': (4, 2), 'dome-kiosks': (4, 2), 'roof-guardian': (4, 2)}
STAGES = {
    1008: ('desert-flowers', (0, 1, 2)),
    1010: ('desert-flowers', (3, 4, 5)),
    3005: ('shrine-kiosk', (0, 1, 2, 3)),
    9013: ('shrine-kiosk', (4, 5, 6)),
    12011: ('dome-kiosks', (0, 1, 0, 1, 2, 3)),
    12012: ('dome-kiosks', (4, 5, 4, 5, 6, 7)),
    10014: ('roof-guardian', (0, 1, 2, 3)),
    14106: ('roof-guardian', (4, 5, 4, 7)),
}
OWNED = (*FIRST['STANDING'], *(HERE.parent / family / 'manifest.json' for family in
         ('spring-native-standing-prop-fit-v1', 'spring-native-preview-dependency-props-v1',
          'spring-native-transparent-props-wave-v3')))
ERROR = FIRST['ALPHA_ERRORS']
ALPHA_LUT = FIT['COMMON']['ALPHA_LUT']
CLOUD_INSET = {(12011, 5): .06, (12012, 4): .04, (12012, 5): .06}


def approved_stands(stand_paths, base_data):
    wanted = set(stand_paths.values())
    sources = {key(item['nativePath']): item for manifest in OWNED for item in read(manifest)['items']
               if key(item['nativePath']) in wanted}
    compare = base_data.resolve() != ORIGINAL.resolve()
    if compare:
        data, _, rows = package(base_data)
        indexed = {key(row['path']): row for row in rows}
    result = {}
    for ident, path in stand_paths.items():
        item = sources[path]
        native = ROOT / item['file']
        art = native.read_bytes()
        if digest(art) != item['sha256'] or (compare and READER.unpack_resource(data, indexed[path])[0] != art):
            raise ValueError(f'Pinned package does not contain the expected original standing pose: {ident}')
        result[ident] = (native, art)
    return result


def own_opener(ident, source, stock_stand, stock_frame, frame):
    path, owned = source
    native_base, _ = CODEC['inspect_native'](stock_stand, metadata_only=True)
    reference = CODEC['decode_native_frame'](stock_stand, native_base['frames'][0])
    same_pose = reference.tobytes() == stock_frame.tobytes()
    if ident == 14106:
        same_pose = native_base['frames'][0]['frameOffset'] == frame['frameOffset']
    if reference.size != stock_frame.size or not same_pose:
        raise ValueError('Native kiosk no longer opens in its exact standing pose')
    owned_base, _ = CODEC['inspect_native'](owned, metadata_only=True)
    art = CODEC['decode_native_frame'](owned, owned_base['frames'][0])
    target = MAP['coverage'](stock_frame.getchannel('A'))
    original_alpha = art.getchannel('A')
    for gamma in (1, .85, .7, .6):
        art.putalpha(original_alpha.point(lambda opacity: round(255 * (opacity / 255) ** gamma)))
        edge, fill = ERROR(target, art.getchannel('A').point(ALPHA_LUT))
        if art.size == stock_frame.size and edge <= 1 and fill <= .12:
            return art, {'ownedStandingOpener': record(path), 'alphaGamma': gamma}
    raise ValueError('The original kiosk opener has incompatible dimensions or matte')


def render(ident, tiles, before, frames, standing, stock_standing):
    result, evidence, cells = {}, [], {}
    tag, cell_ids = STAGES[ident]
    columns, _ = ATLAS[tag]
    for frame, cell in zip(frames, cell_ids, strict=True):
        position = frame['index']
        stock_here = CODEC['decode_native_frame'](before, frame)
        fingerprint = digest(stock_here.tobytes())
        if cell in cells:
            donor, expected, previous = cells[cell]
            if expected != (stock_here.size, fingerprint):
                raise ValueError(f'Incompatible native poses for {ident}/{position}')
            layers, trace = result[donor], {**previous, 'repeatsFrame': donor}
        elif ident in (9013, 14106) and position == 0:
            layers, trace = own_opener(ident, standing, stock_standing, stock_here, frame)
            cells[cell] = (position, (stock_here.size, fingerprint), trace)
        else:
            y, x = divmod(cell, columns)
            source, region = tiles[tag][y][x]
            inset = CLOUD_INSET.get((ident, position))
            if inset:
                with Image.open(source) as atlas:
                    l, t, r, b = FIT['visible_alpha'](atlas.crop(region)).getbbox()
                nudge = round((r - l) * inset)
                left, top, _, _ = region
                region = left + l + nudge, top + t, left + r - nudge, top + b
            layers, trace = FIT['authored_window']((source, region), stock_here,
                                                 additional_radii=(-12, -16, -20, -26, -32))
            cells[cell] = (position, (stock_here.size, fingerprint), trace)
        result[position] = layers
        evidence.append({**trace, 'stockAlpha': MAP['coverage'](stock_here.getchannel('A'))})
    output, _, decoded = CODEC['replace_frames'](before, result)
    return output, decoded, evidence


def build(check, client, base_data):
    sources, receipts = RAIL['capture_masters'](HERE, ATLAS)
    packed, _, rows = package(ORIGINAL)
    index = {key(row['path']): row for row in rows}
    with ZipFile(UTIL['ARCHIVE']) as archive:
        registry = archive.read(UTIL['REGISTRY'])
    specs = {}
    for ident, spec, error in MAP['native_sources'](STAGES, independently_registered=True):
        if error or not any(pos['count'] for pos in spec['mapUses']):
            raise ValueError(f'Map placement could not be established for {ident}: {error}')
        specs[ident] = spec
    if client:
        MAP['verify_live_maps']({'items': list(specs.values())}, client)
    stand_paths = {ident: key(spec['nativePath']) for ident, spec in specs.items()}
    approved = approved_stands(stand_paths, base_data)
    board = Image.new('RGBA', (600, 117 * len(STAGES)), '#294038')
    labels = ImageDraw.Draw(board)
    tracks, items, contracts = [], [], []

    for line, ident in enumerate(STAGES):
        stand_path = stand_paths[ident]
        trigger_path = stand_path.replace('_stand.img', '_trigger.img')
        if trigger_path not in specs[ident]['otherSourceStates']:
            raise ValueError(f'No trigger sibling for {ident}')
        binding = FIRST['registration'](registry, ident)
        entry = index[trigger_path]
        stock_standing, _ = READER.unpack_resource(packed, index[stand_path])
        raw, compressed = READER.unpack_resource(packed, entry)
        metadata, _ = CODEC['inspect_native'](raw, metadata_only=True)
        frames = metadata['frames']
        if any(frame['empty'] or frame['pixelMode'] != 3 for frame in frames):
            raise ValueError(f'The trigger sequence is incompletely decoded: {ident}')
        try:
            output, decoded, art = render(ident, sources, raw, frames, approved[ident], stock_standing)
        except ValueError as error:
            raise ValueError(f'{ident} art fit failed: {error}') from error
        local = HERE / str(ident)
        payload = write(local / Path(trigger_path).name, output, check)
        common = {'nativePath': entry['path'].replace('\\', '/'), 'sourceSha256': digest(raw),
                  'sourcePacked': True, 'sourceLoose': False}
        exports, prev = [], 0
        for original, (frame, pixels), evidence in zip(frames, decoded, art, strict=True):
            n, start = frame['index'], frame['pixelDataOffset']
            alpha = pixels.getchannel('A')
            edge, fill = ERROR(evidence['stockAlpha'], alpha)
            if (frame['frameOffset'] != original['frameOffset'] or output[prev:start] != raw[prev:start]
                    or edge > 1 or fill > .12):
                raise ValueError(f'Trigger readback differs from native envelope: {ident}/{n}')
            prev = start + frame['pixelByteLength']
            evidence.update(index=n,nativeOffset=frame['frameOffset'],nativeAlpha=MAP['coverage'](alpha),
                            maxEdgeDelta=edge,maxFillDelta=fill)
            exports.append({'index': n, **write_png(local / f'trigger-{n:02d}.png', pixels, check)})
            x, y = n * 100, line * 117
            board.alpha_composite(pixels,(x + (100 - pixels.width)//2, y + 111 - pixels.height))
            labels.text((x+5,y+5),f'{ident} / {n}',fill='#f4e7c5')
        if len(raw) != len(output) or raw[prev:] != output[prev:]:
            raise ValueError(f'Trailing bytes or native length changed: {ident}')
        tracks.append({'elementId': ident, 'nativePath': common['nativePath'], 'standing': record(approved[ident][0]),
                       'registry': binding, 'placements': specs[ident]['mapUses'], 'frames': art})
        items.append({**common, **payload, 'frames': exports})
        contracts.append({**common,'sourcePackageEntry':entry,'sourceCompressedSha256':compressed,'metadata':metadata})

    review = write_png(HERE / 'native-contact.png', board, check)
    evidence = write_json(HERE / 'art-evidence.json', {'schemaVersion': 1, 'review': review, 'generation': receipts,
                          'triggerRegistryPath': UTIL['REGISTRY'], 'triggerRegistrySha256': digest(registry),
                          'tracks': tracks}, check)
    write_json(HERE / 'manifest.json', {'schemaVersion': 1, 'evidence': evidence, 'items': items}, check)
    return items, contracts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--verify-client-maps', type=Path)
    parser.add_argument('--base-data', type=Path, default=ORIGINAL)
    parser.add_argument('--overlay', choices=('hide-props-fixture-v1','hide-props-live-v1'), default='hide-props-fixture-v1')
    args = parser.parse_args()
    items, contracts = build(args.check, args.verify_client_maps, args.base_data)
    manifest, contract = PROP['overlay'](HERE / args.overlay, args.base_data, items, contracts, args.check)
    if args.fixture:
        UTIL['fixture'](args.base_data, manifest, contract, args.check)
    print(f"Verified {len(items)} original concealment sequences and {sum(len(row['frames']) for row in items)} poses.")


if __name__ == '__main__':
    main()
