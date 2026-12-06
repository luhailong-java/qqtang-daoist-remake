"""Register the original 16110 jade tree and verify its native package patch."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
import runpy
import shutil
import subprocess
import sys
import tempfile
from zipfile import ZipFile

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FLOOR = runpy.run_path(str(HERE.parent / 'spring-native-shared-floor-completion-v1/prepare.py'))
MOTION = runpy.run_path(str(HERE.parent / 'spring-native-production-motion-v1/prepare.py'))
CODEC = FLOOR['CODEC']
READER = CODEC['reader']
INSTALLER = ROOT / 'scripts/install-native-ui.py'
MAPS = FLOOR['MAPS']
PRODUCTION = FLOOR['PRODUCTION']
ORIGINAL = FLOOR['REFERENCE']
ARCHIVE = ORIGINAL / 'QQTang-Local-v1.3.4.zip'
REGISTRY = 'QQTang-Local/runtime/client-patched/object/mapElem/mapElem.py'
SCRATCH = ROOT / '.artifacts/online-art-20261206'
ELEMENT = 16110
PATH = 'object/mapElem/exploration/elem110_stand.img'
SOURCE_MAP_COUNT = 10
SOURCE_POSITIONS = 3211
SOURCE_SPEC = ([52, 62], [1, 3], [5, 22], [1, 1], [0], -1, 0)

read = FLOOR['read']
record = FLOOR['record']
write = FLOOR['write']
write_json = FLOOR['write_json']
write_png = FLOOR['write_png']


def digest(data):
    return sha256(data).hexdigest()


def package(root):
    package = (root / 'object.pkg').read_bytes()
    index = (root / 'object.idx').read_bytes()
    rows = READER.parse_index(index, len(package))['entries']
    return package, index, rows


def source_snapshot():
    data, index, entries = package(ORIGINAL)
    row = next(row for row in read(PRODUCTION)['elements'] if row['elementId'] == ELEMENT)
    entry = entries[row['packageEntry']['ordinal']]
    name = entry['path'].replace('\\', '/')
    prefix = entry['path'].lower().removesuffix('_stand.img') + '_'
    variants = [row['path'] for row in entries if row['path'].lower().startswith(prefix)]
    aliases = [row['path'] for row in entries if row['packageOffset'] == entry['packageOffset']]
    original, compressed_digest = READER.unpack_resource(data, entry)
    meta, _ = CODEC['inspect_native'](original, metadata_only=True)
    frame, = meta['frames']

    actual = ([frame['width'], frame['height']], frame['frameOffset'], row['mapElemOffsetRaw'],
              row['footprintCells'], row['gridAttr'], row['lifeTime'], row['canMove'])
    if (actual != SOURCE_SPEC or name != PATH or variants != [entry['path']] or aliases != variants
            or original[:8] != b'QQF\x1aDIMG' or not meta['strictDeclaredStructureAccepted']
            or frame['pixelDataOffset'] != 68 or frame['pixelMode'] != 3
            or meta['version'] != 65536 or meta['trailingByteLength']
            or digest(original) != row['dimgSha256'] or compressed_digest != row['compressedStreamSha256']):
        raise ValueError('Original tree geometry, package stream or source format differs')

    with ZipFile(ARCHIVE) as archive:
        registry = archive.read(REGISTRY)
        if archive.getinfo('QQTang-Local/runtime/client-patched/data/object.idx').file_size != len(index):
            raise ValueError('Fixed archive index differs')
        if archive.read('QQTang-Local/runtime/client-patched/data/object.idx') != index:
            raise ValueError('Extracted index differs from the fixed archive')
    definitions = re.split(rb'(?m)^class\s+(QQTMapElem\d+)\b[^\r\n]*', registry)
    classes = dict(zip(definitions[1::2], definitions[2::2], strict=True))
    identity = classes[f'QQTMapElem{ELEMENT}'.encode()]
    if re.findall(rb'(?m)^\s*imageID\s*=\s*(\d+)', identity) != [str(ELEMENT).encode()]:
        raise ValueError('Pinned source registry does not bind the tree to its image ID')

    map_uses = []
    for path in sorted(MAPS.glob('*.json')):
        for layer in read(path)['layers']:
            count = Counter(layer['values'])
            if count[-ELEMENT] or (count[ELEMENT] and layer['index'] != 1):
                raise ValueError(f'Unexpected tree placement in {path.name}')
            if count[ELEMENT]:
                map_uses.append({'map': path.stem + '.map', 'layer': layer['index'],
                                 'placements': count[ELEMENT], 'evidence': record(path)})
    if (len(map_uses) != SOURCE_MAP_COUNT or sum(usage['placements'] for usage in map_uses) != SOURCE_POSITIONS
            or {usage['map'] for usage in map_uses} != {usage['file'] for usage in row['usedByMaps']}):
        raise ValueError('Tree placement index differs')

    art_row = row['runtimeOriginalArt']
    art = ROOT / art_row['file']
    owned = record(art)
    provenance = record(ROOT / art_row['provenanceRecord'])
    generated = [record(ROOT / path) for path in art_row['generationRecords']]
    if (owned['sha256'], provenance['sha256']) != (art_row['sha256'], art_row['provenanceSha256']):
        raise ValueError('Original project art or lineage changed')
    return original, entry, meta, art, {
        'registry': {'archiveMember': REGISTRY, 'sha256': digest(registry), 'verifiedImageId': ELEMENT},
        'sourcePackageSha256': digest(data), 'sourceIndexSha256': digest(index),
        'sourceSha256': digest(original), 'sourceCompressedSha256': compressed_digest,
        'nativePath': PATH, 'elementId': ELEMENT, 'nativeFrameSize': SOURCE_SPEC[0],
        'nativeImageOffset': SOURCE_SPEC[1], 'mapElementOffset': SOURCE_SPEC[2], 'logicalCells': SOURCE_SPEC[3],
        'mapUses': map_uses, 'originalArtwork': owned, 'originalProvenance': provenance,
        'generationRecords': generated,
    }


def build(check):
    original, entry, meta, art, geometry = source_snapshot()
    frame, = meta['frames']
    source = CODEC['decode_native_frame'](original, frame)
    source_alpha = MOTION['coverage'](source.getchannel('A'))
    shape = {'index': 0, 'nativeSize': SOURCE_SPEC[0], 'sourceAlpha': source_alpha}
    with Image.open(art) as own:
        candidate, registration = MOTION['registration'](own, shape)
    native, _, [(new_frame, decoded)] = CODEC['replace_frames'](original, {0: candidate})
    offset = frame['pixelDataOffset']
    installed_alpha = MOTION['coverage'](decoded.getchannel('A'))
    if native[:offset] != original[:offset] or len(original) != len(native) or new_frame['frameOffset'] != frame['frameOffset']:
        raise ValueError('Stored frame does not preserve native geometry')
    for before, after in zip(source_alpha, installed_alpha, strict=True):
        if (before['box'] != after['box'] or abs(after['pixels'] / before['pixels'] - 1) > 0.12):
            raise ValueError('Native encoding moved the opaque bounding box or visible coverage')
    proof = write_json(HERE / 'source-geometry.json', geometry, check)
    patch = write(HERE / 'elem110_stand.img', native, check)
    preview = write_png(HERE / 'native-00.png', decoded, check)
    board = Image.new('RGBA', (280, 160), '#f1e1c5')
    board.paste(Image.new('RGB', (140, 160), '#24473b'), (140, 0))
    board.alpha_composite(decoded.resize((104, 124), Image.Resampling.NEAREST), (18, 27))
    board.alpha_composite(decoded.resize((104, 124), Image.Resampling.NEAREST), (158, 27))
    labels = ImageDraw.Draw(board)
    labels.text((18, 10), '16110 / 2x', fill='#28433e')
    labels.text((158, 10), '16110 / 2x', fill='#f1e1c5')
    review = write_png(HERE / 'native-contact.png', board.convert('RGB'), check)
    receipt = {'schemaVersion':1, 'sourceGeometry': proof,'preview':review,'elementId':ELEMENT,
               'sourceMaps': SOURCE_MAP_COUNT, 'sourcePlacements': SOURCE_POSITIONS,
               'registration':registration,'sourceAlpha':source_alpha,'nativeAlpha':installed_alpha,
               'nativeRuntimeVerified':False,'userVisualAccepted':False}
    item = {'nativePath': PATH, 'sourceSha256': geometry['sourceSha256'], 'sourcePacked': True, 'sourceLoose': False}
    artist_manifest = {**receipt, 'items': [{**item, **patch, 'frames': [{'index': 0, **preview}]}]}
    write_json(HERE / 'manifest.json', artist_manifest, check)
    source_row = {**item, 'sourcePackageEntry':entry, 'sourceCompressedSha256': geometry['sourceCompressedSha256'],
                  'metadata':meta}
    return artist_manifest, source_row


def overlay(artist_manifest, source, base, directory, check):
    data, index, entries = package(base)
    key = source['nativePath'].replace('/', '\\').lower()
    entry = next(row for row in entries if row['path'].lower() == key)
    raw, compressed_digest = READER.unpack_resource(data, entry)
    if (digest(raw) != source['sourceSha256'] or compressed_digest != source['sourceCompressedSha256']
            or entry != source['sourcePackageEntry']):
        raise ValueError('The selected source base has different bytes at the tree slot')
    contract = {'schemaVersion': 1, 'sourceArchiveSha256': 'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7',
                'sourcePackage': {'sha256': digest(data)}, 'sourceIndex': {'sha256': digest(index)},
                'items': [source]}
    proof = write_json(directory / 'source-contract.json', contract, check)
    installer_manifest = {'schemaVersion': 1, 'purpose': 'original jade tree in native exploration maps',
                          'sourceContract': proof, 'items': artist_manifest['items']}
    manifest = directory / 'manifest.json'
    write_json(manifest, installer_manifest, check)
    return manifest, contract


def fixture(base, manifest, contract, check):
    SCRATCH.mkdir(parents=True, exist_ok=True)
    items = {row['nativePath'].lower(): row for row in read(manifest)['items']}
    with tempfile.TemporaryDirectory(prefix=f'{manifest.parent.name}-', dir=SCRATCH) as tmp:
        client = Path(tmp)
        (client / 'data').mkdir()
        for name in ('object.pkg', 'object.idx'):
            shutil.copyfile(base / name, client / 'data' / name)
        (client / 'Client.exe').write_bytes(b'Fixture placeholder only. Never executed.')
        sentinel = client / 'Client.exe'

        def install(*flags):
            result = subprocess.run([sys.executable, '-B', str(INSTALLER), '--client-root', str(client),
                                     '--manifest', str(manifest), *flags], cwd=ROOT, text=True,
                                    encoding='utf-8', check=True, capture_output=True)
            return json.loads(result.stdout.splitlines()[-1])

        original_program = digest(sentinel.read_bytes())
        before = install()
        after = install('--apply')
        observed = {f'data/{name}': {'beforeSha256': contract[slot]['sha256'],
                                     'afterSha256': digest((client / 'data' / name).read_bytes())}
                    for name, slot in (('object.pkg', 'sourcePackage'), ('object.idx', 'sourceIndex'))}
        installed_package, _, installed_index = package(client / 'data')
        for row in installed_index:
            item = items.get(row['path'].replace('\\', '/').lower())
            if item and digest(READER.unpack_resource(installed_package, row)[0]) != item['sha256']:
                raise ValueError('The installed payload differs from the authored resource')
        repeat = install('--apply')
        restored = install('--restore')
        if (before['patchedPackedResources'] != len(items) or after['applied'] is not True
                or any(row['beforeSha256'] == row['afterSha256'] for row in observed.values())
                or after['patchedLooseResources'] != 0
                or not after['originalPackagePrefixPreserved'] or repeat.get('alreadyInstalled') is not True
                or restored['restoredFiles'] != 2 or digest(sentinel.read_bytes()) != original_program
                or digest((client / 'data/object.pkg').read_bytes()) != contract['sourcePackage']['sha256']
                or digest((client / 'data/object.idx').read_bytes()) != contract['sourceIndex']['sha256']):
            raise ValueError('The packed tree fixture did not round-trip')
    report = {'schemaVersion': 1, 'manifest': record(manifest), 'installer': record(INSTALLER),
              'files': observed, 'changedPackedResources':len(items),
              'unchangedPackedResources':after['unchangedPackedResources'],
              'packagePrefixPreserved':True, 'clientProgramFixtureUnchanged':True,
              'preflightApplyIdempotencyAndRestorationVerified':True,
              'nativeRuntimeVerified':False,'userVisualAccepted':False}
    write_json(manifest.parent / 'fixture-receipt.json', report, check)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--base-data', type=Path, default=ORIGINAL)
    parser.add_argument('--overlay', choices=('jade-tree-fixture-overlay-v1','jade-tree-live-overlay-v1'),
                        default='jade-tree-fixture-overlay-v1')
    args = parser.parse_args()
    artist_manifest, source = build(args.check)
    manifest, contract = overlay(artist_manifest, source, args.base_data, HERE / args.overlay, args.check)
    if args.fixture:
        fixture(args.base_data, manifest, contract, args.check)
    print('16110: one DIMG, 52x62 at [1,3], 10 maps and 3,211 placements. Exact original frame header and native alpha bounds.')


if __name__ == '__main__':
    main()
