"""Compile original rail, chest and common-relief damage art into native animation slots."""

import argparse
from pathlib import Path
import runpy

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
FIT = runpy.run_path(str(HERE.parent / 'spring-native-treasure-break-props-v1/prepare.py'))
MAP = runpy.run_path(str(HERE.parent / 'spring-native-transparent-props-wave-v3/prepare.py'))
UTIL, CODEC, READER, ORIGINAL = (FIT[name] for name in ('UTIL', 'CODEC', 'READER', 'ORIGINAL'))
write, write_png, write_json = (UTIL[name] for name in ('write', 'write_png', 'write_json'))
digest, package, record = UTIL['digest'], UTIL['package'], UTIL['record']
key, coverage = MAP['key'], MAP['coverage']
ATLASES = {'commons': (2, 3), 'rail-and-mine': (3, 2), 'rail-opening': (1, 1)}
TRACKS = {
    17100: ('commons', (None, 0, 1)),
    17102: ('commons', (None, 2, 3)),
    17104: ('commons', (None, 4, 5)),
    14114: ('rail-and-mine', (0, 1)),
    4008: ('rail-and-mine', (3, 4, 5)),
}
REVIEWED_COMMONS = MAP['ROOT'] / 'assets/native-client-maps/town-common-v1/decoded/object/mapElem/common'
OPENING_IMAGES = {
    17100: HERE.parent / 'spring-native-transparent-props-wave-v3/17100/native-00.png',
    17102: REVIEWED_COMMONS / 'elem102_stand/frame-000.png',
    17104: REVIEWED_COMMONS / 'elem104_stand/frame-000.png',
}
FINE_MATTE_RADII = {(14114, 1): (-12,)}
REVISED = {(14114, 0): ('rail-opening', 0)}

def source_cells():
    cells, receipts = {}, []
    for name, (columns, rows) in ATLASES.items():
        path = HERE / f'{name}-master.png'
        receipt = UTIL['read'](path.with_suffix('.png.generation.json'))
        if record(path)['sha256'] != receipt['sha256']:
            raise ValueError(f'Master and generation evidence differ: {path.name}')
        with Image.open(path) as image:
            if image.mode != 'RGBA':
                raise ValueError(f'Master lacks straight-alpha RGBA: {path.name}')
            low, high = image.getchannel('A').getextrema()
            if low != 0 or high < 248:
                raise ValueError(f'Master needs clear gutters and near-opaque paint: {path.name}')
            width, height = image.size
        cells[name] = [(path, (x * width // columns, y * height // rows,
                               (x + 1) * width // columns, (y + 1) * height // rows))
                       for y in range(rows) for x in range(columns)]
        receipts.append(record(path.with_suffix('.png.generation.json')))
    return cells, receipts


def standing_opening(ident, pack, entry, baseline):
    data, _ = READER.unpack_resource(pack, entry)
    metadata, _ = CODEC['inspect_native'](data, metadata_only=True)
    standing = CODEC['decode_native_frame'](data, metadata['frames'][0])
    if standing.size != baseline.size or standing.tobytes() != baseline.tobytes():
        raise ValueError('Source common destruction opener differs from its standing frame')
    path = OPENING_IMAGES[ident]
    with Image.open(path) as image:
        return image.convert('RGBA'), {'source': record(path), 'reusedExactStandingPixels': True}


def build(check, verified_client):
    cells, receipts = source_cells()
    pack, _, rows = package(ORIGINAL)
    entries = {key(row['path']): row for row in rows}
    specs = {}
    catalog = MAP['catalog']()
    for ident, spec, error in MAP['native_sources'](set(TRACKS), independently_registered=True):
        if error or catalog[ident]['lifeTime'] != 1:
            raise ValueError(f'Map object {ident} does not identify a destructible prop: {error}')
        specs[ident] = spec
    if verified_client:
        MAP['verify_live_maps']({'items': list(specs.values())}, verified_client)

    contact = Image.new('RGBA', (592, 145 * len(TRACKS)), '#294237')
    labels = ImageDraw.Draw(contact)
    patches, contracts, metrics = [], [], []
    for row, (ident, (atlas, slots)) in enumerate(TRACKS.items()):
        spec = specs[ident]
        stand_key = key(spec['nativePath'])
        state = stand_key.replace('_stand.img', '_die.img')
        if state not in spec['otherSourceStates']:
            raise ValueError(f'Destruction path is not registered for object {ident}')
        entry = entries[state]
        native_path = entry['path'].replace('\\', '/')
        data, stream = READER.unpack_resource(pack, entry)
        metadata, _ = CODEC['inspect_native'](data, metadata_only=True)
        frames = metadata['frames']
        if len(frames) != len(slots) or any(f['empty'] or f['pixelMode'] != 3 for f in frames):
            raise ValueError(f'Unexpected native frame layout: {native_path}')
        pictures, registration = {}, []
        for frame, slot in zip(frames, slots, strict=True):
            baseline = CODEC['decode_native_frame'](data, frame)
            if slot is None:
                image, source = standing_opening(ident, pack, entries[stand_key], baseline)
            else:
                drawing, region = REVISED.get((ident, frame['index']), (atlas, slot))
                radii = FINE_MATTE_RADII.get((ident, frame['index']), ())
                image, source = FIT['authored_window'](cells[drawing][region], baseline, additional_radii=radii)
            pictures[frame['index']] = image
            registration.append({**source, 'sourceAlpha': coverage(baseline.getchannel('A'))})

        binary, _, decoded = CODEC['replace_frames'](data, pictures)
        last = 0
        exported = []
        for (frame, rgba), evidence in zip(decoded, registration, strict=True):
            position, offset = frame['index'], frame['pixelDataOffset']
            if data[last:offset] != binary[last:offset] or frame['frameOffset'] != frames[position]['frameOffset']:
                raise ValueError(f'Nonpixel frame bytes or offset differ: {native_path}')
            last = offset + frame['pixelByteLength']
            alpha = coverage(rgba.getchannel('A'))
            for before, after in zip(evidence['sourceAlpha'], alpha, strict=True):
                if (max(abs(a - b) for a, b in zip(before['box'], after['box'], strict=True)) > 1
                        or abs(after['pixels'] / before['pixels'] - 1) > .12):
                    raise ValueError(f'Encoded alpha differs: {native_path} frame {position}')
            evidence.update(frame=position, frameOffset=frame['frameOffset'], readbackAlpha=alpha)
            png = write_png(HERE / str(ident) / f'die-{position:02d}.png', rgba, check)
            exported.append({'index': position, **png})
            x, y = position * 146 + 5, row * 145
            labels.text((x + 5, y + 7), f'{ident} / {position + 1}', fill='#e9dfb9')
            review = rgba.resize((rgba.width * 2, rgba.height * 2), Image.Resampling.NEAREST)
            contact.alpha_composite(review, (x + (140 - review.width) // 2, y + 143 - review.height))
        if len(data) != len(binary) or data[last:] != binary[last:]:
            raise ValueError(f'Native length or trailer differs: {native_path}')
        fields = {'nativePath': native_path, 'sourceSha256': digest(data), 'sourcePacked': True, 'sourceLoose': False}
        output = write(HERE / str(ident) / Path(native_path).name, binary, check)
        patches.append({**fields, **output, 'frames': exported})
        contracts.append({**fields, 'sourcePackageEntry': entry, 'sourceCompressedSha256': stream,
                          'metadata': metadata})
        metrics.append({'elementId': ident, 'nativePath': native_path, 'frames': registration})
    evidence = write_png(HERE / 'native-contact.png', contact, check)
    write_json(HERE / 'art-evidence.json', {'schemaVersion': 1, 'review': evidence, 'tracks': metrics,
               'generationReceipts': receipts,
               'placementById': {str(i): spec['mapUses'] for i, spec in specs.items()}}, check)
    return patches, contracts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--verify-client-maps', type=Path)
    parser.add_argument('--base-data', type=Path, default=ORIGINAL)
    parser.add_argument('--overlay', choices=('rail-relief-stone-fixture-v1', 'rail-relief-stone-live-v1'),
                        default='rail-relief-stone-fixture-v1')
    args = parser.parse_args()
    items, contracts = build(args.check, args.verify_client_maps)
    pack, index, rows = package(args.base_data)
    entries = {key(row['path']): row for row in rows}
    for source in contracts:
        entry = entries[key(source['nativePath'])]
        original, stream = READER.unpack_resource(pack, entry)
        if (entry, digest(original), stream) != (source['sourcePackageEntry'], source['sourceSha256'],
                                                 source['sourceCompressedSha256']):
            raise ValueError(f'Base changed source slot: {source["nativePath"]}')
    folder = HERE / args.overlay
    contract = {'schemaVersion': 1, 'sourceArchiveSha256': 'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7',
                'sourcePackage': {'sha256': digest(pack)}, 'sourceIndex': {'sha256': digest(index)}, 'items': contracts}
    proof = write_json(folder / 'source-contract.json', contract, args.check)
    manifest = folder / 'manifest.json'
    write_json(manifest, {'schemaVersion': 1, 'purpose': 'Original rail, chest and common relief destruction',
                          'sourceContract': proof, 'items': items}, args.check)
    if args.fixture:
        UTIL['fixture'](args.base_data, manifest, contract, args.check)
    print(f"Verified {len(items)} destruction resources and {sum(len(i['frames']) for i in items)} native frame slots.")


if __name__ == '__main__':
    main()
