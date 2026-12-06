"""Register exact native aliases whose same-ID paintings already share a completed counterpart."""

import argparse
from pathlib import Path
import re
import runpy
from zipfile import ZipFile


HERE = Path(__file__).resolve().parent
COMMON = runpy.run_path(str(HERE.parent / 'spring-native-production-motion-v1/prepare.py'))
ROOT, SOURCE, READER = (COMMON[key] for key in ('ROOT', 'SOURCE', 'READER'))
GEOMETRY = HERE / 'source-geometry.json'
BASE = ROOT / 'docs/native-spring-production-art-installation-20261206.json'
PAIRS = {5021: 15021, 15002: 5002, 17080: 17074, 17081: 17074}
key = lambda p: p.replace('\\', '/').lower()


def capture():
    rows = {row['elementId']: row for row in COMMON['load'](COMMON['INDEX'])['elements']}
    manifests = {}
    for recorded in COMMON['load'](BASE)['batches']:
        path = COMMON['checked'](recorded['manifest'])
        for row in COMMON['load'](path)['items']:
            manifests[key(row['nativePath'])] = (recorded['manifest'], row)
    package = (SOURCE / 'object.pkg').read_bytes()
    index = (SOURCE / 'object.idx').read_bytes()
    entries = {key(r['path']): r for r in READER.parse_index(index, len(package))['entries']}
    with ZipFile(SOURCE / 'QQTang-Local-v1.3.4.zip') as archive:
        registry = archive.read(COMMON['ARCHIVE_MEMBER'])
    parts = re.split(rb'(?m)^class\s+(QQTMapElem\d+)\b[^\r\n]*', registry)
    classes = dict(zip(parts[1::2], parts[2::2], strict=True))
    result = []
    for ident, donor in PAIRS.items():
        original = rows[ident]
        reuse = rows[donor]
        name = key(original['candidatePath'])
        donor_path = key(reuse['candidatePath'])
        donor_manifest, output = manifests[donor_path]
        source, _ = READER.unpack_resource(package, entries[name])
        donor_source, _ = READER.unpack_resource(package, entries[donor_path])
        raw_sha = COMMON['hash_bytes'](source)
        role = classes[f'QQTMapElem{ident}'.encode()]
        article = original['runtimeOriginalArt']
        if (name in manifests or not original['usedByMapCount'] or source != donor_source
                or raw_sha != original['dimgSha256'] or raw_sha != output['sourceSha256']
                or article['sha256'] != reuse['runtimeOriginalArt']['sha256']
                or re.findall(rb'(?m)^\s*imageID\s*=\s*(\d+)', role) != [str(ident).encode()]):
            raise ValueError(f'Candidate is no longer an exact source and owned artwork alias: {ident}')
        result.append({'elementId': ident, 'sourceElementId': donor, 'nativePath': entries[name]['path'].replace('\\', '/'),
                       'sourceSha256': raw_sha, 'ownedArtwork': {'file': article['file'], 'sha256': article['sha256']},
                       'verifiedDonorManifest': donor_manifest, 'verifiedDonorPath': output['nativePath'],
                       'usedByMaps': original['usedByMaps'], 'otherNativeStates': sorted(p for p in entries
                           if p != name and p.startswith(name.removesuffix('_stand.img') + '_'))})
    return {'schemaVersion': 1, 'sourceIndexSha256': COMMON['hash_bytes'](index), 'items': result}


def export(data, check):
    items = []
    for entry in data['items']:
        donor_manifest = COMMON['load'](COMMON['checked'](entry['verifiedDonorManifest']))
        match, = [row for row in donor_manifest['items'] if row['nativePath'] == entry['verifiedDonorPath']]
        if entry['sourceSha256'] != match['sourceSha256']:
            raise ValueError('The already verified original replacement no longer has the exact source identity')
        COMMON['checked'](entry['ownedArtwork'])
        COMMON['checked']({'file': match['file'], 'sha256': match['sha256']})
        frames = [{field: frame[field] for field in ('index','file','sha256')} for frame in match['frames']]
        for frame in frames:
            COMMON['checked'](frame)
        items.append({'elementId': entry['elementId'], 'nativePath': entry['nativePath'], 'sourceSha256': entry['sourceSha256'],
                      'file': match['file'], 'sha256': match['sha256'], 'frames': frames})
    COMMON['persist_json'](HERE / 'manifest.json', {'schemaVersion': 1, 'sourceGeometry': COMMON['evidence'](GEOMETRY),
                           'items': items}, check)
    print(f'Verified {len(items)} byte-identical source map aliases and their shared original artwork.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture', action='store_true')
    parser.add_argument('--verify-source', action='store_true')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    if args.capture:
        COMMON['persist_json'](GEOMETRY, capture(), args.check)
    data = COMMON['load'](GEOMETRY)
    if args.verify_source and capture() != data:
        raise ValueError('One of the pinned map alias contracts changed')
    export(data, args.check)
