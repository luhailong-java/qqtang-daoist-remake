"""Bake original optional destruction art into two existing, inactive map banks."""

from argparse import ArgumentParser
from itertools import combinations
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FIELD = runpy.run_path(str(HERE.parent / 'spring-native-field-breaks-v1/prepare.py'))
UTIL, FIT, CODEC, READER, MAP = (FIELD[name] for name in ('UTIL', 'FIT', 'CODEC', 'READER', 'MAP'))
digest, key, coverage = (FIELD[name] for name in ('digest', 'key', 'coverage'))
TRACKS = {6008: ('field/elem8', 3), 5026: ('water/elem26', 4)}
REGISTRY = 'object/mapElem/mapElem.py'
FIXED_ARCHIVE = FIELD['ORIGINAL']


def require(condition, message):
    if not condition:
        raise ValueError(message)


def source_proof(client):
    package, index, entries = UTIL['package'](FIXED_ARCHIVE)
    by_path = {key(entry['path']): entry for entry in entries}
    active_bank = None
    if client:
        installed, _, rows = UTIL['package'](client / 'data')
        active_bank = installed, {key(entry['path']): entry for entry in rows}
    with ZipFile(MAP['SOURCE_ARCHIVE']) as archive:
        member = MAP['MAP_PREFIX'].removesuffix('map/')
        registry = archive.read(member + REGISTRY)
        require(index == archive.read(member + 'data/object.idx'), 'The fixed object index changed')
    require(not client or (client / REGISTRY).read_bytes() == registry, 'The installed map registry differs')
    catalog = MAP['catalog']()
    found = {}
    for ident, row, error in MAP['native_sources'](TRACKS, independently_registered=True):
        require(not error, f'Element {ident} has no fixed placement binding: {error}')
        lifetime = catalog[ident]['lifeTime']
        require(lifetime == -1, f'Element {ident} is no longer registered as non-destructible')
        path = f'object/mapelem/{TRACKS[ident][0]}_die.img'
        require(path in row['otherSourceStates'], f'Element {ident} has no corresponding die bank')
        entry = by_path[path]
        raw, sha = READER.unpack_resource(package, entry)
        if client:
            installed, live_index = active_bank
            require(not (client / path).exists() and READER.unpack_resource(installed, live_index[path])[0] == raw,
                    f'The installed optional bank differs: {path}')
        meta, _ = CODEC['inspect_native'](raw, metadata_only=True)
        require(meta['version'] == 65536 and meta['directions'] == 1 and not meta['trailingByteLength']
                and meta['frameCount'] == TRACKS[ident][1]
                and all(not slot['empty'] and slot['pixelMode'] == 3 for slot in meta['frames']),
                f'Unexpected native frame envelope at {path}')
        found[ident] = {'nativePath': entry['path'].replace('\\', '/'), 'sourceSha256': digest(raw),
                        'sourceCompressedSha256': sha, 'sourcePacked': True, 'sourceLoose': False,
                        'elementId': ident, 'lifeTime': lifetime, 'metadata': meta, 'sourcePackageEntry': entry,
                        'mapUses': row['mapUses'], 'mapElementOffset': row['mapElementOffset']}, raw
    require(set(found) == TRACKS.keys(), 'An exact optional map-bank source is missing')
    return found, {'sourcePackage': {'sha256': digest(package)}, 'sourceIndex': {'sha256': digest(index)},
                   'registry': {'nativePath': REGISTRY, 'sha256': digest(registry)}}


def encode(ident, source, raw, check):
    folder = HERE / str(ident)
    master = folder / 'break-master.png'
    generated = master.with_suffix('.png.generation.json')
    receipt = UTIL['read'](generated)
    require(receipt['sha256'] == UTIL['record'](master)['sha256'], f'Unpinned authored artwork: {ident}')
    for ref in receipt['references'] + [receipt['prompt']]:
        require(UTIL['record'](ROOT / ref['file'])['sha256'] == ref['sha256'], f'Source reference changed: {ref}')
    with Image.open(master) as sheet:
        require(sheet.mode == 'RGBA' and sheet.getchannel('A').getextrema() == (0, 255), f'No own alpha: {ident}')
        width, height = sheet.size
    frames = source['metadata']['frames']
    count = len(frames)
    authored, alignment = {}, []
    for i, frame in enumerate(frames):
        region = (i * width // count, 0, (i + 1) * width // count, height)
        before = CODEC['decode_native_frame'](raw, frame)
        picture, placement = FIT['authored_window']((master, region), before, additional_radii=(-14, 14, -24, 24))
        authored[i] = picture
        alignment.append({'geometry': placement, 'beforeAlpha': coverage(before.getchannel('A'))})
    output, metadata, decoded = CODEC['replace_frames'](raw, authored)
    require(len(output) == len(raw), f'Native byte length changed for {ident}')
    output_frames, evidence, preview = [], [], []
    cursor = 0
    for (frame, pixels), expected, registration in zip(decoded, frames, alignment, strict=True):
        start = frame['pixelDataOffset']
        require(output[cursor:start] == raw[cursor:start] and frame['frameOffset'] == expected['frameOffset'],
                f'Native offsets or geometry changed for {ident}/{frame["index"]}')
        cursor = start + frame['pixelByteLength']
        i = frame['index']
        rgba = UTIL['write_png'](folder / f'die-{i:02}.png', pixels, check)
        output_frames.append({'index': i, **rgba})
        evidence.append({'index': i, **registration, 'nativeOffset': frame['frameOffset'],
                         'nativeSize': [frame['width'], frame['height']],
                         'actualAlpha': coverage(pixels.getchannel('A'))})
        preview.append((frame['frameOffset'], pixels))
    require(output[cursor:] == raw[cursor:], f'Native trailing data changed for {ident}')
    for a, b in combinations(range(count), 2):
        before = frames[a]['encodedPixelSha256'] == frames[b]['encodedPixelSha256']
        after = metadata['frames'][a]['encodedPixelSha256'] == metadata['frames'][b]['encodedPixelSha256']
        require(before == after, f'Native frame alias changed for {ident}/{a}/{b}')
    file = UTIL['write'](folder / Path(source['nativePath']).name, output, check)
    common = {label: source[label] for label in ('nativePath', 'sourceSha256', 'sourcePacked', 'sourceLoose')}
    return {**common, 'elementId': ident, **file, 'frames': output_frames}, evidence, preview


def build(check, verify_client, fixture):
    sources, stamps = source_proof(verify_client)
    board = Image.new('RGBA', (512, 355), '#253b36')
    labels = ImageDraw.Draw(board)
    items, written, references = [], {}, {}
    for row, ident in enumerate(TRACKS):
        source, raw = sources[ident]
        item, proof, preview = encode(ident, source, raw, check)
        items.append(item)
        written[ident] = proof
        references[ident] = UTIL['record'](HERE / str(ident) / 'break-master.png.generation.json')
        labels.text((8, 16 + row * 169), f'{ident}  |  optional die art', fill='#eddfbd')
        for index, ((x, y), image) in enumerate(preview):
            tile = image.resize((image.width * 2, image.height * 2), Image.Resampling.NEAREST)
            board.alpha_composite(tile, (8 + index * 125 + x * 2, 31 + row * 169 + y * 2))
    notice = 'Optional offline art only. Both registered map elements have LifeTime=-1.'
    art = UTIL['write_png'](HERE / 'native-contact.png', board, check)
    render = UTIL['write_json'](HERE / 'render-evidence.json', {
        'schemaVersion': 1, 'originalGeneration': references, 'framesByElement': written, 'preview': art}, check)
    contract = {'schemaVersion': 1, **stamps, 'items': [sources[ident][0] for ident in TRACKS]}
    contract_ref = UTIL['write_json'](HERE / 'source-contract.json', contract, check)
    manifest = HERE / 'manifest.json'
    UTIL['write_json'](manifest, {'schemaVersion': 1, 'purpose': notice, 'sourceContract': contract_ref,
                                  'renderEvidence': render, 'items': items, 'nativeRuntimeVerified': False}, check)
    if fixture:
        UTIL['fixture'](FIXED_ARCHIVE, manifest, contract, check)
    print('Verified 2 optional map die banks and 7 original native frame positions')


if __name__ == '__main__':
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('--check', action='store_true')
    cli.add_argument('--fixture', action='store_true')
    cli.add_argument('--verify-client-sources', type=Path)
    args = cli.parse_args()
    build(args.check, args.verify_client_sources, args.fixture)
