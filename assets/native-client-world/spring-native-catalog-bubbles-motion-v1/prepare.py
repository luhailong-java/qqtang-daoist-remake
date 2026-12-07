"""Animate the remaining registered four-frame bubble skins from their own shop paintings."""

import argparse
import json
from pathlib import Path
import re
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
WORLD = runpy.run_path(str(HERE.parent / 'spring-native-featured-bubbles-second-v1/prepare.py'))
FIRST = runpy.run_path(str(HERE.parent / 'spring-native-featured-bubbles-first-v1/prepare.py'))
SHARED, IO, CODEC, READER, SHOP = (WORLD[key] for key in ('SHARED', 'IO', 'CODEC', 'READER', 'SHOP'))
INVENTORY = ROOT / 'assets/native-client-ui'
ICONS = [INVENTORY / scope / 'manifest.json' for scope in ('bomb-extra-v1', 'inventory-v1')]
EXTENDED = {337, 345, 351, 361}


def input_icons():
    return {row['nativePath'].casefold(): row for manifest in ICONS for row in IO['read'](manifest)['items']
            if row['nativePath'].casefold().startswith('res/uires/icon/bomb/')}


def selection(readbacks, registry):
    authored = {row['nativePath'].casefold(): row for proof in readbacks for row in IO['read'](proof)['resources']}
    icons = input_icons()
    candidates = []
    for row in registry:
        if row['category'] != 'bomb' or row['resource_id'] in EXTENDED:
            continue
        resource = row['resource_id']
        world = f'object/bomb/bomb{resource}_stand.img'
        icon = f'res/uiRes/icon/bomb/bomb{resource}.img'
        if world in authored:
            continue
        want = icons.get(icon.casefold())
        if not want or authored.get(icon.casefold(), {}).get('installedSha256') != want['sha256']:
            raise ValueError(f'{world}: no exact associated original inventory rendering')
        candidates.append({'itemId': row['item_id'], 'resourceId': resource,
                           'nativePath': world, 'icon': icon, 'iconInstalledSha256': want['sha256']})
    return candidates


def art_file(entry, available_icons):
    icon = available_icons[entry['icon'].casefold()]
    if icon['sha256'] != entry['iconInstalledSha256']:
        raise ValueError('Inventory rendering differs from the verified production icon')
    frame = icon['frames'][0]
    origin = frame.get('derivedFrom')
    if origin:
        record = {key: origin[key] for key in ('file', 'sha256')}
        proof = {key: origin[key] for key in ('provenance', 'master', 'generationRecord')}
        for reference in proof.values():
            WORLD['verified'](reference)
    else:
        item = entry['itemId']
        roots = ROOT / 'assets/items/bubble-skins'
        matches = list((roots / 'icons').glob(f'{item}-*.png')) + list((roots / 'fruit-dessert/icons').glob(f'{item}-*.png'))
        path, = matches
        record = IO['record'](path)
        proof = {'provenance': IO['record'](path.with_suffix('.png.provenance.json')),
                 'inventoryDecoded': {key: frame[key] for key in ('file', 'sha256')}}
        WORLD['verified'](proof['inventoryDecoded'])
    with Image.open(WORLD['verified'](record)) as image:
        picture = image.convert('RGBA')
    alpha = picture.getchannel('A').point(lambda a: max(0, min(255, round((a-12)*255/243))))
    bounds = alpha.getbbox()
    if not bounds or alpha.getextrema()[1] < 192:
        raise ValueError('Original art does not contain a visible transparent figure')
    picture.putalpha(alpha)
    return picture.crop(bounds), {**record, **proof, 'cropLTRB': bounds}


def alpha_window(picture, threshold):
    channel = picture.getchannel('A').point(lambda value: 255 if value >= threshold else 0)
    return channel.getbbox(), channel.histogram()[255]


def build_phase(art, source, phase):
    bounds, count = alpha_window(source, 160)
    full, _ = alpha_window(source, 8)
    if not bounds or count < 45 or not full:
        raise ValueError('The original phase has no separable body window')
    left, top, right, bottom = bounds
    width, height = right - left, bottom - top
    sx, sy = width / art.width, height / art.height
    # Preserve recognizable motifs in unusually narrow or short frames.
    fit_w = max(1, round(art.width * min(sx, sy * 1.4)))
    fit_h = max(1, round(art.height * min(sy, sx * 1.4)))
    foreground = art.convert('RGBa').resize((fit_w, fit_h), Image.Resampling.LANCZOS).convert('RGBA')
    shifted = FIRST['move_glint'](foreground, phase)
    rgba = FIRST['shadow'](source.size, min(source.width, max(10, round(width * .93))),
                           min(source.height, max(3, full[3] - bottom + 3)))
    at = (left + (width - fit_w) // 2, bottom - fit_h)
    rgba.alpha_composite(shifted, at)
    return rgba, {'stockBodyAlpha160': bounds, 'authoredBodyXYWH': [*at, fit_w, fit_h]}


def scale_contact(page):
    width, height = 500, 110 * len(page)
    board = Image.new('RGB', (width, height), '#25372c')
    labels = ImageDraw.Draw(board)
    for i, (entry, frames) in enumerate(page):
        y = i * 110
        label = f'{entry["itemId"]} / bomb{entry["resourceId"]}'
        labels.text((8, y + 11), label, fill='#fff1ce')
        for index, (frame, image) in enumerate(frames):
            panel = Image.new('RGBA', (88, 82), '#3c5745')
            x, dy = frame['frameOffset']
            panel.alpha_composite(image, (x + 10, dy + 5))
            board.paste(panel, (120 + index * 94, y + 6))
    return board


def render_item(archive, entry, checked_icons, check):
    native = entry['nativePath']
    stock = archive.read(SHARED['PREFIX'] + native)
    meta, _ = CODEC['inspect_native'](stock, metadata_only=True)
    if (meta['directions'], meta['frameCount'], meta['trailingByteLength']) != (1, 4, 0):
        raise ValueError('Unsupported native four-phase container')
    if any(frame['empty'] or frame['pixelMode'] not in (3, 8) for frame in meta['frames']):
        raise ValueError('Unexpected empty phase or pixel codec')
    originals = [CODEC['decode_native_frame'](stock, frame) for frame in meta['frames']]
    order = FIRST['aliases'](originals)
    artwork, art_record = art_file(entry, checked_icons)
    bodies, places = {}, {}
    for index, first in enumerate(order):
        if first == index:
            bodies[index], places[index] = build_phase(artwork, originals[index], index)
        else:
            bodies[index], places[index] = bodies[first], places[first]
    binary, adapted, frames = CODEC['replace_frames'](stock, bodies)
    if IO['framing'](stock, meta['frames']) != IO['framing'](binary, adapted['frames']):
        raise ValueError('A nonpixel byte changed')
    if FIRST['aliases']([image for _, image in frames]) != order:
        raise ValueError('An exact native repeat changed')
    measurements = []
    for i, (_, picture) in enumerate(frames):
        bounds, count = alpha_window(picture, 160)
        source_count = alpha_window(originals[i], 160)[1]
        if not bounds or count < 40 or count < source_count * .25 or count > source_count * 1.75:
            raise ValueError(f'Phase {i} is insufficiently visible at native size ({count}/{source_count})')
        measurements.append({**places[i], 'repeatOf': order[i], 'renderedAlpha160': bounds,
                             'renderedBodyPixels': count, 'stockBodyPixels': source_count})
    out = HERE / 'frames' / str(entry['resourceId'])
    frame_records = [{'index': i, **IO['png_write'](out / f'{i:02}.png', image, check)}
                     for i, (_, image) in enumerate(frames)]
    pin = {'nativePath': native, 'sourceSha256': IO['digest'](stock), 'sourcePacked': False, 'sourceLoose': True}
    return ({**pin, **IO['write'](out / Path(native).name, binary, check), 'frames': frame_records},
            {**pin, 'metadata': meta}, stock, {'itemId': entry['itemId'], 'originalArt': art_record,
                                              'phases': measurements}, frames)


def build(from_readback, check):
    inventory = IO['read'](SHARED['CATALOG'])
    chosen = HERE / 'selection.json'
    icons = input_icons()
    chosen_rows = selection(from_readback, inventory['items']) if from_readback else IO['read'](chosen)['items']
    chosen_ref = IO['json_write'](chosen, {'items': chosen_rows}, check)
    if len({entry['nativePath'] for entry in chosen_rows}) != len(chosen_rows):
        raise ValueError('Selected duplicate world graphics')
    items, source, originals, report, page, contacts, pending = [], [], {}, [], [], [], []
    catalog = {row['item_id']: row for row in inventory['items']}
    with ZipFile(SHARED['ARCHIVE']) as archive:
        prefix = SHARED['PREFIX']
        index = archive.read(prefix + 'data/object.idx')
        data = READER.parse_index(index, archive.getinfo(prefix + 'data/object.pkg').file_size)
        packed = {entry['path'].replace('\\', '/').casefold() for entry in data['entries']}
        catalog_bytes = archive.read(inventory['sourceMember'])
        if IO['digest'](catalog_bytes) != inventory['sourceMemberSha256']:
            raise ValueError('Fixed inventory catalog bytes changed')
        storefront = archive.read(SHOP['SHOP'])
        offers, _ = SHOP['shop_routes'](storefront)
        for entry in chosen_rows:
            native, item_id = entry['nativePath'], entry['itemId']
            row = catalog[item_id]
            if (item_id not in offers or native in packed or native not in row['installed_files']
                or not re.fullmatch(r'object/bomb/bomb\d+_stand\.img', native)
                or (row['category'], row['resource_id']) != ('bomb', entry['resourceId'])):
                raise ValueError(f'{native}: missing fixed shop registration')
            try:
                resource, contract, stock, evolution, frames = render_item(archive, entry, icons, check)
            except ValueError as error:
                pending.append({'itemId': item_id, 'nativePath': native, 'reason': str(error)})
                continue
            items.append(resource)
            source.append(contract)
            originals[native] = stock
            report.append(evolution)
            page.append((entry, frames))
            if len(page) == 12:
                contacts.append(IO['png_write'](HERE / 'preview' / f'{len(contacts)+1:02}.png', scale_contact(page), check))
                page.clear()
        if page:
            contacts.append(IO['png_write'](HERE / 'preview' / f'{len(contacts)+1:02}.png', scale_contact(page), check))
    evidence = IO['json_write'](HERE / 'render-evidence.json',
        {'selection': chosen_ref, 'sourceCommodity': {'member': SHOP['SHOP'], 'sha256': IO['digest'](storefront)},
         'items': report, 'previews': contacts, 'pending': pending}, check)
    source_ref = IO['json_write'](HERE / 'source-contract.json', {'schemaVersion': 1,
        'sourceArchiveSha256': inventory['sourceArchiveSha256'], 'items': source}, check)
    manifest = HERE / 'manifest.json'
    entry = IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': __doc__,
        'sourceContract': source_ref, 'renderEvidence': evidence, 'items': items}, check)
    print(f'{len(items)} verified skins, {len(pending)} still need individually painted animation')
    for missing in pending:
        print(missing['itemId'], missing['nativePath'], missing['reason'])
    return manifest, entry, originals, items


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback', type=Path, action='append')
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    args = parser.parse_args()
    report = build(args.from_readback, args.check)
    if args.fixture:
        WORLD['exercise'](*report, args.check)
