"""Fit two side straps within the original travel backpack pixel windows."""

import argparse
from collections import defaultdict
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageDraw


HERE = Path(__file__).resolve().parent
AUDIT = runpy.run_path(str(HERE / 'prepare.py'))
BODY, IO, CODEC = (AUDIT[key] for key in ('BODY', 'IO', 'NATIVE'))
TARGETS = {1330, 1331}
SCALE = 6


def solid_mask(layers, names, threshold=128):
    combined = Image.new('L', (100, 100))
    for name in names:
        combined = ImageChops.lighter(combined, AUDIT['mask'](*layers[name], threshold))
    return combined


def pairs_by_canonical(item):
    members = defaultdict(list)
    for frame in item['frames']:
        members[frame['canonical']].append(frame['index'])
    return {right: (left, members[right], members[left]) for right, left in item['sourceMirroredPairs']}


def constraints(actor, frames, indices):
    inputs = []
    for index in indices:
        for action in ('stand', 'walk'):
            slot = index // 6 if action == 'stand' else index
            stack = {key: actor[key, action]['active'][slot] for key in AUDIT['STACK']['LAYERS']}
            inputs.append(({key: solid_mask(stack, names) for key, names in (
                ('torso', AUDIT['TORSO']), ('head', ('head', 'hair', 'face', 'mouth')))},
                tuple(frames[index]['frameOffset']), index >= 12))
    return inputs


def distance_for_all(image, inputs):
    length, extra_head = [], []
    for masks, offset, flip in inputs:
        part = image.transpose(Image.Transpose.FLIP_LEFT_RIGHT) if flip else image
        considered = AUDIT['mask'](part, offset, 128)
        length.append(AUDIT['distance'](considered, masks['torso']))
        extra_head.append(AUDIT['overlap'](considered, masks['head']))
    return max(length), max(extra_head), sum(length)


def material(image, x, y):
    pixels = [image.getpixel((column, row)) for column in range(max(0, x - 3), x + 1)
              for row in range(max(0, y - 1), min(y + 2, image.height))]
    opaque = [pixel[:3] for pixel in pixels if pixel[-1] >= 160]
    opaque.sort(key=sum)
    return opaque[len(opaque) // 2]


def silhouette_hook(image, x, y, end, curve):
    scale = SCALE
    plane = Image.new('RGBa', (image.width * scale, image.height * scale))
    base = material(image, x, y)
    outline = tuple(round(v * 0.56) for v in base)
    fabric = tuple(round(v * 0.81) for v in base)
    line = [(round(px * scale), round(py * scale))
            for px, py in ((x - .25, y + .45), ((x + end) / 2, y + .65), (end + .58, y + curve))]
    brush = ImageDraw.Draw(plane)
    brush.line(line, fill=(*outline, 255), width=round(2.15 * scale))
    brush.line([(px, py - 2) for px, py in line], fill=(*fabric, 255), width=round(1.12 * scale))
    patch = plane.resize(image.size, Image.Resampling.LANCZOS).convert('RGBA')
    patch.alpha_composite(image)
    return patch


def fit_anchor(image, frame, checks):
    original = distance_for_all(image, checks)
    if original[0] <= 1:
        return image, {'before': original, 'after': original, 'changed': False}
    alpha = image.getchannel('A')
    before_coverage = IO['alpha'](image, 32)['visiblePixels']
    options = []
    for y in range(max(1, 62 - frame['frameOffset'][1]), min(image.height - 2, 74 - frame['frameOffset'][1])):
        edge = next((x for x in range(image.width - 1, 0, -1) if alpha.getpixel((x, y)) >= 160), None)
        if edge is None:
            continue
        for end in range(max(edge + 1, image.width - 3), image.width):
            if end - edge > 7:
                continue
            for curve in (0, 1, 2):
                candidate = silhouette_hook(image, edge, y, end, curve)
                change = IO['alpha'](candidate, 32)['visiblePixels'] - before_coverage
                if not 0 <= change <= max(14, round(before_coverage * .025)):
                    continue
                after = distance_for_all(candidate, checks)
                if after[0] <= 1 and after[1] <= original[1]:
                    options.append(((change, after[2], end - edge, curve), candidate, after, (edge, y, end, curve)))
    if not options:
        raise ValueError(f'No bounded connected strap at canonical slot {frame["index"]}; started at {original}')
    _, candidate, after, stroke = min(options, key=lambda row: row[0])
    return candidate, {'before': original, 'after': after, 'changed': True, 'paintedStroke': stroke}


def compile_bag(item, actor, manifest, check):
    stand, walk = [manifest[path] for path in item['nativePaths']]
    raw = BODY['COMPOSITE']['checked_file'](stand).read_bytes()
    if stand['sha256'] != walk['sha256']:
        raise ValueError('Expected single shared installed art file for a stand/walk item')
    template_metadata, _ = CODEC['inspect_native'](raw, metadata_only=True)
    images, frames = BODY['read_frames'](raw)
    replacements = dict(enumerate(images))
    attachment = []
    for right, (left, right_frames, left_frames) in pairs_by_canonical(item).items():
        profile, notes = fit_anchor(images[right], frames[right], constraints(actor, frames, right_frames + left_frames))
        attachment.append({'rightSlots': right_frames, 'leftSlots': left_frames, **notes})
        for index in right_frames:
            replacements[index] = profile
        for index in left_frames:
            replacements[index] = profile.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    updated, _, decoded = CODEC['replace_frames'](raw, replacements)
    actual, output_frames = BODY['read_frames'](updated)
    if IO['framing'](updated, output_frames) != IO['framing'](raw, frames):
        raise ValueError('Existing signed offsets, slice headers or non-pixel bytes changed')
    seen, resolved = {}, []
    for row, (spec, pixel) in zip(item['frames'], decoded, strict=True):
        index = spec['index']
        canonical = seen.setdefault(IO['digest'](pixel.tobytes()), index)
        if canonical != row['canonical'] or actual[index].tobytes() != pixel.tobytes():
            raise ValueError(f'Lost a native alias or changed decoded bytes at {index}')
        if index // 6 in (1, 3) and pixel.tobytes() != images[index].tobytes():
            raise ValueError(f'An untouched front/back pose changed at {index}')
        file = HERE / 'fit' / str(item['itemId']) / f'frame-{index:02}.png'
        resolved.append({'index': index, **IO['png_write'](file, pixel, check)})
    image_file = HERE / 'fit' / str(item['itemId']) / f'npack{item["resourceId"]}.img'
    image_record = IO['write'](image_file, updated, check)
    resources = [{'nativePath': path, 'sourceSha256': stand['sha256'], 'sourceLoose': True,
                  'sourcePacked': False, **image_record, 'frames': resolved} for path in item['nativePaths']]
    return resources, attachment, template_metadata, updated


def verify_readability(before, after):
    for past, present in zip(before, after, strict=True):
        if past['backpackSlot'] != present['backpackSlot'] or past['action'] != present['action']:
            raise ValueError('Mismatched original and corrected equipment frame')
        for key in ('alpha32', 'alpha128'):
            old, new = past['active'][key], present['active'][key]
            if new['headCoveredByBackpackPixels'] > old['headCoveredByBackpackPixels']:
                raise ValueError(f'The fitted fastener adds head occlusion at {present["backpackSlot"]}')
            if old['torsoVisiblePixels'] - new['torsoVisiblePixels'] > 9:
                raise ValueError(f'The fitted fastener obscures the outfit read at {present["backpackSlot"]}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--client', required=True, type=Path)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    package = (AUDIT['REF'] / 'object.pkg').read_bytes()
    index = BODY['indexed_paths']((AUDIT['REF'] / 'object.idx').read_bytes(), len(package))
    actor, _ = AUDIT['actor_layers'](args.client, (index, package))
    manifest = IO['read'](AUDIT['BAG_ART'])
    source = IO['read'](BODY['COMPOSITE']['checked_file'](manifest['sourceGeometry']))
    current = {item['nativePath']: item for item in manifest['items']}
    outputs, sources, proof, preview = [], [], [], []
    with ZipFile(BODY['ARCHIVE']) as archive:
        prior = IO['read'](HERE / 'travel-anchor-evidence.json')
        order = prior['layerOrder']
        prior_items = {row['itemId']: row for row in prior['items']}
        for item in source['items']:
            if item['itemId'] not in TARGETS:
                continue
            resources, notes, metadata, content = compile_bag(item, actor, current, args.check)
            active = AUDIT['checked_dimg'](content, 24)
            bound = {a: {'stock': AUDIT['checked_dimg'](archive.read(BODY['PREFIX'] + path), 24), 'active': active}
                     for a, path in zip(('stand', 'walk'), item['nativePaths'], strict=True)}
            checks, gallery = AUDIT['replay'](actor, bound, order)
            audit = AUDIT['summary'](checks)
            if audit['active']['alpha128']['detachedSidePositions']:
                raise ValueError(f'A solid-alpha side pose remains detached for {item["itemId"]}')
            verify_readability(prior_items[item['itemId']]['poses'], checks)
            outputs.extend(resources)
            for row in resources:
                source_row = {key: row[key] for key in ('nativePath', 'sourceSha256', 'sourcePacked', 'sourceLoose')}
                sources.append({**source_row, 'metadata': metadata})
            proof.append({'itemId': item['itemId'], 'fit': notes, 'poses': checks, 'summary': audit})
            preview.append((item['itemId'], gallery))
    plate = IO['png_write'](HERE / 'corrected-side-attachment-review.png', AUDIT['contact_sheet'](preview), args.check)
    evidence = IO['json_write'](HERE / 'fit-evidence.json', {'items': proof, 'preview': plate}, args.check)
    contract = IO['json_write'](HERE / 'fit-source-contract.json', {
        'schemaVersion': 1, 'sourceArchiveSha256': CODEC['reader'].ARCHIVE_SHA256,
        'sourceArtManifest': IO['record'](AUDIT['BAG_ART']), 'items': sources}, args.check)
    IO['json_write'](HERE / 'fit-manifest.json', {'schemaVersion': 1, 'runtimeVerified': False,
                    'sourceContract': contract, 'evidence': evidence, 'items': outputs}, args.check)
    print('Two corrected travel backpacks, four native paths, 96 equipped positions at solid contact.')


if __name__ == '__main__':
    main()
