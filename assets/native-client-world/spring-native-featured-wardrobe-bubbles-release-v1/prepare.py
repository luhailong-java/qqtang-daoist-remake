"""Install the reviewed featured clothing, bubble and expedition-award art together."""

import argparse
from hashlib import file_digest
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image


HERE = Path(__file__).resolve().parent
ENGINE = runpy.run_path(str(HERE.parent / 'spring-native-letter-skull-footprints-v1/prepare.py'))
ROOT, IO, C, R, STARTER = (ENGINE[key] for key in ('ROOT', 'IO', 'CODEC', 'READER', 'STARTER'))
SELECTED = (
    'spring-native-featured-garments-first-v1/manifest.json',
    'spring-native-featured-garments-festival-v1/overlay/manifest.json',
    'spring-native-featured-bubbles-first-v1/overlay/manifest.json',
    'spring-native-featured-bubbles-second-v1/manifest.json',
    'spring-native-adventure-award-sack-v1/stock-overlay/manifest.json',
)
OVERLAY = HERE / 'featured-wardrobe-bubbles-loose-transaction-v1'


def checked(record):
    path = (ROOT / record['file']).resolve(strict=True)
    if not path.is_relative_to(ROOT) or IO['record'](path)['sha256'] != record['sha256']:
        raise ValueError(f'Reviewed original art changed at {record["file"]}')
    return path


def build(check, *, selected=SELECTED, overlay=OVERLAY, expected=(28, 400), client=None,
          registry_name='reviewed-candidates.json'):
    reviewed, items, originals, sources = [], [], {}, []
    with ZipFile(STARTER['ARCHIVE']) as archive:
        prefix = STARTER['PREFIX']
        index = archive.read(prefix + 'data/object.idx')
        package_size = archive.getinfo(prefix + 'data/object.pkg').file_size
        names = {entry['path'].replace('\\', '/').casefold()
                 for entry in R.parse_index(index, package_size)['entries']}
        if client:
            active_index = (client / 'data/object.idx').read_bytes()
            active_size = (client / 'data/object.pkg').stat().st_size
            names.update(entry['path'].replace('\\', '/').casefold()
                         for entry in R.parse_index(active_index, active_size)['entries'])
        destinations = set()
        for name in selected:
            source_manifest = HERE.parent / name
            candidate = IO['read'](source_manifest)
            original_contract = IO['read'](checked(candidate['sourceContract']))
            reviewed.append({'manifest': IO['record'](source_manifest),
                             'sourceContract': candidate['sourceContract']})
            entries = {record['nativePath']: record for record in original_contract['items']}
            archive_hash = original_contract.get('sourceArchiveSha256')
            if archive_hash is None:
                with STARTER['ARCHIVE'].open('rb') as stream:
                    archive_hash = file_digest(stream, 'sha256').hexdigest()
            if archive_hash != R.ARCHIVE_SHA256:
                raise ValueError(f'The reviewed archive differs at {name}')
            for item in candidate['items']:
                path = item['nativePath']
                source = entries[path]
                if (not item['sourceLoose'] or item['sourcePacked'] or path.casefold() in names
                        or path.casefold() in destinations or item['sourceSha256'] != source['sourceSha256']):
                    raise ValueError(f'Conflicting featured loose resource at {path}')
                destinations.add(path.casefold())
                original = archive.read(prefix + path)
                if IO['digest'](original) != item['sourceSha256']:
                    raise ValueError(f'The loose source differs at {path}')
                replacement = checked(item).read_bytes()
                meta, _ = C['inspect_native'](replacement, metadata_only=True)
                frames, evidence = [], {row['index']: row for row in item['frames']}
                for frame in meta['frames']:
                    if frame['empty']:
                        continue
                    index = frame['index']
                    image = C['decode_native_frame'](replacement, frame)
                    proof = evidence[index]
                    if 'file' in proof:
                        with Image.open(checked(proof)) as preview:
                            if (preview.mode, preview.size, preview.tobytes()) != (image.mode, image.size, image.tobytes()):
                                raise ValueError(f'Reviewed PNG differs from native pixels at {path}/{index}')
                    else:
                        if 'rgbaSha256' in proof and IO['digest'](image.tobytes()) != proof['rgbaSha256']:
                            raise ValueError(f'Native frame proof differs at {path}/{index}')
                        output = overlay.parent / 'frames' / Path(path).stem / f'{index:02}.png'
                        proof = {**proof, **IO['png_write'](output, image, check)}
                    frames.append(proof)
                items.append({**item, 'frames': frames})
                originals[path] = original
                sources.append(source)
    count = sum(len(item['frames']) for item in items)
    if (len(items), count) != expected:
        raise ValueError(f'Expected reviewed routes and occupied positions {expected}, got {len(items)}/{count}')
    contract = IO['json_write'](overlay / 'source-contract.json', {
        'schemaVersion': 1, 'sourceArchiveSha256': R.ARCHIVE_SHA256, 'items': sources}, check)
    registry = IO['json_write'](overlay.parent / registry_name,
                                {'schemaVersion': 1, 'batches': reviewed}, check)
    manifest = overlay / 'manifest.json'
    record = IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': __doc__,
        'sourceContract': contract, 'reviewedCandidates': registry, 'items': items}, check)
    return manifest, record, originals


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    args = parser.parse_args()
    manifest, record, originals = build(args.check)
    if args.fixture:
        ENGINE['fixture'](manifest, record, originals, args.check, output=OVERLAY)
    print('28 reviewed native garment, bubble and award paths with 400 occupied frame positions.')


if __name__ == '__main__':
    main()
