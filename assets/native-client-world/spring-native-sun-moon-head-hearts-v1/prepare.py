"""Build the original sun and moon ornaments in their registered native stand and walk banks."""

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
IO = runpy.run_path(str(ROOT / 'assets/maps/spring-native-tutorial-bun-completion-v1/standing/native_frame_codec.py'))
CODEC = IO['NATIVE']
READER = CODEC['reader']
CATALOG = ROOT / 'references/qqtang-item-data/catalog.json'
ARCHIVE = ROOT / '.artifacts/reference-inputs/QQTang-Local-v1.3.4.zip'
PREFIX = 'QQTang-Local/runtime/client-patched/'
ICON_DIR = ROOT / 'assets/items/head-adornments/icons'
PILOT = ROOT / 'assets/native-client-characters/player-pilot-v1'
SOURCE = HERE / 'source-geometry.json'
OVERLAY = HERE / 'head-hearts-loose-overlay-v1'
ITEMS = {
    3931: (92, '3931-warm-jade-sun-heart', (16, 20, 241, 235), (-9, -5, -1, 3, 7, 11)),
    3932: (93, '3932-ivory-jade-moon-heart', (15, 33, 198, 222), (-7, -3, 1, 5, 2, -2)),
}
ACTORS = {
    'Guan Yu': {
        'leg': PILOT / 'classics-guan-yu-native-robe-motion-v1/walk/leg10101_walk.img',
        'cloth': PILOT / 'classics-guan-yu-native-robe-motion-v1/walk/cloth10101_walk.img',
        'face': PILOT / 'classics-guan-yu-native-head-motion-v1/walk/face10101_walk.img',
        'hair': PILOT / 'classics-guan-yu-native-head-motion-v1/walk/hair10101_walk.img',
    },
    'Zhao Yun': {
        name: PILOT / f'classics-zhao-yun-native-default-walk-v1/walk/{name}10401_walk.img'
        for name in ('leg', 'cloth', 'face', 'hair', 'cap')
    },
}
DIRECTIONS = ('right', 'up', 'left', 'down')
LIMITS = (32, 128)


def checked(record):
    path = (ROOT / record['file']).resolve(strict=True)
    if not path.is_relative_to(ROOT) or IO['record'](path) != record:
        raise ValueError(f'Authored input differs: {path}')
    return path


def banks(info, raw):
    references, rendered, frames = {}, [], []
    for frame in info['frames']:
        index = frame['index']
        image = CODEC['decode_native_frame'](raw, frame)
        if frame['pixelMode'] != 3 or frame['empty']:
            raise ValueError('A head heart needs an occupied RGB565 / Alpha32 image at each position')
        other_side = index - 12
        mirror = None
        if 12 <= index < 18:
            reference = ImageOps.mirror(rendered[other_side])
            if reference.size != image.size or reference.tobytes() != image.tobytes():
                raise ValueError(f'Expected exact mirror at source position {index}')
            mirror = other_side
        rendered.append(image)
        frames.append({
            'index': index,
            'size': list(image.size),
            'nativeOffset': list(frame['frameOffset']),
            'repeatOf': references.setdefault(frame['encodedPixelSha256'], index),
            'mirrorOf': mirror,
            'sourceAlpha': IO['measure'](image),
        })
    return frames, rendered


def capture():
    registry = IO['read'](CATALOG)
    rows, originals = [], {}
    with ZipFile(ARCHIVE) as archive:
        if IO['digest'](archive.read(registry['sourceMember'])) != registry['sourceMemberSha256']:
            raise ValueError('Unexpected fixed catalog member')
        exe_hash = IO['digest'](archive.read(PREFIX + 'Client.exe'))
        layer_path = 'object/player/player_z.ini'
        layer_raw = archive.read(PREFIX + layer_path)
        layer_config = RawConfigParser()
        layer_config.read_string(layer_raw.decode('gb18030'))
        parts = ('leg', 'cloth', 'face', 'hair', 'cap', 'thadorn')
        depths = [{part: layer_config.getint('walk', f'{part}_z_{direction}') for part in parts}
                  for direction in DIRECTIONS]
        orders = [sorted(parts, key=depth.get) for depth in depths]
        if not all(order[-1] == 'thadorn' for order in orders):
            raise ValueError('The registered head layer ordering differs')
        index = archive.read(PREFIX + 'data/object.idx')
        size = archive.getinfo(PREFIX + 'data/object.pkg').file_size
        packed = {row['path'].replace('\\', '/').lower() for row in READER.parse_index(index, size)['entries']}
        for item, (resource, icon, crop, _) in ITEMS.items():
            native = [f'object/thadorn/thadorn{resource}_{action}.img' for action in ('stand', 'walk')]
            entry, = (entry for entry in registry['items'] if entry['item_id'] == item)
            if (
                entry['category'] != 'thadorn' or entry['resource_id'] != resource
                or not set(native) <= set(entry['installed_files']) or set(native) & packed
            ):
                raise ValueError(f'Head adornment registration differs for item {item}')
            for path in native:
                originals[path] = archive.read(PREFIX + path)
            stand, walk = (originals[path] for path in native)
            if stand != walk:
                raise ValueError(f'Stand and walk are independent for item {item}')
            info, _ = CODEC['inspect_native'](stand, metadata_only=True)
            if (info['version'], info['declaredCanvas'], info['directions'], info['frameCount'], info['trailingByteLength']) != (65536, [100, 100], 4, 24, 0):
                raise ValueError(f'Unexpected native frame geometry for item {item}')
            frames, _ = banks(info, stand)
            art = IO['record'](ICON_DIR / f'{icon}.png')
            provenance = IO['record'](ICON_DIR / f'{icon}.png.provenance.json')
            if IO['read'](checked(provenance))['sha256'] != art['sha256']:
                raise ValueError(f'Original icon provenance for item {item} no longer agrees')
            rows.append({
                'itemId': item, 'resourceId': resource, 'nativePaths': native,
                'sourceSha256': IO['digest'](stand), 'art': art, 'provenance': provenance,
                'ownedCrop': list(crop), 'nativeHeaderChunks': IO['framing'](stand, info['frames']),
                'nativeMetadata': info, 'frames': frames,
            })
    context = {actor: {layer: IO['record'](path) for layer, path in paths.items()} for actor, paths in ACTORS.items()}
    return {
        'schemaVersion': 1, 'sourceArchiveSha256': registry['sourceArchiveSha256'],
        'clientExeSha256': exe_hash, 'catalogMemberSha256': registry['sourceMemberSha256'],
        'items': rows, 'previewRoleLayers': context, 'previewLayerOrder': orders,
        'layerDepthConfig': {'nativePath': layer_path, 'sha256': IO['digest'](layer_raw), 'walkDepths': depths},
    }, originals


def shape(icon, item, slot):
    width, height = slot['size']
    direction, phase = divmod(slot['index'], 6)
    # Small rolls add swing to the inventory motif. The native offset supplies the vertical bounce.
    angle = ITEMS[item][3][phase] + (0, -3, 0, 4)[direction]
    turned = icon.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)
    box = turned.getchannel('a').point(lambda v: 255 if v >= 8 else 0).getbbox()
    turned = turned.crop(box)
    wanted = (width - 1, height - (2 if direction == 1 else 1))
    scaled = ImageOps.contain(turned, wanted, method=Image.Resampling.LANCZOS).convert('RGBA')
    image = Image.new('RGBA', (width, height))
    image.alpha_composite(scaled, ((width-scaled.width)//2, (height-scaled.height)//2))
    return image


def build_one(source, check):
    item = source['itemId']
    with Image.open(checked(source['art'])) as original:
        icon = original.convert('RGBa').crop(tuple(source['ownedCrop']))
    template = bytearray(source['nativeMetadata']['byteLength'])
    for header in source['nativeHeaderChunks']:
        raw = bytes.fromhex(header['hex'])
        start = header['offset']
        template[start:start+len(raw)] = raw

    artwork = {}
    for slot in source['frames']:
        index, root, mirror = (slot[key] for key in ('index', 'repeatOf', 'mirrorOf'))
        if root != index:
            image = artwork[root]
        elif mirror is not None:
            image = ImageOps.mirror(artwork[mirror])
        else:
            image = shape(icon, item, slot)
        artwork[index] = image
    payload, _, decoded = CODEC['replace_frames'](bytes(template), artwork)
    metadata, _ = CODEC['inspect_native'](payload, metadata_only=True)
    if IO['framing'](payload, metadata['frames']) != source['nativeHeaderChunks']:
        raise ValueError(f'Native non-pixel bytes changed for item {item}')
    relations, exports, planes = {}, [], []
    for slot, frame, (_, image) in zip(source['frames'], metadata['frames'], decoded, strict=True):
        index = slot['index']
        alpha = IO['measure'](image)
        if (
            relations.setdefault(frame['encodedPixelSha256'], index) != slot['repeatOf']
            or list(frame['frameOffset']) != slot['nativeOffset'] or list(image.size) != slot['size']
            or (mirror := slot['mirrorOf']) is not None and image.tobytes() != ImageOps.mirror(planes[mirror]).tobytes()
            or not alpha['32']['visiblePixels']
        ):
            raise ValueError(f'Native frame lost its geometry, mirror, repeat or alpha at {item}/{index}')
        planes.append(image)
        exports.append({
            'index': index,
            **IO['png_write'](HERE / str(item) / 'frames' / f'{index:02}.png', image, check),
            'registeredOffset': slot['nativeOffset'],
            'visibleAlpha': alpha,
        })
    targets = []
    for path in source['nativePaths']:
        targets.append({
            **IO['write'](HERE / str(item) / Path(path).name, payload, check),
            'nativePath': path, 'sourcePacked': False, 'sourceLoose': True,
            'sourceSha256': source['sourceSha256'], 'frames': exports,
        })
    return targets, planes


def load_actors(sources):
    actors = {}
    for name, layers in sources.items():
        prepared = {}
        for layer, source in layers.items():
            raw = checked(source).read_bytes()
            metadata, _ = CODEC['inspect_native'](raw, metadata_only=True)
            if metadata['declaredCanvas'] != [100, 100] or metadata['directions'] != 4 or len(metadata['frames']) != 24:
                raise ValueError(f'Unexpected actor context {name} {layer}')
            prepared[layer] = [(frame['frameOffset'], CODEC['decode_native_frame'](raw, frame)) for frame in metadata['frames']]
        actors[name] = prepared
    return actors


def coverage(image, face, at):
    top = Image.new('RGBA', (100, 100))
    top.alpha_composite(image, tuple(at))
    foreground = top.getchannel('A').tobytes()
    other = face.getchannel('A').tobytes()
    return {str(level): sum(a >= level and b >= level for a, b in zip(foreground, other, strict=True)) for level in LIMITS}


def review(source, artwork, check):
    row_width, row_height = 656, 114
    board = Image.new('RGB', (2 * row_width, 4 * row_height), '#263933')
    draw = ImageDraw.Draw(board)
    actors = load_actors(source['previewRoleLayers'])
    records = []
    for column, (entry, frames) in enumerate(zip(source['items'], artwork, strict=True)):
        for row, (name, layers) in enumerate(actors.items()):
            for direction in range(4):
                y = (row * 2 + direction // 2) * row_height
                for phase in range(6):
                    index = direction * 6 + phase
                    x = column * row_width + (direction % 2 * 6 + phase) * 54
                    base = Image.new('RGBA', (100, 100), '#3a5147' if row == 0 else '#746443')
                    for layer in source['previewLayerOrder'][direction]:
                        if layer in layers:
                            layer_position, image = layers[layer][index]
                            base.alpha_composite(image, tuple(layer_position))
                    position = entry['frames'][index]['nativeOffset']
                    base.alpha_composite(frames[index], tuple(position))
                    face = Image.new('RGBA', (100, 100))
                    fpos, fimage = layers['face'][index]
                    face.alpha_composite(fimage, tuple(fpos))
                    records.append({'actor': name, 'itemId': entry['itemId'], 'frame': index,
                                    'faceOverlapPixels': coverage(frames[index], face, position)})
                    view = base.crop((23, 0, 77, 83))
                    board.paste(view.convert('RGB'), (x + 3, y + 16))
                    draw.text((x + 5, y + 101), f'{direction+1}.{phase+1}', fill='#f0dda4')
                draw.text((column * row_width + (direction % 2 * 6) * 54 + 5, y + 4),
                          f'{entry["itemId"]} / {name} / direction {direction+1}', fill='#f0dda4')
    preview = IO['png_write'](HERE / 'native-contact.png', board, check)
    return preview, records


def fixture(manifest, manifest_record, originals, check):
    with TemporaryDirectory(prefix='head-hearts-source-') as folder:
        root = Path(folder)
        program = root / 'Client.exe'
        sentinel = b'This is a fixture sentinel. No native executable.'
        program.write_bytes(sentinel)
        for name, raw in originals.items():
            destination = root / name
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(raw)

        def install(*options):
            process = subprocess.run([sys.executable, '-B', str(ROOT / 'scripts/install-native-ui.py'),
                                      '--client-root', str(root), '--manifest', str(manifest), *options],
                                     cwd=ROOT, check=True, capture_output=True, encoding='utf-8')
            return json.loads(process.stdout.splitlines()[-1])

        before = install()
        applied = install('--apply')
        verified = {name: IO['digest']((root / name).read_bytes()) for name in originals}
        pending = {entry['nativePath']: entry['sha256'] for entry in IO['read'](manifest)['items']}
        repeat = install('--apply')
        restored = install('--restore')
        if (
            before['patchedLooseResources'] != len(originals) or before['patchedPackedResources'] != 0
            or not applied['applied'] or verified != pending or not repeat.get('alreadyInstalled')
            or restored['restoredFiles'] != len(originals) or program.read_bytes() != sentinel
            or any((root / name).read_bytes() != raw for name, raw in originals.items())
        ):
            raise ValueError('Head hearts failed the exact isolated install cycle')
    IO['json_write'](OVERLAY / 'fixture-receipt.json', {
        'schemaVersion': 1, 'manifest': manifest_record, 'installedSha256ByPath': verified,
        'preflightApplyIdempotencyAndRestorationVerified': True,
        'nativeRuntimeVerified': False, 'userVisualAccepted': False,
    }, check)


def verify_client(client, source, targets):
    raw = (client / 'Client.exe').read_bytes()
    if IO['digest'](raw) != source['clientExeSha256']:
        raise ValueError('The inspected client does not match the registered adapter')
    layer = source['layerDepthConfig']
    if IO['digest']((client / layer['nativePath']).read_bytes()) != layer['sha256']:
        raise ValueError('The inspected layer depth configuration differs')
    raw_index = (client / 'data/object.idx').read_bytes()
    package_size = (client / 'data/object.pkg').stat().st_size
    packed = {row['path'].replace('\\', '/').lower() for row in READER.parse_index(raw_index, package_size)['entries']}
    for item in targets:
        name = item['nativePath']
        if name in packed or IO['digest']((client / name).read_bytes()) not in (item['sourceSha256'], item['sha256']):
            raise ValueError(f'Unknown or shadowed actual source at {name}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--capture', action='store_true')
    parser.add_argument('--verify-source', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--verify-client', type=Path)
    args = parser.parse_args()
    originals = None
    if args.capture or args.verify_source or args.fixture:
        source, originals = capture()
        IO['json_write'](SOURCE, source, args.check or not args.capture)
    source = IO['read'](SOURCE)
    built = [build_one(entry, args.check) for entry in source['items']]
    targets = [record for items, _ in built for record in items]
    preview, overlap = review(source, [frames for _, frames in built], args.check)
    evidence = IO['json_write'](HERE / 'render-evidence.json', {
        'schemaVersion': 1, 'preview': preview, 'overlapAtAlpha': overlap,
        'layout': 'Original art composited in shared DIMG coordinates for offline visual review.',
        'nativeRuntimeVerified': False, 'userVisualAccepted': False,
    }, args.check)
    contract = IO['json_write'](OVERLAY / 'source-contract.json', {
        'schemaVersion': 1, 'sourceArchiveSha256': source['sourceArchiveSha256'],
        'items': [{'nativePath': path, 'sourcePacked': False, 'sourceLoose': True,
                   'sourceSha256': item['sourceSha256'], 'metadata': item['nativeMetadata']}
                  for item in source['items'] for path in item['nativePaths']],
    }, args.check)
    IO['json_write'](HERE / 'manifest.json', {
        'schemaVersion': 1, 'sourceGeometry': IO['record'](SOURCE), 'renderEvidence': evidence, 'items': targets,
    }, args.check)
    manifest = OVERLAY / 'manifest.json'
    manifest_record = IO['json_write'](manifest, {
        'schemaVersion': 1, 'purpose': __doc__, 'sourceContract': contract, 'items': targets,
    }, args.check)
    if args.fixture:
        fixture(manifest, manifest_record, originals, args.check)
    if args.verify_client:
        verify_client(args.verify_client, source, targets)
    print(f'Head hearts verified: {len(targets)} native paths, {sum(len(row["frames"]) for row in targets)} frame positions.')


if __name__ == '__main__':
    main()
