"""Adapt original Queen, Sha Seng, and Iron Fan art to native monochrome actions."""

import argparse
from configparser import RawConfigParser
from io import BytesIO
from pathlib import Path
import runpy
import struct
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
BASE = runpy.run_path(str(HERE.parent / 'classics-diao-xiao-native-wait-trigger-gray-v1/prepare.py'))
ROOT, SOURCE, PREFIX, IO, NATIVE, READER, FIXTURE, INDEXED, GRAY = (
    BASE[key] for key in ('ROOT', 'SOURCE', 'PREFIX', 'IO', 'NATIVE', 'READER', 'FIXTURE', 'INDEXED', 'GRAY')
)
SLUG = 'queen-sha-seng-iron-fan-monochrome'
ACTIONS = {'wait': (11, 5), 'trigger': (2, 1), 'win': (10, 3), 'lose': (8, 4)}
CFG_CLOTH_ORDER = ('stand', 'walk', 'trigger', 'die', 'win', 'lose', 'wait')
DONORS = {
    19: ('nu-er-guo-wang', 'classics-queen-native-actions-v1/{action}/stock-overlay/manifest.json'),
    21: ('sha-seng', 'classics-sha-seng-native-actions-v1/all-stock-overlay/manifest.json'),
    22: ('tie-shan-gong-zhu', 'classics-iron-fan-native-actions-v1/stock-overlay/manifest.json'),
}
EXPECTED_ALIASES = {
    (19, 'wait'): (0, 1, 2, 3, 4, 5, 6, 5, 6, 1),
    (19, 'trigger'): (0, 1, 2, 3, 4, 0, 2, 0, 5, 6, 7, 6, 8, 6, 9, 6, 10, 6, 10, 11, 12, 13, 14),
    (19, 'win'): tuple(range(10)),
    (19, 'lose'): (0, 1),
    (21, 'wait'): (*range(10), 0),
    (21, 'trigger'): (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 5, 11, 1, 12, 9, 13, 5, 14, 15, 16, 17, 18),
    (21, 'win'): (*range(19), 11),
    (21, 'lose'): (0, 0, 0),
    (22, 'wait'): (0, 0, 1, 2, 3, 4, 2, 3, 4),
    (22, 'trigger'): (0, 0, 1, 2, 3, 4, 4, 0, 5, 0, 6, 0, 5, 0, 6, 0, 5, 0, 5, 7, 8, 9, 10),
    (22, 'win'): (0, 1, 2),
    (22, 'lose'): (0, 1),
}
DONOR_POSITIONS = {(21, 'lose'): (1,)}


def route_records(entries, client):
    source = IO['read'](HERE.parent / 'source-evidence.json')
    roles = {role['roleId']: role for role in source['players']}
    with ZipFile(SOURCE / 'QQTang-Local-v1.3.4.zip') as archive:
        exe = archive.read(PREFIX + 'Client.exe')
        exe_sha = IO['digest'](exe)
        if exe_sha != GRAY['EXE_SHA'] or rb'object\%s\%s%d_%s_m.img' not in exe:
            raise ValueError('The native monochrome filename resolver changed')
        if client and IO['digest']((client / 'Client.exe').read_bytes()) != exe_sha:
            raise ValueError('The target client uses a different monochrome filename resolver')
        loose = {name.removeprefix(PREFIX).casefold(): name for name in archive.namelist()
                 if name.startswith(PREFIX)}
        for role, (identity, manifest_pattern) in DONORS.items():
            entry = roles[role]
            ini = archive.read(entry['archiveMember'])
            relative = Path(entry['archiveMember'].removeprefix(PREFIX))
            cfg_relative = relative.with_suffix('.cfg')
            cfg_name = loose.get(cfg_relative.as_posix().casefold())
            archive_cfg = archive.read(cfg_name) if cfg_name else None
            settings = RawConfigParser()
            settings.read_string(ini.decode(entry['encoding']))
            cloth = settings.getint('stand', 'cloth')
            if IO['digest'](ini) != entry['sha256'] or cloth != 10001 + 100 * role:
                raise ValueError(f'Unexpected cloth routing for Role{role}')
            cfg = archive_cfg
            if client:
                current = client / cfg_relative
                cfg = current.read_bytes() if current.exists() else None
                if ((client / relative).read_bytes() != ini
                        or (archive_cfg is not None and cfg != archive_cfg)):
                    raise ValueError(f'A different role descriptor is active for Role{role}')
            if cfg is not None:
                expected = tuple(settings.getint(section, 'cloth') for section in CFG_CLOTH_ORDER)
                if len(cfg) != 532 or struct.unpack_from('<7I', cfg, 13 * 28) != expected:
                    raise ValueError(f'The compiled cloth fields differ for Role{role}')
            for action, (code, relative_gate) in ACTIONS.items():
                gate = settings.getint(action, 'cloth')
                color = f'object/cloth/cloth{cloth}_{action}.img'
                gray = f'object/cloth/cloth{cloth}_{action}_m.img'
                alternate = f'object/cloth/cloth{gate}_{action}_m.img'
                if gate != cloth + relative_gate:
                    raise ValueError(f'The native action gate changed for Role{role} {action}')
                if (not {color, gray} <= entries.keys() or color in loose or gray in loose
                        or alternate in loose or alternate in entries
                        or (client and any((client / path).exists() for path in (color, gray, alternate)))):
                    raise ValueError(f'A different packed or loose file resolves at {gray}')
                route = {'roleId': role, 'identity': identity, 'action': action, 'nativePath': gray,
                         'colorPath': color, 'roleIni': relative.as_posix(), 'roleIniSha256': entry['sha256'],
                         'roleCfgSha256': IO['digest'](cfg) if cfg is not None else None,
                         'baseClothId': cloth, 'configuredGate': gate, 'absentGateNumberPath': alternate,
                         'resourceKey': (22 << 24) | (cloth << 8) | code | 0x80,
                         'colorManifest': IO['record'](HERE.parent / manifest_pattern.format(action=action))}
                if cfg is not None:
                    route.update(roleCfg=cfg_relative.as_posix(), roleCfgInSourceArchive=archive_cfg is not None,
                                 roleCfgClothFields=dict(zip(CFG_CLOTH_ORDER, expected, strict=True)))
                yield route


def frame_aliases(slots):
    phases = {}
    return tuple(None if slot['empty'] else phases.setdefault(slot['encodedPixelSha256'], len(phases))
                 for slot in slots)


def convert(original, donor, route):
    raw_meta, _ = NATIVE['inspect_native'](original, metadata_only=True)
    color_meta, _ = NATIVE['inspect_native'](donor, metadata_only=True)
    slots, donors = raw_meta['frames'], color_meta['frames']
    phases = frame_aliases(slots)
    key = route['roleId'], route['action']
    if (phases != EXPECTED_ALIASES[key]
            or (raw_meta['declaredCanvas'], raw_meta['directions'], len(slots))
            != (color_meta['declaredCanvas'], color_meta['directions'], len(donors))):
        raise ValueError(f'The native or original-art slot geometry changed at {route["nativePath"]}')
    order = tuple(phase for phase in dict.fromkeys(phases) if phase is not None)
    color_positions = DONOR_POSITIONS.get(key, tuple(phases.index(phase) for phase in order))
    art, evidence = {}, {}
    for phase, color_index in zip(order, color_positions, strict=True):
        native = slots[phases.index(phase)]
        color = donors[color_index]
        if color['empty']:
            raise ValueError(f'An empty color slot cannot supply native pose {phase}')
        source_image = NATIVE['decode_native_frame'](original, native)
        color_image = NATIVE['decode_native_frame'](donor, color)
        art[phase], method = BASE['gray_frame'](color_image, color, source_image, native)
        evidence[phase] = {'colorFrame': color_index, 'method': method, 'colorOffset': color['frameOffset'],
                           'colorAlpha': IO['measure'](color_image), 'fittedAlpha': IO['measure'](art[phase]),
                           'colorConnectedA32': GRAY['connected_fraction'](color_image)}
    raw, _, decoded = NATIVE['replace_frames'](
        original, {i: art[phase] for i, phase in enumerate(phases) if phase is not None})
    output, _ = NATIVE['inspect_native'](raw, metadata_only=True)
    if (frame_aliases(output['frames']) != phases
            or IO['framing'](raw, output['frames']) != IO['framing'](original, slots)):
        raise ValueError(f'Output native framing, blank records or aliases differ at {route["nativePath"]}')
    return raw, raw_meta, phases, decoded, evidence


def previews(folder, metadata, phases, decoded, evidence, check):
    width, height = metadata['declaredCanvas']
    slots = metadata['frames']
    columns = min(8, len(slots))
    rows = (len(slots) + columns - 1) // columns
    contact = Image.new('RGBA', (columns * width, rows * height), '#34453c')
    draw = ImageDraw.Draw(contact)
    decoded = {slot['index']: frame for slot, frame in decoded}
    frames, previews = [], []
    for index, (slot, phase) in enumerate(zip(slots, phases, strict=True)):
        preview = Image.new('RGBA', (width, height))
        label = f'{index:02} / empty'
        if phase is not None:
            image = decoded[index]
            registration = evidence[phase]
            fraction = GRAY['connected_fraction'](image)
            alpha = IO['measure'](image)
            colors = [max(r, g, b) - min(r, g, b) for r, g, b, a in image.get_flattened_data() if a >= 8]
            fitted = registration['fittedAlpha']['32']['bounds']
            actual = alpha['32']['bounds']
            if (not colors or max(colors) > 8 or actual is None
                    or max(abs(a - b) for a, b in zip(actual, fitted, strict=True)) > 1
                    or fraction < max(0.94, registration['colorConnectedA32'] - 0.035)):
                raise ValueError(f'Encoded visible geometry or monochrome shades differ at {folder.name} {index}')
            preview.alpha_composite(image, tuple(slot['frameOffset']))
            frames.append({'index': index, 'phase': phase, 'nativeOffset': slot['frameOffset'],
                           **registration, 'connectedA32': fraction, 'renderedA32Bounds': actual,
                           'maximumChannelDelta': max(colors),
                           **IO['png_write'](folder / f'frame-{index:02}.png', image, check)})
            label = f'{index:02} / {phase}'
        x, y = index % columns * width, index // columns * height
        contact.alpha_composite(preview, (x, y))
        draw.text((x + 5, y + height - 14), label, fill='#f2ebd5')
        previews.append(preview)
    stream = BytesIO()
    previews[0].save(stream, format='PNG', save_all=True, append_images=previews[1:],
                     duration=125, loop=0, disposal=1, blend=0)
    return {'frames': frames, 'contact': IO['png_write'](folder / 'contact.png', contact, check),
            'motionPreview': IO['write'](folder / 'motion.apng', stream.getvalue(), check)}


def build(base, client, check):
    stock = INDEXED(SOURCE)
    target = stock if base == SOURCE else INDEXED(base)
    if not target[0].startswith(stock[0]):
        raise ValueError('The selected base lacks the fixed original package prefix')
    items, proofs, routes = [], [], []
    for route in route_records(stock[2], client):
        path = route['nativePath']
        donor_manifest = IO['read'](ROOT / route['colorManifest']['file'])
        color_record, = [item for item in donor_manifest['items'] if item['nativePath'] == route['colorPath']]
        donor = GRAY['checked'](color_record)
        entry = stock[2][path]
        original, compressed = READER.unpack_resource(stock[0], entry)
        if (target[2][path] != entry or READER.unpack_resource(target[0], target[2][path]) != (original, compressed)):
            raise ValueError(f'The selected base already changes the native gray action at {path}')
        if target is not stock and READER.unpack_resource(target[0], target[2][route['colorPath']])[0] != donor:
            raise ValueError(f'The selected base does not resolve the approved color donor at {route["colorPath"]}')
        output, metadata, phases, decoded, evidence = convert(original, donor, route)
        folder = HERE / route['identity'] / route['action']
        common = {'nativePath': path, 'sourceSha256': IO['digest'](original), 'sourcePacked': True,
                  'sourceLoose': False}
        items.append({**common, **IO['write'](folder / Path(path).name, output, check),
                      'sourceArtwork': {key: color_record[key] for key in ('file', 'sha256', 'nativePath')},
                      **previews(folder, metadata, phases, decoded, evidence, check)})
        proofs.append({**common, 'sourcePackageEntry': entry, 'sourceCompressedSha256': compressed,
                       'metadata': metadata})
        routes.append({**route, 'nativeAliases': phases,
                       'colorFrameByNativePhase': [value['colorFrame'] for value in evidence.values()]})
    edition = 'stock' if base == SOURCE else 'overlay'
    if base == SOURCE and client is not None:
        edition = 'stock-with-client-routing'
    folder = HERE / f'{SLUG}-{edition}-v1'
    contract = {'schemaVersion': 1, 'sourceArchiveSha256': READER.ARCHIVE_SHA256,
                'sourcePackage': {'sha256': IO['digest'](target[0])},
                'sourceIndex': {'sha256': IO['digest'](target[1])}, 'items': proofs}
    evidence = {'schemaVersion': 1, 'sourceClientSha256': GRAY['EXE_SHA'], 'filenameResolverVA': '0x447bd0',
                'variantFormatVA': '0x798e54', 'variantBit': 0x80, 'items': routes, 'nativeRuntimeVerified': False}
    manifest = folder / 'manifest.json'
    route_path = (HERE if edition == 'stock' else folder) / 'routing-evidence.json'
    IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': __doc__, 'items': items,
                               'sourceContract': IO['json_write'](folder / 'source-contract.json', contract, check),
                               'route': IO['json_write'](route_path, evidence, check),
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
    print(f'{len(contract["items"])} native monochrome actions, {count} occupied frame positions')


if __name__ == '__main__':
    main()
