"""Register the original Jade Kite Commander at its fixed native role paths."""

import argparse
from collections import Counter
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
SHARED = runpy.run_path(str(HERE.parent / 'spring-native-copper-wheel-golem-role101-v1/prepare.py'))
PACKAGE, IO, CODEC, STOCK, PREFIX, AUDIT, AUDIT_PATH = (
    SHARED[key] for key in ('PACKAGE', 'IO', 'CODEC', 'STOCK', 'PREFIX', 'AUDIT', 'AUDIT_PATH')
)
MAP = 'config/battlefield_map1615.dat'
ROLE = 'object/player/player108.ini'
PATHS = tuple(f'object/cloth/cloth18509_{action}.img' for action in ('stand', 'walk'))
STOCK_SHA = '95b739adce718d55faffb6ad95e5803a8b4911d19eea8a5d6c5169fcd387fe0e'
REFERENCES = (
    'assets/maps/exploration/creatures/30044-master-v1.png',
    'assets/creatures/spring-native-wheel-heart-automaton-role106-v1/native-contact.png',
)
OVERLAYS = ('jade-kite-fixture-v1', 'jade-kite-live-v1')
DIRECTIONS = ('e', 'n', 'w', 's')
MIRRORS = [(i, i+12) for i in range(6)]


def binding(client):
    audit = IO['load'](AUDIT_PATH)
    wanted = dict(mapId=1615, npcId=30044, imageId=108, placements=1, bossPlacements=1)
    placed = [dict(zip(audit['placementColumns'], row, strict=True)) for row in audit['placements']]
    if [row for row in placed if row['npcId'] == 30044 or row['imageId'] == 108] != [wanted]:
        raise ValueError('Fixed adventure placement no longer identifies one exclusive role-108 boss')
    map_pin = next(row for row in audit['maps'] if row['mapId'] == 1615)
    ini_pin = next(row for row in audit['imageRoles'] if row['imageId'] == 108)
    with ZipFile(PACKAGE['ARCHIVE']) as archive:
        members = {path.removeprefix(PREFIX).casefold(): path for path in archive.namelist() if path.startswith(PREFIX)}
        raw_role, raw_map = archive.read(members[ROLE]), archive.read(members[MAP])
        owners = [path for path, member in members.items() if path.startswith('object/player/player')
                  and path.endswith('.ini') and b'cloth=18509' in archive.read(member)]
        if (owners != [ROLE] or raw_role.count(b'cloth=18509') != 8 or ROLE[:-3]+'cfg' in members
                or IO['hash_bytes'](raw_role) != ini_pin['iniSha256'] or tuple(ini_pin['presentRecipeResources']) != PATHS):
            raise ValueError('Unexpected fixed role ownership or cloth18509 recipe')
        if IO['hash_bytes'](raw_map) != map_pin['sourceSha256']:
            raise ValueError('Fixed map bytes differ from the trusted census')
        rows = Counter(AUDIT['map_records'](raw_map, map_pin['declaredBytes']))
        if {key: count for key, count in rows.items() if key[0] == 30044 or key[1] == 108} != {(30044, 108, True): 1}:
            raise ValueError('Fixed battlefield bytes cannot independently identify one Jade Kite Commander')
    if client and ((client / ROLE).read_bytes() != raw_role or (client / MAP).read_bytes() != raw_map
                   or (client / (ROLE[:-3]+'cfg')).exists() or any((client / path).exists() for path in PATHS)):
        raise ValueError('The authorized client map or role differs from the fixed binding')
    return {**wanted, 'clothId': 18509, 'sourceMap': MAP, 'sourceMapSha256': map_pin['sourceSha256'],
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
            raise ValueError('Active installation does not contain the fixed role-108 resource: '+name)
        meta, _ = CODEC['inspect_native'](raw, metadata_only=True)
        if (meta['declaredCanvas'] != [120, 140] or meta['directions'] != 4 or meta['version'] != 65536
                or len(meta['frames']) != 24 or not meta['strictDeclaredStructureAccepted'] or meta['trailingByteLength']
                or any(slot['empty'] or slot['pixelMode'] != 3 for slot in meta['frames'])):
            raise ValueError('Expected 24 nonempty packed RGB565+A5 role-108 frames in each bank')
        items.append((name, raw, row, compressed, meta))
    return items, package, index


def source_art(stem, columns, rows, references):
    atlas = HERE / f'{stem}.png'
    receipt_path = atlas.with_suffix('.png.generation.json')
    receipt = IO['load'](receipt_path)
    for record in (receipt, receipt['prompt'], receipt['toolOutput'], *receipt['references']):
        IO['checked'](record)
    if tuple(record['file'] for record in receipt['references']) != references:
        raise ValueError('The production sheet must use the recorded project identity and motion references')
    with Image.open(atlas) as sheet:
        if (sheet.mode != 'RGBA' or sheet.getchannel('A').getextrema()[0] != 0
                or not .90 <= sheet.width / sheet.height / (columns / rows) <= 1.10):
            raise ValueError('Expected a true transparent sheet with the documented grid extent')
        images = []
        for phase in range(columns * rows):
            col, row = phase % columns, phase // columns
            x, y = col*sheet.width//columns, row*sheet.height//rows
            cell = sheet.crop((x, y, (col+1)*sheet.width//columns, (row+1)*sheet.height//rows))
            alpha = cell.getchannel('A')
            bounds = alpha.point(lambda value: 255 if value >= 56 else 0).getbbox()
            if not bounds or min(*bounds[:2], cell.width-bounds[2], cell.height-bounds[3]) < 3:
                raise ValueError(f'Foreground paint reaches neighboring {stem} cel {phase}')
            image = cell.crop(bounds)
            image.putalpha(alpha.crop(bounds).point(lambda value: value if value >= 20 else 0))
            images.append((image, {'file': atlas.name, 'bounds': [x+bounds[0], y+bounds[1], x+bounds[2], y+bounds[3]]}))
    return images, receipt_path


def relations(frames):
    mirrors = []
    for index, image in enumerate(frames):
        flipped = image.transpose(Image.Transpose.FLIP_LEFT_RIGHT).tobytes()
        mirrors.extend((index, other) for other in range(index+1, len(frames))
                       if image.size == frames[other].size and flipped == frames[other].tobytes())
    if mirrors != MIRRORS or len({(image.size, image.tobytes()) for image in frames}) != 24:
        raise ValueError('The original 24 unique frames and six East–West mirrors were not retained')


def export(raw, meta, check):
    slots = meta['frames']
    original = [CODEC['decode_native_frame'](raw, frame) for frame in slots]
    relations(original)
    references, crops, replacement = [], {}, {}
    east_sheet = (HERE/'e-master.png').relative_to(HERE.parents[2]).as_posix()
    repair, repair_receipt = source_art('e-repair', 2, 1, (REFERENCES[0], east_sheet, REFERENCES[1]))
    references.append(IO['evidence'](repair_receipt))
    for direction in ('e', 'n', 's'):
        art, receipt = source_art(f'{direction}-master', 3, 2, REFERENCES)
        references.append(IO['evidence'](receipt))
        if direction == 'e':
            art[4:6] = repair
        offset = DIRECTIONS.index(direction)*6
        for phase, (image, crop) in enumerate(art):
            index = offset+phase
            replacement[index] = image.convert('RGBa').resize(original[index].size, Image.Resampling.LANCZOS).convert('RGBA')
            crops[index] = {'direction': direction, **crop}
    for source, target in MIRRORS:
        replacement[target] = replacement[source].transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        crops[target] = {**crops[source], 'mirroredFrom': source}
    encoded, _, decoded = CODEC['replace_frames'](raw, replacement)
    relations([image for _, image in decoded])
    frames, measured = [], []
    board = Image.new('RGBA', (756, 584), '#384b42')
    draw = ImageDraw.Draw(board)
    cursor = 0
    for slot, image in decoded:
        index = slot['index']
        start = slot['pixelDataOffset']
        before = IO['coverage'](original[index].getchannel('A'))
        after = IO['coverage'](image.getchannel('A'))
        bounds, area = SHARED['measured'](before, after)
        if (raw[cursor:start] != encoded[cursor:start] or bounds > 1 or image.size != original[index].size
                or after[1]['box'][3] != before[1]['box'][3]):
            raise ValueError(f'Fixed native geometry or bottom contact changed at frame {index}')
        cursor = start + slot['pixelByteLength']
        exported = IO['persist_png'](HERE/'frames'/f'{index:02}.png', image, check)
        frames.append({'index': index, **exported})
        x, y = index%6*126, index//6*146
        dx, dy = slot['frameOffset']
        board.alpha_composite(image, (x+3+dx, y+3+dy))
        draw.text((x+4, y+3), f'{index:02} {DIRECTIONS[index//6].upper()}', fill='#f8eace')
        measured.append({'index': index, 'size': list(image.size), 'offset': slot['frameOffset'],
                         'sourceCrop': crops[index], 'maxAlphaAreaDifference': area, 'maxAlphaBoundsDifference': bounds,
                         'nativeVisibleBottomExclusive': dy+after[1]['box'][3]})
    if cursor != len(raw) or len(encoded) != len(raw):
        raise ValueError('The exact length of the native image container changed')
    contact = IO['persist_png'](HERE/'native-contact.png', board.convert('RGB'), check)
    output = IO['persist'](HERE/'jade-kite-commander.img', encoded, check)
    return output, frames, {'artMasters': references, 'contactSheet': contact, 'mirrorPairs': MIRRORS, 'frameChecks': measured}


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
                'sourcePackage': {'sha256': IO['hash_bytes'](package)}, 'sourceIndex': {'sha256': IO['hash_bytes'](index)},
                'items': sources}
    contract_record = IO['persist_json'](overlay/'source-contract.json', contract, args.check)
    manifest = overlay/'manifest.json'
    IO['persist_json'](manifest, {'schemaVersion': 1, 'purpose': 'Original Jade Kite Commander role 108 stand and walk',
        'sourceContract': contract_record, 'items': outputs, 'nativeRuntimeVerified': False, 'userVisualAccepted': False}, args.check)
    if args.fixture:
        PACKAGE['UTIL']['fixture'](args.base_data, manifest, contract, args.check)
    print('Jade Kite Commander role 108: 2 exact native paths, 48 occupied positions, 24 unique frames and six East–West mirrors.')


if __name__ == '__main__':
    main()
