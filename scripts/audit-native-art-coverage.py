"""Reconcile a fixed whole-client census with native candidates and one static receipt.

No client directory or original executable is opened. The supplied receipt is a
dated observation, never a substitute for a new readback. Archive paths, source
backup/alternate files and unproven loading branches are not an active-game-art
completion denominator. Only the requested JSON/Markdown reports are written.
"""
import sys
sys.dont_write_bytecode = True

import argparse
from collections import Counter, defaultdict
import hashlib
from importlib import util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CENSUS = Path('docs/ART_COMPLETION_BACKLOG_20261116.json')
DEFAULT_OUTPUT = Path('docs/native-art-coverage-20261116.json')
CURRENT_OUTPUT = Path('docs/native-art-coverage-20261129.json')
IMAGE_FORMATS = {'QQF/DIMG', 'TGA', 'GIF', 'BMP', 'ICO', 'PNG', 'IMG-unknown'}
IMAGE_EXTENSIONS = {'.img', '.gsa', '.gif', '.bmp', '.ico', '.png', '.tga'}
AUDIO_FORMATS = {'WAV', 'OGG', 'MP3'}
PRESENTATION_FORMATS = {'SWF', 'WMV', 'QBV'}
SOURCE_ARCHIVE_SHA = 'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def reject_reparse(path):
    for part in (path, *path.parents):
        if part.exists() and (part.is_symlink() or getattr(part.lstat(), 'st_file_attributes', 0) & 0x400):
            raise ValueError(f'Reparse input/output is unsupported: {part}')
        if part == ROOT.parent:
            break


def project_path(value):
    requested = Path(value)
    requested = requested if requested.is_absolute() else ROOT / requested
    reject_reparse(requested.absolute())
    path = requested.resolve()
    if not path.is_relative_to(ROOT):
        raise ValueError('Coverage input/output escapes the checkout')
    return path


def native_key(value):
    if not isinstance(value, str):
        raise ValueError('Native resource path must be a string')
    normalized = value.replace('\\', '/')
    if (not normalized or normalized.startswith('/') or ':' in normalized
            or any(part in ('', '.', '..') for part in normalized.split('/'))):
        raise ValueError(f'Unsafe native resource path: {value}')
    return normalized.casefold()


def valid_sha(value):
    return isinstance(value, str) and len(value) == 64 and all(c in '0123456789abcdef' for c in value)


class Snapshot:
    def __init__(self):
        self.records = {}
        self.json_cache = {}

    def read(self, value, expected=None):
        path = project_path(value)
        raw = path.read_bytes()
        record = {'file': path.relative_to(ROOT).as_posix(), 'sha256': digest(raw)}
        previous = self.records.setdefault(path, record)
        if previous != record or expected is not None and record['sha256'] != expected:
            raise ValueError(f'Coverage input changed or SHA differs: {record["file"]}')
        return raw, record

    def record(self, value, expected=None):
        path = project_path(value)
        if path in self.records:
            record = self.records[path]
            if expected is not None and record['sha256'] != expected:
                raise ValueError(f'Conflicting expected SHA: {record["file"]}')
            return record
        return self.read(path, expected)[1]

    def json(self, value, expected=None):
        path = project_path(value)
        if path not in self.json_cache:
            raw, _ = self.read(path, expected)
            self.json_cache[path] = json.loads(raw)
        else:
            self.record(path, expected)
        return self.json_cache[path]

    def unchanged(self):
        for path, record in self.records.items():
            reject_reparse(path)
            if digest(path.read_bytes()) != record['sha256']:
                raise ValueError(f'Input changed during coverage capture: {record["file"]}')


def source_kind(row):
    fmt = row.get('format')
    if fmt in IMAGE_FORMATS or Path(row['nativePath']).suffix.lower() in IMAGE_EXTENSIONS:
        return 'image'
    if fmt in AUDIO_FORMATS:
        return 'audio'
    if fmt in PRESENTATION_FORMATS:
        return 'presentation'
    return 'opaque-nonmedia'


def category(row):
    path = native_key(row['nativePath'])
    kind = source_kind(row)
    if kind == 'audio':
        return 'audio', row['group']
    if kind == 'presentation':
        return 'startup-and-presentation-media', row.get('format', 'unknown')
    if kind != 'image':
        return 'opaque-nonmedia', row['group']
    if path == 'res/gbk12.bmp':
        return 'font-atlas', 'res/GBK12.bmp'
    if path.startswith('res/uires/icon/'):
        return 'inventory-icons', row['group']
    if path.startswith(('object/ui/', 'res/uires/', 'ui/')):
        return 'ui', row['group']
    if path.startswith(('object/mapelem/', 'map/', 'object/bg/')):
        return 'maps-and-map-previews', row['group']
    if path.startswith('icon/'):
        return 'launcher-standalone-images', row['group']
    if path.startswith(('object/', 'effect/')):
        return 'world-characters-costumes-effects', row['group']
    if path.startswith('res/'):
        return 'ui', row['group']
    return 'unclassified-archive-images', row['group']


def potential_alternate(path):
    parts = native_key(path).split('/')
    return any(part in ('backup', 'backups', 'bak', 'old', 'temp', 'tmp')
               or part.endswith(('.bak', '.old', '.backup'))
               or part.startswith(('backup_', 'bak_')) or '副本' in part or '拷贝' in part for part in parts)


def integer(value):
    return type(value) is int and value >= 0


def source_counts(row):
    declared, nonempty = row.get('declaredPositions'), row.get('nonemptyPositions')
    return {'declaredPositions': declared if integer(declared) else None,
            'nonemptyPositions': nonempty if integer(nonempty) else None,
            'effectiveRuntimeStorageVariantUnverified': row.get('packedLooseIdentical') is False}


def load_native_inspector():
    # Import only our own inert installer definitions. Never invoke main(),
    # client discovery or any installation operation during a coverage audit.
    spec = util.spec_from_file_location('coverage_own_native_inspector', ROOT / 'scripts/install-native-ui.py')
    module = util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def discover_manifests(selected_path, extra_paths):
    files = {project_path(selected_path)}
    for directory in sorted((ROOT / 'assets').glob('native-client-*')):
        if directory.is_dir():
            files.update(project_path(path) for path in directory.rglob('manifest.json'))
    files.update(project_path(path) for path in extra_paths)
    return sorted(files)


def collect_candidates(snapshot, source_by_path, selected_path, extra_paths):
    inspector = load_native_inspector()
    for dependency in ('scripts/install-native-ui.py', 'scripts/native-ui-format.py',
                       'scripts/inspect-reference-dimg.py', 'scripts/native-ico-format.py'):
        snapshot.record(dependency)
    files = discover_manifests(selected_path, extra_paths)
    variants, manifests, errors, skipped = defaultdict(dict), [], [], []
    pending, metadata_cache = defaultdict(list), {}
    selected_items = {}
    for path in files:
        is_selected = path == selected_path
        try:
            manifest = snapshot.json(path)
            if not isinstance(manifest.get('items'), list) or not isinstance(manifest.get('sourceContract'), dict):
                skipped.append({'manifest': snapshot.record(path), 'reason': 'Not a compiled native resource manifest with source contract'})
                continue
            contract_ref = manifest['sourceContract']
            contract = snapshot.json(contract_ref['file'], contract_ref['sha256'])
            if contract.get('sourceArchiveSha256') != SOURCE_ARCHIVE_SHA:
                raise ValueError('Candidate source archive differs from fixed coverage census')
            if path == ROOT/'assets/native-client-ui/classics-character-portraits-v1/manifest.json':
                if (contract_ref['sha256'] != '4649b0527560499ed406bdd9d8118bf3716f9b14c7d20b4f2e68296fb5ba517b'
                        or contract['counts']['nativePaths'] != 92
                        or contract['counts']['sourceNonemptyFrames'] != 110):
                    raise ValueError('Classic portrait source contract is not the exact bounded92-path snapshot')
                original_rows = contract['resources']
            else:
                original_rows = contract['items']
            originals = {native_key(row['nativePath']): row for row in original_rows}
            if len(originals) != len(original_rows):
                raise ValueError('Duplicate Windows source paths in candidate contract')
            default = manifest.get('defaultInstallNativePaths')
            eligible = None if default is None else {native_key(value) for value in default}
            local_keys = set()
            staged_records, staged_pending = [], []
            manifest_record = snapshot.record(path)
            manifest_counts = Counter()
            for item in manifest['items']:
                key = native_key(item['nativePath'])
                if key in local_keys:
                    raise ValueError('Duplicate candidate native path')
                local_keys.add(key)
                if key not in source_by_path:
                    raise ValueError(f'Candidate native path absent from fixed source media census: {item["nativePath"]}')
                source = source_by_path[key]
                original = originals[key]
                known_source_hashes = {source['sourceSha256'], source.get('looseSourceSha256')}
                if item['sourceSha256'] != original['sourceSha256'] or item['sourceSha256'] not in known_source_hashes:
                    raise ValueError('Candidate original SHA differs from exact archived resource')
                if not valid_sha(item['sha256']) or item['sha256'] in known_source_hashes:
                    raise ValueError('A source image or invalid SHA is not a replacement candidate')
                raw, artifact = snapshot.read(item['file'], item['sha256'])
                counts = {'listedFrameRecords': len(item.get('frames', [])), 'declaredPositions': None, 'nonemptyPositions': None}
                framing = None
                if source_kind(source) == 'image':
                    cache_key = (artifact['file'], artifact['sha256'], key,
                                 digest(json.dumps(original, sort_keys=True).encode('utf-8')))
                    if cache_key not in metadata_cache:
                        metadata_cache[cache_key] = inspector.inspect_replacement(item, original, raw)[0]
                    metadata = metadata_cache[cache_key]
                    preserved_suffix = metadata.get('referenceOnlyOpaqueVersionedSuffix') is True
                    if not metadata['strictDeclaredStructureAccepted'] and not preserved_suffix:
                        raise ValueError('Prepared candidate has unparsed native framing')
                    framing = {'strictDeclaredStructureAccepted': metadata['strictDeclaredStructureAccepted'],
                               'exactSourceOpaqueSuffixPreserved': preserved_suffix,
                               'completeContainerSemanticsUnverified': preserved_suffix,
                               'opaqueSuffixBytes': metadata.get('trailingByteLength', 0),
                               'opaqueSuffixSha256': metadata.get('trailingBytesSha256') if preserved_suffix else None}
                    frames = item.get('frames', [])
                    indices = [frame['index'] for frame in frames]
                    if len(indices) != len(set(indices)):
                        raise ValueError('Candidate has duplicate preview positions')
                    actual_indices = {frame['index'] for frame in metadata['frames'] if not frame['empty']}
                    source_metadata = original.get('metadata')
                    if isinstance(source_metadata, dict) and isinstance(source_metadata.get('frames'), list):
                        if len(metadata['frames']) != len(source_metadata['frames']):
                            raise ValueError('Candidate dropped or added original declared positions')
                        if len(actual_indices) != sum(not frame['empty'] for frame in source_metadata['frames']):
                            raise ValueError('Candidate changed original structural empty/nonempty positions')
                    if {frame['index'] for frame in frames if not frame.get('empty', False)} != actual_indices:
                        raise ValueError('Candidate previews do not cover every native nonempty position')
                    for frame in frames:
                        if not frame.get('empty', False):
                            snapshot.record(frame['file'], frame['sha256'])
                    counts.update({'declaredPositions': len(metadata['frames']), 'nonemptyPositions': len(actual_indices)})
                allowed = eligible is None or key in eligible
                record = {'nativePath': source['nativePath'], 'sourceSha256': item['sourceSha256'],
                          'artifact': artifact, 'counts': counts, 'eligibleByAtLeastOnePreparedManifest': allowed,
                          'nativeFramingInspection': framing,
                          'includedBySelectedManifest': is_selected, 'manifests': [manifest_record],
                          'listedFrameRecordsByManifest': [{'manifest': manifest_record, 'listedFrameRecords': counts['listedFrameRecords']}],
                          'explicitSourceAlphaReused': item.get('sourceAlphaReused', manifest.get('sourceAlphaReused')),
                          'explicitSourceRgbReused': item.get('sourceRgbReused', manifest.get('sourceRgbReused')),
                          'qualityAcceptance': {'visualAccepted': item.get('visualAccepted', manifest.get('visualAccepted', False)),
                                                'nativeRuntimeVerified': item.get('nativeRuntimeVerified', False)},
                          'explicitManifestIdentityBindings': {name: item[name] for name in
                              ('itemId', 'entityId', 'sourceId', 'category', 'resourceNumber') if name in item},
                          'defaultSelectionWarnings': {name: item[name] for name in
                              ('visualAlphaWarnings', 'knownMaterialClassificationIssues', 'knownSemanticIssues', 'artworkWarnings')
                              if item.get(name)}}
                staged_records.append((key, item['sha256'], record))
                manifest_counts['resources'] += 1
                manifest_counts['eligibleResources'] += allowed
            for name in ('pendingItems', 'excludedUnexportedResources'):
                for row in manifest.get(name, []):
                    if isinstance(row, dict) and isinstance(row.get('nativePath'), str):
                        key = native_key(row['nativePath'])
                        staged_pending.append((key, {'manifest': manifest_record, 'reason': row.get('reason', row.get('requiredWork', name))}))
            if is_selected:
                if 'nativeResources' in manifest and manifest['nativeResources'] != len(staged_records):
                    raise ValueError('Selected manifest resource counter differs from its actual items')
                if 'sourcePositions' in manifest and manifest['sourcePositions'] != sum(record['counts']['listedFrameRecords'] for _, _, record in staged_records):
                    raise ValueError('Selected manifest listed-frame counter differs from its actual records')
                nonempty_counts = [record['counts']['nonemptyPositions'] for _, _, record in staged_records]
                if 'nonemptyPositions' in manifest and all(integer(value) for value in nonempty_counts) and manifest['nonemptyPositions'] != sum(nonempty_counts):
                    raise ValueError('Selected manifest nonempty counter differs from its encoded native headers')
            # Commit only after the entire manifest validates. A partial/failed
            # candidate never leaves earlier items counted as valid coverage.
            for key, candidate_sha, record in staged_records:
                variant = variants[key].get(candidate_sha)
                if variant and (variant['sourceSha256'] != record['sourceSha256'] or any(
                        variant['counts'][name] != record['counts'][name] for name in ('declaredPositions', 'nonemptyPositions'))):
                    raise ValueError('Identical candidate SHA has inconsistent source/native framing records')
            for key, candidate_sha, record in staged_records:
                variant = variants[key].get(candidate_sha)
                if variant:
                    variant['manifests'].append(manifest_record)
                    variant['listedFrameRecordsByManifest'].extend(record['listedFrameRecordsByManifest'])
                    variant['eligibleByAtLeastOnePreparedManifest'] |= record['eligibleByAtLeastOnePreparedManifest']
                    variant['includedBySelectedManifest'] |= is_selected
                else:
                    variants[key][candidate_sha] = record
                if is_selected:
                    selected_items[key] = {**record, 'counts': dict(record['counts'])}
            for key, record in staged_pending:
                pending[key].append(record)
            manifests.append({'manifest': manifest_record, 'sourceContract': contract_ref, **manifest_counts,
                              'selectedForThisAudit': is_selected})
        except (ValueError, KeyError, OSError, TypeError) as error:
            if is_selected:
                raise ValueError(f'Selected manifest cannot be audited: {path.name}: {error}') from error
            errors.append({'manifestFile': path.relative_to(ROOT).as_posix(), 'error': str(error),
                           'countedAsPreparedCandidate': False})
    if not selected_items:
        raise ValueError('Selected manifest contains no verified source-media replacements')
    return variants, selected_items, manifests, errors, skipped, pending, files


def read_receipt(snapshot, path, selected, selected_manifest_record, source_by_path):
    receipt = snapshot.json(path)
    records = {}
    for row in receipt['resources']:
        key = native_key(row['nativePath'])
        if key in records or not valid_sha(row.get('installedSha256')) or not valid_sha(row.get('sourceSha256')):
            raise ValueError('Receipt contains duplicate paths or invalid source/installed SHA')
        if key not in source_by_path or row['sourceSha256'] not in {source_by_path[key]['sourceSha256'], source_by_path[key].get('looseSourceSha256')}:
            raise ValueError('Receipt source differs from fixed archive census')
        declared, nonempty = row.get('originalDeclaredPositions'), row.get('nonemptyPositions')
        if integer(declared) and integer(nonempty) and nonempty > declared:
            raise ValueError('Receipt nonempty count exceeds actual declared frames')
        records[key] = row
    if receipt.get('nativeResources') != len(records):
        raise ValueError('Receipt top-level native resource count differs from its resource records')
    for field in ('sourcePositions', 'originalDeclaredPositions', 'nonemptyPositions'):
        values = [row.get(field) for row in records.values()]
        if all(integer(value) for value in values) and receipt.get(field) != sum(values):
            raise ValueError(f'Receipt top-level {field} disagrees with resource records')
    hash_bound = any(batch.get('manifest') == selected_manifest_record for batch in receipt.get('batches', []))
    exact_paths = set(records) == set(selected)
    exact_resources = exact_paths and all(records[key]['sourceSha256'] == selected[key]['sourceSha256']
                                        and records[key]['installedSha256'] == selected[key]['artifact']['sha256']
                                        for key in selected)
    exact_counts = exact_resources and all(
        (not integer(row.get('originalDeclaredPositions')) or row['originalDeclaredPositions'] == selected[key]['counts']['declaredPositions'])
        and (not integer(row.get('nonemptyPositions')) or row['nonemptyPositions'] == selected[key]['counts']['nonemptyPositions'])
        for key, row in records.items())
    bound = exact_resources and exact_counts
    binding = {'selectedManifest': selected_manifest_record, 'receipt': snapshot.record(path),
               'receiptVerifiedOn': receipt.get('verifiedOn'), 'receiptNativeResourcesAtCapture': len(records),
               'receiptManifestHashMatchesSelected': hash_bound,
               'exactPathSourceAndInstalledShaSetMatchesSelected': exact_resources,
               'exactAvailableEncodedFrameCountsMatchSelected': exact_counts,
               'selectedSnapshotInstallationConfirmedByReceipt': bound,
               'bindingMode': ('exact-manifest-and-resource-map' if hash_bound and bound else
                               'exact-resource-map-despite-different-manifest-metadata' if bound else
                               'historical-or-other-snapshot-no-current-installation-claim'),
               'currentPhysicalClientReadPerformed': False,
               'boundary': 'Only the supplied static receipt capture is proven; no current client filesystem, loading branch or runtime is inspected.'}
    return receipt, records, binding


def summarize(rows, bound):
    images = [row for row in rows if row['mediaKind'] == 'image']
    installed = [row for row in rows if row['installedByBoundReceipt'] is True]
    prepared = [row for row in rows if row['preparedCandidateCount']]
    eligible = [row for row in rows if row['eligiblePreparedCandidateCount']]
    selected = [row for row in rows if row['selectedCandidate'] is not None]
    result = {'sourceResourcePaths': len(rows), 'sourceImagePaths': len(images),
              'selectedCandidateResourcePaths': len(selected), 'preparedNativeCandidatePaths': len(prepared),
              'eligiblePreparedNativeCandidatePaths': len(eligible),
              'preparedButDefaultExcludedPaths': sum(bool(row['preparedCandidateCount']) and not row['eligiblePreparedCandidateCount'] for row in rows),
              'noPreparedNativeCandidatePaths': len(rows) - len(prepared),
              'candidatePathsNotConfirmedByBoundReceipt': len(eligible) - len(installed) if bound else len(eligible),
              'installedOwnPathsByBoundReceipt': len(installed) if bound else None,
              'historicalReceiptPathsMatchingSelectedSha': sum(row['historicalReceiptMatchesSelectedSha'] for row in rows),
              'potentialArchiveBackupOrAlternatePaths': sum(row['potentialArchiveBackupOrAlternate'] for row in rows),
              'runtimeLoadingVerifiedPaths': 0,
              'imageFrameMetricsApplicable': bool(images),
              'wholeGameCompletionPercentage': None}
    for prefix, values, field in [('source', images, 'sourceCounts'),
                                  ('selectedCandidate', selected, 'selectedCounts'),
                                  ('installedOwn', installed, 'installedCounts')]:
        for name in ('declaredPositions', 'nonemptyPositions'):
            known = [row[field][name] for row in values if row.get(field) and integer(row[field].get(name))]
            result[prefix + name[0].upper() + name[1:] + 'Known'] = sum(known) if prefix != 'installedOwn' or bound else None
            result[prefix + name[0].upper() + name[1:] + 'UnknownPaths'] = len(values) - len(known) if prefix != 'installedOwn' or bound else None
    return result


def build(snapshot, args):
    census = snapshot.json(args.census)
    if census['sourceArchive']['sha256'] != SOURCE_ARCHIVE_SHA:
        raise ValueError('Whole-client census refers to a different original archive')
    source_rows = census['sourceMediaResources']
    source_by_path = {native_key(row['nativePath']): row for row in source_rows}
    kinds = Counter(source_kind(row) for row in source_rows)
    if (len(source_by_path), kinds['image'], kinds['audio'], kinds['presentation'], kinds['opaque-nonmedia'],
            len(census['executableAndLauncherSurfaces'])) != (12067, 11972, 89, 5, 1, 40):
        raise ValueError('Fixed whole-client11972/89/5/opaque1/PE40 denominator changed')
    selected_path = project_path(args.manifest)
    variants, selected, manifests, errors, skipped, pending, discovered = collect_candidates(snapshot, source_by_path, selected_path, args.candidate_manifest)
    selected_ref = snapshot.record(selected_path)
    receipt, installed, binding = read_receipt(snapshot, args.installation, selected, selected_ref, source_by_path)
    bound = binding['selectedSnapshotInstallationConfirmedByReceipt']
    rows = []
    for key in sorted(source_by_path):
        source = source_by_path[key]
        domain, subcategory = category(source)
        candidates = list(variants.get(key, {}).values())
        candidate = selected.get(key)
        observed = installed.get(key)
        matches = bool(observed and candidate and observed['sourceSha256'] == candidate['sourceSha256']
                       and observed['installedSha256'] == candidate['artifact']['sha256'])
        confirmed = bool(bound and matches) if bound else None
        eligible = [row for row in candidates if row['eligibleByAtLeastOnePreparedManifest']]
        status = ('installed-replacement-proven-at-bound-receipt-capture' if confirmed else
                  'selected-candidate-not-proven-by-current-snapshot-receipt' if candidate else
                  'prepared-eligible-candidate-not-covered-by-selected-receipt' if eligible else
                  'prepared-candidate-excluded-from-default-subsets' if candidates else
                  'no-prepared-native-replacement')
        rows.append({'nativePath': source['nativePath'], 'domain': domain, 'sourceGroup': source['group'],
                     'subcategory': subcategory, 'mediaKind': source_kind(source), 'sourceFormat': source.get('format'),
                     'sourceSha256': source['sourceSha256'], 'sourceLooseSha256': source.get('looseSourceSha256'),
                     'sourceStorage': source['sourceStorage'],
                     'packedAndLooseSourceConflict': source.get('packedLooseIdentical') is False,
                     'catalogItemIds': source.get('catalogItemIds', []), 'sourceCounts': source_counts(source),
                     'potentialArchiveBackupOrAlternate': potential_alternate(source['nativePath']),
                     'runtimeLoadVerified': False,
                     'potentialUiSurfaceDespiteNonUiDirectory': key.startswith(('map/icon/', 'map/bigicon/')),
                     'status': status, 'selectedCandidate': {'id': key + '#' + candidate['artifact']['sha256'],
                                                             'sha256': candidate['artifact']['sha256']} if candidate else None,
                     'selectedCounts': candidate['counts'] if candidate else None,
                     'preparedCandidateCount': len(candidates), 'eligiblePreparedCandidateCount': len(eligible),
                     'preparedCandidates': [{'id': key + '#' + candidate['artifact']['sha256'],
                                             'sha256': candidate['artifact']['sha256'],
                                             'eligibleByAtLeastOnePreparedManifest': candidate['eligibleByAtLeastOnePreparedManifest']}
                                            for candidate in candidates],
                     'installedByBoundReceipt': confirmed,
                     'installedCounts': {'declaredPositions': observed.get('originalDeclaredPositions'),
                                         'nonemptyPositions': observed.get('nonemptyPositions'),
                                         'listedFrameRecords': observed.get('sourcePositions')} if confirmed else None,
                     'historicalReceiptMatchesSelectedSha': bool(matches and not bound),
                     'receiptObservation': observed, 'pendingConversionOrQualityEvidence': pending.get(key, [])})
    domains = [{'domain': key, **summarize([row for row in rows if row['domain'] == key], bound)}
               for key in sorted({row['domain'] for row in rows})]
    groups = [{'sourceGroup': key, **summarize([row for row in rows if row['sourceGroup'] == key], bound)}
              for key in sorted({row['sourceGroup'] for row in rows})]
    pe_rows = []
    for source in census['executableAndLauncherSurfaces']:
        key = native_key(source['nativePath'])
        exe_source_proven = bool(bound and key == 'client.exe' and receipt.get('clientExeUnchanged') is True
                                 and receipt.get('clientExeSha256') == source['sourceSha256'])
        visible = [resource for resource in source['resources'] if resource.get('type') in (2, 3, 5, 6, 14)]
        pe_rows.append({'nativePath': source['nativePath'], 'sourceSha256': source['sourceSha256'],
                        'sourceEmbeddedResourceCount': len(source['resources']),
                        'potentialVisualEmbeddedResources': visible,
                        'sourceBrandByteMarkers': source.get('brandByteMarkers', []),
                        'status': 'original-client-exe-proven-unchanged-at-bound-receipt' if exe_source_proven else 'not-covered-by-image-installation-receipt',
                        'actualWindowTitleOrIconLoadingVerified': False, 'ownReplacementProven': False,
                        'scopeBoundary': 'PE files include dependencies; resource presence does not establish an active game-art replacement obligation.'})
    return {'schemaVersion': 1, 'auditType': 'native-art-coverage-v1', 'receiptCaptureDate': receipt.get('verifiedOn'),
            'scope': 'Whole fixed archive path census reconciled with verified native candidate bytes and one supplied static installation receipt; no active-game completion percentage.',
            'script': snapshot.record(Path(__file__).resolve()), 'sourceCensus': snapshot.record(args.census),
            'sourceArchive': census['sourceArchive'], 'sourceOfficialAuthenticity': census['sourceArchiveIdentity'],
            'selectedManifest': selected_ref, 'installationReceipt': snapshot.record(args.installation), 'installationBinding': binding,
            'denominators': {'archivedConfirmedStandaloneImagePaths': 11972, 'archivedAudioPaths': 89,
                             'archivedPresentationMediaPaths': 5, 'opaqueNonmediaPaths': 1,
                             'peBinaryFilesSeparatelyInventoried': 40,
                             'activeRuntimeArtPaths': None, 'wholeGameArtCompletionPercentage': None,
                             'boundary': 'The11972 archived image paths can include backup/alternate and unverified loading scopes; no active-game or whole-game percentage is derived.'},
            'totals': summarize(rows, bound), 'domains': domains, 'sourceGroups': groups,
            'resources': rows,
            'selectedNativeFramingExceptions': [
                {'nativePath': item['nativePath'], 'inspection': item['nativeFramingInspection']}
                for item in selected.values()
                if (item.get('nativeFramingInspection') or {}).get('exactSourceOpaqueSuffixPreserved')],
            'preparedNativeCandidateVersions': [{'id': key + '#' + sha, **variant}
                                               for key in sorted(variants) for sha, variant in sorted(variants[key].items())],
            'candidateManifests': manifests, 'candidateManifestErrors': errors,
            'candidateManifestDiscoveryPaths': [path.relative_to(ROOT).as_posix() for path in discovered],
            'skippedNonNativeManifests': skipped, 'peExecutableAndLauncherSurfaces': pe_rows,
            'existingOwnCreatureMasterSnapshot': {'candidateFiles': len(census['existingCreatureMasters']),
                                                 'uniqueSourceEntityIds': census['creatureMasterUniqueEntityIds'],
                                                 'sourceSnapshotNativeActionBindingWasUnverified': True,
                                                 'countedAsInstalledOrCompleteNativeFramesFromMasterExistence': False,
                                                 'currentlyPreparedExplicitEntityIds': sorted({variant['explicitManifestIdentityBindings']['entityId']
                                                     for values in variants.values() for variant in values.values()
                                                     if type(variant['explicitManifestIdentityBindings'].get('entityId')) is int}),
                                                 'wholeEntityActionCompletionInferred': False},
            'dynamicBrandingBoundary': {'sourcePycMarkerSnapshotModules': len(census['currentPycBrandMarkerLiterals']),
                                       'snapshotIsCurrentInstalledTextProof': False,
                                       'imageReceiptDoesNotProvePycDisplayTextFontsPeOrServerMessagesComplete': True},
            'directoryCategoryBoundary': 'UI1005 is a narrow storage grouping; map/icon and map/bigIcon may appear in map-selection UI, while fonts, PE and dynamic text can appear across UI. No full visible-UI completion follows from one directory being covered.',
            'resourceRowSemantics': {'sourceCounts': 'Archived metadata bound to sourceSha256 in the same row; a loose/packed conflict does not establish the effective runtime storage variant.',
                                     'nonemptyPositions': 'Native structural nonempty records, not a guarantee of visible Alpha, active loading, distinct poses or accepted motion.',
                                     'runtimeLoadVerified': 'False for every archived path; no original program, client directory or running load branch was inspected.',
                                     'fontAndIcoSubimages': 'Atlas glyphs, icon directory variants and embedded PE images are not expanded into animation-frame counts by this archive path census.',
                                     'preparedCandidateReferences': 'Resolve ids through preparedNativeCandidateVersions; full original/artifact SHA, metadata counts and all referring manifests are stored once.'},
            'historicalCensusInstallationFieldsIgnored': True, 'sourceSnapshotFieldsNotTreatedAsCurrentClientReadback': True,
            'inputSnapshotFileCount': len(snapshot.records), 'candidateArtifactsMetadataInspectionOnly': True,
            'clientDirectoryReadPerformed': False, 'sourceProgramsExecuted': False,
            'manifestOrClientModified': False, 'writesOnlyRequestedAuditReports': True,
            'nativeRuntimeVerified': False, 'userVisualAccepted': False, 'allUiArtComplete': False,
            'allDynamicBrandingComplete': False, 'allWorldArtComplete': False, 'allMapArtComplete': False,
            'fullGameArtComplete': False, 'mobileFullArtComplete': False}


def markdown(report):
    bound = report['installationBinding']['selectedSnapshotInstallationConfirmedByReceipt']
    lines = ['# 整款原生美术覆盖账', '',
             '按固定源归档路径、当前候选字节和所给静态安装回执核对。此脚本未读取实际客户端目录、未运行原程序，报告不是运行时或用户视觉验收。', '',
             f'清单：`{report["selectedManifest"]["file"]}`，SHA `{report["selectedManifest"]["sha256"]}`。', '',
             f'回执：`{report["installationReceipt"]["file"]}`，SHA `{report["installationReceipt"]["sha256"]}`，捕获日期{report["receiptCaptureDate"]}。', '',
             ('当前清单的完整路径／源SHA／安装SHA及可用帧计数与所给回执绑定。下列已装数仅证明该回执捕获时的快照。' if bound else
              '所给回执属于历史／其他快照，与当前清单不绑定。当前已装数保持unknown；历史SHA吻合只单列参考，不能把历史回执数量当作本批已装。'), '',
             '11972仅为固定归档已确认独立图片路径，另有89音频、5个SWF/WMV/QBV呈现媒体、1个不透明profile文件和单列40个PE文件。源backup／备用路径、未证加载分支及PE依赖库均不能组成“整款完成百分比”。当前不提供该百分比。', '',
             '| 类别 | 归档路径 | 当前清单选中 | 回执绑定已装 | 有合格原生候选 | 尚无原生候选 |',
             '| --- | ---: | ---: | ---: | ---: | ---: |']
    for row in report['domains']:
        installed = row['installedOwnPathsByBoundReceipt'] if bound else 'unknown'
        lines.append(f'| {row["domain"]} | {row["sourceResourcePaths"]} | {row["selectedCandidateResourcePaths"]} | {installed} | {row["eligiblePreparedNativeCandidatePaths"]} | {row["noPreparedNativeCandidatePaths"]} |')
    for entry in report['selectedNativeFramingExceptions']:
        lines += ['', f'已选`{entry["nativePath"]}`按精确路径、源SHA、原头和原尾检查，仅解释已知声明像素；{entry["inspection"]["opaqueSuffixBytes"]}字节未知尾完整保留。该项strictDeclaredStructureAccepted=false，完整容器语义与运行仍未知。此精确例外不推广到其他文件。']
    lines += ['', '资源path与帧位分开统计：JSON逐路径保留原归档declared/nonempty、候选实际编码declared/nonempty、清单列出的frame记录数和回执的三类计数。nonempty指原生结构非空记录，不证明Alpha可见、实际加载或姿态验收。未知元数据不填0；音频／呈现媒体不假设图像帧数。旧login缺省结构空位与新增火焰真实空位不会被nonempty覆盖。', '',
              '“有合格原生候选”指至少一个清单的技术默认子集，不等于用户视觉／原Alpha独立轮廓／原时序／挂点或运行已通过。已生成但尚未形成完整原生manifest的画稿不算已完成原生资源；97实体的101份未证动作绑定母稿单列。', '',
              '逐路径JSON还保留未进默认子集的候选、待补原因、源packed/loose冲突和潜在备用标记。两个pet100源路径存在packed/loose不同SHA，实际加载优先级没有用静态归档猜测。', '',
              '字体`res/GBK12.bmp`、启动媒体、独立图标、PE内嵌图标／对话框／标题、PYC商品名说明和运行动态品牌均单列；本图像安装回执不能替它们证明完成。所有UI、世界、地图、整款及手游完成标记保持false。', '',
              f'本次有{len(report["candidateManifestErrors"])}份非当前清单的候选manifest错误，未按错误项增加覆盖；详见JSON。', '',
              '重放示例：`python -B scripts/audit-native-art-coverage.py --manifest assets/native-client-bundle/review-v1/manifest.json --installation <所用回执.json> --output-json <本JSON路径> --check`。该模式只比较输出，不写文件。', '']
    return '\n'.join(lines)


def write_reports(snapshot, args, report):
    output_json = project_path(args.output_json)
    output_md = project_path(args.output_md) if args.output_md else output_json.with_suffix('.md')
    if output_json == output_md:
        raise ValueError('JSON and Markdown coverage outputs must be separate files')
    if output_json.suffix.lower() != '.json' or output_md.suffix.lower() != '.md':
        raise ValueError('Coverage outputs require .json and .md extensions')
    for path in (output_json, output_md):
        allowed_doc = path in tuple(ROOT / base.with_suffix(ext)
                                   for base in (DEFAULT_OUTPUT, CURRENT_OUTPUT)
                                   for ext in ('.json', '.md'))
        allowed_artifact = any(path.is_relative_to(ROOT / '.artifacts' / directory)
                               for directory in ('full-art-audit-20261116', 'native-art-coverage-20261116',
                                                 'native-art-coverage-20261129'))
        if not allowed_doc and not allowed_artifact:
            raise ValueError('Coverage outputs must be the dedicated docs pair or dedicated coverage .artifacts workspace')
        reject_reparse(path)
        if path in snapshot.records:
            raise ValueError('Coverage report would overwrite an audited input')
        if path.exists() and not args.check:
            if path == output_json:
                previous = json.loads(path.read_bytes())
                compatible = isinstance(previous, dict) and (previous.get('auditType') == 'native-art-coverage-v1'
                              or isinstance(previous.get('installationBinding'), dict)
                              and previous.get('denominators', {}).get('archivedConfirmedStandaloneImagePaths') == 11972)
            else:
                compatible = path.read_text(encoding='utf-8').startswith('# 整款原生美术覆盖账\n')
            if not compatible:
                raise ValueError('Coverage output would overwrite a file that is not a coverage report')
    snapshot.unchanged()
    discovered = [path.relative_to(ROOT).as_posix() for path in discover_manifests(args.manifest, args.candidate_manifest)]
    if discovered != report['candidateManifestDiscoveryPaths']:
        raise ValueError('Candidate manifest discovery changed during coverage capture; rerun for a coherent snapshot')
    payloads = [(output_json, (json.dumps(report, ensure_ascii=False, indent=2) + '\n').encode('utf-8')),
                (output_md, markdown(report).encode('utf-8'))]
    for path, payload in payloads:
        if args.check:
            if path.read_bytes() != payload:
                raise ValueError(f'Coverage byte replay differs: {path.relative_to(ROOT)}')
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            reject_reparse(path.parent)
            path.write_bytes(payload)
    return output_json, output_md


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--manifest', type=Path, required=True, help='Explicit selected unified native manifest')
    parser.add_argument('--installation', type=Path, required=True, help='Explicit actual static readback receipt; never guessed')
    parser.add_argument('--census', type=Path, default=DEFAULT_CENSUS)
    parser.add_argument('--candidate-manifest', type=Path, action='append', default=[])
    parser.add_argument('--output-json', type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument('--output-md', type=Path)
    parser.add_argument('--require-bound-receipt', action='store_true', help='Reject a historical/different installation snapshot')
    parser.add_argument('--check', action='store_true', help='Byte-compare the requested reports; never write')
    args = parser.parse_args()
    snapshot = Snapshot()
    report = build(snapshot, args)
    if args.require_bound_receipt and not report['installationBinding']['selectedSnapshotInstallationConfirmedByReceipt']:
        raise ValueError('The supplied receipt does not prove the selected manifest snapshot')
    output, _ = write_reports(snapshot, args, report)
    print(json.dumps({'report': output.relative_to(ROOT).as_posix(), 'selectedManifestSha256': report['selectedManifest']['sha256'],
                      'receiptSha256': report['installationReceipt']['sha256'],
                      'receiptBoundToSelectedSnapshot': report['installationBinding']['selectedSnapshotInstallationConfirmedByReceipt'],
                      'sourceImagePaths': 11972, 'selectedPaths': report['totals']['selectedCandidateResourcePaths'],
                      'receiptConfirmedInstalledPaths': report['totals']['installedOwnPathsByBoundReceipt'],
                      'preparedNativeCandidatePaths': report['totals']['preparedNativeCandidatePaths'],
                      'candidateManifestErrors': len(report['candidateManifestErrors']), 'check': args.check,
                      'wholeGameCompletionPercentage': None, 'clientReadOrMutated': False}, ensure_ascii=False))


if __name__ == '__main__':
    main()
