"""Register Item4668's original jade automaton and open festival carriage."""

import argparse
from configparser import ConfigParser
import json
from pathlib import Path
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
ROADSTER = runpy.run_path(str(HERE.parent / 'spring-native-jade-wind-roadster-v1/prepare.py'))
ROOT, CODEC, ARCHIVE, PREFIX = (ROADSTER[key] for key in ('root', 'codec', 'source', 'archive_prefix'))
IO = runpy.run_path(str(ROOT / 'assets/maps/spring-native-tutorial-bun-completion-v1/standing/native_frame_codec.py'))
ACTIONS = ('stand', 'walk')
NATIVE = {action: f'object/ear/ear67_{action}.img' for action in ACTIONS}
STOCK_HASHES = {
    'stand': '8e36c792623cb5797116c84113bb4ac7b192a484248bea4fc920bd9c70042239',
    'walk': '2bff80a995938de492571ea1e3d0f4d5992116bf554af3cfa953455a1cb81a0a',
}
ICON = 'res/uiRes/icon/ear/ear67.img'
ICON_BATCH = ROOT / 'assets/native-client-ui/inventory-v1/manifest.json'
ICON_PNG = ROOT / 'assets/native-client-ui/inventory-v1/decoded/4668.png'
ICON_MASTER = ROOT / 'assets/items/surroundings/icons/4668-mystic-jade-mechanical-armour.png'
STYLE = {
    'stand': ROOT / 'assets/creatures/spring-native-wheel-heart-automaton-role106-v1/s-master.png',
    'walk': HERE.parent / 'spring-native-jade-wind-roadster-v1/native-contact.png',
    'stand-side': ROOT / 'assets/creatures/spring-native-wheel-heart-automaton-role106-v1/e-master.png',
}
LAYER = 'object/player/player_z.ini'
DIRECTIONS = ('east', 'north', 'west', 'south')
AXES = ('right', 'up', 'left', 'down')
ATLAS_ROWS = (0, 1, 1, 2, 2, 0)
LIGHT = (0, 1, -2, 2, -1, -3)
MIRRORS = tuple((i, i + 12) for i in range(6))
PROTECTED = ('Client.exe', 'data/object.pkg', 'data/object.idx', LAYER, ICON)
POSE_ACTOR = ROOT / 'assets/characters/classics-independent-battle-v1/guan-yu'
OVERLAY = HERE / 'stock-overlay'


def assert_loose(package, index):
    records = ROADSTER['reader'].parse_index(index, len(package))['entries']
    names = {row['path'].replace('\\', '/').casefold() for row in records}
    if names.intersection(NATIVE.values()):
        raise ValueError('A packed equip resource shadows an Item4668 loose file')


def source():
    catalog = IO['read'](ROADSTER['catalog_file'])
    icon, = [entry for entry in IO['read'](ICON_BATCH)['items'] if entry['nativePath'] == ICON]
    if icon['itemId'] != 4668 or icon['derivedFrom'] != IO['record'](ICON_MASTER):
        raise ValueError('The registered original inventory design changed')
    with ZipFile(ARCHIVE) as archive:
        raw_catalog = archive.read(catalog['sourceMember'])
        exe, package, index, layer, icon_native = (archive.read(PREFIX + path) for path in PROTECTED)
        banks = {action: archive.read(PREFIX + path) for action, path in NATIVE.items()}
    if IO['digest'](raw_catalog) != catalog['sourceMemberSha256']:
        raise ValueError('Equipment catalog differs from the fixed archive')
    item, = [row for row in json.loads(raw_catalog)['items'] if row['item_id'] == 4668]
    actual = (item['category'], item['resource_id'], item['commodity_ids'], set(item['installed_files']))
    if actual != ('ear', 67, [4668], {ICON, *NATIVE.values()}):
        raise ValueError('Item4668 catalog or commodity route changed')
    assert_loose(package, index)
    if {action: IO['digest'](raw) for action, raw in banks.items()} != STOCK_HASHES:
        raise ValueError('Item4668 has different original stand/walk banks')
    consumer = b'object/ear/ear\0'
    ini = ConfigParser(strict=False)
    ini.read_string(layer.decode('gb18030'))
    depth = {
        action: {kind: [ini.getint(action, f'{kind}_z_{d}') for d in AXES]
                 for kind in ('ear', 'body', 'cloth')}
        for action in ACTIONS
    }
    for row in depth.values():
        if row['ear'] != [90, 85, 90, 95] or any(
            ear <= max(body, cloth) for ear, body, cloth in zip(row['ear'], row['body'], row['cloth'], strict=True)
        ):
            raise ValueError('Wear layer no longer sits in front of the player body and clothing')
    registration = {
        'itemId': 4668, 'resourceId': 67, 'commodityIds': [4668], 'registrationCategory': 'ear',
        'nativePaths': NATIVE, 'registeredIcon': IO['record'](ICON_PNG), 'inventoryNativePath': ICON,
        'sourceCatalog': {'member': catalog['sourceMember'], 'sha256': catalog['sourceMemberSha256']},
        'nativeConsumer': {'member': PREFIX + 'Client.exe', 'sha256': IO['digest'](exe),
                           'literal': consumer[:-1].decode(), 'fileOffset': exe.index(consumer)},
        'drawOrder': {'path': LAYER, 'sha256': IO['digest'](layer),
                      'directions': DIRECTIONS, 'actions': depth},
    }
    return registration, banks, dict(zip(PROTECTED, (exe, package, index, layer, icon_native), strict=True))


def atlas(name):
    image = HERE / f'{name}-master.png'
    witness = image.with_suffix('.png.generation.json')
    receipt = IO['read'](witness)
    refs = [ROOT / ref['file'] for ref in receipt['references']]
    identity = [HERE / 'stand-master.png', ICON_MASTER] if name == 'stand-side' else [ICON_MASTER, ICON_PNG]
    if refs != [*identity, STYLE[name]]:
        raise ValueError('The original identity or world style references differ')
    for record in (receipt, receipt['prompt'], *receipt['references']):
        if IO['record'](ROOT / record['file'])['sha256'] != record['sha256']:
            raise ValueError(f'Image generation evidence changed: {record["file"]}')
    cels = []
    with Image.open(image) as sheet:
        if (sheet.mode, sheet.size) != ('RGBA', (receipt['width'], receipt['height'])):
            raise ValueError('A transparent, uncropped original atlas is required')
        # The painted idle rows land above the equal thirds of the returned image.
        rows = {
            'stand': (0, 412, 806, sheet.height),
            'walk': tuple(i * sheet.height // 3 for i in range(4)),
            'stand-side': (0, sheet.height),
        }[name]
        for index in range((len(rows) - 1) * 3):
            row, col = divmod(index, 3)
            x, y = col * sheet.width // 3, rows[row]
            cell = sheet.crop((x, y, (col + 1) * sheet.width // 3, rows[row + 1]))
            alpha = cell.getchannel('A')
            box = alpha.point(lambda n: 255 if n >= 64 else 0).getbbox()
            if not box or min(box[0], box[1], cell.width - box[2], cell.height - box[3]) < 10:
                raise ValueError(f'{name} cel {index} crosses its reviewed cell boundary')
            left, top, right, bottom = box
            art = cell.crop(box)
            # The generator leaves a faint exterior fringe and nearly-opaque paint.
            art.putalpha(alpha.crop(box).point(lambda n: min(255, max(0, round((n - 64) * 255 / 151)))))
            cels.append((art, [x + left, y + top, x + right, y + bottom]))
    return cels, IO['record'](witness)


def light(picture, delta):
    red, green, blue, alpha = picture.split()
    bands = [channel.point(lambda n: max(0, min(255, n + delta))) for channel in (red, green, blue)]
    return Image.merge('RGBA', (*bands, alpha))


def coverage(picture):
    return ROADSTER['coverage'](picture.getchannel('A'))


def composite(board, actor, x, y, picture, offset):
    if actor:
        board.alpha_composite(actor, (x + (100 - actor.width) // 2, y + 20))
    board.alpha_composite(picture, (x + offset[0], y + offset[1]))


def actor_samples():
    samples, sources = [], []
    for direction in DIRECTIONS:
        path = POSE_ACTOR / f'{direction[0]}.png'
        with Image.open(path) as image:
            cut = image.crop(image.getchannel('A').point(lambda n: 255 if n >= 24 else 0).getbbox())
            samples.append(cut.resize((round(cut.width * 64 / cut.height), 64), Image.Resampling.LANCZOS))
        sources.append(IO['record'](path))
    return samples, sources


def frame_key(image):
    return image.size, IO['digest'](image.tobytes())


def frame_bank(action, original, atlases, contact, composite_sheet, actors, check):
    metadata, _ = CODEC['inspect_native'](original, metadata_only=True)
    if (metadata['frameCount'], metadata['directions'], metadata['declaredCanvas']) != (24, 4, [100, 100]):
        raise ValueError('Unexpected native Item4668 canvas or directions')
    frames = metadata['frames']
    if not metadata['strictDeclaredStructureAccepted'] or any(slot['empty'] or slot['pixelMode'] != 8 for slot in frames):
        raise ValueError('Expected 24 nonempty native TGA-backed slots per action')
    old = {slot['index']: CODEC['decode_native_frame'](original, slot) for slot in frames}
    if len(set(frame_key(img) for img in old.values())) != 24:
        raise ValueError('Source phase uniqueness changed')
    for east, west in MIRRORS:
        if frame_key(old[east].transpose(Image.Transpose.FLIP_LEFT_RIGHT)) != frame_key(old[west]):
            raise ValueError('Original side handoff is no longer mirrored exactly')

    painted, edits = {}, {}
    for direction, col in ((0, 0), (1, 1), (3, 2)):
        source_name = 'stand-side' if action == 'stand' and direction == 0 else action
        for phase, row in enumerate(ATLAS_ROWS):
            index = direction * 6 + phase
            cell = row if source_name == 'stand-side' else row * 3 + col
            art, box = atlases[source_name][0][cell]
            fit, detail = ROADSTER['fit'](art, {'index': index, 'size': old[index].size, 'alpha': coverage(old[index])})
            painted[index] = light(fit, LIGHT[phase])
            edits[index] = {'atlas': source_name, 'sourceCel': cell, 'sourceCropLTRB': box,
                            'luminanceDelta': LIGHT[phase], **detail}
    for east, west in MIRRORS:
        painted[west] = painted[east].transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        edits[west] = {**edits[east], 'mirroredFrom': east}

    raw, after, frames_after = CODEC['replace_frames'](original, painted)
    if IO['framing'](original, frames) != IO['framing'](raw, after['frames']):
        raise ValueError('The painted frame bank changed native framing bytes')
    decoded = {slot['index']: img for slot, img in frames_after}
    if len(set(frame_key(img) for img in decoded.values())) != 24:
        raise ValueError('Two output positions have identical native pixels')
    for east, west in MIRRORS:
        if frame_key(decoded[east].transpose(Image.Transpose.FLIP_LEFT_RIGHT)) != frame_key(decoded[west]):
            raise ValueError('Native TGA encoding changed a side mirror')

    output = HERE / action
    records = []
    contact_labels = ImageDraw.Draw(contact)
    preview_labels = ImageDraw.Draw(composite_sheet)
    for slot, image in frames_after:
        index = slot['index']
        direction, phase = divmod(index, 6)
        edge, area = ROADSTER['parent']['compare'](image.getchannel('A'), coverage(old[index]))
        if edge > 1 or area > .12:
            raise ValueError(f'{action} frame {index} exceeds native alpha bounds or coverage tolerance')
        offset = slot['frameOffset']
        pos = (phase * 108 + 4, (ACTIONS.index(action) * 4 + direction) * 108 + 4)
        composite(contact, None, *pos, image, offset)
        contact_labels.text(pos, f'{action} {DIRECTIONS[direction]} {index:02}', fill='#f0dcb7')
        if phase == 0:
            y = ACTIONS.index(action) * 108 + 4
            x = direction * 108 + 4
            composite(composite_sheet, actors[direction], x, y, image, offset)
            preview_labels.text((x, y), f'{action} {DIRECTIONS[direction]}', fill='#f0dcb7')
        records.append({'index': index, **IO['png_write'](output / f'{index:02}.png', image, check),
                        'offset': offset, 'dimensions': list(image.size), 'pixelMode': slot['pixelMode'],
                        'sourceAlpha': coverage(old[index]), 'decodedAlpha': coverage(image),
                        'maximumAlphaBoundError': edge, 'maximumAlphaCoverageDifference': area, **edits[index]})

    common = {'nativePath': NATIVE[action], 'sourceSha256': STOCK_HASHES[action],
              'sourceLoose': True, 'sourcePacked': False}
    item = {**common, **IO['write'](HERE / f'ear67_{action}.img', raw, check), 'frames': records}
    contract = {**common, 'sourceArchiveMember': PREFIX + NATIVE[action], 'metadata': metadata}
    return item, contract


def build(check):
    registration, banks, protected = source()
    board = Image.new('RGBA', (648, 864), '#283936')
    composite_sheet = Image.new('RGBA', (432, 216), '#283936')
    actors, actor_proofs = actor_samples()
    atlases = {name: atlas(name) for name in STYLE}
    outputs = [frame_bank(action, banks[action], atlases, board, composite_sheet, actors, check) for action in ACTIONS]
    items, witnesses = zip(*outputs, strict=True)
    route = IO['json_write'](HERE / 'routing-evidence.json', {
        'schemaVersion': 1, **registration, 'sideMirrorPairsPerBank': MIRRORS,
        'sourceActing': {'stand': 'Full armoured transformation above player layers',
                         'walk': 'Open carriage configuration above player layers'},
        'reviewActors': actor_proofs,
        'reviewActorPlacement': 'Standalone project actor, 64 px height, centered at x50 and mounted from y20',
    }, check)
    contract = IO['json_write'](OVERLAY / 'source-contract.json', {
        'schemaVersion': 1, 'sourceArchiveSha256': ROADSTER['reader'].ARCHIVE_SHA256,
        'sourcePackage': {'sha256': IO['digest'](protected['data/object.pkg'])},
        'sourceIndex': {'sha256': IO['digest'](protected['data/object.idx'])}, 'items': witnesses,
    }, check)
    manifest = OVERLAY / 'manifest.json'
    IO['json_write'](manifest, {
        'schemaVersion': 1, 'purpose': __doc__, 'items': items, 'itemId': 4668, 'resourceId': 67,
        'sourceContract': contract, 'routingEvidence': route,
        'generation': {name: generation for name, (_, generation) in atlases.items()},
        'preview': IO['png_write'](HERE / 'native-contact.png', board, check),
        'layerComparison': IO['png_write'](HERE / 'wear-layer-review.png', composite_sheet, check),
        'nativeRuntimeVerified': False, 'userVisualAccepted': False,
    }, check)
    return manifest, {**protected, **{NATIVE[action]: banks[action] for action in ACTIONS}}


def fixture(manifest, initial, check, proof):
    installer = ROOT / 'scripts/install-native-ui.py'
    implementation = runpy.run_path(str(installer))
    items = IO['read'](manifest)['items']
    existing = {}
    if proof:
        latest = IO['read'](proof)
        if latest['nativeResources'] != 6184 or {row['nativePath'] for row in latest['resources']} & set(NATIVE.values()):
            raise ValueError('The requested read-only baseline does not match the 6184-placement report')
        root = proof.parent / 'client'
        existing = {path: (root / path).read_bytes() for path in initial}
        for path, field in (('Client.exe', 'clientExeSha256'), ('data/object.pkg', 'installedPackageSha256'),
                            ('data/object.idx', 'installedIndexSha256')):
            if IO['digest'](existing[path]) != latest[field]:
                raise ValueError(f'6184 isolated source no longer matches its report: {path}')
        if any(existing[path] != initial[path] for path in (*NATIVE.values(), LAYER)):
            raise ValueError('6184 baseline differs on the originals being rehearsed')
        assert_loose(existing['data/object.pkg'], existing['data/object.idx'])
        initial = existing
    with TemporaryDirectory(prefix='item4668-equipment-proof-', dir=ROOT / '.artifacts') as sandbox:
        client = Path(sandbox)
        for relative, data in initial.items():
            path = client / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)

        def hashes():
            return {path.relative_to(client).as_posix(): IO['digest'](path.read_bytes())
                    for path in client.rglob('*') if path.is_file()}

        def invoke(*flags):
            result = subprocess.run([sys.executable, '-B', str(installer), '--client-root', str(client),
                                     '--manifest', str(manifest), *flags], cwd=ROOT, capture_output=True, encoding='utf8')
            if result.returncode:
                raise ValueError(result.stderr.strip() or result.stdout.strip())
            return json.loads(result.stdout)

        before = hashes()
        plan = invoke()
        if hashes() != before or (plan['patchedPackedResources'], plan['patchedLooseResources']) != (0, 2):
            raise ValueError('Preflight did not preserve the fixture or targets other than the two wearable files')
        installation = invoke('--apply')
        expected = before | {item['nativePath']: item['sha256'] for item in items}
        if not installation['applied'] or hashes() != expected:
            raise ValueError('Wearable installation changed unrelated bytes')
        count = 0
        for item in items:
            raw = (client / item['nativePath']).read_bytes()
            metadata, _ = implementation['inspect_replacement'](item, None, raw)
            for slot, frame in zip(metadata['frames'], item['frames'], strict=True):
                decoded = implementation['decode_replacement_frame'](raw, slot)
                with Image.open(ROOT / frame['file']) as png:
                    if slot['index'] != frame['index'] or frame_key(png) != frame_key(decoded):
                        raise ValueError('Isolated wearable readback differs from the native preview')
                count += 1
        if count != 48 or not invoke('--apply')['alreadyInstalled'] or hashes() != expected:
            raise ValueError('Isolated repeated apply is not exact')
        if invoke('--restore')['restoredFiles'] != 2 or hashes() != before:
            raise ValueError('Isolated rollback failed exact byte comparison')
    receipt_name = 'exact-6184-fixture-receipt.json' if proof else 'fixture-receipt.json'
    IO['json_write'](OVERLAY / receipt_name, {
        'schemaVersion': 1, 'manifest': IO['record'](manifest), 'installer': IO['record'](installer),
        'baseline': IO['record'](proof) if proof else 'Fixed community runtime archive',
        'protectedHashesBeforeApplyAndAfterRestore': {path: before[path] for path in PROTECTED},
        'resources': 2, 'writtenPackedResources': 0, 'decodedNonemptyPositions': count,
        'repeatIsIdempotent': True, 'restoredExact': True, 'nativeRuntimeVerified': False,
    }, check)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--isolated-proof', type=Path)
    args = parser.parse_args()
    manifest, initial = build(args.check)
    if args.fixture:
        fixture(manifest, initial, args.check, None)
    if args.isolated_proof:
        fixture(manifest, initial, args.check, args.isolated_proof.resolve())
    print('Item4668: 2 native loose resources, 48 nonempty unique positions and 12 exact side mirrors.')
