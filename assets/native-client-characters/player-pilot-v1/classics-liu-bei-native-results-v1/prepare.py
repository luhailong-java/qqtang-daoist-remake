"""Fit Liu Bei's original celebration and shared crying action to his three native routes."""

import argparse
from configparser import RawConfigParser
from pathlib import Path
import re
import runpy
import struct
from zipfile import ZipFile

from PIL import Image


HERE = Path(__file__).resolve().parent
SONG = runpy.run_path(str(HERE.parent / 'classics-song-jiang-native-results-v1/prepare.py'))
WIN, IO, NATIVE, READER, FIXTURE, SOURCE, PREFIX = (
    SONG[key] for key in ('WIN', 'IO', 'NATIVE', 'READER', 'FIXTURE', 'SOURCE', 'PREFIX')
)
ROLE, CLOTH = 13, 11301
ACTIONS = {'win': (4, 10, 11304), 'die': (3, 6, 11305), 'lose': (5, 8, 11305)}
SPEC = {
    'win': {'actions': ('win',), 'phases': ('smile', 'gather', 'jump'), 'aliasPattern': (0, 1, 2),
            'sourceSha256': '7c93e40af6f9c015f5785351026b431826c455b0ffde8af047331abc8375cddf',
            'canvas': (100, 100), 'windows': ((32, 19, 36, 62), (32, 22, 36, 59), (32, 12, 36, 62))},
    'lose': {'actions': ('die', 'lose'), 'phases': ('thin-tears', 'full-tears'), 'aliasPattern': (0, 1, 0, 1),
             'sourceSha256': '61f7cbdc2c2270b31f387fd0c6bd29e2b1d89e3322cf99f758515df309fb05b0',
             'canvas': (100, 100), 'windows': ((15, 28, 70, 53), (13, 31, 74, 50), (15, 28, 70, 53), (13, 31, 74, 50))},
}


def path_for(action, cloth=CLOTH):
    return f'object/cloth/cloth{cloth}_{action}.img'


def prove_routes(pkg, idx, files):
    loader = WIN['registered_route'](idx, pkg, files)
    roster = IO['read'](WIN['ROSTER'])['characters']
    identity, = (row['slug'] for row in roster if row['plannedNativeRoleId'] == ROLE)
    if identity != 'liu-bei':
        raise ValueError('Unexpected character for fixed Role13')
    numbered = re.compile(re.escape(PREFIX) + r'object/player/player(\d+)\.(ini|cfg)', re.I)
    with ZipFile(WIN['ARCHIVE']) as archive:
        loose = {member.lower().removeprefix(PREFIX.lower()) for member in archive.namelist()}
        text, binary = {}, {}
        for member in archive.namelist():
            match = numbered.fullmatch(member)
            if match is None:
                continue
            role = int(match[1])
            raw = archive.read(member)
            if match[2].lower() == 'cfg':
                fields = struct.unpack_from('<7I', raw, 13 * 28)
                binary[role] = {action: (fields[0], fields[slot]) for action, (slot, _, _) in ACTIONS.items()}
                continue
            ini = RawConfigParser()
            ini.read_string(raw.decode('gb18030'))
            base = ini.getint('stand', 'cloth', fallback=0)
            text[role] = {action: (base, ini.getint(action, 'cloth', fallback=0)) for action in ACTIONS}
            if role == ROLE:
                ini_sha = IO['digest'](raw)
                if any(dict(ini[action]) != {'cloth': str(gate)} for action, (_, _, gate) in ACTIONS.items()):
                    raise ValueError('The source Role13 outcome uses a different layer')
        script = archive.read(f'{PREFIX}object/player/player.py')
        for word, code in ((b'actDie', b'6'), (b'actCry', b'8')):
            if not re.search(rb'(?m)^' + word + rb'[ \t]*=[ \t]*' + code + rb'[ \t]*\r?$', script):
                raise ValueError('Native action identifiers changed')
    roles = text | binary
    routes = {}
    for action, (_, code, gate) in ACTIONS.items():
        owners = sorted(role for role, binding in roles.items()
                        if binding[action][0] == CLOTH and binding[action][1] > 0)
        resource = path_for(action)
        absent = path_for(action, gate)
        variant = path_for(action + '_m')
        if (owners != [ROLE] or roles[ROLE][action] != (CLOTH, gate) or resource not in files or resource in loose
                or absent in (files.keys() | loose) or variant not in files):
            raise ValueError(f'Role13 no longer exclusively owns {resource}')
        routes[action] = {'nativePath': resource, 'nativeActionCode': code, 'configuredGate': gate,
                          'typedAssetId': 22 << 24 | CLOTH << 8 | code, 'defaultConsumers': owners,
                          'absentGateNumberPath': absent, 'unverifiedMonochromePath': variant}
    cry = path_for('cry')
    shared = [READER.unpack_resource(pkg, files[path_for(action)])[0] for action in ('die', 'lose', 'cry')]
    if any(raw != shared[0] for raw in shared[1:]):
        raise ValueError('The fixed source no longer shares one DIMG for die, lose and cry')
    return {'schemaVersion': 1, 'roleId': ROLE, 'identity': identity, 'baseClothIdFromStand': CLOTH,
            'sourceIniSha256': ini_sha, 'sourceScriptSha256': IO['digest'](script),
            'loaderEvidence': loader['loaderEvidence'], 'sourceClientSha256': loader['sourceClientSha256'],
            'numberedIni': len(text), 'numberedCfg': len(binary), 'routes': routes,
            'separateCrySourceAlias': cry, 'sharedSourcePayloadSha256': IO['digest'](shared[0]),
            'independentCryLoadingVerified': False}


def repeated_pattern(rows):
    unique = []
    for row in rows:
        checksum = row['encodedPixelSha256']
        if checksum not in unique:
            unique.append(checksum)
        yield unique.index(checksum)


def register_cry(sprite, stock):
    width, height = stock.size
    scaled_width = min(width, round(sprite.width * height / sprite.height * 1.20))
    raster = sprite.convert('RGBa').resize((scaled_width, height), Image.Resampling.LANCZOS).convert('RGBA')
    canvas = Image.new('RGBA', stock.size)
    canvas.alpha_composite(raster, ((width - scaled_width) // 2, 0))
    return canvas, {'scaleRatioXToY': (scaled_width / sprite.width) / (height / sprite.height),
                    'scaledDimensions': (scaled_width, height)}


def build(group, base, receipt_hashes, check):
    spec = SPEC[group]
    folder = HERE / group
    out = folder / ('stock-overlay' if base == SOURCE else 'verified-overlay')
    spkg, sidx, rows = FIXTURE['package'](SOURCE)
    source = WIN['index_paths'](rows)
    route = prove_routes(spkg, sidx, source)
    pkg, idx, rows = FIXTURE['package'](base)
    hashes = IO['digest'](pkg), IO['digest'](idx)
    if receipt_hashes and hashes != receipt_hashes:
        raise ValueError('Isolated baseline differs from its combined readback')
    active = WIN['index_paths'](rows)
    native_paths = tuple(path_for(action) for action in spec['actions'])
    original_entries = [READER.unpack_resource(spkg, source[resource]) for resource in native_paths]
    if any(READER.unpack_resource(pkg, active[resource]) != stock
           for resource, stock in zip(native_paths, original_entries, strict=True)):
        raise ValueError('A scoped Role13 route was already altered in the proposed baseline')
    original = original_entries[0][0]
    if any(raw != original for raw, _ in original_entries):
        raise ValueError('The action routes require distinct art rather than a shared replacement')
    metadata, _ = NATIVE['inspect_native'](original, metadata_only=True)
    rows = metadata['frames']
    windows = tuple((*row['frameOffset'], row['width'], row['height']) for row in rows)
    if (IO['digest'](original), tuple(metadata['declaredCanvas']), metadata['directions'], windows,
            tuple(repeated_pattern(rows))) != (spec['sourceSha256'], spec['canvas'], 1, spec['windows'], spec['aliasPattern']):
        raise ValueError('The fixed frame registration or repeated position order changed')
    if any(row['empty'] or row['pixelMode'] != 3 for row in rows):
        raise ValueError('Expected all native positions to be transparent-capable image slots')
    art = tuple(SONG['original_poses'](folder, len(spec['phases'])))
    pixels, details = {}, {}
    for row, phase in zip(rows, spec['aliasPattern'], strict=True):
        i = row['index']
        raster, coords = art[phase]
        stock = NATIVE['decode_native_frame'](original, row)
        if group == 'lose':
            pixels[i], fit = register_cry(raster, stock)
        else:
            pixels[i], fit = SONG['register_pose'](group, raster, stock, i)
        details[i] = {'phase': spec['phases'][phase], 'sourceAlpha72BoundsLTRB': coords, **fit}
    payload, layout, decoded = NATIVE['replace_frames'](original, pixels)
    if (IO['framing'](original, rows) != IO['framing'](payload, layout['frames'])
            or tuple(repeated_pattern(layout['frames'])) != spec['aliasPattern']):
        raise ValueError('The rewritten container does not preserve source headers and repeated positions')
    frames, stages = [], []
    for row, raster in decoded:
        i = row['index']
        stage = Image.new('RGBA', spec['canvas'])
        stage.alpha_composite(raster, tuple(row['frameOffset']))
        stages.append(stage)
        alpha = IO['measure'](raster)
        bounds = alpha['8']['bounds']
        if not bounds or abs(bounds[3] - raster.height) > 1 or bounds[3] - bounds[1] < 43:
            raise ValueError(f'The painted frame is too short for position {i}')
        if group == 'lose':
            details[i]['tearPixels'] = SONG['green_blue_tears'](raster)
        frames.append({**IO['png_write'](folder / 'frames' / f'frame-{i:02}.png', raster, check), 'index': i,
                       'nativeSize': raster.size, 'offsetXY': row['frameOffset'], 'decodedAlpha': alpha, **details[i]})
    exported, originals = [], []
    for resource, (_, compressed) in zip(native_paths, original_entries, strict=True):
        exported.append({**IO['write'](folder / Path(resource).name, payload, check), 'nativePath': resource,
                         'sourceSha256': spec['sourceSha256'], 'sourcePacked': True, 'sourceLoose': False, 'frames': frames})
        originals.append({'nativePath': resource, 'sourceSha256': spec['sourceSha256'], 'sourcePacked': True,
                          'sourceLoose': False, 'sourcePackageEntry': active[resource],
                          'sourceCompressedSha256': compressed, 'metadata': metadata})
    contract = {'schemaVersion': 1, 'sourceArchiveSha256': READER.ARCHIVE_SHA256,
                'sourcePackage': {'sha256': hashes[0]}, 'sourceIndex': {'sha256': hashes[1]}, 'items': originals}
    manifest = out / 'manifest.json'
    IO['json_write'](manifest, {'schemaVersion': 1, 'roleId': ROLE, 'actions': spec['actions'],
                                'sourceContract': IO['json_write'](out / 'source-contract.json', contract, check),
                                'route': IO['json_write'](HERE / 'routing-evidence.json', route, check),
                                'originalArtwork': IO['record'](folder / 'master-v1.png.generation.json'),
                                'preview': IO['png_write'](folder / 'preview.png', SONG['contact'](stages, spec), check),
                                'nativeRuntimeVerified': False, 'userVisualAccepted': False, 'items': exported}, check)
    return manifest, contract, len(frames) * len(exported)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('group', choices=SPEC)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--base-data', type=Path)
    parser.add_argument('--base-receipt', type=Path)
    args = parser.parse_args()
    if bool(args.base_data) != bool(args.base_receipt):
        parser.error('An alternate package requires the readback receipt')
    base = args.base_data.resolve() if args.base_data else SOURCE
    receipt_hashes = None
    if args.base_receipt:
        readback = IO['read'](args.base_receipt)
        receipt_hashes = readback['installedPackageSha256'], readback['installedIndexSha256']
    manifest, contract, slots = build(args.group, base, receipt_hashes, args.check)
    if args.fixture:
        FIXTURE['fixture'](base, manifest, contract, args.check)
    print(f'Liu Bei {args.group}: {slots} native frame positions ({manifest.parent.name}).')


if __name__ == '__main__':
    main()
