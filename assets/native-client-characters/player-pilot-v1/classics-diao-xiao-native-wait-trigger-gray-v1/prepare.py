"""Adapt the original Diao Chan and Xiao Qiao color actions to the native grayscale banks."""

import argparse
from io import BytesIO
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
COLOR = HERE.parent / 'classics-diao-xiao-native-wait-trigger-v1'
COLOR_MANIFEST = COLOR / 'stock-overlay-v1/manifest.json'
BASE = runpy.run_path(str(COLOR / 'prepare.py'))
ROOT, SOURCE, PREFIX, IO, NATIVE, READER, FIXTURE, INDEXED = (
    BASE[key] for key in ('ROOT', 'SOURCE', 'PREFIX', 'IO', 'NATIVE', 'READER', 'FIXTURE', 'INDEXED')
)
GRAY = BASE['BASE']['GRAY']
ALIASES = {
    (2, 'wait'): (0, 0, 0, 0, 1, 2, 3, 4, 5, 4),
    (2, 'trigger'): BASE['DESIGNS'][2, 'trigger'][2],
    (5, 'wait'): (0, 1, 2, 3, 4, 3, 4, 3, 0),
    (5, 'trigger'): BASE['DESIGNS'][5, 'trigger'][2],
}


def gray_routes(entries, client):
    colors, exe_sha, idx_sha = BASE['routes'](entries, client)
    with ZipFile(SOURCE / 'QQTang-Local-v1.3.4.zip') as archive:
        if rb'object\%s\%s%d_%s_m.img' not in archive.read(PREFIX + 'Client.exe'):
            raise ValueError('The pinned monochrome variant resolver changed')
        loose = {name.removeprefix(PREFIX).casefold() for name in archive.namelist()
                 if name.startswith(PREFIX)}
    for key, phases in ALIASES.items():
        color = colors[key]
        path = color['nativePath'].removesuffix('.img') + '_m.img'
        alternate = color['absentGateNumberPath'].removesuffix('.img') + '_m.img'
        if (path not in entries or path in loose or alternate in entries or alternate in loose
                or (client and ((client / path).exists() or (client / alternate).exists()))):
            raise ValueError(f'Unexpected monochrome cloth route at {path}')
        yield {**color, 'colorPath': color['nativePath'], 'nativePath': path,
               'absentGateNumberPath': alternate, 'variantBit': 0x80,
               'resourceKey': color['resourceKey'] | 0x80, 'nativeAliases': phases,
               'distinctOriginalCels': max(phases) + 1,
               'sourceClientSha256': exe_sha, 'sourcePackageIndexSha256': idx_sha}


def inspect(raw, expected):
    meta, _ = NATIVE['inspect_native'](raw, metadata_only=True)
    hashes = [slot['encodedPixelSha256'] for slot in meta['frames']]
    unique = list(dict.fromkeys(hashes))
    if ((meta['declaredCanvas'], meta['directions']) != ([100, 100], 1)
            or any(slot['empty'] for slot in meta['frames'])
            or tuple(unique.index(key) for key in hashes) != expected):
        raise ValueError('Native positions or alias topology differ')
    return meta


def gray_frame(donor, donor_slot, original, original_slot):
    if ((donor_slot['frameOffset'], donor.size) == (original_slot['frameOffset'], original.size)):
        painting = donor
        method = 'same_window_grayscale'
    else:
        painting = GRAY['silhouette_fit'](donor, donor_slot, original_slot)
        method = 'uniform_actor_silhouette'
    luminance = ImageOps.grayscale(painting)
    return Image.merge('RGBA', (luminance, luminance, luminance, painting.getchannel('A'))), method


def render(stock, target, route, donor_record, check):
    path, phases = route['nativePath'], route['nativeAliases']
    source_entry = stock[2][path]
    original, compressed = READER.unpack_resource(stock[0], source_entry)
    if (target[2][path] != source_entry
            or READER.unpack_resource(target[0], target[2][path]) != (original, compressed)):
        raise ValueError(f'The target base changes the original grayscale entry at {path}')
    donor = GRAY['checked'](donor_record)
    if target is not stock and READER.unpack_resource(target[0], target[2][route['colorPath']])[0] != donor:
        raise ValueError(f'The approved color donor is not active at {route["colorPath"]}')
    color_phases = BASE['DESIGNS'][route['roleId'], route['action']][2]
    donor_meta = inspect(donor, color_phases)
    source = inspect(original, phases)
    slots, donor_slots = source['frames'], donor_meta['frames']
    painted, registrations = {}, {}
    for phase in dict.fromkeys(phases):
        i = phases.index(phase)
        source_slot, donor_slot = slots[i], donor_slots[i]
        stock_frame = NATIVE['decode_native_frame'](original, source_slot)
        donor_frame = NATIVE['decode_native_frame'](donor, donor_slot)
        painted[phase], method = gray_frame(donor_frame, donor_slot, stock_frame, source_slot)
        registrations[phase] = {'colorFrame': i, 'colorPhase': color_phases[i], 'method': method,
                                'colorAlpha': IO['measure'](donor_frame)}
    raw, _, decoded = NATIVE['replace_frames'](
        original, {i: painted[phase] for i, phase in enumerate(phases)})
    output = inspect(raw, phases)
    if IO['framing'](original, slots) != IO['framing'](raw, output['frames']):
        raise ValueError(f'Grayscale native framing differs at {path}')

    folder = HERE / route['identity'] / route['action']
    columns = min(8, len(slots))
    contact = Image.new('RGBA', (columns * 100, ((len(slots) + columns - 1) // columns) * 100), '#35453d')
    draw = ImageDraw.Draw(contact)
    frames, preview_frames = [], []
    for (slot, image), phase in zip(decoded, phases, strict=True):
        i = slot['index']
        registration = registrations[phase]
        connected = GRAY['connected_fraction'](image)
        alpha = IO['measure'](image)
        bounds = alpha['32']['bounds']
        donor_bounds = registration['colorAlpha']['32']['bounds']
        donor_height = donor_bounds[3] - donor_bounds[1]
        channels = [max(r, g, b) - min(r, g, b) for r, g, b, a in image.get_flattened_data() if a >= 8]
        if (bounds is None or connected < 0.97 or not channels or max(channels) > 8
                or bounds[3] - bounds[1] < min(image.height, donor_height) - 2
                or bounds[3] < min(image.height, donor_bounds[3]) - 2
                or (registration['method'] == 'same_window_grayscale' and alpha != registration['colorAlpha'])):
            raise ValueError(f'Grayscale conversion lost visible color-donor geometry at {path} {i}')
        preview = Image.new('RGBA', (100, 100))
        preview.alpha_composite(image, tuple(slot['frameOffset']))
        preview_frames.append(preview)
        x, y = i % columns * 100, i // columns * 100
        contact.alpha_composite(preview, (x, y))
        draw.text((x + 6, y + 86), f'{i:02} / {phase}', fill='#ece6d4')
        frames.append({'index': i, **IO['png_write'](folder / f'frame-{i:02}.png', image, check),
                       'phase': phase, **registration, 'connectedA32': connected,
                       'outputA32Bounds': bounds, 'nativeOffset': slot['frameOffset'],
                       'maximumChannelDelta': max(channels)})
    animation = BytesIO()
    preview_frames[0].save(animation, format='PNG', save_all=True, append_images=preview_frames[1:],
                           duration=125, loop=0, disposal=1, blend=0)
    shared = {'nativePath': path, 'sourceSha256': IO['digest'](original), 'sourcePacked': True, 'sourceLoose': False}
    item = {**shared, **IO['write'](folder / Path(path).name, raw, check), 'frames': frames,
            'sourceArtwork': {key: donor_record[key] for key in ('nativePath', 'file', 'sha256')},
            'contact': IO['png_write'](folder / 'contact.png', contact, check),
            'motionPreview': IO['write'](folder / 'motion.apng', animation.getvalue(), check)}
    proof = {**shared, 'sourcePackageEntry': source_entry,
             'sourceCompressedSha256': compressed, 'metadata': source}
    return item, proof


def build(base, client, check):
    stock = INDEXED(SOURCE)
    target = stock if base == SOURCE else INDEXED(base)
    if not target[0].startswith(stock[0]):
        raise ValueError('The target does not retain the fixed package prefix')
    color_donors = {item['nativePath']: item for item in IO['read'](COLOR_MANIFEST)['items']}
    routes = list(gray_routes(stock[2], client))
    pairs = [render(stock, target, route, color_donors[route['colorPath']], check) for route in routes]
    items, proofs = zip(*pairs, strict=True)
    output = HERE / ('stock-overlay-v1' if base == SOURCE else 'diao-xiao-wait-trigger-gray-overlay-v1')
    contract = {'schemaVersion': 1, 'sourceArchiveSha256': READER.ARCHIVE_SHA256,
                'sourcePackage': {'sha256': IO['digest'](target[0])},
                'sourceIndex': {'sha256': IO['digest'](target[1])}, 'items': proofs}
    evidence = {'schemaVersion': 1, 'sourceColorManifest': IO['record'](COLOR_MANIFEST),
                'filenameResolverVA': '0x447bd0', 'variantFormatVA': '0x798e54',
                'items': routes, 'nativeRuntimeVerified': False}
    manifest = output / 'manifest.json'
    IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': __doc__, 'items': items,
                               'sourceContract': IO['json_write'](output / 'source-contract.json', contract, check),
                               'route': IO['json_write'](HERE / 'routing-evidence.json', evidence, check),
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
    print(f'{len(contract["items"])} grayscale native banks, {frames} occupied positions')


if __name__ == '__main__':
    main()
