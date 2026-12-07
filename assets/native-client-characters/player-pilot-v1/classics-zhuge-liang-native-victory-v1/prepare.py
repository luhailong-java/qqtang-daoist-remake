"""Register the Spring Zhuge Liang victory sprite in the pinned native action bank."""

import argparse
from configparser import RawConfigParser
from pathlib import Path
import re
import runpy
import struct
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
SOURCE = ROOT / '.artifacts/reference-inputs'
ARCHIVE = SOURCE / 'QQTang-Local-v1.3.4.zip'
PREFIX = 'QQTang-Local/runtime/client-patched/'
POSES = ROOT / 'assets/characters/classics-zhuge-liang-result-motion-v1/manifest.json'
ROSTER = ROOT / 'assets/characters/classics-masters-v1/roster.json'
ROUTING = HERE.parent / 'classics-native-cloth-action-routing-v1/routing-evidence.json'
IO = runpy.run_path(str(ROOT / 'assets/maps/spring-native-tutorial-bun-completion-v1/standing/native_frame_codec.py'))
FIXTURE = runpy.run_path(str(ROOT / 'assets/maps/spring-native-exploration-jade-tree-16110-v1/prepare.py'))
NATIVE = IO['NATIVE']
READER = NATIVE['reader']
CANVAS = (100, 100)
ART_ROOT = (128, 224)
PATH = 'object/cloth/cloth12001_win.img'
LAST_VERIFIED_INSTALL = ('ce35cda961498c67e3e79f887297c30cc59d7e0df3b674c768dbde6e5dd1e154',
                         'bbcfc6ed87bf9d29a69a6ef1f1aec67c54ffb342012ee49fd7e606f00ce03fb4')
SOURCE_PHASE_IDS = (0, 1, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10)
REGISTRATION = (
    ('gather', 48, 81, 86),
    ('gather', 48, 81, 87),
    ('gather', 48, 81, 87),
    ('salute', 47, 81, 87),
    ('gather', 46, 81, 86),
    ('salute', 51, 74, 87),
    ('salute', 51, 78, 87),
    ('gather', 47, 81, 87),
    ('salute', 52, 81, 87),
    ('salute', 53, 81, 87),
    ('settle', 49, 81, 87),
    ('settle', 49, 81, 86),
)


def index_paths(rows):
    return {row['path'].replace('\\', '/').lower(): row for row in rows}


def registered_route(source_index, source_package, entries):
    loader = IO['read'](ROUTING)
    roster = IO['read'](ROSTER)['characters']
    identity, = [row for row in roster if row['plannedNativeRoleId'] == 20]
    if identity['slug'] != 'zhuge-liang':
        raise ValueError('The planned Role20 character has changed')
    config_paths = re.compile(re.escape(PREFIX) + r'object/player/player(\d+)\.(ini|cfg)', re.I)
    with ZipFile(ARCHIVE) as archive:
        exe = IO['digest'](archive.read(f'{PREFIX}Client.exe'))
        source_hashes = IO['digest'](source_package), IO['digest'](source_index)
        if (exe != loader['sourceClientSha256'] or source_hashes[1] != loader['sourcePackageIndexSha256']
                or loader['clothType'] != 22
                or source_hashes != tuple(IO['digest'](archive.read(f'{PREFIX}data/object.{ext}')) for ext in ('pkg', 'idx'))):
            raise ValueError('The checked loader and extracted archive differ')
        slots, binary = {}, {}
        ini_digest = None
        for member in archive.namelist():
            match = config_paths.fullmatch(member)
            if match is None:
                continue
            role = int(match[1])
            raw = archive.read(member)
            if match[2].lower() == 'cfg':
                if len(raw) != 532:
                    raise ValueError(f'Unexpected Role{role} binary configuration')
                bank = struct.unpack_from('<7I', raw, 13 * 28)
                binary[role] = bank[0], bank[4]
                continue
            ini = RawConfigParser()
            ini.read_string(raw.decode('gb18030'))
            slots[role] = (ini.getint('stand', 'cloth', fallback=0), ini.getint('win', 'cloth', fallback=0))
            if role == 20:
                ini_digest = IO['digest'](raw)
                if dict(ini['win']) != {'cloth': '12004'}:
                    raise ValueError('Role20 victory draws an unexpected action layer')
        loose_paths = {member.lower().removeprefix(PREFIX.lower()) for member in archive.namelist()}
    used = slots | binary
    owners = sorted(role for role, (base, gate) in used.items() if base == 12001 and gate > 0)
    gate_path = 'object/cloth/cloth12004_win.img'
    optional = 'object/cloth/cloth12001_win_m.img'
    if (owners != [20] or 20 in binary or used[20] != (12001, 12004) or PATH not in entries or PATH in loose_paths
            or gate_path in (entries.keys() | loose_paths) or optional not in entries):
        raise ValueError('Role20 no longer owns the exact packed victory route')
    return {'schemaVersion': 1, 'roleId': 20, 'identity': 'zhuge-liang', 'roster': IO['record'](ROSTER),
            'iniSha256': ini_digest, 'sourceClientSha256': exe, 'loaderEvidence': IO['record'](ROUTING),
            'sourcePackageSha256': source_hashes[0], 'sourceIndexSha256': source_hashes[1],
            'scannedNumberedIni': len(slots), 'scannedNumberedCfg': len(binary), 'defaultConsumers': owners,
            'configuredWinGate': 12004, 'baseClothIdFromStand': 12001,
            'nativeActionCode': 10, 'typedAssetId': 22 << 24 | 12001 << 8 | 10, 'nativePath': PATH,
            'absentGateNumberPath': gate_path, 'optionalMonochromePath': optional,
            'optionalMonochromeSelectionVerified': False, 'runtimeVerified': False}


def source_art():
    manifest = IO['read'](POSES)
    if manifest['identity'] != 'zhuge-liang' or manifest['direction'] != 'S' or manifest['groundAnchorTopLeftPx'] != list(ART_ROOT):
        raise ValueError('The supplied poses lack the matching front identity and fixed root')
    art = {}
    for row in manifest['frames']:
        if not row['phase'].startswith('victory-'):
            continue
        path = ROOT / row['file']
        if IO['record'](path)['sha256'] != row['sha256']:
            raise ValueError(f'Original pose hash changed: {path}')
        sprite = IO['load_image'](path)
        if sprite.size != (256, 256):
            raise ValueError(f'Original pose size changed: {path}')
        art[row['phase'].removeprefix('victory-')] = sprite, {key: row[key] for key in ('file', 'sha256')}
    if set(art) != {'gather', 'salute', 'settle'}:
        raise ValueError('Expected all three original victory poses')
    return art


def align(sprite, slot, center_x, floor_y, side):
    x, y = slot['frameOffset']
    window = (x, y, x + slot['width'], y + slot['height'])
    if floor_y != window[3]:
        raise ValueError(f'Expected a different ground line for frame {slot["index"]}')
    origin = (center_x - round(ART_ROOT[0] * side / 256), floor_y - 1 - round(ART_ROOT[1] * side / 256))
    scaled = sprite.convert('RGBa').resize((side, side), Image.Resampling.LANCZOS).convert('RGBA')
    canvas = Image.new('RGBA', CANVAS)
    canvas.alpha_composite(scaled, origin)
    bounds = IO['alpha'](canvas, 8)['bounds']
    if not bounds or bounds[0] < x or bounds[1] < y or bounds[2] > window[2] or bounds[3] > floor_y:
        raise ValueError(f'Frame {slot["index"]} paint escapes the native window: {bounds}, {window}')
    return canvas.crop(window), {'artOriginXY': origin, 'actorRootXY': (center_x, floor_y), 'resampledSizePx': (side, side)}


def preview(decoded):
    board = Image.new('RGBA', (804, 662), '#29463d')
    pen = ImageDraw.Draw(board)
    for idx, (frame, raster) in enumerate(decoded):
        tile = Image.new('RGBA', CANVAS)
        tile.alpha_composite(raster, tuple(frame['frameOffset']))
        x, y = idx % 4 * 201, idx // 4 * 220
        board.alpha_composite(tile.resize((200, 200), Image.Resampling.NEAREST), (x, y + 8))
        phase, _, floor, _ = REGISTRATION[idx]
        pen.line((x + 18, y + 8 + 2 * floor, x + 181, y + 8 + 2 * floor), fill='#748874')
        pen.text((x + 12, y + 205), f'{idx:02d} {phase} | floor {floor}', fill='#f0e6cb')
    return board


def build(base, out, check):
    source_pkg, source_idx, rows = FIXTURE['package'](SOURCE)
    source_entries = index_paths(rows)
    route = registered_route(source_idx, source_pkg, source_entries)
    original, packed_hash = READER.unpack_resource(source_pkg, source_entries[PATH])
    active_pkg, active_idx, rows = FIXTURE['package'](base)
    active_entries = index_paths(rows)
    if out.name == 'verified-overlay' and (IO['digest'](active_pkg), IO['digest'](active_idx)) != LAST_VERIFIED_INSTALL:
        raise ValueError('The supplied baseline differs from the verified post-Sun/Zhao package')
    if READER.unpack_resource(active_pkg, active_entries[PATH]) != (original, packed_hash):
        raise ValueError('The proposed baseline already modified the Role20 victory path')
    meta, _ = NATIVE['inspect_native'](original, metadata_only=True)
    frames = meta['frames']
    unique = list(dict.fromkeys(frame['encodedPixelSha256'] for frame in frames))
    phase_ids = tuple(unique.index(frame['encodedPixelSha256']) for frame in frames)
    if (meta['directions'], meta['declaredCanvas'], phase_ids) != (1, list(CANVAS), SOURCE_PHASE_IDS):
        raise ValueError('Native frame shape or duplicate layout changed')

    art = source_art()
    prepared, registration = {}, {}
    for frame, (pose, center, floor, side) in zip(frames, REGISTRATION, strict=True):
        i = frame['index']
        raster, origin = align(art[pose][0], frame, center, floor, side)
        prepared[i] = raster
        registration[i] = {**origin, 'originalPose': art[pose][1], 'sourcePhaseGroup': phase_ids[i]}
    payload, after, decoded = NATIVE['replace_frames'](original, prepared)
    if IO['framing'](original, frames) != IO['framing'](payload, after['frames']):
        raise ValueError('Native non-pixel bytes changed')
    hashes = [frame['encodedPixelSha256'] for frame in after['frames']]
    uniqueness = list(dict.fromkeys(hashes))
    if tuple(uniqueness.index(value) for value in hashes) != SOURCE_PHASE_IDS:
        raise ValueError('The replacement changed the native repeated-frame order')

    decoded_files = []
    for frame, image in decoded:
        i = frame['index']
        alpha = IO['measure'](image)
        bounds = alpha['8']['bounds']
        floor = registration[i]['actorRootXY'][1]
        if not bounds or bounds[3] - bounds[1] < 45 or frame['frameOffset'][1] + bounds[3] < floor - 2:
            raise ValueError(f'Frame {i} looks too small or floats above the registered floor')
        decoded_files.append({**IO['png_write'](HERE / 'frames' / f'frame-{i:02d}.png', image, check),
                              'index': i, 'offsetXY': frame['frameOffset'], 'canvasWH': image.size,
                              'decodedAlpha': alpha, **registration[i]})
    item = {**IO['write'](HERE / 'cloth12001_win.img', payload, check), 'nativePath': PATH,
            'sourceSha256': IO['digest'](original), 'sourcePacked': True, 'sourceLoose': False, 'frames': decoded_files}
    contract = {'schemaVersion': 1, 'sourceArchiveSha256': READER.ARCHIVE_SHA256,
                'sourcePackage': {'sha256': IO['digest'](active_pkg)}, 'sourceIndex': {'sha256': IO['digest'](active_idx)},
                'items': [{'nativePath': PATH, 'sourceSha256': item['sourceSha256'], 'sourcePacked': True,
                           'sourceLoose': False, 'sourcePackageEntry': active_entries[PATH],
                           'sourceCompressedSha256': packed_hash, 'metadata': meta}]}
    manifest = out / 'manifest.json'
    IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': __doc__,
                                'sourceContract': IO['json_write'](out / 'source-contract.json', contract, check),
                                'route': IO['json_write'](HERE / 'routing-evidence.json', route, check),
                                'sourceArtwork': IO['record'](POSES),
                                'preview': IO['png_write'](HERE / 'preview.png', preview(decoded), check),
                                'nativeRuntimeVerified': False, 'userVisualAccepted': False, 'items': [item]}, check)
    return manifest, contract


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--base-data', type=Path)
    args = parser.parse_args()
    base = args.base_data.resolve() if args.base_data else SOURCE
    out = HERE / ('verified-overlay' if args.base_data else 'stock-overlay')
    manifest, contract = build(base, out, args.check)
    if args.fixture:
        FIXTURE['fixture'](base, manifest, contract, args.check)
    print(f'Zhuge Liang victory: twelve native frame positions and exact duplicate order ({out.name}).')


if __name__ == '__main__':
    main()
