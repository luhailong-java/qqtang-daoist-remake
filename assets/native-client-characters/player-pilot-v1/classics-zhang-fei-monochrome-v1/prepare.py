"""Export native grey action variants from Zhang Fei's installed original color work."""

import argparse
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageOps

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
GUIDE = runpy.run_path(str(ROOT / 'assets/native-client-effects/spring-native-four-way-guide-v1/prepare.py'))
FIT, IO, CODEC, STOCK = (GUIDE[k] for k in ('FIT', 'IO', 'CODEC', 'STOCK'))
ARCHIVE_PREFIX = 'QQTang-Local/runtime/client-patched/'
COLOR_DIRECTORIES = {
    'wait': 'classics-zhang-fei-idle-trigger-v1',
    'trigger': 'classics-zhang-fei-idle-trigger-v1',
    'win': 'classics-zhang-fei-victory-v1',
    'die': 'classics-zhang-fei-defeat-v1',
    'cry': 'classics-zhang-fei-defeat-v1',
    'lose': 'classics-zhang-fei-defeat-v1',
}
CLIENT_SHA = '670af4f24b3db6bac030a61d628cedc8e4522468f4ef4cb88a2239ad6b946f74'


def gray_branch(client, role_id, cloth_id):
    ini = f'object/player/player{role_id}.ini'
    with ZipFile(FIT['ARCHIVE']) as archive:
        original_ini = archive.read(ARCHIVE_PREFIX + ini)
        exe = archive.read(ARCHIVE_PREFIX + 'Client.exe')
    if IO['digest'](exe) != CLIENT_SHA or rb'object\%s\%s%d_%s_m.img' not in exe:
        raise ValueError('Pinned client does not establish the named gray asset route')
    if client and (IO['digest']((client / 'Client.exe').read_bytes()) != CLIENT_SHA
                   or (client / ini).read_bytes() != original_ini):
        raise ValueError('Target executable or role registration differs')
    return {'exeSha256': CLIENT_SHA, 'roleIni': ini, 'roleIniSha256': IO['digest'](original_ini),
            'roleId': role_id, 'clothId': cloth_id, 'resolverVA': '0x447bd0',
            'clothCategory': 22, 'clothCaseVA': '0x447cfc',
            'variantBit': '0x80', 'variantFormatVA': '0x798e54',
            'variantFormat': r'object\%s\%s%d_%s_m.img', 'runtimeSelectionObserved': False}


def package(data):
    raw, index, rows = FIT['package'](data)
    return raw, index, {GUIDE['normalize'](row['path']): row for row in rows}


def suppress_specks(image):
    alpha = image.getchannel('A')
    width = alpha.width
    pixels = bytearray(alpha.tobytes())
    pending = {(i % width, i // width) for i, value in enumerate(pixels) if value >= 8}
    while pending:
        component = [pending.pop()]
        for x, y in component:
            neighbors = {(x+dx, y+dy) for dx in (-1,0,1) for dy in (-1,0,1)}
            unseen = neighbors & pending
            pending.difference_update(unseen)
            component.extend(unseen)
        if len(component) <= 3:
            for x, y in component:
                pixels[y*width+x] = 0
    image.putalpha(Image.frombytes('L', alpha.size, bytes(pixels)))
    return image


def prepare(base_data, client, check, *, output=HERE, role_id=16, cloth_id=11601, bindings=None, max_alpha_loss=.015):
    branch = gray_branch(client, role_id, cloth_id)
    if bindings is None:
        bindings = {label: HERE.parent / folder / 'manifest.json' for label, folder in COLOR_DIRECTORIES.items()}
    stock, _, stock_rows = package(STOCK)
    base, index, base_rows = package(base_data)
    reader = CODEC['reader']
    items, sources, descriptions = [], [], []
    contact = Image.new('RGBA', (560, len(bindings)*96), '#253b34')
    contact.paste('#ebdfc4', (280, 0, 560, contact.height))
    banner = ImageDraw.Draw(contact)
    for row_number, (label, manifest) in enumerate(bindings.items()):
        stem = f'cloth{cloth_id}_{label}'
        color_path = f'object/cloth/{stem}.img'
        native_path = f'object/cloth/{stem}_m.img'
        donor, = [item for item in IO['read'](manifest)['items'] if GUIDE['normalize'](item['nativePath']) == color_path]
        donor_record = {key: donor[key] for key in ('file', 'sha256')}
        color = (ROOT / donor['file']).read_bytes()
        if IO['digest'](color) != donor_record['sha256']:
            raise ValueError(f'Authored color content does not match its manifest: {color_path}')
        if base_data.resolve() != STOCK.resolve() and reader.unpack_resource(base, base_rows[color_path])[0] != color:
            raise ValueError(f'Authored color resource differs on installation target: {color_path}')
        row = stock_rows[native_path]
        gray, packed_hash = reader.unpack_resource(stock, row)
        if base_rows[native_path] != row or reader.unpack_resource(base, base_rows[native_path]) != (gray, packed_hash):
            raise ValueError(f'Candidate gray target is already modified: {native_path}')
        baseline, _ = CODEC['inspect_native'](gray, metadata_only=True)
        art, _ = CODEC['inspect_native'](color, metadata_only=True)
        replacements, details = {}, []
        for gray_slot, color_slot in zip(baseline['frames'], art['frames'], strict=True):
            if gray_slot['empty'] or color_slot['empty'] or gray_slot['index'] != color_slot['index']:
                raise ValueError(f'Different animation slot in {native_path}')
            reference = CODEC['decode_native_frame'](gray, gray_slot).getchannel('A')
            authored = CODEC['decode_native_frame'](color, color_slot)
            # Leave a transparent border around the image to make clipping and
            # subsequent resampling independent of the existing native window.
            authored = ImageOps.expand(authored, border=2, fill=(0, 0, 0, 0))
            fitted, placement = GUIDE['register'](authored, reference)
            fitted = suppress_specks(fitted)
            luminance = ImageOps.grayscale(fitted)
            fitted = Image.merge('RGBA', (luminance, luminance, luminance, fitted.getchannel('A')))
            replacements[gray_slot['index']] = fitted
            details.append({**placement, 'expectedCoverage': FIT['coverage'](reference)})
        binary, _, frames = CODEC['replace_frames'](gray, replacements)
        previous_end = 0
        sequence = []
        for (slot, actual), original_slot, record in zip(frames, baseline['frames'], details, strict=True):
            i = slot['index']
            head = original_slot['pixelDataOffset']
            if binary[previous_end:head] != gray[previous_end:head] or slot['frameOffset'] != original_slot['frameOffset']:
                raise ValueError(f'Frame header or alignment changed: {native_path} {i}')
            coverage = FIT['coverage'](actual.getchannel('A'))
            for reference, measured in zip(record['expectedCoverage'], coverage, strict=True):
                loss = 1 - measured['pixels']/reference['pixels']
                if not 0 <= loss <= max_alpha_loss:
                    raise ValueError(f'Gray native alpha coverage drift: {native_path} {i}, lost {loss:.2%}')
            previous_end = head + original_slot['pixelByteLength']
            seen_colors = (max(r,g,b)-min(r,g,b) for r,g,b,a in actual.get_flattened_data() if a>=8)
            if max(seen_colors) > 8:
                raise ValueError(f'Gray native encoding developed a color cast: {native_path} {i}')
            png = IO['png_write'](output / label / f'{i:02d}.png', actual, check)
            record.update({'image': png, 'frameOffset': slot['frameOffset'], 'index': i, 'decodedCoverage': coverage})
            sequence.append({'index': i, **png})
            selected = sorted({0, len(frames)//3, 2*len(frames)//3, len(frames)-1})
            if i in selected:
                column = selected.index(i)
                for x in (0, 280):
                    contact.alpha_composite(actual, (x+column*70+(70-actual.width)//2, row_number*96+13))
        if len(binary) != len(gray) or binary[previous_end:] != gray[previous_end:]:
            raise ValueError(f'Gray binary framing changed: {native_path}')
        for x, fill in ((0,'#fae9cb'), (280,'#293f33')):
            banner.text((x+8, row_number*96+79), label, fill=fill)
        shared = {'nativePath': native_path, 'sourceSha256': IO['digest'](gray), 'sourcePacked': True, 'sourceLoose': False}
        items.append({**shared, **IO['write'](output / f'{stem}_m.img', binary, check), 'frames': sequence})
        sources.append({**shared, 'sourcePackageEntry': row, 'sourceCompressedSha256': packed_hash, 'metadata': baseline})
        descriptions.append({'action': label, 'path': native_path, 'colorManifest': IO['record'](manifest),
                             'derivedFrom': donor_record, 'frames': details})
    IO['json_write'](output / 'art-evidence.json', {'schemaVersion': 1, 'route': branch, 'actions': descriptions,
                     'review': IO['png_write'](output / 'native-contact.png', contact, check)}, check)
    return items, sources, IO['digest'](base), IO['digest'](index)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--verify-client', type=Path)
    parser.add_argument('--base-data', type=Path, default=STOCK)
    parser.add_argument('--overlay', choices=('zhang-monochrome-fixture-v1','zhang-monochrome-live-v1'),
                        default='zhang-monochrome-fixture-v1')
    args = parser.parse_args()
    items, sources, package_sha, index_sha = prepare(args.base_data, args.verify_client, args.check)
    folder = HERE / args.overlay
    contract = {
        'schemaVersion': 1,
        'sourceArchiveSha256': 'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7',
        'sourcePackage': {'sha256': package_sha}, 'sourceIndex': {'sha256': index_sha},
        'items': sources,
    }
    source = IO['json_write'](folder / 'source-contract.json', contract, args.check)
    manifest = folder / 'manifest.json'
    IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': 'Original Zhang Fei monochrome action variants',
                     'sourceContract': source, 'items': items}, args.check)
    if args.fixture:
        FIT['UTIL']['fixture'](args.base_data, manifest, contract, args.check)
    print(f'{len(items)} native monochrome action images and {sum(len(item["frames"]) for item in items)} frames verified.')


if __name__ == '__main__':
    main()
