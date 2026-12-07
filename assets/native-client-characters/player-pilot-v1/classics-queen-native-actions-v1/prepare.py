"""Compile the Queen of the Women's Kingdom in her five original Role19 cloth routes."""

import argparse
from configparser import RawConfigParser
from pathlib import Path
import re
import runpy
import struct
from zipfile import ZipFile

from PIL import Image


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
SONG = runpy.run_path(str(HERE.parent / 'classics-song-jiang-native-results-v1/prepare.py'))
WIN, DIE, IO, NATIVE, READER, FIXTURE, SOURCE, PREFIX = (
    SONG[key] for key in ('WIN', 'DIE', 'IO', 'NATIVE', 'READER', 'FIXTURE', 'SOURCE', 'PREFIX')
)
ROLE, CLOTH = 19, 11901
SPECS = {
    'win': {'slot': 4, 'code': 10, 'gate': 11904, 'canvas': (100, 100), 'grid': (5, 2), 'variant': True,
            'sha': '5848074b3a9eeb9c7ac63dfb19f0d1de917f30155792ecb2ead7116a65f63fdb',
            'windows': ((26,22,48,59),(25,23,48,58),(25,25,48,56),(30,22,48,59),(30,21,48,60),
                        (30,22,48,59),(30,22,48,59),(30,24,48,57),(30,25,48,56),(30,25,48,56)),
            'repeat': tuple(range(10)), 'art': tuple(range(10))},
    'lose': {'slot': 5, 'code': 8, 'gate': 11905, 'canvas': (100, 100), 'grid': (2, 1), 'variant': True,
             'master': 'master-v2.png',
             'sha': '58ceb2fce56ce35f6e31e62e6205678bec8ec572c5026c970a3ea75eb152dae5',
             'windows': ((19,26,62,61),(22,25,56,56)), 'repeat': (0,1), 'art': (0,1)},
    'die': {'slot': 3, 'code': 6, 'gate': 11905, 'canvas': (85, 142), 'grid': (3, 1), 'variant': False,
            'sha': '088b091dea51104fae4793a4435c89adca0ac29bae226b0a7111d670b9a91973',
            'windows': ((22,78,42,56),(22,74,42,57),(20,69,46,61),(18,64,49,67),(18,59,49,71),
                        (18,53,49,71),(18,48,49,71),(18,43,49,71),(18,38,49,71),(0,0,0,0)),
            'repeat': tuple(range(9)), 'art': DIE['POSES']},
    'trigger': {'slot': 2, 'code': 2, 'gate': 11902, 'canvas': (100, 100), 'grid': (5, 3), 'variant': True,
                'sha': '89d10ba1ee19508c27594ab20055ec66323a034774711c8cf51df47f97cac016',
                'windows': ((32,35,36,45),(32,36,36,44),(32,33,36,43),(32,30,36,43),(32,27,36,44),
                            (32,35,36,45),(32,33,36,43),(32,35,36,45),(35,32,36,43),(32,36,36,44),
                            (31,35,36,45),(32,36,36,44),(34,32,36,43),(32,36,36,44),(31,37,36,44),
                            (32,36,36,44),(34,32,36,43),(32,36,36,44),(34,32,36,43),(32,28,36,43),
                            (27,10,46,54),(25,23,51,53),(25,23,49,53)),
                'repeat': (0,1,2,3,4,0,2,0,5,6,7,6,8,6,9,6,10,6,10,11,12,13,14)},
    'wait': {'slot': 6, 'code': 11, 'gate': 11906, 'canvas': (100, 100), 'grid': (4, 2), 'variant': True,
             'sha': 'eaab458740a20fdadc85bc1d729dd445eea70ca061f4cbf9eca16c32337d3938',
             'windows': ((26,22,48,59),(26,22,48,59),(25,22,47,59),(25,22,47,59),(24,22,47,59),
                         (24,22,47,59),(24,22,47,59),(24,22,47,59),(24,22,47,59),(26,22,48,59)),
             'repeat': (0,1,2,3,4,5,6,5,6,1)},
}


def resource_path(action, cloth=CLOTH):
    return f'object/cloth/cloth{cloth}_{action}.img'


def route_proof(pkg, idx, entries):
    checked = WIN['registered_route'](idx, pkg, entries)
    roster = IO['read'](WIN['ROSTER'])['characters']
    identity, = (row['slug'] for row in roster if row['plannedNativeRoleId'] == ROLE)
    if identity != 'nu-er-guo-wang':
        raise ValueError('Role19 is mapped to a different character')
    numbered = re.compile(re.escape(PREFIX) + r'object/player/player(\d+)\.(ini|cfg)', re.I)
    configs, compiled = {}, {}
    with ZipFile(WIN['ARCHIVE']) as archive:
        loose = {item.lower().removeprefix(PREFIX.lower()) for item in archive.namelist()}
        for item in archive.namelist():
            match = numbered.fullmatch(item)
            if match is None:
                continue
            role = int(match[1])
            raw = archive.read(item)
            if match[2].lower() == 'cfg':
                fields = struct.unpack_from('<7I', raw, 13 * 28)
                compiled[role] = {action: (fields[0], fields[spec['slot']]) for action, spec in SPECS.items()}
            else:
                ini = RawConfigParser()
                ini.read_string(raw.decode('gb18030'))
                stand = ini.getint('stand', 'cloth', fallback=0)
                configs[role] = {action: (stand, ini.getint(action, 'cloth', fallback=0)) for action in SPECS}
                if role == ROLE:
                    ini_sha = IO['digest'](raw)
                    if any(dict(ini[action]) != {'cloth': str(spec['gate'])} for action, spec in SPECS.items()):
                        raise ValueError('Role19 has an unexpected default action layer')
    roles = configs | compiled
    routes = {}
    for action, spec in SPECS.items():
        code, gate = spec['code'], spec['gate']
        native, modifier, disabled = resource_path(action), resource_path(action + '_m'), resource_path(action, gate)
        consumers = sorted(role for role, config in roles.items() if config[action][0] == CLOTH and config[action][1] > 0)
        if (consumers != [ROLE] or roles[ROLE][action] != (CLOTH, gate) or native not in entries or native in loose
                or (modifier in entries) != spec['variant'] or disabled in (entries.keys() | loose)):
            raise ValueError(f'Role19 exclusive native route changed: {action}')
        routes[action] = {'nativePath': native, 'nativeActionCode': code, 'configuredGate': gate,
                          'defaultConsumers': consumers, 'typedAssetId': 22 << 24 | CLOTH << 8 | code,
                          'gateNumberPathAbsent': disabled, 'unverifiedVariantPath': modifier if spec['variant'] else None}
    cry, _ = READER.unpack_resource(pkg, entries[resource_path('cry')])
    if IO['digest'](cry) != SPECS['lose']['sha']:
        raise ValueError('Separate original cry entry no longer matches lose')
    return {'schemaVersion': 1, 'roleId': ROLE, 'identity': identity, 'baseClothId': CLOTH,
            'sourceIniSha256': ini_sha, 'sourceClientSha256': checked['sourceClientSha256'],
            'loaderEvidence': checked['loaderEvidence'], 'numberedIni': len(configs), 'numberedCfg': len(compiled),
            'actions': routes, 'separateCrySourceAlias': resource_path('cry'), 'separateCryRouteProven': False}


def poses(folder, grid, master):
    source = folder / master
    evidence = IO['read'](folder / (master + '.generation.json'))
    if IO['record'](source)['sha256'] != evidence['sha256'] or len(evidence['references']) != 3:
        raise ValueError('Original art and its generation receipt differ')
    for item in [evidence['prompt'], evidence['submission'], evidence['returnedMetadata'], *evidence['references']]:
        if IO['record'](ROOT / item['file'])['sha256'] != item['sha256']:
            raise ValueError(f'Original input or tool receipt changed: {item["file"]}')
    cols, rows = grid
    with Image.open(source) as sheet:
        if sheet.mode != 'RGBA' or sheet.getchannel('A').getextrema()[0] != 0:
            raise ValueError('The source requires true alpha')
        x_cuts = tuple(sheet.width * i // cols for i in range(cols + 1))
        y_cuts = tuple(sheet.height * i // rows for i in range(rows + 1))
        registration = folder / 'grid-registration.json'
        if registration.is_file():
            cuts = IO['read'](registration)
            if cuts['sourceSha256'] != evidence['sha256']:
                raise ValueError('Manual atlas separators were measured against a different sheet')
            x_cuts, y_cuts = cuts.get('xCuts', x_cuts), cuts.get('yCuts', y_cuts)
        for cuts, size, n in ((x_cuts, sheet.width, cols), (y_cuts, sheet.height, rows)):
            if len(cuts) != n + 1 or cuts[0] != 0 or cuts[-1] != size or any(b <= a for a, b in zip(cuts, cuts[1:])):
                raise ValueError('Atlas separators do not fit the grid')
        for y, (top, bottom) in enumerate(zip(y_cuts, y_cuts[1:])):
            for x, (left, right) in enumerate(zip(x_cuts, x_cuts[1:])):
                cell = sheet.crop((left, top, right, bottom))
                alpha = cell.getchannel('A')
                b = alpha.point(lambda a: 255 if a >= 72 else 0).getbbox()
                if not b or min(b[0], b[1], cell.width - b[2], cell.height - b[3]) < 2:
                    raise ValueError(f'Figure missing or crosses the atlas boundary: {folder.name} row {y} column {x}, {b}')
                sprite = cell.crop(b)
                sprite.putalpha(alpha.crop(b).point(lambda a: a if a >= 14 else 0))
                if sum(a >= 72 for a in sprite.getchannel('A').get_flattened_data()) < .30 * sprite.width * sprite.height:
                    raise ValueError(f'Incomplete silhouette: {folder.name} row {y} column {x}')
                yield sprite, (b[0] + left, b[1] + top, b[2] + left, b[3] + top)


def pose_export(action, drawn, stock, i):
    if action == 'die':
        result, (body, halo), stretch = DIE['fit'](drawn, stock, i)
        return result, {'bodyAlphaTarget': body, 'haloAlphaTarget': halo, 'scaleRatioXToY': stretch}
    frame = Image.new('RGBA', stock.size)
    w, h = stock.size
    scale = h / drawn.height
    # Use modest anisotropy only for the existing rectangular source window.
    scaled_w = min(w, round(drawn.width * scale * (1.12 if action == 'lose' else 1)))
    if scaled_w / drawn.width < scale * .83:
        scale = scaled_w / drawn.width / .83
    target = (scaled_w, min(h, round(drawn.height * scale)))
    resized = drawn.convert('RGBa').resize(target, Image.Resampling.LANCZOS).convert('RGBA')
    frame.alpha_composite(resized, ((w - target[0]) // 2, h - target[1]))
    return frame, {'contentSize': target, 'scaleRatioXToY': (target[0] / drawn.width) / (target[1] / drawn.height)}


def tears(raster):
    ranges = (range(round(raster.width * .47)), range(round(raster.width * .53), raster.width))
    stats = []
    for horizontal in ranges:
        rows = []
        for y in range(raster.height):
            for x in horizontal:
                r, g, b, a = raster.getpixel((x, y))
                if a >= 95 and min(g, b) - r >= 19 and abs(g - b) < 40:
                    rows.append(y)
        if len(rows) < 24 or max(rows) - min(rows) < 12:
            raise ValueError(f'A short two-sided tear stream is unreadable at native size: {len(rows)} pixels')
        stats.append({'count': len(rows), 'minY': min(rows), 'maxY': max(rows)})
    return stats


def repeat_positions(frames):
    order = []
    for row in frames:
        key = row['encodedPixelSha256']
        if key not in order:
            order.append(key)
        yield order.index(key)


def build(action, baseline, receipt_hashes, check):
    spec = SPECS[action]
    folder = HERE / action
    out = folder / ('stock-overlay' if baseline == SOURCE else 'verified-overlay')
    spkg, sidx, source_entries = FIXTURE['package'](SOURCE)
    source = WIN['index_paths'](source_entries)
    evidence = route_proof(spkg, sidx, source)
    path = resource_path(action)
    stock, stock_compressed = READER.unpack_resource(spkg, source[path])
    pkg, idx, active_entries = FIXTURE['package'](baseline)
    hashes = IO['digest'](pkg), IO['digest'](idx)
    if receipt_hashes and hashes != receipt_hashes:
        raise ValueError('Isolated baseline differs from its combined readback')
    active = WIN['index_paths'](active_entries)
    if READER.unpack_resource(pkg, active[path]) != (stock, stock_compressed):
        raise ValueError(f'The proposed baseline already alters {path}')
    metadata, _ = NATIVE['inspect_native'](stock, metadata_only=True)
    rows = metadata['frames']
    visible = [row for row in rows if not row['empty']]
    geometry = tuple((*row['frameOffset'], row['width'], row['height']) for row in rows)
    if (IO['digest'](stock), metadata['directions'], tuple(metadata['declaredCanvas']), geometry,
            tuple(repeat_positions(visible))) != (spec['sha'], 1, spec['canvas'], spec['windows'], spec['repeat']):
        raise ValueError('Source native geometry or repeat positions changed')
    if any(row['pixelMode'] != 3 for row in visible) or (action == 'die' and not rows[-1]['empty']):
        raise ValueError('Unexpected pixel mode or empty tail in source frame registration')

    master = spec.get('master', 'master-v1.png')
    art = tuple(poses(folder, spec['grid'], master))
    inputs = spec.get('art', spec['repeat'])
    images, frame_details = {}, {}
    for row, art_position in zip(visible, inputs, strict=True):
        i = row['index']
        original = NATIVE['decode_native_frame'](stock, row)
        drawn, bounds = art[art_position]
        images[i], registered = pose_export(action, drawn, original, i)
        frame_details[i] = {'artCell': art_position, 'sourceAlphaBoundsLTRB': bounds, **registered}
    payload, verification, decoded = NATIVE['replace_frames'](stock, images)
    end_frames = [row for row in verification['frames'] if not row['empty']]
    if IO['framing'](stock, visible) != IO['framing'](payload, end_frames):
        raise ValueError('The DIMG headers or terminal bytes differ')
    if tuple(repeat_positions(end_frames)) != spec['repeat']:
        raise ValueError('The source repeated-position pattern changed during native packing')
    if action == 'die' and stock[rows[-1]['offset']:] != payload[verification['frames'][-1]['offset']:]:
        raise ValueError('Expected unmodified native blank tail')

    frames, stage = [], []
    for row, image in decoded:
        if row['empty']:
            continue
        i = row['index']
        canvas = Image.new('RGBA', spec['canvas'])
        canvas.alpha_composite(image, tuple(row['frameOffset']))
        stage.append(canvas)
        alpha = IO['measure'](image)
        b = alpha['8']['bounds']
        if not b or b[3] < image.height - 2 or b[3] - b[1] < image.height * .74:
            raise ValueError(f'Poor native silhouette fill or baseline in {action} position {i}')
        if action == 'lose':
            frame_details[i]['tearSamples'] = tears(image)
        frames.append({**IO['png_write'](folder / 'frames' / f'frame-{i:02}.png', image, check),
                       'index': i, 'offsetXY': row['frameOffset'], 'nativeSize': image.size,
                       'decodedAlpha': alpha, **frame_details[i]})
    auxiliary = {}
    if action == 'die':
        stage.append(Image.new('RGBA', spec['canvas']))
        auxiliary = {'offlinePreviewAnimation': IO['write'](folder / 'preview.apng', DIE['animation'](stage), check),
                     'offlineFrameHoldsMs': DIE['PREVIEW_HOLDS'], 'terminalEmptyFrame': 9}
    record = {**IO['write'](folder / Path(path).name, payload, check), 'nativePath': path,
              'sourceSha256': spec['sha'], 'sourcePacked': True, 'sourceLoose': False, 'frames': frames}
    contract = {'schemaVersion': 1, 'sourceArchiveSha256': READER.ARCHIVE_SHA256,
                'sourcePackage': {'sha256': hashes[0]}, 'sourceIndex': {'sha256': hashes[1]},
                'items': [{'nativePath': path, 'sourceSha256': spec['sha'], 'sourcePacked': True,
                           'sourceLoose': False, 'sourcePackageEntry': active[path],
                           'sourceCompressedSha256': stock_compressed, 'metadata': metadata}]}
    manifest = out / 'manifest.json'
    IO['json_write'](manifest, {'schemaVersion': 1, 'roleId': ROLE, 'action': action,
                                'sourceContract': IO['json_write'](out / 'source-contract.json', contract, check),
                                'route': IO['json_write'](HERE / 'routing-evidence.json', evidence, check),
                                'sourceArtwork': IO['record'](folder / (master + '.generation.json')),
                                'preview': IO['png_write'](folder / 'preview.png', SONG['contact'](stage, spec), check),
                                'nativeRuntimeVerified': False, 'userVisualAccepted': False, 'items': [record], **auxiliary}, check)
    return manifest, contract, len(frames)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=SPECS)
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
    manifest, contract, count = build(args.action, baseline, hashes, args.check)
    if args.fixture:
        FIXTURE['fixture'](baseline, manifest, contract, args.check)
    print(f'Role19 Queen {args.action}: {count} visible native positions ({manifest.parent.name}).')


if __name__ == '__main__':
    main()
