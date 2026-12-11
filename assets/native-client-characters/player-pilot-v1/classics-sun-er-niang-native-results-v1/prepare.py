"""Register original Sun Er Niang victory, defeat and loss artwork for Role14."""

import argparse
from configparser import RawConfigParser
from pathlib import Path
import re
import runpy
import struct
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
COMMON = runpy.run_path(str(HERE.parent/'classics-sun-shangxiang-native-results-v1/prepare.py'))
ROOT, SOURCE, IO, NATIVE, READER, FIXTURE, PREFIX, INDEXED = (
    COMMON[key] for key in ('ROOT', 'SOURCE', 'IO', 'NATIVE', 'READER', 'FIXTURE', 'PREFIX', 'INDEXED')
)
IDENTITY = ROOT/'assets/characters/classics-masters-v1/sun-er-niang/master-rgba.png'
STYLE = HERE.parent/'classics-diao-xiao-native-results-v1/diao-chan/master.png'
ROUTING = COMMON['VICTORY']['ROUTING']
ROSTER = COMMON['VICTORY']['ROSTER']
FOOT_CENTERS_X = (286, 764, 1236, 292, 764)
CELLS = {'win': (0, 1, 2), 'die': (3, 4), 'lose': (3, 4)}
FLOORS = {'win': (81, 81, 78), 'die': (80, 81), 'lose': (80, 81)}
LOSS_SHA = 'cd30d2a79979eddf9869cfc7e0e306dc8454d822d57f582966487f84eb677ddb'
ORIGINAL = {'win': '7e08cf26fad7ad18a8beb52a8ef6a132b5a6697a07e7226dfc36fc7ad85068e3',
            'die': LOSS_SHA, 'lose': LOSS_SHA}
ROLE = 14
CLOTH = 11401


def route(archive, entries):
    fixed = IO['read'](ROUTING)
    exe, index = (IO['digest'](archive.read(PREFIX + file)) for file in ('Client.exe', 'data/object.idx'))
    if (exe, index) != (fixed['sourceClientSha256'], fixed['sourcePackageIndexSha256']):
        raise ValueError('Pinned executable and original index changed')
    identity, = [value for value in IO['read'](ROSTER)['characters'] if value['plannedNativeRoleId'] == ROLE]
    if identity['slug'] != 'sun-er-niang':
        raise ValueError('The Role14 project identity changed')
    pattern = re.compile(re.escape(PREFIX) + r'object/player/player(\d+)\.(ini|cfg)', re.I)
    loose = {name.casefold().removeprefix(PREFIX.casefold()) for name in archive.namelist()}
    configurations, inis, cfgs = {}, {}, {}
    for name in sorted(archive.namelist(), key=lambda file: file.casefold().endswith('.cfg')):
        match = pattern.fullmatch(name)
        if match is None:
            continue
        role = int(match[1])
        raw = archive.read(name)
        evidence = {'archiveMember': name, 'sha256': IO['digest'](raw)}
        if match[2].casefold() == 'cfg':
            cfgs[role] = evidence
            if len(raw) != 532:
                raise ValueError(f'Unexpected CFG size for Role{role}')
            slots = struct.unpack_from('<7I', raw, 13 * 28)
            configurations[role] = (slots[0], *(slots[spec[0]] for spec in COMMON['ACTIONS'].values()))
        else:
            inis[role] = evidence
            parser = RawConfigParser()
            parser.read_string(raw.decode('gb18030'))
            configurations[role] = tuple(parser.getint(action, 'cloth', fallback=0) for action in ('stand', *CELLS))
    if ROLE in cfgs or configurations[ROLE][0] != CLOTH:
        raise ValueError('Pinned Role14 default cloth source changed')
    actions = []
    for i, (action, (_, code, delta)) in enumerate(COMMON['ACTIONS'].items(), 1):
        stock_code, = [rec['id'] for rec in fixed['items'][0]['enabledSlots'] if rec['slot'] == action]
        owners = sorted(role for role, slots in configurations.items() if slots[0] == CLOTH and slots[i] > 0)
        gate = configurations[ROLE][i]
        resource = f'object/cloth/cloth{CLOTH}_{action}.img'
        lookalike = f'object/cloth/cloth{gate}_{action}.img'
        variant = f'object/cloth/cloth{CLOTH}_{action}_m.img'
        if (code != stock_code or owners != [ROLE] or gate != CLOTH + delta
                or resource not in entries or resource in loose or lookalike in (loose | entries.keys())):
            raise ValueError(f'Role14 does not uniquely resolve the default {action} resource')
        actions.append({'action': action, 'nativePath': resource, 'defaultConsumers': owners,
                        'configuredGate': gate, 'typedResourceId': 22 << 24 | CLOTH << 8 | code,
                        'unverifiedOptionalVariant': variant if variant in entries or variant in loose else None})
    return {'schemaVersion': 1, 'identity': 'sun-er-niang', 'roleId': ROLE, 'baseCloth': CLOTH, 'actions': actions,
            'sourceRoleIni': inis[ROLE], 'sourceRoleCfgAbsent': True, 'routingSource': IO['record'](ROUTING),
            'sourceIniConsumersScanned': len(inis), 'sourceCfgConsumersScanned': len(cfgs),
            'standaloneCryPathVerified': False, 'sourceClientExeSha256': exe, 'sourceIndexSha256': index}


def artwork(check):
    source, tool_output = HERE/'master.png', HERE/'tool-output.txt'
    tool_file = tool_output.read_text(encoding='ascii').strip()
    created = re.search(rb'c2pa\.created[^\d]{1,16}(20[\d:T.Z-]+Z)', source.read_bytes())
    identity = IO['read'](IDENTITY.with_name('master.json'))['packagedMaster']
    if created is None or IO['record'](IDENTITY) != identity or not re.fullmatch(r'exec-[a-f0-9-]{36}\.png', tool_file):
        raise ValueError('Identity reference or original image provider output changed')
    cels, crops = [], []
    with Image.open(source) as image:
        size = image.size
        if size != (1536, 1024) or image.mode != 'RGBA' or image.getchannel('A').getextrema() != (0, 254):
            raise ValueError('Expected the reviewed true-alpha 3 × 2 original sheet')
        w, h = size
        for index, root_x in enumerate(FOOT_CENTERS_X):
            row, col = divmod(index, 3)
            x, y = col * w // 3, row * h // 2
            cell = image.crop((x, y, x + w//3, y + h//2))
            alpha = cell.getchannel('A').point(lambda value: max(0, min(255, round((value - 99) * 255 / 148))))
            bounds = alpha.point(lambda value: 255 if value >= 36 else 0).getbbox()
            if bounds is None or min(*bounds[:2], cell.width - bounds[2], cell.height - bounds[3]) < 2:
                raise ValueError(f'Original Sun Er Niang pose {index} clips its cel')
            cell.putalpha(alpha)
            cels.append((cell.crop(bounds), root_x - x - bounds[0]))
            crops.append([x + bounds[0], y + bounds[1], x + bounds[2], y + bounds[3]])
    receipt = IO['json_write'](HERE/'master.png.generation.json', {
        **IO['record'](source), 'provider': 'built-in image_gen', 'reportedModel': None, 'reportedQuality': None,
        'generatedAtUtc': created[1].decode('ascii'), 'toolOutput': tool_file, 'transparentBackgroundRequested': True,
        'size': list(size), 'references': [identity, IO['record'](STYLE)], 'prompt': IO['record'](HERE/'prompt.txt'),
        'toolOutputReceipt': IO['record'](tool_output), 'celCropsLTRB': crops, 'feetX': list(FOOT_CENTERS_X),
        'sourceAlphaTaper': {'zeroThrough': 99, 'opaqueFrom': 247},
    }, check)
    return cels, receipt


def preview(rows):
    board = Image.new('RGBA', (552, 328), '#29443c')
    draw = ImageDraw.Draw(board)
    for j, (action, frames) in enumerate(rows):
        for i, (slot, image) in enumerate(frames):
            x, y = i * 184, j * 164
            logical = Image.new('RGBA', (100, 100))
            logical.alpha_composite(image, tuple(slot['frameOffset']))
            board.alpha_composite(logical.resize((150, 150), Image.Resampling.NEAREST), (x + 12, y + 4))
            floor = slot['frameOffset'][1] + slot['height']
            draw.line((x+22, y+4+round(floor*1.5), x+154, y+4+round(floor*1.5)), fill='#698171')
            draw.text((x+16, y+143), f'{action} {i} (y{floor})', fill='#f7e3b9')
    return board


def build(base, check):
    stock, _, stock_entries = INDEXED(SOURCE)
    package, index, entries = INDEXED(base)
    with ZipFile(SOURCE/'QQTang-Local-v1.3.4.zip') as archive:
        binding = route(archive, stock_entries)
        if IO['digest'](stock) != IO['digest'](archive.read(PREFIX+'data/object.pkg')):
            raise ValueError('Local original package disagrees with fixed source')
    cels, art = artwork(check)
    resources, contracts, reviews, encoded = [], [], [], {}
    for proof in binding['actions']:
        action, name = proof['action'], proof['nativePath']
        raw, compressed = READER.unpack_resource(stock, stock_entries[name])
        if IO['digest'](raw) != ORIGINAL[action] or READER.unpack_resource(package, entries[name]) != (raw, compressed):
            raise ValueError(f'Proposed baseline already changes {name}')
        metadata, _ = NATIVE['inspect_native'](raw, metadata_only=True)
        slots = metadata['frames']
        if (metadata['declaredCanvas'], metadata['directions'], tuple(f['frameOffset'][1] + f['height'] for f in slots)) != (
                [100, 100], 1, FLOORS[action]) or COMMON['alias_indices'](slots) != tuple(range(len(CELLS[action]))):
            raise ValueError(f'Pinned native positions or anchored elevation changed for {name}')
        height = 53 if action == 'win' else 58
        placed = {i: COMMON['register'](cels[cell], slot, height)
                  for i, (slot, cell) in enumerate(zip(slots, CELLS[action], strict=True))}
        candidate, layout, frames = NATIVE['replace_frames'](raw, {i: image for i, (image, _) in placed.items()})
        if IO['framing'](raw, slots) != IO['framing'](candidate, layout['frames']) or COMMON['alias_indices'](layout['frames']) != tuple(range(len(slots))):
            raise ValueError(f'Prepared image contents or source framing changed for {name}')
        result = []
        for slot, frame in frames:
            i = slot['index']
            alpha = IO['measure'](frame)
            if alpha['8']['bounds'][3] < frame.height - 1:
                raise ValueError(f'Original feet float in decoded {name} frame {i}')
            result.append({**IO['png_write'](HERE/action/f'{i:02}.png', frame, check), 'index': i,
                           'motherCel': CELLS[action][i], 'releasedAlpha': alpha, **placed[i][1]})
        ref = {'nativePath': name, 'sourcePacked': True, 'sourceLoose': False, 'sourceSha256': ORIGINAL[action]}
        resources.append({**ref, **IO['write'](HERE/Path(name).name, candidate, check), 'frames': result})
        contracts.append({**ref, 'sourcePackageEntry': entries[name], 'sourceCompressedSha256': compressed,
                          'metadata': metadata})
        if action != 'lose':
            reviews.append((action, frames))
        encoded[action] = candidate
    if encoded['die'] != encoded['lose']:
        raise ValueError('The loss and defeat byte alias ceased to match')
    output = HERE/('stock-overlay' if base == SOURCE else 'patched-overlay')
    data = {'schemaVersion': 1, 'sourceArchiveSha256': READER.ARCHIVE_SHA256, 'items': contracts,
            'sourcePackage': {'sha256': IO['digest'](package)}, 'sourceIndex': {'sha256': IO['digest'](index)}}
    manifest = output/'manifest.json'
    IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': __doc__, 'items': resources, 'sourceArtwork': art,
        'sourceContract': IO['json_write'](output/'source-contract.json', data, check),
        'routing': IO['json_write'](HERE/'routing-evidence.json', binding, check),
        'preview': IO['png_write'](HERE/'preview.png', preview(reviews), check),
        'nativeRuntimeVerified': False, 'userVisualAccepted': False}, check)
    return manifest, data


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('--check', action='store_true')
    args.add_argument('--fixture', action='store_true')
    args.add_argument('--base-data', type=Path, default=SOURCE)
    flags = args.parse_args()
    base = flags.base_data.resolve()
    manifest, contract = build(base, flags.check)
    if flags.fixture:
        FIXTURE['fixture'](base, manifest, contract, flags.check)
    print('Verified Role14 original victory, defeat and loss in 3 native resources and 7 source frame positions.')


if __name__ == '__main__':
    main()
