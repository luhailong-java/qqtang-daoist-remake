"""Fit exact original inventory designs to native backpack motion windows."""

import argparse
from configparser import ConfigParser
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
WORLD = runpy.run_path(str(HERE.parent / 'spring-native-featured-bubbles-second-v1/prepare.py'))
GARMENT = runpy.run_path(str(HERE.parent / 'spring-native-featured-garments-first-v1/prepare.py'))
BACK = runpy.run_path(str(HERE.parent / 'spring-native-travel-backpack-motion-v1/prepare.py'))
HALO, SHARED, IO, CODEC, READER, SHOP = (WORLD[key] for key in ('HALO', 'SHARED', 'IO', 'CODEC', 'READER', 'SHOP'))
CATALOG = SHARED['CATALOG']
PHASE_TILT = (0, 3, 5, 0, -3, -5)


def choose(readback, inventory, icons, maximum, category, excluded):
    pinned = IO['read'](readback)
    installed = {entry['nativePath'].casefold(): entry['installedSha256'] for entry in pinned['resources']}
    selected = []
    for item in inventory['items']:
        if item['category'] != category:
            continue
        item_id, resource_id = item['item_id'], item['resource_id']
        routes = [f'object/{category}/{category}{resource_id}_{action}.img' for action in ('stand', 'walk')]
        icon_path = f'res/uiRes/icon/{category}/{category}{resource_id}.img'
        if item_id in excluded or any(route.casefold() in installed for route in routes) or icon_path not in icons:
            continue
        icon = icons[icon_path]
        if installed.get(icon_path.casefold()) != icon['sha256']:
            raise ValueError(f'{item_id}: original icon does not match package readback')
        selected.append({'itemId': item_id, 'resourceId': resource_id, 'nativePaths': routes,
                         'iconPath': icon_path, 'iconSha256': icon['sha256']})
        if maximum and len(selected) == maximum:
            break
    return selected


def own_art(entry, icons):
    asset = icons[entry['iconPath']]
    if asset['sha256'] != entry['iconSha256']:
        raise ValueError('Registered inventory bytes changed')
    origin = asset['frames'][0]['derivedFrom']
    records = {'paintedCell': origin['paintedCell'] if 'paintedCell' in origin else
                              {key: origin[key] for key in ('file', 'sha256')},
               'mother': origin.get('mother') or origin['master'],
               'provenance': origin['provenance'], 'generationRecord': origin['generationRecord']}
    for ref in records.values():
        WORLD['verified'](ref)
    with Image.open(ROOT / records['paintedCell']['file']) as picture:
        art = BACK['trim'](picture.convert('RGBA'))
    return art, records


def alpha_mask(picture, threshold):
    return picture.getchannel('A').point(lambda alpha: 255 if alpha >= threshold else 0)


def transform(original, degrees, mirrored):
    turned = ImageOps.mirror(original) if mirrored else original
    if degrees:
        rgba = turned.convert('RGBa')
        turned = rgba.rotate(degrees, resample=Image.Resampling.BICUBIC, expand=True).convert('RGBA')
    return BACK['trim'](turned)


def template(art, source_masks, placement):
    native_size, left, top, width, height = placement
    art = art.convert('RGBa')
    wscale, hscale = width / art.width, height / art.height
    span = (max(1, round(art.width * min(wscale, 1.55 * hscale))),
            max(1, round(art.height * min(hscale, 1.55 * wscale))))
    resized = art.resize(span, Image.Resampling.LANCZOS).convert('RGBA')
    image = Image.new('RGBA', native_size)
    image.alpha_composite(resized, (left + (width - span[0]) // 2, top + (height - span[1]) // 2))
    return image, silhouette_score(source_masks, image)


def silhouette_score(source_masks, image):
    ranges = (32, 128)
    overlaps = []
    for source, threshold in zip(source_masks, ranges, strict=True):
        painted = alpha_mask(image, threshold)
        intersection = ImageChops.darker(source, painted).histogram()[255]
        union = ImageChops.lighter(source, painted).histogram()[255]
        overlaps.append(intersection / max(1, union))
    return min(overlaps)


def layout(art, source, candidates, tilt, fitted_variants):
    masks = [alpha_mask(source, level) for level in (32, 128)]
    bounds = masks[0].getbbox()
    if not bounds or not masks[1].getbbox():
        raise ValueError('Native cell is empty or entirely an effect')
    x, y, right, bottom = bounds
    placement = source.size, x, y, right - x, bottom - y
    best = None
    for rotation, mirrored in candidates:
        angle = rotation + tilt
        key = angle, mirrored
        transformed = fitted_variants.get(key)
        if transformed is None:
            transformed = transform(art, angle, mirrored)
            fitted_variants[key] = transformed
        proposed, fit = template(transformed, masks, placement)
        score = (fit, -abs(rotation), not mirrored)
        if best is None or score > best[0]:
            best = score, proposed, rotation, mirrored
    return best[1], best[2], best[3], best[0][0]


def face_overlap(picture, offset, face, face_offset):
    body = Image.new('L', (100, 100))
    portrait = Image.new('L', (100, 100))
    body.paste(picture.getchannel('A'), tuple(offset))
    portrait.paste(face.getchannel('A'), tuple(face_offset))
    return sum(value >= 64 for value in ImageChops.darker(body, portrait).tobytes())


def local_face_limits(metadata, originals, stride, mounting, actors, canonical, mirrored):
    limits = {slot: [] for slot in canonical}
    for i, source in enumerate(originals):
        direction, beat = divmod(i, stride)
        layers = mounting[SHARED['DIRECTIONS'][direction]]
        if layers['attachment'] <= layers['face']:
            continue
        root = canonical[i]
        flip = root in mirrored
        if flip:
            root = mirrored[root]
        x, y = metadata['frames'][i]['frameOffset']
        for actor in actors.values():
            offset, face = actor['face'][direction * 6 + beat]
            plate = Image.new('L', (100, 100))
            plate.paste(face.getchannel('A'), tuple(offset))
            face_mask = plate.crop((x, y, x + source.width, y + source.height)).point(
                lambda value: 255 if value >= 64 else 0)
            maximum = ImageChops.darker(face_mask, alpha_mask(source, 64)).histogram()[255]
            limits[root].append((ImageOps.mirror(face_mask) if flip else face_mask, maximum + 6))
    return limits


def settle(source, candidate, limits):
    alpha = candidate.getchannel('A')
    if not limits or all(ImageChops.darker(alpha_mask(candidate, 64), face).histogram()[255] <= maximum
                         for face, maximum in limits):
        return candidate, {'sizeScale': 1, 'trimXY': [0, 0]}
    left, top, right, bottom = alpha.getbbox()
    design = candidate.crop((left, top, right, bottom)).convert('RGBa')
    bounds = [alpha_mask(source, level) for level in (32, 128)]
    best = None
    placements = [(0, 0), (0, 1), (-1, 0), (1, 0), (0, 2), (-1, 1), (1, 1),
                  (-2, 2), (2, 2), (0, 3), (-2, 0), (2, 0)]
    for amount in (1, .97, .94, .91, .88, .85):
        span = max(1, round(design.width * amount)), max(1, round(design.height * amount))
        prop = design.resize(span, Image.Resampling.LANCZOS).convert('RGBA')
        x = left + (design.width - prop.width) // 2
        y = top + (design.height - prop.height) // 2
        for dx, dy in placements:
            if x + dx < 0 or y + dy < 0 or x + dx + prop.width > source.width or y + dy + prop.height > source.height:
                continue
            option = Image.new('RGBA', source.size)
            option.alpha_composite(prop, (x+dx, y+dy))
            mask = alpha_mask(option, 64)
            if any(ImageChops.darker(mask, face).histogram()[255] > maximum for face, maximum in limits):
                continue
            overlap = silhouette_score(bounds, option)
            rank = (overlap, amount, -abs(dx)-abs(dy))
            if best is None or rank > best[0]:
                best = (rank, option, {'sizeScale': amount, 'trimXY': [dx, dy]})
    if best is None or best[0][0] < .43:
        raise ValueError('No native placement preserves the attachment silhouette and the face')
    return best[1:]


def bank(stock, art, check, output, mounting, actors, reflow=False, adaptive=False):
    meta, _ = CODEC['inspect_native'](stock, metadata_only=True)
    if (meta['declaredCanvas'] != [100, 100] or meta['directions'] != 4
        or meta['frameCount'] not in (4, 24) or meta['trailingByteLength']
        or any(row['empty'] or row['pixelMode'] not in (3, 8) for row in meta['frames'])):
        raise ValueError('Needs individually authored structure or empty slot handling')
    originals = [CODEC['decode_native_frame'](stock, row) for row in meta['frames']]
    stride, aliases, mirrors = GARMENT['find_slot_aliases'](meta, originals)
    limits = local_face_limits(meta, originals, stride, mounting, actors, aliases, mirrors) if reflow else {}
    rendered, layouts, orientation, variants = {}, {}, {}, {}
    for index, first in enumerate(aliases):
        d, beat = divmod(index, stride)
        if first != index:
            rendered[index] = rendered[first]
            layouts[index] = {'repeatOf': first}
            continue
        if index in mirrors:
            rendered[index] = ImageOps.mirror(rendered[mirrors[index]])
            layouts[index] = {'mirrorOf': mirrors[index]}
            continue
        directions = orientation.get(d)
        if not directions:
            long_shape = max(art.width / art.height, art.height / art.width) >= 1.5
            angles = (0, -15, 15, -35, 35, -55, 55)
            if adaptive and long_shape:
                angles += (-75, 75, -90, 90)
            directions = [(rotation, mirrored) for mirrored in (False, True)
                          for rotation in angles]
        elif adaptive:
            anchor, flipped = directions[0]
            directions = [(anchor+change, flipped) for change in (0, -12, 12, -20, 20)]
        tilt = PHASE_TILT[beat]
        image, angle, mirrored, score = layout(art, originals[index], directions, tilt, variants)
        if d not in orientation:
            orientation[d] = [(angle, mirrored)]
        if score < 0.43:
            raise ValueError(f'Pose {index} fitted silhouette overlap {score:.2f}, needs a painted angle or separate layers')
        # Motion lighting is applied to the painted item alone. The native alpha provided measurements only.
        rendered[index] = BACK['light'](image, beat, d)
        layouts[index] = {'angle': angle + tilt, 'flip': mirrored, 'alphaOverlap': round(score, 4)}
        if reflow:
            rendered[index], movement = settle(originals[index], rendered[index], limits.get(index))
            layouts[index]['opticalFit'] = movement
    patch, headers, decoded = CODEC['replace_frames'](stock, rendered)
    if IO['framing'](stock, meta['frames']) != IO['framing'](patch, headers['frames']):
        raise ValueError('Nonpixel byte changed')
    raster = [picture for _, picture in decoded]
    originals_aliases, painted_aliases, matches = {}, {}, []
    face_delta = 0
    for i, (orig, picture) in enumerate(zip(originals, raster, strict=True)):
        old = originals_aliases.setdefault((orig.size, orig.tobytes()), i)
        new = painted_aliases.setdefault((picture.size, picture.tobytes()), i)
        if old != new:
            raise ValueError(f'Pose {i} did not retain its original repeat relationship')
        if i in mirrors and picture.tobytes() != ImageOps.mirror(raster[mirrors[i]]).tobytes():
            raise ValueError(f'Pose {i} did not retain its native side mirror')
        fit = silhouette_score([alpha_mask(orig, level) for level in (32, 128)], picture)
        matches.append(round(fit, 4))
        direction, beat = divmod(i, stride)
        z = mounting[SHARED['DIRECTIONS'][direction]]
        if z['attachment'] > z['face']:
            for actor in actors.values():
                point, face = actor['face'][direction * 6 + beat]
                origin = meta['frames'][i]['frameOffset']
                before = face_overlap(orig, origin, face, point)
                after = face_overlap(picture, origin, face, point)
                face_delta = max(face_delta, after - before)
                if face_delta > 12:
                    raise ValueError(f'Pose {i} covers too much additional face area')
    if min(matches) < 0.40:
        raise ValueError('Decoded attachment differs excessively in its visible region')
    files = [{'index': i, **IO['png_write'](output / f'{i:02}.png', picture, check)} for i, picture in enumerate(raster)]
    return patch, meta, files, {'registration': layouts, 'postDecodeAlphaOverlap': matches,
                                 'maximumAddedFaceAlpha64Area': face_delta}, raster


def contact(items, actor, z):
    board = Image.new('RGB', (4 * 108, len(items) * 126), '#263a2e')
    labels = ImageDraw.Draw(board)
    for row, (entry, meta, images) in enumerate(items):
        stride = meta['frameCount'] // meta['directions']
        for d, direction in enumerate(SHARED['DIRECTIONS']):
            stage = Image.new('RGBA', (100, 100), '#425e4b')
            index = stride * d
            item_layer = (meta['frames'][index]['frameOffset'], images[index])
            at = {layer: actor[layer][d * 6] for layer in ('leg', 'cloth', 'face', 'hair', 'cap') if layer in actor}
            at['attachment'] = item_layer
            depths = z[direction]
            for layer in sorted(at, key=depths.get):
                dest, picture = at[layer]
                stage.alpha_composite(picture, tuple(dest))
            x, y = d * 108, row * 126
            board.paste(stage, (x + 4, y + 4))
            labels.text((x + 5, y + 106), f'{entry["itemId"]} {direction}', fill='#fff1ce')
    return board


def build(readback, maximum, check, category, reflow=False, adaptive=False, excluded=()):
    inventory = IO['read'](CATALOG)
    icon_manifest = ROOT / f'assets/native-client-ui/{category}-extra-v1/manifest.json'
    icons = {entry['nativePath']: entry for entry in IO['read'](icon_manifest)['items']}
    source = {entry['item_id']: entry for entry in inventory['items']}
    root = HERE if category == 'npack' else HERE.parent / 'spring-native-catalog-wing-adornments-motion-v1'
    if reflow:
        root = root.with_name(root.name.replace('-motion-v1', '-placement-v1'))
    if adaptive:
        root = root.with_name(root.name.replace('-placement-v1', '-projection-v1'))
    choice = root / 'selection.json'
    selected = choose(readback, inventory, icons, maximum, category, excluded) if readback else IO['read'](choice)['items']
    selection_ref = IO['json_write'](choice, {'items': selected}, check)
    actors = SHARED['load_actors'](IO['read'](HALO['SOURCE'])['previewRoleLayers'])
    actor = next(iter(actors.values()))
    items, contracts, originals, registration, pending, previews, page = [], [], {}, [], [], [], []
    with ZipFile(SHARED['ARCHIVE']) as archive:
        prefix = SHARED['PREFIX']
        catalog = archive.read(inventory['sourceMember'])
        if IO['digest'](catalog) != inventory['sourceMemberSha256']:
            raise ValueError('Fixed catalog metadata changed')
        offers, _ = SHOP['shop_routes'](archive.read(SHOP['SHOP']))
        layers = archive.read(prefix + BACK['LAYER_PATH'])
        config = ConfigParser(interpolation=None)
        config.read_string(layers.decode('gb18030'))
        depths = {direction: {layer: config.getint('walk', f'{layer}_z_{direction}') for layer in
                              ('leg', 'cloth', 'face', 'hair', 'cap')}
                  for direction in SHARED['DIRECTIONS']}
        for direction, layers_by_name in depths.items():
            layers_by_name['attachment'] = config.getint('walk', f'{category}_z_{direction}')
        mount = {'path': BACK['LAYER_PATH'], 'sha256': IO['digest'](layers), 'walkDepth': depths}
        original_index = READER.parse_index(archive.read(prefix + 'data/object.idx'),
                                             archive.getinfo(prefix + 'data/object.pkg').file_size)
        packed = {row['path'].replace('\\', '/').casefold() for row in original_index['entries']}
        for entry in selected:
            item_id = entry['itemId']
            paths = entry['nativePaths']
            if (item_id not in offers or bool(set(paths) & packed)
                or not set(paths) <= set(source[item_id]['installed_files'])):
                raise ValueError(f'{item_id}: exact shop or loose path changed')
            pair = {path: archive.read(prefix + path) for path in paths}
            if pair[paths[0]] != pair[paths[1]]:
                pending.append({'itemId': item_id, 'reason': 'Different stand and walk banks require individual direction review'})
                continue
            artwork, evidence = own_art(entry, icons)
            output = root / str(item_id)
            try:
                replacement, metadata, frames, geometry, raster = bank(
                    pair[paths[0]], artwork, check, output, depths, actors, reflow, adaptive)
            except ValueError as error:
                pending.append({'itemId': item_id, 'reason': str(error)})
                continue
            record = IO['write'](output / f'{category}{entry["resourceId"]}.img', replacement, check)
            for path, stock in pair.items():
                pin = {'nativePath': path, 'sourceSha256': IO['digest'](stock), 'sourcePacked': False, 'sourceLoose': True}
                items.append({**pin, **record, 'frames': frames})
                contracts.append({**pin, 'metadata': metadata})
                originals[path] = stock
            registration.append({'itemId': item_id, 'art': evidence, **geometry})
            page.append((entry, metadata, raster))
            if len(page) == 12:
                output = root / 'preview' / f'{len(previews)+1:02}.png'
                previews.append(IO['png_write'](output, contact(page, actor, depths), check))
                page.clear()
    if page:
        output = root / 'preview' / f'{len(previews)+1:02}.png'
        previews.append(IO['png_write'](output, contact(page, actor, depths), check))
    contract = IO['json_write'](root / 'source-contract.json', {'schemaVersion': 1,
        'sourceArchiveSha256': inventory['sourceArchiveSha256'], 'items': contracts}, check)
    report = IO['json_write'](root / 'render-evidence.json', {'selected': selection_ref, 'drawOrder': mount,
        'painted': registration, 'remaining': pending, 'previews': previews}, check)
    manifest = root / 'manifest.json'
    result = IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': __doc__, 'sourceContract': contract,
        'renderEvidence': report, 'items': items}, check)
    print(f'{len(items)} native paths, {len(pending)} pieces need individual review')
    for row in pending[:20]:
        print(f'{row["itemId"]}: {row["reason"]}')
    if not items:
        raise ValueError('No qualified wearable artwork')
    return manifest, result, originals, items


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--from-readback', type=Path)
    cli.add_argument('--category', choices=('npack', 'fpack'), default='npack')
    fitting = cli.add_mutually_exclusive_group()
    fitting.add_argument('--refit-attachment', action='store_true')
    fitting.add_argument('--adaptive-projection', action='store_true')
    cli.add_argument('--exclude-item', type=int, action='append', default=[])
    cli.add_argument('--max', type=int)
    cli.add_argument('--check', action='store_true')
    cli.add_argument('--fixture', action='store_true')
    args = cli.parse_args()
    report = build(args.from_readback, args.max, args.check, args.category,
                   args.refit_attachment or args.adaptive_projection, args.adaptive_projection, args.exclude_item)
    if args.fixture:
        WORLD['exercise'](*report, args.check)
