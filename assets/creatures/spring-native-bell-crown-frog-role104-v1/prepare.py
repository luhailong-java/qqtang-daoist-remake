"""Encode the original Bell-Crown Frog into its fixed stand and walk layers."""

import argparse
from collections import Counter, defaultdict
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SHARED = runpy.run_path(str(HERE.parent / 'spring-native-copper-wheel-golem-role101-v1/prepare.py'))
PACKAGE, IO, CODEC, STOCK, PREFIX, AUDIT, AUDIT_PATH = (
    SHARED[key] for key in ('PACKAGE', 'IO', 'CODEC', 'STOCK', 'PREFIX', 'AUDIT', 'AUDIT_PATH')
)
MAP = 'config/battlefield_map1614.dat'
ROLE = 'object/player/player104.ini'
PATHS = tuple(f'object/cloth/cloth18505_{action}.img' for action in ('stand', 'walk'))
STOCK_SHA = 'dd8630c4cd3e69fbe63a1c19722038cd2bbb656397012bf229255e1db7f574d5'
REFERENCES = (
    'assets/maps/exploration/creatures/30042-master-v1.png',
    'assets/creatures/spring-native-copper-furnace-tortoise-role102-v1/native-contact.png',
)
OVERLAYS = ('bell-crown-frog-fixture-v1', 'bell-crown-frog-live-v1')


def binding(client):
    audit = IO['load'](AUDIT_PATH)
    wanted = dict(mapId=1614, npcId=30042, imageId=104, placements=1, bossPlacements=1)
    placed = [dict(zip(audit['placementColumns'], row, strict=True)) for row in audit['placements']]
    if [row for row in placed if row['npcId'] == 30042 or row['imageId'] == 104] != [wanted]:
        raise ValueError('The fixed adventure census no longer gives one independent Bell-Crown Frog boss')
    map_pin = next(row for row in audit['maps'] if row['mapId'] == 1614)
    ini_pin = next(row for row in audit['imageRoles'] if row['imageId'] == 104)
    with ZipFile(PACKAGE['ARCHIVE']) as archive:
        members = {path.removeprefix(PREFIX).casefold(): path for path in archive.namelist() if path.startswith(PREFIX)}
        role = archive.read(members[ROLE])
        map_data = archive.read(members[MAP])
        owned = [path for path, member in members.items() if path.startswith('object/player/player')
                 and path.endswith('.ini') and b'cloth=18505' in archive.read(member)]
        if (owned != [ROLE] or role.count(b'cloth=18505') != 8 or ROLE[:-3]+'cfg' in members
                or IO['hash_bytes'](role) != ini_pin['iniSha256'] or tuple(ini_pin['presentRecipeResources']) != PATHS):
            raise ValueError('The two cloth18505 resources no longer have exclusive fixed role ownership')
        if IO['hash_bytes'](map_data) != map_pin['sourceSha256']:
            raise ValueError('Fixed map bytes differ from the trusted archive census')
        rows = Counter(AUDIT['map_records'](map_data, map_pin['declaredBytes']))
        if {key: count for key, count in rows.items() if key[0] == 30042 or key[1] == 104} != {(30042, 104, True): 1}:
            raise ValueError('Original battlefield bytes no longer identify one frog boss')
    if client and ((client / ROLE).read_bytes() != role or (client / MAP).read_bytes() != map_data
                   or (client / (ROLE[:-3]+'cfg')).exists() or any((client / path).exists() for path in PATHS)):
        raise ValueError('The authorized client role or map differs from the fixed installation path')
    return {**wanted, 'clothId': 18505, 'sourceMap': MAP, 'sourceMapSha256': map_pin['sourceSha256'],
            'roleFile': ROLE, 'roleFileSha256': ini_pin['iniSha256'], 'placementAudit': IO['evidence'](AUDIT_PATH),
            'fixedTimingMs': None}


def native_sources(base):
    def indexed(rows):
        return {row['path'].replace(chr(92), '/').casefold(): row for row in rows}

    stock_pkg, _, stock_rows = PACKAGE['package'](STOCK)
    package, index, live_rows = PACKAGE['package'](base)
    stock, live = indexed(stock_rows), indexed(live_rows)
    items = []
    for name in PATHS:
        row = stock[name]
        raw, compressed = IO['READER'].unpack_resource(stock_pkg, row)
        if (IO['hash_bytes'](raw) != STOCK_SHA or live[name] != row
                or IO['READER'].unpack_resource(package, row) != (raw, compressed)):
            raise ValueError('Active installation does not still contain the fixed role-104 resource: '+name)
        meta, _ = CODEC['inspect_native'](raw, metadata_only=True)
        if (meta['declaredCanvas'] != [120, 120] or meta['directions'] != 4 or meta['version'] != 65536
                or len(meta['frames']) != 24 or not meta['strictDeclaredStructureAccepted'] or meta['trailingByteLength']
                or any(slot['empty'] or slot['pixelMode'] != 3 for slot in meta['frames'])):
            raise ValueError('Expected all 24 packed RGB565+A5 role-104 slots')
        items.append((name, raw, row, compressed, meta))
    return items, package, index


def source_art():
    atlas = HERE / 'front-master.png'
    receipt_path = atlas.with_suffix('.png.generation.json')
    receipt = IO['load'](receipt_path)
    for record in (receipt, receipt['prompt'], receipt['toolOutput'], *receipt['references']):
        IO['checked'](record)
    if tuple(record['file'] for record in receipt['references']) != REFERENCES:
        raise ValueError('The retained image must have the actual project identity and motion references')
    with Image.open(atlas) as sheet:
        if sheet.mode != 'RGBA' or sheet.getchannel('A').getextrema()[0] != 0 or not 1.35 <= sheet.width/sheet.height <= 1.70:
            raise ValueError('Expected a true transparent six-cel image in a 3×2 layout')
        images = []
        for phase in range(6):
            col, row = phase % 3, phase // 3
            x, y = col * sheet.width//3, row * sheet.height//2
            cell = sheet.crop((x, y, (col+1)*sheet.width//3, (row+1)*sheet.height//2))
            alpha = cell.getchannel('A')
            track = alpha.point(lambda value: 255 if value >= 56 else 0).getbbox()
            if not track or min(*track[:2], cell.width-track[2], cell.height-track[3]) < 6:
                raise ValueError('Cropped or neighboring foreground paint at phase '+str(phase))
            image = cell.crop(track)
            image.putalpha(alpha.crop(track).point(lambda value: value if value >= 20 else 0))
            images.append((image, [x+track[0], y+track[1], x+track[2], y+track[3]]))
    return images, receipt_path


def relations(frames):
    groups = defaultdict(list)
    for index, image in enumerate(frames):
        groups[(image.size, image.tobytes())].append(index)
    mirrors = []
    for index, image in enumerate(frames):
        flipped = image.transpose(Image.Transpose.FLIP_LEFT_RIGHT).tobytes()
        mirrors.extend((index, other) for other in range(index+1, len(frames))
                       if image.size == frames[other].size and flipped == frames[other].tobytes())
    expected = [(phase, phase+6*group) for phase in range(6) for group in (1, 2, 3)]
    if mirrors != expected or list(groups.values()) != [[phase] for phase in range(6)] + [
            [phase+6, phase+12, phase+18] for phase in range(6)]:
        raise ValueError('The 18 exact mirrors and six three-frame aliases no longer match the original geometry')
    return expected


def export(raw, meta, check):
    art, generation = source_art()
    slots = meta['frames']
    original = [CODEC['decode_native_frame'](raw, frame) for frame in slots]
    expected = relations(original)
    canonical = [image.convert('RGBa').resize(original[phase].size, Image.Resampling.LANCZOS).convert('RGBA')
                 for phase, (image, _) in enumerate(art)]
    mirror = [image.transpose(Image.Transpose.FLIP_LEFT_RIGHT) for image in canonical]
    replacement = dict(enumerate(canonical + mirror*3))
    encoded, _, decoded = CODEC['replace_frames'](raw, replacement)
    relations([image for _, image in decoded])
    frames, checks = [], []
    board = Image.new('RGBA', (756, 504), '#384b42')
    draw = ImageDraw.Draw(board)
    cursor = 0
    for slot, image in decoded:
        index = slot['index']
        start = slot['pixelDataOffset']
        before = IO['coverage'](original[index].getchannel('A'))
        after = IO['coverage'](image.getchannel('A'))
        bounds, area = SHARED['measured'](before, after)
        if raw[cursor:start] != encoded[cursor:start] or bounds > 1 or image.size != original[index].size:
            raise ValueError(f'Native frame window or encoded header changed at frame {index}')
        if after[1]['box'][3] != before[1]['box'][3]:
            raise ValueError(f'The bottom contact line moved at frame {index}')
        cursor = start + slot['pixelByteLength']
        exported = IO['persist_png'](HERE/'frames'/f'{index:02}.png', image, check)
        frames.append({'index': index, **exported})
        x, y = index%6*126, index//6*126
        dx, dy = slot['frameOffset']
        board.alpha_composite(image, (x+3+dx, y+3+dy))
        draw.text((x+4, y+4), f'{index:02} {("E", "N", "W", "S")[index//6]}', fill='#f8eace')
        checks.append({'index': index, 'size': list(image.size), 'offset': slot['frameOffset'],
                       'activeCropLTRB': art[index%6][1], 'mirrorOf': index%6 if index >= 6 else None,
                       'maxAlphaAreaDifference': area, 'maxAlphaBoundsDifference': bounds,
                       'nativeVisibleBottomExclusive': dy+after[1]['box'][3]})
    if cursor != len(raw) or len(encoded) != len(raw):
        raise ValueError('The exact length of the native resource changed')
    contact = IO['persist_png'](HERE/'native-contact.png', board.convert('RGB'), check)
    output = IO['persist'](HERE/'bell-crown-frog.img', encoded, check)
    return output, frames, {'artMaster': IO['evidence'](generation), 'contactSheet': contact, 'mirrorPairs': expected,
                            'aliasGroups': [[phase+6, phase+12, phase+18] for phase in range(6)], 'frameChecks': checks}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-data', type=Path, default=STOCK)
    parser.add_argument('--overlay', choices=OVERLAYS, default=OVERLAYS[0])
    parser.add_argument('--verify-client', type=Path)
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    placement = binding(args.verify_client)
    records, package, index = native_sources(args.base_data)
    output, frames, art = export(records[0][1], records[0][4], args.check)
    IO['persist_json'](HERE/'art-evidence.json', {'schemaVersion': 1, 'binding': placement, **art}, args.check)
    sources, outputs = [], []
    for name, raw, entry, compressed, meta in records:
        common = {'nativePath': name, 'sourceSha256': STOCK_SHA, 'sourcePacked': True, 'sourceLoose': False}
        sources.append({**common, 'sourcePackageEntry': entry, 'sourceCompressedSha256': compressed, 'metadata': meta})
        outputs.append({**common, **output, 'frames': frames})
    overlay = HERE / args.overlay
    contract = {'schemaVersion': 1, 'sourceArchiveSha256': AUDIT['ARCHIVE_SHA256'],
                'sourcePackage': {'sha256': IO['hash_bytes'](package)},
                'sourceIndex': {'sha256': IO['hash_bytes'](index)}, 'items': sources}
    contract_record = IO['persist_json'](overlay/'source-contract.json', contract, args.check)
    manifest = overlay/'manifest.json'
    IO['persist_json'](manifest, {'schemaVersion': 1, 'purpose': 'Original Bell-Crown Frog role 104 stand and walk',
        'sourceContract': contract_record, 'items': outputs, 'nativeRuntimeVerified': False, 'userVisualAccepted': False}, args.check)
    if args.fixture:
        PACKAGE['UTIL']['fixture'](args.base_data, manifest, contract, args.check)
    print('Bell-Crown Frog role 104: 2 native paths, 48 covered positions, 12 unique frames and 18 exact mirror pairs.')


if __name__ == '__main__':
    main()
