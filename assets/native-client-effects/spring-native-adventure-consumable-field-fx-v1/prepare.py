"""Install new field art into the existing native adventure consumable effect tracks."""

import argparse
import ast
from io import BytesIO
from pathlib import Path
import re
import runpy
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageDraw


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ADVENTURE = runpy.run_path(str(HERE.parent / 'spring-native-adventure-consumable-cues-v1/prepare.py'))
FLASH = runpy.run_path(str(HERE.parent / 'spring-native-invincibility-flash-v1/prepare.py'))
FIT, IO, CODEC, READER = (ADVENTURE[key] for key in ('FIT', 'IO', 'CODEC', 'READER'))
PREFIX = ADVENTURE['CUE']['ARCHIVE_ROOT']
PINNED_ARCHIVE = 'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7'
GROUPS = {'healing-and-strength': (2, 88, 103, 126), 'glints-and-wards': (82, 87, 105, 106),
          'elixir-fields': (122, 123, 124, 125)}
# Alpha cut removes atlas overspray while keeping each keycel's independently painted shape.
ART = {
    2: (11, 118, (180, 91, 49)),
    82: (12, 92, (209, 87, 142)),
    87: (10, 126, (180, 224, 211)),
    88: (15, 162, (204, 224, 171)),
    103: (15, 118, (211, 65, 60)),
    105: (8, 96, (162, 211, 179)),
    106: (8, 50, (167, 199, 194)),
    122: (13, 80, (95, 143, 203)),
    123: (15, 108, (229, 184, 66)),
    124: (10, 106, (179, 105, 194)),
    125: (16, 104, (203, 112, 189)),
    126: (1, 24, (235, 199, 106)),
}
AERIAL_APERTURES = {87, 106, 122, 123}
ROUND_LIGHT_CORES = {106, 123}


def tracked_consumers(archive, ids):
    result = {number: [] for number in ids}
    pattern = re.compile(rb"""['"]magic(""" + b'|'.join(str(n).encode() for n in ids) + rb""")['"]""")
    for name in archive.namelist():
        if not name.casefold().startswith((PREFIX + 'effect/').casefold()) or not name.casefold().endswith('.eff'):
            continue
        raw = archive.read(name)
        if not pattern.search(raw):
            continue
        version, tracks, sequence = ast.literal_eval(raw.decode('gb18030'))
        for ordinal, (slot, keys) in enumerate(tracks):
            index = slot[0]
            if index not in result or slot[1][0].casefold() != f'magic{index}':
                continue
            result[index].append({
                'nativePath': name.removeprefix(PREFIX), 'sourceSha256': IO['digest'](raw), 'version': version,
                'trackIndex': ordinal, 'slot': slot, 'keyframes': keys, 'sequence': sequence,
            })
    for number, entries in result.items():
        if not entries:
            raise ValueError(f'No fixed effect references magic{number}')
    return result


def keycels(folder, number, threshold):
    receipt_path = folder / 'master.png.generation.json'
    receipt = IO['read'](receipt_path)
    if receipt['provider'] != 'built-in image_gen' or not receipt['transparentBackgroundRequested']:
        raise ValueError(f'{number}: a transparent original master is required')
    expected = Path(receipt['file'])
    records = (receipt['prompt'], receipt['inputs'], *receipt['references'], {'file': str(expected), 'sha256': receipt['sha256']})
    for source in records:
        if IO['digest']((ROOT / source['file']).read_bytes()) != source['sha256']:
            raise ValueError(f'Generation source bytes changed: {source["file"]}')
    inputs = IO['read'](ROOT / receipt['inputs']['file'])
    uploaded = [Path(value).resolve() for value in receipt['actualUploadedReferencePaths']]
    if (uploaded != [(ROOT / row['file']).resolve() for row in receipt['references']]
            or inputs['referenced_image_paths'] != receipt['actualUploadedReferencePaths']
            or not inputs['transparent_background']
            or inputs['prompt'] != (ROOT / receipt['prompt']['file']).read_text(encoding='utf-8')):
        raise ValueError(f'{number}: generated art must retain its actual source inputs')
    with Image.open(ROOT / expected) as source:
        if source.mode != 'RGBA' or source.getchannel('A').getextrema()[0] >= 8:
            raise ValueError(f'{number}: master lacks an actual transparent background')
        sheet = source.copy()
    cols, rows = (1, 1) if number == 126 else (3, 2)
    cels, bounds = [], []
    for y in range(rows):
        for x in range(cols):
            box = (x * sheet.width // cols, y * sheet.height // rows,
                   (x + 1) * sheet.width // cols, (y + 1) * sheet.height // rows)
            picture = sheet.crop(box)
            alpha = picture.getchannel('A')
            # Keep a small soft feather around each original keycel's stronger paint.
            cutoff = [round(v * min(1, max(0, (v - threshold * .66) / (threshold * .34)))) for v in range(256)]
            picture.putalpha(alpha.point(cutoff))
            inside = picture.getchannel('A').getbbox()
            if not inside:
                raise ValueError(f'{number}: empty art keycel {len(cels)}')
            cels.append(picture.crop(inside).convert('RGBa'))
            bounds.append([box[0] + inside[0], box[1] + inside[1], box[0] + inside[2], box[1] + inside[3]])
    return cels, {'generation': IO['record'](receipt_path), 'masterWindowsLeftTopRightBottom': bounds}


def softened_boundary(image, hue):
    width, height = image.size
    aperture = Image.new('L', image.size)
    radius = [((2 * x + 1 - width) / width) ** 2 for x in range(width)]
    levels = [((2 * y + 1 - height) / height) ** 2 for y in range(height)]
    aperture.putdata([round(255 * min(1, max(0, (1.17 - row - col) / .37)))
                      for row in levels for col in radius])
    ink = ImageChops.multiply(image.getchannel('A'), aperture)
    image.putalpha(ink)
    wash = Image.new('RGBA', image.size, (*hue, 0))
    wash.putalpha(aperture.point(lambda amount: round(amount * .055)))
    wash.alpha_composite(image)
    return wash


def paint(number, phase, total, registered, cels, hue):
    source_alpha = registered.getchannel('A')
    metrics = FLASH['aggregate'](source_alpha)
    visible = metrics[0][0]['box']
    left, top, right, bottom = visible
    slot = phase * (len(cels) - 1) / max(1, total - 1)
    if number == 103:
        # Each medical cross retains its own crisp shape across phase changes.
        slot = round(slot)
    first = int(slot)
    second = min(first + 1, len(cels) - 1)
    weight = slot - first
    extent = right - left, bottom - top
    a = cels[first].resize(extent, Image.Resampling.LANCZOS)
    b = cels[second].resize(extent, Image.Resampling.LANCZOS)
    phase_art = Image.blend(a, b, weight).convert('RGBA')
    if number in AERIAL_APERTURES:
        phase_art = softened_boundary(phase_art, hue)
    layer = Image.new('RGBA', registered.size)
    layer.alpha_composite(phase_art, (left, top))
    if number in ROUND_LIGHT_CORES and metrics[0][1]['pixels']:
        envelope, core = metrics[0]
        # The existing outer window and alpha budget stay fixed. Its round painted
        # highlight follows the authored ring rather than clipping to the old inner box.
        metrics = (envelope, {**core, 'box': envelope['box']}), metrics[1]
    composed = FLASH['opacity_fit'](layer, metrics, hue, soft_shell=True)
    return composed, {'artKeycels': [first, second], 'interpolation': round(weight, 5), 'visibleWindow': visible}


def preview(number, decoded, phase_ms):
    board = Image.new('RGB', (800, 112 * ((len(decoded) + 7) // 8)), '#284a41')
    labels = ImageDraw.Draw(board)
    playing = []
    for position, (row, image) in enumerate(decoded):
        x, y = (position % 8) * 100, (position // 8) * 112
        # 0.5 scale on an opaque comparison backdrop, aligned by the signed native offset.
        tile = Image.new('RGB', (96, 96), '#edd8a3' if position % 2 else '#284a41')
        scaled = image.convert('RGBa').resize((max(1, image.width // 2), max(1, image.height // 2)),
                                               Image.Resampling.LANCZOS).convert('RGBA')
        tile.paste(scaled, (48 + row['frameOffset'][0] // 2, 58 + row['frameOffset'][1] // 2), scaled)
        board.paste(tile, (x, y + 12))
        labels.text((x + 2, y + 1), f'{number:04} / {position:02}', fill='white')
        clip = Image.new('RGBA', (200, 210), '#284a41')
        clip.alpha_composite(image, (100 + row['frameOffset'][0], 116 + row['frameOffset'][1]))
        playing.append(clip)
    return board, playing, phase_ms


def item_from_native(number, raw, folder, effects, check):
    total, cutoff, hue = ART[number]
    meta, _ = CODEC['inspect_native'](raw, metadata_only=True)
    entries = meta['frames']
    if (len(entries) != total or meta['directions'] != 1 or meta['trailingByteLength']
            or any(row['empty'] or row['pixelMode'] != 3 for row in entries)):
        raise ValueError(f'{number}: fixed native effect framing changed')
    cels, provenance = keycels(folder, number, cutoff)
    originals, replacement, measures, alias = {}, {}, [], {}
    for row in entries:
        i = row['index']
        old = CODEC['decode_native_frame'](raw, row)
        originals[i] = old
        same_as = alias.setdefault((old.size, old.tobytes()), i)
        if same_as == i:
            replacement[i], placement = paint(number, i, total, old, cels, hue)
        else:
            replacement[i] = replacement[same_as]
            placement = measures[same_as]['placement']
        measures.append({'index': i, 'offset': row['frameOffset'], 'size': old.size, 'aliasOf': same_as,
                         'sourceAlpha': FIT['coverage'](old.getchannel('A')), 'placement': placement})
    blob, _, decoded = CODEC['replace_frames'](raw, replacement)
    built, _ = CODEC['inspect_native'](blob, metadata_only=True)
    if len(raw) != len(blob) or IO['framing'](raw, entries) != IO['framing'](blob, built['frames']):
        raise ValueError(f'{number}: native nonpixel bytes changed')
    output = []
    decoded_alias = {}
    for (row, image), original, facts in zip(decoded, entries, measures, strict=True):
        i = row['index']
        same_as = decoded_alias.setdefault((image.size, image.tobytes()), i)
        if same_as != facts['aliasOf']:
            raise ValueError(f'{number} at {i}: native identical-frame relation changed')
        if built['frames'][i]['encodedPixelSha256'] == original['encodedPixelSha256']:
            raise ValueError(f'{number} at {i}: native encoded pixels were unchanged')
        readback_alpha = FIT['coverage'](image.getchannel('A'))
        if (image.getchannel('A').histogram() != originals[i].getchannel('A').histogram()
                or readback_alpha[0] != facts['sourceAlpha'][0]
                or (number not in ROUND_LIGHT_CORES and readback_alpha[1] != facts['sourceAlpha'][1])):
            raise ValueError(f'{number} at {i}: native visibility changed')
        output.append({'index': i, **IO['png_write'](folder / 'frames' / f'{i:02}.png', image, check)})
        facts['readback'] = output[-1]
        if number in ROUND_LIGHT_CORES:
            facts['readbackAlpha'] = readback_alpha
    period = next((track['slot'][1][2] for track in effects if 0 < track['slot'][1][2] <= 1000), 80)
    board, playing, phase_ms = preview(number, decoded, period)
    proof = IO['png_write'](folder / 'native-contact.png', board, check)
    animation = BytesIO()
    playing[0].save(animation, format='PNG', save_all=len(playing) > 1, append_images=playing[1:],
                    duration=phase_ms, loop=0)
    sample = IO['write'](folder / 'native-motion.png', animation.getvalue(), check)
    detail = {'nativePath': f'object/magic/magic{number:04}.img', 'sourceArt': provenance,
              'unchangedEffectTracks': effects, 'frames': measures, 'contact': proof,
              'frameSequencePreview': sample, 'previewUniformFrameMs': phase_ms}
    return blob, meta, output, detail


def prepare(group, check, fixture):
    ids = GROUPS[group]
    target = HERE / group
    package, index, rows = FIT['package'](FIT['ORIGINAL'])
    packed = ADVENTURE['index_paths'](rows)
    with ZipFile(FIT['ARCHIVE']) as archive:
        routes = tracked_consumers(archive, ids)
    files, contract_rows, proofs = [], [], []
    for number in ids:
        native = f'object/magic/magic{number:04}.img'
        original, compressed = READER.unpack_resource(package, packed[native])
        folder = HERE / f'{number:04}'
        blob, meta, cells, proof = item_from_native(number, original, folder, routes[number], check)
        source = {'nativePath': native, 'sourceSha256': IO['digest'](original), 'sourcePacked': True, 'sourceLoose': False}
        files.append({**source, **IO['write'](folder / Path(native).name, blob, check), 'frames': cells})
        contract_rows.append({**source, 'sourcePackageEntry': packed[native],
                              'sourceCompressedSha256': compressed, 'metadata': meta})
        proofs.append(proof)
    contract = {'schemaVersion': 1, 'sourceArchiveSha256': PINNED_ARCHIVE, 'items': contract_rows,
                'sourcePackage': {'sha256': IO['digest'](package)}, 'sourceIndex': {'sha256': IO['digest'](index)}}
    pin = IO['json_write'](target / 'source-contract.json', contract, check)
    evidence = IO['json_write'](target / 'render-evidence.json', {'group': group, 'items': proofs,
                                'nativeRuntimeVerified': False, 'alphaThresholds': [8, 32]}, check)
    manifest = target / 'manifest.json'
    IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': __doc__, 'sourceContract': pin,
                     'renderEvidence': evidence, 'items': files}, check)
    if fixture:
        FIT['UTIL']['fixture'](FIT['ORIGINAL'], manifest, contract, check)
    print(f'{group}: {len(files)} original resources, {sum(len(file["frames"]) for file in files)} verified positions')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('group', choices=GROUPS)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    args = parser.parse_args()
    prepare(args.group, args.check, args.fixture)
