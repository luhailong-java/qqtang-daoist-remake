"""Verify and stage the two loose Stone_Life images from exact packed source aliases."""

import argparse
import ast
import hashlib
import json
from pathlib import Path
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from PIL import Image


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ARCHIVE = ROOT / '.artifacts/reference-inputs/QQTang-Local-v1.3.4.zip'
ARCHIVE_SHA = 'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7'
PREFIX = 'QQTang-Local/runtime/client-patched/'
EXE = 'Client.exe'
EXE_SHA = '670af4f24b3db6bac030a61d628cedc8e4522468f4ef4cb88a2239ad6b946f74'
PACKAGE = 'data/object.pkg'
INDEX = 'data/object.idx'
MAP_ELEMENTS = 'object/mapElem/mapElem.py'
DONORS = ROOT / 'assets/native-client-maps/town-common-v1/manifest.json'
MANIFEST = HERE / 'manifest.json'
LITERAL = 'effect/Stone_Life%d.img'
STATES = ((1, 17023), (2, 17022))
CODEC = runpy.run_path(str(ROOT / 'scripts/native-ui-format.py'))
READER = CODEC['reader']


def sha(data):
    return hashlib.sha256(data).hexdigest()


def record(path):
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': sha(path.read_bytes())}


def checked_file(entry):
    path = ROOT / entry['file']
    if sha(path.read_bytes()) != entry['sha256']:
        raise ValueError(f'Authored dependency differs: {path}')
    return path


def save_json(name, value, check):
    path = HERE / name
    encoded = (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode()
    if check:
        if path.read_bytes() != encoded:
            raise ValueError(f'Rebuild differs: {path}')
    else:
        path.write_bytes(encoded)
    return record(path)


def prepare(archive, stock, check):
    base_index = READER.parse_index(stock[INDEX], len(stock[PACKAGE]))['entries']
    packed = {entry['path'].replace('\\', '/').casefold(): entry for entry in base_index}
    donors = {entry['elementId']: entry for entry in json.loads(DONORS.read_bytes())['items']}
    definitions = archive.read(PREFIX + MAP_ELEMENTS)
    classes = {node.name: node for node in ast.parse(definitions).body if isinstance(node, ast.ClassDef)}
    marker = LITERAL.encode('ascii') + b'\0'
    offset = stock[EXE].find(marker)
    if sha(stock[EXE]) != EXE_SHA or offset < 0 or stock[EXE].count(marker) != 1:
        raise ValueError('The fixed executable does not contain the expected exact image formatter')
    items, contracts = [], []
    for life, element in STATES:
        name = LITERAL % life
        node = classes[f'QQTMapElem{element}']
        properties = {field.targets[0].id: ast.literal_eval(field.value) for field in node.body
                      if isinstance(field, ast.Assign)}
        if (properties['LifeTime'], properties['imageID']) != (life, element):
            raise ValueError(f'Original map-element life and graphic association changed: {name}')
        original = archive.read(PREFIX + name)
        donor = donors[element]
        donor_entry = packed[donor['nativePath'].casefold()]
        donor_source, _ = READER.unpack_resource(stock[PACKAGE], donor_entry)
        if name.casefold() in packed or original != donor_source or sha(original) != donor['sourceSha256']:
            raise ValueError(f'Exact loose-to-packed source alias changed: {name}')

        metadata, _ = CODEC['inspect_native'](original, metadata_only=True)
        frame, = metadata['frames']
        expected_height = {1: 52, 2: 55}[life]
        if (metadata['declaredCanvas'], metadata['directions'], frame['width'], frame['height'],
                frame['pixelMode'], frame['frameOffset'], frame['empty'], metadata['trailingByteLength']) != (
                [40, 68], 1, 40, expected_height, 3, [0, 68 - expected_height], False, 0):
            raise ValueError(f'Native frame registration changed: {name}')
        replacement_file = checked_file(donor)
        replacement = replacement_file.read_bytes()
        start = frame['pixelDataOffset']
        end = start + frame['pixelByteLength']
        if (len(replacement) != len(original) or replacement[:start] != original[:start]
                or replacement[end:] != original[end:] or replacement[start:end] == original[start:end]):
            raise ValueError(f'Expected a changed pixel payload and exact native framing: {name}')
        donor_frame, = donor['frames']
        decoded = CODEC['decode_native_frame'](replacement, frame)
        with Image.open(checked_file(donor_frame)) as png:
            if (png.mode, png.size, png.tobytes()) != (decoded.mode, decoded.size, decoded.tobytes()):
                raise ValueError(f'Authored native preview differs: {name}')
        art = donor['candidateLineage']['runtimeArt']
        shared = {'nativePath': name, 'sourceSha256': sha(original), 'sourcePacked': False, 'sourceLoose': True}
        items.append({**shared, **record(replacement_file),
                      'frames': [{'index': 0, **record(checked_file(donor_frame))}]})
        contracts.append({**shared, 'metadata': metadata, 'archiveMember': PREFIX + name,
                          'exactPackedSourceAlias': donor['nativePath'],
                          'packedAliasSourceSha256': sha(donor_source), 'authoredElementId': element,
                          'sourceMapElement': {'class': node.name, 'LifeTime': life, 'imageID': element},
                          'authoredArt': record(checked_file(art)),
                          'generationRecord': record(ROOT / art['generationRecord'])})
        stock[name] = original

    contract = save_json('source-contract.json', {
        'schemaVersion': 1, 'sourceArchiveSha256': ARCHIVE_SHA,
        'sourcePackage': {'sha256': sha(stock[PACKAGE])}, 'sourceIndex': {'sha256': sha(stock[INDEX])},
        'nativeConsumer': {'path': EXE, 'sha256': EXE_SHA, 'asciiFormatter': LITERAL,
                           'literalFileOffset': offset},
        'sourceMapElements': {'archiveMember': PREFIX + MAP_ELEMENTS, 'sha256': sha(definitions)},
        'authoredDonorManifest': record(DONORS), 'items': contracts,
    }, check)
    save_json(MANIFEST.name, {'schemaVersion': 1, 'purpose': 'Original native stone life state images',
                             'sourceContract': contract, 'items': items}, check)


def run_fixture(stock, check):
    installer = ROOT / 'scripts/install-native-ui.py'
    verify = runpy.run_path(str(ROOT / 'scripts/verify-native-client-art.py'))['verify']
    with TemporaryDirectory(prefix='linghu-stone-life-') as scratch:
        client = Path(scratch).resolve()
        for name, content in stock.items():
            path = client / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)

        def install(*flags):
            result = subprocess.run([sys.executable, '-B', str(installer), '--client-root', str(client),
                                     '--manifest', str(MANIFEST), *flags], capture_output=True, encoding='utf-8')
            if result.returncode:
                raise ValueError(result.stderr or result.stdout)
            return json.loads(result.stdout)

        dry = install()
        applied = install('--apply')
        proof = verify(client, [MANIFEST])
        repeated = install('--apply')
        restored = install('--restore')
        if ({'nativeResources': 2, 'alreadyInstalled': True} != repeated or not applied['applied']
                or not all(step['patchedLooseResources'] == 2 and step['patchedPackedResources'] == 0
                           for step in (dry, applied))
                or proof['nativeResources'] != 2 or proof['nonemptyPositions'] != 2
                or proof['installedPackageSha256'] != sha(stock[PACKAGE])
                or proof['installedIndexSha256'] != sha(stock[INDEX]) or not proof['clientExeUnchanged']
                or restored['restoredFiles'] != 2
                or any((client / name).read_bytes() != content for name, content in stock.items())):
            raise ValueError('Isolated loose installation, readback, repeat or restore did not match the exact scope')
    save_json('fixture-receipt.json', {
        'schemaVersion': 1, 'manifest': record(MANIFEST), 'appliedLoose': 2, 'appliedPacked': 0,
        'decodedNonemptyFrames': proof['nonemptyPositions'], 'resources': proof['resources'],
        'packageSha256': proof['installedPackageSha256'], 'indexSha256': proof['installedIndexSha256'],
        'clientExeSha256': proof['clientExeSha256'], 'repeatWasIdempotent': True,
        'fixtureExactRollback': True, 'nativeRuntimeVerified': False, 'userVisualAccepted': False,
    }, check)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    args = parser.parse_args()
    with ARCHIVE.open('rb') as file:
        if hashlib.file_digest(file, 'sha256').hexdigest() != ARCHIVE_SHA:
            raise ValueError('Fixed QQTang-Local archive changed')
    with ZipFile(ARCHIVE) as archive:
        stock = {name: archive.read(PREFIX + name) for name in (EXE, PACKAGE, INDEX)}
        prepare(archive, stock, args.check)
    print('Verified both original Stone_Life aliases, authored pixels, and exact native framing.')
    if args.fixture:
        run_fixture(stock, args.check)
        print('Two loose assets decoded after isolated installation. Repeat and byte-exact restore passed.')
