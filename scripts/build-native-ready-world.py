"""Convert complete existing own-painted world/state sequences without inventing bindings.

Only original source paths with every declared frame, raw registration and real
own RGBA are selected. No inventory icon is adapted into a world action here.
Original RGB/alpha is decoded for evidence only; only own paint is encoded.
"""
import argparse
from collections import Counter
import hashlib
from importlib import util
import io
import json
from pathlib import Path
import zipfile

from PIL import Image, ImageDraw, __version__ as PILLOW_VERSION

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / 'assets/native-client-world/ready-v1'
REPORT = ROOT / 'docs/NATIVE_READY_WORLD_20261116.json'
DOC = ROOT / 'docs/NATIVE_READY_WORLD_20261116.md'
ARCHIVE = ROOT / '.artifacts/reference-inputs/QQTang-Local-v1.3.4.zip'
ARCHIVE_SHA = 'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7'
PREFIX = 'QQTang-Local/runtime/client-patched/'
INPUTS = [
    'assets/items/wing-adornments/world-147/world-art.json',
    'assets/items/back-adornments/honor-capes/world-art.json',
    'assets/items/entry-effects/world-1658/world-art.json',
    'assets/items/battlefield/animation/manifest.json',
    'assets/items/namecard-borders/walk/art.json',
]
spec = util.spec_from_file_location('ready_world_codec', ROOT / 'scripts/native-ui-format.py')
codec = util.module_from_spec(spec)
spec.loader.exec_module(codec)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def ref(path, expected=None):
    path = path.resolve(strict=True)
    if not path.is_relative_to(ROOT):
        raise ValueError('Ready-world input escaped project')
    result = {'file': path.relative_to(ROOT).as_posix(), 'sha256': sha(path.read_bytes())}
    if expected is not None and result['sha256'] != expected:
        raise ValueError(f'Ready-world input hash differs: {path}')
    return result


def save(path, data, check):
    resolved = path.resolve()
    if resolved not in (REPORT.resolve(), DOC.resolve()) and not resolved.is_relative_to(HERE.resolve()):
        raise ValueError('Ready-world output escaped isolated batch')
    for parent in (path, *path.parents):
        if parent == ROOT.parent:
            break
        if parent.exists() and (parent.is_symlink() or parent.is_junction()):
            raise ValueError('Ready-world output traverses a link')
    if check:
        if path.read_bytes() != data:
            raise ValueError(f'Ready-world byte replay differs: {path}')
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)


def save_json(path, value, check):
    save(path, (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode('utf-8'), check)


def save_png(path, picture, check):
    stream = io.BytesIO()
    picture.save(stream, format='PNG', optimize=True)
    save(path, stream.getvalue(), check)


def resize(picture, size):
    return picture.convert('RGBa').resize(size, Image.Resampling.LANCZOS).convert('RGBA')


def paint_evidence(start):
    """Recursively verify real local references with each reference's own SHA.

    A derived-image record's file/sha256 describes its output; its string
    source is paired with sourceSha256, never with the output digest.
    Historical external host paths remain in the original records and are not
    represented as locally verified evidence.
    """
    files, expanded = {}, set()

    def filename(value):
        if not isinstance(value, str):
            return None
        value = value.replace('\\', '/').split('#', 1)[0]
        for folder in ('assets/', 'references/', 'docs/', 'scripts/'):
            offset = value.find(folder)
            if offset >= 0:
                return value[offset:]
        return None

    def add(value, expected=None, expand=True):
        name = filename(value)
        if name is None:
            return
        path = ROOT / name
        record = ref(path, expected)
        name = record['file']
        if files.setdefault(name, record) != record:
            raise ValueError('Conflicting ready-world provenance hash')
        if not expand or name in expanded:
            return
        expanded.add(name)
        if path.suffix.lower() == '.json':
            visit(json.loads(path.read_bytes()))
        elif path.suffix.lower() == '.png':
            for suffix in ('.source.json', '.provenance.json'):
                sidecar = Path(str(path) + suffix)
                if sidecar.is_file():
                    add(sidecar.relative_to(ROOT).as_posix())

    def visit(node):
        if isinstance(node, dict):
            for key in ('file', 'path'):
                if isinstance(node.get(key), str):
                    add(node[key], node.get('sha256'))
            if isinstance(node.get('source'), str):
                add(node['source'], node.get('sourceSha256'))
            if isinstance(node.get('prompt'), str):
                add(node['prompt'], node.get('promptFileSha256'))
            for key, child in node.items():
                if key in {'file', 'path', 'source', 'prompt'}:
                    continue
                if key == 'cutoutRegistry':
                    add(child['file'], child['sha256'], expand=False)
                elif isinstance(child, str) and key in {
                    'generationRecord', 'sourceRecord', 'sourceReference', 'sourceProvenance',
                    'provenance', 'provenanceRecord', 'sourceProvenanceRecord', 'processor',
                    'submission', 'exactSubmittedArgs', 'exactPromptUtf8'}:
                    add(child, node.get(key + 'Sha256'))
                else:
                    visit(child)
        elif isinstance(node, list):
            for child in node:
                visit(child)

    visit(start)
    return [files[key] for key in sorted(files)]


def descriptor_records():
    """Explicit per-source mappings only; no numeric filename inference."""
    manifests = {name: json.loads((ROOT / name).read_bytes()) for name in INPUTS}
    descriptors = []
    wing = manifests[INPUTS[0]]
    wing_contract = json.loads((ROOT / wing['sourceContract']['file']).read_bytes())
    ref(ROOT / wing['sourceContract']['file'], wing['sourceContract']['sha256'])
    own = {record['sourceIndex']: record for record in wing['uniqueRasters']}
    for state, member in wing_contract['members'].items():
        descriptors.append({'kind': 'wing', 'itemId': 147, 'state': state,
            'nativePath': member['catalogInstalledFile'], 'sourceMember': member['path'],
            'sourceSha256': member['sha256'], 'sourceMetadata': wing_contract['containerMetadata'],
            'originalContract': wing['sourceContract'], 'projectDisplayName': wing['projectDisplayName'],
            'frames': [{'index': p['index'], 'size': p['sourceSize'], 'offset': p['sourceRawOffset'],
                        'expectedSourceRgbaSha256': p['sourceRgbaSha256'],
                        'candidate': own[p['uniqueRasterIndex']]} for p in wing['memberPositions'][state]]})
    for cape in manifests[INPUTS[1]]['items']:
        contract_path = ROOT / cape['sourceContract']
        contract = json.loads(contract_path.read_bytes())
        for state, member in contract['sourceMembers'].items():
            descriptors.append({'kind': 'cape', 'itemId': cape['itemId'], 'state': state,
                'nativePath': member[len(PREFIX):], 'sourceMember': member, 'sourceSha256': contract['sourceSha256'],
                'sourceMetadata': contract['sourceDimg'] if state == 'stand' else contract['walkDimg'],
                'originalContract': ref(contract_path), 'projectDisplayName': cape['projectDisplayName'],
                'frames': [{'index': f['sourceFrameIndex'], 'size': f['logicalFrameSize'], 'offset': f['frameOffsetRaw'],
                            'sourceFrameRecord': f['sourceNativeFrameRecord'], 'candidate': f} for f in cape['frames']]})
    entry = manifests[INPUTS[2]]
    entry_contract = json.loads((ROOT / entry['sourceContract']['file']).read_bytes())
    ref(ROOT / entry['sourceContract']['file'], entry['sourceContract']['sha256'])
    descriptors.append({'kind': 'entry', 'itemId': 1658, 'state': 'stand',
        'nativePath': entry['sourceMember']['catalogInstalledFile'], 'sourceMember': entry['sourceMember']['path'],
        'sourceSha256': entry['sourceMember']['sha256'], 'sourceMetadata': entry_contract['containerMetadata'],
        'originalContract': entry['sourceContract'], 'projectDisplayName': entry['projectDisplayName'],
        'frames': [{'index': f['index'], 'size': f['sourceSize'], 'offset': f['sourceRawOffset'],
                    'expectedSourceRgbaSha256': entry_contract['positions'][f['index']]['rgbaSha256'],
                    'candidate': f} for f in entry['positions']]})
    oxygen = manifests[INPUTS[3]]['resources']
    if len(oxygen) != 1 or oxygen[0]['sourcePackagePath'] != 'object/item/item26_stand.img':
        raise ValueError('Ready oxygen resource scope changed')
    oxygen = oxygen[0]
    oxygen_contract = json.loads((ROOT / oxygen['sourceRecord']).read_bytes())
    descriptors.append({'kind': 'oxygen', 'sourceSceneId': 26, 'state': 'stand',
        'nativePath': oxygen['sourcePackagePath'], 'sourceMember': None,
        'sourceSha256': oxygen_contract['resourceSha256'], 'sourceMetadata': oxygen_contract['dimg'],
        'originalContract': ref(ROOT / oxygen['sourceRecord']), 'projectDisplayName': oxygen['projectEffectName'],
        'frames': [{'index': f['frameIndex'], 'size': [f['sourceFrame']['width'], f['sourceFrame']['height']],
                    'offset': f['sourceFrame']['frameOffset'], 'sourceFrameRecord': f['sourceFrame'], 'candidate': f}
                   for f in oxygen['frames']]})
    for namecard in manifests[INPUTS[4]]['items']:
        if namecard['itemId'] not in (12501, 12502, 12503):
            continue
        contract_path = ROOT / namecard['sourceReferenceRecord']
        contract = json.loads(contract_path.read_bytes())
        if contract['sourceFrameCount'] != 1 or namecard['sourceStateFrameCount'] != 1:
            raise ValueError('A complete single-frame walk namecard is no longer complete')
        descriptors.append({'kind': 'namecard', 'itemId': namecard['itemId'], 'state': 'walk',
            'nativePath': contract['sourceMember'][len(PREFIX):], 'sourceMember': contract['sourceMember'],
            'sourceSha256': contract['sourceSha256'], 'sourceMetadata': contract['dimg'],
            'originalContract': ref(contract_path), 'projectDisplayName': namecard['sourceName'],
            'frames': [{'index': 0, 'size': namecard['sourceFrameSize'], 'offset': namecard['sourceRawOffset'],
                        'expectedSourceRgbaSha256': contract['dimg']['frames'][0]['decodedRgbaSha256'],
                        'candidate': namecard}]})
    if len(descriptors) != 17 or sum(len(d['frames']) for d in descriptors) != 168:
        raise ValueError('Expected seventeen complete stored resources / 168 original positions')
    return descriptors


def reconstruct(candidate, kind, size):
    """Replay own mother pixels and historical composition, with no source-alpha mask."""
    ref(ROOT / candidate['file'], candidate['sha256'])
    operation = candidate['operation']
    if kind == 'entry':
        background = operation['commonBackground']
        with Image.open(ROOT / background['file']) as master:
            ref(ROOT / background['file'], background['sha256'])
            result = resize(master.convert('RGBA'), size)
        for layer in operation['layersInCompositeOrder']:
            mother = layer['derivedFrom']
            ref(ROOT / mother['file'], mother['sha256'])
            with Image.open(ROOT / mother['file']) as master:
                content = master.crop(layer['cropXYXY']).crop(layer['alpha16BoundsInCrop'])
                result.alpha_composite(resize(content, tuple(layer['actualPaintedSize'])), tuple(layer['placement']))
    else:
        mother = candidate['derivedFrom']
        ref(ROOT / mother['file'], mother['sha256'])
        if mother.get('generationRecordSha256'):
            ref(ROOT / mother['generationRecord'], mother['generationRecordSha256'])
        with Image.open(ROOT / mother['file']) as image:
            if kind == 'wing':
                content = image.crop(operation['sourceCellRect']).crop(operation['contentBoxWithinCell'])
            elif kind == 'cape':
                content = image.crop(operation['sourceCellRectLTRB']).crop(operation['generatedContentBBoxAt16'])
            elif kind in ('oxygen', 'namecard'):
                content = image.crop(operation['sourceCellRect']).crop(operation['contentBoxWithinCell'])
            else:
                raise ValueError('Unknown own-world candidate representation')
            scaled = tuple(round(axis * operation['uniformScale']) for axis in content.size)
            result = Image.new('RGBA', size)
            result.alpha_composite(resize(content, scaled), tuple(operation['placementPx']))
    with Image.open(ROOT / candidate['file']) as actual:
        if (actual.mode, actual.size, actual.tobytes()) != (result.mode, result.size, result.tobytes()):
            raise ValueError(f'Existing full world frame does not replay from own mother: {candidate["file"]}')
    proof = candidate.get('provenance')
    if not proof and candidate.get('provenanceRecord'):
        proof = ref(ROOT / candidate['provenanceRecord'])
    if not proof:
        sidecar = ROOT / (candidate['file'] + '.provenance.json')
        if sidecar.is_file():
            proof = ref(sidecar)
    if proof:
        ref(ROOT / proof['file'], proof['sha256'])
    origin = {'fullRegisteredOwnFrame': ref(ROOT / candidate['file'], candidate['sha256']),
              'historicalCandidateRecord': candidate, 'provenance': proof,
              'ownMotherPixelReconstructionVerified': True,
              'sourceAlphaPlaneCopiedOrMasked': False,
              'historicalSourceAlphaBoundsUsedOnlyAsRegistrationCoordinates': kind in ('wing', 'cape'),
              'nativeConversionFitsOrCropsArtwork': False}
    evidence = paint_evidence(origin)
    return result, origin, evidence


def native_contact(descriptor, frames, source_pictures, check):
    columns, cell_w, cell_h = 8, 170, 170
    rows = (len(frames) + columns - 1) // columns
    min_x = min(0, *(f['frameOffset'][0] for f in frames))
    min_y = min(0, *(f['frameOffset'][1] for f in frames))
    max_x = max(descriptor['sourceMetadata']['declaredCanvas'][0], *(f['frameOffset'][0] + f['width'] for f in frames))
    max_y = max(descriptor['sourceMetadata']['declaredCanvas'][1], *(f['frameOffset'][1] + f['height'] for f in frames))
    sheets = []
    for view, background, foreground in (('source', '#eee7d5', '#244c3e'), ('own-light', '#eee7d5', '#244c3e'), ('own-dark', '#173e36', '#fff4df')):
        sheet = Image.new('RGB', (columns * cell_w, rows * cell_h), background)
        draw = ImageDraw.Draw(sheet)
        for ordinal, frame in enumerate(frames):
            x, y = ordinal % columns * cell_w, ordinal // columns * cell_h
            if view == 'source':
                picture = source_pictures[ordinal]
            else:
                with Image.open(ROOT / frame['file']) as image:
                    picture = image.convert('RGBA')
            registered = Image.new('RGBA', (max_x - min_x, max_y - min_y))
            registered.alpha_composite(picture, (frame['frameOffset'][0] - min_x, frame['frameOffset'][1] - min_y))
            registered.thumbnail((cell_w - 8, 112), Image.Resampling.NEAREST)
            sheet.paste(registered, (x + (cell_w - registered.width) // 2, y + 25), registered)
            draw.text((x + 4, y + 3), f'{view} f{frame["index"]}', fill=foreground)
            draw.text((x + 4, y + 141), f'{frame["width"]}x{frame["height"]} off{frame["frameOffset"]}', fill=foreground)
        sheets.append(sheet)
    combined = Image.new('RGB', (sheets[0].width, sum(s.height for s in sheets)))
    y = 0
    for sheet in sheets:
        combined.paste(sheet, (0, y))
        y += sheet.height
    path = HERE / 'contacts' / (descriptor['nativePath'].replace('/', '--') + '.png')
    save_png(path, combined, check)
    return ref(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    check = parser.parse_args().check
    with ARCHIVE.open('rb') as stream:
        if hashlib.file_digest(stream, 'sha256').hexdigest() != ARCHIVE_SHA:
            raise ValueError('Pinned source ZIP changed')
    package_path, index_path = ROOT / '.artifacts/reference-inputs/object.pkg', ROOT / '.artifacts/reference-inputs/object.idx'
    package, index = package_path.read_bytes(), index_path.read_bytes()
    entries = {entry['path'].replace(chr(92), '/').casefold(): entry for entry in codec.reader.parse_index(index, len(package))['entries']}
    descriptors = descriptor_records()
    sources, resources, previews, alias_positions = [], [], [], {}
    own_by_source_raster, source_by_own_raster = {}, {}
    with zipfile.ZipFile(ARCHIVE) as archive:
        if archive.read(PREFIX + 'data/object.pkg') != package or archive.read(PREFIX + 'data/object.idx') != index:
            raise ValueError('Extracted original package differs from pinned ZIP')
        members = set(archive.namelist())
        for descriptor in descriptors:
            native_path = descriptor['nativePath']
            member = PREFIX + native_path
            loose = member in members
            packed = native_path.casefold() in entries
            if not loose and not packed:
                raise ValueError('Explicit mapped native source does not exist')
            packed_entry = entries.get(native_path.casefold())
            packed_raw, compressed_sha = codec.reader.unpack_resource(package, packed_entry) if packed else (None, None)
            original = archive.read(member) if loose else packed_raw
            if sha(original) != descriptor['sourceSha256'] or (packed and packed_raw != original):
                raise ValueError('Mapped loose/package source bytes disagree with explicit own-world contract')
            metadata, _ = codec.reader.inspect_dimg(original, metadata_only=True)
            if not metadata['strictDeclaredStructureAccepted'] or metadata['trailingByteLength']:
                raise ValueError('Original ready-world container requires unsupported framing handling')
            recorded = descriptor['sourceMetadata']
            for key in ('version', 'frameInfoSize', 'frameCount', 'directions', 'declaredCanvas', 'unknownHeaderWordsAt24And28'):
                if metadata[key] != recorded[key]:
                    raise ValueError(f'Ready-world original declaration differs: {key}')
            if len(descriptor['frames']) != metadata['frameCount']:
                raise ValueError('Incomplete source state cannot be exported')
            replacements, source_pictures, candidate_origins, evidence = {}, [], {}, {}
            for native, selected in zip(metadata['frames'], descriptor['frames'], strict=True):
                if native['empty'] or (native['index'], [native['width'], native['height']], native['frameOffset']) != (
                        selected['index'], selected['size'], selected['offset']):
                    raise ValueError('Ready-world original index, size, offset or empty position differs')
                if 'sourceFrameRecord' in selected:
                    for key, value in selected['sourceFrameRecord'].items():
                        if key != 'decodedRgbaSha256' and native.get(key) != value:
                            raise ValueError('Historical frame record no longer matches pinned source bytes')
                source_image = codec.decode_native_frame(original, native)
                if selected.get('expectedSourceRgbaSha256') and sha(source_image.tobytes()) != selected['expectedSourceRgbaSha256']:
                    raise ValueError('Ready-world source RGBA differs')
                source_pictures.append(source_image)
                density4, origin, inputs = reconstruct(selected['candidate'], descriptor['kind'], (native['width'] * 4, native['height'] * 4))
                replacement = resize(density4, (native['width'], native['height']))
                replacements[native['index']] = replacement
                candidate_origins[native['index']] = origin
                evidence.update({row['file']: row for row in inputs})
            output, _, _ = codec.replace_frames(original, replacements)
            cursor = 0
            for native in metadata['frames']:
                start = native['pixelDataOffset']
                if original[cursor:start] != output[cursor:start]:
                    raise ValueError('Ready-world nonpixel source bytes changed')
                cursor = start + native['pixelByteLength']
            if len(output) != len(original) or original[cursor:] != output[cursor:] or output == original:
                raise ValueError('Ready-world container extent changed or original image was retained')
            after, _ = codec.reader.inspect_dimg(output, metadata_only=True)
            patch = HERE / 'patch' / native_path
            save(patch, output, check)
            frames = []
            for native in after['frames']:
                image = codec.decode_native_frame(output, native)
                source_image = source_pictures[native['index']]
                source_key = (source_image.size, sha(source_image.tobytes()))
                own_key = (image.size, sha(image.tobytes()))
                if not image.getchannel('A').getbbox():
                    raise ValueError('A nonempty source position became empty own art')
                if own_by_source_raster.setdefault(source_key, own_key) != own_key:
                    raise ValueError('Exact source raster alias lost across states/resources')
                if source_by_own_raster.setdefault(own_key, source_key) != source_key:
                    raise ValueError('Different source states collapsed to one own native raster')
                alias_positions.setdefault(source_key, []).append({'nativePath': native_path,
                    'frameIndex': native['index'], 'rawOffset': native['frameOffset']})
                path = HERE / 'decoded' / Path(native_path).with_suffix('') / f'frame-{native["index"]:03}.png'
                save_png(path, image, check)
                frames.append({**ref(path), 'index': native['index'], 'sourceFrameIndex': native['index'], 'empty': False,
                               'width': native['width'], 'height': native['height'], 'pixelMode': native['pixelMode'],
                               'frameOffset': native['frameOffset'], 'sourceEncodedPixelSha256': metadata['frames'][native['index']]['encodedPixelSha256'],
                               'encodedPixelSha256': native['encodedPixelSha256'], 'decodedRgbaSha256': own_key[1],
                               'sourceDecodedRgbaSha256': source_key[1],
                               'alphaExtrema': list(image.getchannel('A').getextrema()),
                               'derivedFrom': candidate_origins[native['index']],
                               'nativeConversion': {'type': 'complete registered density4 world frame to original native extent',
                                    'uniformScale': .25, 'resampler': 'premultiplied-alpha LANCZOS',
                                    'sourceRectLTRB': [0, 0, native['width'] * 4, native['height'] * 4],
                                    'placementPx': [0, 0], 'sourceAlphaReused': False, 'inventoryFitPerformed': False,
                                    'negativeOrOutOfDeclaredCanvasOffsetsClamped': False, 'newModelGeneration': False},
                               'sourceFrameDurationMs': None})
            verified = [evidence[key] for key in sorted(evidence)]
            flags = {'sourceLoose': loose, 'sourcePacked': packed}
            sources.append({'nativePath': native_path, 'sourceSha256': sha(original), **flags,
                            'declaredFramePositions': metadata['frameCount'], 'decodedNonemptyPositions': len(frames),
                            'sourceArchiveMember': member if loose else None, 'sourcePackageEntry': packed_entry,
                            'compressedSha256': compressed_sha, 'metadata': metadata,
                            'selectedHistoricalSequence': descriptor, 'verifiedPaintEvidenceFiles': verified})
            warning_strings = sorted({warning for selected in descriptor['frames'] for warning in selected['candidate'].get('warnings', [])})
            resources.append({**ref(patch), 'nativePath': native_path, 'sourceSha256': sha(original), **flags,
                              'declaredFramePositions': metadata['frameCount'], 'decodedNonemptyPositions': len(frames),
                              'kind': descriptor['kind'], 'itemId': descriptor.get('itemId'), 'sourceSceneId': descriptor.get('sourceSceneId'),
                              'state': descriptor['state'], 'projectDisplayName': descriptor['projectDisplayName'],
                              'sourceDeclaredCanvas': metadata['declaredCanvas'], 'frames': frames,
                              'verifiedPaintEvidenceFiles': verified, 'artworkWarnings': warning_strings,
                              'technicalFormatVerified': True, 'nonpixelSourceBytesPreserved': True,
                              'sourceFrameOrderPreserved': True, 'sourceExactRgbaAliasesPreserved': True,
                              'sourceAlphaReused': False, 'sourceRgbReused': False, 'inventoryFitPerformed': False,
                              'nativeTimingVerified': False, 'worldAttachmentVerified': False, 'sourceDirectionSemanticsVerified': False,
                              'nativeRuntimeVerified': False, 'visualAccepted': False, 'accepted': False})
            previews.append(native_contact(descriptor, frames, source_pictures, check))
    if len(own_by_source_raster) != 83 or len(source_by_own_raster) != 83:
        raise ValueError('Ready-world source/own independent-raster scope changed')
    contract_path = HERE / 'source-contract.json'
    aliases = [{'sourceSize': list(key[0]), 'sourceDecodedRgbaSha256': key[1],
                'ownSize': list(own_by_source_raster[key][0]), 'ownDecodedRgbaSha256': own_by_source_raster[key][1],
                'positions': alias_positions[key]} for key in sorted(alias_positions)]
    save_json(contract_path, {'schemaVersion': 1, 'sourceArchiveSha256': ARCHIVE_SHA,
                    'sourceResources': 17, 'declaredFramePositions': 168, 'decodedNonemptyPositions': 168,
                    'sourcePackage': ref(package_path), 'sourceIndex': ref(index_path), 'sourceArchive': ref(ARCHIVE),
                    'inputManifests': [ref(ROOT / name) for name in INPUTS], 'items': sources,
                    'sourceAndOwnIndependentRgbaClasses': 83, 'exactRgbaClassPositions': aliases,
                    'sourceProgramsExecuted': False, 'providedClientMutated': False,
                    'nativeRuntimeVerified': False, 'visualAccepted': False}, check)
    manifest = {'schemaVersion': 1, 'scope': 'Complete existing own-painted wing, cape, entry, oxygen and single-frame namecard states',
                'sourceContract': ref(contract_path), 'items': resources, 'convertedNativeResourceCount': 17,
                'sourceFramePositions': 168, 'declaredFramePositions': 168, 'decodedNonemptyPositions': 168,
                'sourceAndOwnIndependentRgbaClasses': 83, 'exactRgbaClassPositions': aliases,
                'convertedByKind': dict(sorted(Counter(item['kind'] for item in resources).items())),
                'itemIds': sorted({d['itemId'] for d in descriptors if 'itemId' in d}),
                'previews': previews, 'newModelGeneration': False, 'nativeBuildInvokesImageModel': False,
                'upstreamArtwork': 'Existing real full-frame world sequences, replayed from their own generation mothers',
                'pillowVersion': PILLOW_VERSION, 'sourceAlphaReused': False, 'sourceRgbReused': False,
                'inventoryFitPerformed': False, 'nonpixelSourceBytesPreserved': True,
                'sourceExactRgbaAliasesPreserved': True, 'sourceFrameOrderPreserved': True,
                'converterSources': [ref(Path(__file__).resolve()), ref(ROOT / 'scripts/native-ui-format.py'),
                                     ref(ROOT / 'scripts/inspect-reference-dimg.py')],
                'sourceFrameDurationMs': None, 'nativeTimingVerified': False, 'worldAttachmentVerified': False,
                'sourceDirectionSemanticsVerified': False, 'nativeRuntimeVerified': False, 'visualAccepted': False,
                'accepted': False, 'installedToClient': False, 'providedClientMutated': False,
                'allWorldArtComplete': False, 'fullGameArtComplete': False}
    save_json(HERE / 'manifest.json', manifest, check)
    save_json(REPORT, {'schemaVersion': 1, 'capturedOn': '2026-11-16', 'manifest': ref(HERE / 'manifest.json'),
                    'sourceContract': ref(contract_path), 'sourceResources': 17, 'sourceFramePositions': 168,
                    'declaredFramePositions': 168, 'decodedNonemptyPositions': 168,
                    'sourceAndOwnIndependentRgbaClasses': 83, 'rawNativeBindingInferredFromInventory': False,
                    'incompleteExcluded': ['namecard12504/12505 walk: four original states but only one own representative',
                        'namecard stand states: only representative art; remaining source positions absent',
                        'four character256-canvas runtime sequences: native body/head/leg/layer decomposition and ordinal mapping missing',
                        'eight temporary-form direction foundations: semantic direction ordinal/root mapping pending; crab54 leg contact alternation not passed',
                        'inventory-only bubble skins, footprints, surroundings, platforms and creature stills: no complete world sequence'],
                    'nativeTimingVerified': False, 'worldAttachmentVerified': False, 'sourceDirectionSemanticsVerified': False,
                    'nativeRuntimeVerified': False, 'visualAccepted': False, 'providedClientMutated': False,
                    'allWorldArtComplete': False, 'fullGameArtComplete': False}, check)
    text = ('# 现成完整世界资源原生接入候选\n\n'
            '17资源／168个完整原位置／83类独立源与自有RGBA。翼147两资源32位；披风148–152十资源120位；'
            '入场1658一资源6位；场景氧气瓶item26一资源7位；名片框12501–12503明确walk单帧资源各1位。'
            '名片walk单帧只证明完整存储资源，不声称循环或整套动画完成。\n\n'
            '所有现存4倍完整world画面均从真实自有母图按记录操作重新构造，RGBA逐像素相等后才转原生。'
            '没有用inventory图片替代世界动作，没有新生图，没有复制或蒙皮原Alpha。历史翼/披风生产用源Alpha边界框坐标作注册参考，'
            '不复制Alpha平面；实际自己的透明形状由自有母图重建证明。此次转换仅整帧4倍到1倍等比缩小，不做再次fit或crop。\n\n'
            '保留全部原DIMG非像素字节、尺寸、mode、顺序和signed raw offset，含翼的[-5,10]与同像素不同offset。'
            '只对原本精确同RGBA的状态/资源共享同一自有像素；原本不同的83类在原生量化后仍为83类。'
            '12503 walk原格式为严格无尾部的65537/mode8，沿用现codec，不扩大未知suffix支持。\n\n'
            '现成名片及氧气瓶的visible-proportions-differ-more-than-10-percent警告保留在每资源清单；'
            '格式通过不清除此警告。方向语义、原时序/循环、挂点、遮挡、运行和用户视觉仍待验。'
            '人物256画布动作、变身静态方向稿、缺状态名片、商品静态icons和怪物单图均未强导。\n\n'
            'source-contract.json保留原ZIP/pkg/idx、逐原native路径和hash、每帧source metadata、完整原画来源。'
            '本批独立证据遍历分别核file/sha256与source/sourceSha256，不将派生输出SHA误套给祖先source，未改冻结批工具。'
            'contacts是按literal raw offset显示的源/自有浅底/自有深底静态对照，兼容负偏移及超declaredCanvas范围，'
            '它们不是客户端挂点或原速验收。实际安装以统一包回执为准，本批未改客户端、统一包或Git。\n\n'
            '用带Pillow的Python运行 `scripts/build-native-ready-world.py --check` 重放所有源、母图像素、原生编码和清单字节，'
            'check不写文件。整款美术与手游完成仍false。\n')
    save(DOC, text.encode('utf-8'), check)
    save(HERE / 'README.md', ('# 现成完整world序列原生候选\n\n17资源／168位／83独立RGBA类，来源、原frame/offset和全部非像素字节保留。'
                            '既有自有完整RGBA可从母图重建；没有inventory替身、原Alpha蒙皮或缺帧静态填充。'
                            '视觉/时序/方向/挂点/运行待验，尚未安装，整款未完成。\n\n'
                            '[详细交付与限制](../../../docs/NATIVE_READY_WORLD_20261116.md)\n').encode('utf-8'), check)
    print(json.dumps({'nativeResources': 17, 'sourcePositions': 168, 'sourceAndOwnIndependentRgbaClasses': 83,
                      'packedResources': sum(i['sourcePacked'] for i in resources),
                      'looseResources': sum(i['sourceLoose'] for i in resources), 'pixelReplay': check, 'installed': False}))


if __name__ == '__main__':
    main()
