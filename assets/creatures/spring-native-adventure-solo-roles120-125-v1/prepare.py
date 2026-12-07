"""Build the six dedicated Black Dragon Kingdom stand and walk graphic banks."""

import argparse
from collections import Counter, deque
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import runpy
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageDraw, ImageFilter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
WORK = runpy.run_path(str(HERE.parent / 'spring-native-copper-wheel-golem-role101-v1/prepare.py'))
PACKAGE, IO, CODEC, STOCK, PREFIX, AUDIT, AUDIT_PATH = (
    WORK[name] for name in ('PACKAGE', 'IO', 'CODEC', 'STOCK', 'PREFIX', 'AUDIT', 'AUDIT_PATH')
)
DESIGNS = {
    30072: (120, 18601, 1, 'spring-native-adventure-pair-role142-v1/30113-walk.png'),
    30073: (121, 18602, 1, 'spring-native-adventure-pair-role142-v1/30113-walk.png'),
    30074: (122, 18603, 1, 'spring-native-adventure-pair-role142-v1/30113-walk.png'),
    30075: (123, 18604, 1, 'spring-native-adventure-trio-role26-v1/30050-move.png'),
    30076: (124, 18605, 1, 'spring-native-adventure-pair-role74-113-v1/30065-half1.png'),
    30077: (125, 18606, 2, 'spring-native-adventure-pair-role140-v1/30099-half1.png'),
}
PLACEMENTS = [
    [1620, 30076, 124, 1, 1], [1621, 30072, 120, 3, 0], [1621, 30073, 121, 3, 0],
    [1621, 30074, 122, 1, 0], [1621, 30075, 123, 2, 0], [1622, 30077, 125, 1, 1],
]
ACTIONS = {'stand': ('south',), 'walk': ('east', 'north', 'west', 'south')}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def stock_bindings(catalog):
    role_ids = {design[0] for design in DESIGNS.values()}
    placements = [row for row in catalog['placements'] if row[1] in DESIGNS or row[2] in role_ids]
    require(placements == PLACEMENTS, 'Native NPC role counts or boss classification changed')
    maps = {row['mapId']: row for row in catalog['maps']}
    role_rows = {row['imageId']: row for row in catalog['imageRoles']}
    evidence = []
    with ZipFile(PACKAGE['ARCHIVE']) as archive:
        members = {name.removeprefix(PREFIX).casefold(): name
                   for name in archive.namelist() if name.startswith(PREFIX)}
        configs = {path: archive.read(member) for path, member in members.items()
                   if path.startswith('object/player/player') and path.endswith('.ini')}
        for map_id in sorted({row[0] for row in placements}):
            path = f'config/battlefield_map{map_id}.dat'
            stock_map = archive.read(members[path])
            require(IO['hash_bytes'](stock_map) == maps[map_id]['sourceSha256'], f'{path}: source hash differs')
            rows = list(AUDIT['map_records'](stock_map, maps[map_id]['declaredBytes']))
            decoded = Counter((npc, role) for npc, role, _ in rows if npc in DESIGNS or role in role_ids)
            bosses = Counter((npc, role) for npc, role, boss in rows if boss and (npc in DESIGNS or role in role_ids))
            expected = {(npc, role): count for mid, npc, role, count, _ in placements if mid == map_id}
            expected_bosses = {(npc, role): boss for mid, npc, role, _, boss in placements if mid == map_id and boss}
            require(decoded == expected and bosses == expected_bosses, f'{path}: native placements differ')
        for npc, (role, cloth, _, _) in DESIGNS.items():
            path = f'object/player/player{role}.ini'
            marker = re.compile(rb'(?im)^[ \t]*cloth[ \t]*=[ \t]*' + str(cloth).encode() + rb'[ \t]*\r?$')
            consumers = [item for item, data in configs.items() if marker.search(data)]
            present = [f'object/cloth/cloth{cloth}_{action}.img' for action in ACTIONS]
            row = role_rows[role]
            digest = IO['hash_bytes'](configs[path])
            require(consumers == [path] and len(marker.findall(configs[path])) == 8
                    and path[:-3] + 'cfg' not in members and digest == row['iniSha256']
                    and row['presentRecipeResources'] == present, f'Role {role}: dedicated cloth route differs')
            evidence.append({'npcId': npc, 'imageId': role, 'clothId': cloth, 'iniPath': path,
                             'iniSha256': digest, 'nativeResources': present})
    return evidence


def components(alpha):
    """Find visible islands without promoting nearly transparent renderer noise."""
    width, height = alpha.size
    mask = bytearray(alpha.point(lambda a: 1 if a >= 72 else 0).tobytes())
    islands = []
    for i in range(len(mask)):
        if not mask[i]:
            continue
        mask[i] = 0
        queue = deque([i])
        pixels = []
        while queue:
            j = queue.popleft()
            x, y = j % width, j // width
            pixels.append((x, y))
            for valid, neighbor in ((x > 0, j-1), (x+1 < width, j+1),
                                    (y > 0, j-width), (y+1 < height, j+width)):
                if valid and mask[neighbor]:
                    mask[neighbor] = 0
                    queue.append(neighbor)
        if len(pixels) < 8:
            continue
        xs, ys = zip(*pixels)
        islands.append((len(pixels), (min(xs), min(ys), max(xs)+1, max(ys)+1), pixels))
    return sorted(islands, key=lambda island: island[0], reverse=True)


def clean_tile(tile, name, hovering):
    alpha = tile.getchannel('A')
    islands = components(alpha)
    require(islands and islands[0][0] >= tile.width * tile.height // 20, f'{name}: no solid character')
    main_area, (left, top, right, bottom), _ = islands[0]
    accepted = set()
    shadows = []
    for i, (area, box, _) in enumerate(islands):
        x1, y1, x2, y2 = box
        near_subject = x2 >= left-4 and x1 <= right+4 and y2 >= top-4 and y1 <= bottom+4
        shadow = (hovering and x1 >= left and x2 <= right and y1 >= bottom-3
                  and y2 <= bottom+tile.height//6 and x2-x1 >= 3 * (y2-y1) and area >= 40)
        if shadow:
            shadows.append(i)
        elif near_subject and area >= max(20, main_area//120):
            accepted.add(i)
    if shadows:
        accepted.add(shadows[0])
    keep = Image.new('L', tile.size)
    drawing = ImageDraw.Draw(keep)
    for i in sorted(accepted):
        drawing.point(islands[i][2], fill=255)
    clean = ImageChops.multiply(alpha.point(lambda a: a if a >= 15 else 0), keep.filter(ImageFilter.MaxFilter(5)))
    solid = clean.point(lambda a: 255 if a >= 72 else 0).getbbox()
    require(solid and min(*solid[:2], tile.width-solid[2], tile.height-solid[3]) >= 2,
            f'{name}: character crosses its selected cell edge')
    bounds = clean.getbbox()
    sprite = tile.crop(bounds)
    sprite.putalpha(clean.crop(bounds))
    return sprite, bounds, bool(shadows)


def read_sheet(npc, phase, check, crops):
    path = HERE / f'{npc}-{phase}.png'
    _, _, version, style = DESIGNS[npc]
    prompt = HERE / f'{npc}-{phase}-prompt.txt'
    receipt = HERE / f'{npc}-{phase}-tool-output.txt'
    if phase == 'a':
        identity = ROOT / 'assets/maps/exploration/creatures' / f'{npc}-master-v{version}.png'
    else:
        identity = HERE / f'{npc}-a.png'
    style = HERE.parent / style
    override = crops.get(path.stem, {})
    cels = {}
    with Image.open(path) as sheet:
        width, height = sheet.size
        require(sheet.mode == 'RGBA' and sheet.getchannel('A').getextrema()[0] == 0,
                f'{path.name}: expected real native transparency')
        for row in range(4):
            for col in range(4 if row < 3 else 3):
                key = str(row*4+col)
                box = override.get(key, (col*width//4, row*height//4, (col+1)*width//4, (row+1)*height//4))
                picture, bounds, shadow = clean_tile(sheet.crop(box), f'{path.name}/{key}', npc in (30072, 30073))
                cels[(row, col)] = (picture, {'source': path.name, 'cell': [row, col],
                                            'cropLTRB': [value+box[i%2] for i,value in enumerate(bounds)],
                                            'separateShadowInSource': shadow})
    generation = {**IO['evidence'](path), 'provider': 'built-in image_gen',
                  'configTarget': {'product': 'ChatGPT Images 2.6', 'model': 'gpt-image-2.6-sunburst', 'quality': 'max'},
                  'submitted': {'transparentBackground': True},
                  'reportedModel': None, 'reportedQuality': None,
                  'savedAtUtc': datetime.fromtimestamp(path.stat().st_mtime, timezone.utc).isoformat(),
                  'toolOutput': receipt.read_text(encoding='ascii').strip(),
                  'prompt': IO['evidence'](prompt), 'references': [IO['evidence'](identity), IO['evidence'](style)],
                  'size': [width, height]}
    if (npc, phase) == (30072, 'a'):
        generation['hostGenerationId'] = '52688bb4-483e-4fa8-9175-10f5f6ea7600'
    IO['persist_json'](path.with_suffix('.png.generation.json'), generation, check)
    return cels


def alpha_box(image, threshold):
    return image.getchannel('A').point(lambda a: 255 if a >= threshold else 0).getbbox()


def tiles_for(action, sheets, selections):
    if action == 'stand':
        default = [(phase, 3, col) for phase in ('a', 'b') for col in range(3)]
    else:
        default = [(phase, row, col) for col in range(4) for phase in ('a', 'b') for row in range(3)]
    resolved = [tuple(selections.get(str(i), cell)) for i, cell in enumerate(default)]
    require(len(set(resolved)) == len(default), f'{action}: nonindependent source positions')
    return [sheets[phase][row, col] for phase, row, col in resolved]


def inspect_bank(native, pin, action):
    meta, _ = CODEC['inspect_native'](native, metadata_only=True)
    slots = meta['frames']
    path = pin['nativePath']
    require(IO['hash_bytes'](native) == pin['sha256'] and meta['declaredCanvas'] == pin['canvas']
            and meta['directions'] == len(ACTIONS[action]) == pin['directions']
            and len(slots) == pin['frames'] == 6*meta['directions']
            and meta['strictDeclaredStructureAccepted'] and meta['trailingByteLength'] == 0
            and all(not slot['empty'] and slot['pixelMode'] == 3 for slot in slots),
            f'{path}: pinned DIMG shape or layout changed')
    originals = [CODEC['decode_native_frame'](native, slot) for slot in slots]
    require(len({image.tobytes() for image in originals}) == len(originals),
            f'{path}: native pose uniqueness changed')
    return meta, originals


def source_banks(catalog, package, entries, npc_ids):
    raw_items = {row['path'].replace(chr(92), '/').casefold(): row for row in entries}
    pins = {resource['nativePath']: resource for resource in catalog['resources']}
    banks = {}
    for npc in npc_ids:
        role, cloth, _, _ = DESIGNS[npc]
        for action in ACTIONS:
            path = f'object/cloth/cloth{cloth}_{action}.img'
            entry, pin = raw_items[path], pins[path]
            require(pin['roles'] == [role] and not pin['otherIniRoles'],
                    f'{path}: archive bank has another owner')
            original, compressed_sha = IO['READER'].unpack_resource(package, entry)
            meta, originals = inspect_bank(original, pin, action)
            source = {'nativePath': path, 'sourceSha256': pin['sha256'], 'sourcePacked': True,
                      'sourceLoose': False, 'sourcePackageEntry': entry,
                      'sourceCompressedSha256': compressed_sha, 'metadata': meta}
            banks[npc, action] = (source, original, originals)
    return banks


def export_bank(npc, native, source, originals, action, tiles, output, check):
    meta = source['metadata']
    width, height = meta['declaredCanvas']
    slots = meta['frames']
    boxes = [alpha_box(image, 8) for image in originals]
    views = 6
    painted = {}
    targets = []
    for start in range(0, len(slots), views):
        limit = start+views
        support = boxes[start:limit]
        cels = tiles[start:limit]
        scale = min(min((right-left)/image.width, (bottom-top)/image.height)
                    for (left,top,right,bottom), (image,_) in zip(support,cels, strict=True))
        for i, ((left, top, right, bottom), (image, _)) in enumerate(zip(support, cels, strict=True), start):
            target_width = min(right-left, round(image.width*scale))
            target_height = min(bottom-top, round(image.height*scale))
            scaled = image.convert('RGBa').resize((target_width,target_height), Image.Resampling.LANCZOS).convert('RGBA')
            visible = alpha_box(scaled, 32)
            x = left+(right-left-target_width)//2
            y = min(bottom-target_height+1, bottom-visible[3])
            y = max(top, min(y, originals[i].height-target_height))
            painted[i] = Image.new('RGBA', originals[i].size)
            painted[i].paste(scaled,(x,y))
            targets.append([x,y,target_width,target_height])
    packed, _, decoded = CODEC['replace_frames'](native, painted)
    margin = max(8, 6 - min(min(slot['frameOffset']) for slot in slots))
    cell_width = max(width, max(slot['frameOffset'][0]+slot['width'] for slot in slots)) + 2*margin
    cell_height = max(height, max(slot['frameOffset'][1]+slot['height'] for slot in slots)) + 2*margin
    board = Image.new('RGBA',(cell_width*views,cell_height*len(ACTIONS[action])),'#233b35')
    labels = ImageDraw.Draw(board)
    group = output / str(npc)
    records, observations, cursor, unique = [], [], 0, set()
    for frame, image in decoded:
        i = frame['index']
        start = frame['pixelDataOffset']
        require(packed[cursor:start] == native[cursor:start] and image.size == originals[i].size,
                f'{npc} {action}/{i}: native metadata changed')
        cursor = start+frame['pixelByteLength']
        left, top, right, bottom = boxes[i]
        visible = alpha_box(image, 32)
        require(visible and left <= visible[0] < visible[2] <= right and top <= visible[1] < visible[3] <= bottom
                and bottom-visible[3] <= 3 and image.tobytes() not in unique,
                f'{npc} {action}/{i}: art is repeated, clipped, or above the allowed native baseline')
        unique.add(image.tobytes())
        records.append({'index': i, **IO['persist_png'](group/action/f'{i:02}.png',image,check)})
        offset_x, offset_y = frame['frameOffset']
        row, col = divmod(i, views)
        direction = ACTIONS[action][row]
        x, y = col*cell_width, row*cell_height
        board.alpha_composite(image,(x+margin+offset_x,y+margin+offset_y))
        labels.text((x+6,y+4),f'{direction} {col}',fill='#f1e1c0')
        observations.append({'index':i,'direction':direction,'phase':col,
                             'frameOffset':frame['frameOffset'],'originalAlphaBounds':boxes[i],
                             'paintedAlphaBounds':visible,'authoredTargetXYWH':targets[i],**tiles[i][1]})
    require(cursor == len(packed) == len(native), f'{npc} {action}: container extent changed')
    img = IO['persist'](group/Path(source['nativePath']).name,packed,check)
    grid = IO['persist_png'](group/f'{action}-contact.png',board,check)
    return {**img,'frames':records}, {'contact':grid,'frames':observations}


def build(check, fixture, binding_only, review_sources, npc_filter=None):
    catalog = IO['load'](AUDIT_PATH)
    npc_ids = (npc_filter,) if npc_filter is not None else tuple(DESIGNS)
    roles = [role for role in stock_bindings(catalog) if role['npcId'] in npc_ids]
    placements = [row for row in PLACEMENTS if row[1] in npc_ids]
    total_placements = sum(row[3] for row in placements)
    if binding_only:
        package, _, entries = PACKAGE['package'](STOCK)
        banks = source_banks(catalog, package, entries, npc_ids)
        slots = sum(len(originals) for _, _, originals in banks.values())
        print(f'{len(banks)} stock stand/walk resources, {slots} distinct draw positions, {total_placements} placements.')
        return
    decisions = HERE / 'crop-review.json'
    reviewed = json.loads(decisions.read_bytes()) if decisions.exists() else {}
    expected = [(npc, phase) for npc in npc_ids for phase in ('a', 'b')]
    ready = [(npc, phase) for npc, phase in expected if (HERE/f'{npc}-{phase}.png').exists()]
    if review_sources:
        for npc, phase in ready:
            read_sheet(npc, phase, check, reviewed.get('cells', {}))
        print(f'{len(ready)} of {len(expected)} original sheets passed transparent crop checks.')
        return
    missing = ', '.join(f'{npc}-{phase}.png' for npc, phase in expected if (npc, phase) not in ready)
    require(not missing, f'Missing original action sheets: {missing}')
    output = HERE if npc_filter is None else HERE / f'actor-{npc_filter}-overlay'
    package, index, entries = PACKAGE['package'](STOCK)
    banks = source_banks(catalog, package, entries, npc_ids)
    install_items, reports = [], []
    for npc in npc_ids:
        role, cloth, _, _ = DESIGNS[npc]
        sheets = {phase: read_sheet(npc, phase, check, reviewed.get('cells', {})) for phase in ('a','b')}
        assets = {}
        for action in ACTIONS:
            source, original, originals = banks[npc, action]
            selected = tiles_for(action, sheets, reviewed.get('selections',{}).get(str(npc),{}).get(action,{}))
            replacement, assets[action] = export_bank(npc, original, source, originals, action, selected, output, check)
            install_items.append({**{key: source[key] for key in ('nativePath', 'sourceSha256', 'sourcePacked', 'sourceLoose')},
                                  **replacement})
        reports.append({'npcId':npc,'imageId':role,'clothId':cloth,'banks':assets})
    contract = {'schemaVersion':1,'sourceArchiveSha256':AUDIT['ARCHIVE_SHA256'],
                'sourcePackage':{'sha256':IO['hash_bytes'](package)},'sourceIndex':{'sha256':IO['hash_bytes'](index)},
                'items':[source for source, _, _ in banks.values()]}
    contract_ref = IO['persist_json'](output/'source-contract.json',contract,check)
    manifest = output/'manifest.json'
    purpose = 'Original Black Dragon Kingdom stand and walk graphics'
    if npc_filter is not None:
        purpose += f' for NPC {npc_filter}'
    IO['persist_json'](manifest,{'schemaVersion':1,'purpose':purpose,
                                'sourceContract':contract_ref,'items':install_items,'nativeRuntimeVerified':False,
                                'userVisualAccepted':False},check)
    IO['persist_json'](output/'render-evidence.json',{'schemaVersion':1,'placements':placements,
                                                  'roles':roles,'rendered':reports},check)
    if fixture:
        PACKAGE['UTIL']['fixture'](STOCK,manifest,contract,check)
    slots = sum(len(item['frames']) for item in install_items)
    print(f'{len(install_items)} direct banks, {slots} independent draw positions, {total_placements} placements.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--binding-only', action='store_true')
    parser.add_argument('--review-sources', action='store_true')
    parser.add_argument('--npc', type=int, choices=DESIGNS, help='Build a separate overlay for one complete NPC.')
    args = parser.parse_args()
    build(args.check,args.fixture,args.binding_only,args.review_sources,args.npc)
