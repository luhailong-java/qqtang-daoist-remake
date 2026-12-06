"""Register original water and field art in native DIMG slots and test reversible overlays."""

import argparse
from itertools import product
from pathlib import Path
import re
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TREE = runpy.run_path(str(HERE.parent / 'spring-native-exploration-jade-tree-16110-v1/prepare.py'))
MOTION = TREE['MOTION']
CODEC = TREE['CODEC']
READER = TREE['READER']
SOURCE = TREE['ORIGINAL']
ARCHIVE = TREE['ARCHIVE']
REGISTRY = TREE['REGISTRY']
PRODUCTION = TREE['PRODUCTION']
ART = ROOT / 'assets/native-client-maps/selected-v1/manifest.json'
SOURCE_ARCHIVE_SHA = 'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7'
SCOPES = {'field-tree': 6008, 'water-seal': 5002, 'field-jade': 6002}

read = TREE['read']
record = TREE['record']
write = TREE['write']
write_json = TREE['write_json']
write_png = TREE['write_png']
digest = TREE['digest']


def snapshot(element):
    package, index, entries = TREE['package'](SOURCE)
    lookup = {row['path'].lower(): row for row in entries}
    row = next(row for row in read(PRODUCTION)['elements'] if row['elementId'] == element)
    art = next(row for row in read(ART)['items'] if row['elementId'] == element)
    standing = row['candidatePath'].lower()
    prefix = standing.removesuffix('_stand.img')
    all_variants = [entry for key, entry in lookup.items() if key.startswith(prefix + '_')]
    if sorted(entry['path'].lower() for entry in all_variants) != [prefix + '_die.img', standing]:
        raise ValueError('Unexpected native map graphic variants')
    if art['nativePath'].replace('/', '\\').lower() != standing:
        raise ValueError('Standing art refers to another native resource')

    with ZipFile(ARCHIVE) as archive:
        registry = archive.read(REGISTRY)
        if archive.read('QQTang-Local/runtime/client-patched/data/object.idx') != index:
            raise ValueError('Extracted object index differs from the pinned archive')
    parts = re.split(rb'(?m)^class\s+(QQTMapElem\d+)\b[^\r\n]*', registry)
    classes = dict(zip(parts[1::2], parts[2::2], strict=True))
    identity = classes[f'QQTMapElem{element}'.encode()]
    inherited = re.search(rb'(?m)^class\s+QQTMapElem\b[^\r\n]*', registry)
    base = registry[inherited.start():].split(b'\r\nclass ', 1)[0]
    direct_life = re.findall(rb'(?m)^\s*LifeTime\s*=\s*(-?\d+)', identity)
    effective_life, = direct_life or re.findall(rb'(?m)^\s*LifeTime\s*=\s*(-?\d+)', base)
    if (re.findall(rb'(?m)^\s*imageID\s*=\s*(\d+)', identity) != [str(element).encode()]
            or int(effective_life) != row['lifeTime']
            or re.findall(rb'(?m)^\s*offset\s*=\s*\((\d+),\s*(\d+)\)', identity)
            != [tuple(str(value).encode() for value in row['mapElemOffsetRaw'])]):
        raise ValueError('Pinned registry does not match the element layout evidence')
    map_uses = []
    map_source = TREE['MAPS']
    for entry in row['usedByMaps']:
        map_path = map_source / Path(entry['file']).with_suffix('.json')
        locations = [{'layer': layer['index'], 'placements': layer['values'].count(element)}
                     for layer in read(map_path)['layers'] if element in layer['values']]
        if not locations:
            raise ValueError('Expected map references a different graphic element')
        map_uses.append({'map': entry['file'], 'placements': locations, 'evidence': record(map_path)})

    shapes = []
    for entry in all_variants:
        raw, compressed = READER.unpack_resource(package, entry)
        metadata, _ = CODEC['inspect_native'](raw, metadata_only=True)
        if (not metadata['strictDeclaredStructureAccepted'] or metadata['version'] != 65536
                or metadata['trailingByteLength'] or any(frame['empty'] or frame['pixelMode'] != 3
                                                        for frame in metadata['frames'])):
            raise ValueError('Unsupported original map art encoding')
        if entry['path'].lower() == standing and (digest(raw) != art['sourceSha256'] or digest(raw) != row['dimgSha256']):
            raise ValueError('Original standing asset matches neither project evidence source')
        shapes.append((entry, raw, compressed, metadata))

    geometry = {'registry': {'archiveMember': REGISTRY, 'sha256': digest(registry),
                             'definition': identity.decode().strip(), 'lifeTimeInherited': not direct_life},
                'elementId': element, 'mapElementOffset': row['mapElemOffsetRaw'], 'logicalCells': row['footprintCells'],
                'lifeTime': row['lifeTime'], 'mapUses': map_uses,
                'placementCount': sum(item['placements'] for usage in map_uses for item in usage['placements']),
                'sourcePackageSha256': digest(package), 'sourceIndexSha256': digest(index)}
    return geometry, shapes, art['frames'][0]['derivedFrom']


def source_alpha(codec, raw, frame):
    return MOTION['coverage'](codec['decode_native_frame'](raw, frame).getchannel('A'))


def prepare_break(art, frame):
    native_width, native_height = frame['width'], frame['height']
    visible = art.getchannel('A').point(lambda a: 255 if a >= 8 else 0).getbbox()
    if not visible:
        raise ValueError('The break frame has no visible alpha')
    source_w, source_h = visible[2] - visible[0], visible[3] - visible[1]
    aspect = (source_w / source_h) / (native_width / native_height)
    if not 0.83 <= aspect <= 1.2:
        raise ValueError(f'Break frame would require major distortion ({aspect:.2f})')
    return art.crop(visible).convert('RGBa').resize((native_width * 4, native_height * 4),
                                                   Image.Resampling.LANCZOS).convert('RGBA')


def register_break(image, shape):
    try:
        return MOTION['registration'](image, shape)
    except ValueError as error:
        width, height = shape['nativeSize']
        eligible = []
        for dw, dh in product((0, 1), repeat=2):
            patch = image.convert('RGBa').resize((width-dw, height-dh), Image.Resampling.LANCZOS).convert('RGBA')
            for x, y in product(range(dw+1), range(dh+1)):
                raster = Image.new('RGBA', (width, height))
                raster.paste(patch, (x, y))
                actual = MOTION['coverage'](raster.getchannel('A').point(MOTION['ALPHA_LUT']))
                if not all(row['box'] for row in actual):
                    continue
                bounds = max(abs(a-b) for before, after in zip(shape['sourceAlpha'], actual, strict=True)
                             for a, b in zip(before['box'], after['box'], strict=True))
                area = max(abs(after['pixels']/before['pixels']-1)
                           for before, after in zip(shape['sourceAlpha'], actual, strict=True))
                if bounds <= 1 and area <= 0.12:
                    eligible.append((bounds, area, raster, (x, y, patch.width, patch.height)))
        if not eligible:
            raise error
        _, _, raster, box = min(eligible, key=lambda item: item[:2])
        return raster, {'targetNativeXYWH': box, 'fit': 'alternate candidate within one-pixel and alpha-area tolerances'}


def standing_or_cell(folder, stand, frame, stage, count):
    if stage == 'stand':
        image_path = ROOT / stand['file']
        if record(image_path)['sha256'] != stand['sha256']:
            raise ValueError('Project standing art changed')
        with Image.open(image_path) as image:
            return image.copy(), stand
    if folder.name == 'field-jade' and frame['index'] == 2:
        correction = folder / 'break-phase-02-v2.png'
        with Image.open(correction) as image:
            if image.mode != 'RGBA' or image.size != (1074, 1464):
                raise ValueError('The final jade break drawing no longer matches its source framing')
            # Keep the two separately drawn chip groups in their source colors and size.
            # Their offsets place the dense debris pile in the tall final native viewport.
            chips = [((60, 274, 164, 385), -277), ((916, 330, 1014, 421), -205)]
            base = image.copy()
            placed = Image.new('RGBA', (image.width, image.height + 20))
            for bounds, _ in chips:
                base.paste((0, 0, 0, 0), bounds)
            placed.alpha_composite(base, (0, 20))
            for bounds, shift in chips:
                placed.alpha_composite(image.crop(bounds), (bounds[0], bounds[1] + 20 + shift))
            lineage = {**record(correction), 'baseOffsetXY': [0, 20],
                       'chipOffsets': [{'sourceRectLTRB': bounds, 'additionalY': shift} for bounds, shift in chips]}
            return prepare_break(placed, frame), lineage
    image_path = folder / 'break-master.png'
    with Image.open(image_path) as image:
        if image.mode != 'RGBA':
            raise ValueError('Break master must have true background alpha')
        width, height = image.size
        spans = [(0, 0, width // 2, height // 2), (width // 2, 0, width, height // 2),
                 (0, height // 2, width // 2, height), (width // 2, height // 2, width, height)]
        if count == 3 and image.crop(spans[-1]).getchannel('A').point(lambda a: 255 if a >= 32 else 0).getbbox():
            raise ValueError('Unused break-atlas cell must be transparent')
        region = spans[frame['index']]
        crop = image.crop(region)
        box = crop.getchannel('A').point(lambda a: 255 if a >= 8 else 0).getbbox()
        if not box or min(box[0], box[1], crop.width - box[2], crop.height - box[3]) < 8:
            raise ValueError('Break art touches the atlas cell or lacks visible material')
        return prepare_break(crop, frame), {**record(image_path), 'atlasRectLTRB': region}


def build(scope, check):
    element = SCOPES[scope]
    folder = HERE / scope
    geometry, shapes, stand_art = snapshot(element)
    items, source_rows, all_variants = [], [], []
    board = Image.new('RGBA', (200 * (len(shapes[0][3]['frames']) + len(shapes[1][3]['frames'])), 168), '#263e37')
    pen = ImageDraw.Draw(board)
    column = 0
    for entry, raw, compressed, metadata in sorted(shapes, key=lambda item: 'stand' not in item[0]['path']):
        native_path = entry['path'].replace('\\', '/')
        stage = 'stand' if native_path.endswith('_stand.img') else 'die'
        frames = metadata['frames']
        original_art = []
        for original in frames:
            alpha = source_alpha(CODEC, raw, original)
            original_art.append({'index': original['index'], 'size': [original['width'], original['height']],
                                 'offset': original['frameOffset'], 'alpha': alpha})
        record_row = {'nativePath': native_path, 'sourceSha256': digest(raw), 'sourceCompressedSha256': compressed,
                      'frames': original_art}
        all_variants.append(record_row)
        if stage == 'die' and geometry['lifeTime'] < 0:
            record_row['replacement'] = 'not-selected-by-regular-Lifetime-damage'
            continue
        new_frames, output_frames = {}, []
        for original, evidence in zip(frames, original_art, strict=True):
            authored, art_path = standing_or_cell(folder, stand_art, original, stage, len(frames))
            shape = {'index': original['index'], 'nativeSize': evidence['size'], 'sourceAlpha': evidence['alpha']}
            register = MOTION['registration'] if stage == 'stand' else register_break
            new_frames[original['index']], adjustment = register(authored, shape)
            evidence.update({'art': art_path, 'registration': adjustment})

        native, changed, decoded_frames = CODEC['replace_frames'](raw, new_frames)
        if len(native) != len(raw) or len(changed['frames']) != len(frames):
            raise ValueError('Map resource changed its native framing or length')
        cursor = 0
        source_class, output_class = {}, {}
        for (stored, decoded), original, evidence in zip(decoded_frames, frames, original_art, strict=True):
            start = original['pixelDataOffset']
            if native[cursor:start] != raw[cursor:start] or stored['frameOffset'] != original['frameOffset']:
                raise ValueError('Map resource changed a fixed native header or frame offset')
            cursor = start + original['pixelByteLength']
            original_rgba = digest(CODEC['decode_native_frame'](raw, original).tobytes())
            output_rgba = digest(decoded.tobytes())
            if (source_class.setdefault(original_rgba, output_rgba) != output_rgba
                    or output_class.setdefault(output_rgba, original_rgba) != original_rgba):
                raise ValueError('Map resource lost a distinct native phase or alias')
            alpha = MOTION['coverage'](decoded.getchannel('A'))
            for before, after in zip(evidence['alpha'], alpha, strict=True):
                if (max(abs(x-y) for x, y in zip(before['box'], after['box'], strict=True)) > 1
                        or abs(after['pixels'] / before['pixels'] - 1) > 0.12):
                    raise ValueError('Native decoding failed the approved alpha tolerance')
            evidence['nativeAlpha'] = alpha
            image_name = f'{stage}-{original["index"]:02d}.png'
            output_frames.append({'index': original['index'], **write_png(folder / image_name, decoded, check)})
            pen.text((column * 200 + 10, 9), image_name, fill='#f8e6c4')
            sample = decoded.resize((decoded.width * 2, decoded.height * 2), Image.Resampling.NEAREST)
            board.alpha_composite(sample, (column * 200 + 10, 147 - sample.height))
            column += 1
        metadata_row = {'nativePath': native_path, 'sourceSha256': digest(raw), 'sourcePacked': True, 'sourceLoose': False}
        patch_name = Path(native_path).name
        items.append({**metadata_row, **write(folder / patch_name, native, check), 'frames': output_frames})
        source_rows.append({**metadata_row, 'sourcePackageEntry': entry, 'sourceCompressedSha256': compressed,
                            'metadata': metadata})

    proof = write_json(folder / 'source-geometry.json', {**geometry, 'resources': all_variants}, check)
    preview = write_png(folder / 'native-contact.png', board.crop((0, 0, column * 200, board.height)).convert('RGB'), check)
    manifest = {'schemaVersion':1, 'sourceGeometry':proof, 'preview':preview, 'items':items,
                'nativeRuntimeVerified':False, 'userVisualAccepted':False}
    write_json(folder / 'manifest.json', manifest, check)
    return manifest, source_rows


def overlay(scope, artist, sources, base, profile, check):
    directory = HERE / f'{scope}-{profile}-overlay-v1'
    package, index, entries = TREE['package'](base)
    by_path = {row['path'].replace('\\', '/').lower(): row for row in entries}
    for expected in sources:
        entry = by_path[expected['nativePath'].lower()]
        raw, compressed = READER.unpack_resource(package, entry)
        if (entry != expected['sourcePackageEntry'] or digest(raw) != expected['sourceSha256']
                or compressed != expected['sourceCompressedSha256']):
            raise ValueError('Exact native overlay input differs for ' + expected['nativePath'])
    contract = {'schemaVersion': 1, 'sourceArchiveSha256': SOURCE_ARCHIVE_SHA,
                'sourcePackage': {'sha256': digest(package)}, 'sourceIndex': {'sha256': digest(index)}, 'items': sources}
    proof = write_json(directory / 'source-contract.json', contract, check)
    manifest = directory / 'manifest.json'
    write_json(manifest, {'schemaVersion': 1, 'purpose': 'Original water and field map art',
                         'sourceContract': proof, 'items': artist['items']}, check)
    return manifest, contract


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('scope', choices=SCOPES)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--base-data', type=Path, default=SOURCE)
    parser.add_argument('--profile', choices=('fixture', 'live'), default='fixture')
    args = parser.parse_args()
    art, original = build(args.scope, args.check)
    installer, contract = overlay(args.scope, art, original, args.base_data, args.profile, args.check)
    if args.fixture:
        TREE['fixture'](args.base_data, installer, contract, args.check)
    print(f'{len(art["items"])} exact native resources; {sum(len(row["frames"]) for row in art["items"])} verified frames.')
