"""Fit the original Clear Sky halo to the exact registered native stand and walk windows."""

import argparse
from configparser import RawConfigParser
import json
from pathlib import Path
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SHARED = runpy.run_path(str(HERE.parent / 'spring-native-sun-moon-head-hearts-v1/prepare.py'))
IO, CODEC, READER = (SHARED[key] for key in ('IO', 'CODEC', 'READER'))
SOURCE = HERE / 'source-geometry.json'
OVERLAY = HERE / 'clear-sky-halo-loose-overlay-v1'
PATHS = [f'object/thadorn/thadorn76_{action}.img' for action in ('stand', 'walk')]
ICON = ROOT / 'assets/items/head-adornments/icons/2938-ivory-cyan-angel-halo.png'
PHASES = (
    # Ring width, height, local center Y, roll angle, radiance.
    (55, 16, 14, -2, 0.74),
    (57, 17, 14, 1, 0.94),
    (58, 16, 15, 3, 1.00),
    (60, 13, 8, 2, 0.88),
    (57, 14, 9, 0, 0.67),
    (48, 15, 10, -2, 0.60),
)
STAR_CROPS = ((34, 50, 70, 88), (188, 59, 214, 87), (47, 170, 70, 194), (190, 180, 212, 205))


def capture():
    registry = IO['read'](SHARED['CATALOG'])
    row, = (item for item in registry['items'] if item['item_id'] == 2938)
    if row['category'] != 'thadorn' or row['resource_id'] != 76 or not set(PATHS) <= set(row['installed_files']):
        raise ValueError('Clear Sky halo catalogue binding differs')
    with ZipFile(SHARED['ARCHIVE']) as archive:
        prefix = SHARED['PREFIX']
        registry_sha = IO['digest'](archive.read(registry['sourceMember']))
        if registry_sha != registry['sourceMemberSha256']:
            raise ValueError('Fixed registry bytes differ')
        raw_index = archive.read(prefix + 'data/object.idx')
        pkg_size = archive.getinfo(prefix + 'data/object.pkg').file_size
        packed = {row['path'].replace('\\', '/').lower() for row in READER.parse_index(raw_index, pkg_size)['entries']}
        if set(PATHS) & packed:
            raise ValueError('Clear Sky halo has a packed path')
        stand, walk = (archive.read(prefix + path) for path in PATHS)
        layer_path = 'object/player/player_z.ini'
        layer_raw = archive.read(prefix + layer_path)
        exe_sha = IO['digest'](archive.read(prefix + 'Client.exe'))
    metadata, _ = CODEC['inspect_native'](stand, metadata_only=True)
    if stand != walk or (metadata['declaredCanvas'], metadata['directions'], metadata['frameCount'],
                         metadata['trailingByteLength'], metadata['version']) != ([100, 100], 4, 24, 0, 65536):
        raise ValueError('Clear Sky halo stand/walk geometry differs')
    frames, images = SHARED['banks'](metadata, stand)
    layers = {actor: {layer: IO['record'](path) for layer, path in files.items()}
              for actor, files in SHARED['ACTORS'].items()}
    original_overlap = measure(frames, images, SHARED['load_actors'](layers))
    layer_ini = RawConfigParser()
    layer_ini.read_string(layer_raw.decode('gb18030'))
    parts = ('leg', 'cloth', 'face', 'hair', 'cap', 'thadorn')
    order = [sorted(parts, key=lambda part: layer_ini.getint('walk', f'{part}_z_{direction}'))
             for direction in SHARED['DIRECTIONS']]
    if not all(row[-1] == 'thadorn' for row in order):
        raise ValueError('Clear Sky halo layer depth differs')
    provenance = IO['record'](ICON.with_name(ICON.name + '.provenance.json'))
    art = IO['record'](ICON)
    if IO['read'](SHARED['checked'](provenance))['sha256'] != art['sha256']:
        raise ValueError('The original source art no longer matches its provenance')
    return {
        'schemaVersion': 1, 'itemId': 2938, 'resourceId': 76,
        'sourceArchiveSha256': registry['sourceArchiveSha256'], 'catalogMemberSha256': registry_sha,
        'clientExeSha256': exe_sha, 'sourceSha256': IO['digest'](stand), 'nativePaths': PATHS,
        'art': art, 'provenance': provenance, 'metadata': metadata, 'frames': frames,
        'nativeHeaderChunks': IO['framing'](stand, metadata['frames']), 'previewRoleLayers': layers,
        'previewLayerOrder': order, 'layerDepthConfig': {'nativePath': layer_path, 'sha256': IO['digest'](layer_raw)},
        'sourceFaceOverlap': original_overlap,
    }, dict.fromkeys(PATHS, stand)


def measure(frames, images, actors):
    result = []
    for name, layers in actors.items():
        for frame, image in zip(frames, images, strict=True):
            index = frame['index']
            fpos, fimg = layers['face'][index]
            face = Image.new('RGBA', (100, 100))
            face.alpha_composite(fimg, tuple(fpos))
            result.append({'actor': name, 'index': index, 'alpha': SHARED['coverage'](image, face, frame['nativeOffset'])})
    return result


def paint(icon, sparkles, frame):
    width, height = frame['size']
    direction, phase = divmod(frame['index'], 6)
    span, lift, center_y, tilt, energy = PHASES[phase]
    # The forward/back variation changes projected ellipse depth while keeping the canopy clear.
    tilt = tilt + (0 if direction == 0 else -2)
    ring = icon.resize((min(span, width - 2) * 4, lift * 4), Image.Resampling.LANCZOS)
    ring = ring.rotate(tilt, resample=Image.Resampling.BICUBIC, expand=True)
    ring = ring.resize((min(width - 1, round(ring.width/4)), round(ring.height/4)), Image.Resampling.LANCZOS).convert('RGBA')
    left = (width-ring.width)//2
    top = center_y-ring.height//2
    if top < 0 or top + ring.height > height:
        raise ValueError(f'Painted halo falls outside its frame at phase {phase}')
    image = Image.new('RGBA', (width, height))
    image.alpha_composite(ring, (left, top))
    center = left + ring.width//2
    opening = image.getchannel('A').crop((center-5, center_y-1, center+6, center_y+2))
    if not any(x < 32 for x in opening.tobytes()):
        raise ValueError(f'Clear Sky halo lost its open center at phase {phase}')
    points = ((5 + phase, 1 + phase//3), (width - 8, 1 + (phase+1)%3),
              (2 + phase%3, height - 7), (width - 6 - phase%3, height - 6))
    for index, (spark, (x, y)) in enumerate(zip(sparkles, points, strict=True)):
        side = max(4, round((8 if index < 2 else 6) * energy))
        stamp = spark.resize((side, side), Image.Resampling.LANCZOS).convert('RGBA')
        stamp.putalpha(stamp.getchannel('A').point(lambda a: round(a * energy)))
        image.alpha_composite(stamp, (min(x, width-side), min(y, height-side)))
    return image


def build(source, check):
    template = bytearray(source['metadata']['byteLength'])
    for header in source['nativeHeaderChunks']:
        raw = bytes.fromhex(header['hex'])
        begin = header['offset']
        template[begin:begin+len(raw)] = raw
    with Image.open(SHARED['checked'](source['art'])) as icon:
        icon = icon.convert('RGBa')
        ring = icon.crop((16, 89, 240, 167))
        sparks = [icon.crop(rect) for rect in STAR_CROPS]
    artwork = {}
    for frame in source['frames']:
        index, repeat, mirror = (frame[k] for k in ('index', 'repeatOf', 'mirrorOf'))
        if index != repeat:
            artwork[index] = artwork[repeat]
        elif mirror is not None:
            artwork[index] = ImageOps.mirror(artwork[mirror])
        else:
            artwork[index] = paint(ring, sparks, frame)
    output, _, decoded = CODEC['replace_frames'](bytes(template), artwork)
    result, _ = CODEC['inspect_native'](output, metadata_only=True)
    if IO['framing'](output, result['frames']) != source['nativeHeaderChunks']:
        raise ValueError('Native halo non-pixel bytes differ')
    repeats, planes, exports = {}, [], []
    for frame, ref, (_, image) in zip(result['frames'], source['frames'], decoded, strict=True):
        index = frame['index']
        if (repeats.setdefault(frame['encodedPixelSha256'], index) != ref['repeatOf']
                or list(frame['frameOffset']) != ref['nativeOffset'] or list(image.size) != ref['size']
                or ref['mirrorOf'] is not None and image.tobytes() != ImageOps.mirror(planes[ref['mirrorOf']]).tobytes()):
            raise ValueError(f'The native halo frame relationship differs at {index}')
        planes.append(image)
        exports.append({'index': index, **IO['png_write'](HERE/'frames'/f'{index:02}.png', image, check)})
    items = [{**IO['write'](HERE/Path(path).name, output, check), 'nativePath': path, 'sourcePacked': False,
              'sourceLoose': True, 'sourceSha256': source['sourceSha256'], 'frames': exports} for path in PATHS]
    return items, planes


def review(source, images, check):
    actors = SHARED['load_actors'](source['previewRoleLayers'])
    overlap = measure(source['frames'], images, actors)
    for new, before in zip(overlap, source['sourceFaceOverlap'], strict=True):
        if new['actor'] != before['actor'] or new['index'] != before['index']:
            raise ValueError('Clear Sky halo overlap samples lost alignment')
        if any(new['alpha'][key] > count for key, count in before['alpha'].items()):
            raise ValueError(f'Halo has new face coverage at {new["actor"]}/{new["index"]}: {new["alpha"]}, source {before["alpha"]}')
    board = Image.new('RGB', (1104, 452), '#263933')
    labels = ImageDraw.Draw(board)
    for actor_index, (name, layers) in enumerate(actors.items()):
        for frame, image in zip(source['frames'], images, strict=True):
            direction, phase = divmod(frame['index'], 6)
            x, y = actor_index * 552 + phase * 92, direction * 113
            tile = Image.new('RGBA', (100, 100), '#455b4f' if actor_index == 0 else '#765a36')
            for layer in source['previewLayerOrder'][direction]:
                if layer in layers:
                    offset, actor_image = layers[layer][frame['index']]
                    tile.alpha_composite(actor_image, tuple(offset))
            tile.alpha_composite(image, tuple(frame['nativeOffset']))
            board.paste(tile.crop((6, 0, 94, 86)).convert('RGB'), (x+2, y+12))
            labels.text((x+3, y+98), f'{name} {direction+1}.{phase+1}', fill='#ffefd0')
    contact = IO['png_write'](HERE/'native-contact.png', board, check)
    return IO['json_write'](HERE/'render-evidence.json', {
        'schemaVersion': 1, 'nativeContact': contact, 'sourceFaceOverlap': source['sourceFaceOverlap'],
        'authoredFaceOverlap': overlap, 'nativeRuntimeVerified': False, 'userVisualAccepted': False,
    }, check)


def fixture(manifest, record, originals, check):
    with TemporaryDirectory(prefix='clear-sky-halo-') as tmp:
        client = Path(tmp)
        sentinel = b'Loose frame fixture, not a client executable.'
        (client/'Client.exe').write_bytes(sentinel)
        for path, raw in originals.items():
            destination = client/path
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(raw)

        def install(*args):
            proc = subprocess.run([sys.executable, '-B', 'scripts/install-native-ui.py', '--client-root',
                                   str(client), '--manifest', str(manifest), *args], cwd=ROOT,
                                  encoding='utf-8', capture_output=True, check=True)
            return json.loads(proc.stdout.splitlines()[-1])

        dry = install()
        apply = install('--apply')
        hashes = {name: IO['digest']((client/name).read_bytes()) for name in originals}
        expected = {row['nativePath']: row['sha256'] for row in IO['read'](manifest)['items']}
        same = install('--apply')
        restore = install('--restore')
        if (dry['patchedLooseResources'] != 2 or dry['patchedPackedResources'] != 0 or not apply['applied']
                or not same.get('alreadyInstalled') or restore['restoredFiles'] != 2 or hashes != expected
                or (client/'Client.exe').read_bytes() != sentinel
                or any((client/name).read_bytes() != raw for name, raw in originals.items())):
            raise ValueError('Clear Sky halo isolation, installation or restoration differs')
    IO['json_write'](OVERLAY/'fixture-receipt.json', {
        'schemaVersion': 1, 'manifest': record, 'installedSha256ByPath': hashes,
        'preflightApplyIdempotencyAndRestorationVerified': True,
        'nativeRuntimeVerified': False, 'userVisualAccepted': False,
    }, check)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--capture', action='store_true')
    parser.add_argument('--verify-source', action='store_true')
    parser.add_argument('--verify-client', type=Path)
    parser.add_argument('--fixture', action='store_true')
    args = parser.parse_args()
    originals = None
    if args.capture or args.verify_source or args.fixture:
        data, originals = capture()
        IO['json_write'](SOURCE, data, args.check or not args.capture)
    source = IO['read'](SOURCE)
    items, images = build(source, args.check)
    evidence = review(source, images, args.check)
    contract = IO['json_write'](OVERLAY/'source-contract.json', {
        'schemaVersion': 1, 'sourceArchiveSha256': source['sourceArchiveSha256'],
        'items': [{'nativePath': path, 'sourceLoose': True, 'sourcePacked': False,
                   'sourceSha256': source['sourceSha256'], 'metadata': source['metadata']} for path in PATHS],
    }, args.check)
    IO['json_write'](HERE/'manifest.json', {'schemaVersion': 1, 'sourceGeometry': IO['record'](SOURCE),
                     'renderEvidence': evidence, 'items': items}, args.check)
    manifest = OVERLAY/'manifest.json'
    record = IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': __doc__,
                             'sourceContract': contract, 'items': items}, args.check)
    if args.fixture:
        fixture(manifest, record, originals, args.check)
    if args.verify_client:
        SHARED['verify_client'](args.verify_client, source, items)
    print('Clear Sky halo verified: 2 native routes, 48 positions, no added face overlap.')


if __name__ == '__main__':
    main()
