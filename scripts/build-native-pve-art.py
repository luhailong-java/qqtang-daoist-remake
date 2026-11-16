"""Convert the existing 70 registered PVE paintings to native DIMG candidates.

Only format/alpha gates are asserted. Region classification, resampled contours,
texture joins, lookup, timing and in-client visual acceptance remain unverified.
The source archive and provided client are never executed or modified here.
"""
import argparse
from collections import Counter
import hashlib
from importlib import util
import json
from pathlib import Path
import zipfile

from PIL import Image, ImageDraw, __version__ as PILLOW_VERSION

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / 'assets/native-client-maps/pve-v1'
PLAN = ROOT / 'docs/native-map-pve-conversion-plan-20261115.json'
PRODUCTION = ROOT / 'assets/maps/production-index.json'
ART = ROOT / 'assets/maps/pve/art.json'
PRODUCTION_SHA = 'b13b26b3ad21a4ce4d30e84806a3adadb0f1cd9278f207f7b81ce432ffe8709f'
ART_SHA = '63eed1a8cae5a1308a8f4240c6632aed28c973077977d931cc4cfeaedddc0f05'
ARCHIVE_SHA = 'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7'
WARNINGS = ['source-region-classification-not-visually-accepted',
            'original-alpha-resolution-resampled-not-native-HD-contour',
            'texture-joins-not-yet-verified']
MATERIAL_REVIEW_IDS = set(range(18217, 18229))
MATERIAL_REVIEW_ISSUE = 'source-brick-object-classified-as-blue-slate-ground'
BOUNDARY = ('Merge these native-path replacements with all current UI/head/map replacements. '
            'Never overwrite the installed package/index with the pinned original pair. '
            'Verify every unrelated index entry and resource remains intact.')
spec = util.spec_from_file_location('pve_map_base', ROOT / 'scripts/build-native-map-art.py')
base = util.module_from_spec(spec)
spec.loader.exec_module(base)
codec = base.codec
base.HERE = HERE


def bounded_save(path, content, check):
    """Allow writes only to this new batch and its specific conversion plan."""
    destination = path.resolve()
    if destination != PLAN.resolve() and HERE.resolve() not in destination.parents:
        raise ValueError(f'Output escaped this batch: {path}')
    for parent in (path, *path.parents):
        if parent == ROOT.parent:
            break
        if parent.exists() and (parent.is_symlink() or parent.is_junction()):
            raise ValueError(f'Output traverses a link: {parent}')
    if check:
        if path.read_bytes() != content:
            raise ValueError(f'PVE byte replay differs: {path}')
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)


base.save_bytes = bounded_save


def alpha_matches(left, right):
    return ((left['extrema'] == [255, 255]) == (right['extrema'] == [255, 255])
            and left['alpha8BoundingBox'] == right['alpha8BoundingBox'])


def prepare_record(element, piece, package, entries):
    native_path = element['candidatePath'].replace(chr(92), '/')
    entry = entries[native_path.lower()]
    if entry != element['packageEntry']:
        raise ValueError('PVE source index entry differs from pinned inventory')
    original, compressed_sha = codec.reader.unpack_resource(package, entry)
    if (base.sha(original), compressed_sha, len(original)) != (
            element['dimgSha256'], element['compressedStreamSha256'], element['dimgByteLength']):
        raise ValueError('PVE source hash or byte count differs')
    metadata, _ = codec.reader.inspect_dimg(original, metadata_only=True)
    if (not metadata['strictDeclaredStructureAccepted'] or metadata['trailingByteLength']
            or metadata['version'] != 65536 or metadata['frameCount'] != 1 or metadata['directions'] != 1):
        raise ValueError('PVE scope requires one strict version65536 DIMG frame')
    if (metadata['declaredCanvas'], metadata['version'], metadata['frameCount'], metadata['directions']) != (
            element['declaredCanvasRaw'], element['dimgVersion'], element['dimgFrameCount'], element['dimgDirections']):
        raise ValueError('Pinned PVE declaration differs')
    native = metadata['frames'][0]
    size = [native['width'], native['height']]
    if (native['empty'] or native['pixelMode'] != 3 or native['frameOffset'] != [0, 0]
            or size != element['selectedFrameSize'] or native['frameOffset'] != element['selectedFrameOffsetRaw']
            or element['selectedFrame'] != 0):
        raise ValueError('PVE frame dimensions, pixel mode or raw registration differs')
    source_picture = codec.decode_native_frame(original, native)
    if base.sha(source_picture.tobytes()) != element['decodedRgbaSha256']:
        raise ValueError('Pinned PVE source decoded RGBA differs')
    source_alpha = base.alpha_stats(source_picture)
    paint_ref = base.ref(ROOT / piece['file'], piece['sha256'])
    runtime = element['runtimeOriginalArt']
    proof_ref = base.ref(ROOT / runtime['provenanceRecord'], runtime['provenanceSha256'])
    proof = json.loads((ROOT / proof_ref['file']).read_bytes())
    if proof != piece:
        raise ValueError('PVE art manifest and piece provenance disagree')
    if (runtime['file'], runtime['sha256'], runtime['artManifest']) != (
            paint_ref['file'], paint_ref['sha256'], ART.relative_to(ROOT).as_posix()):
        raise ValueError('PVE production lineage differs from selected painting')
    if (piece['elementId'], piece['worldFrameWidth'], piece['worldFrameHeight'], piece['exportDensity'],
            piece['sourceFootprintCells'], piece['sourceMapElemOffset']) != (
            element['elementId'], *size, 4, element['footprintCells'], element['mapElemOffsetRaw']):
        raise ValueError('PVE logical extent, footprint or map element offset differs')
    warnings = piece.get('warnings', [])
    if warnings not in ([], WARNINGS):
        raise ValueError('PVE artwork warnings changed')
    with Image.open(ROOT / piece['file']) as image:
        if image.mode != 'RGBA' or list(image.size) != [value * 4 for value in size] or list(image.size) != [piece['width'], piece['height']]:
            raise ValueError('PVE candidate must be the complete registered density4 RGBA frame')
        candidate_alpha = base.alpha_stats(image)
        replacement = image.convert('RGBa').resize(tuple(size), Image.Resampling.LANCZOS).convert('RGBA')
    if 'alphaExtrema' in piece and candidate_alpha['extrema'] != piece['alphaExtrema']:
        raise ValueError('PVE candidate alpha differs from art metadata')
    downsample_alpha = base.alpha_stats(replacement)
    output, _, decoded = codec.replace_frames(original, {0: replacement})
    base.unchanged_nonpixel(original, output, metadata['frames'])
    decoded_alpha = base.alpha_stats(decoded[0][1])
    if not alpha_matches(source_alpha, decoded_alpha):
        raise ValueError('Native encoded PVE alpha class or alpha>=8 envelope differs from source')
    if output == original:
        raise ValueError('Own PVE replacement is identical to original bytes')
    source_frame = {'sourceFrameIndex': 0, 'size': size, 'frameOffsetRaw': native['frameOffset'],
                    'empty': False, 'pixelMode': native['pixelMode'], 'decodedAlpha': source_alpha,
                    'decodedRgbaSha256': base.sha(source_picture.tobytes())}
    candidate = {**paint_ref, 'exportDensity': 4,
                 'declaredMetadata': {'worldFrameWidth': size[0], 'worldFrameHeight': size[1],
                                      'sourceFrameOffset': native['frameOffset'],
                                      'sourceMapElemOffset': piece['sourceMapElemOffset']},
                 'storedMode': 'RGBA', 'actualPixelSize': [v * 4 for v in size],
                 'alpha': candidate_alpha, 'nativeDownsampleAlpha': downsample_alpha,
                 'nativeDownsampleRgbaSha256': base.sha(replacement.tobytes()), 'failures': []}
    record = {'elementId': element['elementId'], 'family': 'pve',
              'usedBySourceMapCount': element['usedByMapCount'], 'usedBySourceMaps': element['usedByMaps'],
              'nativePath': native_path, 'sourceSha256': base.sha(original), 'compressedSha256': compressed_sha,
              'sourcePackageEntry': entry, 'sourceStorage': {'packed': True, 'looseArchiveCopy': None},
              'sourceDeclaredCanvas': metadata['declaredCanvas'], 'sourceDeclaredFrameCount': 1,
              'sourceDirections': 1, 'sourceDimgVersion': 65536, 'sourceFrames': [source_frame],
              'mapElemOffsetRaw': element['mapElemOffsetRaw'], 'footprintCells': element['footprintCells'],
              'gridAttr': element['gridAttr'], 'candidateRepresentation': 'static-single-frame',
              'candidateLineage': {'runtimeArt': runtime, 'artManifest': base.ref(ART, ART_SHA), 'provenance': proof_ref},
              'candidateFrameChecks': [{'sourceFrameIndex': 0, 'candidate': candidate}],
              'nativeCodecRehearsal': {'sourceBytes': len(original), 'candidateEncodedBytes': len(output),
                                       'candidateEncodedSha256': base.sha(output), 'nonpixelSourceBytesPreserved': True,
                                       'decodedNonemptyPositions': 1, 'sourceIdenticalFramePairs': []},
              'technicalPreflightPassed': True, 'technicalFailures': [], 'visualAlphaWarnings': [],
              'artworkWarnings': warnings, 'geometryAccepted': False, 'visualAccepted': False, 'accepted': False,
              'nativeRuntimeVerified': False, 'nativeTimingKnown': None,
              'bindingStatus': element['familyMappingStatus'], 'combinedRenderOriginKnown': False,
              'installationPlan': BOUNDARY}
    if piece['operation']['type'] == 'explicit-existing-paint-visible-alias-reuse':
        if piece['operation']['identicalSourceVisualGroup'] != element['visualGroupId']:
            raise ValueError('PVE reused paint no longer refers to identical source geometry')
        source_proof = ROOT / piece['derivedFrom']['sourceRecord']
        record['candidateLineage']['reusedSourcePaintLineage'] = {'provenance': base.ref(source_proof)}
    base.lineage(record)  # Resolve and hash the complete declared paint provenance before writing anything.
    return record, source_picture


def contact(pictures, records):
    sheet = Image.new('RGBA', (1400, 882), '#eee9dc')
    draw = ImageDraw.Draw(sheet)
    for ordinal, (picture, record) in enumerate(zip(pictures, records, strict=True)):
        x, y = ordinal % 10 * 140, ordinal // 10 * 126
        for row in range(0, 104, 8):
            for col in range(0, 136, 8):
                draw.rectangle((x + col, y + row, x + min(col + 7, 135), y + min(row + 7, 103)),
                               fill='#d6d2c7' if (row // 8 + col // 8) % 2 else '#f6f2e8')
        preview = picture.copy()
        preview.thumbnail((130, 100), Image.Resampling.LANCZOS)
        sheet.alpha_composite(preview, (x + (136 - preview.width) // 2, y + (104 - preview.height) // 2))
        draw.text((x + 4, y + 106), str(record['elementId']), fill='#173b34')
    return sheet.convert('RGB')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Replay outputs without writing any file')
    check = parser.parse_args().check
    inputs = [base.ref(PRODUCTION, PRODUCTION_SHA), base.ref(ART, ART_SHA)]
    production = json.loads(PRODUCTION.read_bytes())
    art = json.loads(ART.read_bytes())
    elements = sorted((e for e in production['elements'] if e['family'] == 'pve'), key=lambda e: e['elementId'])
    pieces = {p['elementId']: p for p in art['pieces']}
    if len(elements) != 70 or len(pieces) != 70 or set(pieces) != {e['elementId'] for e in elements}:
        raise ValueError('Pinned PVE70 scope changed')
    archive_path = base.ARCHIVE
    with archive_path.open('rb') as stream:
        if hashlib.file_digest(stream, 'sha256').hexdigest() != ARCHIVE_SHA:
            raise ValueError('Pinned client ZIP changed')
    package_path = ROOT / '.artifacts/reference-inputs/object.pkg'
    index_path = ROOT / '.artifacts/reference-inputs/object.idx'
    package, index = package_path.read_bytes(), index_path.read_bytes()
    with zipfile.ZipFile(archive_path) as archive:
        if (archive.read(base.PREFIX + 'data/object.pkg') != package
                or archive.read(base.PREFIX + 'data/object.idx') != index):
            raise ValueError('Extracted reference package/index differs from pinned ZIP')
    entries = {e['path'].replace(chr(92), '/').lower(): e
               for e in codec.reader.parse_index(index, len(package))['entries']}
    production_by_id = {e['elementId']: e for e in production['elements']}
    records, originals = [], []
    for element in elements:
        piece = pieces[element['elementId']]
        if piece['operation']['type'] == 'explicit-existing-paint-visible-alias-reuse':
            reused = production_by_id[piece['operation']['sourceElementId']]
            for key in ('visualGroupId', 'decodedRgbaSha256', 'selectedFrameSize', 'selectedFrameOffsetRaw'):
                if reused[key] != element[key]:
                    raise ValueError(f'Reused source visual alias differs in {key}')
        record, picture = prepare_record(element, piece, package, entries)
        records.append(record)
        originals.append(picture)
    if len({r['nativePath'].lower() for r in records}) != 70:
        raise ValueError('Duplicate PVE destination')
    warning_counts = dict(Counter(w for r in records for w in r['artworkWarnings']))
    if warning_counts != {w: 65 for w in WARNINGS}:
        raise ValueError('Expected 65 PVE paintings with all three retained art warnings')
    opaque = sum(r['sourceFrames'][0]['decodedAlpha']['extrema'] == [255, 255] for r in records)
    encoded_bytes = sum(r['nativeCodecRehearsal']['candidateEncodedBytes'] for r in records)
    if (opaque, encoded_bytes) != (61, 1510466):
        raise ValueError('PVE opacity/byte partition changed')
    plan = {'schemaVersion': 1, 'capturedOn': '2026-11-15', 'scope': 'PVE70 registered painting to native DIMG conversion plan',
            'inputs': inputs, 'sourceArchiveSha256': ARCHIVE_SHA,
            'sourceIdentity': 'community-patched-client-data',
            'sourceArchiveInput': {**base.ref(archive_path), 'byteLength': archive_path.stat().st_size},
            'technicalConvertibleElementIds': [r['elementId'] for r in records], 'technicalRejectedElementIds': [],
            'summary': {'resources': 70, 'positions': 70, 'sourceOpaqueResources': opaque,
                        'sourceTransparentResources': 70 - opaque, 'encodedBytes': encoded_bytes,
                        'artworkWarningResourceCount': 65, 'artworkWarningCounts': warning_counts},
            'records': records, 'formalAcceptanceIsNotAFormatGate': True, 'newImageGenerationPerformed': False,
            'providedClientMutated': False, 'sourceArchiveExecuted': False, 'nativeRuntimeVerified': False,
            'geometryAccepted': False, 'visualAccepted': False, 'accepted': False,
            'packageIntegrationBoundary': BOUNDARY}
    base.save_json(PLAN, plan, check)
    sources, resources, decoded_pictures = [], [], []
    for record in records:
        source, resource = base.convert(record, package, entries, check)
        resource['artworkWarnings'] = record['artworkWarnings']
        resource['usedBySourceMapCount'] = record['usedBySourceMapCount']
        resource['defaultInstallPolicyIncludesUnacceptedArtworkWarnings'] = True
        resource['knownMaterialClassificationIssues'] = (
            [MATERIAL_REVIEW_ISSUE] if record['elementId'] in MATERIAL_REVIEW_IDS else [])
        if resource['knownMaterialClassificationIssues']:
            resource['defaultInstallEligible'] = False
            resource['defaultInstallEligibilityVerifiedAfterNativeEncoding'] = False
        if not resource['nativeDecodedAlphaClassAndEnvelopeMatchSource']:
            raise ValueError('Encoded PVE alpha validation failed')
        sources.append(source)
        resources.append(resource)
        with Image.open(ROOT / resource['frames'][0]['file']) as picture:
            decoded_pictures.append(picture.convert('RGBA'))
    evidence = {ref['file']: ref for r in resources for ref in r['verifiedPaintEvidenceFiles']}
    # Includes the reused mine4028 provenance and its original painted sheet;
    # a shallow traversal of the PVE reuse record omits those two inputs.
    if len(evidence) != 213:
        raise ValueError(f'Expected 213 PVE declared paint evidence files, got {len(evidence)}')
    contract_path = HERE / 'source-contract.json'
    base.save_json(contract_path, {'schemaVersion': 1, 'scope': 'Pinned original PVE70 containers and own paint lineage',
                    'sourceArchive': plan['sourceArchiveInput'], 'sourceArchiveIdentity': plan['sourceIdentity'],
                    'sourceArchiveSha256': ARCHIVE_SHA, 'sourcePackage': base.ref(package_path),
                    'sourceIndex': base.ref(index_path), 'conversionPlan': base.ref(PLAN), 'items': sources,
                    'excludedUnexportedPlanRecords': [], 'sourceTimingVerified': False,
                    'nativeRuntimeVerified': False, 'visualAccepted': False, 'providedClientReadOrMutated': False,
                    'sourceArchiveExecuted': False}, check)
    source_contact = HERE / 'source-contact.png'
    candidate_contact = HERE / 'candidate-contact.png'
    base.save_image(source_contact, contact(originals, records), check)
    base.save_image(candidate_contact, contact(decoded_pictures, records), check)
    defaults = [r for r in resources if r['defaultInstallEligible']]
    if len(defaults) != 58:
        raise ValueError('PVE material-review exclusion scope changed')
    manifest = {'schemaVersion': 1, 'scope': 'PVE70 native format export; artwork and in-client acceptance pending',
                'sourceContract': base.ref(contract_path), 'inputManifestsAndSources': [base.ref(PLAN), *inputs],
                'items': resources, 'candidateDefinitionCount': 70, 'convertedNativeResourceCount': 70,
                'convertedByFamily': {'pve': 70}, 'singleFrameNativeResources': 70, 'completeSequenceNativeResources': 0,
                'sourceFramePositions': 70, 'decodedNonemptyPositions': 70,
                'defaultInstallElementIds': [r['elementId'] for r in defaults],
                'defaultInstallNativePaths': [r['nativePath'] for r in defaults],
                'defaultInstallResourceCount': len(defaults), 'defaultInstallSourceFramePositions': len(defaults),
                'defaultInstallEligibilityVerifiedAfterNativeEncoding': True,
                'defaultInstallPolicy': 'Source/encoded-candidate alpha class and alpha>=8 envelope must match. Excludes 12 known brick-to-slate material misclassifications (18217-18228). Remaining artworkWarnings stay pending; no visual, geometry, lookup, timing or runtime acceptance implied.',
                'materialReviewExcludedElementIds': sorted(MATERIAL_REVIEW_IDS),
                'materialReviewIssue': MATERIAL_REVIEW_ISSUE,
                'visualAlphaWarningResourceCount': 0, 'sourceOpaqueCandidateTransparentWarningResourceCount': 0,
                'sourceVisibleAlphaEnvelopeWarningResourceCount': 0, 'visualAlphaWarningResources': [],
                'artworkWarningResourceCount': 65, 'artworkWarningCounts': warning_counts,
                'artworkWarningResources': [{'elementId': r['elementId'], 'nativePath': r['nativePath'],
                                            'warnings': r['artworkWarnings']} for r in resources if r['artworkWarnings']],
                'verifiedPaintEvidenceFiles': [evidence[key] for key in sorted(evidence)],
                'verifiedPaintEvidenceFileCount': len(evidence),
                'excludedUnexportedElementIds': [], 'excludedUnexportedResources': [],
                'exportDensity': 1, 'sourceCandidateDensity': 4, 'newModelGeneration': False,
                'converterSources': [base.ref(Path(__file__).resolve()), base.ref(ROOT / 'scripts/build-native-map-art.py'),
                                     base.ref(ROOT / 'scripts/native-ui-format.py'), base.ref(ROOT / 'scripts/inspect-reference-dimg.py')],
                'imageProcessingRuntime': {'library': 'Pillow', 'version': PILLOW_VERSION},
                'sourceContact': base.ref(source_contact), 'candidateContact': base.ref(candidate_contact),
                'nativeFrameStructurePreserved': True, 'nonpixelSourceBytesPreserved': True,
                'alphaCropPerformed': False, 'inventoryFitPerformed': False, 'formalAcceptanceIsNotAFormatGate': True,
                'allConvertedResourcesPacked': True, 'sourceTimingVerified': False, 'nativeRuntimeVerified': False,
                'sourceFrameDurationMs': None, 'combinedRenderOrigin': None, 'geometryAccepted': False,
                'visualAccepted': False, 'accepted': False, 'installedToClient': False, 'nativeFilesWritten': True,
                'providedClientMutated': False, 'existingUiPackageMutated': False,
                'packageIntegrationBoundary': BOUNDARY, 'allMapArtComplete': False}
    base.save_json(HERE / 'manifest.json', manifest, check)
    print(json.dumps({'nativeResources': 70, 'sourcePositions': 70, 'sourceOpaque': opaque,
                      'sourceTransparent': 70 - opaque, 'nativeEncodedBytes': encoded_bytes,
                      'nativeAlphaClassAndEnvelopeMatch': 70, 'artworkWarningResources': 65,
                      'defaultInstallResources': len(defaults), 'materialReviewExcludedResources': len(MATERIAL_REVIEW_IDS),
                      'artworkWarningCounts': warning_counts, 'verifiedPaintEvidenceFiles': len(evidence),
                      'manifest': base.ref(HERE / 'manifest.json'), 'sourceContract': base.ref(contract_path),
                      'plan': base.ref(PLAN), 'pixelReplay': check, 'installed': False}))


if __name__ == '__main__':
    main()
