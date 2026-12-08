"""Build and rehearse the original Pet25904 banks under their registered envelopes."""

import argparse
import json
from pathlib import Path
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
STAGE = runpy.run_path(str(HERE.parent / 'spring-native-pet-growth-bronze-crab-v1/stage.py'))
ROOT = STAGE['ROOT']
IO, CODEC, WORLD, FIRST, AUDIT = (STAGE[key] for key in ('IO', 'CODEC', 'WORLD', 'FIRST', 'AUDIT'))
READER = CODEC['inspect_native'].__globals__['reader']
PAIRS = runpy.run_path(str(ROOT / 'scripts/native-legacy-pet-growth-envelope.py'))['PAIRS']
ATLAS = runpy.run_path(str(HERE.parent / 'spring-native-pet-growth-pine-lantern-v1/repose.py'))
WARP = runpy.run_path(str(HERE.parent / 'spring-native-pet-growth-amber-owl-v1/warp_pose.py'))
FOX = HERE.parent / 'spring-native-pet-growth-vermilion-fox-v1/overlay/manifest.json'
CELLS = {
    (107, 'south'): (0, 0, 470, 470),
    (107, 'east'): (470, 0, 1040, 470),
    (107, 'north'): (1040, 0, 1536, 470),
    (108, 'south'): (0, 470, 470, 1024),
    (108, 'east'): (470, 470, 1040, 1024),
    (108, 'north'): (1040, 470, 1536, 1024),
}
SWIM = (-5, 8, 16, 4, -10, -16)


def poses():
    art = WARP['painted_cells'](lambda cells: ATLAS['atlas'](HERE / 'master.png', cells), CELLS, True)
    ease = WARP['ease']

    def draw(model, facing, phase, moving):
        scale = (1 if moving else .55) * (1 if model == 108 else .81)
        stroke = SWIM[phase] * scale
        lag = SWIM[(phase - 1) % 6] * scale
        side = facing == 'east'

        def field(x, y):
            rim = ease((abs(x - .50) - .21) / .27)
            fin = rim * ease((y - .34) / .25) * ease((1.05 - y) / .31)
            tail = ease((.39 - x) / .35) if side else (
                ease((y - .70) / .28) * ease((.28 - abs(x - .50)) / .25))
            flap = lag if x > .5 and not side else stroke
            return fin * flap * (x - .5) + tail * lag * .64, fin * flap - tail * lag * .82

        return WARP['remap'](art[model, facing], field)

    return draw


def bounds(points):
    xs, ys = zip(*points)
    return min(xs), min(ys), max(xs) + 1, max(ys) + 1


def stock_geometry(source):
    pixels = source.load()
    shadow = Image.new('L', source.size)
    shadow.putdata([a if r == g == b == 0 and a in (51, 77) else 0
                    for r, g, b, a in source.get_flattened_data()])
    eligible = {(x, y) for y in range(source.height) for x in range(source.width)
                if pixels[x, y][3] >= 20 and pixels[x, y][:3] != (0, 0, 0)}
    clusters = []
    while eligible:
        cluster = [eligible.pop()]
        for x, y in cluster:
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    point = (x + dx, y + dy)
                    if point in eligible:
                        eligible.remove(point)
                        cluster.append(point)
        clusters.append(cluster)
    largest = max(clusters, key=len)
    solid = bounds([(x, y) for x, y in largest if pixels[x, y][3] >= 136])
    beads = sorted(bounds(c) for c in clusters if c is not largest and len(c) >= 7)
    if not shadow.getbbox() or not beads:
        raise ValueError('A floating pet frame lost its shadow or detached water bead positions')
    return solid, shadow, beads


def paint_cell(drawing, original, geometry):
    body, shadow, bubbles = geometry
    composed = Image.new('RGBA', original.size, (24, 52, 48, 0))
    composed.putalpha(shadow)
    layer = Image.new('RGBA', original.size)
    marker = ImageDraw.Draw(layer)
    for left, top, right, bottom in bubbles:
        marker.ellipse((left, top, right - 1, bottom - 1), fill=(116, 208, 179, 32),
                       outline=(177, 237, 205, 110))
        marker.point((left + (right - left) // 3, top + 1), fill=(255, 242, 187, 132))
    composed.alpha_composite(layer)
    left, top, right, bottom = body
    painted = STAGE['sized'](STAGE['trim'](drawing), right - left, bottom - top)
    composed.alpha_composite(painted, (left, top))
    return composed


def render(model, action, original, metadata, draw):
    frames = metadata['frames']
    originals = [CODEC['decode_native_frame'](original, frame) for frame in frames]
    aliases = FIRST['aliases'](originals)
    geometries = [stock_geometry(cel) for cel in originals]
    directions = STAGE['DIRECTIONS']
    painted = {}
    for index, cel in enumerate(originals):
        facing = directions[index // 6]
        if aliases[index] < index:
            painted[index] = painted[aliases[index]]
        elif facing == 'west' and cel.tobytes() == ImageOps.mirror(originals[index - 12]).tobytes():
            painted[index] = ImageOps.mirror(painted[index - 12])
        else:
            artwork = draw(model, 'east' if facing == 'west' else facing, index % 6, action == 'walk')
            painted[index] = paint_cell(ImageOps.mirror(artwork) if facing == 'west' else artwork,
                                        cel, geometries[index])
    prefix = original[:metadata['parsedByteLength']]
    replacement, decoded, images = CODEC['replace_frames'](prefix, painted)
    if FIRST['aliases']([im for _, im in images]) != aliases:
        raise ValueError(f'Model {model} {action} changed native repeated positions')
    if IO['framing'](prefix, frames) != IO['framing'](replacement, decoded['frames']):
        raise ValueError(f'Model {model} {action} changed native nonpixel frame data')
    return replacement, originals, images, aliases, geometries


def write_bank(model, action, native, raw, fox, archive, draw, check):
    pair = PAIRS[native]
    sibling = fox[pair.sibling]
    metadata, _ = READER.inspect_dimg(raw, reference_only_version65537_suffix=True, metadata_only=True)
    source_sibling = archive.read(AUDIT['PREFIX'] + pair.sibling)
    authored_sibling = (ROOT / sibling['file']).read_bytes()
    cut = pair.split
    if (metadata['parsedByteLength'] != cut or len(raw) != len(source_sibling)
            or raw[cut:] != source_sibling[cut:] or IO['digest'](source_sibling) != pair.sibling_sha
            or IO['digest'](authored_sibling) != pair.installed_sibling_sha):
        raise ValueError(f'{native}: frozen stock or authored sibling changed')
    prefix, source_frames, images, aliases, geometries = render(model, action, raw, metadata, draw)
    replacement = prefix + authored_sibling[cut:]
    destination = HERE / str(model) / action
    contact = Image.new('RGB', (672, 460), '#304b3d')
    labels = ImageDraw.Draw(contact)
    frame_records, geometry = [], []
    for frame, image in images:
        index = frame['index']
        body, shadow, bubbles = geometries[index]
        solid = STAGE['primary_bbox'](image)
        if (not solid or any(solid[i] < body[i] for i in range(2))
                or any(solid[i] > body[i] for i in range(2, 4))
                or image.tobytes() == source_frames[index].tobytes()
                or image.getchannel('A').getextrema() != (0, 255)):
            raise ValueError(f'{native} {index}: missing or out-of-window original silhouette')
        shadow_region = shadow.getbbox()
        frame_records.append({'index': index, **IO['png_write'](destination / f'{index:02}.png', image, check)})
        facing = STAGE['DIRECTIONS'][index // 6]
        geometry.append({'index': index, 'direction': facing, 'nativeRepeatOf': aliases[index],
                         'sourceBodyBounds': body, 'replacementBodyBounds': solid,
                         'shadowBounds': shadow_region, 'waterBeadBounds': bubbles,
                         'nativeFrameOffset': frame['frameOffset']})
        board = Image.new('RGBA', (100, 100), '#446754')
        board.alpha_composite(image, tuple(frame['frameOffset']))
        x, y = index % 6 * 112, index // 6 * 115
        contact.paste(board, (x + 4, y + 13))
        labels.text((x + 5, y + 2), f'{model} {facing} {index:02}', fill='#fff1d8')
    opening = {'nativePath': native, 'sourceSha256': IO['digest'](raw), 'sourcePacked': False, 'sourceLoose': True}
    item = {**opening, **IO['write'](destination / Path(native).name, replacement, check),
            'frames': frame_records, 'contact': IO['png_write'](destination / 'contact.png', contact, check),
            'legacyPetSibling': {key: sibling[key] for key in ('nativePath', 'file', 'sha256')}}
    proof = {'nativePath': native, 'frames': geometry, 'compoundSuffix': {
        'sourceSpliceOffset': cut, 'suffixByteCount': len(raw) - cut,
        'sourceSiblingNativePath': pair.sibling, 'sourceSiblingSliceSha256': IO['digest'](raw[cut:]),
        'authoredSiblingSliceSha256': IO['digest'](authored_sibling[cut:]),
        'authoredSliceSha256': IO['digest'](replacement[cut:]),
    }}
    return item, {**opening, 'metadata': metadata}, proof, authored_sibling


def exercise(manifest, record, originals, prior, items, check):
    sentinel = b'Pet art fixture data; never executed'
    with TemporaryDirectory(prefix='linghu-glazed-tide-kun-') as directory:
        client = Path(directory)
        (client / 'Client.exe').write_bytes(sentinel)
        for native, data in (originals | prior).items():
            path = client / native
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        command = [sys.executable, '-B', 'scripts/install-native-ui.py', '--client-root', str(client),
                   '--manifest', str(manifest)]

        def invoke(mode):
            reports = subprocess.check_output([*command, mode], cwd=ROOT).splitlines()
            return json.loads(reports[-1])

        applied = invoke('--apply')
        before = {native: IO['digest']((client / native).read_bytes()) for native in originals}
        repeat = invoke('--apply')
        after = {native: IO['digest']((client / native).read_bytes()) for native in originals}
        restored = invoke('--restore')
        pins = {name: IO['digest'](data) for name, data in prior.items()}
        if (not applied['applied'] or applied['pinnedNativeDependencies'] != pins
                or not repeat['alreadyInstalled'] or restored['restoredFiles'] != len(originals)
                or before != after or after != {item['nativePath']: item['sha256'] for item in items}
                or any((client / path).read_bytes() != data for path, data in (originals | prior).items())
                or (client / 'Client.exe').read_bytes() != sentinel):
            raise ValueError('Pinned sibling fixture failed installation, repeat, or restoration')
    IO['json_write'](manifest.parent / 'fixture-receipt.json', {'manifest': record,
        'installedSha256ByPath': after, 'pinnedSiblingSha256ByPath': pins,
        'applyRepeatAndRestoreVerified': True, 'nativeRuntimeVerified': False}, check)


def build(check):
    fox = {item['nativePath']: item for item in IO['read'](FOX)['items']}
    generated = IO['read'](HERE / 'generation.json')
    draw = poses()
    items, input_banks, plans, originals, prior = [], [], [], {}, {}
    with ZipFile(WORLD['SHARED']['ARCHIVE']) as archive:
        config = AUDIT['levels'](AUDIT['audited_inputs'](archive)['config/PetCfg.ini'])
        if config[25904] != {1: 100, 4: 107, 7: 108}:
            raise ValueError('Fixed Pet25904 levels changed')
        for model in (107, 108):
            for action in ('stand', 'walk'):
                native = f'object/pet/pet{model}_{action}.img'
                raw = archive.read(AUDIT['PREFIX'] + native)
                item, source, proof, prerequisite = write_bank(model, action, native, raw, fox, archive, draw, check)
                items.append(item)
                input_banks.append(source)
                plans.append(proof)
                originals[native] = raw
                prior[PAIRS[native].sibling] = prerequisite
    overlay = HERE / 'overlay'
    fixed = IO['read'](ROOT / 'references/qqtang-item-data/catalog.json')['sourceArchiveSha256']
    source = IO['json_write'](overlay / 'source-contract.json',
        {'schemaVersion': 1, 'sourceArchiveSha256': fixed, 'items': input_banks}, check)
    proof = IO['json_write'](overlay / 'art-evidence.json', {'schemaVersion': 1,
        'originalConcept': 'Glazed Tide Kun', 'registeredPetTypes': {25904: config[25904]},
        'fixedConfiguration': AUDIT['PINS'], 'actualOriginalStyleReferences': generated['references'],
        'imageGeneration': IO['record'](HERE / 'generation.json'),
        'replacementFrames': plans, 'nativeRuntimeVerified': False}, check)
    manifest = overlay / 'manifest.json'
    record = IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': 'Original Glazed Tide Kun for Pet25904',
        'sourceContract': source, 'artEvidence': proof, 'items': items}, check)
    exercise(manifest, record, originals, prior, items, check)
    print(f"Glazed Tide Kun: four banks, 96 native frames, four pinned sibling slices. {record['sha256']}")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    build(parser.parse_args().check)
