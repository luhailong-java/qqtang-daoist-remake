"""Paint and register the original letter-and-heart and ivory skull footsteps."""

import argparse
from io import BytesIO
import json
from pathlib import Path
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
HEART = runpy.run_path(str(HERE.parent / 'spring-native-heart-pair-footprints-v1/prepare.py'))
M, CODEC, READER, IO, STARTER = (HEART[name] for name in ('M', 'C', 'READER', 'IO', 'STARTER'))
GEOMETRY = HERE / 'source-geometry.json'
OVERLAY = HERE / 'letter-skull-loose-overlay-v1'
ITEMS = {1074: (7, '1074-love-iu-trail', 3), 1118: (9, '1118-ivory-skull-trail', 2)}

# Pixel-scale reinterpretations of the approved inventory motifs.
ART = {
    'I': ('..ddd..', '.dgggd.', 'dglllqd', '.dglqd.', '..dlq..', '..dlq..',
          '..dlq..', '.dglqd.', 'dglllld', '.dqqqd.'),
    'heart': ('..dd...dd..', '.dglq.dggd.', 'dghhlqglhqd', 'dghhlllhhqd', 'dglhhhhhlqd',
              '.dglhhhlqd.', '..dglhlqd..', '...dglqd...', '....dqd....', '.....d.....'),
    'U': ('dd.....dd', 'dg.....gd', 'dg.....gd', 'dg.....gd', 'dg.....gd',
          'dgl...lgd', '.dglglqd.', '.dgglqd..', '..dddd...'),
    'skull': ('..edddd...', '.egblllde.', 'eglbblllee', 'dgdddldlld', 'dlddllldld',
              'dlllhlllld', '.dllhllld.', '..dlldld..', '..degdd...'),
}
LOVE = (
    {'d': '#92482c', 'g': '#f1af4f', 'l': '#ffde89', 'h': '#f37d6b', 'q': '#db7651'},
    {'d': '#91482c', 'g': '#eda74a', 'l': '#ffdc8c', 'h': '#f18a74', 'q': '#d56b48'},
    {'d': '#8c472b', 'g': '#efb659', 'l': '#ffe293', 'h': '#f0796d', 'q': '#d87850'},
    {'d': '#934d31', 'g': '#f1aa56', 'l': '#ffdfa1', 'h': '#ed7e71', 'q': '#d46e53'},
)
SKULLS = (
    {'d': '#735c3a', 'e': '#6fa28a', 'g': '#e8ba77', 'b': '#fff1ca', 'l': '#ead5a6', 'h': '#bf9567'},
    {'d': '#6b573b', 'e': '#479680', 'g': '#e6bd7f', 'b': '#fff5d2', 'l': '#ead8af', 'h': '#b48e61'},
    {'d': '#745940', 'e': '#72a99a', 'g': '#edbc84', 'b': '#fff1d0', 'l': '#eed9b0', 'h': '#c59478'},
    {'d': '#6f5744', 'e': '#528b79', 'g': '#dfb584', 'b': '#fff2cc', 'l': '#edcea1', 'h': '#b98b65'},
)


def source_geometry():
    catalog = M['load'](STARTER['CATALOG'])
    rows = {row['item_id']: row for row in catalog['items']}
    originals, items = {}, []
    with ZipFile(STARTER['ARCHIVE']) as archive:
        prefix = STARTER['PREFIX']
        digest = IO['digest'](archive.read(catalog['sourceMember']))
        if digest != catalog['sourceMemberSha256']:
            raise ValueError('Native footprint registry differs')
        size = archive.getinfo(prefix + 'data/object.pkg').file_size
        entries = READER.parse_index(archive.read(prefix + 'data/object.idx'), size)['entries']
        packed = {entry['path'].replace('\\', '/').casefold() for entry in entries}
        for item, (native, slug, part_count) in ITEMS.items():
            catalog_row = rows[item]
            paths = [f'object/footprint/footprint{native}_{action}.img' for action in ('stand', 'walk')]
            if (catalog_row['category'] != 'footprint' or catalog_row['resource_id'] != native
                    or set(paths) & packed or not set(paths) <= set(catalog_row['installed_files'])):
                raise ValueError(f'Native footprint route differs at {item}')
            stand, walk = (archive.read(prefix + path) for path in paths)
            meta, _ = CODEC['inspect_native'](stand, metadata_only=True)
            if stand != walk or (meta['version'], meta['directions'], meta['declaredCanvas'],
                                 meta['frameCount'], meta['trailingByteLength']) != (65536, 4, [40, 40], 24, 0):
                raise ValueError(f'The paired native banks differ at {item}')
            originals.update(dict.fromkeys(paths, stand))
            stamps, hashes = [], set()
            for frame in meta['frames']:
                alpha = CODEC['decode_native_frame'](stand, frame).getchannel('A')
                parts = HEART['clusters'](alpha)
                plateau = [v for v, n in enumerate(alpha.histogram()) if v and n]
                if (len(parts) != part_count or len(plateau) != 1 or frame['pixelMode'] != 3
                        or frame['encodedPixelSha256'] in hashes):
                    raise ValueError(f'A native footprint phase differs at {item}/{frame["index"]}')
                hashes.add(frame['encodedPixelSha256'])
                if part_count == 3:
                    ranks = sorted(parts, key=lambda part: part['pixels'])
                    if len({p['pixels'] for p in ranks}) != part_count:
                        raise ValueError('The letter stamp ranks are ambiguous')
                    for shape, part in zip(('I', 'U', 'heart'), ranks, strict=True):
                        part['glyph'] = shape
                else:
                    for part in parts:
                        part['glyph'] = 'skull'
                stamps.append({'index': frame['index'], 'offset': frame['frameOffset'],
                               'size': [frame['width'], frame['height']], 'alpha': plateau[0], 'stamps': parts})
            icon = ROOT / 'assets/items/footprints/icons' / f'{slug}.png'
            receipt = icon.with_suffix('.png.provenance.json')
            icon_record = IO['record'](icon)
            if IO['read'](receipt)['sha256'] != icon_record['sha256']:
                raise ValueError(f'Original footprint icon provenance differs at {item}')
            items.append({'itemId': item, 'resourceId': native, 'nativePaths': paths,
                          'sourceSha256': IO['digest'](stand), 'sourceMetadata': meta,
                          'nonPixelChunks': IO['framing'](stand, meta['frames']), 'frames': stamps,
                          'originalArt': icon_record, 'provenance': IO['record'](receipt)})
        exe = IO['digest'](archive.read(prefix + 'Client.exe'))
    return {'schemaVersion': 1, 'sourceArchiveSha256': catalog['sourceArchiveSha256'],
            'catalogMemberSha256': digest, 'clientExeSha256': exe, 'items': items}, originals


def stamp(shape, size, opacity, direction):
    palette = (LOVE if shape != 'skull' else SKULLS)[direction]
    rows = ART[shape]
    tile = Image.new('RGBA', (len(rows[0]), len(rows)))
    draw = ImageDraw.Draw(tile)
    for y, row in enumerate(rows):
        if len(row) != tile.width:
            raise ValueError(f'Uneven artwork matrix for {shape}')
        for x, color in enumerate(row):
            if color != '.':
                draw.point((x, y), fill=palette[color])
    tile = tile.resize(size, Image.Resampling.NEAREST)
    tile.putalpha(tile.getchannel('A').point(lambda a: opacity if a else 0))
    return tile


def render(entry, check):
    item = entry['itemId']
    for key in ('originalArt', 'provenance'):
        M['checked'](entry[key])
    original = bytearray(entry['sourceMetadata']['byteLength'])
    for chunk in entry['nonPixelChunks']:
        data = bytes.fromhex(chunk['hex'])
        start = chunk['offset']
        original[start:start + len(data)] = data
    replacements = {}
    for frame in entry['frames']:
        picture = Image.new('RGBA', frame['size'])
        for part in frame['stamps']:
            x, y, right, bottom = part['box']
            glyph = stamp(part['glyph'], (right - x, bottom - y), frame['alpha'], frame['index'] // 6)
            picture.paste(glyph, (x, y))
        replacements[frame['index']] = picture
    binary, _, decoded = CODEC['replace_frames'](bytes(original), replacements)
    after, _ = CODEC['inspect_native'](binary, metadata_only=True)
    if IO['framing'](binary, after['frames']) != entry['nonPixelChunks']:
        raise ValueError(f'Non-pixel framing changed at {item}')
    phases = {frame['encodedPixelSha256'] for frame in after['frames']}
    if len(phases) != 24:
        raise ValueError(f'Expected 24 distinct encoded footprint phases at {item}, got {len(phases)}')
    frames, previews = [], []
    for ((slot, picture), source) in zip(decoded, entry['frames'], strict=True):
        alpha = picture.getchannel('A')
        plateau = [v for v, n in enumerate(alpha.histogram()) if v and n]
        count = sum(alpha.histogram()[1:])
        target = sum(p['pixels'] for p in source['stamps'])
        if (plateau != [source['alpha']] or slot['frameOffset'] != source['offset']
                or not .62 * target <= count <= 1.35 * target):
            raise ValueError(f'Native footprint fade, offset or visible area changed at {item}/{slot["index"]}')
        image = Image.new('RGBA', (40, 40))
        image.alpha_composite(picture, tuple(slot['frameOffset']))
        previews.append(image)
        frames.append({'index': slot['index'],
                       **IO['png_write'](HERE / str(item) / 'frames' / f'{slot["index"]:02}.png', picture, check),
                       'nativeOffset': slot['frameOffset'], 'alphaPlateau': source['alpha']})
    bank = [{**IO['write'](HERE / str(item) / Path(path).name, binary, check),
             'nativePath': path, 'sourceSha256': entry['sourceSha256'],
             'sourceLoose': True, 'sourcePacked': False, 'frames': frames} for path in entry['nativePaths']]
    return bank, previews


def review(items, check):
    board = Image.new('RGBA', (1040, 384), '#263931')
    phases = [Image.new('RGBA', (680, 112), '#263931') for _ in range(6)]
    draw = ImageDraw.Draw(board)
    for item_index, (item_id, images) in enumerate(items):
        for index, image in enumerate(images):
            facing, phase = divmod(index, 6)
            enlarged = image.resize((78, 78), Image.Resampling.NEAREST)
            x, y = item_index * 520 + phase * 86, facing * 96
            board.alpha_composite(enlarged, (x, y))
            draw.text((x + 5, y + 80), f'{item_id} {facing + 1}.{phase + 1}', '#e8d7ae')
            phases[phase].alpha_composite(enlarged, (item_index * 340 + facing * 84, 13))
            ImageDraw.Draw(phases[phase]).text((item_index * 340 + facing * 84 + 3, 92),
                                               f'{item_id} / {facing + 1}', '#e8d7ae')
    buffer = BytesIO()
    phases[0].save(buffer, format='PNG', save_all=True, append_images=phases[1:],
                   duration=(105, 105, 105, 105, 105, 230), loop=0, disposal=0, blend=0)
    return {'nativeContact': IO['png_write'](HERE / 'native-contact.png', board, check),
            'fadePreview': IO['write'](HERE / 'native-fade.png', buffer.getvalue(), check)}


def fixture(manifest, record, originals, check, output=OVERLAY):
    def install(client, *opts):
        result = subprocess.run([sys.executable, '-B', 'scripts/install-native-ui.py', '--client-root',
                                 str(client), '--manifest', str(manifest), *opts],
                                cwd=ROOT, encoding='utf-8', capture_output=True, check=True)
        return json.loads(result.stdout.splitlines()[-1])

    with TemporaryDirectory(prefix='letter-skull-footprint-fixture-') as path:
        client = Path(path)
        sentinel = b'Isolated fixture marker for the native loose art installer.'
        (client / 'Client.exe').write_bytes(sentinel)
        for native, binary in originals.items():
            destination = client / native
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(binary)
        check_only, applied = install(client), install(client, '--apply')
        expected = {row['nativePath']: row['sha256'] for row in IO['read'](manifest)['items']}
        installed = {path: IO['digest']((client / path).read_bytes()) for path in expected}
        repeat, restored = install(client, '--apply'), install(client, '--restore')
        if (check_only['patchedLooseResources'] != len(originals) or check_only['patchedPackedResources']
                or not applied['applied'] or installed != expected or not repeat['alreadyInstalled']
                or restored['restoredFiles'] != len(originals)
                or (client / 'Client.exe').read_bytes() != sentinel
                or any((client / native).read_bytes() != binary for native, binary in originals.items())):
            raise ValueError('Isolated install, readback, repeat or restore fails')
    IO['json_write'](output / 'fixture-receipt.json', {'schemaVersion': 1, 'manifest': record,
                     'installedSha256ByPath': installed, 'preflightApplyIdempotencyAndRestorationVerified': True,
                     'nativeRuntimeVerified': False}, check)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--capture', action='store_true')
    cli.add_argument('--check', action='store_true')
    cli.add_argument('--verify-source', action='store_true')
    cli.add_argument('--fixture', action='store_true')
    cli.add_argument('--verify-client', type=Path)
    args = cli.parse_args()
    if args.capture or args.verify_source or args.fixture:
        geometry, originals = source_geometry()
        IO['json_write'](GEOMETRY, geometry, args.check or not args.capture)
    geometry = IO['read'](GEOMETRY)
    paths, gallery = [], []
    for entry in geometry['items']:
        items, frames = render(entry, args.check)
        paths.extend(items)
        gallery.append((entry['itemId'], frames))
    review_files = review(gallery, args.check)
    contract = IO['json_write'](OVERLAY / 'source-contract.json', {
        'schemaVersion': 1, 'sourceArchiveSha256': geometry['sourceArchiveSha256'],
        'items': [{'nativePath': path, 'sourcePacked': False, 'sourceLoose': True,
                   'sourceSha256': entry['sourceSha256'], 'metadata': entry['sourceMetadata']}
                  for entry in geometry['items'] for path in entry['nativePaths']]}, args.check)
    manifest = OVERLAY / 'manifest.json'
    manifest_record = IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': __doc__,
                                       'sourceContract': contract, 'items': paths}, args.check)
    IO['json_write'](HERE / 'manifest.json', {'schemaVersion': 1, 'sourceGeometry': IO['record'](GEOMETRY),
                      'nativeReview': review_files, 'items': paths}, args.check)
    if args.fixture:
        fixture(manifest, manifest_record, originals, args.check)
    if args.verify_client:
        HEART['verify_client'](args.verify_client, geometry, paths)
    print(f'{len(paths)} native footprint paths, {sum(len(path["frames"]) for path in paths)} occupied positions')


if __name__ == '__main__':
    main()
