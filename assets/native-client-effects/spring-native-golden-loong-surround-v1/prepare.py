"""Build and verify the original golden loong adornment on two loose native state paths."""

import argparse
import json
from math import exp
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
NATIVE = ('object/ear/ear8_stand.img', 'object/ear/ear8_walk.img')
LAYER = 'object/player/player_z.ini'
SOURCE_SHA = '012f5a9986b5881db62ac9d0980cc82274007cc87a9205e71f036779ed8b297e'
ART_ICON = 'assets/items/surroundings/icons/1425-golden-loong-ward.png'
ORIGINAL_ICON_SHA = '1729783d31978621611271714106d25665085a0aebc65ad3e67821b40d0b3e7c'
IO = runpy.run_path(str(ROOT / 'assets/maps/spring-native-tutorial-bun-completion-v1/standing/native_frame_codec.py'))
CODEC = IO['NATIVE']
digest, read, record = IO['digest'], IO['read'], IO['record']
write, png_write, json_write = IO['write'], IO['png_write'], IO['json_write']


def layered_binding():
    catalog_file = ROOT / 'references/qqtang-item-data/catalog.json'
    catalog = read(catalog_file)
    item, = (row for row in catalog['items'] if row['item_id'] == 1425)
    icon_native = 'res/uiRes/icon/ear/ear8.img'
    if (item['item_id'], item['category'], item['resource_id'], item['installed_files']) != (
            1425, 'ear', 8, [*NATIVE, icon_native]):
        raise ValueError('Catalog ear8 slot or local path family changed')
    with ZipFile(ARCHIVE) as archive:
        registry = archive.read(catalog['sourceMember'])
        client = archive.read(PREFIX + 'Client.exe')
        source_a, source_b = (archive.read(PREFIX + name) for name in NATIVE)
        layers = archive.read(PREFIX + LAYER)
    if digest(registry) != catalog['sourceMemberSha256'] or b'../object/ear/ear' not in client:
        raise ValueError('Pinned client dispatch or registry changed')
    if source_a != source_b or digest(source_a) != SOURCE_SHA:
        raise ValueError('Pinned pair is no longer the exact original stand and walk alias')
    layer_rows = ['ear_z_up=85', 'ear_z_down=95', 'ear_z_left=90', 'ear_z_right=90']
    for state in ('stand', 'walk'):
        section = layers.decode('gb18030').split(f'[{state}]', 1)[1].split('[', 1)[0]
        if not set(layer_rows).issubset(section.splitlines()):
            raise ValueError(f'Native draw order changed in {state}')
    icon = record(ROOT / ART_ICON)
    if icon['sha256'] != ORIGINAL_ICON_SHA:
        raise ValueError('Owned usage silhouette reference changed')
    art_inventory = ROOT / 'assets/native-client-ui/inventory-v1/manifest.json'
    icon_slot, = (row for row in read(art_inventory)['items'] if row['nativePath'] == icon_native)
    return source_a, {'catalog': record(catalog_file), 'catalogSourceSha256': digest(registry), 'registeredItem': item,
                      'clientSourceMember': PREFIX + 'Client.exe', 'clientSha256': digest(client),
                      'nativeDispatchPrefix': '../object/ear/ear', 'nativeLayerSource': PREFIX + LAYER,
                      'layerSourceSha256': digest(layers), 'standAndWalkLayerRows': layer_rows,
                      'inventoryPath': icon_native, 'inventoryPatchSha256': icon_slot['sha256'], 'ownedIcon': icon}


def load_master():
    master = HERE / 'loong-master.png'
    receipt_file = HERE / 'loong-generation.json'
    receipt = read(receipt_file)
    if (receipt['master'] != record(master) or receipt['nativeTool'] != 'image_gen__imagegen'
            or receipt['transparentBackground'] is not True or not receipt['resultId']):
        raise ValueError('Generation receipt does not identify the exact tool result')
    for entry in [receipt['prompt'], *receipt['references']]:
        if digest((ROOT / entry['file']).read_bytes()) != entry['sha256']:
            raise ValueError(f'Actual generation input changed: {entry["file"]}')
    return IO['load_image'](master), {'master': record(master), 'actualGeneration': record(receipt_file)}


def registered_dragon(master):
    # Registration uses only our own visible contour and the 77×82 native window.
    alpha = master.getchannel('A')
    mask = alpha.point(lambda value: 255 if value >= 48 else 0)
    crop = mask.getbbox()
    if not crop or min(crop[0], crop[1], master.width - crop[2], master.height - crop[3]) < 4:
        raise ValueError('Owned dragon silhouette is clipped or lacks a clean alpha gutter')
    tile = master.crop(crop).convert('RGBa').resize((77, 82), Image.Resampling.LANCZOS).convert('RGBA')
    # Tighten the painted contact edge, keeping the curled whisker and fine highlights legible.
    floor = 211
    alpha_ramp = [round(max(0, (level - floor) / (255 - floor)) * 255) for level in range(256)]
    tile.putalpha(tile.getchannel('A').point(alpha_ramp))
    return tile, {'masterCropAlpha48': list(crop), 'edgeAlphaFloor': floor, 'cleanedAlpha': IO['measure'](tile)}


def gilding(tile, phase):
    """Move warm reflected light from the dragon's horns to the end of its tail."""
    # Points follow physical parts of the authored head, mane, belly, and tail.
    route = (None, (33, 16, 10, 10), (55, 28, 12, 11), (57, 46, 12, 9), (31, 58, 13, 8), (31, 73, 10, 7))
    region = route[phase]
    if region is None:
        return tile.copy()
    center_x, center_y, width, height = region
    rgba = bytearray(tile.width * tile.height * 4)
    for index, (red, green, blue, opacity) in enumerate(tile.get_flattened_data()):
        x, y = index % tile.width, index // tile.width
        distance = ((x-center_x)/width)**2 + ((y-center_y)/height)**2
        light = 0.48 * exp(-0.5 * distance) + 0.36 * exp(-1.7 * distance)
        intensity = light * min(1, max(0, (red - blue + 15) / 100))
        sheen = (255, 243, 173)
        color = [round(value + max(0, pale - value) * intensity)
                 for value, pale in zip((red, green, blue), sheen, strict=True)]
        rgba[index*4:index*4+4] = bytes((*color, opacity))
    return Image.frombytes('RGBA', tile.size, bytes(rgba))


def aliases(images):
    checksums = [digest(image.tobytes()) for image in images]
    if (len(set(checksums[:12])) != 12 or checksums[6:12] != checksums[12:18]
            or checksums[6:12] != checksums[18:24]):
        raise ValueError('Four-view, mirrored and shared image classes changed')
    if any(ImageOps.mirror(images[phase]).tobytes() != images[phase + 6].tobytes() for phase in range(6)):
        raise ValueError('The two original lateral views are no longer exact mirrors')


def make_preview(decoded, character=False):
    width, height = 122, 117
    result = Image.new('RGBA', (width * 6, height * 4), '#2e473b')
    draw = ImageDraw.Draw(result)
    if character:
        standing = ROOT / 'assets/native-client-characters/player-pilot-v1/native-transformation-standing-second-v1'
        track, = (track for track in read(standing / 'art-evidence.json')['tracks'] if track['avatarRoleId'] == 44)
        bears = [(IO['load_image'](standing / '44' / f'stand-{view:02}.png'), pose['offsetXY'])
                 for view, pose in enumerate(track['frames'])]
    for index, (frame, image) in enumerate(decoded):
        view, phase = divmod(index, 6)
        x, y = phase * width, view * height
        draw.rectangle((x+1, y+1, x+width-2, y+height-2), fill='#405b4a')
        draw.text((x+7, y+5), f'{view+1} / {phase+1}', fill='#f2e2b5')
        if character:
            body, (ox, oy) = bears[view]
            result.alpha_composite(body, (x+11+ox, y+13+oy))
        ox, oy = frame['frameOffset']
        result.alpha_composite(image, (x+11+ox, y+13+oy))
    return result


def build(check):
    source, binding = layered_binding()
    metadata, _ = CODEC['inspect_native'](source, metadata_only=True)
    frames = metadata['frames']
    windows = [(f['width'], f['height'], f['pixelMode'], f['frameOffset']) for f in frames]
    if (metadata['declaredCanvas'], metadata['directions'], metadata['frameCount'], windows) != (
            [100, 100], 4, 24, [(77, 82, 3, [10, 8])] * 6 + [(77, 82, 3, [13, 8])] * 18):
        raise ValueError('Native ear8 frame dimensions or socket offsets unexpectedly changed')
    source_frames = [CODEC['decode_native_frame'](source, frame) for frame in frames]
    aliases(source_frames)
    master, artist = load_master()
    painted, registration = registered_dragon(master)
    cycle = [gilding(painted, phase) for phase in range(6)]
    pictures = {i: ImageOps.mirror(cycle[i]) for i in range(6)}
    pictures.update({i: cycle[i % 6] for i in range(6, 24)})
    replacement, output, decoded = CODEC['replace_frames'](source, pictures)
    if len(source) != len(replacement) or IO['framing'](source, frames) != IO['framing'](replacement, output['frames']):
        raise ValueError('DIMG header/metadata/trailer framing changed')
    new = [image for _, image in decoded]
    aliases(new)
    if any(before.tobytes() == after.tobytes() for before, after in zip(source_frames, new, strict=True)):
        raise ValueError('At least one native source raster survived')
    stable = digest(new[6].getchannel('A').tobytes())
    if any(digest(image.getchannel('A').tobytes()) != stable for image in new[6:]):
        raise ValueError('Animated gilding should have no contour pulsing')
    base = list(new[6].get_flattened_data())
    motion = []
    for phase in range(1, 6):
        current = new[phase + 6].get_flattened_data()
        hot = [(i % 77, i // 77) for i, (start, lit) in enumerate(zip(base, current, strict=True))
               if start[3] >= 32 and sum(lit[:3]) - sum(start[:3]) >= 36]
        minimum = 45 if phase == 5 else 70
        if len(hot) < minimum:
            raise ValueError(f'Gilding phase {phase} is too faint at native scale')
        motion.append({'phase': phase, 'brightenedPixels': len(hot),
                       'center': [round(sum(axis) / len(hot), 2) for axis in zip(*hot, strict=True)]})
    if any(prior['center'][1] >= following['center'][1] for prior, following in zip(motion, motion[1:])):
        raise ValueError('The light sweep did not progress from horns to tail')
    source_alpha = IO['measure'](source_frames[6])
    actual_alpha = IO['measure'](new[6])
    for level in ('8', '32'):
        if (max(abs(a-b) for a,b in zip(source_alpha[level]['bounds'], actual_alpha[level]['bounds'], strict=True)) > 2
                or not 0.84 < actual_alpha[level]['visiblePixels'] / source_alpha[level]['visiblePixels'] < 1.16):
            raise ValueError(f'Owned ear8 contact footprint at alpha {level} exceeds budget: {actual_alpha}')
    frame_items = [{'index': i, **png_write(HERE / 'frames' / f'frame-{i:02}.png', image, check)}
                   for i, image in enumerate(new)]
    binary = write(HERE / 'ear8.img', replacement, check)
    registration.update(sourceAlpha=source_alpha, nativeAlpha=actual_alpha, fixedSilhouetteAcrossPhase=True)
    effect = png_write(HERE / 'native-contact.png', make_preview(decoded), check)
    actor = png_write(HERE / 'native-actor-readability.png', make_preview(decoded, character=True), check)
    proof = json_write(HERE / 'art-evidence.json', {'binding': binding, 'artist': artist,
                       'registration': registration, 'gildingMotion': motion, 'nativeFramingUnchanged': True,
                       'nativeRuntimeVerified': False,
                       'sideMirrorPairs': [[i, i+6] for i in range(6)],
                       'sharedSlotsByPhase': [[i+6, i+12, i+18] for i in range(6)],
                       'frameOffsets': [f['frameOffset'] for f in frames],
                       'nativeContact': effect, 'fixedLayerReadability': actor}, check)
    common = {'sourceSha256': SOURCE_SHA, 'sourcePacked': False, 'sourceLoose': True}
    contracts = [{'nativePath': name, **common, 'sourceMember': PREFIX + name, 'metadata': metadata} for name in NATIVE]
    items = [{'nativePath': name, **common, **binary, 'frames': frame_items} for name in NATIVE]
    return items, contracts, proof


def pack_probe(base):
    index = (base / 'object.idx').read_bytes()
    pack_size = (base / 'object.pkg').stat().st_size
    entries = CODEC['reader'].parse_index(index, pack_size)['entries']
    if {entry['path'].replace('\\', '/').casefold() for entry in entries}.intersection(NATIVE):
        raise ValueError('A packed path could compete with this loose overlay')
    return {'indexSha256': digest(index), 'entryCount': len(entries), 'exactLooseTargetsAbsent': True}


def install_command(client, manifest, *flags):
    script = ROOT / 'scripts/install-native-ui.py'
    result = subprocess.run([sys.executable, '-B', str(script), '--client-root', str(client),
                             '--manifest', str(manifest), *flags], cwd=ROOT, encoding='utf-8', capture_output=True)
    if result.returncode:
        raise ValueError(result.stdout + result.stderr)
    return json.loads(result.stdout.splitlines()[-1])


def run_fixture(manifest, items, package_probe, check):
    expected = {item['nativePath']: item['sha256'] for item in items}
    with tempfile.TemporaryDirectory(prefix='ear8-', dir=REF.parent) as scratch, ZipFile(ARCHIVE) as archive:
        client = Path(scratch)
        members = ('Client.exe', LAYER, *NATIVE)
        for name in members:
            file = client / name
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_bytes(archive.read(PREFIX + name))
        before = {name: digest((client/name).read_bytes()) for name in members}
        dry_run = install_command(client, manifest)
        applied = install_command(client, manifest, '--apply')
        installed = {name: digest((client/name).read_bytes()) for name in NATIVE}
        last = install_command(client, manifest, '--apply')
        restored = install_command(client, manifest, '--restore')
        after = {name: digest((client/name).read_bytes()) for name in members}
        if (dry_run['patchedLooseResources'], applied['patchedLooseResources'], applied['patchedPackedResources'],
                installed, last, restored['restoredFiles'], after, (client/'data').exists()) != (
                2, 2, 0, expected, {'alreadyInstalled': True, 'nativeResources': 2}, 2, before, False):
            raise ValueError('Dry run, installation, encoded readback, retry, or complete restore failed')
    json_write(manifest.parent / 'fixture.json', {'schemaVersion': 1, 'stockFiles': before, 'installedFiles': installed,
               'dryRunLoose': 2, 'appliedLoose': 2, 'appliedPacked': 0, 'idempotent': True, 'restoredLoose': 2,
               'allFixtureFilesRestored': True, 'packProbe': package_probe, 'nativeRuntimeVerified': False}, check)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-data', type=Path, default=REF)
    parser.add_argument('--overlay', choices=('golden-loong-fixture-v1', 'golden-loong-live-v1'),
                        default='golden-loong-fixture-v1')
    parser.add_argument('--verify-client', type=Path)
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    items, contracts, proof = build(args.check)
    presence = pack_probe(args.base_data)
    base = HERE / args.overlay
    manifest = base / 'manifest.json'
    source = json_write(base / 'source-contract.json', {'schemaVersion': 1, 'sourceArchive': ARCHIVE.name,
                        'packProbe': presence, 'items': contracts}, args.check)
    json_write(manifest, {'schemaVersion': 1, 'purpose': 'Original golden loong layer for native stand and walk',
               'sourceContract': source, 'artEvidence': proof, 'items': items}, args.check)
    if args.fixture:
        run_fixture(manifest, items, presence, args.check)
    if args.verify_client:
        pack_probe(args.verify_client / 'data')
        if install_command(args.verify_client, manifest).get('nativeResources') != 2:
            raise ValueError('Dry run did not include both native loong tracks')
    print('Verified 24 positions per stand and walk, six gilding phases and the original ear8 offsets')


if __name__ == '__main__':
    main()
