"""Register original Sun Wukong and Zhao Yun action cels to their native banks."""

import argparse
from configparser import RawConfigParser
from io import BytesIO
from pathlib import Path
import runpy
import struct
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageFilter, ImageOps


HERE = Path(__file__).resolve().parent
DEF = runpy.run_path(str(HERE.parent / 'classics-native-defeats-v1/prepare.py'))
GRAY = runpy.run_path(str(HERE.parent / 'classics-result-monochrome-continuation-v1/prepare.py'))
ROOT, SOURCE, PREFIX, IO, NATIVE, READER, FIXTURE = (
    DEF[key] for key in ('ROOT', 'SOURCE', 'PREFIX', 'IO', 'NATIVE', 'READER', 'FIXTURE'))
CODE = {'wait': 11, 'trigger': 2}
CONFIG_SLOT = {'wait': 6, 'trigger': 2}
ZHAO_TRIGGER = (0, 0, 1, 2, 3, 4, 4, 0, 5, 0, 6, 0, 5, 0, 6, 0, 5, 0, 5, 7, 8, 9, 10)
DESIGNS = {
    (3, 'wait'): ('sun-wukong', (2, 2),
                  (0, 1, 0, 1, 0, 2, 3, 2, 3, 2, 3),
                  (0, 1, 1, 1, 1, 2, 3, 2, 3, 2, 3)),
    (3, 'trigger'): ('sun-wukong', (5, 4),
                     (0, 1, 2, 3, 4, 5, 6, 7, 8, 7, 9, 9, 10, 1, 11, 7, 12, 9, 12, 13, 14, 15, 16),
                     (0, 1, 2, 3, 4, 5, 6, 1, 7, 1, 1, 1, 8, 1, 9, 1, 10, 1, 10, 11, 12, 13, 14)),
    (4, 'wait'): ('zhao-yun', (3, 2),
                  (0, 1, 2, 1, 2, 3, 4, 5, 3, 4, 5, 3, 4, 5),
                  (0, 1, 1, 1, 1, 2, 3, 4, 2, 3, 4, 2, 3, 4)),
    (4, 'trigger'): ('zhao-yun', (4, 3), ZHAO_TRIGGER, ZHAO_TRIGGER),
}
ROW_EDGES = {
    ('zhao-yun', 'trigger'): (0, 389, 780, 1199),
    ('sun-wukong', 'trigger'): (0, 297, 592, 893, 1202),
}
CEL_ORDER = {('sun-wukong', 'trigger'): (0, 1, 2, 3, 8, 5, 6, 7, 10, 9, 13, 11, 12, 4, 14, 15, 16)}


def routes(entries, live, designs):
    route = IO['read'](DEF['VICTORY']['ROUTING'])
    source = IO['read'](HERE.parent / 'source-evidence.json')
    roles = {row['roleId']: row for row in source['players']}
    label_codes = {row['slot']: row['id'] for row in route['items'][0]['enabledSlots']}
    if any(label_codes[action] != code for action, code in CODE.items()):
        raise ValueError('The pinned native action labels changed')
    result = {}
    with ZipFile(SOURCE / 'QQTang-Local-v1.3.4.zip') as archive:
        exe = archive.read(PREFIX + 'Client.exe')
        exe_sha = IO['digest'](exe)
        idx_sha = IO['digest'](archive.read(PREFIX + 'data/object.idx'))
        if ((exe_sha, idx_sha) != (route['sourceClientSha256'], route['sourcePackageIndexSha256'])
                or rb'object\%s\%s%d_%s_m.img' not in exe):
            raise ValueError('The pinned ordinary and grayscale resolvers changed')
        if live and IO['digest']((live / 'Client.exe').read_bytes()) != exe_sha:
            raise ValueError('The target executable differs')
        loose = {name.removeprefix(PREFIX).casefold(): name for name in archive.namelist()
                 if name.startswith(PREFIX)}
        for (role, action), (identity, *_unused) in designs.items():
            row = roles[role]
            native_ini = row['archiveMember'].removeprefix(PREFIX)
            ini = archive.read(row['archiveMember'])
            config = RawConfigParser()
            config.read_string(ini.decode(row['encoding']))
            cloth = config.getint('stand', 'cloth')
            gate = config.getint(action, 'cloth')
            cfg_path = Path(native_ini).with_suffix('.cfg').as_posix()
            cfg_name = loose.get(cfg_path.casefold())
            compiled = archive.read(cfg_name) if cfg_name else None
            if (IO['digest'](ini) != row['sha256'] or cloth != 10001 + 100 * role
                    or gate != cloth + (5 if action == 'wait' else 1)):
                raise ValueError(f'Unexpected cloth registration for Role{role} {action}')
            if compiled is not None:
                if len(compiled) != 532:
                    raise ValueError(f'The effective compiled descriptor is malformed: {cfg_path}')
                values = struct.unpack_from('<7I', compiled, 13 * 28)
                if (values[0], values[CONFIG_SLOT[action]]) != (cloth, gate):
                    raise ValueError(f'Compiled and text action registrations disagree for Role{role}')
            if live:
                client_cfg = live / cfg_path
                if ((live / native_ini).read_bytes() != ini or client_cfg.exists() != (compiled is not None)
                        or compiled is not None and client_cfg.read_bytes() != compiled):
                    raise ValueError(f'The client resolves a different descriptor for Role{role}')
            for variant in (False, True):
                suffix = '_m' if variant else ''
                path = f'object/cloth/cloth{cloth}_{action}{suffix}.img'
                alternate = f'object/cloth/cloth{gate}_{action}{suffix}.img'
                if (path not in entries or path in loose or alternate in entries or alternate in loose
                        or (live and (live / path).exists())):
                    raise ValueError(f'The registered native path or precedence differs: {path}')
                result[(role, action, variant)] = {
                    'roleId': role, 'identity': identity, 'roleIni': native_ini,
                    'roleIniSha256': row['sha256'], 'nativePath': path, 'action': action,
                    'baseClothId': cloth, 'configuredGate': gate, 'absentGateNumberPath': alternate,
                    'resourceKey': (22 << 24) | (cloth << 8) | CODE[action] | (0x80 if variant else 0),
                }
                if compiled is not None:
                    result[(role, action, variant)].update(roleCfg=cfg_path, roleCfgSha256=IO['digest'](compiled))
    return result


def load_cels(identity, action, grid, count, folder, row_edges, cel_order):
    folder = folder / identity
    master = folder / f'{action}-master.png'
    receipt = folder / f'{master.name}.generation.json'
    provenance = IO['read'](receipt)
    for entry in [provenance, provenance['prompt'], *provenance['references']]:
        if IO['record'](ROOT / entry['file'])['sha256'] != entry['sha256']:
            raise ValueError(f'Original art provenance differs: {entry["file"]}')
    cols, rows = grid
    cels = []
    with Image.open(master) as sheet:
        if sheet.mode != 'RGBA':
            raise ValueError('The original master needs true alpha')
        alpha_min, alpha_max = sheet.getchannel('A').getextrema()
        if alpha_min != 0 or alpha_max < 248:
            raise ValueError('The original master needs a transparent margin and solid interior')
        edges = row_edges.get((identity, action), tuple(row * sheet.height // rows for row in range(rows + 1)))
        if edges[-1] != sheet.height:
            raise ValueError('The source atlas height changed')
        for index in cel_order.get((identity, action), range(count)):
            row, col = divmod(index, cols)
            cell = (col * sheet.width // cols, edges[row],
                    (col + 1) * sheet.width // cols, edges[row + 1])
            image = sheet.crop(cell)
            alpha = image.getchannel('A')
            # A tight strong matte avoids isolated image-generation fringe pixels.
            strength = alpha.point(lambda value: 255 if value >= 144 else 0)
            box = strength.getbbox()
            if (box is None or min(box[0], box[1], image.width - box[2], image.height - box[3]) < 3
                    or (box[2] - box[0]) < image.width / 4
                    or (box[3] - box[1]) < image.height / 3):
                raise ValueError(f'The full character does not fit its original cell: {identity} {action} {index} {box}')
            matte = strength.filter(ImageFilter.MaxFilter(5))
            alpha.paste(0, (0, 0, image.width, image.height), ImageOps.invert(matte))
            image.putalpha(alpha)
            cels.append((image.crop(box), {'originalGridCell': cell, 'strongMatteBounds': box}))
    if len(cels) != count:
        raise ValueError('The authored pose sequence has the wrong number of cels')
    return cels, IO['record'](receipt)


def registered(cel, source, gray):
    target = IO['measure'](source)['32']['bounds']
    left, top, right, bottom = target
    box_width, box_height = right - left, bottom - top
    # Fit the complete character and held prop with a stable planted baseline.
    factor = min((box_width + 2) / cel.width, box_height / cel.height)
    size = (max(1, round(cel.width * factor)), max(1, round(cel.height * factor)))
    resized = cel.convert('RGBa').resize(size, Image.Resampling.LANCZOS).convert('RGBA')
    x = max(0, min(source.width - resized.width, round((left + right - resized.width) / 2)))
    y = bottom - resized.height
    if gray:
        mono = ImageOps.grayscale(resized)
        resized = Image.merge('RGBA', (mono, mono, mono, resized.getchannel('A')))
    art = Image.new('RGBA', source.size)
    art.alpha_composite(resized, (x, y))
    return art, {'stockStrongBounds': target, 'positionAndSize': [x, y, *size]}


def render(art_input, stock_bank, base_bank, route, phase_order, color_order, gray, check, folder):
    path = route['nativePath']
    package, _idx, entries = stock_bank
    base, _idx, base_entries = base_bank
    stock, compressed = READER.unpack_resource(package, entries[path])
    if READER.unpack_resource(base, base_entries[path]) != (stock, compressed):
        raise ValueError(f'The candidate base changes the original target at {path}')
    meta, _ = NATIVE['inspect_native'](stock, metadata_only=True)
    slots = meta['frames']
    hashes = [slot['encodedPixelSha256'] for slot in slots]
    phases = list(dict.fromkeys(hashes))
    if (meta['declaredCanvas'], meta['directions'], tuple(phases.index(value) for value in hashes)) != (
            [100, 100], 1, phase_order) or any(slot['empty'] for slot in slots):
        raise ValueError(f'The pinned native position or alias map differs at {path}')
    cels, provenance = art_input
    painted, painted_metrics = {}, {}
    for phase, key in enumerate(phases):
        first = hashes.index(key)
        original = NATIVE['decode_native_frame'](stock, slots[first])
        color_phase = color_order[first]
        cel, source = cels[color_phase]
        painted[phase], registration = registered(cel, original, gray)
        painted_metrics[phase] = {'colorPhase': color_phase, **source, **registration}
    binary, _, decoded = NATIVE['replace_frames'](
        stock, {i: painted[phase] for i, phase in enumerate(phase_order)})
    after, _ = NATIVE['inspect_native'](binary, metadata_only=True)
    encoded = [frame['encodedPixelSha256'] for frame in after['frames']]
    unique_encoded = list(dict.fromkeys(encoded))
    if (IO['framing'](stock, slots) != IO['framing'](binary, after['frames'])
            or tuple(unique_encoded.index(value) for value in encoded) != phase_order):
        raise ValueError(f'Native framing or authored alias topology changed at {path}')

    folder = folder / route['identity'] / (route['action'] + ('-gray' if gray else ''))
    ncols = min(8, len(slots))
    review = Image.new('RGBA', (ncols * 100, ((len(slots) + ncols - 1) // ncols) * 100), '#293e35')
    draw = ImageDraw.Draw(review)
    frames, previews = [], []
    for (slot, image), phase in zip(decoded, phase_order, strict=True):
        i = slot['index']
        evidence = painted_metrics[phase]
        bounds = IO['measure'](image)['32']['bounds']
        continuity = GRAY['connected_fraction'](image)
        if (bounds is None or abs(bounds[3] - evidence['stockStrongBounds'][3]) > 2
                or bounds[3] - bounds[1] < 0.79 * (evidence['stockStrongBounds'][3] -
                                                   evidence['stockStrongBounds'][1])
                or continuity < 0.93):
            raise ValueError(f'Native pose lost floor, visible scale or continuity at {path} {i}: {bounds}, {continuity}')
        preview = Image.new('RGBA', (100, 100))
        preview.alpha_composite(image, tuple(slot['frameOffset']))
        previews.append(preview)
        review.alpha_composite(preview, ((i % ncols) * 100, (i // ncols) * 100))
        draw.text(((i % ncols) * 100 + 6, (i // ncols) * 100 + 85), f'{i:02} / {phase}', fill='#f2e4bf')
        frames.append({'index': i, **IO['png_write'](folder / f'frame-{i:02}.png', image, check),
                       'registration': evidence, 'nativeOffset': slot['frameOffset'],
                       'renderedA32Bounds': bounds, 'connectedA32': continuity})
    motion = folder / 'motion.apng'
    buffer = BytesIO()
    previews[0].save(buffer, format='PNG', save_all=True, append_images=previews[1:],
                     duration=125, loop=0, disposal=1, blend=0)
    common = {'nativePath': path, 'sourceSha256': IO['digest'](stock),
              'sourcePacked': True, 'sourceLoose': False}
    manifest = {**common, **IO['write'](folder / Path(path).name, binary, check), 'frames': frames,
                'sourceArtwork': provenance,
                'contact': IO['png_write'](folder / 'contact.png', review, check),
                'motionPreview': IO['write'](motion, buffer.getvalue(), check)}
    contract = {**common, 'sourcePackageEntry': entries[path],
                'sourceCompressedSha256': compressed, 'metadata': meta}
    return manifest, contract


def build(base, live, check, *, folder=HERE, designs=DESIGNS, row_edges=ROW_EDGES, cel_order=CEL_ORDER,
          overlay_slug='sun-zhao-wait', purpose=__doc__):
    stock = DEF['indexed'](SOURCE)
    target = stock if base == SOURCE else DEF['indexed'](base)
    if not target[0].startswith(stock[0]):
        raise ValueError('The application base no longer has the original package prefix')
    paths = routes(stock[2], live, designs)
    items, sources, evidence = [], [], []
    for (role, action), (identity, grid, color_order, gray_order) in designs.items():
        cels = load_cels(identity, action, grid, max(color_order) + 1, folder, row_edges, cel_order)
        for gray, order in ((False, color_order), (True, gray_order)):
            route = paths[(role, action, gray)]
            item, source = render(cels, stock, target, route, order, color_order, gray, check, folder)
            items.append(item)
            sources.append(source)
            evidence.append({**route, 'grayscale': gray, 'nativeAliases': order,
                             'distinctOriginalCels': max(color_order) + 1})
    destination = folder / (f'{overlay_slug}-stock-v1' if base == SOURCE else f'{overlay_slug}-overlay-v1')
    contract = {'schemaVersion': 1, 'sourceArchiveSha256': READER.ARCHIVE_SHA256,
                'sourcePackage': {'sha256': IO['digest'](target[0])},
                'sourceIndex': {'sha256': IO['digest'](target[1])}, 'items': sources}
    manifest = destination / 'manifest.json'
    IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': purpose, 'items': items,
                               'sourceContract': IO['json_write'](destination / 'source-contract.json', contract, check),
                               'route': IO['json_write'](folder / 'routing-evidence.json', {'items': evidence}, check),
                               'nativeRuntimeVerified': False}, check)
    return manifest, contract, sum(len(item['frames']) for item in items)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--base-data', type=Path, default=SOURCE)
    parser.add_argument('--client-root', type=Path)
    args = parser.parse_args()
    base = args.base_data.resolve(strict=True)
    manifest, contract, frames = build(base, args.client_root, args.check)
    if args.fixture:
        FIXTURE['fixture'](base, manifest, contract, args.check)
    print(f'{len(contract["items"])} native banks, {frames} occupied positions')


if __name__ == '__main__':
    main()
