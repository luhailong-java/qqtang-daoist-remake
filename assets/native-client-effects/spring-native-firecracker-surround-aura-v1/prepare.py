"""Register the original firecracker aura on the native loose stand and walk tracks."""

import argparse
from collections import defaultdict
from configparser import ConfigParser
import json
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REF = ROOT / '.artifacts/reference-inputs'
ARCHIVE = REF / 'QQTang-Local-v1.3.4.zip'
PREFIX = 'QQTang-Local/runtime/client-patched/'
NATIVE = ('object/ear/ear4_stand.img', 'object/ear/ear4_walk.img')
Z_PATH = 'object/player/player_z.ini'
ART = ('orbit', 'frontal')
ALIAS = ((0,), (1,), (2,), (3,), (4,), (5,), (6, 12, 18), (7, 13), (8, 14),
         (9, 15), (10, 16), (11, 17), (19,), (20,), (21,), (22,), (23,))
SOURCE_SHA = 'a3ef8f9a6a2d7d102b6798ad31ab8ef17bff5d76dd135ae21926aa69695fd71b'
Z_ORDER = {'up': 85, 'down': 95, 'left': 90, 'right': 90}
IO = runpy.run_path(str(ROOT / 'assets/maps/spring-native-tutorial-bun-completion-v1/standing/native_frame_codec.py'))
SHARED = runpy.run_path(str(HERE.parent / 'spring-native-qi-and-scythe-v1/prepare.py'))
CODEC = IO['NATIVE']
digest, record, read = IO['digest'], IO['record'], IO['read']
write, json_write, png_write = IO['write'], IO['json_write'], IO['png_write']


def stock():
    catalog_path = ROOT / 'references/qqtang-item-data/catalog.json'
    catalog = read(catalog_path)
    item, = (row for row in catalog['items'] if row['item_id'] == 1007)
    if (item['category'], item['resource_id']) != ('ear', 4):
        raise ValueError('Registered adornment no longer points to ear4')
    with ZipFile(ARCHIVE) as archive:
        if digest(archive.read(catalog['sourceMember'])) != catalog['sourceMemberSha256']:
            raise ValueError('Pinned item registry changed')
        exe = archive.read(PREFIX + 'Client.exe')
        layer_file = archive.read(PREFIX + Z_PATH)
        raws = [archive.read(PREFIX + name) for name in NATIVE]
    if b'../object/ear/ear' not in exe or raws[0] != raws[1] or digest(raws[0]) != SOURCE_SHA:
        raise ValueError('Pinned ear dispatch or genuine state alias changed')
    layer_ini = ConfigParser(strict=False)
    layer_ini.read_string(layer_file.decode('gb18030'))
    for state in ('stand', 'walk'):
        if {direction: layer_ini.getint(state, f'ear_z_{direction}') for direction in Z_ORDER} != Z_ORDER:
            raise ValueError(f'Native {state} adornment layers changed')
    binding = {'catalog': record(catalog_path), 'catalogSourceMember': catalog['sourceMember'],
               'catalogSourceMemberSha256': catalog['sourceMemberSha256'], 'registeredItem': item,
               'nativeClientMember': PREFIX + 'Client.exe', 'nativeClientSha256': digest(exe),
               'nativePathPrefix': '../object/ear/ear', 'nativeLayerMember': PREFIX + Z_PATH,
               'nativeLayerSha256': digest(layer_file), 'standAndWalkEarLayers': Z_ORDER,
               'nativeRuntimeVerified': False}
    return raws[0], binding


def frame_aliases(images):
    matches = defaultdict(list)
    for index, image in enumerate(images):
        matches[digest(image.tobytes())].append(index)
    return tuple(tuple(group) for group in matches.values())


def validate_aliases(images):
    if frame_aliases(images) != ALIAS:
        raise ValueError('The 17 distinct raster groups changed')
    for index in range(6):
        if ImageOps.mirror(images[index]).tobytes() != images[index + 6].tobytes():
            raise ValueError(f'Exact side mirror failed at phase {index}')


def load_tiles(family):
    master_path = HERE / f'{family}-master.png'
    receipt_path = HERE / f'{family}-generation.json'
    image = IO['load_image'](master_path)
    receipt = read(receipt_path)
    if (receipt['nativeTool'] != 'image_gen__imagegen' or not receipt['resultId']
            or receipt['transparentBackground'] is not True or receipt['master'] != record(master_path)):
        raise ValueError(f'Actual generation receipt is absent or changed for {family}')
    for field in ('prompt', 'references'):
        entries = receipt[field] if isinstance(receipt[field], list) else (receipt[field],)
        for entry in entries:
            if digest((ROOT / entry['file']).read_bytes()) != entry['sha256']:
                raise ValueError(f'Sent generation input changed: {entry["file"]}')
    tiles = []
    # The orbit master has a broad white matte with real intermediate alpha. Recover its tightly
    # painted gold and red marks before RGBa downsampling. The frontal gutters are already clear.
    matte_floor, full_alpha = (211, 248) if family == 'orbit' else (16, 248)
    alpha_lut = [round(min(1, max(0, (level - matte_floor) / (full_alpha - matte_floor))) * 255)
                 for level in range(256)]
    for index in range(6):
        row, col = divmod(index, 3)
        cell = [col * image.width // 3, row * image.height // 2,
                (col + 1) * image.width // 3, (row + 1) * image.height // 2]
        tile = image.crop(cell)
        tile.putalpha(tile.getchannel('A').point(alpha_lut))
        mask = tile.getchannel('A').point(lambda value: 255 if value >= 24 else 0)
        bounds = mask.getbbox()
        if not bounds or bounds[0] < 4 or bounds[1] < 4 or bounds[2] > tile.width - 4 or bounds[3] > tile.height - 4:
            raise ValueError(f'Authored aura crosses a cell gutter: {family} {index}')
        tiles.append((tile.crop(bounds), {'masterCell': index, 'masterCellRect': cell, 'cellAlpha24Rect': list(bounds)}))
    return tiles, {'family': family, 'master': record(master_path), 'generation': record(receipt_path),
                   'matteFloor': matte_floor, 'alphaFullyVisibleAt': full_alpha}


def paint(tile, original, shared_ring=None):
    alpha = original.getchannel('A')
    left, top, right, bottom = IO['alpha'](original, 32)['bounds']
    aperture = (left, top, right, bottom)
    size = (right - left, bottom - top)
    art = tile.convert('RGBa').resize(size, Image.Resampling.LANCZOS).convert('RGBA')
    if shared_ring is not None:
        # Both views wear the same firecracker and gold brace. Retain the orbit ring, and composite
        # the vermilion and bright orange brush marks from the separately authored frontal atlas.
        accent_alpha = []
        for red, green, blue, opacity in art.get_flattened_data():
            warmth = min(1, max(0, (red - green - 26) / 62))
            saturation = min(1, max(0, (red - blue - 35) / 65))
            accent_alpha.append(round(opacity * warmth * saturation))
        art.putalpha(Image.frombytes('L', size, bytes(accent_alpha)))
        backing = shared_ring.convert('RGBa').resize(size, Image.Resampling.LANCZOS).convert('RGBA')
        backing.alpha_composite(art)
        art = backing
    core = Image.new('RGBA', original.size)
    core.paste(art, aperture)
    # Native inputs describe overall visibility only. There is no sampled native raster in the output.
    return SHARED['fit_opacity'](core, alpha, (37, 24, 20), qi_hand=True), list(aperture)


def preview(frames, actor=False):
    tiles = (140, 126)
    board = Image.new('RGBA', (tiles[0] * 6, tiles[1] * 4), '#2c463a')
    draw = ImageDraw.Draw(board)
    if actor:
        standing = ROOT / 'assets/native-client-characters/player-pilot-v1/native-transformation-standing-second-v1'
        track, = (track for track in read(standing / 'art-evidence.json')['tracks'] if track['avatarRoleId'] == 44)
        bear = [(IO['load_image'](standing / '44' / f'stand-{view:02}.png'), pose['offsetXY'])
                for view, pose in enumerate(track['frames'])]
    for index, (frame, image) in enumerate(frames):
        view, phase = divmod(index, 6)
        x, y = phase * tiles[0], view * tiles[1]
        draw.rectangle((x + 2, y + 2, x + tiles[0] - 3, y + tiles[1] - 3), fill='#405b4a')
        draw.text((x + 9, y + 6), f'{view + 1} / {phase + 1}', fill='#e4d7aa')
        if actor:
            # Use aura over body for the 1× readability check, including the views drawn behind in game.
            sprite, (body_x, body_y) = bear[view]
            board.alpha_composite(sprite, (x + 20 + body_x, y + 18 + body_y))
        aura_x, aura_y = frame['frameOffset']
        board.alpha_composite(image, (x + 20 + aura_x, y + 18 + aura_y))
    return board


def build(check):
    raw, binding = stock()
    metadata, _ = CODEC['inspect_native'](raw, metadata_only=True)
    frames = metadata['frames']
    if ((metadata['directions'], metadata['frameCount'], metadata['declaredCanvas']) != (4, 24, [100, 100])
            or any(f['empty'] or f['pixelMode'] != 3 or not 48 <= f['width'] <= 59
                   or not 61 <= f['height'] <= 67 for f in frames)):
        raise ValueError('Unexpected original canvas, crop window, or pixel format')
    originals = [CODEC['decode_native_frame'](raw, frame) for frame in frames]
    validate_aliases(originals)
    tiles, generations = dict(), []
    for family in ART:
        tiles[family], generation = load_tiles(family)
        generations.append(generation)
    arts, placements = {}, {}
    for index, family, cell in [(index, 'orbit', index - 6) for index in range(6, 12)] + [
            (index, 'frontal', index - 18) for index in range(19, 24)]:
        tile, placement = tiles[family][cell]
        shared_ring = tiles['orbit'][cell][0] if family == 'frontal' else None
        arts[index], aperture = paint(tile, originals[index], shared_ring)
        placements[index] = {**placement, 'atlas': family, 'mappedVisibleBounds': aperture}
        if shared_ring is not None:
            placements[index]['sharedRingCell'] = cell
    for index in range(6):
        arts[index] = ImageOps.mirror(arts[index + 6])
        placements[index] = {'mirroredFrame': index + 6}
        arts[index + 12] = arts[index + 6]
        placements[index + 12] = {'samePaintedFrame': index + 6}
    arts[18] = arts[6]
    placements[18] = {'samePaintedFrame': 6}
    replacement, installed, decoded = CODEC['replace_frames'](raw, arts)
    if (IO['framing'](raw, frames) != IO['framing'](replacement, installed['frames'])
            or len(raw) != len(replacement) or raw == replacement):
        raise ValueError('Framing or replacement bytes do not preserve the source contract')
    validate_aliases([image for _, image in decoded])
    frame_items, frames_proof = [], []
    for index, ((frame, image), original) in enumerate(zip(decoded, originals, strict=True)):
        old_alpha = {str(level): IO['alpha'](original, level) for level in (1, 8, 32)}
        new_alpha = {str(level): IO['alpha'](image, level) for level in (1, 8, 32)}
        if (image.tobytes() == original.tobytes() or old_alpha != new_alpha
                or original.getchannel('A').histogram() != image.getchannel('A').histogram()):
            raise ValueError(f'Frame {index} failed original paint or visibility change check: {old_alpha} {new_alpha}')
        frame_items.append({'index': index, **png_write(HERE / 'frames' / f'frame-{index:02}.png', image, check)})
        frames_proof.append({'index': index, 'nativeOffset': frame['frameOffset'], 'nativeVisible': old_alpha,
                             'installedVisible': new_alpha, 'opacityHistogramEqual': True, **placements[index]})
    img = write(HERE / 'ear4.img', replacement, check)
    contact = png_write(HERE / 'native-contact.png', preview(decoded), check)
    composite = png_write(HERE / 'native-actor-readability.png', preview(decoded, actor=True), check)
    evidence = {'schemaVersion': 1, 'binding': binding, 'generated': generations, 'frameEvidence': frames_proof,
                'rasterAliasGroups': [list(group) for group in ALIAS], 'sideMirrorPairs': [[i, i+6] for i in range(6)],
                'nativeFramingEqual': True, 'contact': contact, 'readabilityPreview': composite}
    source = {'sourceSha256': SOURCE_SHA, 'sourcePacked': False, 'sourceLoose': True}
    contracts = [{'nativePath': name, **source, 'sourceMember': PREFIX + name, 'metadata': metadata} for name in NATIVE]
    items = [{'nativePath': name, **source, **img, 'frames': frame_items} for name in NATIVE]
    return items, contracts, json_write(HERE / 'art-evidence.json', evidence, check)


def verify_index(base):
    index = base / 'object.idx'
    package = base / 'object.pkg'
    objects = CODEC['reader'].parse_index(index.read_bytes(), package.stat().st_size)['entries']
    by_path = {entry['path'].replace('\\', '/').casefold() for entry in objects}
    if by_path.intersection(NATIVE):
        raise ValueError('A packed entry shadows the proven loose ear4 tracks')
    return {'indexSha256': digest(index.read_bytes()), 'objectEntries': len(by_path), 'looseTracksAbsentFromPack': True}


def installer(client, manifest, *options):
    command = [sys.executable, '-B', str(ROOT / 'scripts/install-native-ui.py'), '--client-root', str(client),
               '--manifest', str(manifest), *options]
    result = subprocess.run(command, cwd=ROOT, encoding='utf-8', capture_output=True)
    if result.returncode:
        raise ValueError(result.stdout + result.stderr)
    return json.loads(result.stdout.splitlines()[-1])


def fixture(base, manifest, items, check):
    with tempfile.TemporaryDirectory(prefix='ear4-', dir=REF.parent) as root, ZipFile(ARCHIVE) as archive:
        client = Path(root)
        for name in ('Client.exe', Z_PATH, *NATIVE):
            file = client / name
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_bytes(archive.read(PREFIX + name))
        before = {name: digest((client / name).read_bytes()) for name in ('Client.exe', Z_PATH, *NATIVE)}
        dry = installer(client, manifest)
        apply = installer(client, manifest, '--apply')
        again = installer(client, manifest, '--apply')
        if dry['patchedLooseResources'] != 2 or apply['patchedPackedResources'] != 0 or again != {
                'alreadyInstalled': True, 'nativeResources': 2}:
            raise ValueError('Dry run, two-track install, or idempotent retry failed')
        for item in items:
            if digest((client / item['nativePath']).read_bytes()) != item['sha256']:
                raise ValueError('Installed loose fixture failed readback')
        restore = installer(client, manifest, '--restore')
        after = {name: digest((client / name).read_bytes()) for name in before}
        if restore['restoredFiles'] != 2 or before != after or (client / 'data').exists():
            raise ValueError('Loose fixture restore did not retain the complete starting client')
    result = {'schemaVersion': 1, 'nativeRuntimeVerified': False, 'dryRunLoose': 2, 'appliedLoose': 2,
              'appliedPacked': 0, 'idempotentRetry': True, 'restoredResources': 2,
              'allFixtureFilesRestored': before == after, 'stockFiles': before,
              'replacementFiles': {item['nativePath']: item['sha256'] for item in items}, 'packProbe': verify_index(base)}
    json_write(manifest.parent / 'fixture.json', result, check)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-data', type=Path, default=REF)
    parser.add_argument('--overlay', choices=('firecracker-surround-fixture-v1', 'firecracker-surround-live-v1'),
                        default='firecracker-surround-fixture-v1')
    parser.add_argument('--verify-client', type=Path)
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    items, contracts, evidence = build(args.check)
    base = verify_index(args.base_data)
    directory = HERE / args.overlay
    source = json_write(directory / 'source-contract.json', {'schemaVersion': 1, 'sourceArchive': ARCHIVE.name,
                        'originalPackProbe': base, 'items': contracts}, args.check)
    manifest = directory / 'manifest.json'
    json_write(manifest, {'schemaVersion': 1, 'purpose': 'Original firecracker aura on native loose stand and walk',
               'sourceContract': source, 'artEvidence': evidence, 'items': items}, args.check)
    if args.fixture:
        fixture(args.base_data, manifest, items, args.check)
    if args.verify_client:
        verify_index(args.verify_client / 'data')
        validation = installer(args.verify_client, manifest)
        if validation.get('nativeResources') != 2:
            raise ValueError('Client did not validate both aura tracks')
    print('Verified two native loose firecracker aura tracks, four views, and 24 frames per state')


if __name__ == '__main__':
    main()
