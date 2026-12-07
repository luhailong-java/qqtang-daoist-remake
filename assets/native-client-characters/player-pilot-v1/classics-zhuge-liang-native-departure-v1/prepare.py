"""Register Zhuge Liang's painted rising cloud spirit in the exact native death bank."""

import argparse
from configparser import RawConfigParser
from io import BytesIO
from pathlib import Path
import re
import runpy
import struct
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
WIN = runpy.run_path(str(HERE.parent / 'classics-zhuge-liang-native-victory-v1/prepare.py'))
IO, NATIVE, READER, FIXTURE = (WIN[key] for key in ('IO', 'NATIVE', 'READER', 'FIXTURE'))
SOURCE = WIN['SOURCE']
MASTER = HERE / 'master-v1.png'
GENERATION = HERE / 'master-v1.png.generation.json'
PATH = 'object/cloth/cloth12001_die.img'
GATE_ONLY_PATH = 'object/cloth/cloth12005_die.img'
VARIANT_PATH = 'object/cloth/cloth12001_die_m.img'
SOURCE_SHA256 = '1b95dc8345bfc42d080aa13b60a6004b2276f1b21513a896af9a3e8326971eff'
CANVAS = (85, 142)
WINDOWS = ((24,78,37,56),(23,74,38,57),(22,69,41,61),(22,64,42,67),(22,59,41,71),
           (22,53,42,71),(22,48,42,71),(22,43,42,71),(22,38,42,71),(0,0,0,0))
POSES = (0, 0, 1, 1, 1, 2, 2, 2, 2)
PHASES = ('cloud-gather', 'cloud-rise', 'cloud-drift')
PREVIEW_HOLDS = (95, 95, 95, 95, 95, 95, 95, 95, 95, 250)


def native_route(index, package, entries):
    proof = WIN['registered_route'](index, package, entries)
    prefix = WIN['PREFIX']
    numbered = re.compile(re.escape(prefix) + r'object/player/player(\d+)\.(ini|cfg)', re.I)
    with ZipFile(WIN['ARCHIVE']) as archive:
        loose = {member.lower().removeprefix(prefix.lower()) for member in archive.namelist()}
        text, binary = {}, {}
        for member in archive.namelist():
            match = numbered.fullmatch(member)
            if match is None:
                continue
            role = int(match[1])
            raw = archive.read(member)
            if match[2].lower() == 'cfg':
                bank = struct.unpack_from('<7I', raw, 13 * 28)
                binary[role] = bank[0], bank[3]
            else:
                ini = RawConfigParser()
                ini.read_string(raw.decode('gb18030'))
                text[role] = ini.getint('stand', 'cloth', fallback=0), ini.getint('die', 'cloth', fallback=0)
                if role == 20 and dict(ini['die']) != {'cloth': '12005'}:
                    raise ValueError('Role20 uses a different death layer')
        script = archive.read(prefix + 'object/player/player.py')
        if not re.search(rb'(?m)^actDie[ \t]*=[ \t]*6[ \t]*\r?$', script):
            raise ValueError('Fixed script action is not actDie=6')
    owners = sorted(role for role, (base, gate) in (text | binary).items() if base == 12001 and gate > 0)
    if (owners != [20] or text[20] != (12001, 12005) or PATH not in entries or PATH in loose
            or (entries.keys() | loose) & {GATE_ONLY_PATH, VARIANT_PATH}):
        raise ValueError('Original action ownership or file routes differ')
    return {'schemaVersion': 1, 'roleId': 20, 'identity': proof['identity'],
            'iniSha256': proof['iniSha256'], 'loaderEvidence': proof['loaderEvidence'],
            'sourceClientSha256': proof['sourceClientSha256'], 'numberedIni': len(text), 'numberedCfg': len(binary),
            'sourcePlayerScriptSha256': IO['digest'](script), 'baseClothIdFromStand': 12001, 'configuredDieGate': 12005,
            'nativeActionCode': 6, 'typedAssetId': 22 << 24 | 12001 << 8 | 6, 'nativePath': PATH,
            'defaultConsumers': owners, 'absentGateNumberPath': GATE_ONLY_PATH, 'absentMonochromePath': VARIANT_PATH}


def load_art():
    proof = IO['read'](GENERATION)
    if IO['digest'](MASTER.read_bytes()) != proof['sha256'] or len(proof['references']) != 4:
        raise ValueError('Generated art identity or receipt changed')
    for item in [proof['prompt'], proof['submission'], proof['returnedMetadata'], *proof['references']]:
        if IO['record'](ROOT / item['file'])['sha256'] != item['sha256']:
            raise ValueError(f'Changed source image or receipt: {item["file"]}')
    with Image.open(MASTER) as sheet:
        if sheet.mode != 'RGBA' or sheet.getchannel('A').getextrema()[0] != 0:
            raise ValueError('Expected an actually transparent original')
        for i in range(3):
            left = sheet.width * i // 3
            pose = sheet.crop((left, 0, sheet.width * (i + 1) // 3, sheet.height))
            alpha = pose.getchannel('A')
            box = alpha.point(lambda value: 255 if value >= 72 else 0).getbbox()
            if not box or min(box[0], box[1], pose.width - box[2], pose.height - box[3]) < 6:
                raise ValueError(f'Cloud spirit pose {i} crosses the source cell border')
            pose = pose.crop(box)
            pose.putalpha(alpha.crop(box).point(lambda value: value if value >= 12 else 0))
            yield pose, (box[0] + left, box[1], box[2] + left, box[3])


def percentile(histogram, fraction):
    position = sum(histogram[1:]) * fraction
    total = 0
    for value, count in enumerate(histogram[1:], 1):
        total += count
        if total >= position:
            return value
    raise ValueError('The source phase unexpectedly contains no visible alpha')


def alpha_profile(stock):
    alpha = stock.getchannel('A')
    split_y = stock.height // 5
    body_alpha = alpha.crop((0, split_y, stock.width, stock.height))
    ring_alpha = alpha.crop((0, 0, stock.width, split_y))
    return percentile(body_alpha.histogram(), .58), percentile(ring_alpha.histogram(), .94)


def fit(pose, stock, i):
    width, height = stock.size
    scaled_width = min(width, round(pose.width * height / pose.height * 1.28))
    stretch = (scaled_width / pose.width) / (height / pose.height)
    drawing = Image.new('RGBA', stock.size)
    resized = pose.convert('RGBa').resize((scaled_width, height), Image.Resampling.LANCZOS).convert('RGBA')
    drawing.alpha_composite(resized, ((width - scaled_width) // 2, 0))
    color = drawing.convert('RGB')
    cloud_gray = ImageOps.colorize(ImageOps.grayscale(color), '#313b3e', '#f1fff4')
    painted = Image.blend(color, cloud_gray, .58 + i * .035)
    body_alpha, ring_alpha = alpha_profile(stock)
    original = drawing.getchannel('A')
    split_y = height // 5
    for y in range(height):
        cap = ring_alpha if y < split_y else body_alpha
        row = original.crop((0, y, width, y + 1)).point(lambda value: round(value * cap / 255))
        original.paste(row, (0, y))
    painted.putalpha(original)
    return painted, (body_alpha, ring_alpha), stretch


def animation(sprites):
    frames = []
    for sprite in sprites:
        board = Image.new('RGBA', CANVAS, '#29443e')
        board.alpha_composite(sprite)
        frames.append(board.resize((170, 284), Image.Resampling.NEAREST).convert('RGB'))
    buffer = BytesIO()
    frames[0].save(buffer, format='PNG', save_all=True, append_images=frames[1:], duration=PREVIEW_HOLDS, loop=1)
    raw = buffer.getvalue()
    with Image.open(BytesIO(raw)) as check:
        if check.n_frames != len(frames) or check.info['loop'] != 1:
            raise ValueError('Expected every departure position and a one-shot preview')
        for i, frame in enumerate(frames):
            check.seek(i)
            if check.info['duration'] != PREVIEW_HOLDS[i] or check.tobytes() != frame.tobytes():
                raise ValueError(f'Preview changed frame {i}')
    return raw


def contact(stages, offsets):
    board = Image.new('RGBA', (860, 596), '#29443e')
    pen = ImageDraw.Draw(board)
    for i, stage in enumerate(stages):
        x, y = i % 5 * 172, i // 5 * 298
        board.alpha_composite(stage.resize((170, 284), Image.Resampling.NEAREST), (x, y + 12))
        label = f'{i:02d} y {offsets[i][1]}' if i < len(offsets) else f'{i:02d} blank'
        pen.text((x + 5, y + 5), label, fill='#f0e6cb')
    return board


def build(base, output, receipt_hashes, check):
    source_pkg, source_idx, rows = FIXTURE['package'](SOURCE)
    source = WIN['index_paths'](rows)
    route = native_route(source_idx, source_pkg, source)
    original, compressed = READER.unpack_resource(source_pkg, source[PATH])
    active_pkg, active_idx, rows = FIXTURE['package'](base)
    hashes = IO['digest'](active_pkg), IO['digest'](active_idx)
    if receipt_hashes and receipt_hashes != hashes:
        raise ValueError('The isolated package differs from its verification receipt')
    active = WIN['index_paths'](rows)
    if READER.unpack_resource(active_pkg, active[PATH]) != (original, compressed):
        raise ValueError('The proposed baseline already changes Zhuge Liang departure')
    metadata, _ = NATIVE['inspect_native'](original, metadata_only=True)
    slots = metadata['frames']
    geometry = tuple((*slot['frameOffset'], slot['width'], slot['height']) for slot in slots)
    pixels = tuple(slot['pixelMode'] for slot in slots)
    if (IO['digest'](original), metadata['declaredCanvas'], metadata['directions'], geometry, pixels) != (
            SOURCE_SHA256, list(CANVAS), 1, WINDOWS, (3,) * 9 + (0,)):
        raise ValueError('The registered native cloud rise and blank terminal frame changed')

    art = tuple(load_art())
    pixels, details, profiles = {}, {}, []
    for index, cel_index in enumerate(POSES):
        picture, crop = art[cel_index]
        stock = NATIVE['decode_native_frame'](original, slots[index])
        pixels[index], profile, stretch = fit(picture, stock, index)
        profiles.append(profile)
        details[index] = {'phase': PHASES[cel_index], 'sourceAlpha72BoundsLTRB': crop, 'bodyAlphaTarget': profile[0],
                          'ringAlphaTarget': profile[1], 'resampleStretch': stretch, 'nativeSourceAlpha': IO['measure'](stock)}
    if not all(left[0] >= right[0] for left, right in zip(profiles[:-1], profiles[1:], strict=True)):
        raise ValueError('Source body fade does not decay after departure began')
    replacement, decoded_meta, images = NATIVE['replace_frames'](original, pixels)
    after = decoded_meta['frames']
    if (IO['framing'](original, slots[:-1]) != IO['framing'](replacement, after[:-1])
            or original[slots[9]['offset']:] != replacement[after[9]['offset']:]):
        raise ValueError('Native headers or terminal padding changed')
    if len({row['encodedPixelSha256'] for row in after[:-1]}) != 9:
        raise ValueError('Expected nine distinct native positions before the blank one')

    files, stages = [], []
    for slot, picture in images:
        i = slot['index']
        if i == 9:
            continue
        stage = Image.new('RGBA', CANVAS)
        stage.alpha_composite(picture, tuple(slot['frameOffset']))
        stages.append(stage)
        alpha = IO['measure'](picture)
        bounds = alpha['8']['bounds']
        if not bounds or bounds[3] != picture.height or picture.getchannel('A').getextrema()[1] < 16:
            raise ValueError(f'The painted cloud is clipped or invisible in slot {i}')
        files.append({**IO['png_write'](HERE / 'frames' / f'frame-{i:02}.png', picture, check),
                      'index': i, 'offsetXY': slot['frameOffset'], 'nativeSize': picture.size,
                      'decodedAlpha': alpha, **details[i]})
    if len(files) != 9:
        raise ValueError('Expected nine decoded sprites and one tracked empty slot')
    stages.append(Image.new('RGBA', CANVAS))
    out = {**IO['write'](HERE / 'cloth12001_die.img', replacement, check), 'nativePath': PATH,
           'sourceSha256': SOURCE_SHA256, 'sourcePacked': True, 'sourceLoose': False, 'frames': files}
    contract = {'schemaVersion': 1, 'sourceArchiveSha256': READER.ARCHIVE_SHA256,
                'sourcePackage': {'sha256': hashes[0]}, 'sourceIndex': {'sha256': hashes[1]},
                'items': [{'nativePath': PATH, 'sourceSha256': SOURCE_SHA256, 'sourcePacked': True,
                           'sourceLoose': False, 'sourcePackageEntry': active[PATH],
                           'sourceCompressedSha256': compressed, 'metadata': metadata}]}
    manifest = output / 'manifest.json'
    IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': __doc__,
                                'sourceContract': IO['json_write'](output / 'source-contract.json', contract, check),
                                'route': IO['json_write'](HERE / 'routing-evidence.json', route, check),
                                'originalArtwork': IO['record'](GENERATION),
                                'preview': IO['png_write'](HERE / 'preview.png', contact(stages, [s['frameOffset'] for s in slots[:-1]]), check),
                                'previewClip': IO['write'](HERE / 'preview.apng', animation(stages), check),
                                'offlinePreviewHoldsMs': PREVIEW_HOLDS, 'terminalSourceSlot': {'index': 9, 'empty': True},
                                'nativeRuntimeVerified': False, 'userVisualAccepted': False, 'items': [out]}, check)
    return manifest, contract


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--base-data', type=Path)
    parser.add_argument('--base-receipt', type=Path)
    args = parser.parse_args()
    if bool(args.base_data) != bool(args.base_receipt):
        parser.error('An alternate package requires a readback receipt')
    base = args.base_data.resolve() if args.base_data else SOURCE
    output = HERE / ('verified-overlay' if args.base_data else 'stock-overlay')
    hashes = None
    if args.base_receipt:
        readback = IO['read'](args.base_receipt)
        hashes = readback['installedPackageSha256'], readback['installedIndexSha256']
    manifest, contract = build(base, output, hashes, args.check)
    if args.fixture:
        FIXTURE['fixture'](base, manifest, contract, args.check)
    print(f'Zhuge Liang departure: nine visible native positions plus the unchanged empty pad ({output.name}).')


if __name__ == '__main__':
    main()
