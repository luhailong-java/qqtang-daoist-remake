"""Compile original Diao Chan and Xiao Qiao art into the four ordinary native actions."""

import argparse
from configparser import RawConfigParser
from io import BytesIO
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageFilter, ImageOps


HERE = Path(__file__).resolve().parent
BASE = runpy.run_path(str(HERE.parent / 'classics-sun-zhao-native-wait-v1/prepare.py'))
ROOT, SOURCE, PREFIX, IO, NATIVE, READER, FIXTURE = (
    BASE[key] for key in ('ROOT', 'SOURCE', 'PREFIX', 'IO', 'NATIVE', 'READER', 'FIXTURE')
)
INDEXED = BASE['DEF']['indexed']
CONNECTED = BASE['GRAY']['connected_fraction']
CODE = {'wait': 11, 'trigger': 2}
DESIGNS = {
    (2, 'wait'): ('diao-chan', tuple(range(8)),
                  (0, 1, 0, 1, 2, 3, 4, 5, 6, 7)),
    (2, 'trigger'): ('diao-chan', tuple(range(12)),
                     (0, 0, 1, 2, 3, 0, 4, 0, 5, 0, 6, 0, 5, 0, 7, 0, 5, 0, 5, 8, 9, 10, 11)),
    (5, 'wait'): ('xiao-qiao', (0, 1, 2, 3, 4, 6, 7),
                  (0, 1, 2, 3, 4, 3, 4, 5, 6)),
    (5, 'trigger'): ('xiao-qiao', (0, 1, 2, 3, 4, 5, 6, 7, 9, 10, 11),
                     (0, 0, 1, 2, 3, 4, 4, 0, 5, 0, 0, 0, 6, 0, 7, 0, 5, 0, 5, 6, 8, 9, 10)),
}


def routes(entries, client):
    routing = IO['read'](BASE['DEF']['VICTORY']['ROUTING'])
    source = IO['read'](HERE.parent / 'source-evidence.json')
    roles = {row['roleId']: row for row in source['players']}
    labels = {row['slot']: row['id'] for row in routing['items'][0]['enabledSlots']}
    if any(labels[action] != code for action, code in CODE.items()):
        raise ValueError('The pinned native action labels changed')
    result = {}
    with ZipFile(SOURCE / 'QQTang-Local-v1.3.4.zip') as archive:
        exe = archive.read(PREFIX + 'Client.exe')
        exe_sha = IO['digest'](exe)
        idx_sha = IO['digest'](archive.read(PREFIX + 'data/object.idx'))
        if ((exe_sha, idx_sha) != (routing['sourceClientSha256'], routing['sourcePackageIndexSha256'])
                or rb'object\%s\%s%d_%s.img' not in exe):
            raise ValueError('The pinned ordinary action resolver changed')
        if client and IO['digest']((client / 'Client.exe').read_bytes()) != exe_sha:
            raise ValueError('The target executable differs')
        loose = {name.removeprefix(PREFIX).casefold() for name in archive.namelist()
                 if name.startswith(PREFIX)}
        for (role, action), (identity, _cels, phases) in DESIGNS.items():
            row = roles[role]
            native_ini = row['archiveMember'].removeprefix(PREFIX)
            ini = archive.read(row['archiveMember'])
            config = RawConfigParser()
            config.read_string(ini.decode(row['encoding']))
            cloth = config.getint('stand', 'cloth')
            gate = config.getint(action, 'cloth')
            cfg = Path(native_ini).with_suffix('.cfg')
            path = f'object/cloth/cloth{cloth}_{action}.img'
            alternate = f'object/cloth/cloth{gate}_{action}.img'
            if (IO['digest'](ini) != row['sha256'] or cloth != 10001 + 100 * role
                    or gate != cloth + (5 if action == 'wait' else 1)
                    or cfg.as_posix().casefold() in loose
                    or path not in entries or path in loose or alternate in entries or alternate in loose):
                raise ValueError(f'Unexpected ordinary cloth route for Role{role} {action}')
            if client and ((client / native_ini).read_bytes() != ini or (client / cfg).exists()
                           or (client / path).exists() or (client / alternate).exists()):
                raise ValueError(f'The target resolves a different ordinary cloth route for Role{role} {action}')
            result[role, action] = {
                'roleId': role, 'identity': identity, 'roleIni': native_ini,
                'roleIniSha256': row['sha256'], 'nativePath': path, 'action': action,
                'baseClothId': cloth, 'configuredGate': gate, 'absentGateNumberPath': alternate,
                'actionCode': CODE[action], 'resourceKey': (22 << 24) | (cloth << 8) | CODE[action],
                'nativeAliases': phases, 'distinctOriginalCels': max(phases) + 1,
            }
    return result, exe_sha, idx_sha


def load_cels(identity, action, order):
    folder = HERE / identity
    master = folder / f'{action}-master.png'
    receipt = folder / f'{master.name}.generation.json'
    provenance = IO['read'](receipt)
    for item in (provenance, provenance['prompt'], *provenance['references']):
        if IO['record'](ROOT / item['file'])['sha256'] != item['sha256']:
            raise ValueError(f'Original art provenance differs: {item["file"]}')
    with Image.open(master) as sheet:
        if sheet.mode != 'RGBA' or sheet.getchannel('A').getextrema() != (0, 255):
            raise ValueError('The original master needs transparent and opaque pixels')
        rows = 2 if action == 'wait' else 3
        selected = []
        for index in order:
            row, col = divmod(index, 4)
            cell = (col * sheet.width // 4, row * sheet.height // rows,
                    (col + 1) * sheet.width // 4, (row + 1) * sheet.height // rows)
            cel = sheet.crop(cell)
            alpha = cel.getchannel('A')
            strong = alpha.point(lambda value: 255 if value >= 144 else 0)
            left, top, right, bottom = strong.getbbox() or (0, 0, 0, 0)
            if (min(left, top, cel.width - right, cel.height - bottom) < 4
                    or right - left < cel.width / 3 or bottom - top < cel.height / 2):
                raise ValueError(f'Original cell has no safely isolated full character: {master.name} {index}')
            rim = 2
            matte = strong.filter(ImageFilter.MaxFilter(2 * rim + 1))
            alpha.paste(0, (0, 0, cel.width, cel.height), ImageOps.invert(matte))
            cel.putalpha(alpha)
            cropped = cel.crop((left - rim, top - rim, right + rim, bottom + rim))
            selected.append((cropped, {'sourceCel': index, 'sourceCell': cell,
                                       'sourceA144Bounds': [left, top, right, bottom]}))
    return selected, IO['record'](receipt)


def render(stock_bank, target_bank, route, order, check):
    path, phases = route['nativePath'], route['nativeAliases']
    stock, compressed_hash = READER.unpack_resource(stock_bank[0], stock_bank[2][path])
    if READER.unpack_resource(target_bank[0], target_bank[2][path]) != (stock, compressed_hash):
        raise ValueError(f'The target already changes the native original at {path}')
    original, _ = NATIVE['inspect_native'](stock, metadata_only=True)
    slots = original['frames']
    hashes = [slot['encodedPixelSha256'] for slot in slots]
    unique = list(dict.fromkeys(hashes))
    if ((original['declaredCanvas'], original['directions']) != ([100, 100], 1)
            or tuple(unique.index(key) for key in hashes) != phases
            or any(slot['empty'] for slot in slots) or len(order) != len(unique)):
        raise ValueError(f'Native occupied positions or aliases differ at {path}')
    cels, provenance = load_cels(route['identity'], route['action'], order)
    painted = []
    registrations = []
    for key, (cel, evidence) in zip(unique, cels, strict=True):
        source = NATIVE['decode_native_frame'](stock, slots[hashes.index(key)])
        image, registration = BASE['registered'](cel, source, False)
        painted.append(image)
        registrations.append({**evidence, **registration})
    binary, after, decoded = NATIVE['replace_frames'](
        stock, {index: painted[phase] for index, phase in enumerate(phases)})
    encoded, _ = NATIVE['inspect_native'](binary, metadata_only=True)
    encoded_hashes = [slot['encodedPixelSha256'] for slot in encoded['frames']]
    unique_encoded = list(dict.fromkeys(encoded_hashes))
    if (IO['framing'](stock, slots) != IO['framing'](binary, after['frames'])
            or tuple(unique_encoded.index(value) for value in encoded_hashes) != phases):
        raise ValueError(f'Native frame fields or replacement alias topology differ at {path}')

    folder = HERE / route['identity'] / route['action']
    cols = min(8, len(slots))
    contact = Image.new('RGBA', (cols * 100, ((len(slots) + cols - 1) // cols) * 100), '#293e35')
    draw = ImageDraw.Draw(contact)
    frames, previews = [], []
    for (slot, image), phase in zip(decoded, phases, strict=True):
        index = slot['index']
        registration = registrations[phase]
        stock_box = registration['stockStrongBounds']
        bounds = IO['measure'](image)['32']['bounds']
        fraction = CONNECTED(image)
        if (bounds is None or abs(bounds[3] - stock_box[3]) > 2
                or bounds[3] - bounds[1] < 0.79 * (stock_box[3] - stock_box[1])
                or fraction < 0.94):
            raise ValueError(f'Pose loses floor, height or continuity at {path} {index}: {bounds}, {fraction}')
        preview = Image.new('RGBA', (100, 100))
        preview.alpha_composite(image, tuple(slot['frameOffset']))
        previews.append(preview)
        x, y = (index % cols) * 100, (index // cols) * 100
        contact.alpha_composite(preview, (x, y))
        draw.text((x + 6, y + 86), f'{index:02} / {phase}', fill='#f2e4bf')
        frames.append({'index': index, **IO['png_write'](folder / f'frame-{index:02}.png', image, check),
                       'phase': phase, 'registration': registration, 'nativeOffset': slot['frameOffset'],
                       'renderedA32Bounds': bounds, 'connectedA32': fraction})
    buffer = BytesIO()
    previews[0].save(buffer, format='PNG', save_all=True, append_images=previews[1:],
                     duration=125, loop=0, disposal=1, blend=0)
    common = {'nativePath': path, 'sourceSha256': IO['digest'](stock), 'sourcePacked': True,
              'sourceLoose': False}
    item = {**common, **IO['write'](folder / Path(path).name, binary, check), 'frames': frames,
            'sourceArtwork': provenance, 'contact': IO['png_write'](folder / 'contact.png', contact, check),
            'motionPreview': IO['write'](folder / 'motion.apng', buffer.getvalue(), check)}
    proof = {**common, 'sourcePackageEntry': stock_bank[2][path],
             'sourceCompressedSha256': compressed_hash, 'metadata': original}
    return item, proof


def build(base, client, check):
    stock = INDEXED(SOURCE)
    target = stock if base == SOURCE else INDEXED(base)
    if not target[0].startswith(stock[0]):
        raise ValueError('The target package must preserve the fixed archive prefix')
    route_items, exe_sha, idx_sha = routes(stock[2], client)
    items, proofs = [], []
    for key, (_identity, order, _phases) in DESIGNS.items():
        item, proof = render(stock, target, route_items[key], order, check)
        items.append(item)
        proofs.append(proof)
    destination = HERE / ('stock-overlay-v1' if base == SOURCE else 'patched-overlay-v1')
    contract = {'schemaVersion': 1, 'sourceArchiveSha256': READER.ARCHIVE_SHA256,
                'sourcePackage': {'sha256': IO['digest'](target[0])},
                'sourceIndex': {'sha256': IO['digest'](target[1])}, 'items': proofs}
    manifest = destination / 'manifest.json'
    route = {'sourceClientSha256': exe_sha, 'sourcePackageIndexSha256': idx_sha,
             'items': list(route_items.values())}
    IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': __doc__, 'items': items,
                               'sourceContract': IO['json_write'](destination / 'source-contract.json', contract, check),
                               'route': IO['json_write'](HERE / 'routing-evidence.json', route, check),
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
    manifest, contract, count = build(base, args.client_root, args.check)
    if args.fixture:
        FIXTURE['fixture'](base, manifest, contract, args.check)
    print(f'{len(contract["items"])} ordinary native banks, {count} occupied positions')


if __name__ == '__main__':
    main()
