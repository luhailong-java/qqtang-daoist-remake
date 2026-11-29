"""Encode fifteen complete existing head-world sets without changing their paintings.

This exporter preserves registered full frames and original source positions.
It does not invent timing, attachment, layers or visual acceptance.
"""
import argparse
import copy
import io as bytes_io
import json
from importlib import util
from pathlib import Path
import zlib
import zipfile

from PIL import Image, __version__ as PILLOW_VERSION

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / 'assets/native-client-heads/world-extra-v1'
WORLD = ROOT / 'assets/items/head-adornments/world-art.json'
WORLD_SHA = '8ca329ea202217bf210841afe89266a5110f9b3e5c2caf68dac0d9f18235216e'
IDS = (42, 44, 54, 138, 236, 1246, 1248, 1296, 1311, 1312, 1354, 1368, 1369, 1538, 1539)
ARCHIVE = ROOT / '.artifacts/reference-inputs/QQTang-Local-v1.3.4.zip'
ARCHIVE_SHA = 'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7'
PREFIX = 'QQTang-Local/runtime/client-patched/'


def module(name, filename):
    spec = util.spec_from_file_location(name, ROOT / filename)
    result = util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


base = module('extra_head_existing_converter', 'scripts/build-native-head-world-art.py')
maps = module('extra_head_evidence_helpers', 'scripts/build-native-map-art.py')
codec = base.codec
base.HERE = HERE


def save(path, content, check):
    if not path.resolve().is_relative_to(HERE.resolve()):
        raise ValueError('Extra head output escaped its isolated batch')
    for component in (path, *path.parents):
        if component == ROOT.parent:
            break
        if component.exists() and (component.is_symlink() or
                getattr(component.stat(), 'st_file_attributes', 0) & 0x400):
            raise ValueError('Extra head output traverses a reparse point')
    if check:
        if path.read_bytes() != content:
            raise ValueError(f'Extra head byte replay differs: {path}')
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)


def save_json(path, value, check):
    save(path, (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode(), check)


def save_image(path, picture, check):
    stream = bytes_io.BytesIO()
    picture.save(stream, format='PNG', optimize=True)
    save(path, stream.getvalue(), check)
    with Image.open(path) as actual:
        if (actual.mode, actual.size, actual.tobytes()) != (picture.mode, picture.size, picture.tobytes()):
            raise ValueError('Extra head PNG decoded pixels differ')


# Reuse conversion arithmetic and contact layout, with writes bounded to this batch.
base.io.save_bytes = save
base.io.save_json = save_json
base.io.save_image = save_image


def preflight(item, source_contract, original):
    if base.io.sha(original) != item['sourceSha256'] or item['sourceSha256'] != source_contract['sourceSha256']:
        raise ValueError('Extra head source identity differs from its registered contract')
    metadata, _ = codec.reader.inspect_dimg(original, metadata_only=True)
    if not metadata['strictDeclaredStructureAccepted'] or metadata['trailingByteLength'] or metadata['version'] != 65536:
        raise ValueError('Extra head requires a complete strict version65536 native container')
    if (metadata['declaredCanvas'], metadata['frameCount'], metadata['directions'], metadata['unknownHeaderWordsAt24And28']) != (
            item['sourceDeclaredCanvas'], item['sourceFrameCount'], item['directions'], item['sourceHeaderUnknownWordsAt24And28']):
        raise ValueError('Registered head declaration or opaque header changed')
    frame_map = {frame['sourceFrameIndex']: frame for frame in item['frames']}
    indices = [frame['index'] for frame in metadata['frames']]
    if len(frame_map) != len(item['frames']) or list(frame_map) != item['sourceFrameOrder'] or item['sourceFrameOrder'] != indices:
        raise ValueError('Missing, duplicate or reordered original head positions')
    if not item.get('sourceDeclaredFrameCoverageComplete') or item['candidateFrameCoverage'] != metadata['frameCount']:
        raise ValueError('Extra head candidate does not declare every source position')
    originals = source_contract['sourceDimg']
    if (originals['frameCount'], originals['directions'], originals['declaredCanvas']) != (
            metadata['frameCount'], metadata['directions'], metadata['declaredCanvas']):
        raise ValueError('Original head source contract has different framing')
    for old, current in zip(originals['frames'], metadata['frames'], strict=True):
        for key in ('index', 'frameOffset', 'width', 'height', 'pixelMode', 'empty', 'encodedPixelSha256'):
            if old.get(key) != current.get(key):
                raise ValueError(f'Original head frame metadata changed: {key}')
    evidence = []
    for native in metadata['frames']:
        art = frame_map[native['index']]
        if native['empty']:
            if not art.get('empty', False):
                raise ValueError('A structural empty source position has painted content')
            continue
        if native['pixelMode'] != 3 or art.get('empty', False):
            raise ValueError('Extra head frame pixel mode or empty state changed')
        base.checked(ROOT / art['file'], art['sha256'])
        if (art['exportDensity'], art['logicalFrameSize'], art['frameOffsetRaw'], art['frameOffsetPxAtDensity4']) != (
                4, [native['width'], native['height']], native['frameOffset'], [value * 4 for value in native['frameOffset']]):
            raise ValueError('Extra head registered frame geometry changed')
        with Image.open(ROOT / art['file']) as picture:
            if picture.mode != 'RGBA' or picture.size != (native['width'] * 4, native['height'] * 4):
                raise ValueError('Head candidate is not a complete density4 RGBA frame')
            if picture.getchannel('A').getextrema()[0] != 0 or picture.getchannel('A').getextrema()[1] < 8:
                raise ValueError('Head candidate is blank or has no genuine transparent alpha')
        proof_ref = art.get('provenanceRecord')
        if proof_ref is None:
            # Older42/54 records have the complete existing sidecar but omit its pointer.
            proof_ref = base.io.ref(ROOT / (art['file'] + '.provenance.json'))
            art['provenanceRecord'] = proof_ref
        proof_path = ROOT / (proof_ref if isinstance(proof_ref, str) else proof_ref['file'])
        if isinstance(proof_ref, dict):
            base.checked(proof_path, proof_ref['sha256'])
        proof = json.loads(proof_path.read_bytes())
        if (proof['file'], proof['sha256'], proof['width'], proof['height']) != (
                art['file'], art['sha256'], art['width'], art['height']):
            raise ValueError('Extra head painted-frame provenance disagrees')
        alias = art.get('rasterAliasOfSourceFrameIndex')
        if alias is not None:
            representative = metadata['frames'][alias]
            if any(native[key] != representative[key] for key in ('width', 'height', 'pixelMode', 'encodedPixelSha256')):
                raise ValueError('Head raster alias has different original source pixels')
        evidence.extend(maps.evidence_files({'provenanceRecord': base.io.ref(proof_path), 'paintedFrameProvenance': proof,
                                            'generationRecord': base.io.ref(ROOT / art['derivedFrom']['generationRecord']),
                                            'sourceFrame': art}))
    return metadata, {entry['file']: entry for entry in evidence}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    check = parser.parse_args().check
    base.checked(WORLD, WORLD_SHA)
    with ARCHIVE.open('rb') as stream:
        if base.io.hashlib.file_digest(stream, 'sha256').hexdigest() != ARCHIVE_SHA:
            raise ValueError('Pinned source archive differs')
    all_items = json.loads(WORLD.read_bytes())['items']
    selected = {item['itemId']: copy.deepcopy(item) for item in all_items if item['itemId'] in IDS}
    if set(selected) != set(IDS):
        raise ValueError('Extra head batch scope changed')
    catalog = {item['item_id']: item for item in json.loads(base.CATALOG.read_bytes())['items']}
    sources, resources, inputs, cache, evidence = [], [], [base.io.ref(WORLD)], {}, {}
    with zipfile.ZipFile(ARCHIVE) as archive:
        package = archive.read(PREFIX + 'data/object.pkg')
        index = archive.read(PREFIX + 'data/object.idx')
        if (base.io.sha(package), base.io.sha(index)) != (
                base.io.sha((ROOT / '.artifacts/reference-inputs/object.pkg').read_bytes()),
                base.io.sha((ROOT / '.artifacts/reference-inputs/object.idx').read_bytes())):
            raise ValueError('Original package baseline differs from its fixed archive')
        packed = {entry['path'].replace('\\', '/').casefold()
                  for entry in codec.reader.parse_index(index, len(package))['entries']}
        for ident in IDS:
            item = selected[ident]
            item.setdefault('projectDisplayName', catalog[ident]['name'])
            contract_path = ROOT / item['sourceContract']
            source_contract = json.loads(contract_path.read_bytes())
            inputs.append(base.io.ref(contract_path))
            paths = [next(path for path in catalog[ident]['installed_files'] if path.endswith('_' + state + '.img'))
                     for state in ('stand', 'walk')]
            originals = [archive.read(PREFIX + path) for path in paths]
            if originals[0] != originals[1] or not item['sourceStandWalkByteIdentical'] or not source_contract['standWalkByteIdentical']:
                raise ValueError('Source head stand/walk byte alias is not proven')
            states = []
            for path, original in zip(paths, originals, strict=True):
                if path.casefold() in packed or PREFIX + path not in source_contract['sourceMembers'].values():
                    raise ValueError('Selected head source storage or path differs from its contract')
                metadata, item_evidence = preflight(item, source_contract, original)
                evidence.update(item_evidence)
                source, resource = base.convert_state(archive, path, item, source_contract, check, cache)
                output = (ROOT / resource['file']).read_bytes()
                maps.unchanged_nonpixel(original, output, metadata['frames'])
                if output == original or zlib.decompress(zlib.compress(output)) != output:
                    raise ValueError('Extra head replacement identity or compression invalid')
                output_metadata, _ = codec.reader.inspect_dimg(output, metadata_only=True)
                by_index = {frame['sourceFrameIndex']: frame for frame in item['frames']}
                for frame in resource['frames']:
                    native = metadata['frames'][frame['index']]
                    frame['sourceEncodedPixelSha256'] = native.get('encodedPixelSha256')
                    frame['encodedPixelSha256'] = output_metadata['frames'][frame['index']].get('encodedPixelSha256')
                    frame['paintedCandidateWarnings'] = by_index[frame['index']].get('warnings', [])
                    frame['paintedCandidateQa'] = by_index[frame['index']].get('qa')
                resource.update({'verifiedPaintEvidenceFiles': list(item_evidence.values()),
                                 'sourceFrameOrder': item['sourceFrameOrder'], 'standWalkSourceByteIdentical': True,
                                 'technicalFormatVerified': True, 'nonpixelSourceBytesPreserved': True,
                                 'nativeEncodedRoundTripVerified': True, 'packageCompressionRoundTripVerified': True,
                                 'alphaCropPerformed': False, 'inventoryFitPerformed': False,
                                 'originalTimingVerified': False, 'originalMountsVerified': False,
                                 'paintedCandidateWarnings': sorted(set(w for frame in item['frames'] for w in frame.get('warnings', [])))})
                if ident in (138, 1539):
                    resource['historicalStaticApprovalScope'] = {
                        'reference': base.io.ref(ROOT / 'docs/ART_DELIVERY_20261111.md'),
                        'scope': 'Only previously specified density4 PNG SHA/static frames; no native1x output, timing, attachment or whole-game acceptance implied.',
                        'nativeOutputUserAccepted': False}
                sources.append(source)
                resources.append(resource)
                states.append(resource)
            if states[0]['sha256'] != states[1]['sha256']:
                raise ValueError('Identical head source states produced different own native bytes')
    if (len(resources), sum(len(item['frames']) for item in resources)) != (30, 636):
        raise ValueError('Extra head resource or original position count changed')
    contract_path = HERE / 'source-contract.json'
    save_json(contract_path, {'schemaVersion': 1, 'sourceArchiveSha256': ARCHIVE_SHA,
                             'catalog': base.io.ref(base.CATALOG), 'worldArtManifest': base.io.ref(WORLD),
                             'items': sources, 'sourceProgramsExecuted': False}, check)
    result = {'schemaVersion': 1, 'scope': 'Fifteen complete registered original head-world stand/walk candidate sets',
              'sourceContract': base.io.ref(contract_path), 'inputManifestsAndContracts': inputs, 'items': resources,
              'convertedItemCount': len(IDS), 'itemIds': list(IDS), 'convertedNativeResourceCount': len(resources),
              'sourceFramePositions': 636, 'decodedNonemptyPositions': sum(not f['empty'] for r in resources for f in r['frames']),
              'uniqueNativeRasters': len(cache), 'exportDensity': 1, 'sourceCandidateDensity': 4,
              'verifiedPaintEvidenceFiles': [evidence[key] for key in sorted(evidence)],
              'verifiedPaintEvidenceFileCount': len(evidence), 'imageProcessingRuntime': {'Pillow': PILLOW_VERSION},
              'converterSources': [base.io.ref(Path(__file__).resolve()), base.io.ref(ROOT / 'scripts/build-native-head-world-art.py'),
                                   base.io.ref(ROOT / 'scripts/build-native-inventory-art.py'), base.io.ref(ROOT / 'scripts/build-native-map-art.py'),
                                   base.io.ref(ROOT / 'scripts/native-ui-format.py')],
              'newModelGeneration': False, 'nativeBuildInvokesImageModel': False,
              'nativeFrameStructurePreserved': True, 'nonpixelSourceBytesPreserved': True,
              'alphaCropPerformed': False, 'inventoryFitPerformed': False,
              'sourceFrameDurationMs': None, 'nativeHeadAttachment': None,
              'originalTimingVerified': False, 'originalMountsVerified': False,
              'visualAccepted': False, 'nativeRuntimeVerified': False, 'installedToClient': False,
              'providedClientMutated': False, 'allHeadArtComplete': False,
              'preview': base.preview(resources, check)}
    save_json(HERE / 'manifest.json', result, check)
    print(json.dumps({'items': len(IDS), 'nativeResources': 30, 'sourcePositions': 636,
                      'decodedNonemptyPositions': result['decodedNonemptyPositions'], 'uniqueNativeRasters': len(cache),
                      'verifiedPaintEvidenceFiles': len(evidence), 'pixelReplay': check,
                      'providedClientMutated': False}, ensure_ascii=False))


if __name__ == '__main__':
    main()
