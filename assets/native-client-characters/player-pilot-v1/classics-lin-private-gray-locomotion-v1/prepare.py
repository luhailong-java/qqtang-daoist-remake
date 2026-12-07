"""Derive the six registered gray locomotion banks from owned Role15 layers."""

import argparse
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
PILOTS = HERE.parent
BODY = runpy.run_path(str(PILOTS / 'classics-lin-private-body-motion-v1/prepare.py'))
IO, NATIVE = BODY['IO'], BODY['NATIVE']
REF = BODY['ROOT'] / '.artifacts/reference-inputs'
SOURCE = HERE / 'source-contract.json'
LAYERS = {
    'hair': (5, 13, 'classics-lin-private-crown-motion-v1', 'classics-lin-private-crown-motion-v1'),
    'cloth': (13, 22, 'classics-lin-neck-collar-v3', 'classics-lin-private-costume-motion-v1'),
    'leg': (17, 27, 'classics-lin-private-boots-v1', 'classics-lin-private-costume-motion-v1'),
}


def native_entries():
    for layer, (_, _, stand, walk) in LAYERS.items():
        for action, group in (('stand', stand), ('walk', walk)):
            color = BODY['native_path'](layer, action)
            yield layer, action, color, color.removesuffix('.img') + '_m.img', group


def route(executable):
    binary = BODY['BINARY']
    binary['check_binary'](executable)
    read, u32 = binary['pe_reader'](executable), binary['u32']
    if (read(0x447BE9, 5) != bytes.fromhex('2580000000')
            or read(0x447D06, 2) != bytes.fromhex('740c')
            or read(0x798E54, 28).split(b'\0')[0] != rb'object\%s\%s%d_%s_m.img'
            or read(0x425425, 3) != bytes.fromhex('83e27f')):
        raise ValueError('Expected native optional filename or ordinary action encoding changed')
    categories = {}
    for layer, (slot, kind, _, _) in LAYERS.items():
        dispatch = u32(read(0x426BC1 + slot * 4, 4))
        format_case = read(0x447FCE + kind - 1, 1)[0]
        if (read(dispatch + 8, 2) != bytes((0x6A, kind))
                or u32(read(0x447FAA + format_case * 4, 4)) != 0x447CFC):
            raise ValueError(f'{layer} no longer dispatches to the shared variant formatter')
        categories[layer] = kind
    return {'sourceExecutableSha256': binary['EXE_SHA'], 'typedLayerCategories': categories,
            'formatterVariantBit': '0x80', 'formatterAddress': '0x447bd0', 'filenameCaseAddress': '0x447cfc',
            'ordinaryActionEncoderMasksModifier': True, 'runtimeSelectionObserved': False}


def native_frames(raw):
    images, frames = BODY['read_frames'](raw)
    return images, frames


def groups(images, frames):
    seen = {}
    return [seen.setdefault((image.size, IO['digest'](image.tobytes()), tuple(frame['frameOffset'])), slot)
            for slot, (image, frame) in enumerate(zip(images, frames, strict=True))]


def encoded_groups(frames):
    seen = {}
    return [seen.setdefault((frame['width'], frame['height'], frame['encodedPixelSha256']), frame['index'])
            for frame in frames]


def capture():
    index = (REF / 'object.idx').read_bytes()
    package = (REF / 'object.pkg').read_bytes()
    indexed = BODY['indexed_paths'](index, len(package))
    if IO['digest'](index) != BODY['BINARY']['SOURCE_INDEX_SHA']:
        raise ValueError('Expected the pinned original package index')
    with ZipFile(BODY['ARCHIVE']) as archive:
        dispatch = route(archive.read(BODY['PREFIX'] + 'Client.exe'))
        loose = {name.casefold() for name in archive.namelist()}
    sources = []
    for layer, action, normal, variant, _ in native_entries():
        if BODY['PREFIX'].casefold() + variant in loose or variant not in indexed:
            raise ValueError(f'Expected an original packed-only gray asset: {variant}')
        original, zip_sha = NATIVE['reader'].unpack_resource(package, indexed[variant])
        metadata, _ = NATIVE['inspect_native'](original, metadata_only=True)
        images, frames = native_frames(original)
        slots = 4 if action == 'stand' else 24
        if (metadata['declaredCanvas'], metadata['directions'], len(frames)) != ([100, 100], 4, slots):
            raise ValueError(f'Changed source frame shape: {variant}')
        aliases = groups(images, frames)
        if aliases != encoded_groups(frames):
            raise ValueError(f'Original gray encoded and decoded aliases differ: {variant}')
        sources.append({'nativePath': variant, 'normalPath': normal, 'layer': layer, 'action': action,
                        'sourceSha256': IO['digest'](original), 'sourcePacked': True, 'sourceLoose': False,
                        'sourcePackageEntry': indexed[variant], 'sourceCompressedSha256': zip_sha,
                        'sourceAliases': aliases, 'framing': IO['framing'](original, frames),
                        'metadata': metadata})
    return {'schemaVersion': 1, 'sourceArchiveSha256': NATIVE['reader'].ARCHIVE_SHA256,
            'sourcePackage': {'sha256': IO['digest'](package)}, 'sourceIndex': {'sha256': IO['digest'](index)},
            'route': dispatch, 'items': sources}


def donor_record(group, path):
    file = PILOTS / group / 'manifest.json'
    manifest = IO['read'](file)
    if 'container' in manifest and manifest['nativePath'] == path:
        return manifest['container']
    donor, = [item for item in manifest['items'] if item['nativePath'] == path]
    return {key: donor[key] for key in ('file', 'sha256')}


def fit(donor, donor_slot, gray_slot):
    position = [a - b for a, b in zip(donor_slot['frameOffset'], gray_slot['frameOffset'], strict=True)]
    canvas = Image.new('RGBA', (gray_slot['width'], gray_slot['height']))
    canvas.alpha_composite(donor, tuple(position))
    luminance = ImageOps.grayscale(canvas)
    return Image.merge('RGBA', (luminance, luminance, luminance, canvas.getchannel('A')))


def build(source, check, live=None):
    paths = {row['nativePath']: row for row in source['items']}
    items, proof, review_rows = [], [], []
    if live:
        live_package = (live / 'data/object.pkg').read_bytes()
        live_entries = BODY['indexed_paths']((live / 'data/object.idx').read_bytes(), len(live_package))
    for layer, action, normal, variant, group in native_entries():
        legacy = paths[variant]
        ref = donor_record(group, normal)
        raw = BODY['COMPOSITE']['checked_file'](ref).read_bytes()
        painted, donor_slots = native_frames(raw)
        frames = legacy['metadata']['frames']
        if len(painted) != len(frames):
            raise ValueError(f'Original color and gray frame counts disagree: {variant}')
        template = {'byteLength': legacy['metadata']['byteLength'], 'framing': legacy['framing'],
                    'directionCount': legacy['metadata']['directions'], 'frameCount': len(frames),
                    'frames': [{'index': f['index'], 'size': [f['width'], f['height']], 'offset': f['frameOffset'],
                                'pixelMode': f['pixelMode']} for f in frames]}
        aligned = {slot: fit(painted[representative], donor_slots[representative], target)
                   for slot, (target, representative) in enumerate(zip(frames, legacy['sourceAliases'], strict=True))}
        compiled, decoded = IO['encode'](template, aligned)
        _, encoded = native_frames(compiled)
        if groups(decoded, frames) != legacy['sourceAliases'] or encoded_groups(encoded) != legacy['sourceAliases']:
            raise ValueError(f'Native gray alias geometry changed: {variant}')
        checks, pngs = [], []
        for frame, pixel in zip(frames, decoded, strict=True):
            statistics = IO['measure'](pixel)
            chroma = max((max(r, g, b) - min(r, g, b)
                          for r, g, b, a in pixel.get_flattened_data() if a >= 8), default=0)
            if statistics['32']['visiblePixels'] < 4 or chroma > 8:
                raise ValueError(f'Gray output acquired an unexpected empty frame or a cast: {variant} {frame["index"]}')
            checks.append({'frame': frame['index'], 'actorOffset': frame['frameOffset'],
                           'grayVisibleAlpha': statistics, 'maxChroma': chroma})
            frame_file = HERE / 'frames' / layer / action / f'{frame["index"]:02d}.png'
            pngs.append({'index': frame['index'], **IO['png_write'](frame_file, pixel, check)})
        item = IO['write'](HERE / 'candidate' / variant, compiled, check)
        if live:
            for key, accepted in ((normal, {ref['sha256']}), (variant, {legacy['sourceSha256'], item['sha256']})):
                contents = NATIVE['reader'].unpack_resource(live_package, live_entries[key])[0]
                if (live / key).exists() or IO['digest'](contents) not in accepted:
                    raise ValueError(f'Active normal or candidate counterpart does not resolve: {key}')
        items.append({key: legacy[key] for key in ('nativePath', 'sourceSha256', 'sourcePacked', 'sourceLoose')}
                     | item | {'frames': pngs})
        proof.append({'nativePath': variant, 'normalPath': normal, 'normalSource': ref,
                      'pixelAliases': legacy['sourceAliases'], 'frames': checks})
        review_rows.append((layer, action, decoded))
    return items, proof, review_rows


def review(rows):
    board = Image.new('RGB', (784, len(rows) * 100), '#26352f')
    board.paste('#dfdbcd', (392, 0, 784, board.height))
    labels = ImageDraw.Draw(board)
    for row, (layer, action, images) in enumerate(rows):
        stride = len(images) // 4
        position = 0 if stride == 1 else 2
        for direction in range(4):
            sample = images[direction * stride + position]
            zoom = sample.resize((sample.width * 2, sample.height * 2), Image.Resampling.NEAREST)
            for column in (0, 392):
                board.paste(zoom, (column + direction * 98 + (98 - zoom.width) // 2, row * 100 + 4), zoom)
        for column, color in ((0, '#ecdcc2'), (392, '#34443c')):
            labels.text((column + 8, row * 100 + 85), f'{layer} {action}', fill=color)
    return board


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--verify-source', action='store_true')
    parser.add_argument('--verify-client', type=Path)
    args = parser.parse_args()
    if args.verify_source or not args.check:
        source = capture()
        IO['json_write'](SOURCE, source, args.check)
    else:
        source = IO['read'](SOURCE)
    items, proof, rows = build(source, args.check, args.verify_client)
    evidence = IO['json_write'](HERE / 'readback.json', {'items': proof,
        'preview': IO['png_write'](HERE / 'gray-contact.png', review(rows), args.check)}, args.check)
    IO['json_write'](HERE / 'manifest.json', {'schemaVersion': 1, 'roleId': 15, 'purpose': 'Original gray locomotion companions',
                     'sourceContract': IO['record'](SOURCE), 'readback': evidence, 'items': items}, args.check)
    print('Role15 gray locomotion: 6 registered banks, 84 frame positions, all native gray aliases preserved.')


if __name__ == '__main__':
    main()
