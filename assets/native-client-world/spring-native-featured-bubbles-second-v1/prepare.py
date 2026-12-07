"""Build the last six featured sugar bubble animations in the fixed native shop."""

import argparse
import json
from pathlib import Path
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
HALO = runpy.run_path(str(HERE.parent / 'spring-native-clear-sky-halo-v1/prepare.py'))
SHARED, IO, CODEC, READER = (HALO[key] for key in ('SHARED', 'IO', 'CODEC', 'READER'))
SHOP = runpy.run_path(str(ROOT / 'scripts/audit-native-wardrobe-routes.py'))
ITEMS = {414: 20, 1005: 21, 1026: 22, 1027: 23, 1073: 24, 1080: 25}


def verified(record):
    path = ROOT / record['file']
    if IO['record'](path) != record:
        raise ValueError(f'Art input changed: {path}')
    return path


def atlas_cels(folder):
    receipt = folder / 'master.png.generation.json'
    generation = IO['read'](receipt)
    if generation['provider'] != 'built-in image_gen' or len(generation['references']) != 2:
        raise ValueError(f'{folder.name}: record the actual identity and style inputs')
    for record in [generation['prompt'], *generation['references']]:
        verified(record)
    image_path = verified({key: generation[key] for key in ('file', 'sha256')})
    cels = []
    with Image.open(image_path) as atlas:
        if atlas.mode != 'RGBA' or atlas.getchannel('A').getextrema()[0] != 0:
            raise ValueError(f'{folder.name}: genuine transparency required')
        for row in range(2):
            for col in range(2):
                picture = atlas.crop((col * atlas.width // 2, row * atlas.height // 2,
                                      (col + 1) * atlas.width // 2, (row + 1) * atlas.height // 2))
                bounds = picture.getchannel('A').point(lambda a: 255 if a >= 8 else 0).getbbox()
                if not bounds or min(*bounds[:2], picture.width-bounds[2], picture.height-bounds[3]) < 3:
                    raise ValueError(f'{folder.name}: atlas cell {row},{col} has missing or clipped art: {bounds}')
                cels.append(picture.crop(bounds))
    return cels, IO['record'](receipt)


def fit(picture, original):
    x, y, right, bottom = original.getchannel('A').point(lambda a: 255 if a >= 8 else 0).getbbox()
    width, height = right - x, bottom - y
    scale_x, scale_y = width / picture.width, height / picture.height
    # These cel windows describe the original squash/stretch, with a limit on distortion.
    scaled_width = max(1, round(picture.width * min(scale_x, scale_y * 1.25)))
    scaled_height = max(1, round(picture.height * min(scale_y, scale_x * 1.25)))
    scaled = picture.convert('RGBa').resize((scaled_width, scaled_height), Image.Resampling.LANCZOS).convert('RGBA')
    out = Image.new('RGBA', original.size)
    placement = (x + (width - scaled_width) // 2, bottom - scaled_height)
    out.alpha_composite(scaled, placement)
    return out, [*placement, scaled_width, scaled_height]


def render_contact(output):
    board = Image.new('RGB', (4 * 132, len(output) * 203), '#263629')
    draw = ImageDraw.Draw(board)
    for row, (item_id, metadata, frames) in enumerate(output):
        y = row * 203
        draw.text((6, y + 4), f'Item {item_id} / bomb{ITEMS[item_id]}', fill='#fff0cd')
        for index, (frame, image) in enumerate(zip(metadata['frames'], frames, strict=True)):
            x = index * 132
            panel = Image.new('RGBA', (46, 57), '#45654e')
            panel.alpha_composite(image, tuple(frame['frameOffset']))
            board.paste(panel, (x + 4, y + 25))
            board.paste(panel.resize((92, 114), Image.Resampling.NEAREST), (x + 18, y + 84))
    return board


def build(check, selected):
    items, sources, originals, output, art = [], [], {}, [], []
    inventory = IO['read'](SHARED['CATALOG'])
    by_id = {row['item_id']: row for row in inventory['items']}
    review = HERE if tuple(selected) == tuple(ITEMS) else HERE / ('item-' + '-'.join(map(str, selected)))
    with ZipFile(SHARED['ARCHIVE']) as archive:
        p = SHARED['PREFIX']
        index = archive.read(p + 'data/object.idx')
        entries = READER.parse_index(index, archive.getinfo(p + 'data/object.pkg').file_size)['entries']
        packed = {e['path'].replace('\\', '/').casefold() for e in entries}
        fixed_catalog = archive.read(inventory['sourceMember'])
        if IO['digest'](fixed_catalog) != inventory['sourceMemberSha256']:
            raise ValueError('Fixed catalog has changed')
        commodity = archive.read(SHOP['SHOP'])
        offers, featured = SHOP['shop_routes'](commodity)
        if tuple(featured['comment.2'][6:]) != tuple(ITEMS) or not ITEMS.keys() <= offers.keys():
            raise ValueError('The six featured native shop routes changed')
        for item_id in selected:
            resource_id = ITEMS[item_id]
            folder = HERE / str(item_id)
            native = f'object/bomb/bomb{resource_id}_stand.img'
            if (native in packed or by_id[item_id]['resource_id'] != resource_id
                or native not in by_id[item_id]['installed_files'] or by_id[item_id]['category'] != 'bomb'):
                raise ValueError(f'{item_id}: fixed world registration changed')
            original = archive.read(p + native)
            metadata, _ = CODEC['inspect_native'](original, metadata_only=True)
            if (metadata['version'], metadata['declaredCanvas'], metadata['directions'], metadata['frameCount'],
                metadata['trailingByteLength']) != (65536, [46, 57], 1, 4, 0):
                raise ValueError(f'{native}: unexpected native timing or frame bank')
            cels, receipt = atlas_cels(folder)
            painted, registration, first_for_hash = {}, {}, {}
            for frame in metadata['frames']:
                if frame['empty'] or frame['pixelMode'] != 3:
                    raise ValueError(f'{native}: unexpected blank or codec')
                i = frame['index']
                first = first_for_hash.setdefault(frame['encodedPixelSha256'], i)
                if first == i:
                    cel = len(first_for_hash) - 1
                    decoded_source = CODEC['decode_native_frame'](original, frame)
                    painted[i], placement = fit(cels[cel], decoded_source)
                else:
                    cel = registration[first]['atlasCel']
                    placement = registration[first]['xywh']
                    painted[i] = painted[first]
                registration[i] = {'repeatOf': first, 'atlasCel': cel, 'xywh': placement,
                                   'nativeOffset': frame['frameOffset']}
            native_image, adapted, decoded = CODEC['replace_frames'](original, painted)
            if IO['framing'](original, metadata['frames']) != IO['framing'](native_image, adapted['frames']):
                raise ValueError(f'{native}: a nonpixel byte changed')
            pictures = [image for _, image in decoded]
            first_for_rgba = {}
            for index, image in enumerate(pictures):
                if (first_for_rgba.setdefault(image.tobytes(), index) != registration[index]['repeatOf']
                    or image.getchannel('A').getextrema()[1] < 192):
                    raise ValueError(f'{native}: decoded native alpha or repeated cel differs')
            frames = [{'index': i, **IO['png_write'](folder / 'frames' / f'{i:02}.png', img, check)}
                      for i, img in enumerate(pictures)]
            contract = {'nativePath': native, 'sourceSha256': IO['digest'](original),
                        'sourcePacked': False, 'sourceLoose': True}
            items.append({**contract, **IO['write'](folder / Path(native).name, native_image, check), 'frames': frames})
            originals[native] = original
            sources.append({**contract, 'metadata': metadata})
            output.append((item_id, metadata, pictures))
            art.append({'itemId': item_id, 'generation': receipt, 'registration': registration})
    contact = IO['png_write'](review / 'native-contact.png', render_contact(output), check)
    proof = IO['json_write'](review / 'render-evidence.json', {'items': art, 'contact': contact,
        'sourceCommodity': {'member': SHOP['SHOP'], 'sha256': IO['digest'](commodity), 'featuredGroup': 'comment.2',
                            'offers': {item_id: offers[item_id] for item_id in selected}}}, check)
    source_contract = IO['json_write'](review / 'source-contract.json',
        {'schemaVersion': 1, 'sourceArchiveSha256': inventory['sourceArchiveSha256'], 'items': sources}, check)
    manifest = review / 'manifest.json'
    manifest_record = IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': __doc__,
        'sourceContract': source_contract, 'renderEvidence': proof, 'items': items}, check)
    return manifest, manifest_record, originals, items


def exercise(manifest, manifest_record, originals, items, check):
    with TemporaryDirectory(prefix='linghu-featured-bubbles-') as tmp:
        client = Path(tmp)
        sentinel = b'Native bubble fixture sentinel'
        (client / 'Client.exe').write_bytes(sentinel)
        for native, raw in originals.items():
            target = client / native
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(raw)
        command = [sys.executable, '-B', 'scripts/install-native-ui.py', '--client-root', str(client),
                   '--manifest', str(manifest)]

        def install(action):
            return json.loads(subprocess.check_output([*command, action], cwd=ROOT).splitlines()[-1])

        applied = install('--apply')
        repeated = install('--apply')
        installed = {path: IO['digest']((client / path).read_bytes()) for path in originals}
        restored = install('--restore')
        if (not applied['applied'] or not repeated.get('alreadyInstalled') or restored['restoredFiles'] != len(originals)
            or installed != {item['nativePath']: item['sha256'] for item in items}
            or any((client / path).read_bytes() != raw for path, raw in originals.items())
            or (client / 'Client.exe').read_bytes() != sentinel):
            raise ValueError('Original package fixture failed exact install/repeat/restore')
    IO['json_write'](manifest.parent / 'fixture-receipt.json',
        {'manifest': manifest_record, 'installedSha256ByPath': installed,
         'applyRepeatAndRestoreVerified': True, 'nativeRuntimeVerified': False}, check)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--check', action='store_true')
    cli.add_argument('--fixture', action='store_true')
    cli.add_argument('--item', type=int, choices=ITEMS, action='append')
    args = cli.parse_args()
    selected = args.item or list(ITEMS)
    if len(selected) != len(set(selected)):
        cli.error('Select each item once')
    report = build(args.check, selected)
    if args.fixture:
        exercise(*report, args.check)
    print(f'{len(selected)} featured sugar bubbles, {4 * len(selected)} positions verified')
