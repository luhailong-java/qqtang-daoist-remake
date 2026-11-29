"""Independent cap405 disk audit using direct struct/Pillow; no project imports.

Only this new checker and its dated docs report are writable. All cap exporter,
artwork, contracts, packages, client files and historical evidence are read as
inert data. A missing final manifest is pending work, never a successful audit.
"""
import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import struct
import zipfile

from PIL import Image, __version__ as PILLOW_VERSION

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / 'assets/native-client-ui/cap-extra-v1'
REPORT = ROOT / 'docs/NATIVE_CAP_EXTRA_READBACK_20261127.json'
REPORT_MD = REPORT.with_suffix('.md')
ARCHIVE_SHA = 'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7'
PREFIX = 'QQTang-Local/runtime/client-patched/'
TOTAL = 405


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def file_sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def ref(path):
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': file_sha(path)}


def load(path):
    return json.loads(path.read_bytes())


def verified_ref(record):
    require(isinstance(record, dict) and set(('file', 'sha256')) <= set(record), 'Missing file/SHA reference')
    path = (ROOT / record['file']).resolve()
    require(path.is_relative_to(ROOT) and path.is_file() and file_sha(path) == record['sha256'],
            'Disk file SHA differs: ' + str(path))
    return path


def direct_dimg(data):
    """Interpret every byte of the observed one-frame DIMG independently."""
    require(len(data) >= 68 and data[:8] == b'QQF\x1aDIMG', 'DIMG signature/header differs')
    words = struct.unpack_from('<8I', data, 8)
    version, info_size, count, directions, unknown24, unknown28, canvas_w, canvas_h = words
    require(version in (65536, 65537) and info_size == 24 and count == directions == 1,
            'Unsupported cap one-frame DIMG structure')
    marker, x, y, mode, width, height, unknown_image = struct.unpack_from('<Iii4I', data, 40)
    require(marker == 0 and mode in (3, 8) and 0 < width <= 4096 and 0 < height <= 4096,
            'Unsupported/nonvisible cap frame')
    pixels = width * height
    end = 68 + pixels * (4 if mode == 8 else 3)
    require(end == len(data), 'DIMG has unparsed suffix or truncated payload; no exception allowed')
    payload = data[68:end]
    if mode == 8:
        picture = Image.frombytes('RGBA', (width, height), payload, 'raw', 'BGRA')
    else:
        rgba = bytearray()
        for packed, opacity in zip(struct.unpack_from('<' + str(pixels) + 'H', payload), payload[2 * pixels:], strict=True):
            rgba.extend((((packed >> 11) & 31) * 255 // 31,
                         ((packed >> 5) & 63) * 255 // 63,
                         (packed & 31) * 255 // 31, (min(32, opacity) * 255 + 16) // 32))
        picture = Image.frombytes('RGBA', (width, height), bytes(rgba))
    metadata = {'version': version, 'frameInfoSize': info_size, 'frameCount': count, 'directions': directions,
        'unknownHeaderWordsAt24And28': [unknown24, unknown28], 'declaredCanvas': [canvas_w, canvas_h],
        'declaredCanvasWithinBound': 1 <= canvas_w <= 4096 and 1 <= canvas_h <= 4096,
        'index': 0, 'offset': 40, 'rawMarker': marker, 'frameOffset': [x, y], 'pixelMode': mode,
        'width': width, 'height': height, 'unknownImageHeaderWord': unknown_image, 'empty': False,
        'pixelDataOffset': 68, 'pixelByteLength': end - 68, 'payloadEnd': end,
        'encodedPixelSha256': sha(payload), 'byteLength': len(data), 'sha256': sha(data),
        'parsedByteLength': end, 'trailingByteLength': 0}
    return metadata, picture


def compare_source_metadata(actual, recorded):
    require(len(recorded['frames']) == 1, 'Source metadata frame count differs')
    for key in ('version', 'frameInfoSize', 'frameCount', 'directions', 'unknownHeaderWordsAt24And28',
                'declaredCanvas', 'declaredCanvasWithinBound', 'byteLength', 'sha256', 'parsedByteLength', 'trailingByteLength'):
        require(recorded[key] == actual[key], 'Actual source metadata differs: ' + key)
    for key in ('index', 'offset', 'rawMarker', 'frameOffset', 'pixelMode', 'width', 'height',
                'unknownImageHeaderWord', 'empty', 'pixelDataOffset', 'pixelByteLength', 'encodedPixelSha256'):
        require(recorded['frames'][0][key] == actual[key], 'Actual source frame metadata differs: ' + key)
    require(recorded['strictDeclaredStructureAccepted'] is True, 'Source contract does not accept complete declared structure')


def direct_index(data, package_size):
    require(len(data) >= 16, 'Package index truncated')
    _, count, start, body_size = struct.unpack_from('<4I', data)
    require(start == 16 and body_size == len(data) - 16 and count <= 10000, 'Index header differs')
    cursor, paths = 16, set()
    for _ in range(count):
        require(cursor + 2 <= len(data), 'Index path length truncated')
        length = struct.unpack_from('<H', data, cursor)[0]
        cursor += 2
        require(0 < length <= 4096 and cursor + length + 16 <= len(data), 'Index entry truncated')
        path = data[cursor:cursor + length].decode('gb18030', errors='strict').replace(chr(92), '/').casefold()
        cursor += length
        _, offset, raw_size, packed_size = struct.unpack_from('<4I', data, cursor)
        cursor += 16
        require(path not in paths and 0 < packed_size and raw_size <= 64 * 1024 * 1024
                and offset + packed_size <= package_size, 'Index duplicate or out-of-bounds stream')
        paths.add(path)
    require(cursor == len(data), 'Index has unparsed suffix')
    return paths


def source_probe():
    source_path = HERE / 'source-records.json'
    source = load(source_path)
    resources, classes = source['resources'], source['uniqueRgbaClasses']
    require(len(resources) == len(classes) == source['sourceResourceCount'] == TOTAL
            and source['declaredFramePositions'] == source['decodedNonemptyPositions'] == source['independentRgbaClasses'] == TOTAL,
            'Source405 census differs')
    archive_path = verified_ref(source['sourceArchive'])
    require(file_sha(archive_path) == ARCHIVE_SHA, 'Fixed ZIP SHA differs')
    selection_path = verified_ref(source['selection'])
    selection = load(selection_path)
    require(selection['originalNativePathCount'] == 447 and selection['excludedAlreadyPreparedCount'] == 42,
            'Cap447 minus42 selection census differs')
    catalog = load(verified_ref(selection['catalog']))
    previous = load(verified_ref(selection['alreadyPreparedInventoryManifest']))
    previous_caps = {item['nativePath']: item for item in previous['items']
                     if item['nativePath'].casefold().startswith('res/uires/icon/cap/')}
    require(len(previous_caps) == 42 and set(previous_caps) == set(selection['excludedNativePaths']),
            'Old42 explicit cap exclusions differ')
    selection_rows = {row['nativePath']: row for row in selection['resources']}
    catalog_rows = {row['item_id']: row for row in catalog['items'] if row['category'] == 'cap'}
    require(len(selection_rows) == TOTAL and len(catalog_rows) == 447, 'Selection/catalog cap path census differs')
    package = verified_ref(source['sourcePackage'])
    index_path = verified_ref(source['sourceIndex'])
    index_bytes = index_path.read_bytes()
    paths = direct_index(index_bytes, package.stat().st_size)
    require(not any(p.startswith('res/uires/icon/cap/') for p in paths), 'Unexpected packed cap mirror')
    class_positions = defaultdict(list)
    source_keys, rows, modes, versions = set(), {}, Counter(), Counter()
    with zipfile.ZipFile(archive_path) as archive:
        actual_cap_members = {name for name in archive.namelist()
                              if name.startswith(PREFIX + 'res/uiRes/icon/cap/') and name.endswith('.img')}
        require(len(actual_cap_members) == 447, 'Actual ZIP cap path census differs')
        index_record = selection['sourceArchiveRestorationIndex']
        restored_raw = archive.read(index_record['member'])
        require(sha(restored_raw) == index_record['sha256'] == catalog['sourceMemberSha256']
                and index_record['member'] == catalog['sourceMember']
                and catalog['sourceArchiveSha256'] == ARCHIVE_SHA, 'Explicit catalog restoration index differs')
        restored_items = {row['item_id']: row for row in json.loads(restored_raw)['items']}
        native_paths = {name[len(PREFIX):] for name in actual_cap_members}
        require(set(selection_rows) | set(previous_caps) == native_paths
                and not set(selection_rows).intersection(previous_caps), '405 plus old42 paths do not close over actual447')
        for native_path, item in previous_caps.items():
            require(sha(archive.read(PREFIX + native_path)) == item['sourceSha256'], 'Old exclusion source SHA differs')
        require(sha(archive.read(PREFIX + 'data/object.idx')) == source['sourceIndex']['sha256']
                and archive.getinfo(PREFIX + 'data/object.pkg').file_size == package.stat().st_size,
                'Recorded index/package are not from fixed ZIP')
        require(len({r['nativePath'] for r in resources}) == TOTAL, 'Duplicate native path in source records')
        for original in resources:
            require(original['sourceLoose'] is True and original['sourcePacked'] is False
                    and original['declaredFramePositions'] == original['decodedNonemptyPositions'] == 1,
                    'Unexpected cap source position or storage class')
            catalog_row = catalog_rows[original['itemId']]
            restored = restored_items[original['itemId']]
            fields = ('item_id', 'category', 'resource_id', 'name', 'description', 'installed_files')
            require(all(original['catalogRecord'][k] == catalog_row[k] == restored[k] for k in fields)
                    and original['category'] == catalog_row['category'] == 'cap'
                    and original['resourceNumber'] == catalog_row['resource_id']
                    and original['sourceName'] == catalog_row['name']
                    and original['sourceDescription'] == catalog_row['description']
                    and original['nativePath'] in catalog_row['installed_files'], 'Explicit item/category/resource/native binding differs')
            require(all(selection_rows[original['nativePath']][k] == original[k]
                        for k in ('itemId', 'category', 'resourceNumber', 'sourceName', 'sourceDescription', 'sourceSha256')),
                    'Source records differ from selected catalog source tuple')
            member = original['sourceArchiveMember']
            require(member == PREFIX + original['nativePath'] and member in actual_cap_members,
                    'Source native/archive-member binding differs')
            raw = archive.read(member)
            actual, picture = direct_dimg(raw)
            compare_source_metadata(actual, original['metadata'])
            require(actual['sha256'] == original['sourceSha256'], 'Source file SHA differs')
            require(len(original['positions']) == 1 and original['positions'][0]['empty'] is False,
                    'Source cap unexpectedly empty or multiframe')
            binding = original['positions'][0]
            index = binding['classIndex']
            require(type(index) is int and 0 <= index < TOTAL and binding['nativePath'] == original['nativePath']
                    and binding['frameIndex'] == 0 and binding['frameOffset'] == actual['frameOffset'],
                    'Source class/native/frame/offset binding differs')
            cls = classes[index]
            require(cls['classIndex'] == index and cls['size'] == list(picture.size)
                    and cls['decodedRgbaSha256'] == sha(picture.tobytes()), 'Source class completeRGBA differs')
            with Image.open(verified_ref(cls['sourcePng'])) as png:
                require(png.mode == 'RGBA' and png.size == picture.size and png.tobytes() == picture.tobytes(),
                        'Direct ZIP decode differs from source PNG')
            require(cls['sourceAlphaExtrema'] == list(picture.getchannel('A').getextrema()), 'Source Alpha extrema differs')
            source_key = (picture.size, sha(picture.tobytes()))
            require(source_key not in source_keys, 'Source405 contains an unrecorded exactRGBA alias')
            source_keys.add(source_key)
            class_positions[index].append(binding)
            modes[actual['pixelMode']] += 1
            versions[actual['version']] += 1
            rows[original['nativePath']] = {'record': original, 'metadata': actual, 'bytes': raw,
                                          'sourceRgbaSha256': source_key[1], 'classIndex': index}
    require(set(class_positions) == set(range(TOTAL))
            and all(classes[i]['positions'] == class_positions[i] for i in range(TOTAL)),
            'Source class position lists or aliases differ')
    require(dict(modes) == {3: 366, 8: 39} and dict(versions) == {65536: 366, 65537: 39},
            'Observed cap version/mode distribution differs')
    return source, rows, {'sourceRecords': ref(source_path), 'sourceSelection': ref(selection_path),
        'sourceArchiveSha256': ARCHIVE_SHA, 'sourceResources': TOTAL, 'sourceNonemptyPositions': TOTAL,
        'sourceCompleteRgbaClasses': len(source_keys), 'sourceLooseResources': TOTAL, 'sourcePackedResources': 0,
        'sourcePixelModeCounts': dict(modes), 'sourceVersionCounts': dict(versions),
        'sourceDeclaredStructureAndExactRgbaVerified': True, 'sourceSuffixBytes': 0,
        'sourceIndexParsedIndependently': True, 'sourceIndexEntryCount': len(paths), 'packedCapMirrors': 0,
        'explicitArchiveCatalogBindingsVerified': TOTAL, 'source447EqualsSelected405PlusExcluded42': True}


def direct_encode(picture, mode):
    values = struct.iter_unpack('4B', picture.tobytes())
    if mode == 8:
        return bytes(value for r, g, b, a in values for value in (b, g, r, a))
    require(mode == 3, 'Unsupported actual cap pixel mode')
    colors, alpha = bytearray(), bytearray()
    for r, g, b, a in values:
        value = ((r * 31 + 127) // 255 << 11) | ((g * 63 + 127) // 255 << 5) | ((b * 31 + 127) // 255)
        colors.extend(struct.pack('<H', value))
        alpha.append((a * 32 + 127) // 255)
    return bytes(colors + alpha)


def inspect_cell(provenance, raw, padded, target):
    """Measure preserved raw/pad and cap's explicit content-only native fit."""
    operation = provenance['cellExtraction']
    registration = provenance['nativeStaticRegistration']
    require(operation['actualVisibleAlphaThreshold'] == 8
            and operation['packagedCanvasPaddingLTRB'] == [24, 24, 24, 24], 'Crop threshold/padding contract differs')
    require(padded.mode == raw.mode == 'RGBA' and padded.size == (raw.width + 48, raw.height + 48)
            and padded.crop((24, 24, raw.width + 24, raw.height + 24)).tobytes() == raw.tobytes(),
            'Padded inner raw RGBA changed')
    alpha, padded_alpha = raw.getchannel('A'), padded.getchannel('A')
    for rectangle in ((0, 0, 24, padded.height), (0, 0, padded.width, 24),
                      (padded.width - 24, 0, padded.width, padded.height),
                      (0, padded.height - 24, padded.width, padded.height)):
        require(padded_alpha.crop(rectangle).getextrema() == (0, 0), 'Added24px padding is not Alpha0')
    histogram, padded_hist = alpha.histogram(), padded_alpha.histogram()
    require(histogram[1:] == padded_hist[1:] and padded_hist[0] - histogram[0]
            == padded.width * padded.height - raw.width * raw.height, 'Raw lowAlpha/RGBA samples not retained by padding')
    bounds = alpha.point(lambda a: 255 if a >= 8 else 0).getbbox()
    require(bounds is not None and list(bounds) == operation['contentRectWithinCellLTRB']
            == operation['rawContentRectWithinOwnershipCellLTRB'], 'A>=8 content bounds differ')
    require(operation['contentRectWithinPackagedCellLTRB'] == [v + 24 for v in bounds], 'Packaged content bounds differ')
    margins = [bounds[0], bounds[1], raw.width - bounds[2], raw.height - bounds[3]]
    require(min(margins) >= 1 and margins == operation['minimumVisibleTransparentMarginsPx']
            and operation['packagedVisibleTransparentMarginsPx'] == [v + 24 for v in margins]
            and operation['rawRequested24PxMarginsAchieved'] == (min(margins) >= 24), 'Actual raw/padded margins differ')
    content = raw.crop(bounds)
    content_hist = content.getchannel('A').histogram()
    before, after = sum(histogram[8:]), sum(content_hist[8:])
    omitted_low = sum(histogram[1:8]) - sum(content_hist[1:8])
    require(before == after and operation['ownVisiblePixelsBeforeAndAfterCrop'] == [before, after]
            and operation['ownAlpha1To7TailPixelsOutsideContentCrop'] == omitted_low,
            'Actual content-crop high/low Alpha counts differ')
    require(operation['canvasPasteUsedAlphaMask'] is False and operation['backgroundKeyingPerformed'] is False
            and operation['largestComponentSelectionPerformed'] is False
            and operation['cropBackStraightRgbaExactlyMatchesOriginalCell'] is True,
            'Declared complete raw/padding policy differs')
    desired_scale = min(target[0] / content.width, target[1] / content.height) * .96
    require(math.isfinite(registration['uniformScale']) and registration['uniformScale'] == desired_scale,
            'Recorded cap native scale differs from explicit .96 fit')
    extent = [max(1, round(content.width * desired_scale)), max(1, round(content.height * desired_scale))]
    position = [(target[0] - extent[0]) // 2, (target[1] - extent[1]) // 2]
    require(registration['sourceContentSize'] == list(content.size) and registration['targetFrameSize'] == list(target)
            and registration['scaledSize'] == extent and registration['placementPx'] == position
            and registration['resampler'] == 'premultiplied-alpha LANCZOS', 'Actual native registration geometry differs')
    require(all(position[i] >= 0 and position[i] + extent[i] <= target[i] for i in (0, 1)), 'Native resize rectangle clips')
    scaled = content.convert('RGBa').resize(tuple(extent), Image.Resampling.LANCZOS).convert('RGBA')
    picture = Image.new('RGBA', target)
    picture.alpha_composite(scaled, tuple(position))
    require(sum(picture.getchannel('A').histogram()[8:]) == sum(scaled.getchannel('A').histogram()[8:])
            and registration['visibleOwnComponentsClipped'] is False, 'Scaled native A>=8 pixels clipped')
    return picture, {'rawAlpha1To7Pixels': sum(histogram[1:8]),
        'contentCropOmittedAlpha1To7Pixels': omitted_low, 'contentCropDiscardedAlpha8Pixels': before - after,
        'rawRequested24pxMarginAchieved': min(margins) >= 24, 'rawVisibleMarginsLTRB': margins,
        'allRawLowAlphaSamplesPreservedInPaddedCell': True,
        'nativeFitUsesContentBoundsNotWholeCellAffine': True, 'scaledNativeAlpha8PixelsClipped': 0}


def audit(manifest_sha=None):
    manifest_path = HERE / 'manifest.json'
    require(manifest_path.is_file(), 'Pending actual cap405 native export: final manifest does not exist')
    frozen_sha = file_sha(manifest_path)
    require(manifest_sha is None or frozen_sha == manifest_sha, 'Pinned cap manifest SHA differs')
    manifest = load(manifest_path)
    source, source_rows, source_summary = source_probe()
    contract_path = verified_ref(manifest['sourceContract'])
    contract = load(contract_path)
    require(contract['items'] == source['resources'] and contract['sourceRecords'] == source_summary['sourceRecords']
            and len(manifest['items']) == TOTAL,
            'Final source contract/native census differs')
    require(manifest['capOuterCanvasExceptionsAllowed'] is False
            and manifest['convertedNativeResourceCount'] == TOTAL, 'Cap final scope/outer exceptions differ')
    require(len({item['nativePath'] for item in manifest['items']}) == TOTAL
            and {item['nativePath'] for item in manifest['items']} == set(source_rows), 'Native path set differs')
    native_keys, class_images, records, mother_groups = set(), {}, [], defaultdict(list)
    omitted_low_total = raw_low_total = 0
    for item in manifest['items']:
        original = source_rows[item['nativePath']]
        require(all(item[k] == original['record'][k] for k in ('itemId', 'category', 'resourceNumber', 'sourceName')),
                'Final item/category/resource/native catalog binding differs')
        before, raw = original['metadata'], original['bytes']
        require(item['sourceSha256'] == before['sha256'], 'Manifest source SHA differs')
        native_path = verified_ref(item)
        disk = native_path.read_bytes()
        after, picture = direct_dimg(disk)
        require(raw != disk and len(raw) == len(disk) and raw[:68] == disk[:68]
                and raw[before['payloadEnd']:] == disk[after['payloadEnd']:], 'Source/native nonpixel bytes or extent changed')
        require({k: v for k, v in before.items() if k not in ('sha256', 'encodedPixelSha256')}
                == {k: v for k, v in after.items() if k not in ('sha256', 'encodedPixelSha256')},
                'Complete observed native metadata differs')
        require(len(item['frames']) == 1, 'Final frame count differs')
        frame = item['frames'][0]
        require(frame.get('empty') is False and frame['classIndex'] == original['classIndex'], 'Native class/frame binding differs')
        for key in ('width', 'height', 'pixelMode', 'frameOffset', 'index'):
            require(frame[key] == after[key], 'Native/frame metadata differs: ' + key)
        require(frame['encodedPixelSha256'] == after['encodedPixelSha256']
                and frame['decodedRgbaSha256'] == sha(picture.tobytes()), 'Native payload/RGBA hashes differ')
        png_path = verified_ref(frame)
        with Image.open(png_path) as png:
            require(png.mode == 'RGBA' and png.size == picture.size and png.tobytes() == picture.tobytes(),
                    'Independent disk DIMG decode differs from disk PNG')
        histogram = picture.getchannel('A').histogram()
        require(histogram[0] > 0 and sum(histogram[8:]) > 0, 'Native icon lacks actual visible/transparent samples')
        require(frame['nativeAlphaExtrema'] == list(picture.getchannel('A').getextrema())
                and frame['nativeAlpha1To7Pixels'] == sum(histogram[1:8])
                and frame['nativeAlpha8To15Pixels'] == sum(histogram[8:16]), 'Recorded native Alpha statistics differ')
        key = (picture.size, sha(picture.tobytes()))
        require(key not in native_keys, 'Independent cap source classes collapsed into one native raster')
        native_keys.add(key)
        class_index = original['classIndex']
        class_images[class_index] = key
        origin = frame['derivedFrom']
        provenance_path = verified_ref(origin['provenance'])
        provenance = load(provenance_path)
        require(provenance['classIndex'] == class_index and provenance['sourcePositions'] == source['uniqueRgbaClasses'][class_index]['positions']
                and provenance['sourceDecodedRgbaSha256'] == original['sourceRgbaSha256'], 'Provenance source class differs')
        mother_path = verified_ref(provenance['mother'])
        require(origin['mother'] == provenance['mother'] and origin['generationRecord'] == provenance['generationRecord'],
                'Selected mother/generation lineage differs')
        generation_path = verified_ref(provenance['generationRecord'])
        generation = load(generation_path)
        require(generation['file'] == provenance['mother']['file'] and generation['sha256'] == provenance['mother']['sha256']
                and generation['tool'] == 'image_gen.imagegen' and generation['route'] == 'builtin'
                and generation['actualModel'] is None and generation['actualQuality'] is None,
                'Actual host mother evidence differs or hidden model/quality is falsely asserted')
        raw_path = verified_ref(provenance['rawUnmodifiedOwnershipCell'])
        padded_path = verified_ref(origin['paintedCell'])
        require(provenance['file'] == origin['paintedCell']['file'] and provenance['sha256'] == origin['paintedCell']['sha256'],
                'Padded provenance image identity differs')
        rectangle = tuple(provenance['cellExtraction']['sourceCellRectLTRB'])
        with Image.open(mother_path) as mother, Image.open(raw_path) as raw_cell, Image.open(padded_path) as padded:
            require(mother.mode == 'RGBA' and list(mother.size) == generation['nativeSize']
                    and list(mother.getchannel('A').getextrema()) == generation['alphaExtrema'], 'Mother actual extent/Alpha differs')
            left, top, right, bottom = rectangle
            require(0 <= left < right <= mother.width and 0 <= top < bottom <= mother.height
                    and raw_cell.mode == 'RGBA' and raw_cell.size == (right - left, bottom - top)
                    and raw_cell.tobytes() == mother.crop(rectangle).tobytes(), 'Complete ownership raw RGBA crop differs')
            expected_native, measurements = inspect_cell(provenance, raw_cell, padded, picture.size)
        require(direct_encode(expected_native, after['pixelMode']) == disk[68:],
                'Recorded raw content crop/resize does not produce actual encoded native payload')
        raw_low_total += measurements['rawAlpha1To7Pixels']
        omitted_low_total += measurements['contentCropOmittedAlpha1To7Pixels']
        mother_groups[mother_path].append({'classIndex': class_index, 'rectangle': rectangle, 'rawPath': raw_path,
                                         'generationRecord': provenance['generationRecord']})
        records.append({'nativePath': item['nativePath'], 'resourceNumber': item['resourceNumber'],
            'itemId': item['itemId'], 'classIndex': class_index, 'native': ref(native_path), 'decodedPng': ref(png_path),
            'nativeRgbaSha256': key[1], 'actualMetadata': after, 'exactNonpixelByteRangesHalfOpen': [[0, 68], [len(disk), len(disk)]],
            'completeMetadataAndNonpixelBytesPreserved': True, 'actualNativeDimgRgbaEqualsPng': True,
            'rawOwnershipCell': ref(raw_path), 'paddedCell': ref(padded_path), 'provenance': ref(provenance_path),
            'recordedContentFitToActualNativePayloadVerified': True, **measurements})
    require(len(records) == len(native_keys) == len(class_images) == TOTAL and len(mother_groups) == 17,
            'Final cap native/class/selected-mother census differs')
    gutter_path = verified_ref(manifest['motherGutterAudit'])
    gutter = load(gutter_path)
    require(gutter['visibleAlphaThreshold'] == 8 and gutter['actualRequiredEmptyCutGutterPx'] == 3,
            'Final ownership gutter threshold differs')
    by_mother = {row['mother']['file']: row for row in gutter['items']}
    require(len(by_mother) == 17, 'Final gutter audit selected mother census differs')
    mother_reports, checked_cuts = [], 0
    measured_by_class = {row['classIndex']: row for row in records}
    for path, owned in mother_groups.items():
        audit_row = by_mother[path.relative_to(ROOT).as_posix()]
        require(audit_row['mother'] == ref(path) and len(audit_row['cells']) == len(owned), 'Gutter mother/cell binding differs')
        with Image.open(path) as mother:
            reassembled = Image.new('RGBA', mother.size)
            alpha = mother.getchannel('A')
            rectangles, area = [], 0
            by_class = {cell['classIndex']: cell for cell in audit_row['cells']}
            for cell in owned:
                rectangle = cell['rectangle']
                left, top, right, bottom = rectangle
                require(by_class[cell['classIndex']]['sourceCellRectLTRB'] == list(rectangle), 'Audit/source ownership rectangle differs')
                measured = measured_by_class[cell['classIndex']]
                declared = by_class[cell['classIndex']]
                require(declared['visibleTransparentMarginsPx'] == measured['rawVisibleMarginsLTRB']
                        and declared['rawRequested24PxMarginsAchieved'] == measured['rawRequested24pxMarginAchieved']
                        and declared['lowAlphaTailCropPixels'] == measured['contentCropOmittedAlpha1To7Pixels'],
                        'Mother audit raw margin/lowAlpha count differs from actual cell')
                require(all(min(right, r[2]) <= max(left, r[0]) or min(bottom, r[3]) <= max(top, r[1]) for r in rectangles),
                        'Ownership rectangles overlap')
                rectangles.append(rectangle)
                area += (right - left) * (bottom - top)
                with Image.open(cell['rawPath']) as raw_cell:
                    reassembled.paste(raw_cell, (left, top))
            require(area == mother.width * mother.height and reassembled.tobytes() == mother.tobytes(),
                    '405 saved raw cells fail complete mother RGBA reassembly')
            row_tops = sorted({rect[1] for rect in rectangles})
            for cut in audit_row['ownershipCuts']:
                actual = cut['actual']
                require(cut['threshold'] == 8 and cut['requiredTrueEmptyCutGutterPx'] == 3
                        and cut['verifiedEmptyCutGutterOnAxis'] == [actual - 1, actual + 2], 'Recorded3px cut differs')
                if cut['axis'] == 'y':
                    band = (0, actual - 1, mother.width, actual + 2)
                    wide_band = (0, actual - 24, mother.width, actual + 24)
                    extent = mother.height
                    run_rectangle = lambda low, high: (0, low, mother.width, high)
                else:
                    require(cut['axis'] == 'x' and type(cut['row']) is int and 0 <= cut['row'] < len(row_tops), 'Invalid cut row/axis')
                    top = row_tops[cut['row']]
                    bottom = next(rect[3] for rect in rectangles if rect[1] == top)
                    band = (actual - 1, top, actual + 2, bottom)
                    wide_band = (actual - 24, top, actual + 24, bottom)
                    extent = mother.width
                    run_rectangle = lambda low, high: (low, top, high, bottom)
                require(sum(alpha.crop(band).histogram()[8:]) == 0, 'Actual internal3px cut contains Alpha>=8')
                wide_achieved = sum(alpha.crop(wide_band).histogram()[8:]) == 0
                require(wide_achieved == cut['requested48PixelCorridorAchieved'], 'Raw48px corridor warning differs from actual band')
                low, high = cut['completeActualEmptyRunOnAxis']
                require(0 <= low <= actual < high <= extent and cut['completeActualEmptyRunLengthPx'] == high - low
                        and sum(alpha.crop(run_rectangle(low, high)).histogram()[8:]) == 0,
                        'Declared complete low-Alpha empty corridor differs')
                require((low == 0 or sum(alpha.crop(run_rectangle(low - 1, low)).histogram()[8:]) > 0)
                        and (high == extent or sum(alpha.crop(run_rectangle(high, high + 1)).histogram()[8:]) > 0),
                        'Declared complete empty run is not bounded by actual visible pixels')
                checked_cuts += 1
            for edge in ((0, 0, mother.width, 1), (0, mother.height - 1, mother.width, mother.height),
                         (0, 0, 1, mother.height), (mother.width - 1, 0, mother.width, mother.height)):
                require(sum(alpha.crop(edge).histogram()[8:]) == 0, 'Visible paint touches actual outer canvas; no exception allowed')
            hist = alpha.histogram()
            mother_reports.append({'mother': ref(path), 'jobId': audit_row['jobId'], 'size': list(mother.size),
                'completeSavedCellCount': len(owned), 'allRgbaReassembledExactly': True, 'alphaHistogram256': hist,
                'alpha0Pixels': hist[0], 'alpha1To7Pixels': sum(hist[1:8]), 'alpha8To255Pixels': sum(hist[8:]),
                'rawRequested24pxMarginShortfallCells': sum(not measured_by_class[c['classIndex']]['rawRequested24pxMarginAchieved'] for c in owned),
                'rawRequested48pxCorridorShortfallCuts': sum(not c['requested48PixelCorridorAchieved'] for c in audit_row['ownershipCuts'])})
    verified_files, expanded, queue = {}, set(), [manifest_path, contract_path, HERE / 'source-records.json']
    def visit(value):
        if isinstance(value, dict):
            if isinstance(value.get('file'), str) and isinstance(value.get('sha256'), str):
                path = (ROOT / value['file']).resolve()
                require(path.is_relative_to(ROOT) and path.is_file(), 'Missing/outside referenced evidence file')
                key = str(path)
                if key not in verified_files:
                    verified_files[key] = file_sha(path)
                require(verified_files[key] == value['sha256'], 'Evidence graph file SHA differs: ' + str(path))
                if path.suffix == '.json' and path.is_relative_to(HERE):
                    queue.append(path)
            for nested in value.values():
                visit(nested)
        elif isinstance(value, list):
            for nested in value:
                visit(nested)
    while queue:
        path = queue.pop()
        if path not in expanded:
            expanded.add(path)
            visit(load(path))
    contacts = [{**ref(verified_ref(p)), 'actualViewByThisCheckerOperator': False,
                 'visualAcceptanceClaimed': False} for p in manifest['previews']]
    require(len(contacts) == len({p['file'] for p in contacts}) == 17, 'Native contact count/path uniqueness differs')
    delivery_path = verified_ref(manifest['deliveryReferenceList'])
    delivery = load(delivery_path)
    require(delivery['actualMotherCount'] == 17 and delivery['nativeDecodedImageCount'] == TOTAL,
            'Delivery actual-reference coverage differs')
    require(delivery['nativeContactCount'] == len(delivery['nativeContacts']) == 17
            and {p['image']['file'] for p in delivery['nativeContacts']} == {p['file'] for p in contacts},
            'Actual reference list/contact image coverage differs')
    contact_inputs = Counter(p['file'] for row in delivery['nativeContacts'] for p in row['directCompositionInputImages'])
    expected_contact_inputs = {row['decodedPng']['file'] for row in records}
    expected_contact_inputs.update(cls['sourcePng']['file'] for cls in source['uniqueRgbaClasses'])
    require(set(contact_inputs) == expected_contact_inputs and all(count == 1 for count in contact_inputs.values()),
            '17 contact input manifests do not cover each original/source and own native PNG exactly once')
    history = delivery['actualGenerationHistory']
    require(delivery['actualReturnedGenerationCount'] == len(history)
            and delivery['nonselectedActualMotherCount'] == sum(not row['selectedForNativeExport'] for row in history),
            'Actual/history selected-generation counts differ')
    history_files, selected_history_files, selected_request_classes = set(), set(), set()
    for row in history:
        path = verified_ref(row['image'])
        require(str(path) not in history_files, 'History counts the same actual mother more than once')
        history_files.add(str(path))
        if row['selectedForNativeExport']:
            selected_history_files.add(path)
        generation = load(verified_ref(row['generationRecord']))
        request = load(verified_ref(row['immutableRequest']))
        submission = load(verified_ref(row['actualSubmission']))['input']
        require(submission == request['input'] and generation['submission'] == row['actualSubmission']
                and generation['file'] == row['image']['file'] and generation['sha256'] == row['image']['sha256']
                and generation['generationCount'] == 1 and generation['tool'] == 'image_gen.imagegen'
                and generation['route'] == 'builtin' and generation['actualModel'] is None
                and generation['actualQuality'] is None, 'Actual cap history output/request/submission identity differs')
        expected_attachments = [str(Path(value).resolve()) for value in submission['referenced_image_paths']]
        attached = [str(verified_ref(value)) for value in row['referencesActuallyAttached']]
        require(attached == expected_attachments, 'History reference list does not match actual input attachment order')
        for attached_ref in row['referencesActuallyAttached']:
            if attached_ref.get('snapshotSourceRecord'):
                origin = load(verified_ref(attached_ref['snapshotSourceRecord']))
                require(origin['file'] == attached_ref['file'] and origin['sha256'] == attached_ref['sha256']
                        and origin['sourceAbsolutePath'] == attached_ref['sourceAbsolutePath'],
                        'Actual style snapshot cannot be traced to its recorded original F path/SHA')
            if attached_ref.get('compositeContainsOriginalImages'):
                members = attached_ref['compositeContainsOriginalImages']
                require([(c['classIndex'], c['nativePath']) for c in members]
                        == [(c['classIndex'], c['nativePath']) for c in request['cells']],
                        'Actual source contact member/slot list differs from immutable request')
                for member in members:
                    expected = source['uniqueRgbaClasses'][member['classIndex']]['sourcePng']
                    require(member['file'] == expected['file'] and member['sha256'] == expected['sha256'],
                            'Source contact member does not match direct-decoded original PNG')
        if row['selectedForNativeExport']:
            require(request['grid']['columns'] * request['grid']['rows'] == len(request['cells'])
                    and {cell['slot'] for cell in request['cells']} == set(range(len(request['cells']))),
                    'Selected immutable request has missing or duplicate grid slots')
            actual_cells = {cell['classIndex']: cell for cell in mother_groups[path]}
            audit_cells = {cell['classIndex']: cell for cell in by_mother[row['image']['file']]['cells']}
            for cell in request['cells']:
                index = cell['classIndex']
                require(index not in selected_request_classes and index in actual_cells,
                        'Selected immutable requests duplicate/miss an actual native class')
                selected_request_classes.add(index)
                original = source_rows[cell['nativePath']]
                require(original['classIndex'] == index
                        and all(cell[k] == original['record'][k] for k in ('itemId', 'category', 'resourceNumber', 'sourceName'))
                        and cell['sourceSize'] == source['uniqueRgbaClasses'][index]['size']
                        and cell['sourceDecodedRgbaSha256'] == original['sourceRgbaSha256']
                        and cell['sourcePositions'] == original['record']['positions']
                        and audit_cells[index]['slot'] == cell['slot']
                        and actual_cells[index]['generationRecord'] == row['generationRecord'],
                        'Actual raster class does not match its selected immutable source slot/catalog binding')
    require(selected_history_files == set(mother_groups), 'History selected-mother set differs from actual native derivation')
    require(selected_request_classes == set(range(TOTAL)), 'Selected immutable requests do not cover all405 source classes')
    check_receipt_ref = contact_receipt_ref = None
    check_receipt_path = HERE / 'native-export-check-20261127.json'
    contact_receipt_path = HERE / 'native-contact-observations-20261127.json'
    if check_receipt_path.exists() or contact_receipt_path.exists():
        require(check_receipt_path.is_file() and contact_receipt_path.is_file(), 'Cap final QA receipt pair incomplete')
        check_receipt_ref, contact_receipt_ref = ref(check_receipt_path), ref(contact_receipt_path)
        check_receipt, contact_receipt = load(check_receipt_path), load(contact_receipt_path)
        expected_manifest = {'file': manifest_path.relative_to(ROOT).as_posix(), 'sha256': frozen_sha}
        require(check_receipt['manifest'] == contact_receipt['manifest'] == expected_manifest
                and check_receipt['exitCode'] == 0 and check_receipt['beforeAndAfterBytesSizesAndMtimesEqual'] is True
                and check_receipt['filesChanged'] == check_receipt['filesCreated'] == check_receipt['filesDeleted'] == [],
                'Cap final read-only reproduction receipt does not pass or references another manifest')
        require(contact_receipt['readOnlyCheck'] == check_receipt_ref
                and contact_receipt['actualHostViewImageContactCount'] == 17
                and contact_receipt['comparedNativeResourceCount'] == TOTAL
                and contact_receipt['pendingNewTypeOrClippingBlockers'] == []
                and {p['file'] for p in contact_receipt['contacts']} == {p['file'] for p in contacts},
                'Cap delegated contact view receipt does not cover all final405 items/17 contacts')
        for contact in contact_receipt['contacts']:
            verified_ref(contact)
            require(contact['actualContactOpenedWithHostViewImage'] is True
                    and contact['sourceOwnLightAndOwnDarkActuallyCompared'] is True
                    and contact['newTypeOrClippingBlockerObserved'] is False,
                    'Cap contact receipt has an unopened/blocked actual contact')
        require(sum(p['nativeResourceCount'] for p in contact_receipt['contacts']) == TOTAL,
                'Cap contact receipt resource count differs')
        for path, record in ((check_receipt_path, check_receipt_ref), (contact_receipt_path, contact_receipt_ref)):
            verified_files[str(path.resolve())] = record['sha256']
    verified_ref(source_summary['sourceRecords'])
    verified_ref(source_summary['sourceSelection'])
    require(file_sha(manifest_path) == frozen_sha, 'Final cap manifest changed during independent audit')
    return {'schemaVersion': 1, 'id': 'native-cap-extra-v1-independent-readback',
        'auditedAt': datetime.now(timezone.utc).isoformat(), 'frozenManifest': ref(manifest_path),
        'sourceContract': ref(contract_path),
        'auditor': ref(Path(__file__).resolve()), 'pillowVersion': PILLOW_VERSION,
        'method': 'Direct struct DIMG/RGB565/BGRA and index parsing plus independent Pillow cap registration replay; no project codec/exporter/client imported',
        **source_summary, 'nativeDiskResources': TOTAL, 'nativeNonemptyFrames': TOTAL,
        'independentOwnNativeRgbaClasses': len(native_keys), 'sourceAliases': 0, 'sourceEmptyPositions': 0,
        'selectedRealMotherCount': 17, 'completeRawCellsReassembled': TOTAL,
        'rawRequested24pxMarginShortfallCells': sum(row['rawRequested24pxMarginShortfallCells'] for row in mother_reports),
        'rawRequested48pxCorridorShortfallCuts': sum(row['rawRequested48pxCorridorShortfallCuts'] for row in mother_reports),
        'internal3pxAlpha8EmptyCutsChecked': checked_cuts, 'outerCanvasExceptionsUsed': False,
        'rawAlpha1To7PixelsPreservedInRawAndPaddedCells': raw_low_total,
        'contentBoundsOmittedRawAlpha1To7PixelsFromNativeFit': omitted_low_total,
        'contentBoundsDiscardedRawAlpha8Pixels': 0, 'scaledNativeAlpha8PixelsClipped': 0,
        'nativeRegistration': 'A>=8 complete content bbox -> recorded .96 nominal uniform scale with integer extent rounding -> centered premultiplied LANCZOS -> original native mode; not frame whole-cell affine',
        'rawMotherAndCellLowAlphaNotClaimedAsAlpha0': True, 'verifiedEvidenceGraphFileCount': len(verified_files),
        'allMetadataRawOffsetsAndNonpixelBytesPreserved': True, 'actualNativePayloadAndPngRgbaVerified': True,
        'mothers': mother_reports, 'resources': records, 'contacts': contacts, 'actualReferenceList': ref(delivery_path),
        'readOnlyReproductionReceipt': check_receipt_ref, 'delegatedActualContactViewReceipt': contact_receipt_ref,
        'actualCapMotherGenerationHistoryCount': delivery['actualReturnedGenerationCount'],
        'nonselectedActualMotherCount': delivery['nonselectedActualMotherCount'],
        'existingCapFilesModifiedByChecker': False, 'imageModelInvokedByChecker': False,
        'originalProgramsExecuted': False, 'providedClientMutated': False, 'nativeRuntimeVerified': False,
        'visualAccepted': False, 'nativeTimingVerified': False, 'worldAnimationIncluded': False, 'fullGameArtComplete': False}


def write_reports(result):
    require(not REPORT.exists() and not REPORT_MD.exists(), 'Dated cap readback freeze report already exists; refusing overwrite')
    require(result['readOnlyReproductionReceipt'] is not None and result['delegatedActualContactViewReceipt'] is not None,
            'Dated cap freeze requires the completed same-manifest read-only check and delegated actual contact view receipts')
    REPORT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    lines = ['# cap405 独立磁盘回读（2026-11-27）', '',
        '405资源／405非空单帧／405独立完整RGBA类已用直接struct/Pillow程序核验。此检查器没有导入项目codec/exporter或执行原程序。', '',
        '| 对象 | SHA-256 |', '|---|---|',
        f'| cap manifest | `{result["frozenManifest"]["sha256"]}` |',
        f'| 独立回读JSON | `{file_sha(REPORT)}` |', '',
        f'- 405个原生文件保留原尺寸、mode、raw offset和全部非pixel字节；磁盘DIMG直接解码逐RGBA等于PNG。',
        f'- 405个完整raw格与24px真Alpha0包装内区逐RGBA相同，并完整重拼17张选中真实母图；内部{result["internal3pxAlpha8EmptyCutsChecked"]}个3px切带没有Alpha≥8，外边无例外。',
        f'- raw及包装格完整保留{result["rawAlpha1To7PixelsPreservedInRawAndPaddedCells"]:,}个Alpha1..7像素。',
        f'- cap原生注册采用Alpha≥8内容框后.96名义scale、尺寸取整及居中LANCZOS；框外{result["contentBoundsOmittedRawAlpha1To7PixelsFromNativeFit"]:,}个低Alpha尾样本不进入native，完整raw/pad仍保留。不能把该操作称为frame整格仿射或native无低Alpha省略。',
        '- 内容框裁切丢失Alpha≥8为0，缩放后原生画布裁失Alpha≥8为0。原24px／48px留白不足及真实Alpha分布逐母图保留。',
        f'- {result["verifiedEvidenceGraphFileCount"]:,}个证据文件SHA引用核验通过。选中17张母图与全部真实历史返回分列，不把选中数当总调用数。', '',
        '逐成图实际参考清单：[' + Path(result['actualReferenceList']['file']).name + ']('
            + (ROOT / result['actualReferenceList']['file']).as_posix() + ')。', '',
        '同一冻结清单的只读重放回执：[' + Path(result['readOnlyReproductionReceipt']['file']).name + ']('
            + (ROOT / result['readOnlyReproductionReceipt']['file']).as_posix() + ')；SHA `'
            + result['readOnlyReproductionReceipt']['sha256'] + '`。', '',
        'cap代理实际打开17张接触表的回执：[' + Path(result['delegatedActualContactViewReceipt']['file']).name + ']('
            + (ROOT / result['delegatedActualContactViewReceipt']['file']).as_posix() + ')；SHA `'
            + result['delegatedActualContactViewReceipt']['sha256'] + '`。', '',
        '本独立检查器未宣称实际打开17张接触表；接触表由cap代理另行实际查看。用户视觉验收、客户端运行、原时序、世界动画与整款完成均保持false。未修改cap目录/exporter、bundle、client或Git。', '',
        '只读复查：', '', '```powershell',
        "& 'C:\\Users\\luyua\\.codex\\runtimes\\agent-sprite-forge\\Scripts\\python.exe' -B scripts/verify-native-cap-extra-readback.py --manifest-sha256 "
            + result['frozenManifest']['sha256'], '```', '']
    REPORT_MD.write_text('\n'.join(lines), encoding='utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-only', action='store_true', help='Read real405 ZIP/source PNGs only; no report or native claim')
    parser.add_argument('--manifest-sha256')
    parser.add_argument('--write-report', action='store_true')
    args = parser.parse_args()
    require(not args.source_only or not args.write_report, 'Source-only probe cannot freeze a final native report')
    if args.source_only:
        _, _, summary = source_probe()
        print(json.dumps(summary | {'nativeExportClaimed': False, 'reportWritten': False}, ensure_ascii=False))
        return
    require(not args.write_report or args.manifest_sha256 is not None, 'Final cap freeze requires explicit actual manifest SHA')
    result = audit(args.manifest_sha256)
    if args.write_report:
        write_reports(result)
    print(json.dumps({key: result[key] for key in ('nativeDiskResources', 'independentOwnNativeRgbaClasses',
        'selectedRealMotherCount', 'completeRawCellsReassembled', 'internal3pxAlpha8EmptyCutsChecked',
        'rawAlpha1To7PixelsPreservedInRawAndPaddedCells', 'contentBoundsOmittedRawAlpha1To7PixelsFromNativeFit',
        'contentBoundsDiscardedRawAlpha8Pixels', 'scaledNativeAlpha8PixelsClipped', 'verifiedEvidenceGraphFileCount',
        'frozenManifest')}, ensure_ascii=False))
    if args.write_report:
        print(json.dumps({'report': ref(REPORT), 'readableReport': ref(REPORT_MD)}, ensure_ascii=False))


if __name__ == '__main__':
    main()
