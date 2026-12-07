"""Register the ordinary Song Jiang and Zhuge Liang idle and trigger poses."""

import argparse
from configparser import RawConfigParser
from pathlib import Path
import re
import runpy
import struct
from zipfile import ZipFile

from PIL import Image


HERE = Path(__file__).resolve().parent
QUEEN = runpy.run_path(str(HERE.parent / 'classics-queen-native-actions-v1/prepare.py'))
ROOT, SONG, WIN, IO, NATIVE, READER, FIXTURE, SOURCE, PREFIX = (
    QUEEN[key] for key in ('ROOT', 'SONG', 'WIN', 'IO', 'NATIVE', 'READER', 'FIXTURE', 'SOURCE', 'PREFIX')
)
REGISTRATION = HERE / 'source-registration.json'
DELIVERIES = {
    'song-trigger': ('9-trigger', 'song-jiang', (4, 3)),
    'song-wait': ('9-wait', 'song-jiang', (2, 2)),
    'zhu-trigger': ('20-trigger', 'zhuge-liang', (5, 4)),
    'zhu-wait': ('20-wait', 'zhuge-liang', (4, 4)),
}
ACTION_CODES = {'trigger': 2, 'wait': 11}


def prove_route(action, identity, spec, package, index, entries):
    checked = WIN['registered_route'](index, package, entries)
    role, base, gate = (spec[key] for key in ('role', 'base', 'gate'))
    roster = IO['read'](WIN['ROSTER'])['characters']
    actual_identity, = (row['slug'] for row in roster if row['plannedNativeRoleId'] == role)
    if identity != actual_identity:
        raise ValueError(f'Role{role} maps to {actual_identity}')
    code = ACTION_CODES[action]
    cloth = IO['read'](WIN['ROUTING'])
    evidence = [slot for item in cloth['items'] for slot in item['enabledSlots'] if slot['slot'] == action]
    if len(evidence) != 2 or any(slot['id'] != code for slot in evidence):
        raise ValueError(f'Compiled loader has a different {action} action code')

    numbered = re.compile(re.escape(PREFIX) + r'object/player/player(\d+)\.(ini|cfg)', re.I)
    with ZipFile(WIN['ARCHIVE']) as archive:
        loose = {item.lower().removeprefix(PREFIX.lower()) for item in archive.namelist()}
        ini_rows, cfg_rows = {}, {}
        for item in archive.namelist():
            match = numbered.fullmatch(item)
            if match is None:
                continue
            number, raw = int(match[1]), archive.read(item)
            if match[2].lower() == 'cfg':
                if len(raw) != 532:
                    raise ValueError(f'Unexpected Role{number} binary configuration')
                slots = struct.unpack_from('<7I', raw, 13 * 28)
                cfg_rows[number] = slots[0], slots[spec['slot']]
                continue
            ini = RawConfigParser()
            ini.read_string(raw.decode('gb18030'))
            ini_rows[number] = ini.getint('stand', 'cloth', fallback=0), ini.getint(action, 'cloth', fallback=0)
            if number == role:
                ini_hash = IO['digest'](raw)
                if dict(ini[action]) != {'cloth': str(gate)}:
                    raise ValueError(f'Role{role} {action} has a different default layer')
    roles = ini_rows | cfg_rows
    consumers = sorted(number for number, (stand, enabled) in roles.items() if stand == base and enabled > 0)
    path = QUEEN['resource_path'](action, base)
    modifier = QUEEN['resource_path'](action + '_m', base)
    absent = QUEEN['resource_path'](action, gate)
    if (consumers != [role] or roles[role] != (base, gate) or role in cfg_rows or path != spec['nativePath']
            or modifier != spec['variantPath'] or path not in entries or path in loose or modifier not in entries
            or absent in (entries.keys() | loose)):
        raise ValueError(f'Role{role} {action} exact packed route changed')
    return {'schemaVersion': 1, 'roleId': role, 'identity': identity, 'baseClothId': base,
            'nativeActionCode': code, 'typedAssetId': 22 << 24 | base << 8 | code,
            'configuredGate': gate, 'nativePath': path, 'defaultConsumers': consumers,
            'sourceIniSha256': ini_hash, 'sourceClientSha256': checked['sourceClientSha256'],
            'loaderEvidence': checked['loaderEvidence'], 'numberedIni': len(ini_rows), 'numberedCfg': len(cfg_rows),
            'absentGateNumberPath': absent, 'unverifiedModifierPath': modifier}


def build(delivery, baseline, expected_hashes, check):
    registration, identity, grid = DELIVERIES[delivery]
    action = registration.split('-')[1]
    spec = IO['read'](REGISTRATION)[registration]
    folder = HERE / delivery
    spkg, sidx, source_entries = FIXTURE['package'](SOURCE)
    source = WIN['index_paths'](source_entries)
    route = prove_route(action, identity, spec, spkg, sidx, source)
    path = route['nativePath']
    stock, compressed = READER.unpack_resource(spkg, source[path])

    pkg, idx, active_entries = FIXTURE['package'](baseline)
    hashes = IO['digest'](pkg), IO['digest'](idx)
    if expected_hashes and hashes != expected_hashes:
        raise ValueError('The isolated baseline differs from its combined readback')
    active = WIN['index_paths'](active_entries)
    if READER.unpack_resource(pkg, active[path]) != (stock, compressed):
        raise ValueError(f'The isolated baseline already modifies {path}')
    metadata, _ = NATIVE['inspect_native'](stock, metadata_only=True)
    origin = metadata['frames']
    windows = [[*row['frameOffset'], row['width'], row['height'], row['pixelMode']] for row in origin]
    if (IO['digest'](stock) != spec['sha'] or metadata['directions'] != spec['directions']
            or metadata['declaredCanvas'] != spec['canvas'] or windows != spec['windows']
            or list(QUEEN['repeat_positions'](origin)) != spec['repeats']):
        raise ValueError(f'Source frames differ from the verified timeline of {path}')

    master = 'master-v2.png' if delivery == 'zhu-wait' else 'master-v1.png'
    art = list(QUEEN['poses'](folder, grid, master))
    images, details = {}, {}
    for row, cell in zip(origin, spec['repeats'], strict=True):
        i = row['index']
        drawn, bounds = art[cell]
        original = NATIVE['decode_native_frame'](stock, row)
        images[i], fit = QUEEN['pose_export'](action, drawn, original, i)
        details[i] = {'artCell': cell, 'sourceAlphaBoundsLTRB': bounds, **fit}
    payload, validation, decoded = NATIVE['replace_frames'](stock, images)
    native_frames = validation['frames']
    if (IO['framing'](stock, origin) != IO['framing'](payload, native_frames)
            or list(QUEEN['repeat_positions'](native_frames)) != spec['repeats']):
        raise ValueError('Native non-pixel framing or repeated-position timing changed')

    frames, stages = [], []
    for row, image in decoded:
        i = row['index']
        stage = Image.new('RGBA', spec['canvas'])
        stage.alpha_composite(image, tuple(row['frameOffset']))
        stages.append(stage)
        alpha = IO['measure'](image)
        b = alpha['8']['bounds']
        if not b or b[3] < image.height - 2 or b[3] - b[1] < image.height * .74:
            raise ValueError(f'Native silhouette has a weak fit in {path} position {i}')
        frames.append({**IO['png_write'](folder / 'frames' / f'frame-{i:02}.png', image, check),
                       'index': i, 'offsetXY': row['frameOffset'], 'nativeSize': image.size,
                       'decodedAlpha': alpha, **details[i]})
    out = folder / ('stock-overlay' if baseline == SOURCE else 'verified-overlay')
    manifest = out / 'manifest.json'
    contract = {'schemaVersion': 1, 'sourceArchiveSha256': READER.ARCHIVE_SHA256,
                'sourcePackage': {'sha256': hashes[0]}, 'sourceIndex': {'sha256': hashes[1]},
                'items': [{'nativePath': path, 'sourceSha256': spec['sha'], 'sourcePacked': True,
                           'sourceLoose': False, 'sourcePackageEntry': active[path],
                           'sourceCompressedSha256': compressed, 'metadata': metadata}]}
    item = {**IO['write'](folder / Path(path).name, payload, check), 'nativePath': path,
            'sourceSha256': spec['sha'], 'sourcePacked': True, 'sourceLoose': False, 'frames': frames}
    preview_spec = {'canvas': spec['canvas'], 'windows': [win[:4] for win in spec['windows']]}
    IO['json_write'](manifest, {'schemaVersion': 1, 'roleId': spec['role'], 'action': action,
                                'sourceRegistration': IO['record'](REGISTRATION),
                                'sourceContract': IO['json_write'](out / 'source-contract.json', contract, check),
                                'route': IO['json_write'](folder / 'routing-evidence.json', route, check),
                                'sourceArtwork': IO['record'](folder / (master + '.generation.json')),
                                'preview': IO['png_write'](folder / 'preview.png', SONG['contact'](stages, preview_spec), check),
                                'nativeRuntimeVerified': False, 'userVisualAccepted': False, 'items': [item]}, check)
    return manifest, contract, len(frames), len(set(spec['repeats']))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('delivery', choices=DELIVERIES)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--base-data', type=Path)
    parser.add_argument('--base-receipt', type=Path)
    args = parser.parse_args()
    if bool(args.base_data) != bool(args.base_receipt):
        parser.error('An alternate package requires its combined receipt')
    baseline = args.base_data.resolve() if args.base_data else SOURCE
    hashes = None
    if args.base_receipt:
        receipt = IO['read'](args.base_receipt)
        hashes = receipt['installedPackageSha256'], receipt['installedIndexSha256']
    manifest, contract, frames, unique = build(args.delivery, baseline, hashes, args.check)
    if args.fixture:
        FIXTURE['fixture'](baseline, manifest, contract, args.check)
    print(f'{args.delivery}: {frames} native positions, {unique} distinct poses ({manifest.parent.name}).')


if __name__ == '__main__':
    main()
