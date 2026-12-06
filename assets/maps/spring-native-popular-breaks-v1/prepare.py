"""Build native destruction sequences for five frequently placed, registered props."""

import argparse
from pathlib import Path
import runpy

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
FIT = runpy.run_path(str(HERE.parent / 'spring-native-treasure-break-props-v1/prepare.py'))
MAP = runpy.run_path(str(HERE.parent / 'spring-native-transparent-props-wave-v3/prepare.py'))
UTIL, CODEC, READER, ORIGINAL = (FIT[name] for name in ('UTIL', 'CODEC', 'READER', 'ORIGINAL'))
ROOT = MAP['ROOT']
write, write_png, write_json = (UTIL[name] for name in ('write', 'write_png', 'write_json'))
digest, package, record = UTIL['digest'], UTIL['package'], UTIL['record']
key, coverage = MAP['key'], MAP['coverage']
ATLAS = {'arena-stones': (3, 2), 'ore-blocks': (4, 2), 'ice-slab': (2, 1), 'ore-loose': (2, 1),
         'ice-loose': (1, 1)}
TRACKS = {
    11002: ('arena-stones', (0, 1, 2)),
    11003: ('arena-stones', (3, 4, 5)),
    4004: ('ore-blocks', (0, 1, 2)),
    4012: ('ore-blocks', (4, 5, 6, 7)),
    17103: ('ice-slab', (None, 0, 1)),
}
ICE_STAND = (ROOT / 'assets/native-client-maps/town-common-v1/decoded/object/mapElem/common/'
             'elem103_stand/frame-000.png')
REVISED_FRAMES = {(4004, 1): ('ore-loose', 0), (4004, 2): ('ore-loose', 1), (17103, 2): ('ice-loose', 0)}


def get_artwork():
    artwork = {}
    for name, (columns, rows) in ATLAS.items():
        path = HERE / f'{name}-master.png'
        generation = UTIL['read'](path.with_suffix('.png.generation.json'))
        if record(path)['sha256'] != generation['sha256']:
            raise ValueError(f'Master bytes differ from generation receipt: {path.name}')
        with Image.open(path) as image:
            if image.mode != 'RGBA':
                raise ValueError(f'Master does not have straight alpha: {path.name}')
            low, high = image.getchannel('A').getextrema()
            if low != 0 or high < 248:
                raise ValueError(f'Master needs empty gutters and nearly opaque paint: {path.name}')
            width, height = image.size
        artwork[name] = [(path, (x * width // columns, y * height // rows,
                                (x + 1) * width // columns, (y + 1) * height // rows))
                         for y in range(rows) for x in range(columns)]
    return artwork


def exact_standing(stock, entry, baseline):
    payload, _ = READER.unpack_resource(stock, entry)
    info, _ = CODEC['inspect_native'](payload, metadata_only=True)
    pixels = CODEC['decode_native_frame'](payload, info['frames'][0])
    if pixels.size != baseline.size or pixels.tobytes() != baseline.tobytes():
        raise ValueError('Ice slab destruction opener no longer matches source standing pixels')
    with Image.open(ICE_STAND) as original:
        return original.convert('RGBA'), {'source': record(ICE_STAND), 'reusedExactStandingPixels': True}


def build(check, client):
    mapping = {}
    for ident, spec, error in MAP['native_sources'](set(TRACKS), independently_registered=True):
        if error:
            raise ValueError(f'Map object {ident}: {error}')
        mapping[ident] = spec
    if client:
        MAP['verify_live_maps']({'items': list(mapping.values())}, client)
    stock, _, entries = package(ORIGINAL)
    by_path = {key(row['path']): row for row in entries}
    art = get_artwork()
    board = Image.new('RGBA', (608, 142 * len(TRACKS)), '#274237')
    label = ImageDraw.Draw(board)
    resources, contracts, evidence = [], [], []

    for row_number, (ident, (atlas, slots)) in enumerate(TRACKS.items()):
        spec = mapping[ident]
        standing = key(spec['nativePath'])
        path = standing.replace('_stand.img', '_die.img')
        if path not in spec['otherSourceStates']:
            raise ValueError(f'Artwork state is not registered for this object: {ident}')
        entry = by_path[path]
        native_path = entry['path'].replace('\\', '/')
        source, stream = READER.unpack_resource(stock, entry)
        info, _ = CODEC['inspect_native'](source, metadata_only=True)
        frames = info['frames']
        if len(slots) != len(frames) or any(f['empty'] or f['pixelMode'] != 3 for f in frames):
            raise ValueError(f'Unexpected frame count or native pixel mode: {native_path}')
        pictures, statistics = {}, []
        for frame, slot in zip(frames, slots, strict=True):
            before = CODEC['decode_native_frame'](source, frame)
            if slot is None:
                rendered, provenance = exact_standing(stock, by_path[standing], before)
            else:
                drawing, cell = REVISED_FRAMES.get((ident, frame['index']), (atlas, slot))
                rendered, provenance = FIT['authored_window'](art[drawing][cell], before)
            pictures[frame['index']] = rendered
            statistics.append({**provenance, 'sourceAlpha': coverage(before.getchannel('A'))})
        art_bytes, _, decoded = CODEC['replace_frames'](source, pictures)
        previous_end = 0
        results = []
        for (frame, rgba), stats in zip(decoded, statistics, strict=True):
            start, position = frame['pixelDataOffset'], frame['index']
            if art_bytes[previous_end:start] != source[previous_end:start] or frame['frameOffset'] != frames[position]['frameOffset']:
                raise ValueError(f'Nonpixel frame bytes or offset differ: {native_path}')
            previous_end = start + frame['pixelByteLength']
            matte = coverage(rgba.getchannel('A'))
            for before, after in zip(stats['sourceAlpha'], matte, strict=True):
                if (max(abs(a - b) for a, b in zip(before['box'], after['box'], strict=True)) > 1
                        or abs(after['pixels'] / before['pixels'] - 1) > .12):
                    raise ValueError(f'Encoded alpha differs: {native_path} frame {position}')
            preview = write_png(HERE / str(ident) / f'die-{position:02d}.png', rgba, check)
            results.append({'index': position, **preview})
            stats.update(frame=position, frameOffset=frame['frameOffset'], readbackAlpha=matte)
            x, y = position * 150 + 6, row_number * 142
            label.text((x, y + 6), f'{ident} / {position + 1}', fill='#e8ddbb')
            review = rgba.resize((rgba.width * 2, rgba.height * 2), Image.Resampling.NEAREST)
            board.alpha_composite(review, (x + (142 - review.width) // 2, y + 140 - review.height))
        if art_bytes[previous_end:] != source[previous_end:] or len(art_bytes) != len(source):
            raise ValueError(f'Native trailer or packed length changed: {native_path}')
        fields = {'nativePath': native_path, 'sourceSha256': digest(source), 'sourcePacked': True, 'sourceLoose': False}
        output = write(HERE / str(ident) / Path(native_path).name, art_bytes, check)
        resources.append({**fields, **output, 'frames': results})
        contracts.append({**fields, 'sourcePackageEntry': entry, 'sourceCompressedSha256': stream, 'metadata': info})
        evidence.append({'elementId': ident, 'nativePath': native_path, 'frames': statistics})

    preview = write_png(HERE / 'native-contact.png', board, check)
    write_json(HERE / 'art-evidence.json', {'schemaVersion': 1, 'review': preview, 'tracks': evidence,
               'placementById': {str(ident): spec['mapUses'] for ident, spec in mapping.items()}}, check)
    return resources, contracts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--verify-client-maps', type=Path)
    parser.add_argument('--base-data', type=Path, default=ORIGINAL)
    parser.add_argument('--overlay', choices=('popular-break-fixture-v1', 'popular-break-live-v1'),
                        default='popular-break-fixture-v1')
    args = parser.parse_args()
    items, contracts = build(args.check, args.verify_client_maps)
    pack, index, entries = package(args.base_data)
    by_path = {key(row['path']): row for row in entries}
    for source in contracts:
        entry = by_path[key(source['nativePath'])]
        original, stream = READER.unpack_resource(pack, entry)
        if (entry, digest(original), stream) != (source['sourcePackageEntry'], source['sourceSha256'],
                                                 source['sourceCompressedSha256']):
            raise ValueError(f'Proposed installation base modified source slot: {source["nativePath"]}')
    out = HERE / args.overlay
    contract = {'schemaVersion': 1, 'sourceArchiveSha256': 'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7',
                'sourcePackage': {'sha256': digest(pack)}, 'sourceIndex': {'sha256': digest(index)}, 'items': contracts}
    receipt = write_json(out / 'source-contract.json', contract, args.check)
    manifest = out / 'manifest.json'
    write_json(manifest, {'schemaVersion': 1, 'purpose': 'Original arena, gold ore and ice slab destruction',
                          'sourceContract': receipt, 'items': items}, args.check)
    if args.fixture:
        UTIL['fixture'](args.base_data, manifest, contract, args.check)
    print(f"Verified {len(items)} destruction resources and {sum(len(i['frames']) for i in items)} native frame slots.")


if __name__ == '__main__':
    main()
