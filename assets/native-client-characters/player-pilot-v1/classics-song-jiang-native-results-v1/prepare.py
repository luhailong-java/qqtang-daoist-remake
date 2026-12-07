"""Register Song Jiang's three original native result actions as independent candidates."""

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
PILOT = HERE.parent
WIN = runpy.run_path(str(PILOT / 'classics-zhuge-liang-native-victory-v1/prepare.py'))
DIE = runpy.run_path(str(PILOT / 'classics-zhuge-liang-native-departure-v1/prepare.py'))
LOSS = runpy.run_path(str(PILOT / 'classics-zhuge-liang-native-loss-v1/prepare.py'))
IO, NATIVE, READER, FIXTURE = (WIN[key] for key in ('IO', 'NATIVE', 'READER', 'FIXTURE'))
SOURCE = WIN['SOURCE']
PREFIX = WIN['PREFIX']
ROLE, CLOTH = 9, 10901
INPUTS = {
    'win': {'slot': 4, 'code': 10, 'gate': 10904, 'canvas': (100, 100), 'phases': ('smile', 'knees-bend', 'jump'),
            'sha': '57b20d039c225c3371acf1a70eb1dcfd16031747a08a427dbffcefe5d5bdbd49',
            'windows': ((32,23,36,58), (32,25,36,56), (32,21,36,57)), 'sourceFrames': (0,1,2)},
    'die': {'slot': 3, 'code': 6, 'gate': 10905, 'canvas': (85, 142), 'phases': ('cloud-gather', 'rise', 'drift'),
            'sha': '97274ec9ca50fd28b3f8a2ece79147de3ce3549763411c7d7965fd2f08af3e02',
            'windows': ((27,78,31,56), (27,74,31,57), (26,69,34,61), (24,64,37,67), (23,59,40,71),
                        (23,53,40,71), (23,48,40,71), (23,43,40,71), (23,38,40,71), (0,0,0,0)),
            'sourceFrames': DIE['POSES']},
    'lose': {'slot': 5, 'code': 8, 'gate': 10905, 'canvas': (100, 100), 'phases': ('wide-wail', 'narrow-wail'),
             'sha': '0db7d2ae116f1ace9c924d03afd27bc6df2c6e46bf358c7e322d0c3db1e4bd89',
             'windows': ((13,30,74,50), (15,27,70,53)), 'sourceFrames': (0,1)},
}


def cloth_path(action, cloth=CLOTH):
    return f'object/cloth/cloth{cloth}_{action}.img'


def native_route(action, spec, package, index, entries):
    checked_binary = WIN['registered_route'](index, package, entries)
    roster = IO['read'](WIN['ROSTER'])['characters']
    identity, = (row['slug'] for row in roster if row['plannedNativeRoleId'] == ROLE)
    if identity != 'song-jiang':
        raise ValueError('Role9 is not registered to Song Jiang')
    numbered = re.compile(re.escape(PREFIX) + r'object/player/player(\d+)\.(ini|cfg)', re.I)
    with ZipFile(WIN['ARCHIVE']) as archive:
        names = {member.lower().removeprefix(PREFIX.lower()) for member in archive.namelist()}
        text, binary = {}, {}
        for member in archive.namelist():
            match = numbered.fullmatch(member)
            if match is None:
                continue
            role = int(match[1])
            raw = archive.read(member)
            if match[2].lower() == 'cfg':
                registers = struct.unpack_from('<7I', raw, 13 * 28)
                binary[role] = registers[0], registers[spec['slot']]
                continue
            ini = RawConfigParser()
            ini.read_string(raw.decode('gb18030'))
            text[role] = ini.getint('stand', 'cloth', fallback=0), ini.getint(action, 'cloth', fallback=0)
            if role == ROLE:
                ini_sha = IO['digest'](raw)
                if dict(ini[action]) != {'cloth': str(spec['gate'])}:
                    raise ValueError('Role9 action uses a different layer')
        player = archive.read(PREFIX + 'object/player/player.py')
        for alias, code in ((b'actDie', 6), (b'actCry', 8)):
            if not re.search(rb'(?m)^' + alias + rb'[ \t]*=[ \t]*' + str(code).encode() + rb'[ \t]*\r?$', player):
                raise ValueError('Fixed project action alias changed')
    path = cloth_path(action)
    variant = cloth_path(f'{action}_m')
    absent = cloth_path(action, spec['gate'])
    config = text | binary
    consumers = sorted(role for role, (base, gate) in config.items() if base == CLOTH and gate > 0)
    if (consumers != [ROLE] or config[ROLE] != (CLOTH, spec['gate']) or path in names or path not in entries
            or variant not in entries or absent in (entries.keys() | names)):
        raise ValueError('Exact binary bank route or sole ownership changed')
    route = {'schemaVersion': 1, 'roleId': ROLE, 'identity': identity, 'sourceIniSha256': ini_sha,
             'numberedIni': len(text), 'numberedCfg': len(binary), 'loaderEvidence': checked_binary['loaderEvidence'],
             'sourceClientSha256': checked_binary['sourceClientSha256'], 'sourceScriptSha256': IO['digest'](player),
             'baseClothIdFromStand': CLOTH, 'configuredGate': spec['gate'], 'absentGateNumberPath': absent,
             'actionCode': spec['code'], 'typedAssetId': 22 << 24 | CLOTH << 8 | spec['code'],
             'nativePath': path, 'defaultConsumers': consumers, 'unverifiedMonochromePath': variant}
    if action == 'lose':
        alias = cloth_path('cry')
        original = READER.unpack_resource(package, entries[path])[0]
        if READER.unpack_resource(package, entries[alias])[0] != original:
            raise ValueError('Separate original cry differs from the known lose alias')
        route.update(separateCrySourceAlias=alias, independentCryLoadingVerified=False)
    return route


def original_poses(folder, count):
    source = folder / 'master-v1.png'
    generation = folder / 'master-v1.png.generation.json'
    proof = IO['read'](generation)
    if IO['digest'](source.read_bytes()) != proof['sha256'] or len(proof['references']) != 3:
        raise ValueError('Unexpected source art or missing input evidence')
    for item in [proof['submission'], proof['prompt'], proof['returnedMetadata'], *proof['references']]:
        if IO['record'](ROOT / item['file'])['sha256'] != item['sha256']:
            raise ValueError(f'Image input or submitted evidence changed: {item["file"]}')
    with Image.open(source) as sheet:
        if sheet.mode != 'RGBA' or sheet.getchannel('A').getextrema()[0] != 0:
            raise ValueError('The image tool did not produce actual transparent pixels')
        cuts = tuple(sheet.width * i // count for i in range(count + 1))
        if folder.name == 'lose' and sheet.size == (1774, 887):
            cuts = (0, 923, 1774)
        for left, right in zip(cuts[:-1], cuts[1:], strict=True):
            piece = sheet.crop((left, 0, right, sheet.height))
            alpha = piece.getchannel('A')
            b = alpha.point(lambda a: 255 if a >= 72 else 0).getbbox()
            if not b or min(b[0], b[1], piece.width - b[2], piece.height - b[3]) < 8:
                raise ValueError(f'Inadequate transparent margins in action pose {i}')
            art = piece.crop(b)
            art.putalpha(alpha.crop(b).point(lambda a: a if a >= 12 else 0))
            if sum(v >= 72 for v in art.getchannel('A').get_flattened_data()) < .30 * art.width * art.height:
                raise ValueError(f'Poor original silhouette fit in pose {i}')
            yield art, (b[0] + left, b[1], b[2] + left, b[3])


def register_pose(action, picture, stock, index):
    if action == 'die':
        raster, profile, stretch = DIE['fit'](picture, stock, index)
        return raster, {'bodyAlphaTarget': profile[0], 'ringAlphaTarget': profile[1], 'scaleRatioXToY': stretch}
    w, h = stock.size
    if action == 'lose':
        fit, stretch = LOSS['native_export'](picture, {'width': w, 'height': h})
        return fit, {'resampleStretch': stretch}
    scale = min(w / picture.width, h / picture.height)
    target = (round(picture.width * scale), round(picture.height * scale))
    raster = picture.convert('RGBa').resize(target, Image.Resampling.LANCZOS).convert('RGBA')
    frame = Image.new('RGBA', stock.size)
    frame.alpha_composite(raster, ((w - target[0]) // 2, h - target[1]))
    return frame, {'isotropicScale': scale, 'scaledDimensions': target}


def green_blue_tears(image):
    report = []
    for half in range(2):
        rows = []
        for y in range(image.height):
            for x in range(image.width * half // 2, image.width * (half + 1) // 2):
                r, g, b, a = image.getpixel((x, y))
                if a >= 90 and min(g, b) - r >= 20 and abs(g - b) <= 35:
                    rows.append(y)
        if len(rows) < 65 or max(rows) - min(rows) < 22:
            raise ValueError('One of the painted green-blue tear streams is indistinct')
        report.append({'count': len(rows), 'minY': min(rows), 'maxY': max(rows)})
    return report


def contact(stages, spec):
    width, height = spec['canvas']
    columns = min(5, len(stages))
    tile_w, tile_h = width * 2, height * 2 + 18
    board = Image.new('RGBA', (columns * tile_w, ((len(stages) + columns - 1) // columns) * tile_h), '#29443e')
    pen = ImageDraw.Draw(board)
    for i, stage in enumerate(stages):
        x, y = i % columns * tile_w, i // columns * tile_h
        board.alpha_composite(stage.resize((width * 2, height * 2), Image.Resampling.NEAREST), (x, y + 12))
        px, py, w, h = spec['windows'][i]
        label = f'{i:02d} ({px},{py}) {w}x{h}' if w > 0 else f'{i:02d} blank'
        pen.text((x + 6, y + 3), label, fill='#f0e6cb')
    return board


def build(action, base, readback_hashes, check):
    spec = INPUTS[action]
    folder = HERE / action
    out = folder / ('stock-overlay' if base == SOURCE else 'verified-overlay')
    source_package, source_idx, rows = FIXTURE['package'](SOURCE)
    source = WIN['index_paths'](rows)
    route = native_route(action, spec, source_package, source_idx, source)
    path = route['nativePath']
    original, original_compressed = READER.unpack_resource(source_package, source[path])
    active_package, active_idx, rows = FIXTURE['package'](base)
    hashes = IO['digest'](active_package), IO['digest'](active_idx)
    if readback_hashes and readback_hashes != hashes:
        raise ValueError('Isolated candidate differs from its input baseline receipt')
    active = WIN['index_paths'](rows)
    if READER.unpack_resource(active_package, active[path]) != (original, original_compressed):
        raise ValueError(f'The active baseline already alters {path}')
    metadata, _ = NATIVE['inspect_native'](original, metadata_only=True)
    slots = metadata['frames']
    visible = [slot for slot in slots if not slot['empty']]
    windows = tuple((*slot['frameOffset'], slot['width'], slot['height']) for slot in slots)
    if (IO['digest'](original), metadata['directions'], tuple(metadata['declaredCanvas']), windows) != (
            spec['sha'], 1, spec['canvas'], spec['windows']):
        raise ValueError('Pinned action geometry differs')
    if any(slot['pixelMode'] != 3 for slot in visible):
        raise ValueError('Pinned transparent slots use a different pixel mode')
    if action == 'die' and (slots[9]['pixelMode'], slots[9]['empty']) != (0, True):
        raise ValueError('The original die terminal record must be the empty marker')
    art = tuple(original_poses(folder, len(spec['phases'])))
    prepared, drawing = {}, {}
    for row, art_slot in zip(visible, spec['sourceFrames'], strict=True):
        i = row['index']
        native_sprite = NATIVE['decode_native_frame'](original, row)
        picture, crop = art[art_slot]
        prepared[i], exact = register_pose(action, picture, native_sprite, i)
        drawing[i] = {'sourceAlpha72BoundsLTRB': crop, 'phase': spec['phases'][art_slot], **exact}
    payload, layout, decoded = NATIVE['replace_frames'](original, prepared)
    output_slots = layout['frames']
    output_frames = [row for row in output_slots if not row['empty']]
    if IO['framing'](original, visible) != IO['framing'](payload, output_frames):
        raise ValueError('Native non-pixel bytes differ from the source')
    if len({row['encodedPixelSha256'] for row in output_frames}) != len(visible):
        raise ValueError('Native encoding failed to preserve distinct frame positions')

    frames, stages = [], []
    for row, rgba in decoded:
        i = row['index']
        if row['empty']:
            continue
        stage = Image.new('RGBA', spec['canvas'])
        stage.alpha_composite(rgba, tuple(row['frameOffset']))
        stages.append(stage)
        alpha = IO['measure'](rgba)
        bounds = alpha['8']['bounds']
        if not bounds or abs(bounds[3] - rgba.height) > 1 or bounds[3] - bounds[1] < 42:
            raise ValueError(f'Artwork no longer fills the native position or lands at its bottom edge: {i}')
        if action == 'lose':
            drawing[i]['tearPixels'] = green_blue_tears(rgba)
        frames.append({**IO['png_write'](folder / 'frames' / f'frame-{i:02}.png', rgba, check), 'index': i,
                       'windowWH': rgba.size, 'offsetXY': row['frameOffset'], 'decodedAlpha': alpha, **drawing[i]})
    if action == 'die':
        if original[slots[9]['offset']:] != payload[output_slots[9]['offset']:]:
            raise ValueError('Empty source tail bytes no longer match')
        stages.append(Image.new('RGBA', spec['canvas']))

    contract = {'schemaVersion': 1, 'sourceArchiveSha256': READER.ARCHIVE_SHA256,
                'sourcePackage': {'sha256': hashes[0]}, 'sourceIndex': {'sha256': hashes[1]},
                'items': [{'nativePath': path, 'sourceSha256': spec['sha'], 'sourcePacked': True,
                           'sourceLoose': False, 'sourcePackageEntry': active[path],
                           'sourceCompressedSha256': original_compressed, 'metadata': metadata}]}
    item = {**IO['write'](folder / Path(path).name, payload, check), 'nativePath': path,
            'sourceSha256': spec['sha'], 'sourcePacked': True, 'sourceLoose': False, 'frames': frames}
    fields = {'offlinePreviewHoldsMs': DIE['PREVIEW_HOLDS'],
              'offlinePreview': IO['write'](folder / 'preview.apng', DIE['animation'](stages), check)} if action == 'die' else {}
    manifest = out / 'manifest.json'
    IO['json_write'](manifest, {'schemaVersion': 1, 'roleId': ROLE, 'action': action,
                                'sourceContract': IO['json_write'](out / 'source-contract.json', contract, check),
                                'route': IO['json_write'](folder / 'routing-evidence.json', route, check),
                                'originalArtwork': IO['record'](folder / 'master-v1.png.generation.json'),
                                'preview': IO['png_write'](folder / 'preview.png', contact(stages, spec), check),
                                'nativeRuntimeVerified': False, 'userVisualAccepted': False, 'items': [item], **fields}, check)
    return manifest, contract, len(frames)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=INPUTS)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--base-data', type=Path)
    parser.add_argument('--base-receipt', type=Path)
    args = parser.parse_args()
    if bool(args.base_data) != bool(args.base_receipt):
        parser.error('An alternate package requires its combined readback receipt')
    base = args.base_data.resolve() if args.base_data else SOURCE
    hashes = None
    if args.base_receipt:
        receipt = IO['read'](args.base_receipt)
        hashes = receipt['installedPackageSha256'], receipt['installedIndexSha256']
    manifest, contract, frames = build(args.action, base, hashes, args.check)
    if args.fixture:
        FIXTURE['fixture'](base, manifest, contract, args.check)
    print(f'Song Jiang {args.action}: {frames} visible native frames ({manifest.parent.name}).')


if __name__ == '__main__':
    main()
