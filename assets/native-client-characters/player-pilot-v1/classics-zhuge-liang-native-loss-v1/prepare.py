"""Register the original two-frame Zhuge Liang crying reaction in his native cloth bank."""

import argparse
from configparser import RawConfigParser
from pathlib import Path
import re
import runpy
import struct
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
SOURCE = ROOT / '.artifacts/reference-inputs'
PREFIX = 'QQTang-Local/runtime/client-patched/'
WIN = runpy.run_path(str(HERE.parent / 'classics-zhuge-liang-native-victory-v1/prepare.py'))
IO, NATIVE, READER, FIXTURE = (WIN[key] for key in ('IO', 'NATIVE', 'READER', 'FIXTURE'))
MASTER = HERE / 'master-v1.png'
GENERATION = HERE / 'master-v1.png.generation.json'
PATH = 'object/cloth/cloth12001_lose.img'
CRY_ALIAS = 'object/cloth/cloth12001_cry.img'
OPTIONAL = 'object/cloth/cloth12001_lose_m.img'
GATE_LOOKALIKE = 'object/cloth/cloth12005_lose.img'
FRAME_WINDOWS = ((15, 28, 70, 53), (13, 31, 74, 50))
PHASES = ('eyes-close', 'bow-and-splash')


def route(source_idx, source_pkg, entries):
    evidence = WIN['registered_route'](source_idx, source_pkg, entries)
    numbered = re.compile(re.escape(PREFIX) + r'object/player/player(\d+)\.(ini|cfg)', re.I)
    with ZipFile(WIN['ARCHIVE']) as archive:
        loose_names = {item.lower().removeprefix(PREFIX.lower()) for item in archive.namelist()}
        text, binary = {}, {}
        for member in archive.namelist():
            match = numbered.fullmatch(member)
            if match is None:
                continue
            role = int(match[1])
            raw = archive.read(member)
            if match[2].lower() == 'cfg':
                bank = struct.unpack_from('<7I', raw, 13 * 28)
                binary[role] = bank[0], bank[5]
                continue
            config = RawConfigParser()
            config.read_string(raw.decode('gb18030'))
            text[role] = config.getint('stand', 'cloth', fallback=0), config.getint('lose', 'cloth', fallback=0)
            if role == 20:
                if any(dict(config[action]) != {'cloth': '12005'} for action in ('lose', 'cry')):
                    raise ValueError('Role20 crying uses a different registered layer')
        script = archive.read(f'{PREFIX}object/player/player.py')
        if not re.search(rb'(?m)^actCry[ \t]*=[ \t]*8[ \t]*\r?$', script):
            raise ValueError('The pinned script does not map actCry to code 8')
    owners = sorted(role for role, (base, gate) in (text | binary).items() if base == 12001 and gate > 0)
    if (owners != [20] or text[20] != (12001, 12005) or PATH in loose_names or GATE_LOOKALIKE in (entries.keys() | loose_names)
            or not all(key in entries for key in (PATH, CRY_ALIAS, OPTIONAL))):
        raise ValueError('The pinned losing bank or its sole default consumer changed')
    packed_original, _ = READER.unpack_resource(source_pkg, entries[PATH])
    alias, _ = READER.unpack_resource(source_pkg, entries[CRY_ALIAS])
    if packed_original != alias:
        raise ValueError('The separate source cry entry differs from lose')
    fields = ('roleId', 'identity', 'roster', 'iniSha256', 'sourceClientSha256', 'loaderEvidence',
              'sourcePackageSha256', 'sourceIndexSha256', 'scannedNumberedIni', 'scannedNumberedCfg')
    return {'schemaVersion': 1, **{key: evidence[key] for key in fields},
            'nativePath': PATH, 'defaultConsumers': owners, 'baseClothId': 12001,
            'configuredLoseGate': 12005, 'configuredCryGate': 12005, 'absentGateNumberPath': GATE_LOOKALIKE,
            'nativeActionCode': 8, 'typedAssetId': 22 << 24 | 12001 << 8 | 8,
            'scriptEvidenceSha256': IO['digest'](script),
            'separateSamePixelCryEntry': CRY_ALIAS, 'separateCryExecutionProven': False,
            'unverifiedMonochromePath': OPTIONAL}


def generated_art():
    proof = IO['read'](GENERATION)
    if IO['digest'](MASTER.read_bytes()) != proof['sha256'] or len(proof['references']) != 4:
        raise ValueError('The mother sheet differs from the generation record')
    for item in [proof['prompt'], proof['submission'], proof['returnedMetadata'], *proof['references']]:
        if IO['record'](ROOT / item['file'])['sha256'] != item['sha256']:
            raise ValueError(f'Generation source or metadata changed: {item["file"]}')
    with Image.open(MASTER) as image:
        if image.mode != 'RGBA' or image.getchannel('A').getextrema() != (0, 255):
            raise ValueError('The generated original must have real transparent and opaque pixels')
        cut = image.width // 2
        regions = [(0, 0, cut, image.height), (cut, 0, image.width, image.height)]
        for cell in regions:
            piece = image.crop(cell)
            alpha = piece.getchannel('A').point(lambda value: value if value >= 8 else 0)
            bounds = alpha.getbbox()
            if not bounds or min(bounds[0], bounds[1], piece.width - bounds[2], piece.height - bounds[3]) < 12:
                raise ValueError('Unusable sprite extent or insufficient transparent space at the cut')
            piece.putalpha(alpha)
            yield piece.crop(bounds), [bounds[0] + cell[0], bounds[1], bounds[2] + cell[0], bounds[3]]


def native_export(picture, frame):
    output = (frame['width'], frame['height'])
    resize = tuple(out / src for out, src in zip(output, picture.size, strict=True))
    stretch = max(resize) / min(resize)
    if stretch > 1.4:
        raise ValueError(f'Registering would distort the drawn pose: {stretch:.3f}')
    scaled = picture.convert('RGBa').resize(output, Image.Resampling.LANCZOS).convert('RGBA')
    if scaled.getchannel('A').getextrema() != (0, 255):
        raise ValueError('Native frame lost true transparency or opaque paint')
    return scaled, stretch


def blue_tears(image):
    pieces = [[], []]
    for y in range(image.height):
        for x in range(image.width):
            r, g, b, a = image.getpixel((x, y))
            if a >= 90 and b > g and b - r >= 22 and g - r >= 14:
                pieces[int(x >= image.width / 2)].append(y)
    stats = [{'count': len(ys), 'minY': min(ys, default=100), 'maxY': max(ys, default=0)} for ys in pieces]
    if min(s['count'] for s in stats) < 35 or min(s['maxY'] - s['minY'] for s in stats) < 16:
        raise ValueError(f'Both vivid tear arcs must be visible in the decoded pixels: {stats}')
    return stats


def preview(decoded):
    board = Image.new('RGBA', (606, 274), '#29463d')
    pen = ImageDraw.Draw(board)
    for idx, (frame, sprite) in enumerate(decoded):
        stage = Image.new('RGBA', (100, 100))
        stage.alpha_composite(sprite, tuple(frame['frameOffset']))
        x = idx * 303
        pen.text((x + 12, 12), f'{idx:02d} {PHASES[idx]}', fill='#f0e6cb')
        pen.line((x + 25, 31 + 2 * 81, x + 175, 31 + 2 * 81), fill='#748874')
        pen.line((x + 198, 91 + 81, x + 286, 91 + 81), fill='#748874')
        board.alpha_composite(stage.resize((200, 200), Image.Resampling.NEAREST), (x + 6, 31))
        board.alpha_composite(stage, (x + 190, 91))
        pen.text((x + 12, 247), '2x stage', fill='#f0e6cb')
        pen.text((x + 206, 197), '1x stage', fill='#f0e6cb')
    return board


def build(base, overlay, expected_hashes, check):
    source_pkg, source_idx, rows = FIXTURE['package'](SOURCE)
    source_entries = WIN['index_paths'](rows)
    evidence = route(source_idx, source_pkg, source_entries)
    original, packed_hash = READER.unpack_resource(source_pkg, source_entries[PATH])
    original_package, original_index, rows = FIXTURE['package'](base)
    baseline = tuple(IO['digest'](raw) for raw in (original_package, original_index))
    if expected_hashes and baseline != expected_hashes:
        raise ValueError('Isolated snapshot differs from its installation receipt')
    active_entries = WIN['index_paths'](rows)
    for filename in (PATH, CRY_ALIAS, OPTIONAL):
        if READER.unpack_resource(original_package, active_entries[filename]) != READER.unpack_resource(source_pkg, source_entries[filename]):
            raise ValueError(f'A previous delivery already owns {filename}')
    meta, _ = NATIVE['inspect_native'](original, metadata_only=True)
    frames = meta['frames']
    frame_windows = tuple((*row['frameOffset'], row['width'], row['height']) for row in frames)
    if (meta['directions'], meta['declaredCanvas'], frame_windows) != (1, [100, 100], FRAME_WINDOWS):
        raise ValueError('Native cry frame registration changed')

    prepared, registration = {}, {}
    for (sprite, bounds), frame in zip(generated_art(), frames, strict=True):
        raster, stretch = native_export(sprite, frame)
        i = frame['index']
        prepared[i] = raster
        registration[i] = {'phase': PHASES[i], 'sourceAlpha8BoundsLTRB': bounds, 'sourceScaleStretch': stretch}
    payload, after, decoded = NATIVE['replace_frames'](original, prepared)
    if IO['framing'](original, frames) != IO['framing'](payload, after['frames']):
        raise ValueError('Native non-pixel bytes changed')
    if len({row['encodedPixelSha256'] for row in after['frames']}) != 2:
        raise ValueError('The two phases must differ after encoding')
    files = []
    for frame, raster in decoded:
        i = frame['index']
        stats = blue_tears(raster)
        alpha = IO['measure'](raster)
        prior = IO['measure'](NATIVE['decode_native_frame'](original, frames[i]))
        for threshold in ('8', '32'):
            art_alpha, source_alpha = alpha[threshold], prior[threshold]
            if art_alpha['bounds'] != source_alpha['bounds']:
                raise ValueError(f'Registered painted bounds differ from the native window: frame {i}')
            difference = abs(art_alpha['visiblePixels'] - source_alpha['visiblePixels']) / source_alpha['visiblePixels']
            if difference > .12:
                raise ValueError(f'Registered painted coverage exceeds the window tolerance: frame {i}')
        files.append({**IO['png_write'](HERE / f'{i:02d}-{PHASES[i]}.png', raster, check),
                      'index': i, 'nativeOffset': frame['frameOffset'], 'nativeSize': raster.size,
                      'decodedAlpha': alpha, 'nativeSourceAlpha': prior, 'tearPixels': stats, **registration[i]})
    item = {**IO['write'](HERE / 'cloth12001_lose.img', payload, check), 'nativePath': PATH,
            'sourceSha256': IO['digest'](original), 'sourcePacked': True, 'sourceLoose': False, 'frames': files}
    contract = {'schemaVersion': 1, 'sourceArchiveSha256': READER.ARCHIVE_SHA256,
                'sourcePackage': {'sha256': baseline[0]}, 'sourceIndex': {'sha256': baseline[1]},
                'items': [{'nativePath': PATH, 'sourceSha256': item['sourceSha256'], 'sourcePacked': True,
                           'sourceLoose': False, 'sourcePackageEntry': active_entries[PATH],
                           'sourceCompressedSha256': packed_hash, 'metadata': meta}]}
    manifest = overlay / 'manifest.json'
    IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': __doc__,
                                'sourceContract': IO['json_write'](overlay / 'source-contract.json', contract, check),
                                'route': IO['json_write'](HERE / 'routing-evidence.json', evidence, check),
                                'sourceArtwork': IO['record'](GENERATION),
                                'preview': IO['png_write'](HERE / 'preview.png', preview(decoded), check),
                                'nativeRuntimeVerified': False, 'userVisualAccepted': False, 'items': [item]}, check)
    return manifest, contract


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--base-data', type=Path)
    parser.add_argument('--base-receipt', type=Path)
    args = parser.parse_args()
    if bool(args.base_data) != bool(args.base_receipt):
        parser.error('An alternate package requires its readback receipt')
    base = args.base_data.resolve() if args.base_data else SOURCE
    overlay = HERE / ('verified-overlay' if args.base_data else 'stock-overlay')
    expected = None
    if args.base_receipt:
        readback = IO['read'](args.base_receipt)
        expected = readback['installedPackageSha256'], readback['installedIndexSha256']
    manifest, contract = build(base, overlay, expected, args.check)
    if args.fixture:
        FIXTURE['fixture'](base, manifest, contract, args.check)
    print(f'Zhuge Liang loss: two native RGBA frames and exclusive Role20 cry route ({overlay.name}).')


if __name__ == '__main__':
    main()
