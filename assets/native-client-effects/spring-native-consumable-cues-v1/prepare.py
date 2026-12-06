"""Register original inventory effect art in its fixed native DIMG frame windows."""

import argparse
import ast
from collections import Counter
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FIT = runpy.run_path(str(ROOT / 'assets/maps/spring-native-treasure-break-props-v1/prepare.py'))
IO = runpy.run_path(str(ROOT / 'assets/maps/spring-native-tutorial-bun-completion-v1/standing/native_frame_codec.py'))
CODEC, READER = FIT['CODEC'], FIT['READER']
SOURCE = FIT['ORIGINAL']
ARCHIVE_ROOT = 'QQTang-Local/runtime/client-patched/'
SOURCE_SHA = (
    '3f5a8dfe0f629bd8bbd02ea81226f69be968e1e4c5d737ac78439a7221c1188a',
    '7f26487ceef121ab4352fab8d26051ddb88c8db8fc591c4ac4f267ac5c6e355e',
)
EFFECTS = {
    61: ('flame', 'huoyan_yaoshui', 1),
    62: ('super-flame', 'chaoji_huoyan', 1),
    63: ('speed', 'sudu_yaoshui', 1),
    64: ('syrup', 'putong_tangjiang', 1),
    65: ('super-syrup', 'chaoji_tangjiang', 1),
    66: ('concealment', 'toumingpaopao_yaoshui', 2),
    67: ('universal', 'wanneng_yaoshui', 1),
    71: ('dash', 'chongci_yaoshui', 2),
    107: ('ice-resistance', 'hanbindikang', 1),
    108: ('fire-resistance', 'huoyandikang', 1),
    109: ('lightning-resistance', 'shandiandikang', 1),
    111: ('antidote', 'jieduyao', 1),
}


def parse_tracks(archive, effect_root, image_id, descriptor, expected_count):
    path = f'effect/{descriptor}.eff'
    member = ARCHIVE_ROOT + path
    original = archive.read(member)
    version, tracks, _ = ast.literal_eval(original.decode('ascii'))
    selected = [{'trackIndex': index, 'keyTimesMs': [key[0] for key in keys]}
                for index, (header, keys) in enumerate(tracks)
                if header[0] == image_id and header[1][0] == f'magic{image_id}']
    if version != 9 or len(selected) != expected_count:
        raise ValueError(f'Unexpected binding: {member} -> magic{image_id}')
    if effect_root and (effect_root / path).read_bytes() != original:
        raise ValueError(f'Effect descriptor differs in the specified client: {path}')
    return {'path': path, 'archiveMember': member, 'sha256': IO['digest'](original), 'tracks': selected}


def board_region(master, position):
    column, row = position % 4, position // 4
    return [round(column * master.width / 4), round(row * master.height / 3),
            round((column + 1) * master.width / 4), round((row + 1) * master.height / 3)]


def alpha_fits(before, after):
    return all(new['box'] and abs(new['pixels'] / old['pixels'] - 1) <= .12
               and max(abs(a - b) for a, b in zip(new['box'], old['box'], strict=True)) <= 1
               for old, new in zip(before, after, strict=True))


def fit_concealment(slot, original):
    """Keep the bottle ring round by tapering the wider master body below its jade clasp."""
    bounds = slot.getchannel('A').point(lambda a: 255 if a >= 32 else 0).getbbox()
    master = slot.crop(bounds).convert('RGBa')
    before = FIT['coverage'](original.getchannel('A'))
    for taper in (.18, .23, .28, .33, .38):
        shaped = Image.new('RGBa', master.size)
        for y in range(master.height):
            y_in_bottle = y / master.height
            distance_from_clasp = min(1, abs(y_in_bottle - .42) / .19)
            new_width = round(master.width * (1 - taper * distance_from_clasp))
            strip = master.crop((0, y, master.width, y + 1))
            strip = strip.resize((new_width, 1), Image.Resampling.LANCZOS)
            shaped.paste(strip, ((master.width - new_width) // 2, y))
        authored = shaped.resize(original.size, Image.Resampling.LANCZOS).convert('RGBA')
        encoded_alpha = authored.getchannel('A').point(FIT['COMMON']['ALPHA_LUT'])
        if alpha_fits(before, FIT['coverage'](encoded_alpha)):
            return authored, {'cropInRegion': bounds, 'widthTaper': taper,
                              'targetXYWH': [0, 0, authored.width, authored.height]}
    raise ValueError('The concealment vial exceeds the fixed native alpha footprint')


def build(verify_effect_root, check):
    package, index, rows = FIT['package'](SOURCE)
    if (IO['digest'](package), IO['digest'](index)) != SOURCE_SHA:
        raise ValueError('Original object package or index has changed')
    by_path = {row['path'].replace('\\', '/').casefold(): row for row in rows}
    relatives = Counter(row['packageOffset'] for row in rows)
    master_path = HERE / 'master.png'
    receipt_path = HERE / 'master.png.generation.json'
    master_record = IO['record'](master_path)
    if master_record['sha256'] != IO['read'](receipt_path)['sha256']:
        raise ValueError('Generation receipt and potion master differ')
    board = IO['load_image'](master_path)
    swatches = Image.new('RGBA', (1104, 448), '#223c37')
    swatches.paste('#eae0c3', (0, 224, 1104, 448))
    labels = ImageDraw.Draw(swatches)
    output, source_items, art = [], [], []

    with ZipFile(FIT['ARCHIVE']) as archive:
        for position, (image_id, (label, descriptor, expected)) in enumerate(EFFECTS.items()):
            effect = parse_tracks(archive, verify_effect_root, image_id, descriptor, expected)
            source_path = f'object/magic/magic{image_id:04d}.img'
            row = by_path[source_path]
            stock, compressed = READER.unpack_resource(package, row)
            metadata, _ = CODEC['inspect_native'](stock, metadata_only=True)
            frame, = metadata['frames']
            if (frame['pixelMode'] != 3 or frame['empty'] or metadata['directions'] != 1
                    or relatives[row['packageOffset']] != 1):
                raise ValueError(f'Unexpected image window or package alias: {source_path}')
            original = CODEC['decode_native_frame'](stock, frame)
            rect = board_region(board, position)
            slot = board.crop(rect)
            alpha_box = slot.getchannel('A').point(lambda a: 255 if a >= 96 else 0).getbbox()
            if not alpha_box or any(edge < 8 for edge in (
                    alpha_box[0], alpha_box[1], slot.width - alpha_box[2], slot.height - alpha_box[3])):
                raise ValueError(f'The master cell is empty or reaches a neighboring cell: {label}')
            if image_id == 66:
                fitted, profile = fit_concealment(slot, original)
                profile.update({'source': master_record, 'sourceRegion': rect})
            else:
                fitted, profile = FIT['authored_window']((master_path, rect), original)
            payload, _, [(new_frame, decoded)] = CODEC['replace_frames'](stock, {0: fitted})
            if (len(payload) != len(stock) or new_frame['frameOffset'] != frame['frameOffset']
                    or payload[:frame['pixelDataOffset']] != stock[:frame['pixelDataOffset']]):
                raise ValueError(f'Native framing changed: {source_path}')
            before = FIT['coverage'](original.getchannel('A'))
            after = FIT['coverage'](decoded.getchannel('A'))
            if not alpha_fits(before, after):
                raise ValueError(f'Encoded alpha footprint differs: {source_path}')
            png = IO['png_write'](HERE / f'{label}.png', decoded, check)
            profile['generation'] = IO['record'](receipt_path)
            common = {'nativePath': source_path, 'sourceSha256': IO['digest'](stock),
                      'sourcePacked': True, 'sourceLoose': False}
            output.append({**common, **IO['write'](HERE / Path(source_path).name, payload, check),
                           'frames': [{'index': frame['index'], **png}]})
            source_items.append({**common, 'sourcePackageEntry': row,
                                 'sourceCompressedSha256': compressed, 'metadata': metadata})
            art.append({'imageId': image_id, 'nativePath': source_path, 'effectDescriptor': effect,
                        'art': png, 'derivedFrom': profile, 'offset': frame['frameOffset'], 'size': decoded.size,
                        'sourceAlpha': before, 'decodedAlpha': after})

            x = position % 6 * 184
            y = position // 6 * 109 + 4
            doubled = decoded.resize((decoded.width * 2, decoded.height * 2), Image.Resampling.NEAREST)
            swatches.alpha_composite(decoded, (x + 13, y + 21))
            swatches.alpha_composite(doubled, (x + 63, y))
            labels.text((x + 4, y + 93), f'{image_id} {label}', fill='#f9e9af')
            swatches.alpha_composite(decoded, (x + 13, y + 245))
            swatches.alpha_composite(doubled, (x + 63, y + 224))
            labels.text((x + 4, y + 317), f'{image_id} {label}', fill='#263b31')
    IO['json_write'](HERE / 'art-evidence.json', {
        'schemaVersion': 1, 'master': master_record, 'generation': IO['record'](receipt_path),
        'sourceArchive': {'name': FIT['ARCHIVE'].name,
                          'sha256': 'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7'},
        'trackDescriptorsChanged': False, 'items': art,
        'nativeScalePreview': IO['png_write'](HERE / 'native-contact.png', swatches, check),
    }, check)
    return output, source_items


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--verify-effect-root', type=Path)
    parser.add_argument('--base-data', type=Path, default=SOURCE)
    parser.add_argument('--overlay', choices=('consumable-cues-fixture-v1', 'consumable-cues-live-v1'),
                        default='consumable-cues-fixture-v1')
    args = parser.parse_args()

    outputs, source_items = build(args.verify_effect_root, args.check)
    package, index, rows = FIT['package'](args.base_data)
    by_path = {row['path'].replace('\\', '/').casefold(): row for row in rows}
    for item in source_items:
        row = by_path[item['nativePath']]
        raw, compressed = READER.unpack_resource(package, row)
        if (row, IO['digest'](raw), compressed) != (
                item['sourcePackageEntry'], item['sourceSha256'], item['sourceCompressedSha256']):
            raise ValueError(f'The overlay base already changes {item["nativePath"]}')
    overlay = HERE / args.overlay
    contract = {
        'schemaVersion': 1, 'sourcePackage': {'sha256': IO['digest'](package)},
        'sourceIndex': {'sha256': IO['digest'](index)}, 'items': source_items,
    }
    evidence = IO['json_write'](overlay / 'source-contract.json', contract, args.check)
    manifest = overlay / 'manifest.json'
    IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': 'Native Spring consumable cues',
                                'sourceContract': evidence, 'items': outputs}, args.check)
    if args.fixture:
        FIT['UTIL']['fixture'](args.base_data, manifest, contract, args.check)
    print(f'Twelve original DIMG resources registered to {sum(x[2] for x in EFFECTS.values())} stock effect tracks.')


if __name__ == '__main__':
    main()
