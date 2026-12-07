"""Bind walking keys of the original clockwork mouse to the exclusive adventure role 107."""

import argparse
from collections import Counter
from pathlib import Path
import runpy
from zipfile import ZipFile

import numpy as np
from PIL import Image, ImageDraw, ImageOps
from scipy.ndimage import label


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
MAP_AUDIT = runpy.run_path(str(HERE.parent / 'spring-native-adventure-npc-placement-audit-v1/audit.py'))
PACKAGE = runpy.run_path(str(ROOT / 'assets/maps/spring-native-treasure-break-props-v1/prepare.py'))
IO = runpy.run_path(str(ROOT / 'assets/maps/spring-native-tutorial-bun-completion-v1/standing/native_frame_codec.py'))
CODEC = IO['NATIVE']
STOCK, ARCHIVE = PACKAGE['ORIGINAL'], PACKAGE['ARCHIVE']
ROLE = 'object/player/player107.ini'
MAP = 'config/battlefield_map1615.dat'
RAW_SHA = '69362b85840153f90f889e0139b2b55f8c003e6a4b928ed06025118ce91aadf3'
ROLE_SHA = '8efe4e88cf46c669576ca08219f27bd70db86dc186f3e78fc71806e3fa303a1e'
TARGETS = tuple(f'object/cloth/cloth18508_{state}.img' for state in ('stand', 'walk'))
IDENTITY = ROOT / 'assets/maps/exploration/creatures/30043-master-v1.png'
KEYS = (0, 1, 2, 1, 0, 3)
MASTER_DIRECTIONS = ('right', 'back', 'front')
VIEW_BY_GROUP = ('right', 'back', 'left', 'front')
ALIAS = [start + key for start in (0, 6, 12, 18) for key in (0, 1, 2, 1, 0, 5)]
FOOT_FLOOR = 84  # Inclusive pixel row in the fixed 100×100 canvas; the shortest native crop ends on it.
# Identified on the authored pose, then verified against the alpha of each decoded boot.
CONTACT_BOOT_COLUMNS = {
    2: ('far', (42, 57), (15, 24)), 5: ('near', (42, 58), (14, 31)),
    8: ('screen-right', (37, 50), (24, 34)), 11: ('screen-left', (24, 37), (40, 49)),
    20: ('screen-left', (23, 36), (42, 52)), 23: ('screen-right', (39, 51), (24, 35)),
}
digest, read, record = IO['digest'], IO['read'], IO['record']
write, png_write, json_write = IO['write'], IO['png_write'], IO['json_write']


def binding(client):
    prefix = MAP_AUDIT['PREFIX']
    with ZipFile(ARCHIVE) as archive:
        named = {name.removeprefix(prefix).casefold(): name for name in archive.namelist() if name.startswith(prefix)}
        role = archive.read(named[ROLE])
        cfg = ROLE.removesuffix('.ini') + '.cfg'
        maps = {int(match[1]): name for name in named if (match := MAP_AUDIT['MAP_FILE'].fullmatch(name))}
        game = MAP_AUDIT['read_ini'](archive.read(named['config/gamecfg.ini']))
        found = Counter()
        for ident, filename in maps.items():
            blob = archive.read(named[filename])
            expected_size = game.getint(f'battlefield_map{ident}', 'mapCfgSize')
            for npc, image, boss in MAP_AUDIT['map_records'](blob, expected_size):
                if npc == 30043 or image == 107:
                    found[(ident, npc, image, boss)] += 1
        exclusive = [path for path in named if path.startswith('object/player/player') and path.endswith('.ini')
                     and b'cloth=18508' in archive.read(named[path])]
        map_blob = archive.read(named[MAP])
    if (len(maps), found, exclusive, role.count(b'cloth=18508'), digest(role), cfg in named) != (
            49, {(1615, 30043, 107, False): 8}, [ROLE], 8, ROLE_SHA, False):
        raise ValueError('The pinned clockwork mouse NPC is no longer exclusive to eight map placements')
    if client and ((client / ROLE).read_bytes() != role or (client / cfg).exists()
                   or (client / MAP).read_bytes() != map_blob or any((client / name).exists() for name in TARGETS)):
        raise ValueError('Client role, map, configuration precedence or packed target precedence changed')
    return {'mapId': 1615, 'npcId': 30043, 'imageId': 107, 'clothId': 18508, 'nonBossPlacements': 8,
            'confirmedAdventureMaps': len(maps), 'pinnedMap': MAP, 'mapSha256': digest(map_blob),
            'pinnedPlayerIni': ROLE, 'playerIniSha256': ROLE_SHA, 'alternatePlayerCfgAbsent': True}


def pinned_pair(overlay_base):
    source_package, _, originals = PACKAGE['package'](STOCK)
    data, index, entries = PACKAGE['package'](overlay_base)
    def index_by_path(entries):
        return {row['path'].replace('\\', '/').casefold(): row for row in entries}
    source_index, live_index = index_by_path(originals), index_by_path(entries)
    records, raws = [], []
    for native_path in TARGETS:
        entry = source_index[native_path]
        source = CODEC['reader'].unpack_resource(source_package, entry)
        if live_index[native_path] != entry or CODEC['reader'].unpack_resource(data, entry) != source:
            raise ValueError(f'The supplied base changed the fixed resource {native_path}')
        raw, compressed_sha = source
        metadata, _ = CODEC['inspect_native'](raw, metadata_only=True)
        records.append({'nativePath': native_path, 'sourceSha256': digest(raw), 'sourcePacked': True,
                        'sourceLoose': False, 'sourcePackageEntry': entry, 'sourceCompressedSha256': compressed_sha,
                        'metadata': metadata})
        raws.append(raw)
    if raws[0] != raws[1] or digest(raws[0]) != RAW_SHA:
        raise ValueError('The exact native stand/walk alias changed')
    return raws[0], records, digest(data), digest(index)


def connected_crop(image):
    alpha = np.asarray(image.getchannel('A'))
    masks, count = label(alpha >= 16, structure=np.ones((3, 3), dtype=np.uint8))
    if not count:
        raise ValueError('No painted alpha component')
    areas = np.bincount(masks.ravel())
    areas[0] = 0
    component = masks == areas.argmax()
    cleaned = np.where(component, alpha, 0).astype(np.uint8)
    matte = Image.fromarray(cleaned)
    rect = matte.getbbox()
    if not rect or min(*rect[:2], image.width-rect[2], image.height-rect[3]) < 2:
        raise ValueError(f'An original mouse cel crosses the assigned cell border: {rect}')
    if int(component.sum()) < 14_000:
        raise ValueError('A painted cel contains too little connected artwork')
    result = image.copy()
    result.putalpha(matte)
    return result.crop(rect), {'connectedAlpha16Pixels': int(component.sum()), 'cellCropLTRB': list(rect)}


def actual_master(key):
    path = HERE / f'{key}-master.png'
    receipt_path = HERE / f'{key}-generation.json'
    receipt = read(receipt_path)
    if (receipt['master'] != record(path) or receipt['nativeTool'] != 'image_gen__imagegen'
            or not receipt['resultId'] or receipt['transparentBackground'] is not True
            or receipt['references'][0]['file'] != record(IDENTITY)['file']):
        raise ValueError(f'Actual mouse generation receipt changed: {key}')
    for ref in [receipt['prompt'], *receipt['references']]:
        if digest((ROOT / ref['file']).read_bytes()) != ref['sha256']:
            raise ValueError('A reference sent to the generator changed')
    image = IO['load_image'](path)
    return image, {'master': record(path), 'generated': record(receipt_path)}


def cels_by_direction():
    cels, evidence = {}, {}
    for direction in MASTER_DIRECTIONS:
        master, details = actual_master(direction)
        cels[direction], evidence[direction] = [], details
        # The model's transparent horizontal gutter lies above the mathematical halfway row.
        row_breaks = (0, {'right': 607, 'back': 604, 'front': 601}[direction], master.height)
        for cell in range(4):
            row, column = divmod(cell, 2)
            box = [master.width * column // 2, row_breaks[row],
                   master.width * (column + 1) // 2, row_breaks[row + 1]]
            if direction == 'right' and cell == 3:
                edit, source = actual_master('right-return')
                pose, crop = connected_crop(edit)
                meta = {**source, 'sourceOfKey': 'return-contact', **crop}
            else:
                pose, crop = connected_crop(master.crop(box))
                meta = {'masterCell': cell, 'atlasCellLTRB': box, **crop}
            if direction == 'back':
                # Correct the held wrench and curled tail to the reverse side of the same physical creature.
                pose = ImageOps.mirror(pose)
                meta['mirroredRearArt'] = True
            cels[direction].append((pose, meta))
    return cels, evidence


def place(cel, frame):
    width, height = frame['width'], frame['height']
    offset_x, offset_y = frame['frameOffset']
    fit_height = FOOT_FLOOR + 1 - offset_y
    fit_width = min(width, round(cel.width * fit_height / cel.height))
    if not 0 < fit_height <= height or not width - 8 <= fit_width <= width:
        raise ValueError(f'Mouse art proportion outside native registration: {cel.size} in {width}×{height}')
    image = cel.convert('RGBa').resize((fit_width, fit_height), Image.Resampling.LANCZOS).convert('RGBA')
    surface = Image.new('RGBA', (width, height))
    x = (width - fit_width) // 2
    surface.paste(image, (x, 0))
    return surface, {'authoredLocalRect': [x, 0, x + fit_width, fit_height],
                     'preservedNativeOffset': [offset_x, offset_y]}


def aliases(images):
    seen = {}
    keys = [seen.setdefault(digest(image.tobytes()), index) for index, image in enumerate(images)]
    if keys != ALIAS or any(ImageOps.mirror(images[i]).tobytes() != images[i + 12].tobytes() for i in range(6)):
        raise ValueError(f'Original frame-sharing or right/left reflection changed: {keys}')


def footsteps(decoded):
    observations = []
    for source, (support, planted_columns, raised_columns) in CONTACT_BOOT_COLUMNS.items():
        # The left profile mirrors the full physical pose, including stance and spanner hand.
        for index in ((source, source + 12) if source in (2, 5) else (source,)):
            frame, image = decoded[index]
            alpha = image.getchannel('A')
            def bottom(columns):
                x0, x1 = columns if index == source else (image.width - columns[1], image.width - columns[0])
                boot = alpha.crop((x0, 60, x1, image.height)).point(lambda value: 255 if value >= 64 else 0)
                return boot.getbbox()[3] + 59 + frame['frameOffset'][1]
            planted, raised = bottom(planted_columns), bottom(raised_columns)
            if abs(planted - FOOT_FLOOR) > 1 or planted - raised < 4:
                raise ValueError(f'The two soles do not clearly separate at native scale in frame {index}')
            observations.append({'index': index, 'weightBearingBoot': support, 'plantedSoleCanvasY': planted,
                                 'raisedSoleCanvasY': raised, 'footLiftPixels': planted-raised})
    return sorted(observations, key=lambda row: row['index'])


def previews(decoded, check):
    width, height = 108, 111
    board = Image.new('RGBA', (width * 6, height * 4), '#335241')
    soles = board.copy()
    board_labels, sole_labels = ImageDraw.Draw(board), ImageDraw.Draw(soles)
    for index, (frame, picture) in enumerate(decoded):
        group, phase = divmod(index, 6)
        x, y = phase * width, group * height
        offset_x, offset_y = frame['frameOffset']
        board_labels.rectangle((x+1, y+1, x+width-2, y+height-2), fill='#486552')
        board_labels.text((x+5, y+2), f'{index:02}', fill='#f8dfac')
        board.alpha_composite(picture, (x+4+offset_x, y+8+offset_y))
        sole_labels.line((x+4, y+9+FOOT_FLOOR, x+103, y+9+FOOT_FLOOR), fill='#d2bc82')
        sole_labels.text((x+5,y+2), f'{index:02}', fill='#f8dfac')
        soles.alpha_composite(picture, (x+4+offset_x, y+8+offset_y))
    return {'nativeContact': png_write(HERE / 'native-contact.png', board, check),
            'footContactGuide': png_write(HERE / 'foot-contact.png', soles, check)}


def prepare(raw, source_info, check):
    metadata = source_info['metadata']
    frames = metadata['frames']
    if (metadata['directions'], metadata['frameCount'], metadata['declaredCanvas'], metadata['trailingByteLength']) != (
            4, 24, [100, 100], 0) or not metadata['strictDeclaredStructureAccepted']:
        raise ValueError('Original clockwork mouse container changed')
    if any(frame['empty'] or frame['pixelMode'] != 3 for frame in frames):
        raise ValueError('All 24 clockwork mouse positions must be visible A5/RGB565')
    originals = [CODEC['decode_native_frame'](raw, frame) for frame in frames]
    aliases(originals)
    cels, generation = cels_by_direction()
    drawn, geometry = {}, {}
    for i in dict.fromkeys(ALIAS):
        group, phase = divmod(i, 6)
        direction = VIEW_BY_GROUP[group]
        if direction == 'left':
            drawn[i] = ImageOps.mirror(drawn[i-12])
            geometry[i] = {'mirroredRightFrame': i-12}
        else:
            cel, source = cels[direction][KEYS[phase]]
            drawn[i], location = place(cel, frames[i])
            geometry[i] = {**source, **location}
    replacement, actual, decoded = CODEC['replace_frames'](raw, {i: drawn[alias] for i, alias in enumerate(ALIAS)})
    if IO['framing'](raw, frames) != IO['framing'](replacement, actual['frames']) or len(raw) != len(replacement):
        raise ValueError('Native frame offsets, windows, mode, or nonpixel data changed')
    aliases([picture for _, picture in decoded])
    images, checks = [], []
    for i, ((frame, picture), original) in enumerate(zip(decoded, originals, strict=True)):
        visual = IO['measure'](picture)
        box = visual['32']['bounds']
        contact = frame['frameOffset'][1] + box[3] - 1
        if abs(contact - FOOT_FLOOR) > 1 or not 1_900 < visual['32']['visiblePixels'] < 4_050:
            raise ValueError(f'Frame {i} drifted from the authored floor or native visual scale: {visual}')
        if picture.tobytes() == original.tobytes():
            raise ValueError(f'Original stock pixels remain in frame {i}')
        images.append({'index': i, **png_write(HERE / 'frames' / f'{i:02}.png', picture, check)})
        checks.append({'index': i, 'nativeOffset': frame['frameOffset'], 'nativeSize': list(picture.size),
                       'canvasFootRow': contact, 'viewportAlpha': visual, 'reusedFrame': ALIAS[i], **geometry[ALIAS[i]]})
    return write(HERE / 'mouse.img', replacement, check), images, {
        'sources': generation, 'frameReadback': checks, 'nativeAliasByFrame': ALIAS,
        'alternatingGroundContacts': footsteps(decoded),
        'referenceGroundRow': FOOT_FLOOR, 'referenceGroundBasis': 'inclusive bottom row of shortest native image window',
        'frameSchedule': ['A', 'B', 'C', 'B', 'A', 'D'], **previews(decoded, check)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-data', type=Path, default=STOCK)
    parser.add_argument('--verify-client', type=Path)
    parser.add_argument('--overlay', choices=('clockwork-mouse-fixture-v1', 'clockwork-mouse-live-v1'),
                        default='clockwork-mouse-fixture-v1')
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    route = binding(args.verify_client)
    original, contract_rows, base_package, base_index = pinned_pair(args.base_data)
    image, frames, report = prepare(original, contract_rows[0], args.check)
    proof = json_write(HERE / 'art-evidence.json', {'schemaVersion': 1, 'route': route,
                       'nativeRuntimeVerified': False, **report}, args.check)
    manifest_rows = [{k: row[k] for k in ('nativePath', 'sourceSha256', 'sourcePacked', 'sourceLoose')}
                     for row in contract_rows]
    for row in manifest_rows:
        row.update(image, frames=frames)
    folder = HERE / args.overlay
    contract = {'schemaVersion': 1, 'sourceArchiveSha256': MAP_AUDIT['ARCHIVE_SHA256'],
                'sourcePackage': {'sha256': base_package}, 'sourceIndex': {'sha256': base_index}, 'items': contract_rows}
    node = json_write(folder / 'source-contract.json', contract, args.check)
    manifest = folder / 'manifest.json'
    json_write(manifest, {'schemaVersion': 1, 'purpose': 'Original clockwork mouse cloth on NPC 30043',
               'sourceContract': node, 'artEvidence': proof, 'items': manifest_rows}, args.check)
    if args.fixture:
        PACKAGE['UTIL']['fixture'](args.base_data, manifest, contract, args.check)
    print('Role 107: eight fixed placements, two native paths, 48 nonempty positions, 16 original image classes')


if __name__ == '__main__':
    main()
