"""Fit two own tutorial-map props to their measured native alpha envelopes."""

import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import runpy
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

from PIL import Image


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CODEC = runpy.run_path(str(ROOT / 'scripts/native-ui-format.py'))
BASE = ROOT / 'assets/maps/spring-strength-seal-native-v1/installation-receipt.json'
MANIFEST = HERE / 'manifest.json'


def digest(data):
    return sha256(data).hexdigest()


def record(path, data=None):
    return {'file': path.relative_to(ROOT).as_posix(),
            'sha256': digest(data if data is not None else path.read_bytes())}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def json_file(path):
    return json.loads(path.read_bytes())


def persist(path, data, check):
    if check:
        require(path.read_bytes() == data, f'Rebuild differs at {path.name}')
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    return record(path, data)


def persist_json(path, value, check):
    return persist(path, (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode(), check)


def alpha(image, threshold):
    mask = image.getchannel('A').point(lambda value: 255 if value >= threshold else 0)
    return {'bounds': list(mask.getbbox()), 'count': mask.histogram()[255]}


def export(check):
    matrix = json_file(HERE / 'map-prerequisites.json')
    baseline = json_file(BASE)
    require((matrix['sourcePackageSha256'], matrix['sourceIndexSha256'])
            == (baseline['installedPackageSha256'], baseline['installedIndexSha256']),
            'Tutorial baseline installation receipt differs')
    rows = {row['id']: row for source in matrix['rows'] for row in source['rows']}
    require(len(rows) == 29 and sum(row['ownStandingArtInstalled'] for row in rows.values()) == 13,
            'Tutorial standing-map snapshot differs')
    items, contract, reports = [], [], []
    for source in json_file(HERE / 'source-framing.json')['items']:
        id = source['elementId']
        row = rows[id]
        require(id in matrix['selectedOriginalRepairs'] and id == row['classImageId'] and row['size'] == [1, 1]
                and row['existingSourcePathVariants'] == [source['nativePath']] and not row['looseDuplicate']
                and row['actualSha256'] == row['sourceSha256'] == source['sourceSha256']
                and source['mapElemOffsetRaw'] == row['mapOffset']
                and row['lifeTime'] == -1 and not any(row[k] for k in ('canDoSpecial', 'canMove', 'canHide')),
                'A selected source has an unresolved frame path, state or installation mismatch')
        directory = HERE / str(id)
        info = source['metadata']
        frame, = info['frames']
        header = bytes.fromhex(source['prepixelHex'])
        require(frame['index'] == 0 and frame['pixelMode'] == 3
                and frame['pixelDataOffset'] == len(header)
                and len(header) + frame['pixelByteLength'] == info['byteLength'],
                'Unexpected native standing-frame container')
        template = header + bytes(frame['pixelByteLength'])
        art_file = ROOT / source['ownArt']['file']
        require(record(art_file) == source['ownArt'], 'The owned painted sprite changed')
        size = frame['width'], frame['height']
        with Image.open(art_file) as original:
            require(original.mode == 'RGBA' and original.size == tuple(side * 4 for side in size),
                    'Expected the owned 4× art')
            source_trim = original.getchannel('A').getbbox()
            artwork = original.crop(source_trim).resize(size, Image.Resampling.LANCZOS)
        replacement, _, [(frame_after, decoded)] = CODEC['replace_frames'](template, {0: artwork})
        require(replacement[:len(header)] == header and len(replacement) == info['byteLength']
                and frame_after['frameOffset'] == frame['frameOffset']
                and decoded.getchannel('A').getextrema() == (0, 255),
                'Replaced frame must keep all native geometry and a transparent silhouette')
        after = {}
        for limit in (8, 32):
            expected = source[f'sourceAlpha{limit}']
            actual = alpha(decoded, limit)
            require(actual['bounds'] == expected['bounds']
                    and abs(actual['count'] - expected['count']) * 20 <= expected['count'],
                    'Post-encode alpha envelope fails the exact boundary / 5% coverage check')
            after[f'alpha{limit}'] = actual
        outfile = directory / Path(source['nativePath']).name
        image_buffer = BytesIO()
        decoded.save(image_buffer, 'PNG', optimize=True)
        frame_record = persist(directory / 'native-00.png', image_buffer.getvalue(), check)
        common = {key: source[key] for key in ('nativePath', 'sourceSha256', 'sourcePacked', 'sourceLoose')}
        items.append({**common, **persist(outfile, replacement, check),
                      'frames': [{'index': 0, **frame_record}]})
        contract.append({**common, **{key: source[key] for key in
                                       ('sourcePackageEntry', 'sourceCompressedSha256', 'metadata')}})
        reports.append({'elementId': id, 'ownArt': source['ownArt'], 'sourceCrop4xLTRB': source_trim,
                        'sourceWindow': list(size), 'frameOffset': frame['frameOffset'],
                        'mapElemOffsetRaw': source['mapElemOffsetRaw'], 'decodedAlpha': after,
                        'mapLayerPositions': row['layerPositions'], 'decodedRgbaSha256': digest(decoded.tobytes())})
    contract_file = persist_json(HERE / 'source-contract.json', {
        'schemaVersion': 1, 'baselineReceipt': record(BASE),
        'sourcePackage': {'sha256': matrix['sourcePackageSha256']},
        'sourceIndex': {'sha256': matrix['sourceIndexSha256']}, 'items': contract,
    }, check)
    persist_json(MANIFEST, {'schemaVersion': 1, 'purpose': 'Two checked native tutorial map standing props',
                            'sourceContract': contract_file, 'items': items}, check)
    persist_json(HERE / 'render-evidence.json', {
        'schemaVersion': 1, 'sourceFraming': record(HERE / 'source-framing.json'),
        'mapPrerequisites': record(HERE / 'map-prerequisites.json'), 'items': reports,
        'nativeRuntimeVerified': False, 'userVisualAccepted': False,
    }, check)
    print('Two exact native prop headers, frame windows and alpha thresholds verified.')


def fixture(client, check):
    targets = ('data/object.pkg', 'data/object.idx', 'Client.exe')
    starting = {name: (client / name).read_bytes() for name in targets}
    tested = json_file(HERE / 'source-contract.json')
    require([digest(starting[name]) for name in targets[:2]]
            == [tested['sourcePackage']['sha256'], tested['sourceIndex']['sha256']],
            'Selected read-only client no longer equals the pinned baseline')
    maps = json_file(HERE / 'map-prerequisites.json')['rows']
    with TemporaryDirectory(prefix='linghu-tutorial-map-overlay-') as temp:
        copy = Path(temp) / 'client'
        (copy / 'data').mkdir(parents=True)
        filenames = [*targets, *(row['map'] for row in maps)]
        for name in filenames:
            (copy / name).parent.mkdir(exist_ok=True)
            shutil.copyfile(client / name, copy / name)

        def apply(*args):
            command = [sys.executable, '-B', str(ROOT / 'scripts/install-native-ui.py'),
                       '--client-root', str(copy), '--manifest', str(MANIFEST), *args]
            result = subprocess.run(command, cwd=ROOT, check=True, capture_output=True)
            return json.loads(result.stdout)

        read = apply()
        installed = apply('--apply')
        repeated = apply('--apply')
        pkg = (copy / targets[0]).read_bytes()
        idx = (copy / targets[1]).read_bytes()
        before = CODEC['reader'].parse_index(starting[targets[1]], len(starting[targets[0]]))['entries']
        after = CODEC['reader'].parse_index(idx, len(pkg))['entries']
        changed = [r['path'].replace(chr(92), '/') for r, q in zip(before, after, strict=True) if r != q]
        wanted = {row['nativePath'].lower() for row in tested['items']}
        require(read['patchedPackedResources'] == installed['patchedPackedResources'] == 2
                and installed['applied'] and repeated['alreadyInstalled']
                and pkg.startswith(starting[targets[0]]) and {p.lower() for p in changed} == wanted,
                'Isolated fixture changed unrelated content')
        applied_hashes = [digest(pkg), digest(idx)]
        restore = apply('--restore')
        require(restore['restoredFiles'] == 2
                and all((copy / name).read_bytes() == (client / name).read_bytes() for name in filenames),
                'Isolated fixture did not restore every tested path')
    persist_json(HERE / 'fixture-receipt.json', {
        'schemaVersion': 1, 'manifest': record(MANIFEST), 'changedPackedPaths': changed,
        'sourcePackageSha256': tested['sourcePackage']['sha256'],
        'sourceIndexSha256': tested['sourceIndex']['sha256'],
        'fixtureInstalledPackageSha256': applied_hashes[0], 'fixtureInstalledIndexSha256': applied_hashes[1],
        'packagePrefixUnchanged': True, 'threeReplayMapFilesUnchanged': True,
        'repeatWasIdempotent': True, 'fixtureExactRollback': True, 'liveClientModified': False,
        'nativeRuntimeVerified': False, 'userVisualAccepted': False,
    }, check)
    print('Exact packed overlay and rollback passed on the isolated client copy.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture-client', type=Path)
    args = parser.parse_args()
    export(args.check)
    if args.fixture_client:
        fixture(args.fixture_client, args.check)
