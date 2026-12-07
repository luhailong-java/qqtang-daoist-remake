"""Register Sha Seng’s original ordinary native cloth actions in isolated overlays."""

import argparse
from configparser import RawConfigParser
from dataclasses import dataclass
from pathlib import Path
import re
import runpy
import struct
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
COMMON = runpy.run_path(str(HERE.parent/'classics-sun-shangxiang-native-results-v1/prepare.py'))
ROOT, SOURCE, IO, NATIVE, READER, FACTORY, PREFIX, INDEXED = (
    COMMON[key] for key in ('ROOT', 'SOURCE', 'IO', 'NATIVE', 'READER', 'FIXTURE', 'PREFIX', 'INDEXED')
)
ROSTER, ROUTING = COMMON['VICTORY']['ROSTER'], COMMON['VICTORY']['ROUTING']
IDENTITY = ROOT/'assets/characters/classics-masters-v1/sha-seng/master-rgba.png'
ROLE, CLOTH = 21, 12101
RESULTS = ('win', 'die', 'lose')
GAMEPLAY = ('wait', 'trigger')


@dataclass(frozen=True)
class Action:
    gate_slot: int
    action_code: int
    gate_increment: int
    stock_sha: str
    canvas: tuple[int, int]
    slot_sources: tuple[int, ...]
    artwork_grid: tuple[int, int]
    style: str
    foot_centers_x: tuple[int, ...] = ()
    artwork_rows: tuple[int, ...] = ()


ACTIONS = {
    'win': Action(4, 10, 3, 'a6340a90bdf555e524eec8f0bee427843ee2a8b71c29fc9a4e9079264c61e146',
                  (100, 100), (*range(19), 11), (5, 4),
                  'assets/native-client-characters/player-pilot-v1/classics-sun-shangxiang-native-results-v1/master.png',
                  (144, 422, 696, 974, 1250, 145, 422, 698, 974, 1250, 144, 421, 697, 974, 1250, 144, 422, 698, 974)),
    'die': Action(3, 6, 4, '1f6d523f0909b050ec51d258898636ef02bbf3e34d1d83cdebe2975837a7aeab',
                  (100, 150), tuple(range(9)), (3, 3), 'assets/creatures/spring-native-adventure-late-roles81-136-v1/30067-ends.png',
                  (241, 636, 1030, 242, 636, 1030, 243, 636, 1032), (0, 402, 796, 1216)),
    'lose': Action(5, 8, 4, 'fab694a199b73c82d736134bbea787faa77448da20cf07dec164f156a31d5494',
                   (100, 100), tuple(range(3)), (3, 1),
                   'assets/native-client-characters/player-pilot-v1/classics-sun-er-niang-native-results-v1/master.png', (410, 1089, 1768)),
    'wait': Action(6, 11, 5, '4a3238c79c18c827c3b94aa05fc092499040a41e6075b0c75e5e19a8aa175d55',
                   (100, 100), (*range(10), 0), (5, 2),
                   'assets/native-client-characters/player-pilot-v1/classics-lin-idle-v1/master-poses.png'),
    'trigger': Action(2, 2, 1, 'edf8b8a3d552a5266b7ffcf0148babcd5d153010e4f29359eea9cbde7ed18cd1',
                      (100, 100), (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 5, 12, 1, 14, 9, 16, 5, 18, 19, 20, 21, 22),
                      (5, 4), 'assets/native-client-characters/player-pilot-v1/classics-lin-trigger-v1/master-guard.png'),
}


def routing(archive, source_entries, scope):
    fixed = IO['read'](ROUTING)
    exe, index = (IO['digest'](archive.read(PREFIX + leaf)) for leaf in ('Client.exe', 'data/object.idx'))
    if (exe, index) != (fixed['sourceClientSha256'], fixed['sourcePackageIndexSha256']):
        raise ValueError('The source role executable and index changed')
    codes = {row['slot']: row['id'] for row in fixed['items'][0]['enabledSlots']}
    enrolled = {row['plannedNativeRoleId']: row['slug'] for row in IO['read'](ROSTER)['characters']}
    if enrolled[ROLE] != 'sha-seng':
        raise ValueError('Role21 no longer refers to Sha Seng in the approved roster')
    aliases = {member.casefold().removeprefix(PREFIX.casefold()) for member in archive.namelist()}
    rule = re.compile(re.escape(PREFIX) + r'object/player/player(\d+)\.(ini|cfg)', re.I)
    ini, cfg, bindings = {}, {}, {}
    for member in sorted(archive.namelist(), key=lambda name: name.casefold().endswith('.cfg')):
        key = rule.fullmatch(member)
        if key is None:
            continue
        role, ext = int(key[1]), key[2].casefold()
        raw = archive.read(member)
        entry = {'archiveMember': member, 'sha256': IO['digest'](raw)}
        if ext == 'cfg':
            if len(raw) != 532:
                raise ValueError(f'Unexpected compiled role size for Role{role}')
            cfg[role] = entry
            values = struct.unpack_from('<7I', raw, 13 * 28)
            bindings[role] = (values[0], *(values[ACTIONS[action].gate_slot] for action in scope))
        else:
            ini[role] = entry
            parsed = RawConfigParser()
            parsed.read_string(raw.decode('gb18030'))
            bindings[role] = tuple(parsed.getint(action, 'cloth', fallback=0) for action in ('stand', *scope))
    if ROLE in cfg or bindings[ROLE][0] != CLOTH:
        raise ValueError('Expected Sha Seng’s exclusive default Role21 text config')
    selected = []
    for i, action in enumerate(scope, 1):
        spec = ACTIONS[action]
        path = f'object/cloth/cloth{CLOTH}_{action}.img'
        gate = bindings[ROLE][i]
        lookalike = f'object/cloth/cloth{gate}_{action}.img'
        variant = f'object/cloth/cloth{CLOTH}_{action}_m.img'
        owners = sorted(role for role, values in bindings.items() if values[0] == CLOTH and values[i] > 0)
        if (codes[action] != spec.action_code or owners != [ROLE] or gate != CLOTH + spec.gate_increment
                or path not in source_entries or path in aliases or lookalike in (source_entries.keys() | aliases)):
            raise ValueError(f'Expected a unique unshadowed default Sha Seng route for {action}')
        selected.append({'action': action, 'nativePath': path, 'stockSha': spec.stock_sha, 'defaultConsumers': owners,
                         'actionGate': gate, 'encodedResourceId': 22 << 24 | CLOTH << 8 | spec.action_code,
                         'unverifiedVariant': variant if variant in source_entries or variant in aliases else None})
    return {'schemaVersion': 1, 'roleId': ROLE, 'identity': 'sha-seng', 'baseClothId': CLOTH,
            'sourceRoleIni': ini[ROLE], 'sourceRoleCfgAbsent': True, 'iniConsumersScanned': len(ini),
            'cfgConsumersScanned': len(cfg), 'sourceClientExeSha256': exe, 'sourceIndexSha256': index,
            'clothPathEvidence': IO['record'](ROUTING), 'standaloneCryRouteVerified': False, 'actions': selected}


def artwork(action, check):
    spec = ACTIONS[action]
    filename = HERE/f'{action}-master.png'
    tool = HERE/f'{action}-tool-output.txt'
    raw_output = tool.read_text(encoding='ascii').strip()
    timestamp = re.search(rb'c2pa\.created[^\d]{1,16}(20[\d:T.Z-]+Z)', filename.read_bytes())
    if timestamp is None or not re.fullmatch(r'exec-[a-f0-9-]{36}\.png', raw_output):
        raise ValueError(f'Missing original image provider metadata for {action}')
    atlas_cels, crop_evidence = [], []
    with Image.open(filename) as source:
        width, height = source.size
        if source.mode != 'RGBA' or source.getchannel('A').getextrema()[0] != 0:
            raise ValueError(f'Expected original transparent artwork for {action}')
        cols, rows = spec.artwork_grid
        row_cuts = spec.artwork_rows or tuple(height * row // rows for row in range(rows + 1))
        if row_cuts[-1] != height:
            raise ValueError(f'Original canvas height altered for {action}')
        for i in range(len(set(spec.slot_sources))):
            row, col = divmod(i, cols)
            x, y = col * width // cols, row_cuts[row]
            tile = source.crop((x, y, (col + 1) * width // cols, row_cuts[row + 1]))
            alpha = tile.getchannel('A').point(lambda value: max(0, min(255, round((value-99)*255/148))))
            box = alpha.point(lambda a: 255 if a >= 36 else 0).getbbox()
            if not box or min(*box[:2], tile.width - box[2], tile.height - box[3]) < 2:
                raise ValueError(f'Clipped or empty original {action} cel {i} with bounds {box}')
            if spec.foot_centers_x:
                root_x = spec.foot_centers_x[i] - x
            else:
                feet = alpha.crop((0, box[3] - max(5, tile.height//28), tile.width, box[3])).point(lambda a: 255 if a >= 90 else 0).getbbox()
                if feet is None:
                    raise ValueError(f'Missing visible feet for {action} cel {i}')
                root_x = (feet[0] + feet[2]) // 2
            tile.putalpha(alpha)
            atlas_cels.append((tile.crop(box), root_x - box[0]))
            crop_evidence.append({'atlasCel': i, 'cropLTRB': [x + box[0], y + box[1], x + box[2], y + box[3]], 'feetX': x + root_x})
    identity = IO['read'](IDENTITY.with_name('master.json'))['packagedMaster']
    if IO['record'](IDENTITY) != identity:
        raise ValueError('The approved Sha Seng original master changed')
    receipt = IO['json_write'](HERE/f'{action}-master.png.generation.json', {
        **IO['record'](filename), 'sourceTool': 'built-in image_gen', 'reportedModel': None, 'reportedQuality': None,
        'nativeTransparentBackgroundRequested': True, 'generatedAtUtc': timestamp[1].decode('ascii'),
        'output': raw_output, 'toolReceipt': IO['record'](tool), 'prompt': IO['record'](HERE/f'{action}-prompt.txt'),
        'actualReferences': [identity, IO['record'](ROOT/spec.style)], 'sheetSizeWH': [width, height],
        'sourceRows': list(row_cuts), 'cels': crop_evidence, 'alphaTaperZeroThrough': 99, 'alphaTaperOpaqueFrom': 247,
    }, check)
    return atlas_cels, receipt


def register(action, cel, slot, source):
    picture, toe = cel
    spec = ACTIONS[action]
    left, top = slot['frameOffset']
    right, bottom = left + slot['width'], top + slot['height']
    center_x = (left + right) // 2 if action == 'trigger' else 50
    width, height = picture.size
    nominal = 51 if action == 'wait' else 47 if action == 'trigger' else min(slot['height']-1, 64)
    # The win spark extents vary above a constant-size actor. Keep one body scale across those cels.
    artwork_scale = 50 / 227 if action == 'win' else nominal / height
    factor = min(artwork_scale, (center_x - left - 1) / toe, (right - center_x - 1) / (width - toe))
    size = round(width * factor), round(height * factor)
    character = picture.convert('RGBa').resize(size, Image.Resampling.LANCZOS).convert('RGBA')
    opacity = source.getchannel('A').getextrema()[1]
    if action == 'die':
        alpha = character.getchannel('A')
        peak = alpha.getextrema()[1]
        character.putalpha(alpha.point(lambda value: round(value * opacity / peak)))
    origin = (center_x - round(toe * factor), bottom - size[1])
    canvas = Image.new('RGBA', spec.canvas)
    canvas.alpha_composite(character, origin)
    visible = IO['alpha'](canvas, 8)['bounds']
    if (not visible or visible[0] < left or visible[1] < top or visible[2] > right or visible[3] > bottom
            or bottom-visible[3] > 2 or visible[3]-visible[1] < 40):
        raise ValueError(f'{action} frame {slot["index"]} clips or strays from the native window: {visible}')
    return canvas.crop((left, top, right, bottom)), {'artOriginXY': list(origin), 'soleY': bottom,
        'artSizeWH': list(size), 'visibleActorBounds': visible, 'sourcePeakAlpha': opacity}


def preview(action, frames):
    w, h = ACTIONS[action].canvas
    cols = min(6, len(frames))
    rows = (len(frames) + cols - 1) // cols
    board = Image.new('RGBA', (cols*(w+8), rows*(h+26)), '#29453b')
    draw = ImageDraw.Draw(board)
    for i, (slot, image) in enumerate(frames):
        dx, dy = slot['frameOffset']
        x, y = i % cols * (w+8), i // cols * (h+26)
        board.alpha_composite(image, (x+4+dx, y+dy))
        draw.text((x+8, y+h+4), f'{action} {i:02}', fill='#f7eac5')
    return board


def bake(base, how, check):
    scope = RESULTS if how == 'results' else GAMEPLAY if how == 'gameplay' else (*RESULTS, *GAMEPLAY)
    origin_pkg, _, origin_index = INDEXED(SOURCE)
    pkg, idx, current = INDEXED(base)
    with ZipFile(SOURCE/'QQTang-Local-v1.3.4.zip') as archive:
        route = routing(archive, origin_index, scope)
        if IO['digest'](origin_pkg) != IO['digest'](archive.read(PREFIX+'data/object.pkg')):
            raise ValueError('Original resource package differs from frozen archive')
    items, contracts, previews, sources = [], [], [], []
    for path in route['actions']:
        action, filename = path['action'], path['nativePath']
        spec = ACTIONS[action]
        cels, original_art = artwork(action, check)
        sources.append(original_art)
        raw, compressed = READER.unpack_resource(origin_pkg, origin_index[filename])
        if IO['digest'](raw) != spec.stock_sha or READER.unpack_resource(pkg, current[filename]) != (raw, compressed):
            raise ValueError(f'Target baseline changed for {filename}')
        meta, _ = NATIVE['inspect_native'](raw, metadata_only=True)
        slots = meta['frames']
        if (tuple(meta['declaredCanvas']), meta['directions'], COMMON['alias_indices'](slots)) != (spec.canvas, 1, spec.slot_sources):
            raise ValueError(f'{action} native window count and position order differ from the source')
        paint_indices = dict(zip(dict.fromkeys(spec.slot_sources), range(len(cels)), strict=True))
        own = {i: register(action, cels[paint_indices[spec.slot_sources[i]]], slot, NATIVE['decode_native_frame'](raw, slot))
               for i, slot in enumerate(slots)}
        actual, fields, images = NATIVE['replace_frames'](raw, {i: part[0] for i, part in own.items()})
        if IO['framing'](raw, slots) != IO['framing'](actual, fields['frames']) or COMMON['alias_indices'](fields['frames']) != spec.slot_sources:
            raise ValueError(f'{action} frame geometry, metadata or source aliases are no longer preserved')
        refs = {'nativePath': filename, 'sourcePacked': True, 'sourceLoose': False, 'sourceSha256': spec.stock_sha}
        frames = []
        for slot, image in images:
            i = slot['index']
            if action == 'die' and image.getchannel('A').getextrema()[1] != own[i][1]['sourcePeakAlpha']:
                raise ValueError(f'Ghost peak alpha mismatch at position {i}')
            frames.append({**IO['png_write'](HERE/action/f'{i:02}.png', image, check), 'index': i,
                           'originalArtCel': paint_indices[spec.slot_sources[i]], 'nativeOffsetXY': slot['frameOffset'],
                           'decodedAlpha': IO['measure'](image), **own[i][1]})
        items.append({**refs, **IO['write'](HERE/Path(filename).name, actual, check), 'frames': frames})
        contracts.append({**refs, 'sourcePackageEntry': current[filename], 'sourceCompressedSha256': compressed, 'metadata': meta})
        previews.append(IO['png_write'](HERE/f'{action}-preview.png', preview(action, images), check))
    provenance = {'schemaVersion': 1, 'sourceArchiveSha256': READER.ARCHIVE_SHA256,
                  'sourcePackage': {'sha256': IO['digest'](pkg)}, 'sourceIndex': {'sha256': IO['digest'](idx)}, 'items': contracts}
    directory = HERE/f'{how}-{ "stock" if base == SOURCE else "patched" }-overlay'
    manifest = directory/'manifest.json'
    IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': __doc__, 'items': items, 'originalArt': sources,
        'sourceContract': IO['json_write'](directory/'source-contract.json', provenance, check), 'previews': previews,
        'routing': IO['json_write'](directory/'routing-evidence.json', route, check),
        'nativeRuntimeVerified': False, 'userVisualAccepted': False}, check)
    return manifest, provenance


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--scope', choices=('results', 'gameplay', 'all'), default='results')
    parser.add_argument('--base-data', type=Path, default=SOURCE)
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    base = args.base_data.resolve()
    manifest, data = bake(base, args.scope, args.check)
    if args.fixture:
        FACTORY['fixture'](base, manifest, data, args.check)
    items = IO['read'](manifest)['items']
    print(f'Sha Seng Role21 {args.scope}: {len(items)} native resources, {sum(len(row["frames"]) for row in items)} frame positions.')


if __name__ == '__main__':
    main()
