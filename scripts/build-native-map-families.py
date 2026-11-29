"""Export existing registered paintings of the 16 remaining native map families.

Format conversion preserves complete frame positions, declarations and unknown
binding/timing. It does not accept art, geometry, state meaning or runtime use.
No original program is executed and no installed client is read or modified.
"""
import argparse
from collections import Counter, defaultdict
import hashlib
from importlib import util
import json
from pathlib import Path
import zipfile

from PIL import Image, ImageDraw, __version__ as PILLOW_VERSION

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / 'assets/native-client-maps/families-v1'
PLAN = ROOT / 'docs/native-map-families-plan-20261116.json'
PRODUCTION = ROOT / 'assets/maps/production-index.json'
SEQUENCES = ROOT / 'assets/maps/animation-candidates-index.json'
PRODUCTION_SHA = 'b13b26b3ad21a4ce4d30e84806a3adadb0f1cd9278f207f7b81ce432ffe8709f'
SEQUENCES_SHA = '50ff0a760611b85503c90b5c6fbe7376c6b13663db0a6be3a0808a78e3b4b009'
ARCHIVE_SHA = 'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7'
EXISTING_FAMILIES = {'town', 'common', 'pve'}
# Entries are added only after comparing the actual source and candidate images.
KNOWN_SEMANTIC_ISSUES = {
    10005: ['source-open-chest-replaced-by-closed-chest'],
    13063: ['source-circular-gold-top-marker-replaced-by-open-flame; source-role-unverified'],
}
BOUNDARY = ('Merge native paths with existing UI, inventory, head and map selections; '
            'never replace the installed package/index with the original pair. '
            'Verify unrelated current resources and index entries remain intact.')
spec = util.spec_from_file_location('native_families_base', ROOT / 'scripts/build-native-map-art.py')
base = util.module_from_spec(spec)
spec.loader.exec_module(base)
base.HERE = HERE
codec = base.codec


def save_bytes(path, data, check):
    destination = path.resolve()
    if destination != PLAN.resolve() and not destination.is_relative_to(HERE.resolve()):
        raise ValueError(f'Output escaped new batch: {path}')
    for parent in (path, *path.parents):
        if parent == ROOT.parent:
            break
        if parent.exists() and (parent.is_symlink() or parent.is_junction()):
            raise ValueError(f'Output traverses link: {parent}')
    if check:
        if path.read_bytes() != data:
            raise ValueError(f'Native families replay differs: {path}')
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)


base.save_bytes = save_bytes
EVIDENCE_CACHE = {}


def evidence_files(value):
    """Follow explicit provenance, including donor sourceRecord and batch sequences.

    Historical external tool output paths are metadata, not reopened files. The
    two retained user style references are rebound only with exact recorded SHA.
    """
    found, expanded = {}, set()
    expand_keys = {'generationRecord', 'generationRecords', 'provenance', 'provenanceRecord',
                   'sequenceManifest', 'sourceExportRecord', 'sourceRecord',
                   'sourcePaintedProvenance', 'reusedFromCandidateSequence', 'nativeAtlasBatches'}
    file_keys = expand_keys | {'selectedNativeAtlas', 'sourceFrameEvidence', 'sourceFrameReference',
                              'prompt', 'sourcePaintedFile', 'file', 'path'}

    def add(filename, expected=None, expand=False):
        if not isinstance(filename, str):
            return
        filename = filename.replace(chr(92), '/').split('#', 1)[0]
        if filename.endswith('/designs/mail-ui-v1/01-mail-event.png'):
            filename = 'references/image/01-mail-event.png'
        elif filename.endswith('/designs/team-ui-v2/team-ui-v2.png'):
            filename = 'references/image/team-ui-v2.png'
        if not filename.startswith(('assets/', 'references/')):
            return
        path = ROOT / filename
        if not path.resolve().is_relative_to(ROOT) or not path.is_file():
            raise ValueError(f'Declared paint input missing or outside repo: {filename}')
        if filename not in EVIDENCE_CACHE:
            EVIDENCE_CACHE[filename] = base.ref(path)
        record = EVIDENCE_CACHE[filename]
        if expected is not None and record['sha256'] != expected:
            raise ValueError(f'Declared paint input hash changed: {filename}')
        found[filename] = record
        if expand and path.suffix == '.json' and filename not in expanded:
            expanded.add(filename)
            visit(json.loads(path.read_bytes()))

    def visit(node, key=None):
        if isinstance(node, dict):
            for field in ('file', 'path'):
                if isinstance(node.get(field), str):
                    add(node[field], node.get('sha256'), key in expand_keys)
            for name, child in node.items():
                if name not in {'file', 'path'}:
                    visit(child, name)
        elif isinstance(node, list):
            for child in node:
                visit(child, key)
        elif isinstance(node, str) and key in file_keys:
            add(node, expand=key in expand_keys)

    visit(value)
    return [found[key] for key in sorted(found)]


base.evidence_files = evidence_files


def warnings_in(value):
    warnings = set()
    def visit(node):
        if isinstance(node, dict):
            for key, child in node.items():
                if key == 'warnings' and isinstance(child, list):
                    warnings.update(v for v in child if isinstance(v, str))
                else:
                    visit(child)
        elif isinstance(node, list):
            for child in node:
                visit(child)
    visit(value)
    return sorted(warnings)


def validate_metadata(piece, element, frame, full_extent=True, tolerate_unused=False):
    differences = []
    groups = [(('sourceFootprintCells', 'footprintCells'), element['footprintCells']),
              (('sourceGridAttr', 'gridAttr'), element['gridAttr']),
              (('sourceMapElemOffset', 'mapElemOffsetRaw', 'sourceMapElemOffsetRaw'), element['mapElemOffsetRaw']),
              (('sourceFrameOffset', 'selectedFrameOffsetRaw', 'sourceFrameOffsetRaw'), frame['frameOffset'])]
    for keys, expected in groups:
        for key in keys:
            if key in piece and piece[key] != expected:
                differences.append({'field': key, 'recorded': piece[key], 'source': expected})
    if full_extent and (piece['worldFrameWidth'], piece['worldFrameHeight'], piece['exportDensity']) != (
            frame['width'], frame['height'], 4):
        differences.append({'field': 'logicalFrameExtentAndDensity',
                            'recorded': [piece['worldFrameWidth'], piece['worldFrameHeight'], piece['exportDensity']],
                            'source': [frame['width'], frame['height'], 4]})
    if differences and not tolerate_unused:
        raise ValueError(f'Element {element["elementId"]} registered metadata differs: {differences}')
    return differences


def prepare(element, piece, art_ref, sequence_entry, package, entries):
    native_path = element['candidatePath'].replace(chr(92), '/')
    entry = entries[native_path.lower()]
    original, compressed_sha = codec.reader.unpack_resource(package, entry)
    if ('packageEntry' in element and entry != element['packageEntry']) or (
            base.sha(original), compressed_sha, len(original)) != (
            element['dimgSha256'], element['compressedStreamSha256'], element['dimgByteLength']):
        raise ValueError('Pinned package entry or stream identity changed')
    metadata, _ = codec.reader.inspect_dimg(original, metadata_only=True)
    if (not metadata['strictDeclaredStructureAccepted'] or metadata['trailingByteLength']
            or metadata['version'] != 65536):
        raise ValueError('Requires separate framing handling')
    if (metadata['declaredCanvas'], metadata['frameCount'], metadata['directions'], metadata['version']) != (
            element['declaredCanvasRaw'], element['dimgFrameCount'], element['dimgDirections'], element['dimgVersion']):
        raise ValueError('Pinned native declaration differs')
    selected_frame = metadata['frames'][element['selectedFrame']]
    if ([selected_frame['width'], selected_frame['height']], selected_frame['frameOffset']) != (
            element['selectedFrameSize'], element['selectedFrameOffsetRaw']):
        raise ValueError('Pinned selected native frame differs')
    runtime = element['runtimeOriginalArt']
    proof_ref = base.ref(ROOT / runtime['provenanceRecord'], runtime['provenanceSha256'])
    proof = json.loads((ROOT / proof_ref['file']).read_bytes())
    if proof != piece or (runtime['file'], runtime['sha256']) != (piece['file'], piece['sha256']):
        raise ValueError('Painting selection and provenance disagree')
    base.ref(ROOT / piece['file'], piece['sha256'])
    unused_metadata_differences = validate_metadata(piece, element, selected_frame,
                                                   tolerate_unused=metadata['frameCount'] > 1 and bool(sequence_entry))
    lineage = {'runtimeArt': runtime, 'artManifest': art_ref, 'provenance': proof_ref}
    pictures, source_pictures, source_frames, checks, alpha_warnings = {}, [], [], [], []
    record = {'elementId': element['elementId'], 'family': element['family'],
              'usedBySourceMapCount': element['usedByMapCount'], 'usedBySourceMaps': element['usedByMaps'],
              'nativePath': native_path, 'sourceSha256': base.sha(original), 'compressedSha256': compressed_sha,
              'sourcePackageEntry': entry, 'sourceStorage': {'packed': True, 'looseArchiveCopy': None},
              'sourceDeclaredCanvas': metadata['declaredCanvas'], 'sourceDeclaredFrameCount': metadata['frameCount'],
              'sourceDirections': metadata['directions'], 'sourceDimgVersion': metadata['version'],
              'mapElemOffsetRaw': element['mapElemOffsetRaw'], 'footprintCells': element['footprintCells'],
              'gridAttr': element['gridAttr'], 'candidateLineage': lineage, 'sourceFrames': source_frames,
              'candidateFrameChecks': checks, 'visualAlphaWarnings': alpha_warnings,
              'artworkWarnings': warnings_in(piece), 'knownSemanticIssues': KNOWN_SEMANTIC_ISSUES.get(element['elementId'], []),
              'geometryAccepted': False, 'accepted': False, 'nativeRuntimeVerified': False,
              'nativeTimingKnown': None, 'bindingStatus': element['familyMappingStatus'],
              'combinedRenderOriginKnown': False, 'installationPlan': BOUNDARY}
    record['sourceIndexEntryEvidence'] = ('exact pinned historical entry plus archive byte verification'
        if 'packageEntry' in element else
        'exact indexed path in pinned archive; original/compressed SHA and full DIMG metadata match binary supplement')
    if 'dimg' in element:
        recorded = element['dimg']
        for key in ('version', 'frameInfoSize', 'frameCount', 'directions', 'declaredCanvas', 'unknownHeaderWordsAt24And28'):
            if recorded[key] != metadata[key]:
                raise ValueError(f'Binary supplement source metadata differs in {key}')
        for before, actual in zip(recorded['frames'], metadata['frames'], strict=True):
            for key, value in before.items():
                if key != 'decodedRgbaSha256' and actual.get(key) != value:
                    raise ValueError(f'Binary supplement native frame differs in {key}')
    record['unusedRepresentativeMetadataDifferences'] = unused_metadata_differences
    record['artworkWarnings'] = sorted(set(record['artworkWarnings']) | set(record['knownSemanticIssues']))
    if unused_metadata_differences:
        record['artworkWarnings'].append('unused-static-representative-metadata-differs; complete-sequence-registration-verified-separately')
    sequence, sequence_frames = None, {}
    if metadata['frameCount'] > 1 and sequence_entry:
        seq_ref = base.ref(ROOT / sequence_entry['manifest'], sequence_entry['manifestSha256'])
        sequence = json.loads((ROOT / seq_ref['file']).read_bytes())
        if (sequence['elementId'], sequence['sourceRawSHA256'], sequence['sourceDeclaredFrameCount'],
                sequence['sourceFrameIndices']) != (element['elementId'], base.sha(original), metadata['frameCount'],
                                                   [f['index'] for f in metadata['frames']]):
            raise ValueError('Full sequence identity or frame positions differ')
        sequence_frames = {f['sourceFrameIndex']: f for f in sequence['frames']}
        if len(sequence_frames) != metadata['frameCount']:
            raise ValueError('Missing or duplicate sequence frame position')
        for key, expected in [('sourceMapElemOffset', element['mapElemOffsetRaw']),
                              ('sourceFootprintCells', element['footprintCells']), ('sourceGridAttr', element['gridAttr'])]:
            if sequence.get(key) != expected:
                raise ValueError(f'Full sequence {key} differs')
        lineage['sequenceManifest'] = seq_ref
        record['artworkWarnings'] = sorted(set(record['artworkWarnings']) | set(warnings_in(sequence)))
    record['candidateRepresentation'] = 'complete-sequence-candidate' if sequence else 'static-single-frame'
    for frame in metadata['frames']:
        index, size = frame['index'], [frame['width'], frame['height']]
        source = None if frame['empty'] else codec.decode_native_frame(original, frame)
        source_pictures.append(source)
        source_frames.append({'sourceFrameIndex': index, 'size': size, 'frameOffsetRaw': frame['frameOffset'],
                              'empty': frame['empty'], 'pixelMode': frame['pixelMode'],
                              'decodedAlpha': base.alpha_stats(source) if source else None,
                              'decodedRgbaSha256': base.sha(source.tobytes()) if source else None})
        if frame['empty']:
            continue
        if frame['pixelMode'] != 3:
            raise ValueError('Map family preflight requires explicit mode3 pixels')
        if metadata['frameCount'] > 1 and not sequence:
            continue
        candidate_meta = piece if not sequence else sequence_frames[index]['exports']['4']
        if sequence:
            seq_frame = sequence_frames[index]
            if (seq_frame['sourceFrameSize'], seq_frame['sourceFrameOffset']) != (size, frame['frameOffset']):
                raise ValueError('Per-state registration differs')
            validate_metadata(seq_frame, element, frame, full_extent=False)
            if candidate_meta.get('exportDensity') != 4:
                raise ValueError('Sequence export density differs')
            validate_metadata(candidate_meta, element, frame, full_extent=False)
        candidate_ref = base.ref(ROOT / candidate_meta['file'], candidate_meta['sha256'])
        with Image.open(ROOT / candidate_ref['file']) as painting:
            if painting.mode != 'RGBA' or list(painting.size) != [v * 4 for v in size]:
                raise ValueError('Candidate must be the complete registered density4 RGBA frame')
            candidate_alpha = base.alpha_stats(painting)
            replacement = painting.convert('RGBa').resize(tuple(size), Image.Resampling.LANCZOS).convert('RGBA')
        if 'alphaExtrema' in candidate_meta and candidate_meta['alphaExtrema'] != candidate_alpha['extrema']:
            raise ValueError('Candidate declared alpha differs')
        pictures[index] = replacement
        checks.append({'sourceFrameIndex': index, 'candidate': {
            **candidate_ref, 'exportDensity': 4,
            'declaredMetadata': {'sourceFrameOffset': frame['frameOffset'], 'sourceMapElemOffset': element['mapElemOffsetRaw']},
            'storedMode': 'RGBA', 'actualPixelSize': [v * 4 for v in size], 'alpha': candidate_alpha,
            'nativeDownsampleAlpha': base.alpha_stats(replacement),
            'nativeDownsampleRgbaSha256': base.sha(replacement.tobytes()), 'failures': []}})
    if metadata['frameCount'] > 1 and not sequence:
        record.update({'technicalPreflightPassed': False,
                       'technicalFailures': ['complete-own-candidate-sequence-missing; one representative painting cannot replace all source states'],
                       'nativeCodecRehearsal': None})
        evidence_files(lineage)
        return record, source_pictures
    output, _, decoded = codec.replace_frames(original, pictures)
    base.unchanged_nonpixel(original, output, metadata['frames'])
    if output == original:
        raise ValueError('Own resource is identical to original')
    decoded_by_index = {f['index']: image for f, image in decoded}
    identical_pairs = []
    for frame in source_frames:
        if frame['empty']:
            continue
        index = frame['sourceFrameIndex']
        source_alpha = frame['decodedAlpha']
        alpha = base.alpha_stats(decoded_by_index[index])
        if (source_alpha['extrema'] == [255, 255]) != (alpha['extrema'] == [255, 255]):
            alpha_warnings.append(f'source-opaque-candidate-transparency-differs-frame-{index}')
        if source_alpha['alpha8BoundingBox'] != alpha['alpha8BoundingBox']:
            alpha_warnings.append(f'source-and-own-visible-alpha-envelope-differ-frame-{index}')
        for previous in source_frames[:index]:
            if (not previous['empty'] and previous['size'] == frame['size']
                    and previous['decodedRgbaSha256'] == frame['decodedRgbaSha256']):
                pair = [previous['sourceFrameIndex'], index]
                identical_pairs.append(pair)
                if decoded_by_index[pair[0]].tobytes() != decoded_by_index[pair[1]].tobytes():
                    raise ValueError('Source identical-pixel aliases lost in own sequence')
    record['nativeCodecRehearsal'] = {'sourceBytes': len(original), 'candidateEncodedBytes': len(output),
                                    'candidateEncodedSha256': base.sha(output), 'nonpixelSourceBytesPreserved': True,
                                    'decodedNonemptyPositions': len(decoded), 'sourceIdenticalFramePairs': identical_pairs}
    record.update({'technicalPreflightPassed': True, 'technicalFailures': []})
    base.lineage(record)
    return record, source_pictures


def contact(pictures, labels):
    columns, cell_w, cell_h = 8, 140, 126
    rows = (len(pictures) + columns - 1) // columns
    result = Image.new('RGBA', (columns * cell_w, rows * cell_h), '#eee9dc')
    draw = ImageDraw.Draw(result)
    for ordinal, (picture, label) in enumerate(zip(pictures, labels, strict=True)):
        x, y = ordinal % columns * cell_w, ordinal // columns * cell_h
        for row in range(0, 104, 8):
            for col in range(0, 136, 8):
                draw.rectangle((x + col, y + row, x + min(col + 7, 135), y + min(row + 7, 103)),
                               fill='#d6d2c7' if (row // 8 + col // 8) % 2 else '#f6f2e8')
        if picture:
            preview = picture.copy()
            preview.thumbnail((130, 100), Image.Resampling.LANCZOS)
            result.alpha_composite(preview, (x + (136 - preview.width) // 2, y + (104 - preview.height) // 2))
        draw.text((x + 3, y + 106), label, fill='#173b34')
    return result.convert('RGB')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    check = parser.parse_args().check
    inputs = [base.ref(PRODUCTION, PRODUCTION_SHA), base.ref(SEQUENCES, SEQUENCES_SHA)]
    production = json.loads(PRODUCTION.read_bytes())
    supplemental = production['binarySupplement']
    inputs.append(base.ref(ROOT / supplemental['referenceIndex'], supplemental['referenceIndexSha256']))
    elements = sorted((e for e in production['elements'] if e['family'] not in EXISTING_FAMILIES), key=lambda e: e['elementId'])
    if len(elements) != 577:
        raise ValueError('Remaining family scope changed')
    art_by_family, pieces_by_family, art_refs = {}, {}, {}
    declared_arts = {r['file']: r['sha256'] for r in production['originalArtManifestInputs']}
    for family in sorted({e['family'] for e in elements}):
        path = ROOT / f'assets/maps/{family}/art.json'
        art_refs[family] = base.ref(path, declared_arts[path.relative_to(ROOT).as_posix()])
        inputs.append(art_refs[family])
        art_by_family[family] = json.loads(path.read_bytes())
        pieces_by_family[family] = {p['elementId']: p for p in art_by_family[family]['pieces']}
    sequences = {r['elementId']: r for r in json.loads(SEQUENCES.read_bytes())['entries']}
    with base.ARCHIVE.open('rb') as stream:
        if hashlib.file_digest(stream, 'sha256').hexdigest() != ARCHIVE_SHA:
            raise ValueError('Pinned ZIP changed')
    package_path = ROOT / '.artifacts/reference-inputs/object.pkg'
    index_path = ROOT / '.artifacts/reference-inputs/object.idx'
    package, index = package_path.read_bytes(), index_path.read_bytes()
    with zipfile.ZipFile(base.ARCHIVE) as archive:
        if (archive.read(base.PREFIX + 'data/object.pkg') != package
                or archive.read(base.PREFIX + 'data/object.idx') != index):
            raise ValueError('Extracted source pair differs from ZIP')
    entries = {e['path'].replace(chr(92), '/').lower(): e
               for e in codec.reader.parse_index(index, len(package))['entries']}
    records, source_images = [], {}
    for element in elements:
        family = element['family']
        record, images = prepare(element, pieces_by_family[family][element['elementId']], art_refs[family],
                                 sequences.get(element['elementId']), package, entries)
        records.append(record)
        source_images[element['elementId']] = images
    converted = [r for r in records if r['technicalPreflightPassed']]
    excluded = [r for r in records if not r['technicalPreflightPassed']]
    if len(converted) != 576 or [r['elementId'] for r in excluded] != [16005]:
        raise ValueError('Expected full-sequence exclusion changed')
    if len({r['nativePath'].lower() for r in records}) != 577:
        raise ValueError('Duplicate native destination')
    plan = {'schemaVersion': 1, 'capturedOn': '2026-11-16', 'scope': 'Registered existing art of the remaining 16 map families',
            'inputs': inputs, 'sourceArchiveSha256': ARCHIVE_SHA, 'sourceIdentity': 'community-patched-client-data',
            'sourceArchiveInput': {**base.ref(base.ARCHIVE), 'byteLength': base.ARCHIVE.stat().st_size},
            'records': records, 'technicalConvertibleElementIds': [r['elementId'] for r in converted],
            'technicalRejectedElementIds': [r['elementId'] for r in excluded],
            'summary': {'definitions': 577, 'convertibleResources': 576,
                        'convertibleFramePositions': sum(r['sourceDeclaredFrameCount'] for r in converted),
                        'singleFrameResources': sum(r['sourceDeclaredFrameCount'] == 1 for r in converted),
                        'completeSequenceResources': sum(r['sourceDeclaredFrameCount'] > 1 for r in converted)},
            'newImageGenerationPerformed': False, 'formalAcceptanceIsNotAFormatGate': True,
            'providedClientMutated': False, 'sourceArchiveExecuted': False, 'sourceTimingVerified': False,
            'nativeRuntimeVerified': False, 'geometryAccepted': False, 'visualAccepted': False,
            'allMapArtComplete': False, 'packageIntegrationBoundary': BOUNDARY}
    base.save_json(PLAN, plan, check)
    sources, resources, candidate_images = [], [], {}
    for record in converted:
        source, resource = base.convert(record, package, entries, check)
        source.pop('conversionPlanRecord')
        source['conversionPlanRecord'] = {'file': PLAN.relative_to(ROOT).as_posix(), 'elementId': record['elementId']}
        source['candidateEvidence'] = {'candidateLineage': record['candidateLineage'],
                                       'verifiedPaintEvidenceFiles': resource['verifiedPaintEvidenceFiles']}
        resource['artworkWarnings'] = record['artworkWarnings']
        resource['knownSemanticIssues'] = record['knownSemanticIssues']
        if resource['knownSemanticIssues']:
            resource['defaultInstallEligible'] = False
            resource['defaultInstallEligibilityVerifiedAfterNativeEncoding'] = False
        resource['usedBySourceMapCount'] = record['usedBySourceMapCount']
        resource['defaultInstallEligibilityIsVisualAcceptance'] = False
        for frame in resource['frames']:
            if frame.get('candidateSequenceFrameRecord') is not None:
                frame['candidateSequenceFrameRecord'] = {'sequenceManifest': record['candidateLineage']['sequenceManifest'],
                                                         'sourceFrameIndex': frame['sourceFrameIndex']}
        sources.append(source)
        resources.append(resource)
        images = []
        for frame in resource['frames']:
            if frame.get('empty'):
                images.append(None)
            else:
                with Image.open(ROOT / frame['file']) as image:
                    images.append(image.convert('RGBA'))
        candidate_images[record['elementId']] = images
    contract_path = HERE / 'source-contract.json'
    base.save_json(contract_path, {'schemaVersion': 1, 'scope': 'Pinned source bytes and recursive own paint lineage',
                    'sourceArchive': plan['sourceArchiveInput'], 'sourceArchiveSha256': ARCHIVE_SHA,
                    'sourceArchiveIdentity': plan['sourceIdentity'], 'sourcePackage': base.ref(package_path),
                    'sourceIndex': base.ref(index_path), 'conversionPlan': base.ref(PLAN), 'items': sources,
                    'excludedUnexportedPlanRecords': excluded, 'sourceArchiveExecuted': False,
                    'providedClientReadOrMutated': False, 'sourceTimingVerified': False,
                    'nativeRuntimeVerified': False, 'geometryAccepted': False, 'visualAccepted': False}, check)
    contacts = []
    for family in sorted(art_refs):
        batch = [r for r in converted if r['family'] == family]
        labels = [f'{r["elementId"]}:{i}' for r in batch for i in range(r['sourceDeclaredFrameCount'])]
        source_contact = HERE / 'contacts' / f'{family}-source.png'
        candidate_contact = HERE / 'contacts' / f'{family}-candidate.png'
        base.save_image(source_contact, contact([image for r in batch for image in source_images[r['elementId']]], labels), check)
        base.save_image(candidate_contact, contact([image for r in batch for image in candidate_images[r['elementId']]], labels), check)
        contacts.append({'family': family, 'sourceContact': base.ref(source_contact), 'candidateContact': base.ref(candidate_contact)})
    defaults = [r for r in resources if r['defaultInstallEligible']]
    alpha_warning_resources = [r for r in resources if r['visualAlphaWarnings']]
    art_warning_resources = [r for r in resources if r['artworkWarnings']]
    evidence = {ref['file']: ref for r in resources for ref in r['verifiedPaintEvidenceFiles']}
    manifest = {'schemaVersion': 1, 'scope': 'Native map family format export with conservative technical install subset',
                'sourceContract': base.ref(contract_path), 'inputManifestsAndSources': [base.ref(PLAN), *inputs],
                'items': resources, 'candidateDefinitionCount': 577, 'convertedNativeResourceCount': len(resources),
                'convertedByFamily': dict(sorted(Counter(r['family'] for r in resources).items())),
                'singleFrameNativeResources': sum(len(r['frames']) == 1 for r in resources),
                'completeSequenceNativeResources': sum(len(r['frames']) > 1 for r in resources),
                'sourceFramePositions': sum(len(r['frames']) for r in resources),
                'decodedNonemptyPositions': sum(not f['empty'] for r in resources for f in r['frames']),
                'defaultInstallElementIds': [r['elementId'] for r in defaults],
                'defaultInstallNativePaths': [r['nativePath'] for r in defaults],
                'defaultInstallResourceCount': len(defaults), 'defaultInstallSourceFramePositions': sum(len(r['frames']) for r in defaults),
                'defaultInstallEligibilityVerifiedAfterNativeEncoding': True,
                'defaultInstallPolicy': 'Only native source/candidate opaque class and alpha>=8 envelope matches, with known semantic issues excluded. This technical eligibility does not accept artwork, seams, geometry, lookup, state meaning, timing or runtime behavior.',
                'visualAlphaWarningResourceCount': len(alpha_warning_resources),
                'visualAlphaWarningResources': [{'elementId': r['elementId'], 'nativePath': r['nativePath'], 'warnings': r['visualAlphaWarnings']} for r in alpha_warning_resources],
                'artworkWarningResourceCount': len(art_warning_resources),
                'artworkWarningResources': [{'elementId': r['elementId'], 'nativePath': r['nativePath'], 'warnings': r['artworkWarnings']} for r in art_warning_resources],
                'knownSemanticIssueResourceCount': sum(bool(r['knownSemanticIssues']) for r in resources),
                'knownSemanticIssueResources': [{'elementId': r['elementId'], 'nativePath': r['nativePath'], 'issues': r['knownSemanticIssues']} for r in resources if r['knownSemanticIssues']],
                'excludedUnexportedElementIds': [r['elementId'] for r in excluded],
                'excludedUnexportedResources': [{'elementId': r['elementId'], 'nativePath': r['nativePath'], 'sourceSha256': r['sourceSha256'], 'technicalFailures': r['technicalFailures']} for r in excluded],
                'verifiedPaintEvidenceFiles': [evidence[key] for key in sorted(evidence)], 'verifiedPaintEvidenceFileCount': len(evidence),
                'contacts': contacts, 'exportDensity': 1, 'sourceCandidateDensity': 4, 'newModelGeneration': False,
                'converterSources': [base.ref(Path(__file__).resolve()), base.ref(ROOT / 'scripts/build-native-map-art.py'),
                                     base.ref(ROOT / 'scripts/native-ui-format.py'), base.ref(ROOT / 'scripts/inspect-reference-dimg.py')],
                'imageProcessingRuntime': {'library': 'Pillow', 'version': PILLOW_VERSION},
                'nativeFrameStructurePreserved': True, 'nonpixelSourceBytesPreserved': True,
                'alphaCropPerformed': False, 'inventoryFitPerformed': False, 'sourceTimingVerified': False,
                'nativeRuntimeVerified': False, 'sourceFrameDurationMs': None, 'combinedRenderOrigin': None,
                'geometryAccepted': False, 'visualAccepted': False, 'accepted': False,
                'installedToClient': False, 'providedClientMutated': False, 'allMapArtComplete': False,
                'packageIntegrationBoundary': BOUNDARY}
    base.save_json(HERE / 'manifest.json', manifest, check)
    alpha_counts = Counter(w.rsplit('-frame-', 1)[0] for r in resources for w in r['visualAlphaWarnings'])
    artwork_counts = Counter(w for r in resources for w in r['artworkWarnings'])
    readme = ('# Remaining native map family candidates\n\n'
              'Existing Daoist chibi paintings are converted here; no new image generation. '
              'Source RGB is reference only. The original ZIP, programs and provided client are not executed or modified.\n\n'
              f'{len(resources)} DIMG resources / {manifest["sourceFramePositions"]} complete source positions exported. '
              f'{len(defaults)} resources / {manifest["defaultInstallSourceFramePositions"]} positions meet the default technical gate. '
              'This gate preserves native opaque class and alpha>=8 envelope and excludes known semantic issues; '
              'it is not visual, geometry, state, lookup, timing or runtime acceptance.\n\n'
              'exploration16005 retains only one representative painting for four source states and is not exported. '
              'No repeated representative frame is substituted. The other 16 sequences preserve every source position '
              'and source identical-pixel frame aliases.\n\n'
              'Known semantic exclusions: treasure10005 source open chest is painted closed; '
              'machine13063 source circular gold top marker is painted as an exposed flame. '
              'The chest also fails the alpha-envelope gate. The marker source role remains unverified.\n\n'
              'box14031 has a stale selectedFrameOffsetRaw=[0,2] in its unused historical representative metadata. '
              'The native source and complete candidate sequence retain frame offsets '
              '[0,19], [0,20], [0,19], [0,17], [0,20]. The old record remains unchanged and the discrepancy is listed in the plan.\n\n'
              'Every item retains native declaration/frame dimensions, ordering, pixel mode, raw offsets, '
              'map element offsets, footprint and grid attributes. Only pixel planes change. Full registered '
              'density4 frames are uniformly downsampled with premultiplied-alpha LANCZOS and encoded to source mode3. '
              'No alpha crop or inventory fitting is performed by this converter.\n\n'
              f'{len(alpha_warning_resources)} resources carry native alpha/envelope warnings and are excluded. '
              f'{len(art_warning_resources)} resources retain artwork warnings. All warning strings, IDs, native paths '
              'and per-frame checks are listed in manifest.json and the conversion plan; none is cleared by export.\n\n'
              'Alpha warning occurrences (per frame):\n\n'
              + ''.join(f'- `{name}`: {count}\n' for name, count in sorted(alpha_counts.items()))
              + '\nRetained artwork warning occurrences (per resource):\n\n'
              + ''.join(f'- `{name}`: {count}\n' for name, count in sorted(artwork_counts.items()))
              + '\nThe contacts directory contains paired source/candidate inspection sheets for all 16 families. '
              'Static inspection is not user acceptance or an in-client test. '
              f'{len(evidence)} declared paint evidence files are recursively hashed, including sourceRecord donors, '
              'cross-family provenance, sequence batches, generation records, prompts and retained style references. '
              'Old absolute reference locations are rebound only to retained copies with the exact recorded SHA. '
              'Actual old model/quality fields remain as recorded; this conversion makes no new generation claim.\n\n'
              'Reproduce using the Pillow-enabled project runtime:\n\n'
              '```powershell\n'
              "& 'C:\\Users\\luyua\\.codex\\runtimes\\agent-sprite-forge\\Scripts\\python.exe' -B scripts/build-native-map-families.py --check\n"
              '```\n\n'
              '`--check` replays source verification, native encoding, PNG pixels and every output byte without writing. '
              'Installation must merge these selected native paths with the existing package, not replace the package '
              'with the pinned original. No original executable or binary archive belongs in public Git.\n')
    save_bytes(HERE / 'README.md', readme.encode('utf-8'), check)
    print(json.dumps({key: manifest[key] for key in ('convertedNativeResourceCount', 'sourceFramePositions',
                     'defaultInstallResourceCount', 'defaultInstallSourceFramePositions',
                     'visualAlphaWarningResourceCount', 'artworkWarningResourceCount', 'knownSemanticIssueResourceCount',
                     'verifiedPaintEvidenceFileCount')}))


if __name__ == '__main__':
    main()
