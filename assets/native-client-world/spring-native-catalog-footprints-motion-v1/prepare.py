"""Fit the original catalog footprint paintings to registered native world phases."""

import argparse
from hashlib import file_digest
from math import atan2, degrees, exp, hypot, sqrt
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
WORLD = runpy.run_path(str(HERE.parent / 'spring-native-featured-bubbles-second-v1/prepare.py'))
HEARTS = runpy.run_path(str(HERE.parent / 'spring-native-heart-pair-footprints-v1/prepare.py'))
SHARED, IO, CODEC, READER, SHOP = (WORLD[k] for k in ('SHARED', 'IO', 'CODEC', 'READER', 'SHOP'))
ART = ROOT / 'assets/items/footprints/art.json'
ICON_MANIFEST = ROOT / 'assets/native-client-ui/inventory-v1/manifest.json'
SELECTION = HERE / 'selection.json'
PAIRED = {
    1120, 1332, 1428, 2425, 2567, 2763, 2917, 3696, 3839, 3862, 3983, 4026, 4027, 4028,
    4029, 4097, 4219, 4220, 4234, 4271, 4308, 4323, 4372, 4403, 4405, 4406, 4454,
    4545, 4546, 4548, 4578, 4579, 4658, 4722, 13025,
}
ROTATING = {1120, 1660, 1901, 3004, 3005, 4138, 4219, 4220, 4306, 4307, 4323, 4405, 4406, 4453}
PHASE_SHADE = (1, 1.04, 1.075, .98, .945, .91)
FACING_SHADE = (.99, .965, 1.015, 1.025)
FACING_LIGHT = (.29, .44, .69, .54)


def record_from(row):
    return {key: row[key] for key in ('file', 'sha256')}


def capture_selection(readback, registry, icons):
    report = IO['read'](readback)
    known = {row['nativePath'].casefold(): row['installedSha256'] for row in report['resources']}
    entries = []
    for entry in registry['items']:
        if entry['category'] != 'footprint':
            continue
        res_id = entry['resource_id']
        icon = f'res/uiRes/icon/footprint/footprint{res_id}.img'
        if known.get(icon.casefold()) != icons[icon.casefold()]['sha256']:
            raise ValueError(f'The original inventory image has no exact readback: {icon}')
        paths = [p for p in entry['installed_files'] if p.startswith('object/footprint/') and p.endswith('.img')]
        missing = [p for p in paths if p.casefold() not in known]
        if missing:
            entries.append({'itemId': entry['item_id'], 'resourceId': res_id, 'inventoryIcon': icon,
                            'inventorySha256': known[icon.casefold()], 'nativePaths': missing})
    return {'schemaVersion': 1, 'baseReadback': IO['record'](readback.resolve()), 'items': entries}


def opening_art(entry):
    icon = WORLD['verified'](record_from(entry))
    provenance = IO['record'](icon.with_suffix('.png.provenance.json'))
    if record_from(IO['read'](ROOT / provenance['file'])) != record_from(entry):
        raise ValueError('The inventory original does not match its provenance')
    master = WORLD['verified'](record_from(entry['derivedFrom']))
    receipt = ROOT / entry['derivedFrom']['generationRecord']
    if not receipt.is_file():
        raise ValueError(f'No archived generation receipt for {master}')
    with Image.open(icon) as decoded:
        image = decoded.convert('RGBA')
    # Keep only the visible owned painting. Clearing its faint antialias tails is needed when quantizing to Alpha32.
    alpha = image.getchannel('A').point(lambda a: max(0, min(255, round((a - 25) * 255 / 221))))
    if not alpha.getbbox():
        raise ValueError(f'No original visible footprint: {icon}')
    image.putalpha(alpha)
    cropped = image.crop(alpha.getbbox())
    return cropped, {'original': record_from(entry), 'provenance': provenance, 'master': IO['record'](master),
                     'generation': IO['record'](receipt), 'trimLTRB': alpha.getbbox()}


def moments(alpha):
    samples = [(x + .5, y + .5, a) for y in range(alpha.height)
               for x in range(alpha.width) if (a := alpha.getpixel((x, y))) > 0]
    weight = sum(a for x, y, a in samples)
    cx = sum(x * a for x, y, a in samples) / weight
    cy = sum(y * a for x, y, a in samples) / weight
    xx = sum((x - cx) ** 2 * a for x, y, a in samples) / weight
    yy = sum((y - cy) ** 2 * a for x, y, a in samples) / weight
    xy = sum((x - cx) * (y - cy) * a for x, y, a in samples) / weight
    return (cx, cy), degrees(atan2(2 * xy, xx - yy)) / 2, hypot(xx - yy, 2 * xy) / (xx + yy)


def split_artwork(picture):
    alpha = picture.getchannel('A')
    _, axis, _ = moments(alpha)
    angle = axis if axis > -89 else 90
    rotated = picture.convert('RGBa').rotate(angle, Image.Resampling.BICUBIC, expand=True).convert('RGBA')
    mask = rotated.getchannel('A')
    rotated = rotated.crop(mask.getbbox())
    alpha_bytes = rotated.getchannel('A').tobytes()
    counts = [sum(1 for a in alpha_bytes[x::rotated.width] if a >= 44) for x in range(rotated.width)]
    middle = rotated.width // 2
    tolerance = max(2, round(rotated.width * .14))
    cuts = range(max(2, middle - tolerance), min(rotated.width - 2, middle + tolerance + 1))
    seam = min(cuts, key=lambda x: (counts[x - 1] + counts[x] + abs(x - middle) * .32, abs(x - middle)))
    # A pair is separated only where a genuine gutter divides the paintings.
    if counts[seam] + counts[seam - 1] > 12:
        return None
    points = [(0, 0, seam, rotated.height), (seam, 0, rotated.width, rotated.height)]
    result = []
    for box in points:
        cut = rotated.crop(box)
        if not cut.getchannel('A').getbbox():
            return None
        restored = cut.convert('RGBa').rotate(-angle, Image.Resampling.BICUBIC, expand=True).convert('RGBA')
        result.append(restored.crop(restored.getchannel('A').getbbox()))
    return result


def source_layout(picture):
    alpha = picture.getchannel('A')
    if not alpha.getbbox():
        raise ValueError('The native slot has no visible footprint')
    components = HEARTS['clusters'](alpha)
    _, axis, ratio = moments(alpha)
    top = max(part['pixels'] for part in components)
    stamps = [part['box'] for part in components if part['pixels'] >= max(4, top * .28)]
    return {'bounds': alpha.getbbox(), 'axis': axis, 'axisConfidence': ratio, 'stamps': stamps,
            'levels': [(a, n) for a, n in enumerate(alpha.histogram()) if a and n]}


def apply_fade(image, levels):
    authored = image.getchannel('A')
    output = [0] * 256
    if len(levels) == 1:
        return authored.point(lambda alpha: levels[0][0] if alpha >= 86 else 0)
    counts = authored.histogram()
    source_count = sum(n for _, n in levels)
    art_count = sum(counts[47:])
    native = list(levels)
    cumulative = native[0][1]
    pos, rank = 0, 0
    for a in range(47, 256):
        if not counts[a]:
            continue
        rank += counts[a]
        value = rank * source_count / art_count
        while value > cumulative and pos + 1 < len(native):
            pos += 1
            cumulative += native[pos][1]
        output[a] = native[pos][0]
    return authored.point(output)


def projection(picture, box, angle, scale):
    x, y, right, bottom = box
    width, height = right - x, bottom - y
    layer = picture.convert('RGBa')
    if angle:
        layer = layer.rotate(angle, Image.Resampling.BICUBIC, expand=True)
        layer = layer.crop(layer.getchannel('a').getbbox())
    sx, sy = width / layer.width, height / layer.height
    fit_w = max(1, round(layer.width * min(sx, sy * 1.8) * scale))
    fit_h = max(1, round(layer.height * min(sy, sx * 1.8) * scale))
    output = layer.resize((fit_w, fit_h), Image.Resampling.LANCZOS).convert('RGBA')
    return output, (x + (width - fit_w) // 2, y + (height - fit_h) // 2)


def reflected_light(image, index):
    # Move a soft glint across each own tread as the print clears the heel and settles.
    direction, phase = divmod(index, 6)
    center = FACING_LIGHT[direction] + (phase - 2.5) * .038
    shade = FACING_SHADE[direction] * PHASE_SHADE[phase]
    rgb = image.load()
    width, height = image.size
    for y in range(height):
        for x in range(width):
            r, g, b, a = rgb[x, y]
            if a:
                amount = .092 * exp(-((x / width - center) / .22) ** 2 - ((y / height - .33) / .27) ** 2)
                base = [min(255, round(v * shade)) for v in (r, g, b)]
                rgb[x, y] = (*[round(v + (255 - v) * amount) for v in base], a)


def paint(original, art, split, layout, base_layout, phase, rotate):
    direction = layout['axisConfidence'] > .30 and base_layout['axisConfidence'] > .30
    delta = ((layout['axis'] - base_layout['axis'] + 90) % 180 - 90) if rotate and direction else 0
    angle = max(-42, min(42, -delta))
    if split and len(layout['stamps']) == 2:
        windows = sorted(layout['stamps'], key=lambda b: ((b[1] + b[3]) if angle else (b[0] + b[2]), b[0]))
        groups = tuple(zip(split, windows, strict=True))
        treatment = 'separately registered original stamps'
    elif split and len(layout['stamps']) == 1 and original.width < 26:
        groups = ((split[0], layout['bounds']),)
        treatment = 'single original stamp displayed'
    else:
        groups = ((art, layout['bounds']),)
        treatment = 'registered original composition'
    limit = sum(count for _, count in layout['levels'])
    scale = 1
    for _ in range(3):
        frame = Image.new('RGBA', original.size)
        for stamp, window in groups:
            image, at = projection(stamp, window, angle, scale)
            frame.alpha_composite(image, at)
        frame.putalpha(apply_fade(frame, layout['levels']))
        count = sum(frame.getchannel('A').histogram()[1:])
        if count <= 1.8 * limit:
            break
        scale *= sqrt(1.53 * limit / count)
    reflected_light(frame, phase)
    return frame, treatment


def aliases(images):
    starts = {}
    return [starts.setdefault((image.size, image.tobytes()), n) for n, image in enumerate(images)]


def render_bank(raw, item, source_art):
    meta, _ = CODEC['inspect_native'](raw, metadata_only=True)
    if (meta['declaredCanvas'] not in ([40, 40], [100, 100]) or meta['directions'] != 4 or meta['frameCount'] != 24
        or meta['trailingByteLength'] or any(row['empty'] or row['pixelMode'] not in (3, 8) for row in meta['frames'])):
        raise ValueError('The native world frame header is outside the audited footprint family')
    old = [CODEC['decode_native_frame'](raw, row) for row in meta['frames']]
    canonical = aliases(old)
    layout = [source_layout(frame) for frame in old]
    split = split_artwork(source_art) if item in PAIRED else None
    painted, treatment, mirrors = {}, {}, {}
    for slot, first in enumerate(canonical):
        if first < slot:
            painted[slot] = painted[first]
            treatment[slot] = f'exact repeated slot {first}'
            continue
        east = slot - 12
        if 12 <= slot < 18 and old[east].size == old[slot].size and ImageOps.mirror(old[east]).tobytes() == old[slot].tobytes():
            painted[slot] = ImageOps.mirror(painted[east])
            mirrors[slot] = east
            treatment[slot] = f'exact mirrored slot {east}'
        else:
            painted[slot], treatment[slot] = paint(old[slot], source_art, split, layout[slot], layout[0],
                                                    slot, item in ROTATING)
    payload, out, exported = CODEC['replace_frames'](raw, painted)
    if IO['framing'](raw, meta['frames']) != IO['framing'](payload, out['frames']):
        raise ValueError('Native timing and framing bytes changed')
    images = [picture for _, picture in exported]
    actual_aliases = aliases(images)
    if actual_aliases != canonical:
        difference = next(i for i, (a, b) in enumerate(zip(actual_aliases, canonical, strict=True)) if a != b)
        raise ValueError(f'A native visual repeat differs at slot {difference}: '
                         f'{actual_aliases[difference]}/{canonical[difference]}')
    metrics = []
    for n, picture in enumerate(images):
        if n in mirrors and picture.tobytes() != ImageOps.mirror(images[mirrors[n]]).tobytes():
            raise ValueError(f'Native facing mirror differs at slot {n}')
        native = layout[n]
        actual = source_layout(picture)
        maximum = native['levels'][-1][0]
        amount = sum(count for _, count in actual['levels'])
        total = sum(count for _, count in native['levels'])
        if (actual['levels'][-1][0] != maximum
            or {a for a, _ in actual['levels']} - {a for a, _ in native['levels']}
            or not .28 * total <= amount <= 2.0 * total):
            raise ValueError(f'Native opacity envelope differs at slot {n}: coverage {amount}/{total}, peak '
                             f'{actual["levels"][-1][0]}/{maximum}')
        metrics.append({'index': n, 'repeatOf': canonical[n], 'mirrorOf': mirrors.get(n), 'projection': treatment[n],
                        'nativeOffset': out['frames'][n]['frameOffset'], 'stockAlpha': native['levels'],
                        'stockVisibleLTRB': native['bounds'], 'stockStampBoxes': native['stamps'],
                        'authoredAlpha': actual['levels'], 'authoredVisibleLTRB': actual['bounds']})
    return payload, meta, images, metrics


def save_bank(entry, path, payload, raw, meta, images, metrics, check):
    dir_name = Path(path).name.removesuffix('.img').rsplit('_', 1)[1]
    folder = HERE / 'frames' / str(entry['resourceId']) / dir_name
    files = [{'index': i, **IO['png_write'](folder / f'{i:02}.png', image, check)}
             for i, image in enumerate(images)]
    native = {'nativePath': path, 'sourceSha256': IO['digest'](raw), 'sourcePacked': False, 'sourceLoose': True}
    binary = {**native, **IO['write'](folder / Path(path).name, payload, check), 'frames': files}
    group = (entry, meta, images)
    return binary, {**native, 'metadata': meta}, {'nativePath': path, 'frames': metrics}, group


def contact(groups):
    page = Image.new('RGBA', (1040, len(groups) * 134), '#293e33')
    labels = ImageDraw.Draw(page)
    for i, (entry, meta, images) in enumerate(groups):
        y = i * 134
        labels.text((6, y + 8), f'{entry["itemId"]} / footprint{entry["resourceId"]}', fill='#f7deb1')
        for j, index in enumerate((0, 2, 5, 6, 8, 11, 12, 14, 17, 18, 20, 23)):
            frame = Image.new('RGBA', tuple(meta['declaredCanvas']))
            frame.alpha_composite(images[index], tuple(meta['frames'][index]['frameOffset']))
            if frame.width > 40:
                # The two large-coordinate banks use a 40-pixel effect within their 100-pixel canvas.
                bounds = frame.getchannel('A').getbbox()
                left, top = (bounds[0] + bounds[2]) // 2 - 20, (bounds[1] + bounds[3]) // 2 - 20
                frame = frame.crop((left, top, left + 40, top + 40))
            scaled = frame.resize((72, 72), Image.Resampling.NEAREST)
            x = 6 + j * 86
            page.alpha_composite(Image.new('RGBA', (72, 72), '#506c55' if j // 3 % 2 == 0 else '#705548'), (x, y + 28))
            page.alpha_composite(scaled, (x, y + 28))
            labels.text((x + 2, y + 103), f'{index // 6 + 1}.{index % 6 + 1}', fill='#f7deb1')
    return page


def build(readback, check):
    registry = IO['read'](SHARED['CATALOG'])
    artworks = {i['itemId']: i for i in IO['read'](ART)['items']}
    icons = {i['nativePath'].casefold(): i for i in IO['read'](ICON_MANIFEST)['items']
             if i['nativePath'].casefold().startswith('res/uires/icon/footprint/')}
    sample = capture_selection(readback, registry, icons) if readback else IO['read'](SELECTION)
    selected = IO['json_write'](SELECTION, sample, check)
    entries = {row['item_id']: row for row in registry['items']}
    items, contracts, originals, findings, gallery, errors = [], [], {}, [], [], []
    with ZipFile(SHARED['ARCHIVE']) as archive:
        prefix = SHARED['PREFIX']
        index = archive.read(prefix + 'data/object.idx')
        pack_size = archive.getinfo(prefix + 'data/object.pkg').file_size
        packed = {row['path'].replace('\\', '/').casefold() for row in READER.parse_index(index, pack_size)['entries']}
        if IO['digest'](archive.read(registry['sourceMember'])) != registry['sourceMemberSha256']:
            raise ValueError('The fixed item registry differs')
        stock_shop = archive.read(SHOP['SHOP'])
        shop, _ = SHOP['shop_routes'](stock_shop)
        for entry in sample['items']:
            item_id = entry['itemId']
            catalog = entries[item_id]
            registration = icons[entry['inventoryIcon'].casefold()]
            if (item_id not in shop or catalog['category'] != 'footprint' or catalog['resource_id'] != entry['resourceId']
                or registration['sha256'] != entry['inventorySha256']):
                raise ValueError(f'The source registration differs at item {item_id}')
            art, proof = opening_art(artworks[item_id])
            previous = {}
            row_proof = {'itemId': item_id, 'resourceId': entry['resourceId'], 'artwork': proof, 'actions': []}
            for path in entry['nativePaths']:
                if path.casefold() in packed or path not in catalog['installed_files']:
                    raise ValueError(f'The fixed loose registration differs: {path}')
                raw = archive.read(prefix + path)
                key = IO['digest'](raw)
                try:
                    if key not in previous:
                        previous[key] = render_bank(raw, item_id, art)
                    payload, meta, images, metrics = previous[key]
                except ValueError as error:
                    errors.append({'itemId': item_id, 'nativePath': path, 'reason': str(error)})
                    continue
                resource, contract, registration, sample_group = save_bank(entry, path, payload, raw, meta, images,
                                                                           metrics, check)
                items.append(resource)
                originals[path] = raw
                contracts.append(contract)
                if not row_proof['actions']:
                    gallery.append(sample_group)
                row_proof['actions'].append(registration)
            if row_proof['actions']:
                findings.append(row_proof)
    previews = [IO['png_write'](HERE / 'preview' / f'{offset // 9 + 1:02}.png', contact(gallery[offset:offset + 9]), check)
                for offset in range(0, len(gallery), 9)]
    counts = {'items': len(findings), 'graphics': len(items), 'frames': sum(len(row['frames']) for row in items)}
    evidence = IO['json_write'](HERE / 'render-evidence.json', {'selection': selected,
        'sourceCommodity': {'member': SHOP['SHOP'], 'sha256': IO['digest'](stock_shop)},
        'items': findings, 'counts': counts, 'previews': previews, 'pending': errors}, check)
    source = IO['json_write'](HERE / 'source-contract.json',
        {'schemaVersion': 1, 'sourceArchiveSha256': registry['sourceArchiveSha256'], 'items': contracts}, check)
    manifest = HERE / 'manifest.json'
    manifest_row = IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': __doc__, 'sourceContract': source,
                                              'renderEvidence': evidence, 'items': items}, check)
    print(counts)
    for error in errors:
        print(error['itemId'], error['nativePath'], error['reason'])
    return manifest, manifest_row, originals, items


def verify_baseline(proof_path, originals):
    proof_path = proof_path.resolve()
    proof = IO['read'](proof_path)
    client = proof_path.parent / 'client'
    for suffix in ('Package', 'Index'):
        leaf = 'object.pkg' if suffix == 'Package' else 'object.idx'
        with (client / 'data' / leaf).open('rb') as handle:
            if file_digest(handle, 'sha256').hexdigest() != proof[f'installed{suffix}Sha256']:
                raise ValueError(f'Isolated baseline has a changed {leaf}')
    index = (client / 'data/object.idx').read_bytes()
    package_size = (client / 'data/object.pkg').stat().st_size
    packed = {row['path'].replace('\\', '/').casefold() for row in READER.parse_index(index, package_size)['entries']}
    if any(path.casefold() in packed or (client / path).read_bytes() != raw for path, raw in originals.items()):
        raise ValueError('The isolated baseline does not carry all unshadowed stock footprint routes')
    print(f'{len(originals)} unshadowed footprint routes verified in {proof_path.parent.name}')


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--from-readback', type=Path)
    cli.add_argument('--check', action='store_true')
    cli.add_argument('--fixture', action='store_true')
    cli.add_argument('--verify-baseline', type=Path)
    arguments = cli.parse_args()
    report = build(arguments.from_readback, arguments.check)
    if arguments.fixture:
        WORLD['exercise'](*report, arguments.check)
    if arguments.verify_baseline:
        verify_baseline(arguments.verify_baseline, report[2])
