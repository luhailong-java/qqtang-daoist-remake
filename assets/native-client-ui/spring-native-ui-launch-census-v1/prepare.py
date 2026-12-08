"""Check the authored launch UI census and optionally read the native client files."""

import argparse
from collections import Counter
from hashlib import sha256
import json
from mmap import ACCESS_READ, mmap
from pathlib import Path, PurePosixPath
import re
import runpy


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RECEIPT = HERE / 'receipt.json'
GRAPHIC_FORMATS = {'QQF/DIMG', 'TGA', 'GIF', 'opaque-native-cursor-animation'}
SCRIPT_FORMAT = 'CPython-2.3-family-inert-constant-tree'
PASSIVE = {'Loading.swf', 'QQT2.wmv', 'res/GBK12.bmp', 'icon/jade.ico'}
STORAGE = {'packed', 'loose'}
TABLE_HEADER = 'canonicalPath\tnativePath\tstorage\tformat\tsourceSha256\tauthoredSha256\n'
SHA256 = re.compile(r'[0-9a-f]{64}')
VNET_TAB = 'object/ui/shop/rad_vnet.img'
VNET_ART = {
    'file': 'assets/native-client-ui/spring-native-shop-vnet-tab-v1/manifest.json',
    'sha256': '9707c8eddca7de0a8351715bf78d4ff0add6ff659dab31c47644787617a5d9c3',
}
BASKETBALL_ICON = 'res/uiRes/icon/eye/eye12.img'
BASKETBALL_ART = {
    'file': 'assets/native-client-ui/spring-native-inventory-basketball-v1/manifest.json',
    'sha256': '9128aeebc5ea11143c81544d0ce418e0fa2a4ae7bddb2b75e651c5c6c578d914',
}
TRANSIENT_VERIFY_IMAGE = 'res/verify.bmp'
CONDITIONAL_UI_AUDIT = HERE.parent / 'spring-native-ui-conditional-literals-v1/audit.py'


def canonical(name):
    return name.replace('\\', '/').casefold()


def inside(root, name):
    relative = PurePosixPath(name)
    if relative.is_absolute() or '..' in relative.parts or '\\' in name or ':' in name:
        raise ValueError(f'Invalid relative path: {name}')
    path = root.joinpath(*relative.parts)
    if not path.resolve().is_relative_to(root):
        raise ValueError(f'Path escapes its declared root: {name}')
    return path


def digest(data):
    return sha256(data).hexdigest()


def checked(record, supplied_path=None):
    path = inside(ROOT, record['file']) if supplied_path is None else supplied_path
    data = path.read_bytes()
    if digest(data) != record['sha256']:
        raise ValueError(f'Pinned evidence changed: {record["file"]}')
    return data


def project_sources(census, bundle):
    selected = {canonical(row['nativePath']): row for row in bundle['items']}
    if len(selected) != len(bundle['items']):
        raise ValueError('Authored bundle contains duplicate native paths')
    images, scripts = {}, set()
    for row in census['resources']:
        name, kind = row['canonicalPath'], row['format']
        if name != canonical(row['path']) or name in images or name in scripts:
            raise ValueError(f'Invalid or duplicate UI census path: {name}')
        if kind == SCRIPT_FORMAT:
            scripts.add(name)
            continue
        if kind not in GRAPHIC_FORMATS or row['storage'] not in STORAGE:
            raise ValueError(f'Unclassified native UI resource: {name}')
        authored = selected.get(name)
        if (not authored or authored['sourceSha256'] != row['sourceSha256']
                or authored['sha256'] == row['sourceSha256']):
            raise ValueError(f'No distinct authored graphic pinned for {name}')
        images[name] = (row['path'], row['storage'], kind, row['sourceSha256'], authored['sha256'])
    return images, sorted(scripts)


def table_bytes(images):
    return (TABLE_HEADER + ''.join('\t'.join((name, *row)) + '\n' for name, row in sorted(images.items()))).encode('utf-8')


def read_table(raw):
    header, body = raw.decode('utf-8').split('\n', 1)
    if header + '\n' != TABLE_HEADER:
        raise ValueError('Unexpected UI graphics table header')
    images = {}
    for line in body.splitlines():
        name, relative, storage, kind, source, authored = line.split('\t')
        if (name != canonical(relative) or name in images or storage not in STORAGE or kind not in GRAPHIC_FORMATS
                or source == authored or not all(SHA256.fullmatch(value) for value in (source, authored))):
            raise ValueError(f'Invalid frozen UI graphics row: {name}')
        images[name] = (relative, storage, kind, source, authored)
    if table_bytes(images) != raw:
        raise ValueError('UI graphics table differs from its canonical serialization')
    return images


def coverage(images, scripts):
    serialized = ''.join(f'{name}\t{storage}\t{art_sha}\n'
                         for name, (_, storage, _, _, art_sha) in sorted(images.items())).encode('utf-8')
    return {'graphics': len(images), 'nonGraphicScriptData': len(scripts),
            'storage': dict(Counter(row[1] for row in images.values())),
            'formats': dict(Counter(row[2] for row in images.values())),
            'nativePathStorageAuthoredSha256': digest(serialized)}


def verify_source(receipt, images, census_path, bundle_path):
    census = json.loads(checked(receipt['sourceCensus'], census_path))
    bundle = json.loads(checked(receipt['selectedAuthoredBundle'], bundle_path))
    if receipt['fixedArchive'] != census['sourceArchive']:
        raise ValueError('Fixed source archive evidence differs from the UI census')
    rebuilt, scripts = project_sources(census, bundle)
    if rebuilt != images or scripts != receipt['nonGraphicScriptPaths']:
        raise ValueError('Frozen UI table or script paths differ from the source projection')
    missing = {canonical(name) for name in census['unresolvedExactPathLiterals'] if '/' in name or '\\' in name}
    absent = receipt['absentQualifiedPaths']
    if set(absent) != missing:
        raise ValueError('Missing UI path evidence differs from the source census')
    declarations = {(row['canonicalPath'], row['module'], row['scope']) for row in census['bindings']
                    if row['resolution'] == 'no-exact-installed-path'}
    for name, row in absent.items():
        if (name, row['module'], row['scope']) not in declarations:
            raise ValueError(f'Absent UI path does not match its frozen declaration: {name}')
    print(f'Frozen graphics table matches both pinned source inputs across all {len(images)} paths.')


def check_receipt(receipt):
    if receipt['schemaVersion'] != 2:
        raise ValueError('Unexpected UI census receipt version')
    images = read_table(checked(receipt['graphicsTable']))
    scripts = receipt['nonGraphicScriptPaths']
    if (scripts != sorted(set(scripts)) or set(scripts) & images.keys()
            or not all(name == canonical(name) and name.endswith('.pyc') for name in scripts)
            or receipt['graphicsCoverage'] != coverage(images, scripts)):
        raise ValueError('UI coverage differs from the recorded receipt')
    absent = receipt['absentQualifiedPaths']
    if len(absent) != 9 or absent.keys() & (images.keys() | set(scripts)):
        raise ValueError('Invalid scope of absent qualified UI paths')
    for name, row in absent.items():
        if name != canonical(row['registeredPath']) or '/' not in name or not row['reason'].strip():
            raise ValueError(f'Invalid absent qualified UI declaration: {name}')
    if set(receipt['passiveAssets']) != PASSIVE:
        raise ValueError('Passive launch asset pins differ')
    for name, versions in receipt['passiveAssets'].items():
        if not versions or len({row['sha256'] for row in versions}) != len(versions):
            raise ValueError(f'Invalid pinned variants for {name}')
        for version in versions:
            checked(version)
            evidence = version['evidence']
            if json.loads(checked(evidence))[evidence['authoredShaField']] != version['sha256']:
                raise ValueError(f'Selected passive file differs from its evidence: {name}')
    if not all(receipt[key] is False for key in ('nativeRuntimeVerified', 'userVisualAccepted', 'fullNativeUiAccepted')):
        raise ValueError('Static evidence cannot grant runtime or visual acceptance')
    return images


def verify_vnet_tab(codec, path):
    manifest = json.loads(checked(VNET_ART))
    item, = manifest['images']
    if (manifest['schemaVersion'], canonical(item['nativePath']), item['storage'],
            item['sizePx'], item['frameCount'], item['pixelMode']) != (1, VNET_TAB, 'loose', [95, 23], 2, 8):
        raise ValueError('Invalid authored VNET tab registry disclosure')
    expected = checked(item)
    if path.read_bytes() != expected:
        raise ValueError('The added VNET tab differs from the authored resource')
    native, _ = codec['inspect_native'](expected, metadata_only=True)
    frames = native['frames']
    if (native['version'], native['declaredCanvas'], native['frameCount']) != (65537, [95, 23], 2) or any(
            (frame['width'], frame['height'], frame['frameOffset'], frame['pixelMode'], frame['unknownImageHeaderWord'])
            != (95, 23, [0, 0], 8, 380) for frame in frames):
        raise ValueError('The added VNET tab does not match the fixed native radio-button framing')


def verify_basketball_icon(root, indexed):
    path = inside(root, BASKETBALL_ICON)
    if canonical(BASKETBALL_ICON) in indexed:
        raise ValueError('An indexed path shadows the standalone basketball icon')
    if not path.exists():
        return 0
    manifest = json.loads(checked(BASKETBALL_ART))
    registry = (manifest['itemId'], manifest['resourceId'], canonical(manifest['nativePath']), manifest['storage'])
    if registry != (3767, 12, canonical(BASKETBALL_ICON), 'loose'):
        raise ValueError('The basketball icon registry entry differs')
    if path.read_bytes() != checked(manifest['asset']):
        raise ValueError('The installed basketball icon differs from the authored resource')
    return 1


def verify_client(root, images, receipt):
    root = root.resolve(strict=True)
    codec = runpy.run_path(str(ROOT / 'scripts/native-ui-format.py'))
    reader = codec['reader']
    idx, pkg = (inside(root, f'data/object.{suffix}') for suffix in ('idx', 'pkg'))
    idx_bytes, pkg_stat = idx.read_bytes(), file_identity(pkg)
    authored_additions = 0
    transient_present = 0
    with pkg.open('rb') as handle, mmap(handle.fileno(), 0, access=ACCESS_READ) as package:
        entries = reader.parse_index(idx_bytes, len(package))['entries']
        indexed = {canonical(entry['path']): entry for entry in entries}
        if len(entries) != len(indexed):
            raise ValueError('Active object index contains ambiguous canonical paths')
        for name, (relative, storage, _, original, expected) in images.items():
            path = inside(root, relative)
            if (name in indexed) != (storage == 'packed') or (path.exists() if storage == 'packed' else not path.is_file()):
                raise ValueError(f'Active UI storage changed or a loose file shadows the pack: {relative}')
            data = reader.unpack_resource(package, indexed[name])[0] if storage == 'packed' else path.read_bytes()
            actual = digest(data)
            if actual != expected and name == 'object/ui/room/char/icon_85.img':
                read_refinement = runpy.run_path(str(ROOT / 'scripts/verify-native-client-art.py'))['active_portrait_refinement']
                refinement = read_refinement(package, indexed)
                if refinement and (refinement['activeBeforeSha256'], refinement['sourceSha256']) == (expected, original):
                    expected = refinement['sha256']
            if actual != expected:
                raise ValueError(f'Active UI graphic differs from its authored hash: {relative}')
        for name, row in receipt['absentQualifiedPaths'].items():
            path = inside(root, row['registeredPath'])
            if name == VNET_TAB and name not in indexed and path.is_file():
                verify_vnet_tab(codec, path)
                authored_additions += 1
            elif name == TRANSIENT_VERIFY_IMAGE and (name in indexed or path.exists() or path.is_symlink()):
                ephemeral_bmp = runpy.run_path(str(CONDITIONAL_UI_AUDIT))['ephemeral_bmp']
                if ephemeral_bmp(root, indexed.keys()) != 'present-transient-bmp-header-verified':
                    raise ValueError('The generated login image could not be classified during the audit')
                transient_present += 1
            elif name in indexed or path.exists():
                raise ValueError(f'A formerly absent native UI path has appeared: {row["registeredPath"]}')
        standalone_additions = verify_basketball_icon(root, indexed)
        for name, versions in receipt['passiveAssets'].items():
            if canonical(name) in indexed:
                raise ValueError(f'An indexed path shadows a passive launch asset: {name}')
            actual = digest(inside(root, name).read_bytes())
            match = next((row['variant'] for row in versions if row['sha256'] == actual), None)
            if match is None:
                raise ValueError(f'Active passive launch asset differs from authored bytes: {name}')
            print(f'{name}: {match}')
    if idx.read_bytes() != idx_bytes or file_identity(pkg) != pkg_stat:
        raise ValueError('The client package or index changed during the audit')
    absent_count = len(receipt['absentQualifiedPaths'])-authored_additions-transient_present
    print(f'Actual client: {len(images)} source-covered authored UI graphics, '
          f'{authored_additions + standalone_additions} added UI graphics, '
          f'{len(receipt["passiveAssets"])} passive assets, {transient_present} live-generated files, '
          f'{absent_count} absent qualified paths.')


def file_identity(path):
    stat = path.stat()
    return stat.st_dev, stat.st_ino, stat.st_size, stat.st_mtime_ns


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Verify committed receipt and frozen graphics table')
    parser.add_argument('--verify-source', action='store_true', help='Recompute the projection from the two pinned full inputs')
    parser.add_argument('--source-census', type=Path, help='Optional path to the exact pinned native UI inventory')
    parser.add_argument('--authored-bundle', type=Path, help='Optional path to the exact pinned authored bundle')
    parser.add_argument('--verify-client', type=Path, help='Read actual package, loose graphics and passive assets')
    args = parser.parse_args()
    if not (args.check or args.verify_source or args.verify_client):
        parser.error('provide --check, --verify-source or --verify-client')
    if (args.source_census or args.authored_bundle) and not args.verify_source:
        parser.error('alternate full source paths require --verify-source')
    receipt = json.loads(RECEIPT.read_bytes())
    images = check_receipt(receipt)
    print(f'Portable UI census checked: {len(images)} graphics and {len(receipt["absentQualifiedPaths"])} absent paths.')
    if args.verify_source:
        verify_source(receipt, images, args.source_census, args.authored_bundle)
    if args.verify_client:
        verify_client(args.verify_client, images, receipt)


if __name__ == '__main__':
    main()
