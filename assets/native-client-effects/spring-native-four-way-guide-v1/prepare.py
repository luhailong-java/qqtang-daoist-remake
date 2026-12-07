"""Bind the original four-direction guide lantern to the native effect slots."""

import argparse
import ast
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FIT = runpy.run_path(str(ROOT / 'assets/maps/spring-native-treasure-break-props-v1/prepare.py'))
IO = runpy.run_path(str(ROOT / 'assets/maps/spring-native-tutorial-bun-completion-v1/standing/native_frame_codec.py'))
PLACE_OPACITY = runpy.run_path(str(HERE.parent / 'spring-native-ground-lightning-v1/prepare.py'))['place_opacity']
CODEC = IO['NATIVE']
STOCK = FIT['ORIGINAL']
PREFIX = 'QQTang-Local/runtime/client-patched/'
DIRECTIONS = ('face', 'back', 'left', 'right')
MASTER = HERE / 'master.png'
GENERATION = HERE / 'master.png.generation.json'
COLUMNS = (0, 412, 785, 1140, 1536)
ROWS = (0, 252, 504, 754, 1024)


def cell(row, column):
    return COLUMNS[column], ROWS[row], COLUMNS[column+1], ROWS[row+1]


def tracks(client):
    result = []
    with ZipFile(FIT['ARCHIVE']) as archive:
        executable = archive.read(PREFIX + 'Client.exe')
        for image_id, direction in enumerate(DIRECTIONS, 189):
            name = f'guider_{direction}.eff'
            path = f'effect/{name}'
            raw = archive.read(PREFIX + path)
            if name.encode('ascii') not in executable:
                raise ValueError(f'Executable no longer declares {name}')
            if client and (client / path).read_bytes() != raw:
                raise ValueError(f'Installed descriptor differs: {path}')
            version, layers, _ = ast.literal_eval(raw.decode('ascii'))
            (layer, keys), = layers
            if (version, layer[0], tuple(layer[1]), [key[0] for key in keys]) != (
                9, image_id, (f'magic{image_id}', 0, 240, 0), [0, 960]
            ):
                raise ValueError(f'Unexpected four-pose timeline for {path}')
            result.append({'file': path, 'sha256': IO['digest'](raw), 'layer': layer, 'keys': keys})
        if client and IO['digest']((client / 'Client.exe').read_bytes()) != IO['digest'](executable):
            raise ValueError('Executable differs from source archive')
    return result


def normalize(path):
    return path.replace('\\', '/').casefold()


def register(tile, reference):
    visible, core = FIT['coverage'](reference)
    left, top, right, bottom = core['box']
    crop = tile.getchannel('A').point(lambda a: 255 if a >= 40 else 0).getbbox()
    picture = tile.crop(crop).convert('RGBa').resize((right-left, bottom-top), Image.Resampling.LANCZOS)
    base = Image.new('RGBA', reference.size)
    base.paste(picture.convert('RGBA'), (left, top))
    alpha = base.getchannel('A')
    soft = alpha.filter(ImageFilter.GaussianBlur(1.25))
    scores = [a*7 + b*3 for a, b in zip(alpha.tobytes(), soft.tobytes(), strict=True)]
    histogram = reference.histogram()
    shape = bytearray(reference.width * reference.height)
    for lower, upper, bounds in ((32, 256, core['box']), (8, 32, visible['box'])):
        values = [a for a in range(upper-1, lower-1, -1) for _ in range(histogram[a])]
        if values:
            PLACE_OPACITY(shape, reference.width, bounds, scores, values)

    # Sample color from nearby owned paint when fitting the translucent edge.
    channels = base.convert('RGBa').split()
    blurred = [channel.filter(ImageFilter.GaussianBlur(2.1)).tobytes() for channel in channels]
    pixels = []
    for i, ((red, green, blue, original), opacity) in enumerate(zip(base.get_flattened_data(), shape, strict=True)):
        color = (red, green, blue)
        if opacity and original < 28:
            weight = blurred[3][i]
            color = tuple(min(255, round(channel[i]*255/weight)) for channel in blurred[:3]) if weight else (58, 104, 73)
        pixels.append((*color, opacity) if opacity else (0, 0, 0, 0))
    base.putdata(pixels)
    return base, {'cropInCell': crop, 'targetCoreLTRB': core['box'], 'targetVisibleLTRB': visible['box']}


def build(base_data, client, check):
    receipt = IO['read'](GENERATION)
    for item in [receipt, receipt['prompt'], *receipt['references']]:
        if IO['record'](ROOT / item['file'])['sha256'] != item['sha256']:
            raise ValueError('Master, submitted prompt or owned reference changed')
    descriptors = tracks(client)
    with Image.open(MASTER) as input_image:
        artwork = input_image.copy()
        if artwork.size != (1536, 1024) or artwork.mode != 'RGBA':
            raise ValueError('Expected a four by four transparent atlas')
        for row in range(4):
            for column in range(4):
                window = artwork.crop(cell(row, column))
                alpha = window.getchannel('A').point(lambda a: 255 if a >= 128 else 0)
                bounds = alpha.getbbox()
                if not bounds or min(bounds[0], bounds[1], window.width - bounds[2], window.height - bounds[3]) < 4:
                    raise ValueError(f'Pose is missing or bridges rows at {row+1}, {column+1}')

    data, _, rows = FIT['package'](STOCK)
    by_path = {normalize(row['path']): row for row in rows}
    base_pkg, base_idx, base_rows = FIT['package'](base_data)
    by_base_path = {normalize(row['path']): row for row in base_rows}
    review = Image.new('RGBA', (672, 816), '#294438')
    review.paste('#eadcc2', (0, 408, 672, 816))
    labels = ImageDraw.Draw(review)
    items, sources, proof = [], [], []
    for ordinal, image_id in enumerate(range(189, 193)):
        name = f'magic{image_id:04}.img'
        path = f'object/magic/{name}'
        entry = by_path[path]
        raw, compressed = CODEC['reader'].unpack_resource(data, entry)
        current_entry = by_base_path[path]
        current, current_compressed = CODEC['reader'].unpack_resource(base_pkg, current_entry)
        if (current_entry, current, current_compressed) != (entry, raw, compressed):
            raise ValueError(f'Target slot is already changed: {path}')
        meta, _ = CODEC['inspect_native'](raw, metadata_only=True)
        frames = meta['frames']
        if len(frames) != 4 or any(frame['empty'] for frame in frames):
            raise ValueError(f'Guide must use four visible poses: {path}')

        replacements, records = {}, []
        for index, frame in enumerate(frames):
            native = CODEC['decode_native_frame'](raw, frame)
            region = cell(ordinal, index)
            fitted, registration = register(artwork.crop(region), native.getchannel('A'))
            replacements[index] = fitted
            records.append({'sourceCellLTRB': region, **registration,
                            'nativeInputAlpha': FIT['coverage'](native.getchannel('A'))})

        binary, _, exported = CODEC['replace_frames'](raw, replacements)
        if len(binary) != len(raw) or len({output.tobytes() for _, output in exported}) != 4:
            raise ValueError(f'Guide byte window or pose identity changed: {path}')
        end, pngs = 0, []
        for (new, decoded), old, registration in zip(exported, frames, records, strict=True):
            index = old['index']
            start = old['pixelDataOffset']
            if binary[end:start] != raw[end:start] or new['frameOffset'] != old['frameOffset']:
                raise ValueError(f'Guide native framing changed: {path} {index}')
            end = start + old['pixelByteLength']
            coverage = FIT['coverage'](decoded.getchannel('A'))
            if coverage != registration['nativeInputAlpha']:
                raise ValueError(f'Decoded guide matte drift: {path} {index}')
            file = HERE / DIRECTIONS[ordinal] / f'{index:02d}.png'
            png = IO['png_write'](file, decoded, check)
            pngs.append({'index': index, **png})
            registration.update({'image': png, 'frameOffset': old['frameOffset'], 'decodedAlpha': coverage})
            larger = decoded.resize((decoded.width * 2, decoded.height * 2), Image.Resampling.NEAREST)
            for offset, ink in ((0, '#f4edda'), (408, '#283c32')):
                x, y = index * 168, ordinal * 102 + offset
                review.alpha_composite(larger, (x + (168-larger.width)//2, y+4))
                labels.text((x+7, y+87), f'{DIRECTIONS[ordinal]} {index + 1}  {decoded.width}x{decoded.height}', fill=ink)
        if binary[end:] != raw[end:]:
            raise ValueError(f'Guide nonpixel trailer changed: {path}')
        common = {'nativePath': path, 'sourceSha256': IO['digest'](raw), 'sourcePacked': True, 'sourceLoose': False}
        items.append({**common, **IO['write'](HERE / name, binary, check), 'frames': pngs})
        sources.append({**common, 'sourcePackageEntry': entry, 'sourceCompressedSha256': compressed, 'metadata': meta})
        proof.append({'nativePath': path, 'descriptor': descriptors[ordinal], 'poses': records})

    IO['json_write'](HERE / 'art-evidence.json', {
        'schemaVersion': 1, 'master': IO['record'](MASTER), 'generation': IO['record'](GENERATION),
        'resources': proof, 'review': IO['png_write'](HERE / 'native-contact.png', review, check),
    }, check)
    return items, sources, base_pkg, base_idx


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--verify-effect-root', type=Path)
    parser.add_argument('--base-data', type=Path, default=STOCK)
    parser.add_argument('--overlay', choices=('four-way-guide-fixture-v1','four-way-guide-live-v1'),
                        default='four-way-guide-fixture-v1')
    args = parser.parse_args()
    items, sources, package, index = build(args.base_data, args.verify_effect_root, args.check)
    folder = HERE / args.overlay
    contract = {
        'schemaVersion': 1,
        'sourceArchiveSha256': 'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7',
        'sourcePackage': {'sha256': IO['digest'](package)},
        'sourceIndex': {'sha256': IO['digest'](index)},
        'items': sources,
    }
    record = IO['json_write'](folder / 'source-contract.json', contract, args.check)
    manifest = folder / 'manifest.json'
    IO['json_write'](manifest, {
        'schemaVersion': 1, 'purpose': 'Original Spring Festival four-direction guide lantern',
        'sourceContract': record, 'items': items,
    }, args.check)
    if args.fixture:
        FIT['UTIL']['fixture'](args.base_data, manifest, contract, args.check)
    print('Verified four original native guide directions and sixteen authored poses.')


if __name__ == '__main__':
    main()
