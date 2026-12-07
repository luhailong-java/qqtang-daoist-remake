"""Build the blue ninja jacket, men's swim shorts and green blossom dress as loose native clothing."""

import argparse
from configparser import RawConfigParser
import json
from pathlib import Path
import runpy
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
BUBBLES = runpy.run_path(str(HERE.parent / 'spring-native-featured-bubbles-first-v1/prepare.py'))
COATS = runpy.run_path(str(HERE.parent / 'spring-native-body-adornment-motion-v1/prepare.py'))
ROOT, IO, NATIVE, READER, SOURCE, PREFIX, SHOP, SHOP_SHA, CATALOG, INSTALLER = (
    BUBBLES[key] for key in ('ROOT', 'IO', 'NATIVE', 'READER', 'SOURCE', 'PREFIX', 'SHOP', 'SHOP_SHA',
                             'CATALOG', 'INSTALLER')
)
STATES = ('stand', 'walk')
WITH_SHORTS = 550
ITEMS = (
    ('blue-ninja', 4696, 551, 2831, 341, 24,
     'c271dad1ff66dfeec73e067d4ee4440829e781836aada785e018d797ccb5966b',
     '3505250e5615da0a3d6735ad25fa924fd423b243367be08b059ad91dd4710925'),
    ('swim-shorts', 4695, 550, 2830, 340, 24,
     '289bed33d7ba2a1910045773853b7b5e6bb4f2a1141bd9d0a3ab3f409dd990cf',
     'ce56f86d51119c97b2ef43ed5b2958db362969fa57492a3b1949336887db82bc'),
    ('green-blossom', 4667, 545, 2824, 335, 4,
     '077ae2e94c8609c5d7e7334b36a948d130edf999e1c7b40ab9535c0207b490b2',
     '667918f63b9a20139ab4d758ecc8339b9dc51a8271ee1dba2ee994df86e4042f'),
)


def package_paths(package, index):
    entries = READER.parse_index(index, len(package))['entries']
    return {row['path'].replace(chr(92), '/').casefold() for row in entries}


def source_banks():
    catalog = IO['read'](CATALOG)
    originals, route, records = {}, [], []
    with ZipFile(SOURCE) as archive:
        source_catalog = archive.read(catalog['sourceMember'])
        store = archive.read(SHOP)
        if IO['digest'](source_catalog) != catalog['sourceMemberSha256'] or IO['digest'](store) != SHOP_SHA:
            raise ValueError('Pinned catalog or shop file changed')
        index = {row['item_id']: row for row in json.loads(source_catalog)['items']}
        ini = RawConfigParser(strict=False, interpolation=None)
        ini.read_string(store.decode('gb18030').replace('\r', '\n'))
        if ini.getint('public', 'version') != catalog['commodityConfigVersion']:
            raise ValueError('Pinned shop version changed')
        packed = package_paths(archive.read(PREFIX + 'data/object.pkg'), archive.read(PREFIX + 'data/object.idx'))
        for name, item, resource, section, art, stand_count, stand_sha, walk_sha in ITEMS:
            paths = [f'object/cladorn/cladorn{resource}_{state}.img' for state in STATES]
            inventory = f'res/uiRes/icon/cladorn/cladorn{resource}.img'
            row = index[item]
            key = f'COMMODITY.{section}'
            if ((row['resource_id'], row['category']) != (resource, 'cladorn')
                    or not {inventory, *paths} <= set(row['installed_files'])
                    or ini[key].getint('commodityid') != item or ini[key].getint('commoditytype') != 1028
                    or ini[key].getint('itemcount') != 1 or ini[key].getint('item.1.id') != item):
                raise ValueError(f'Item {item} no longer resolves to the expected apparel routes')
            route.append({'itemId': item, 'resourceId': resource, 'commoditySection': key,
                          'commodityName': ini[key]['commodityname'], 'inventoryPath': inventory,
                          'nativePaths': paths, 'directionOrder': ['right', 'back', 'left', 'front']})
            banks = {}
            for state, path, digest, count in zip(STATES, paths, (stand_sha, walk_sha), (stand_count, 24), strict=True):
                raw = archive.read(PREFIX + path)
                meta, _ = NATIVE['inspect_native'](raw, metadata_only=True)
                slots = meta['frames']
                if (path in packed or IO['digest'](raw) != digest or meta['declaredCanvas'] != [100, 100]
                        or not meta['strictDeclaredStructureAccepted'] or meta['directions'] != 4
                        or meta['trailingByteLength'] or len(slots) != count
                        or any(row['empty'] or row['pixelMode'] != 8 for row in slots)):
                    raise ValueError(f'Original cloth mode or registration changed at {path}')
                images = [NATIVE['decode_native_frame'](raw, slot) for slot in slots]
                banks[state] = {'raw': raw, 'metadata': meta, 'images': images, 'path': path}
                originals[path] = raw
            records.append((name, item, resource, art, banks))
    return originals, records, {'schemaVersion': 1, 'sourceCatalog': IO['record'](CATALOG),
                                'commodityArchiveMember': SHOP, 'commoditySha256': SHOP_SHA, 'items': route}


def pose_atlas(folder, art):
    source = folder / 'master-v1.png'
    receipt_path = folder / (source.name + '.generation.json')
    receipt = IO['read'](receipt_path)
    if IO['record'](source)['sha256'] != receipt['sha256']:
        raise ValueError(f'{folder.name} original artwork changed')
    expected = [f'assets/native-client-ui/cladorn-extra-v1/painted-cells/class-{art}.png',
                'assets/native-client-world/spring-native-body-adornment-motion-v1/coat-master.png']
    if [ref['file'] for ref in receipt['references']] != expected:
        raise ValueError(f'{folder.name} body and own item references differ')
    for ref in [receipt['prompt'], receipt['submission'], receipt['returnedMetadata'], *receipt['references']]:
        if IO['record'](ROOT / ref['file'])['sha256'] != ref['sha256']:
            raise ValueError(f'Artwork input changed: {ref["file"]}')
    poses = []
    with Image.open(source) as atlas:
        if atlas.mode != 'RGBA' or atlas.getchannel('A').getextrema()[0] != 0:
            raise ValueError(f'{folder.name} atlas has no true alpha')
        xs = [atlas.width * i // 3 for i in range(4)]
        ys = [atlas.height * i // 3 for i in range(4)]
        grid = folder / 'grid-registration.json'
        if grid.is_file():
            cuts = IO['read'](grid)
            if cuts['sourceSha256'] != receipt['sha256']:
                raise ValueError('Atlas separators were measured on a different image')
            xs, ys = cuts['xCuts'], cuts['yCuts']
        for cuts, size in ((xs, atlas.width), (ys, atlas.height)):
            if (len(cuts) != 4 or cuts[0] != 0 or cuts[-1] != size
                    or any(b <= a for a, b in zip(cuts, cuts[1:]))):
                raise ValueError(f'{folder.name} has invalid atlas separators')
        for y, (top, bottom) in enumerate(zip(ys, ys[1:])):
            for x, (left, right) in enumerate(zip(xs, xs[1:])):
                cell = atlas.crop((left, top, right, bottom))
                alpha = cell.getchannel('A')
                bounds = alpha.point(lambda a: 255 if a >= 72 else 0).getbbox()
                if not bounds or min(bounds[0], bounds[1], cell.width - bounds[2], cell.height - bounds[3]) < 3:
                    raise ValueError(f'{folder.name} artwork reaches another cell at {(x, y)}')
                body = cell.crop(bounds)
                body.putalpha(alpha.crop(bounds).point(lambda a: a if a >= 22 else 0))
                poses.append(body)
    return poses, IO['record'](receipt_path)


def exact_key(image):
    return image.size, IO['digest'](image.tobytes())


def registration(banks):
    groups, mirrors, seen = {}, {}, {}
    for state, bank in banks.items():
        group = []
        images = bank['images']
        stride = len(images) // 4
        for i, image in enumerate(images):
            slot = seen.setdefault(exact_key(image), (state, i))
            group.append(slot)
            if 2 * stride <= i < 3 * stride:
                right = i - 2 * stride
                if exact_key(images[right].transpose(Image.Transpose.FLIP_LEFT_RIGHT)) != exact_key(image):
                    raise ValueError(f'{bank["path"]} side pair at {i} ceased to be exact')
                original = group[right]
                if mirrors.setdefault(slot, original) != original:
                    raise ValueError('Inconsistent source mirror group')
        groups[state] = group
    return groups, mirrors


def shorts_area(stock):
    pigment = Image.new('L', stock.size)
    pigment.putdata([255 if a >= 100 and r >= 135 and g < 54 and b < 55 else 0
                      for r, g, b, a in stock.get_flattened_data()])
    red = pigment.getbbox()
    if not red or not 7 <= red[1] <= 9 or not 9 <= red[3] - red[1] <= 11:
        raise ValueError('Original swimsuit red cloth marker no longer matches its waist registration')
    return red[0], red[1] - 1, red[2], red[3]


def place(art, stock, target):
    left, top, right, bottom = target
    artwork = art.convert('RGBa').resize((right - left, bottom - top), Image.Resampling.LANCZOS).convert('RGBA')
    frame = Image.new('RGBA', stock.size)
    frame.alpha_composite(artwork, (left, top))
    return frame


def pose_selection(state, position, count):
    direction, step = divmod(position, count // 4)
    page = (0, 1, 0, 2)[direction] * 3
    if state == 'stand':
        return page, (0, 0, .035, .075, -.035, 0)[step]
    return page + step % 3, (.027, .020, .018, .027, -.070, -.070)[step]


def contact(decoded, metadata):
    rows = 4
    stride = len(decoded) // rows
    canvas = Image.new('RGBA', (stride * 128, rows * 108), '#30453e')
    pen = ImageDraw.Draw(canvas)
    for slot, image in decoded:
        i = slot['index']
        y, x = divmod(i, stride)
        px, py = metadata['frames'][i]['frameOffset']
        x0, y0 = x * 128, y * 108
        pen.text((x0 + 4, y0 + 4), f'{("right", "back", "left", "front")[y]} {i:02}', fill='#ffefd1')
        canvas.alpha_composite(image, (x0 + 9 + px, y0 + py))
    return canvas


def compile_item(record, check):
    name, item, ident, art_class, banks = record
    folder = HERE / name
    art, art_receipt = pose_atlas(folder, art_class)
    groups, mirrors = registration(banks)
    rendered, fits, post, items, contracts = {}, {}, {}, [], []
    for state, bank in banks.items():
        stock = bank['images']
        for i, key in enumerate(groups[state]):
            if key in rendered:
                continue
            if key in mirrors:
                parent = mirrors[key]
                rendered[key] = rendered[parent].transpose(Image.Transpose.FLIP_LEFT_RIGHT)
                fits[key] = {'mirroredFrom': parent, 'targetBounds': IO['measure'](rendered[key])['8']['bounds']}
                continue
            cell, lean = pose_selection(state, i, len(stock))
            garment = COATS['articulate'](art[cell], lean)
            target = shorts_area(stock[i]) if ident == WITH_SHORTS else tuple(IO['measure'](stock[i])['8']['bounds'])
            rendered[key] = place(garment, stock[i], target)
            fits[key] = {'artCell': cell, 'lean': lean, 'targetBounds': target}
        payload, metadata, decoded = NATIVE['replace_frames'](bank['raw'], {i: rendered[key] for i, key in enumerate(groups[state])})
        if IO['framing'](bank['raw'], bank['metadata']['frames']) != IO['framing'](payload, metadata['frames']):
            raise ValueError(f'{bank["path"]} native framing, offsets or pixel modes changed')
        pictures, stats = [], []
        for slot, image in decoded:
            i = slot['index']
            key = groups[state][i]
            if post.setdefault(exact_key(image), (state, i)) != key:
                raise ValueError(f'{bank["path"]} distinct native raster positions merged or moved at {i}')
            matte = IO['measure'](image)
            bounds = matte['8']['bounds']
            target = fits[key]['targetBounds']
            if not bounds or max(abs(x - y) for x, y in zip(bounds, target, strict=True)) > 2:
                raise ValueError(f'{bank["path"]} frame {i} misses original attachment bounds')
            if ident != WITH_SHORTS:
                old = IO['measure'](stock[i])
                if any(abs(matte[a]['visiblePixels'] / old[a]['visiblePixels'] - 1) > .32 for a in ('8', '32')):
                    raise ValueError(f'{bank["path"]} alpha occupancy is too different at {i}')
            elif bounds[1] < 6 or bounds[3] > target[3] or bounds[3] - bounds[1] > 12:
                raise ValueError(f'{bank["path"]} shorts extend into skin at {i}')
            pictures.append({**IO['png_write'](folder / state / f'frame-{i:02}.png', image, check),
                             'index': i, 'nativeOffsetXY': slot['frameOffset'], 'nativeSize': image.size,
                             'originalRasterAlias': key, 'alpha': matte, **fits[key]})
            stats.append(image)
        stride = len(stats) // 4
        if any(exact_key(stats[i].transpose(Image.Transpose.FLIP_LEFT_RIGHT)) != exact_key(stats[i + 2 * stride])
               for i in range(stride)):
            raise ValueError(f'{bank["path"]} lost exact left/right mirroring')
        common = {'nativePath': bank['path'], 'sourcePacked': False, 'sourceLoose': True,
                  'sourceSha256': IO['digest'](bank['raw'])}
        items.append({**common, **IO['write'](folder / Path(bank['path']).name, payload, check),
                      'itemId': item, 'frames': pictures, 'sourceArtwork': art_receipt,
                      'preview': IO['png_write'](folder / state / 'preview.png', contact(decoded, metadata), check)})
        contracts.append({**common, 'metadata': bank['metadata'],
                          'originalRasterAliases': groups[state],
                          'originalExactMirrorAliases': [{'slot': k, 'mirroredFrom': v} for k, v in mirrors.items()
                                                         if k[0] == state]})
    return items, contracts


def build(check):
    originals, garments, routes = source_banks()
    contents, contracts = [], []
    for garment in garments:
        items, proof = compile_item(garment, check)
        contents.extend(items)
        contracts.extend(proof)
    manifest = HERE / 'overlay/manifest.json'
    contract = {'schemaVersion': 1, 'sourceArchiveSha256': READER.ARCHIVE_SHA256, 'items': contracts}
    record = IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': __doc__,
        'sourceContract': IO['json_write'](manifest.parent / 'source-contract.json', contract, check),
        'catalogRoute': IO['json_write'](HERE / 'routing-evidence.json', routes, check),
        'items': contents, 'nativeRuntimeVerified': False, 'userVisualAccepted': False}, check)
    return manifest, record, originals


def fixture(manifest, record, originals, base, readback, check):
    receipt = IO['read'](readback)
    data = base / 'data'
    pkg, idx = ((data / 'object.pkg').read_bytes(), (data / 'object.idx').read_bytes())
    hashes = IO['digest'](pkg), IO['digest'](idx)
    if hashes != (receipt['installedPackageSha256'], receipt['installedIndexSha256']):
        raise ValueError('Isolated baseline does not match its verified double-hash readback')
    packed = package_paths(pkg, idx)
    if (set(originals) & packed or IO['digest']((base / 'config/Commodity.ini').read_bytes()) != SHOP_SHA
            or any((base / path).read_bytes() != source for path, source in originals.items())):
        raise ValueError('Isolated package shadows the target or already modifies a planned loose garment')
    with TemporaryDirectory(prefix='linghu-festival-garment-') as location:
        client = Path(location)
        program = client / 'Client.exe'
        sentinel = b'Isolated world garment fixture. Never executed.'
        program.write_bytes(sentinel)
        (client / 'data').mkdir()
        for name in ('object.pkg', 'object.idx'):
            shutil.copyfile(data / name, client / 'data' / name)
        for path, source in originals.items():
            target = client / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(source)

        def install(*flags):
            run = subprocess.run([sys.executable, '-B', str(INSTALLER), '--client-root', str(client),
                                  '--manifest', str(manifest), *flags], cwd=ROOT, check=True,
                                 capture_output=True, encoding='utf-8')
            return json.loads(run.stdout.splitlines()[-1])

        preflight = install()
        applied = install('--apply')
        expected = {row['nativePath']: row['sha256'] for row in IO['read'](manifest)['items']}
        installed = {path: IO['digest']((client / path).read_bytes()) for path in originals}
        repeated = install('--apply')
        restore = install('--restore')
        if (preflight['patchedLooseResources'] != len(originals) or preflight['patchedPackedResources'] != 0
                or not applied['applied'] or expected != installed or not repeated.get('alreadyInstalled')
                or restore['restoredFiles'] != len(originals) or program.read_bytes() != sentinel
                or any((client / path).read_bytes() != source for path, source in originals.items())
                or tuple(IO['digest']((client / 'data' / name).read_bytes()) for name in ('object.pkg', 'object.idx')) != hashes):
            raise ValueError('Isolated loose garment installation and restoration failed')
    IO['json_write'](manifest.parent / 'fixture-receipt.json', {'schemaVersion': 1, 'manifest': record,
        'baselinePackageSha256': hashes[0], 'baselineIndexSha256': hashes[1], 'installedSha256ByPath': installed,
        'preflightApplyIdempotencyAndRestorationVerified': True, 'packedBanksRemainedExact': True,
        'nativeRuntimeVerified': False, 'userVisualAccepted': False}, check)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--base-client', type=Path)
    parser.add_argument('--base-receipt', type=Path)
    args = parser.parse_args()
    if bool(args.base_client) != bool(args.base_receipt):
        parser.error('An isolated baseline requires its verified combined readback')
    manifest, record, originals = build(args.check)
    if args.base_client:
        fixture(manifest, record, originals, args.base_client, args.base_receipt, args.check)
    print('Verified three garments in six loose DIMG slots with 124 four-direction BGRA8 positions.')


if __name__ == '__main__':
    main()
