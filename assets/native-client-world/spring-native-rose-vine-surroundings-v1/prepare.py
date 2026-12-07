"""Register the original rose and jade vine surroundings to their native stand and walk banks."""

import argparse
from functools import reduce
from pathlib import Path
import re
import runpy
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageOps


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CAPES = runpy.run_path(str(HERE.parent / 'spring-native-knight-moon-capes-v1/prepare.py'))
FOOT = runpy.run_path(str(HERE.parent / 'spring-native-letter-skull-footprints-v1/prepare.py'))
HEAD = CAPES['HEAD']
IO, CODEC, READER = (CAPES[key] for key in ('IO', 'CODEC', 'READER'))
OVERLAY = HERE / 'rose-vine-surroundings-loose-overlay-v1'
GEOMETRY = HERE / 'source-geometry.json'
CATALOG = ROOT / 'assets/items/surroundings/source-contract.json'
ITEMS = {1547: (15, 'rose', 3, (2, 2), (0, 1, 2, 3)),
         4537: (59, 'vine', 8, (3, 2), (3, 4, 5, 4, 3, 2))}
ACTIONS = ('stand', 'walk')
REGISTRIES = ('object/itemCFG.py', 'object/commodityCFG.py')


def matte(image, threshold):
    return image.getchannel('A').point(lambda value: 255 if value >= threshold else 0)


def registered(data, item, resource):
    pattern = rf'(?m)^\s*{item}\s*:\s*\(\s*[\x22\x27]ear[\x22\x27]\s*,\s*{resource}\s*,'
    return len(re.findall(pattern, data.decode('gb18030'))) == 1


def face_masks(actors, rows):
    unions, phases = {}, []
    for row in rows:
        i = row['index']
        first = row['repeatOf']
        unions.setdefault(first, [])
        direction, phase = divmod(i, 6)
        placed = []
        for name, actions in actors.items():
            for action, outfit in actions.items():
                layers = CAPES['at_camera'](outfit, direction, phase, action)
                selected = layers.get('face') or layers['head']
                face = CAPES['mask'](*selected, 32)
                placed.append((name, action, face))
                x, y = row['offset']
                w, h = row['size']
                unions[first].append(face.crop((x, y, x + w, y + h)))
        phases.append(placed)
    return {phase: reduce(ImageChops.lighter, samples) for phase, samples in unions.items()}, phases


def geometry():
    catalog = IO['read'](CATALOG)
    layers = CAPES['original_actors']()
    actors = CAPES['load_actors'](layers)
    proof = IO['read'](CAPES['LAYER_PROOF'])
    items, originals = [], {}
    with ZipFile(HEAD['ARCHIVE']) as archive:
        prefix = HEAD['PREFIX']
        exe = IO['digest'](archive.read(prefix + 'Client.exe'))
        ini = archive.read(prefix + CAPES['LAYER_INI'])
        cfg = archive.read(prefix + CAPES['LAYER_CFG'])
        if (exe, IO['digest'](cfg)) != (proof['nativeClientSha256'], proof['layerCfgSha256']):
            raise ValueError('The compiled native wardrobe registry differs')
        sorting = HEAD['RawConfigParser']()
        sorting.read_string(ini.decode('gb18030'))
        layer_names = {'ear'} | {part for actions in layers.values() for states in actions.values() for part in states}
        orders = {action: [sorted(layer_names, key=lambda part: (sorting.getint(action, f'{part}_z_{facing}'), part))
                           for facing in HEAD['DIRECTIONS']] for action in ACTIONS}
        for action, directions in orders.items():
            if any(sort.index('ear') <= sort.index('face') for sort in directions):
                raise ValueError(f'Overlay layering moved behind the native face for {action}')
        packed = {row['path'].replace('\\', '/').casefold() for row in READER.parse_index(
            archive.read(prefix + 'data/object.idx'), archive.getinfo(prefix + 'data/object.pkg').file_size)['entries']}
        configurations = {path: archive.read(prefix + path) for path in REGISTRIES}
        catalog_rows = {row['item_id']: row for row in catalog['entries']}
        for item, (resource, identity, mode, _, _) in ITEMS.items():
            row = catalog_rows[item]
            paths = [f'object/ear/ear{resource}_{action}.img' for action in ACTIONS]
            if (row['category'], row['resource_id']) != ('ear', resource) or not set(paths) <= set(row['installed_files']):
                raise ValueError(f'Expected exact registered surroundings for item {item}')
            if any(not registered(config, item, resource) for config in configurations.values()) or set(paths) & packed:
                raise ValueError(f'Native item route or storage changed for {item}')
            stand, walk = (archive.read(prefix + path) for path in paths)
            meta, _ = CODEC['inspect_native'](stand, metadata_only=True)
            if (stand != walk or any(slot['pixelMode'] != mode for slot in meta['frames'])
                    or (meta['declaredCanvas'], meta['directions'], meta['frameCount']) != ([100, 100], 4, 24)):
                raise ValueError(f'Expected the four-direction native layout for {item}')
            aliases, frames, decoded = {}, [], []
            for native in meta['frames']:
                i = native['index']
                image = CODEC['decode_native_frame'](stand, native)
                decoded.append(image)
                frames.append({'index': i, 'size': list(image.size), 'offset': native['frameOffset'],
                               'repeatOf': aliases.setdefault(native['encodedPixelSha256'], i),
                               'stockVisibility': IO['measure'](image)})
            if len(aliases) != (4 if item == 1547 else 24):
                raise ValueError(f'The native aliases changed for {item}')
            _, protected = face_masks(actors, frames)
            for row, face_instances, native in zip(frames, protected, decoded, strict=True):
                alpha32 = CAPES['mask'](native, row['offset'], 32)
                alpha128 = CAPES['mask'](native, row['offset'], 128)
                row['nativeFaceOverlap'] = [
                    {'actor': name, 'action': action, 'A32': CAPES['overlap'](alpha32, face),
                     'A128': CAPES['overlap'](alpha128, face)} for name, action, face in face_instances]
            items.append({'itemId': item, 'identity': identity, 'paths': paths,
                          'sourceSha256': IO['digest'](stand), 'sourceMetadata': meta, 'frames': frames,
                          'framing': IO['framing'](stand, meta['frames'])})
            originals.update(dict.fromkeys(paths, stand))
    return {'schemaVersion': 1, 'sourceArchiveSha256': READER.ARCHIVE_SHA256, 'clientExeSha256': exe,
            'registries': {path: IO['digest'](config) for path, config in configurations.items()},
            'layerConfigSha256': IO['digest'](ini), 'layerCfgSha256': IO['digest'](cfg),
            'nativeDepthEvidence': IO['record'](CAPES['LAYER_PROOF']), 'orders': orders,
            'actors': layers, 'items': items}, originals


def original_cels(item):
    _, identity, _, (columns, rows), phase_slots = ITEMS[item]
    folder = HERE / identity
    art = folder / 'master.png'
    receipt = folder / 'master.png.generation.json'
    data = IO['read'](receipt)
    for entry in (data, data['prompt'], *data['references']):
        if IO['record'](ROOT / entry['file'])['sha256'] != entry['sha256']:
            raise ValueError(f'Original art or provenance changed at {entry["file"]}')
    with Image.open(art) as image:
        if image.mode != 'RGBA' or image.getchannel('A').getextrema()[0] > 0:
            raise ValueError('Surrounding artwork needs native transparent boundaries')
        cels = {}
        for index in sorted(set(phase_slots)):
            y, x = divmod(index, columns)
            cell = image.crop((x * image.width // columns, y * image.height // rows,
                               (x + 1) * image.width // columns, (y + 1) * image.height // rows))
            strong = matte(cell, 144)
            bounds = strong.getbbox()
            if bounds is None or min(bounds[0], bounds[1], cell.width - bounds[2], cell.height - bounds[3]) < 2:
                raise ValueError(f'The source cel overlaps its nearest gutter at {item}/{index}')
            sil = strong.filter(ImageFilter.MaxFilter(5))
            cell.putalpha(ImageChops.multiply(cell.getchannel('A'), sil))
            cels[index] = cell.crop(bounds)
    return [cels[index] for index in phase_slots], IO['record'](receipt)


def paint(cel, row, protected, item):
    direction = row['index'] // 6
    art = cel
    if item == 4537:
        if direction == 2:
            art = ImageOps.mirror(art)
        art = art.rotate((0, -5, 0, 6)[direction] + (0, 1, 0, -2, 1, -1)[row['index'] % 6],
                         resample=Image.Resampling.BICUBIC, expand=True)
        art = art.crop(matte(art, 144).getbbox())
    native_size = tuple(row['size'])
    if item == 4537:
        erosion = 1 if direction == 1 or row['index'] == 23 else 2
        enlarged = tuple(4 * dimension for dimension in native_size)
        art = art.convert('RGBa').resize(enlarged, Image.Resampling.LANCZOS).convert('RGBA')
        art.putalpha(art.getchannel('A').filter(ImageFilter.MinFilter(2 * erosion + 1)))
    art = art.convert('RGBa').resize(native_size, Image.Resampling.LANCZOS).convert('RGBA')
    art = ImageEnhance.Brightness(art).enhance(1.0 + direction * 0.012)
    if item == 4537:
        # Keep the translucent foreground vines outside the tested face layers.
        clear = ImageOps.invert(protected.filter(ImageFilter.MaxFilter(3)))
        art.putalpha(ImageChops.multiply(art.getchannel('A'), clear))
    return art


def render(entry, actors, check):
    item, identity = entry['itemId'], entry['identity']
    cels, provenance = original_cels(item)
    windows, protected = face_masks(actors, entry['frames'])
    stock = bytearray(entry['sourceMetadata']['byteLength'])
    for chunk in entry['framing']:
        data = bytes.fromhex(chunk['hex'])
        start = chunk['offset']
        stock[start:start + len(data)] = data
    phases, pictures = {}, {}
    for row in entry['frames']:
        i, first = row['index'], row['repeatOf']
        if i == first:
            cel = cels[len(phases)] if item == 1547 else cels[i % 6]
            phases[i] = paint(cel, row, windows[i], item)
        pictures[i] = phases[first]
    payload, _, decoded = CODEC['replace_frames'](bytes(stock), pictures)
    after, _ = CODEC['inspect_native'](payload, metadata_only=True)
    if IO['framing'](payload, after['frames']) != entry['framing']:
        raise ValueError(f'Non-pixel framing changed for surroundings {item}')
    exports, seen = [], {}
    for (slot, frame), meta, row, evaluations in zip(decoded, after['frames'], entry['frames'], protected, strict=True):
        i = slot['index']
        a32, a128 = (CAPES['mask'](frame, row['offset'], cut) for cut in (32, 128))
        shape = IO['measure'](frame)
        want = row['stockVisibility']['32']
        painted = shape['32']
        if (seen.setdefault(meta['encodedPixelSha256'], i) != row['repeatOf'] or painted['bounds'] is None
                or max(abs(a-b) for a,b in zip(painted['bounds'], want['bounds'], strict=True)) > 2
                or not .75 <= painted['visiblePixels']/want['visiblePixels'] <= 1.30):
            raise ValueError(f'Surroundings registration differs for {item}/{i}: {painted}, expected {want}')
        overlaps = []
        for (name, action, face), source in zip(evaluations, row['nativeFaceOverlap'], strict=True):
            A32, A128 = CAPES['overlap'](a32, face), CAPES['overlap'](a128, face)
            if A32 > source['A32'] or A128 > source['A128']:
                raise ValueError(f'Added visible face overlap at {item}/{i} {name}/{action}: {A32}/{A128}')
            overlaps.append({'actor': name, 'action': action, 'A32': A32, 'A128': A128})
        frame_file = IO['png_write'](HERE / identity / 'frames' / f'{i:02}.png', frame, check)
        exports.append({'index': i, **frame_file, 'nativeOffset': row['offset'], 'alpha': shape,
                        'authoredFaceOverlap': overlaps})
    record = IO['write'](HERE / identity / f'ear{ITEMS[item][0]}.img', payload, check)
    items, sources = [], []
    for path in entry['paths']:
        common = {'nativePath': path, 'sourceSha256': entry['sourceSha256'],
                  'sourcePacked': False, 'sourceLoose': True}
        items.append({**common, **record, 'sourceArtwork': provenance, 'frames': exports})
        sources.append({**common, 'metadata': entry['sourceMetadata']})
    return items, sources, decoded


def review(gallery, actors, orders, check):
    board = Image.new('RGBA', (1140, 430), '#2d4639')
    draw = ImageDraw.Draw(board)
    for lane, (name, decoded) in enumerate(gallery):
        for slot, frame in decoded:
            direction, phase = divmod(slot['index'], 6)
            scene = Image.new('RGBA', (100, 100))
            role = actors[('Guan Yu', 'Zhao Yun')[direction % 2]]
            layers = CAPES['at_camera'](role['walk'], direction, phase, 'walk')
            layers['ear'] = (frame, slot['frameOffset'])
            for part in orders['walk'][direction]:
                if part in layers:
                    image, offset = layers[part]
                    scene.alpha_composite(image, tuple(offset))
            x, y = lane * 570 + phase * 94, direction * 106
            board.alpha_composite(scene.resize((94, 94), Image.Resampling.NEAREST), (x, y))
            draw.text((x + 3, y + 91), f'{name} {direction + 1}.{phase + 1}', fill='#f4e2b8')
    return IO['png_write'](HERE / 'native-contact.png', board, check)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture', action='store_true')
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--verify-source', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--verify-client', type=Path)
    args = parser.parse_args()
    if args.capture or args.verify_source or args.fixture:
        data, originals = geometry()
        IO['json_write'](GEOMETRY, data, args.check or not args.capture)
    data = IO['read'](GEOMETRY)
    actors = CAPES['load_actors'](data['actors'])
    assets, metadata, gallery = [], [], []
    for entry in data['items']:
        items, sources, images = render(entry, actors, args.check)
        assets.extend(items)
        metadata.extend(sources)
        gallery.append((entry['identity'], images))
    contract = IO['json_write'](OVERLAY / 'source-contract.json', {'schemaVersion': 1,
        'sourceArchiveSha256': data['sourceArchiveSha256'], 'items': metadata}, args.check)
    preview = review(gallery, actors, data['orders'], args.check)
    manifest = OVERLAY / 'manifest.json'
    record = IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': __doc__,
        'sourceContract': contract, 'preview': preview, 'items': assets}, args.check)
    IO['json_write'](HERE / 'manifest.json', {'schemaVersion': 1, 'sourceGeometry': IO['record'](GEOMETRY),
        'authoredManifest': record, 'items': assets}, args.check)
    if args.fixture:
        FOOT['fixture'](manifest, record, originals, args.check, output=OVERLAY)
    if args.verify_client:
        root = args.verify_client
        if (IO['digest']((root / CAPES['LAYER_INI']).read_bytes()) != data['layerConfigSha256']
                or IO['digest']((root / CAPES['LAYER_CFG']).read_bytes()) != data['layerCfgSha256']):
            raise ValueError('The client surroundings draw order changed')
        for path in REGISTRIES:
            configuration = (root / path).read_bytes()
            if any(not registered(configuration, item, definition[0]) for item, definition in ITEMS.items()):
                raise ValueError(f'The client surroundings routes changed in {path}')
        FOOT['HEART']['verify_client'](root, data, assets)
    print(f'{len(assets)} native surroundings paths, {sum(len(item["frames"]) for item in assets)} positions')


if __name__ == '__main__':
    main()
