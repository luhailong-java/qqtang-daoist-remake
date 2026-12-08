"""Bring original inventory trails into the registered native motion windows."""

import argparse
from math import pi, sin, sqrt
from pathlib import Path
import re
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
WORLD = runpy.run_path(str(HERE.parent / 'spring-native-featured-bubbles-second-v1/prepare.py'))
BUBBLE = runpy.run_path(str(HERE.parent / 'spring-native-featured-bubbles-first-v1/prepare.py'))
HALO, SHARED, IO, CODEC, READER, SHOP = (WORLD[key] for key in ('HALO', 'SHARED', 'IO', 'CODEC', 'READER', 'SHOP'))
ICONS = ROOT / 'assets/native-client-ui/entrance-trail-extra-v1/manifest.json'
CLUSTERS = runpy.run_path(str(HERE.parent / 'spring-native-heart-pair-footprints-v1/prepare.py'))['clusters']


def art_for(icon):
    painter = icon['frames'][0]['derivedFrom']
    records = {key: painter[key] for key in ('paintedCell', 'provenance', 'generationRecord')}
    for evidence in records.values():
        WORLD['verified'](evidence)
    with Image.open(ROOT / records['paintedCell']['file']) as picture:
        art = picture.convert('RGBA')
    alpha = art.getchannel('A').point(lambda value: 0 if value < 18 else value)
    if not alpha.getbbox():
        raise ValueError('Original trail painting has no readable silhouette')
    art.putalpha(alpha)
    return art.crop(alpha.getbbox()), records


def derive(artwork, source, phase, count):
    stock = source.getchannel('A')
    peak = stock.getextrema()[1]
    cutoff = min(24, max(1, peak//4))
    mask = stock.point(lambda a: 255 if a >= cutoff else 0)
    bounds = mask.getbbox()
    if not bounds:
        raise ValueError('Unexpected zero-alpha physical frame')
    left, top, right, bottom = bounds
    width, height = right - left, bottom - top
    tilt = round(5 * sin(phase*2*pi/count))
    pict = artwork.convert('RGBa').rotate(tilt, resample=Image.Resampling.BICUBIC, expand=True).convert('RGBA')
    pict = pict.crop(pict.getchannel('A').getbbox())
    rx, ry = width / pict.width, height / pict.height
    w = max(1, round(pict.width * min(rx, ry * 1.45)))
    h = max(1, round(pict.height * min(ry, rx * 1.45)))
    sprite = pict.convert('RGBa').resize((w, h), Image.Resampling.LANCZOS).convert('RGBA')
    own = BUBBLE['move_glint'](sprite, phase % 4)
    channel = own.getchannel('A')
    own_peak = channel.getextrema()[1]
    if not own_peak:
        raise ValueError('Trail collapsed to a transparent cell')
    own.putalpha(channel.point(lambda value: min(peak, round(value * peak / own_peak))))
    image = Image.new('RGBA', source.size)
    x, y = (left + right - w) // 2, (top + bottom - h) // 2
    image.alpha_composite(own, (x, y))
    return image, {'nativeVisibleWindow': bounds, 'artworkXYWH': [x, y, w, h], 'tiltDegrees': tilt,
                   'sourcePeakAlpha': peak, 'sourceVisiblePixels': mask.histogram()[255], 'cutoff': cutoff}


def scatter(artwork, source, phase, count):
    default, facts = derive(artwork, source, phase, count)
    cutoff = facts['cutoff']
    source_count = facts['sourceVisiblePixels']
    critical = default.getchannel('A').point(lambda a: 255 if a >= cutoff else 0).histogram()[255]
    if 0.39 <= critical / source_count <= 1.78:
        return default, facts
    alpha = source.getchannel('A')
    parts = sorted(CLUSTERS(alpha.point(lambda a: 255 if a >= cutoff else 0)),
                   key=lambda part: part['pixels'], reverse=True)
    parts = [entry for entry in parts if entry['pixels'] >= max(1, .06*source_count)][:7]
    motif = artwork
    if len(parts) > 1:
        groups = CLUSTERS(artwork.getchannel('A').point(lambda a: 255 if a >= 108 else 0))
        if groups:
            largest = max(groups, key=lambda part: part['pixels'])
            if largest['pixels'] > 5:
                motif = artwork.crop(largest['box'])
    image = Image.new('RGBA', source.size)
    movements = []
    for number, part in enumerate(parts):
        left, top, right, bottom = part['box']
        width, height = right - left, bottom - top
        prepared = motif.convert('RGBa').resize((width, height), Image.Resampling.LANCZOS).convert('RGBA')
        own = BUBBLE['move_glint'](prepared, (phase+number) % 4)
        matte = own.getchannel('A')
        clip = matte.getextrema()[1]
        if not clip:
            continue
        strength = facts['sourcePeakAlpha'] if number == 0 else alpha.crop(part['box']).getextrema()[1]
        opaque = matte.point(lambda a: min(strength, round(a*strength/clip)))
        lit = opaque.point(lambda a: 255 if a >= cutoff else 0).histogram()[255]
        if lit > part['pixels'] * 1.48:
            ratio = sqrt(part['pixels'] / lit)
            own = own.convert('RGBa').resize((max(1, round(width*ratio)), max(1, round(height*ratio))),
                                             Image.Resampling.LANCZOS).convert('RGBA')
            matte = own.getchannel('A')
            clip = matte.getextrema()[1]
            if not clip:
                continue
            opaque = matte.point(lambda a: min(strength, round(a*strength/clip)))
        own.putalpha(opaque)
        x, y = (left+right-own.width)//2, (top+bottom-own.height)//2
        image.alpha_composite(own, (x,y))
        movements.append({'authoredXYWH': [x,y,own.width,own.height], 'peak': strength})
    if not movements:
        return default, facts
    return image, {key: value for key, value in facts.items() if key!='artworkXYWH'} | {'fragments': movements}


def read_stock(archive, item, registered, packed, motion):
    ident, rid = item['item_id'], item['resource_id']
    name = f'object/huanying/huanying{rid}_{motion}.img'
    if name in packed or name not in item['installed_files'] or (ident, rid) not in registered:
        raise ValueError(f'Trail world registration changed: {name}')
    source = archive.read(SHARED['PREFIX'] + name)
    metadata, _ = CODEC['inspect_native'](source, metadata_only=True)
    if metadata['directions'] != 1 or metadata['frameCount'] not in (3, 4, 6) or metadata['trailingByteLength']:
        raise ValueError(f'{name}: unsupported trail container')
    if any(not row['empty'] and row['pixelMode'] not in (3, 8) for row in metadata['frames']):
        raise ValueError(f'{name}: unsupported trail pixel mode')
    return name, metadata, source


def render_art(item_id, source, info, artwork, use_scatter):
    original = {frame['index']: CODEC['decode_native_frame'](source, frame) for frame in info['frames'] if not frame['empty']}
    seen, rendered, geometry = {}, {}, {}
    for i, picture in original.items():
        alias = seen.setdefault((picture.size, picture.tobytes()), i)
        if alias == i:
            render = scatter if use_scatter else derive
            output, placed = render(artwork, picture, i, info['frameCount'])
            rendered[i], geometry[i] = output, {'repeatOf': i, **placed}
        else:
            rendered[i], geometry[i] = rendered[alias], {**geometry[alias], 'repeatOf': alias}
    payload, verified, frames = CODEC['replace_frames'](source, rendered)
    original_pixels = [row for row in info['frames'] if not row['empty']]
    patched_pixels = [row for row in verified['frames'] if not row['empty']]
    if IO['framing'](source, original_pixels) != IO['framing'](payload, patched_pixels):
        raise ValueError(f'{item_id}: a native frame header or timing byte changed')
    exported, aliases = {}, {}
    for slot, picture in frames:
        if slot['empty']:
            continue
        i = slot['index']
        alias = aliases.setdefault((picture.size, picture.tobytes()), i)
        if alias != geometry[i]['repeatOf']:
            raise ValueError(f'Phase {i} lost a distinct or shared drawing')
        record = geometry[i]
        measured = picture.getchannel('A')
        mask = measured.point(lambda value: 255 if value >= record['cutoff'] else 0)
        amount = mask.histogram()[255] / record['sourceVisiblePixels']
        if (not mask.getbbox() or abs(measured.getextrema()[1] - record['sourcePeakAlpha']) > 1 or not 0.31 <= amount <= 1.90):
            raise ValueError(f'Phase {i} needs a separate part or silhouette: original footprint ratio {amount:.2f}')
        record['actualVisibleAreaRatio'] = round(amount, 4)
        exported[i] = picture
    return payload, exported, geometry


def contact(ready):
    board = Image.new('RGB', (700, len(ready)*101), '#293c32')
    draw = ImageDraw.Draw(board)
    for row, (item, info, pictures) in enumerate(ready):
        y = row * 101
        draw.text((4, y+8), str(item), fill='#ffe5bc')
        for name, picture in pictures.items():
            index = info['frames'][name]
            raw_x, raw_y = index['frameOffset']
            p = Image.new('RGBA', (100, 100), '#45634c')
            p.alpha_composite(picture, (raw_x + (100-info['declaredCanvas'][0])//2,
                                         raw_y + (100-info['declaredCanvas'][1])//2))
            board.paste(p.crop((7, 5, 96, 95)), (54+name*105, y+3))
    return board


def build(readback, check, use_scatter, walk):
    catalog = IO['read'](SHARED['CATALOG'])
    root = HERE.parent / 'spring-native-catalog-afterimages-fragments-v1' if use_scatter else HERE
    icon_rows = {r['itemId']: r for r in IO['read'](ICONS)['items'] if r['category'] == 'huanying'}
    if walk:
        root = HERE.parent / 'spring-native-catalog-afterimages-walk-v1'
        selected = [1294, 1435, 1436]
        use_scatter = True
    elif use_scatter:
        selected = [row['id'] for row in IO['read'](HERE / 'render-evidence.json')['pending']]
    elif readback:
        states = {entry['nativePath'].casefold(): entry['installedSha256'] for entry in IO['read'](readback)['resources']}
        selected = []
        for identity, icon in icon_rows.items():
            if f'object/huanying/huanying{icon["resourceNumber"]}_stand.img' in states:
                continue
            if states.get(icon['nativePath'].casefold()) != icon['sha256']:
                raise ValueError(f'Original trail identity icon differs: {identity}')
            selected.append(identity)
    else:
        selected = IO['read'](root / 'selection.json')['itemIds']
    selected_ref = IO['json_write'](root / 'selection.json', {'itemIds': selected}, check)
    catalog_rows = {row['item_id']: row for row in catalog['items'] if row['category'] == 'huanying'}
    originals, manifest_rows, sources, evidence, pending, page, previews = {}, [], [], [], [], [], []
    with ZipFile(SHARED['ARCHIVE']) as archive:
        prefix = SHARED['PREFIX']
        member = archive.read(catalog['sourceMember'])
        if IO['digest'](member) != catalog['sourceMemberSha256']:
            raise ValueError('Original inventory recovery index differs')
        stock_index = READER.parse_index(archive.read(prefix+'data/object.idx'),
                                         archive.getinfo(prefix+'data/object.pkg').file_size)['entries']
        packed = {entry['path'].replace('\\', '/').casefold() for entry in stock_index}
        config = archive.read(prefix + 'object/itemCFG.py')
        registered = {(int(item), int(rid)) for item, rid in
                      re.findall(r'''(?m)^\s*(\d+)\s*:\s*\(\s*['"]huanying['"]\s*,\s*(\d+)\s*,''',
                                 config.decode('gb18030'))}
        shop = archive.read(SHOP['SHOP'])
        offers, _ = SHOP['shop_routes'](shop)
        for ident in selected:
            item, icon = catalog_rows[ident], icon_rows[ident]
            if ident not in offers or icon['resourceNumber'] != item['resource_id']:
                raise ValueError(f'Catalog trail {ident} no longer has the exact item offer')
            name, metadata, prior = read_stock(archive, item, registered, packed, 'walk' if walk else 'stand')
            painting, provenance = art_for(icon)
            try:
                payload, decoded, measured = render_art(ident, prior, metadata, painting, use_scatter)
            except ValueError as error:
                pending.append({'id': ident, 'reason': str(error)})
                continue
            group = root / str(ident)
            cuts = [({'index': frame['index'], 'empty': True} if frame['empty'] else
                     {'index': frame['index'], **IO['png_write'](group / f'{frame["index"]:02}.png',
                                                                 decoded[frame['index']], check)})
                    for frame in metadata['frames']]
            pin = {'nativePath': name, 'sourceSha256': IO['digest'](prior), 'sourceLoose': True, 'sourcePacked': False}
            manifest_rows.append({**pin, **IO['write'](group / Path(name).name, payload, check), 'frames': cuts})
            originals[name] = prior
            sources.append({**pin, 'metadata': metadata})
            evidence.append({'itemId': ident, 'originalArt': provenance, 'framePlacement': measured})
            page.append((ident, metadata, decoded))
            if len(page) == 12:
                previews.append(IO['png_write'](root / 'preview' / f'{len(previews)+1:02}.png', contact(page), check))
                page.clear()
        if page:
            previews.append(IO['png_write'](root / 'preview' / f'{len(previews)+1:02}.png', contact(page), check))
    contract = IO['json_write'](root / 'source-contract.json',
        {'schemaVersion': 1, 'sourceArchiveSha256': catalog['sourceArchiveSha256'], 'items': sources}, check)
    review = IO['json_write'](root / 'render-evidence.json', {'selection': selected_ref, 'items': evidence,
        'pending': pending, 'previews': previews, 'configSha256': IO['digest'](config), 'shopSha256': IO['digest'](shop)}, check)
    path = root / 'manifest.json'
    report = IO['json_write'](path, {'schemaVersion': 1, 'purpose': __doc__, 'sourceContract': contract,
                                    'renderEvidence': review, 'items': manifest_rows}, check)
    print(f'{len(manifest_rows)} original world trails, {len(pending)} need additional art')
    for part in pending:
        print(part['id'], part['reason'])
    if not manifest_rows:
        raise ValueError('No qualified original trail')
    return path, report, originals, manifest_rows


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback', type=Path)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--scatter-fragments', action='store_true')
    mode.add_argument('--walk-companions', action='store_true')
    args = parser.parse_args()
    result = build(args.from_readback, args.check, args.scatter_fragments, args.walk_companions)
    if args.fixture:
        WORLD['exercise'](*result, args.check)
