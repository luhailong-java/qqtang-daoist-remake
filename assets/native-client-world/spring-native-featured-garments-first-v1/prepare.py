"""Fit the first four original featured garments to the native body layer."""

import argparse
from configparser import ConfigParser
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
WORLD = runpy.run_path(str(HERE.parent / 'spring-native-featured-bubbles-second-v1/prepare.py'))
HALO, SHARED, IO, CODEC, READER, SHOP = (WORLD[key] for key in ('HALO', 'SHARED', 'IO', 'CODEC', 'READER', 'SHOP'))
ITEMS = {13013: 144, 13006: 103, 4698: 553, 4697: 552}
STEPS = (0, 0.07, 0.12, 0.045, -0.07, -0.12)


def find_slot_aliases(metadata, originals):
    stride = metadata['frameCount'] // metadata['directions']
    first = {}
    canonical, mirrored = [], {}
    for i, image in enumerate(originals):
        canonical.append(first.setdefault((image.size, image.tobytes()), i))
        if i // stride == 2 and canonical[-1] == i:
            right = i - 2 * stride
            if image.size == originals[right].size and image.tobytes() == ImageOps.mirror(originals[right]).tobytes():
                mirrored[i] = canonical[right]
    return stride, canonical, mirrored


def angle_cels(folder):
    # The generator's 2×2 grid is east, north, west, south in reading order.
    return WORLD['atlas_cels'](folder)


def silhouette(image, threshold):
    alpha = image.getchannel('A')
    visible = alpha.point(lambda value: 255 if value >= threshold else 0)
    return visible.getbbox(), visible.histogram()[255]


def registered(picture, original, lean, squash, item_id):
    bounds, _ = silhouette(original, 64)
    left, top, right, bottom = bounds
    width, height = right - left, bottom - top
    factor = 4
    width_hi, height_hi = width * factor, height * factor
    margin = max(12, round(width_hi * 0.08))
    shifted = Image.new('RGBa', (width_hi + margin * 2, height_hi + margin * 2))
    shape = picture.convert('RGBa').resize((width_hi, height_hi), Image.Resampling.LANCZOS)
    shifted.paste(shape, (margin, margin))
    # Pivot at the upper collar, letting both sides move with the hem.
    warped = shifted.transform(shifted.size, Image.Transform.AFFINE,
             (1, lean, -lean * margin, 0, 1 / squash, margin * (1 - 1 / squash)),
             resample=Image.Resampling.BICUBIC).convert('RGBA')
    trim, _ = silhouette(warped, 16)
    warp = warped.crop(trim)
    dest = warp.convert('RGBa').resize((width, height), Image.Resampling.LANCZOS).convert('RGBA')
    out = Image.new('RGBA', original.size)
    out.alpha_composite(dest, (left, top))
    if silhouette(out, 64)[0] is None:
        raise ValueError(f'{item_id}: fitted garment has no visible silhouette')
    return out


def slot_art(item_id, metadata, originals, atlas, action):
    stride, canonical, mirrors = find_slot_aliases(metadata, originals)
    art, pose = {}, {}
    for i, target in enumerate(canonical):
        if target != i:
            art[i] = art[target]
            pose[i] = {'repeatOf': target}
            continue
        if i in mirrors:
            art[i] = ImageOps.mirror(art[mirrors[i]])
            pose[i] = {'mirrorOf': mirrors[i]}
            continue
        direction, frame = divmod(i, stride)
        sway = STEPS[frame]
        if item_id == 13013:
            sway *= 1.78
        if action == 'stand' and item_id != 13013:
            sway *= 0.60
        squash = 1 + (0, -.025, .05, -.05, .035, -.025)[frame]
        art[i] = registered(atlas[direction], originals[i], sway, squash, item_id)
        pose[i] = {'cel': direction, 'lean': sway, 'verticalChange': squash}
    return art, canonical, mirrors, pose


def verified_depths(archive, layer_evidence):
    raw = archive.read(SHARED['PREFIX'] + layer_evidence['nativePath'])
    if IO['digest'](raw) != layer_evidence['sha256']:
        raise ValueError('Native actor layer order changed')
    config = ConfigParser(interpolation=None)
    config.read_string(raw.decode('gb18030'))
    directions = SHARED['DIRECTIONS']
    layers = ('leg', 'cloth', 'face', 'hair', 'cap', 'cladorn')
    return {action: {layer: [config.getint(action, f'{layer}_z_{direction}') for direction in directions]
                     for layer in layers} for action in ('stand', 'walk')}


def contact(depths, actors, metadata, frames, item_id, action):
    stride = metadata['frameCount'] // metadata['directions']
    row_width = 104 * stride
    review = Image.new('RGB', (row_width, 4 * 118 + 22), '#273a31')
    labels = ImageDraw.Draw(review)
    labels.text((6, 5), f'{item_id} · {action} · Guan Yu', fill='#ffefce')
    for i, (frame, img) in enumerate(zip(metadata['frames'], frames, strict=True)):
        direction, phase = divmod(i, stride)
        world = Image.new('RGBA', (100, 100), '#45634f')
        for layer in sorted(depths, key=lambda key: depths[key][direction]):
            if layer == 'cladorn':
                offset, visual = frame['frameOffset'], img
            elif layer in actors:
                offset, visual = actors[layer][direction * 6 + phase]
            else:
                continue
            world.alpha_composite(visual, tuple(offset))
        x, y = phase * 104, direction * 118 + 22
        review.paste(world, (x + 2, y + 2))
        labels.text((x + 2, y + 104), f'{i:02} · {frame["frameOffset"][0]},{frame["frameOffset"][1]}', fill='#ffefce')
    return review


def build(check, selected):
    items, sources, originals, proofs = [], [], {}, []
    inventory = IO['read'](SHARED['CATALOG'])
    definition = IO['read'](HALO['SOURCE'])
    actors = SHARED['load_actors'](definition['previewRoleLayers'])
    layers = definition['layerDepthConfig']
    by_id = {row['item_id']: row for row in inventory['items']}
    review = HERE if tuple(selected) == tuple(ITEMS) else HERE / ('item-' + '-'.join(map(str, selected)))
    with ZipFile(SHARED['ARCHIVE']) as archive:
        prefix = SHARED['PREFIX']
        index = archive.read(prefix + 'data/object.idx')
        parsed = READER.parse_index(index, archive.getinfo(prefix + 'data/object.pkg').file_size)
        packed = {row['path'].replace('\\', '/').casefold() for row in parsed['entries']}
        if IO['digest'](archive.read(inventory['sourceMember'])) != inventory['sourceMemberSha256']:
            raise ValueError('Fixed inventory definitions changed')
        commodity = archive.read(SHOP['SHOP'])
        offers, featured = SHOP['shop_routes'](commodity)
        if not ITEMS.keys() <= set(featured['comment.1']) or not ITEMS.keys() <= offers.keys():
            raise ValueError('Featured outfit registrations changed')
        depths = verified_depths(archive, layers)
        for item_id in selected:
            resource_id = ITEMS[item_id]
            folder = HERE / str(item_id)
            art, generation = angle_cels(folder)
            record = {'itemId': item_id, 'generation': generation, 'actions': {}}
            proofs.append(record)
            for action in ('stand', 'walk'):
                native = f'object/cladorn/cladorn{resource_id}_{action}.img'
                if (native in packed or native not in by_id[item_id]['installed_files']
                    or (by_id[item_id]['category'], by_id[item_id]['resource_id']) != ('cladorn', resource_id)):
                    raise ValueError(f'{native}: fixed category or route changed')
                original = archive.read(prefix + native)
                metadata, _ = CODEC['inspect_native'](original, metadata_only=True)
                count = 12 if item_id == 4697 and action == 'stand' else 24
                version, mode = (65536, 3) if resource_id <= 144 else (65537, 8)
                if (metadata['version'], metadata['declaredCanvas'], metadata['frameCount'], metadata['directions'],
                    metadata['trailingByteLength']) != (version, [100, 100], count, 4, 0):
                    raise ValueError(f'{native}: native frame window or mode changed')
                if any(frame['empty'] or frame['pixelMode'] != mode for frame in metadata['frames']):
                    raise ValueError(f'{native}: unsupported blank frame or codec')
                previous = [CODEC['decode_native_frame'](original, row) for row in metadata['frames']]
                painted, aliases, mirrors, timing = slot_art(item_id, metadata, previous, art, action)
                encoded, adapted, frames = CODEC['replace_frames'](original, painted)
                if IO['framing'](original, metadata['frames']) != IO['framing'](encoded, adapted['frames']):
                    raise ValueError(f'{native}: a nonpixel byte changed')
                images = [picture for _, picture in frames]
                found = {}
                shapes = []
                for i, image in enumerate(images):
                    key = image.size, image.tobytes()
                    if found.setdefault(key, i) != aliases[i]:
                        raise ValueError(f'{native}: repeated frame differs at {i}')
                    if i in mirrors and image.tobytes() != ImageOps.mirror(images[mirrors[i]]).tobytes():
                        raise ValueError(f'{native}: mirror differs at {i}')
                    shapes.append({'stock64': silhouette(previous[i], 64), 'authored64': silhouette(image, 64)})
                frame_records = [{'index': i, **IO['png_write'](folder / action / f'{i:02}.png', image, check)}
                                 for i, image in enumerate(images)]
                preview = contact(depths[action], next(iter(actors.values())), metadata, images, item_id, action)
                record['actions'][action] = {'preview': IO['png_write'](folder / f'{action}-contact.png', preview, check),
                                             'cels': timing, 'alphaWindow': shapes}
                expected = {'nativePath': native, 'sourceSha256': IO['digest'](original),
                            'sourcePacked': False, 'sourceLoose': True}
                originals[native] = original
                sources.append({**expected, 'metadata': metadata})
                items.append({**expected, **IO['write'](folder / Path(native).name, encoded, check), 'frames': frame_records})
    report = IO['json_write'](review / 'render-evidence.json', {'items': proofs, 'layerDepthConfig': layers,
            'sourceCommodity': {'member': SHOP['SHOP'], 'sha256': IO['digest'](commodity),
                                'featuredGroup': 'comment.1', 'offers': {i: offers[i] for i in selected}}}, check)
    contract = IO['json_write'](review / 'source-contract.json',
        {'schemaVersion': 1, 'sourceArchiveSha256': inventory['sourceArchiveSha256'], 'items': sources}, check)
    manifest = review / 'manifest.json'
    entry = IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': __doc__,
        'sourceContract': contract, 'renderEvidence': report, 'items': items}, check)
    return manifest, entry, originals, items


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--check', action='store_true')
    cli.add_argument('--fixture', action='store_true')
    cli.add_argument('--item', type=int, choices=ITEMS, action='append')
    args = cli.parse_args()
    selected = args.item or list(ITEMS)
    if len(set(selected)) != len(selected):
        cli.error('Select each item once')
    report = build(args.check, selected)
    if args.fixture:
        WORLD['exercise'](*report, args.check)
    print(f'{len(report[3])} outfits and {sum(len(item["frames"]) for item in report[3])} positions verified')
