"""Register original sugar-bubble key poses to fixed native standing banks."""

import argparse
from pathlib import Path
import runpy
from types import SimpleNamespace
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
WORLD = runpy.run_path(str(HERE.parent / 'spring-native-featured-bubbles-second-v1/prepare.py'))
FIRST = runpy.run_path(str(HERE.parent / 'spring-native-featured-bubbles-first-v1/prepare.py'))
SHARED, IO, CODEC, READER, SHOP = (WORLD[key] for key in ('SHARED', 'IO', 'CODEC', 'READER', 'SHOP'))
LEGACY_ENVELOPE = runpy.run_path(str(ROOT / 'scripts/native-legacy-bubble-envelope.py'))

STANDARD = {
    4572: (337, 'bd0921018557a3e33d5016f9cdcf0cb52cf69a8a01d514fdaf1709170f5095b0', (0, 1, 2, 3, 2, 1, 0, 3)),
    4655: (351, 'e5e6541504c73768a714aad9f83ab58de499191d5afb3fdc8e00fada1c8c9266',
           (0, 1, 1, 2, 2, 2, 3, 3, 3, 3, 3, 3, 3, 3, 3)),
}
LEGACY = {
    4600: (345, LEGACY_ENVELOPE['PINS']['object/bomb/bomb345_stand.img']['sha256'], (0, 1, 2, 3)),
    4719: (361, LEGACY_ENVELOPE['PINS']['object/bomb/bomb361_stand.img']['sha256'],
           (0, 1, 2, 3, 3, 3, 3, 4, 5, 5, 5, 5, 5, 4, 5, 5)),
}


def load_art(item, columns, rows):
    folder = HERE / str(item)
    generation = folder / 'master.png.generation.json'
    receipt = IO['read'](generation)
    if receipt['provider'] != 'built-in image_gen' or not receipt['transparentBackground'] or len(receipt['references']) != 2:
        raise ValueError('Actual identity and style images are required')
    for reference in receipt['references']:
        WORLD['verified'](reference)
    master = WORLD['verified']({key: receipt[key] for key in ('file', 'sha256')})
    pictures = []
    with Image.open(master) as atlas:
        if atlas.mode != 'RGBA' or atlas.getchannel('A').getextrema()[0] != 0:
            raise ValueError(f'{item}: expected a transparent RGBA atlas')
        if item == 4719 and atlas.size != (1536, 1024):
            raise ValueError('Mascot atlas size differs from its measured clear gutter')
        row_edges = (0, 444, 1024) if item == 4719 else tuple(i * atlas.height // rows for i in range(rows + 1))
        for y in range(rows):
            for x in range(columns):
                tile = atlas.crop((x * atlas.width // columns, row_edges[y],
                                  (x + 1) * atlas.width // columns, row_edges[y+1]))
                alpha = tile.getchannel('A').point(lambda a: max(0, (a - 12) * 255 // 243))
                bounds = alpha.getbbox()
                if not bounds or min(*bounds[:2], tile.width - bounds[2], tile.height - bounds[3]) < 2:
                    raise ValueError(f'{item}: incomplete atlas cell {x},{y}')
                tile.putalpha(alpha)
                pictures.append(tile.crop(bounds))
    return pictures, IO['record'](generation)


def silhouette(image, limit):
    return image.getchannel('A').point(lambda value: 255 if value >= limit else 0).getbbox()


def painted_pose(picture, original, slot):
    left, top, right, bottom = silhouette(original, 140)
    width, height = right-left, bottom-top
    scale_x, scale_y = width/picture.width, height/picture.height
    fit_w = max(1, round(picture.width * min(scale_x, scale_y * 1.32)))
    fit_h = max(1, round(picture.height * min(scale_y, scale_x * 1.32)))
    body = picture.convert('RGBa').resize((fit_w, fit_h), Image.Resampling.LANCZOS).convert('RGBA')
    body = FIRST['move_glint'](body, slot % 4)
    body_box = left + (width-fit_w)//2, bottom-fit_h
    total = silhouette(original, 8)
    shadow_depth = min(original.height, max(4, total[3]-bottom+3))
    plate = FIRST['shadow'](original.size, min(original.width, max(10, round(width*.95))), shadow_depth)
    plate.alpha_composite(body, body_box)
    return plate, [*body_box, fit_w, fit_h]


def source_frames(source, native, is_legacy, sequence):
    if is_legacy:
        metadata, frames = LEGACY_ENVELOPE['inspect_physical'](native, source, SimpleNamespace(**CODEC))
        for dst, actual, reference in LEGACY_ENVELOPE['reference_slices'](native, source, frames):
            if dst == 94964:
                # This partial BGRA run starts with eight aligned rows of another mask-state image.
                agrees = actual[:1376] == reference[:1376] and actual[-16:] == reference[-16:]
            else:
                agrees = actual == reference
            if not agrees:
                raise ValueError(f'Fixed legacy BGRA fragment analysis no longer reproduces: {native}:{dst}')
        return metadata, frames
    metadata, _ = CODEC['inspect_native'](source, metadata_only=True)
    if (metadata['version'], metadata['declaredCanvas'], metadata['directions'], metadata['frameCount'],
        metadata['trailingByteLength']) != (65537, [46, 57], 1, len(sequence), 0):
        raise ValueError(f'Unexpected frame envelope: {native}')
    return metadata, metadata['frames']


def encode_physical(source, native, frames, painted):
    result = bytearray(len(source))
    result[:40] = source[:40]
    for index, frame in enumerate(frames):
        offset, at, length = (frame[key] for key in ('offset', 'pixelDataOffset', 'pixelByteLength'))
        result[offset:at] = source[offset:at]
        plane = CODEC['encode_pixels'](painted[index], 8)
        if len(plane) != length or plane == source[at:at+length]:
            raise ValueError(f'An authored legacy BGRA plane is missing or unchanged: {native}:{index}')
        result[at:at+length] = plane
    for dst, old, replacement in LEGACY_ENVELOPE['reference_slices'](native, result, frames):
        if replacement == source[dst:dst+len(old)]:
            raise ValueError(f'An authored legacy BGRA fragment is unchanged: {native}:{dst}')
        result[dst:dst+len(old)] = replacement
    binary = bytes(result)
    adapted, read_frames = LEGACY_ENVELOPE['inspect_physical'](native, binary, SimpleNamespace(**CODEC))
    if (any(actual != payload for _, actual, payload in LEGACY_ENVELOPE['reference_slices'](native, binary, read_frames))
        or read_frames[:adapted['frameCount']] != adapted['frames']):
        raise ValueError(f'Legacy BGRA readback fails to reproduce the stored frame geometry: {native}')
    return binary, adapted, [(frame, CODEC['decode_native_frame'](binary, frame)) for frame in read_frames]


def record_resource(item_id, sequence, native, source, is_legacy, check):
    metadata, physical = source_frames(source, native, is_legacy, sequence)
    if len(physical) != len(sequence) or any(frame['empty'] or frame['pixelMode'] != 8 for frame in physical):
        raise ValueError(f'Unexpected native BGRA slot: {native}')
    pictures, generation = load_art(item_id, 3 if item_id == 4719 else 2, 2)
    stock = [CODEC['decode_native_frame'](source, frame) for frame in physical]
    repeats = FIRST['aliases'](stock)
    painted = {}
    evidence = []
    for index, alias in enumerate(repeats):
        if index == alias:
            cel = sequence[index]
            art, area = painted_pose(pictures[cel], stock[index], index)
            painted[index] = art
        else:
            cel, area = evidence[alias]['sourceCel'], evidence[alias]['bodyXYWH']
            painted[index] = painted[alias]
        evidence.append({'slot': index, 'repeatOf': alias, 'sourceCel': cel, 'bodyXYWH': area})
    if is_legacy:
        binary, adapted, frames = encode_physical(source, native, physical, painted)
    else:
        binary, adapted, frames = CODEC['replace_frames'](source, painted)
    if (len(binary) != len(source)
        or (not is_legacy and IO['framing'](binary, adapted['frames']) != IO['framing'](source, metadata['frames']))
        or FIRST['aliases']([image for _, image in frames]) != repeats):
        raise ValueError(f'Native frame identity or non-pixel bytes changed: {native}')
    folder = HERE / str(item_id)
    frame_records = [{'index': i, **IO['png_write'](folder / 'frames' / f'{i:02}.png', image, check)}
                     for i, (_, image) in enumerate(frames)]
    source_record = {'nativePath': native, 'sourceLoose': True, 'sourcePacked': False,
                     'sourceSha256': IO['digest'](source)}
    declared = metadata['frameCount']
    output = {**source_record, **IO['write'](folder / Path(native).name, binary, check),
              'frames': frame_records[:declared]}
    proof = {'itemId': item_id, 'master': generation, 'poses': evidence}
    if is_legacy:
        proof['completeAppendedFrames'] = frame_records[declared:]
        proof['fragmentSpans'] = [
            {'offset': offset, 'bytes': len(authored), 'replacementSha256': IO['digest'](authored)}
            for offset, _, authored in LEGACY_ENVELOPE['reference_slices'](native, binary, physical)
        ]
    return output, {**source_record, 'metadata': metadata}, proof, frames


def contact(item_id, frames):
    panel_w, panel_h, columns = 108, 146, 6
    board = Image.new('RGB', (panel_w * columns, panel_h * ((len(frames)-1)//columns+1)), '#293d32')
    labels = ImageDraw.Draw(board)
    for index, (frame, image) in enumerate(frames):
        x, y = index % columns * panel_w, index // columns * panel_h
        canvas = Image.new('RGBA', (46, 57), '#3b5543')
        canvas.alpha_composite(image, tuple(frame['frameOffset']))
        board.paste(canvas.resize((92, 114), Image.Resampling.NEAREST), (x+8, y+24))
        labels.text((x+8, y+7), f'{item_id}/{index:02}', fill='#fbedd0')
    return board


def build(check, is_legacy):
    catalog = IO['read'](SHARED['CATALOG'])
    items, contracts, originals, evidence = [], [], {}, []
    with ZipFile(SHARED['ARCHIVE']) as archive:
        prefix = SHARED['PREFIX']
        index = archive.read(prefix + 'data/object.idx')
        entries = READER.parse_index(index, archive.getinfo(prefix + 'data/object.pkg').file_size)['entries']
        packed = {e['path'].replace('\\', '/').casefold() for e in entries}
        registry = archive.read(catalog['sourceMember'])
        if IO['digest'](registry) != catalog['sourceMemberSha256']:
            raise ValueError('The fixed catalog changed')
        commodity = archive.read(SHOP['SHOP'])
        offers, _ = SHOP['shop_routes'](commodity)
        by_id = {row['item_id']: row for row in catalog['items']}
        bank = LEGACY if is_legacy else STANDARD
        for item_id, (resource, source_sha, sequence) in bank.items():
            native = f'object/bomb/bomb{resource}_stand.img'
            row = by_id[item_id]
            if (item_id not in offers or (row['category'], row['resource_id']) != ('bomb', resource)
                or native not in row['installed_files'] or native in packed):
                raise ValueError(f'Native registry changed: {native}')
            source = archive.read(prefix + native)
            if IO['digest'](source) != source_sha:
                raise ValueError(f'Fixed native source changed: {native}')
            item, contract, report, frames = record_resource(item_id, sequence, native, source, is_legacy, check)
            report['contact'] = IO['png_write'](HERE / str(item_id) / 'native-contact.png', contact(item_id, frames), check)
            report['offers'] = offers[item_id]
            items.append(item)
            contracts.append(contract)
            originals[native] = source
            evidence.append(report)
    overlay = HERE / ('legacy-overlay' if is_legacy else 'overlay')
    report = IO['json_write'](overlay / 'render-evidence.json',
        {'shop': {'member': SHOP['SHOP'], 'sha256': IO['digest'](commodity)}, 'items': evidence}, check)
    contract = IO['json_write'](overlay / 'source-contract.json',
        {'schemaVersion': 1, 'sourceArchiveSha256': catalog['sourceArchiveSha256'], 'items': contracts}, check)
    manifest = overlay / 'manifest.json'
    record = IO['json_write'](manifest,
        {'schemaVersion': 1, 'purpose': __doc__, 'sourceContract': contract, 'renderEvidence': report, 'items': items}, check)
    # Exercise the ordinary loose-install contract as part of deterministic verification.
    WORLD['exercise'](manifest, record, originals, items, check)
    print(f'{len(items)} extended native bubble paths and {sum(len(i["frames"]) for i in items)} slots verified')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--legacy', action='store_true')
    args = parser.parse_args()
    build(args.check, args.legacy)
