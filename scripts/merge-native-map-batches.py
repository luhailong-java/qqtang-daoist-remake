"""Combine verified native map batches without copying or re-encoding their images."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / 'assets/native-client-maps/selected-v1'
PVE_MANIFEST = 'assets/native-client-maps/pve-v1/manifest.json'
BRICK_REPAIR_MANIFEST = 'assets/native-client-maps/pve-brick-repair-v1/manifest.json'
BRICK_REPAIR_PATHS = {f'object/mapelem/pve/elem{number}_stand.img': 18000 + number
                      for number in range(217, 229)}
INPUTS = ('assets/native-client-maps/town-common-v1/manifest.json',
          PVE_MANIFEST,
          'assets/native-client-maps/families-v1/manifest.json',
          BRICK_REPAIR_MANIFEST)


def record(path):
    return {'file': path.relative_to(ROOT).as_posix(),
            'sha256': hashlib.sha256(path.read_bytes()).hexdigest()}


def checked(entry):
    path = (ROOT / entry['file']).resolve(strict=True)
    if not path.is_relative_to(ROOT) or record(path) != entry:
        raise ValueError(f'Map input changed or escapes project: {entry["file"]}')
    return path


def save(path, value, check):
    if not path.resolve().is_relative_to(HERE.resolve()):
        raise ValueError('Merged output escapes its batch')
    for parent in (path, *path.parents):
        if parent == ROOT.parent:
            break
        if parent.exists() and (parent.is_symlink() or getattr(parent.stat(), 'st_file_attributes', 0) & 0x400):
            raise ValueError('Merged output traverses a reparse point')
    content = (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode()
    if check:
        if path.read_bytes() != content:
            raise ValueError(f'Merged map replay differs: {path}')
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    check = parser.parse_args().check
    items, sources, selections, manifests, contracts, owners = {}, {}, set(), [], [], {}
    repairs = []
    baseline, archive_sha, excluded = None, None, []
    for name in INPUTS:
        path = ROOT / name
        manifest = json.loads(path.read_bytes())
        contract_path = checked(manifest['sourceContract'])
        contract = json.loads(contract_path.read_bytes())
        current_base = {key: contract[key] for key in ('sourcePackage', 'sourceIndex')}
        for entry in current_base.values():
            checked(entry)
        if baseline is None:
            baseline, archive_sha = current_base, contract['sourceArchiveSha256']
        if current_base != baseline or contract['sourceArchiveSha256'] != archive_sha:
            raise ValueError('Map batches disagree on the fixed original package')
        originals = {s['nativePath'].casefold(): s for s in contract['items']}
        item_keys = {item['nativePath'].casefold() for item in manifest['items']}
        if len(originals) != len(contract['items']) or len(item_keys) != len(manifest['items']) or item_keys != set(originals):
            raise ValueError('Duplicate or incomplete batch source contract')
        if name == BRICK_REPAIR_MANIFEST and item_keys != set(BRICK_REPAIR_PATHS):
            raise ValueError('Brick repair must cover exactly the twelve documented source paths')
        selected = {p.casefold() for p in manifest['defaultInstallNativePaths']}
        if len(selected) != len(manifest['defaultInstallNativePaths']):
            raise ValueError('Duplicate default map selection')
        found = set()
        for item in manifest['items']:
            key = item['nativePath'].casefold()
            source = originals[key]
            if item['sourceSha256'] != source['sourceSha256']:
                raise ValueError('Map source identity disagreement')
            if key in items:
                previous = items[key]
                if (name != BRICK_REPAIR_MANIFEST or key not in BRICK_REPAIR_PATHS or
                        owners[key] != PVE_MANIFEST or key in selections or
                        previous['elementId'] != BRICK_REPAIR_PATHS[key] or
                        item['elementId'] != previous['elementId'] or
                        item['sourceSha256'] != previous['sourceSha256'] or
                        not previous.get('knownMaterialClassificationIssues') or
                        previous['sha256'] == item['sha256']):
                    raise ValueError('Undeclared or incompatible map destination replacement')
                repairs.append({'nativePath':item['nativePath'],'elementId':item['elementId'],
                                'sourceSha256':item['sourceSha256'],
                                'previousCandidate':{'file':previous['file'],'sha256':previous['sha256']},
                                'previousExclusion':previous['knownMaterialClassificationIssues'],
                                'replacementCandidate':{'file':item['file'],'sha256':item['sha256']},
                                'logicalResourceCountUnchanged':True})
            elif name == BRICK_REPAIR_MANIFEST:
                raise ValueError('Brick repair cannot introduce a new logical map resource')
            checked({'file': item['file'], 'sha256': item['sha256']})
            if item['sha256'] == item['sourceSha256']:
                raise ValueError('An original image is not an own-art replacement')
            for frame in item['frames']:
                if not frame.get('empty', False):
                    checked({'file': frame['file'], 'sha256': frame['sha256']})
            if key in selected:
                if (not item['defaultInstallEligible'] or item['visualAlphaWarnings'] or item.get('knownMaterialClassificationIssues') or item.get('knownSemanticIssues') or
                        not item['nativeDecodedAlphaClassAndEnvelopeMatchSource'] or
                        not item['defaultInstallEligibilityVerifiedAfterNativeEncoding']):
                    raise ValueError('Default selection failed its native alpha gate')
                found.add(key)
            items[key], sources[key] = item, source
            owners[key] = name
        if found != selected or selected & selections:
            raise ValueError('Missing or overlapping default map resources')
        selections.update(selected)
        manifests.append(record(path))
        contracts.append(record(contract_path))
        excluded.extend(manifest.get('excludedUnexportedResources', []))
    ordered = [items[key] for key in sorted(items)]
    defaults = [items[key] for key in sorted(selections)]
    warnings = [{'nativePath': item['nativePath'], 'elementId': item['elementId'],
                 'warnings': item['visualAlphaWarnings']} for item in ordered if item['visualAlphaWarnings']]
    artwork_warnings = [{'nativePath': item['nativePath'], 'elementId': item['elementId'],
                         'warnings': item['artworkWarnings']} for item in ordered if item.get('artworkWarnings')]
    material_exclusions = [{'nativePath': item['nativePath'], 'elementId': item['elementId'],
                            'issues': item['knownMaterialClassificationIssues']}
                           for item in ordered if item.get('knownMaterialClassificationIssues')]
    semantic_exclusions = [{'nativePath': item['nativePath'], 'elementId': item['elementId'],
                            'issues': item['knownSemanticIssues']}
                           for item in ordered if item.get('knownSemanticIssues')]
    contract_path = HERE / 'source-contract.json'
    save(contract_path, {'schemaVersion': 1, 'scope': 'Source contracts of the selected native map batches',
                        'sourceArchiveSha256': archive_sha, **baseline, 'inputSourceContracts': contracts,
                        'items': [sources[key] for key in sorted(sources)]}, check)
    result = {'schemaVersion': 1, 'scope': 'Combined native map candidates and technically eligible install subset',
              'sourceContract': record(contract_path), 'inputManifests': manifests, 'items': ordered,
              'convertedNativeResourceCount': len(ordered),
              'convertedByFamily': dict(sorted(Counter(item['family'] for item in ordered).items())),
              'sourceFramePositions': sum(len(item['frames']) for item in ordered),
              'defaultInstallNativePaths': [item['nativePath'] for item in defaults],
              'defaultInstallElementIds': [item['elementId'] for item in defaults],
              'defaultInstallResourceCount': len(defaults),
              'defaultInstallSourceFramePositions': sum(len(item['frames']) for item in defaults),
              'visualAlphaWarningResourceCount': len(warnings), 'visualAlphaWarningResources': warnings,
              'artworkWarningResourceCount': len(artwork_warnings), 'artworkWarningResources': artwork_warnings,
              'materialReviewExcludedResourceCount': len(material_exclusions), 'materialReviewExcludedResources': material_exclusions,
              'semanticReviewExcludedResourceCount': len(semantic_exclusions), 'semanticReviewExcludedResources': semantic_exclusions,
              'excludedUnexportedResources': excluded, 'builder': record(Path(__file__).resolve()),
              'replacedCandidateResources': repairs,
              'defaultInstallPolicy': 'Union of each batch default subset, with only the twelve explicitly documented excluded PVE brick candidates replaced by their same-path repairs. Alpha eligibility is not artwork, geometry, lookup, timing or runtime acceptance. Artwork warnings remain pending.',
              'newModelGeneration': False, 'nativeTimingVerified': False, 'nativeRuntimeVerified': False,
              'visualAccepted': False, 'geometryAccepted': False, 'allMapArtComplete': False}
    save(HERE / 'manifest.json', result, check)
    print(json.dumps({key: result[key] for key in ('convertedNativeResourceCount', 'sourceFramePositions',
                     'defaultInstallResourceCount', 'defaultInstallSourceFramePositions',
                     'visualAlphaWarningResourceCount', 'artworkWarningResourceCount')}))


if __name__ == '__main__':
    main()
