"""Build the original Tang Seng and Wu Song default wait and trigger cloth banks."""

import argparse
from configparser import RawConfigParser
from dataclasses import dataclass
from pathlib import Path
import re
import runpy
import struct
from zipfile import ZipFile

from PIL import Image


HERE = Path(__file__).resolve().parent
MOTION = runpy.run_path(str(HERE.parent/'classics-sha-seng-native-actions-v1/prepare.py'))
ROOT, SOURCE, IO, NATIVE, READER, FACTORY, PREFIX, INDEXED, ROUTING, ROSTER = (
    MOTION[key] for key in ('ROOT', 'SOURCE', 'IO', 'NATIVE', 'READER', 'FACTORY', 'PREFIX', 'INDEXED', 'ROUTING', 'ROSTER')
)
ALIASES = MOTION['COMMON']['alias_indices']
ROLES = {6: 'tang-seng', 7: 'wu-song'}
CANVAS = (100, 100)
EVENTS = {'wait': (6, 11, 5), 'trigger': (2, 2, 1)}


@dataclass(frozen=True)
class Action:
    stock_sha: str
    slot_sources: tuple[int, ...]
    artwork_grid: tuple[int, int]
    foot_centers_x: tuple[int, ...]


ACTIONS = {
    (6, 'wait'): Action('8449ccf2f76256be0cb2a93020e5146357026345cdadbc530e79eacadd8f1807',
                        (0,1,0,1,0,1,6,7,8,8), (5,1), (226,656,1086,1516,1946)),
    (6, 'trigger'): Action('57ba52c5e9fe84b13981becb1e88f18cdb4e76397b9a0cee189a0ed3b46090df',
                           (0,0,2,3,4,0,6,0,8,0,10,0,8,0,14,0,8,0,8,19,20,21,22), (4,3),
                           (208,550,906,1268,208,552,898,1271,213,559,905,1262)),
    (7, 'wait'): Action('e8971bfa3352674c50192636815ee740ec090dbd8690a5709daf2bced0eb8d57',
                        tuple(range(7)), (4,2), (230,674,1117,1560,230,674,1117)),
    (7, 'trigger'): Action('7a6738d7c0580962f3227935de1b3d99778a21f0fdfb8a308547ebaeea050d6a',
                           (0,1,2,3,4,5,5,1,8,0,1,1,12,1,14,1,8,1,8,19,20,21,22), (5,3),
                           (198,510,818,1125,1447,201,528,832,1128,1441,205,514,820)),
}


def native_route(archive, entries):
    fixed = IO['read'](ROUTING)
    anchor = tuple(IO['digest'](archive.read(PREFIX + leaf)) for leaf in ('Client.exe', 'data/object.idx'))
    if anchor != (fixed['sourceClientSha256'], fixed['sourcePackageIndexSha256']):
        raise ValueError('Native role loader differs from the established action route')
    roster = {row['plannedNativeRoleId']: row['slug'] for row in IO['read'](ROSTER)['characters']}
    if {role: roster[role] for role in ROLES} != ROLES:
        raise ValueError('The approved Role6 or Role7 identity changed')
    codes = {row['slot']: row['id'] for row in fixed['items'][0]['enabledSlots']}
    configs, compiled, text = {}, set(), {}
    rule = re.compile(re.escape(PREFIX) + r'object/player/player(\d+)\.(ini|cfg)', re.I)
    loose = {member.casefold().removeprefix(PREFIX.casefold()) for member in archive.namelist()}
    for member in sorted(archive.namelist(), key=lambda item: item.casefold().endswith('.cfg')):
        match = rule.fullmatch(member)
        if match is None:
            continue
        role, ext = int(match[1]), match[2].casefold()
        raw = archive.read(member)
        if ext == 'cfg':
            if len(raw) != 532:
                raise ValueError(f'Role{role} used the wrong CFG size')
            slots = struct.unpack_from('<7I', raw, 13*28)
            configs[role] = (slots[0], *(slots[pos] for pos, _, _ in EVENTS.values()))
            compiled.add(role)
        else:
            ini = RawConfigParser()
            ini.read_string(raw.decode('gb18030'))
            configs[role] = tuple(ini.getint(key, 'cloth', fallback=0) for key in ('stand', *EVENTS))
            text[role] = {'member': member, 'sha256': IO['digest'](raw)}
    result = []
    for role, name in ROLES.items():
        cloth_id = 10001 + role * 100
        if role in compiled or configs[role][0] != cloth_id:
            raise ValueError(f'Role{role} default cloth no longer comes from the expected original INI')
        for i, (action, (_, code, increment)) in enumerate(EVENTS.items(), 1):
            native = f'object/cloth/cloth{cloth_id}_{action}.img'
            gate = configs[role][i]
            fake = f'object/cloth/cloth{gate}_{action}.img'
            variant = f'object/cloth/cloth{cloth_id}_{action}_m.img'
            owners = sorted(role for role, values in configs.items() if values[0] == cloth_id and values[i] > 0)
            if (codes[action] != code or owners != [role] or gate != cloth_id + increment
                    or native not in entries or native in loose or fake in (loose | entries.keys())):
                raise ValueError(f'{name} {action} is no longer an exclusive default action resource')
            result.append({'role': role, 'identity': name, 'action': action, 'nativePath': native,
                           'baseClothId': cloth_id, 'defaultConsumers': owners, 'gate': gate,
                           'encodedResourceId': 22 << 24 | cloth_id << 8 | code,
                           'unverifiedVariant': variant if variant in entries or variant in loose else None,
                           'sourceRoleIni': text[role], 'sourceRoleCfgAbsent': True})
    return {'schemaVersion': 1, 'sourceExeSha256': anchor[0], 'sourceIndexSha256': anchor[1],
            'routingSource': IO['record'](ROUTING), 'inisScanned': len(text), 'cfgsScanned': len(compiled), 'actions': result}


def artwork(identity, action, spec, check):
    stem = f'{identity}-{action}'
    atlas, tool = HERE/f'{stem}-master.png', HERE/f'{stem}-tool-output.txt'
    label = tool.read_text(encoding='ascii').strip()
    stamp = re.search(rb'c2pa\.created[^\d]{1,16}(20[\d:T.Z-]+Z)', atlas.read_bytes())
    identity_file = ROOT/'assets/characters/classics-masters-v1'/identity/'master-rgba.png'
    style_file = HERE.parent/'classics-sha-seng-native-actions-v1'/f'{action}-master.png'
    roster_record = IO['read'](identity_file.with_name('master.json'))['packagedMaster']
    if IO['record'](identity_file) != roster_record or stamp is None or not re.fullmatch(r'exec-[a-f0-9-]{36}\.png', label):
        raise ValueError(f'{stem} lacks original generation and reference evidence')
    positions, cels = [], []
    with Image.open(atlas) as source:
        w, h = source.size
        if source.mode != 'RGBA' or source.getchannel('A').getextrema()[0] != 0:
            raise ValueError(f'{stem} returned without true transparency')
        cols, rows = spec.artwork_grid
        for i, sole in enumerate(spec.foot_centers_x):
            row, col = divmod(i, cols)
            x, y = col*w//cols, row*h//rows
            img = source.crop((x, y, (col+1)*w//cols, (row+1)*h//rows))
            alpha = img.getchannel('A').point(lambda value: max(0, min(255, round((value-99)*255/148))))
            box = alpha.point(lambda a: 255 if a >= 36 else 0).getbbox()
            if box is None or min(*box[:2], img.width-box[2], img.height-box[3]) < 2:
                raise ValueError(f'{stem} artwork clips or is blank at cel {i}')
            img.putalpha(alpha)
            positions.append({'artCel': i, 'soleX': sole, 'cropLTRB': [x+box[0], y+box[1], x+box[2], y+box[3]]})
            cels.append((img.crop(box), sole-x-box[0]))
    receipt = IO['json_write'](HERE/f'{stem}-master.png.generation.json', {
        **IO['record'](atlas), 'provider': 'built-in image_gen', 'reportedModel': None, 'reportedQuality': None,
        'toolOutput': label, 'timestampUtc': stamp[1].decode(), 'trueAlphaRequested': True,
        'prompt': IO['record'](HERE/f'{stem}-prompt.txt'), 'references': [roster_record, IO['record'](style_file)],
        'sourceResolution': [w,h], 'cels': positions, 'sourceAlphaTaperZeroThrough': 99,
        'sourceAlphaTaperOpaqueFrom': 247,
    }, check)
    return cels, receipt


def register(cel, slot, action):
    image, toe = cel
    left, top = slot['frameOffset']
    right, bottom = left+slot['width'], top+slot['height']
    nominal_height = min(53 if action == 'wait' else 48, slot['height']-1)
    center = (left+right)//2
    scale = min(nominal_height/image.height, (slot['width']-2)/image.width,
                (center-left+2)/toe, (right-center+2)/(image.width-toe))
    dims = round(image.width*scale), round(image.height*scale)
    sole_x = round(toe*scale)
    registration_x = min(max(center-sole_x, left+1), right-dims[0]-1)
    if abs(registration_x+sole_x-center) > 4:
        raise ValueError(f'{action} frame {slot["index"]} leaves the allowed foot registration range')
    sampled = image.convert('RGBa').resize(dims, Image.Resampling.LANCZOS).convert('RGBA')
    origin = (registration_x, bottom-dims[1])
    actor = Image.new('RGBA', CANVAS)
    actor.alpha_composite(sampled, origin)
    measured = IO['alpha'](actor, 8)['bounds']
    if (measured is None or measured[0] < left or measured[1] < top or measured[2] > right
            or measured[3] > bottom or bottom-measured[3] > 1 or measured[3]-measured[1] < 35):
        raise ValueError(f'{action} original fit disagrees with native frame {slot["index"]}: {measured} outside {(left,top,right,bottom)}')
    return actor.crop((left,top,right,bottom)), {'originXY': list(origin), 'targetGroundY': bottom,
        'artSizeWH': list(dims), 'actorBoundsAlpha8': measured, 'centerShiftPx': registration_x+sole_x-center}


def build(base, check):
    original_package, _, original_index = INDEXED(SOURCE)
    package, index, entries = INDEXED(base)
    with ZipFile(SOURCE/'QQTang-Local-v1.3.4.zip') as archive:
        route = native_route(archive, original_index)
        if IO['digest'](original_package) != IO['digest'](archive.read(PREFIX+'data/object.pkg')):
            raise ValueError('The originally extracted native resource package changed')
    materials, original_arts, resources, contracts = [], [], [], []
    for row in route['actions']:
        role, identity, action, native = (row[key] for key in ('role','identity','action','nativePath'))
        spec = ACTIONS[role, action]
        stock, compressed = READER.unpack_resource(original_package, original_index[native])
        if IO['digest'](stock) != spec.stock_sha or READER.unpack_resource(package, entries[native]) != (stock, compressed):
            raise ValueError(f'Current baseline edits {native}')
        before, _ = NATIVE['inspect_native'](stock, metadata_only=True)
        slots = before['frames']
        if before['declaredCanvas'] != list(CANVAS) or before['directions'] != 1 or ALIASES(slots) != spec.slot_sources:
            raise ValueError(f'{native} source geometry or repeated images changed')
        original_cells, tool = artwork(identity, action, spec, check)
        keys = dict(zip(dict.fromkeys(spec.slot_sources), range(len(original_cells)), strict=True))
        positions = {i: register(original_cells[keys[spec.slot_sources[i]]], slot, action) for i, slot in enumerate(slots)}
        ready, after, frames = NATIVE['replace_frames'](stock, {i: value[0] for i, value in positions.items()})
        if IO['framing'](stock, slots) != IO['framing'](ready, after['frames']) or ALIASES(after['frames']) != spec.slot_sources:
            raise ValueError(f'{native} non-pixel framing or exact repeat relationships changed')
        decoded = []
        for slot, image in frames:
            i = slot['index']
            alpha = IO['measure'](image)
            if alpha['8']['bounds'][3] < image.height-1:
                raise ValueError(f'{native} frame {i} feet float after native encoding')
            decoded.append({**IO['png_write'](HERE/identity/action/f'{i:02}.png', image, check), 'index': i,
                            'sourceCel': keys[spec.slot_sources[i]], 'nativeOffset': slot['frameOffset'],
                            'decodedAlpha': alpha, **positions[i][1]})
        materials.append(IO['png_write'](HERE/f'{identity}-{action}-preview.png', MOTION['preview'](action, frames), check))
        original_arts.append(tool)
        ref = {'nativePath': native, 'sourceSha256': spec.stock_sha, 'sourcePacked': True, 'sourceLoose': False}
        resources.append({**ref, **IO['write'](HERE/identity/Path(native).name, ready, check), 'frames': decoded})
        contracts.append({**ref, 'sourceCompressedSha256': compressed, 'sourcePackageEntry': entries[native], 'metadata': before})
    directory = HERE/('stock-overlay' if base == SOURCE else 'patched-overlay')
    contract = {'schemaVersion': 1, 'sourceArchiveSha256': READER.ARCHIVE_SHA256, 'items': contracts,
                'sourcePackage': {'sha256': IO['digest'](package)}, 'sourceIndex': {'sha256': IO['digest'](index)}}
    manifest = directory/'manifest.json'
    IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': __doc__, 'items': resources, 'previews': materials,
        'originalArtwork': original_arts, 'routing': IO['json_write'](HERE/'routing-evidence.json', route, check),
        'sourceContract': IO['json_write'](directory/'source-contract.json', contract, check),
        'nativeRuntimeVerified': False, 'userVisualAccepted': False}, check)
    return manifest, contract


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-data', type=Path, default=SOURCE)
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    base = args.base_data.resolve()
    manifest, contract = build(base, args.check)
    if args.fixture:
        FACTORY['fixture'](base, manifest, contract, args.check)
    print('Tang Seng and Wu Song wait and trigger: four native resources, 63 frame positions.')


if __name__ == '__main__':
    main()
