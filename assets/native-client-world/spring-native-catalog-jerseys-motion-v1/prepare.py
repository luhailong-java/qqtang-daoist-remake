"""Register the original spring jerseys and coats with native apparel motion."""

import argparse
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageOps


HERE = Path(__file__).resolve().parent
MOTION = runpy.run_path(str(HERE.parent / 'spring-native-catalog-backpacks-motion-v1/prepare.py'))
ROOT, WORLD, GARMENT, SHARED, HALO, IO, CODEC, READER, SHOP = (
    MOTION[key] for key in ('ROOT', 'WORLD', 'GARMENT', 'SHARED', 'HALO', 'IO', 'CODEC', 'READER', 'SHOP'))
BY_ITEM = {233: 2, 405: 3, 431: 12, 432: 13, 440: 14, 452: 25, 455: 26,
           461: 34, 462: 28, 1156: 33, 1157: 32, 1158: 31, 1159: 30, 1160: 29,
           1161: 27, 1327: 60}
# Front center motifs are removed only between the measured shirt shoulder and hem.
PLAIN_BACK = {452, 461, 462, 1156, 1157, 1158, 1159, 1160, 1161, 1327}


def rear_jersey(source, item_id):
    output = source.copy()
    if item_id not in PLAIN_BACK:
        return output
    width, height = source.size
    # Fold color from each side of the same neck and cloth onto the back's center.
    for row in range(round(height * .14), round(height * .69)):
        left, right = round(width * .37), round(width * .65)
        band = source.crop((round(width * .29), row, round(width * .37), row + 1))
        band = band.resize((right - left, 1), Image.Resampling.BICUBIC)
        mix = Image.new('L', band.size)
        y = row / height
        envelope = min(1, (y - .14) / .13, (.69 - y) / .13)
        mix.putdata([round(230 * max(0, envelope) * min(1, x / 9, (band.width - 1 - x) / 9))
                     for x in range(band.width)])
        mix = MOTION['ImageChops'].multiply(mix, band.getchannel('A'))
        mix = MOTION['ImageChops'].multiply(mix, source.getchannel('A').crop((left, row, right, row + 1)))
        output.paste(band, (left, row), mix)
    output.putalpha(source.getchannel('A'))
    return output


def encode(raw, artwork, rear, item_id, action):
    metadata, _ = CODEC['inspect_native'](raw, metadata_only=True)
    if (metadata['declaredCanvas'] != [100, 100] or metadata['directions'] != 4
        or metadata['frameCount'] != 24 or metadata['trailingByteLength']
        or any(row['empty'] or row['pixelMode'] not in (3, 8) for row in metadata['frames'])):
        raise ValueError('Native clothing needs a separate action or blank frame treatment')
    stock = [CODEC['decode_native_frame'](raw, row) for row in metadata['frames']]
    eastern = artwork.convert('RGBa').resize((round(artwork.width * .78), artwork.height),
                                             Image.Resampling.LANCZOS).convert('RGBA')
    source = [eastern, rear, ImageOps.mirror(eastern), artwork]
    shaped, aliases, mirrors, timeline = GARMENT['slot_art'](item_id, metadata, stock, source, action)
    encoded, after, frames = CODEC['replace_frames'](raw, shaped)
    if IO['framing'](raw, metadata['frames']) != IO['framing'](encoded, after['frames']):
        raise ValueError('Native frame records differ')
    measurements, seen = [], {}
    images = [image for _, image in frames]
    for i, (old, new) in enumerate(zip(stock, images, strict=True)):
        label = (new.size, new.tobytes())
        if seen.setdefault(label, i) != aliases[i]:
            raise ValueError(f'Independent clothing pose lost at {i}')
        if i in mirrors and new.tobytes() != ImageOps.mirror(images[mirrors[i]]).tobytes():
            raise ValueError(f'Native clothing mirror lost at {i}')
        before = [MOTION['alpha_mask'](old, threshold) for threshold in (32, 128)]
        overlap = MOTION['silhouette_score'](before, new)
        if overlap < .56:
            raise ValueError(f'Clothing contour differs at pose {i} ({overlap:.2f})')
        measurements.append(round(overlap, 4))
    return encoded, metadata, images, {'timeline': timeline, 'alphaOverlap': measurements}


def build(check):
    catalog = IO['read'](SHARED['CATALOG'])
    refs = IO['read'](ROOT / 'assets/native-client-ui/cladorn-extra-v1/manifest.json')['items']
    by_icon = {item['nativePath']: item for item in refs}
    defs = {item['item_id']: item for item in catalog['items']}
    existing = IO['read'](HALO['SOURCE'])
    actors = SHARED['load_actors'](existing['previewRoleLayers'])
    resources, contract, raw_files, accepted, pending = [], [], {}, [], []
    with ZipFile(SHARED['ARCHIVE']) as archive:
        prefix = SHARED['PREFIX']
        shop = archive.read(SHOP['SHOP'])
        offers, _ = SHOP['shop_routes'](shop)
        depths = GARMENT['verified_depths'](archive, existing['layerDepthConfig'])
        if IO['digest'](archive.read(catalog['sourceMember'])) != catalog['sourceMemberSha256']:
            raise ValueError('Fixed world equipment inventory changed')
        index = archive.read(prefix + 'data/object.idx')
        packed = {row['path'].replace('\\', '/').casefold() for row in READER.parse_index(
            index, archive.getinfo(prefix + 'data/object.pkg').file_size)['entries']}
        for item_id, rid in BY_ITEM.items():
            definition = defs[item_id]
            active = [f'object/cladorn/cladorn{rid}_{action}.img' for action in ('stand', 'walk')]
            if (item_id not in offers or set(active) & packed or not set(active) <= set(definition['installed_files'])
                or (definition['resource_id'], definition['category']) != (rid, 'cladorn')):
                raise ValueError(f'Fixed registered clothing path changed at {item_id}')
            icon = by_icon[f'res/uiRes/icon/cladorn/cladorn{rid}.img']
            frame = icon['frames'][0]['derivedFrom']
            recorded = {key: frame[key] for key in ('paintedCell', 'provenance', 'generationRecord')}
            for token in recorded.values():
                WORLD['verified'](token)
            with Image.open(ROOT / recorded['paintedCell']['file']) as original:
                artwork = MOTION['BACK']['trim'](original.convert('RGBA'))
            rear = rear_jersey(artwork, item_id)
            poses = []
            try:
                for action, path in zip(('stand', 'walk'), active, strict=True):
                    raw = archive.read(prefix + path)
                    poses.append((action, path, raw, encode(raw, artwork, rear, item_id, action)))
            except ValueError as error:
                pending.append({'itemId': item_id, 'reason': str(error)})
                continue
            folder = HERE / str(item_id)
            evidence = {'originalArt': recorded, 'itemId': item_id, 'actions': {}}
            if item_id in PLAIN_BACK:
                evidence['paintedRear'] = IO['png_write'](folder / 'reconstructed-back.png', rear, check)
            for action, path, raw, (payload, metadata, images, analysis) in poses:
                files = [{'index': i, **IO['png_write'](folder / action / f'{i:02}.png', picture, check)}
                         for i, picture in enumerate(images)]
                pin = {'nativePath': path, 'sourceSha256': IO['digest'](raw), 'sourcePacked': False, 'sourceLoose': True}
                resources.append({**pin, **IO['write'](folder / Path(path).name, payload, check), 'frames': files})
                contract.append({**pin, 'metadata': metadata})
                raw_files[path] = raw
                image = GARMENT['contact'](depths[action], next(iter(actors.values())), metadata, images, item_id, action)
                evidence['actions'][action] = {**analysis, 'preview': IO['png_write'](
                    folder / f'{action}-contact.png', image, check)}
            accepted.append(evidence)
    report = IO['json_write'](HERE / 'render-evidence.json', {'registered': accepted, 'needsArt': pending,
        'sourceCommodity': {'member': SHOP['SHOP'], 'sha256': IO['digest'](shop)}}, check)
    source = IO['json_write'](HERE / 'source-contract.json', {'schemaVersion': 1,
        'sourceArchiveSha256': catalog['sourceArchiveSha256'], 'items': contract}, check)
    manifest = HERE / 'manifest.json'
    pinned = IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': __doc__,
        'sourceContract': source, 'renderEvidence': report, 'items': resources}, check)
    print(f'{len(accepted)} complete clothing designs, {len(pending)} need new direction artwork')
    for item in pending:
        print(item['itemId'], item['reason'])
    if not accepted:
        raise ValueError('No original clothing passed its native silhouette checks')
    return manifest, pinned, raw_files, resources


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    args = parser.parse_args()
    output = build(args.check)
    if args.fixture:
        WORLD['exercise'](*output, args.check)
