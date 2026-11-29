"""Independent cladorn359 disk audit using direct struct/Pillow; no project imports.

Only this new checker and its dated docs report are writable. All cladorn exporter,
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

from PIL import Image, ImageDraw, __version__ as PILLOW_VERSION

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / 'assets/native-client-ui/cladorn-extra-v1'
REPORT = ROOT / 'docs/NATIVE_CLADORN_EXTRA_READBACK_20261127.json'
REPORT_MD = REPORT.with_suffix('.md')
ARCHIVE_SHA = 'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7'
PREFIX = 'QQTang-Local/runtime/client-patched/'
TOTAL = 359
OPAQUE_PATH = 'res/uiRes/icon/cladorn/cladorn568.img'
OPAQUE_SOURCE_SHA = 'c6d8fa2b43e379c48888a01d2005bf6a725580563e752fb5eb24e90d529256d3'
OPAQUE_TAIL_SHA = '6ded93a41d14a55d88af0af9b2d3d4324b397927bd9421c1877f8c1c134274e5'
BODY_PATH = 'object/cladorn/cladorn5_stand.img'
BODY_SOURCE_SHA = '3b68a23bebf40d318cc3e6cd8e0fa2480c52cf17ed9e3d58fa5921978fd562c3'
PLACEHOLDER_SHA = '0c6226925d1a1ce79b6ae0e40ad118ed75d04db134de81edd49fdfae7dc0454d'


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


def direct_pixels(payload, mode, width, height):
    require(mode in (3, 8), 'Unsupported declared pixel mode')
    pixels = width * height
    require(len(payload) == pixels * (4 if mode == 8 else 3), 'Declared payload extent differs')
    if mode == 8:
        return Image.frombytes('RGBA', (width, height), payload, 'raw', 'BGRA')
    rgba = bytearray()
    for packed, opacity in zip(struct.unpack_from('<' + str(pixels) + 'H', payload), payload[2 * pixels:], strict=True):
        rgba.extend((((packed >> 11) & 31) * 255 // 31,
                     ((packed >> 5) & 63) * 255 // 63,
                     (packed & 31) * 255 // 31, (min(32, opacity) * 255 + 16) // 32))
    return Image.frombytes('RGBA', (width, height), bytes(rgba))


def direct_dimg(data, native_path=None, source=False):
    """Parse one declared frame; only pinned568 may retain its opaque suffix."""
    require(len(data) >= 68 and data[:8] == b'QQF\x1aDIMG', 'DIMG signature/header differs')
    words = struct.unpack_from('<8I', data, 8)
    version, info_size, count, directions, unknown24, unknown28, canvas_w, canvas_h = words
    require(version in (65536, 65537) and info_size == 24 and count == directions == 1,
            'Unsupported cladorn one-frame DIMG structure')
    marker, x, y, mode, width, height, unknown_image = struct.unpack_from('<Iii4I', data, 40)
    require(marker == 0 and mode in (3, 8) and 0 < width <= 4096 and 0 < height <= 4096,
            'Unsupported/nonvisible cladorn frame')
    pixels = width * height
    end = 68 + pixels * (4 if mode == 8 else 3)
    require(end <= len(data), 'DIMG declared payload truncated')
    suffix = data[end:]
    if suffix:
        require(native_path == OPAQUE_PATH and version == 65537 and len(data) == 5228 and end == 4712
                and mode == 8 and (width, height, x, y, unknown_image) == (43, 27, 7, 15, 176)
                and len(suffix) == 516 and sha(suffix) == OPAQUE_TAIL_SHA,
                'Unallowlisted/changed DIMG opaque envelope')
        require(not source or sha(data) == OPAQUE_SOURCE_SHA, 'Pinned568 full original SHA differs')
    else:
        require(native_path != OPAQUE_PATH, 'Pinned568 opaque tail was removed')
    payload = data[68:end]
    picture = direct_pixels(payload, mode, width, height)
    metadata = {'version': version, 'frameInfoSize': info_size, 'frameCount': count, 'directions': directions,
        'unknownHeaderWordsAt24And28': [unknown24, unknown28], 'declaredCanvas': [canvas_w, canvas_h],
        'declaredCanvasWithinBound': 1 <= canvas_w <= 4096 and 1 <= canvas_h <= 4096,
        'index': 0, 'offset': 40, 'rawMarker': marker, 'frameOffset': [x, y], 'pixelMode': mode,
        'width': width, 'height': height, 'unknownImageHeaderWord': unknown_image, 'empty': False,
        'pixelDataOffset': 68, 'pixelByteLength': end - 68, 'payloadEnd': end,
        'encodedPixelSha256': sha(payload), 'byteLength': len(data), 'sha256': sha(data),
        'parsedByteLength': end, 'trailingByteLength': len(suffix),
        'trailingBytesSha256': sha(suffix) if suffix else None,
        'referenceOnlyOpaqueVersionedSuffix': bool(suffix)}
    return metadata, picture


def compare_source_metadata(actual, recorded):
    require(len(recorded['frames']) == 1, 'Source metadata frame count differs')
    for key in ('version', 'frameInfoSize', 'frameCount', 'directions', 'unknownHeaderWordsAt24And28',
                'declaredCanvas', 'declaredCanvasWithinBound', 'byteLength', 'sha256', 'parsedByteLength', 'trailingByteLength'):
        require(recorded[key] == actual[key], 'Actual source metadata differs: ' + key)
    for key in ('index', 'offset', 'rawMarker', 'frameOffset', 'pixelMode', 'width', 'height',
                'unknownImageHeaderWord', 'empty', 'pixelDataOffset', 'pixelByteLength', 'encodedPixelSha256'):
        require(recorded['frames'][0][key] == actual[key], 'Actual source frame metadata differs: ' + key)
    require(recorded['strictDeclaredStructureAccepted'] == (actual['trailingByteLength'] == 0)
            and recorded['referenceOnlyOpaqueVersionedSuffix'] == actual['referenceOnlyOpaqueVersionedSuffix']
            and recorded['trailingBytesSha256'] == actual['trailingBytesSha256'],
            'Source declared-only/complete structure flags or opaque suffix binding differ')
    if actual['trailingByteLength']:
        require(recorded['strictCompleteContainerAccepted'] is False and recorded['runtimeUsable'] is False,
                'Opaque suffix was relabeled complete-format/runtime accepted')


def direct_body_frames(data):
    require(sha(data) == BODY_SOURCE_SHA and data[:8] == b'QQF\x1aDIMG', 'Pinned body supplement source differs')
    version, info_size, count, directions, u24, u28, cw, ch = struct.unpack_from('<8I', data, 8)
    require((version, info_size, count, directions, cw, ch) == (65536, 24, 4, 4, 100, 100),
            'Body supplement declared geometry differs')
    frames, images, cursor = [], [], 40
    for index in range(count):
        require(cursor + 28 <= len(data), 'Body frame header truncated')
        offset = cursor
        marker, x, y, mode, width, height, unknown = struct.unpack_from('<Iii4I', data, cursor)
        require(marker == 0 and mode in (3, 8) and 0 < width < 4096 and 0 < height < 4096, 'Body frame declaration differs')
        cursor += 28
        length = width * height * (4 if mode == 8 else 3)
        require(cursor + length <= len(data), 'Body frame payload truncated')
        payload = data[cursor:cursor + length]
        frames.append({'index': index, 'offset': offset, 'rawMarker': marker, 'frameOffset': [x, y],
            'pixelMode': mode, 'width': width, 'height': height, 'unknownImageHeaderWord': unknown,
            'empty': False, 'pixelDataOffset': cursor, 'pixelByteLength': length, 'encodedPixelSha256': sha(payload)})
        images.append(direct_pixels(payload, mode, width, height))
        cursor += length
    require(cursor == len(data) == 15542, 'Body supplement has unparsed bytes')
    return frames, images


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


def body_and_source_contacts(source, rows, archive):
    body_ref = source['bodyGeometrySupplements']
    require(len(body_ref) == 1, 'Expected one item-owned body geometry supplement')
    evidence_path = verified_ref(body_ref[0])
    evidence = load(evidence_path)
    require(evidence['sourceArchiveMember'] == PREFIX + BODY_PATH and evidence['nativePath'] == BODY_PATH
            and evidence['sourceSha256'] == BODY_SOURCE_SHA and evidence['selectedFrameIndex'] == 1
            and evidence['worldAnimationExported'] is False and evidence['sourceProgramsExecuted'] is False,
            'Body supplement source/frame/scope binding differs')
    raw = archive.read(PREFIX + BODY_PATH)
    frames, pictures = direct_body_frames(raw)
    require(evidence['metadata']['frames'] == frames and evidence['metadata']['version'] == 65536
            and evidence['metadata']['frameCount'] == evidence['metadata']['directions'] == 4
            and evidence['metadata']['sha256'] == BODY_SOURCE_SHA
            and evidence['metadata']['trailingByteLength'] == 0 and evidence['selectedFrame'] == frames[1],
            'Direct body supplement metadata differs')
    body_picture = pictures[1]
    require(body_picture.size == (49, 30) and frames[1]['frameOffset'] == [26, 59], 'Selected body frame geometry differs')
    body_png = verified_ref(evidence['sourcePng'])
    with Image.open(body_png) as png:
        require(png.mode == 'RGBA' and png.size == body_picture.size and png.tobytes() == body_picture.tobytes(),
                'Selected item-owned body PNG differs from direct ZIP decode')
    placeholder = archive.read(PREFIX + 'res/uiRes/icon/cladorn/cladorn5.img')
    require(placeholder == archive.read(PREFIX + 'res/uiRes/icon/cap/cap52.img')
            and sha(placeholder) == PLACEHOLDER_SHA and rows['res/uiRes/icon/cladorn/cladorn5.img']['classIndex'] == 2,
            'Cross-category old placeholder collision differs')
    groups_path = HERE / 'source-job-groups.json'
    groups = load(groups_path)['groups']
    require(len(groups) == 15 and [g['grid']['cellCount'] for g in groups] == [24] * 12 + [25, 25, 21],
            'Source exact-grid page census differs')
    seen, display = set(), {}
    for page, group in enumerate(groups, 1):
        cells, originals, grid = group['cells'], group['sourceContactOriginals'], group['grid']
        require(group['jobId'] == f'cladorn-{page:02}' and grid['columns'] * grid['rows'] == len(cells) == len(originals)
                and grid['order'] == 'row-major', 'Source grid identity/cell count differs')
        sheet = Image.new('RGB', (grid['columns'] * 230, grid['rows'] * 230), '#eee8dc')
        draw = ImageDraw.Draw(sheet)
        for ordinal, (cell, original) in enumerate(zip(cells, originals, strict=True)):
            index = cell['classIndex']
            require(index not in seen and cell['slot'] == ordinal and original['classIndex'] == index,
                    'Source contact original/class/slot order differs')
            seen.add(index)
            cls = source['uniqueRgbaClasses'][index]
            native_row = rows[cell['nativePath']]['record']
            require(all(cell[k] == native_row[k] for k in ('nativePath', 'itemId', 'category', 'resourceNumber', 'sourceName'))
                    and cell['sourceSize'] == cls['size'] and cell['sourcePositions'] == cls['positions']
                    and cell['sourceDecodedRgbaSha256'] == cls['decodedRgbaSha256']
                    and cell['sourceCatalogBindings'] == [{k: native_row[k] for k in ('nativePath', 'itemId', 'category', 'resourceNumber', 'sourceName')}],
                    'Source group explicit catalog/class binding differs')
            expected = evidence['sourcePng'] if index == 2 else cls['sourcePng']
            require((original['file'], original['sha256']) == (expected['file'], expected['sha256']),
                    'Source composite listed a wrong displayed original (including cladorn5 body)')
            picture_path = verified_ref(original)
            display[index] = original
            with Image.open(picture_path) as png:
                picture = png.convert('RGBA')
            display_size = list(picture.size)
            scale = min(3, 162 / picture.width, 164 / picture.height)
            picture = picture.resize((round(picture.width * scale), round(picture.height * scale)), Image.Resampling.NEAREST)
            left, top = ordinal % grid['columns'] * 230, ordinal // grid['columns'] * 230
            sheet.paste(picture, (left + (230 - picture.width) // 2, top + 34 + (164 - picture.height) // 2), picture)
            draw.text((left + 5, top + 4), f'C{index:03} {cell["nativePath"].split("/")[-1]}', fill='#243d3a')
            draw.text((left + 5, top + 20), f'{display_size}  aliases:{len(cls["positions"])}', fill='#243d3a')
            draw.text((left + 5, top + 208), f'first offset {cls["positions"][0]["frameOffset"]}', fill='#243d3a')
        with Image.open(verified_ref(group['sourceContact'])) as contact:
            require(contact.mode == 'RGB' and contact.size == sheet.size and contact.tobytes() == sheet.tobytes(),
                    'Source contact actual RGB composition differs from its displayed-original list')
    require(seen == set(range(TOTAL)), 'Source page contacts do not cover all359 independent classes')
    return {'sourceGroups': ref(groups_path), 'sourceContactPngsRecomposedExactly': len(groups),
        'sourceDisplayedOriginalPngsVerified': len(display), 'item5OldCrossCategoryPlaceholderVerified': True,
        'item5OwnBodySupplementEvidence': ref(evidence_path), 'item5OwnBodySupplementPng': ref(body_png),
        'item5BodySelectedFrameIndex': 1, 'item5Cap52OwnArtworkReuseAllowed': False}


def source_probe():
    source_path = HERE / 'source-records.json'
    source = load(source_path)
    resources, classes = source['resources'], source['uniqueRgbaClasses']
    require(len(resources) == len(classes) == source['sourceResourceCount'] == TOTAL
            and source['declaredFramePositions'] == source['decodedNonemptyPositions'] == source['independentRgbaClasses'] == TOTAL,
            'Source359 census differs')
    archive_path = verified_ref(source['sourceArchive'])
    require(file_sha(archive_path) == ARCHIVE_SHA, 'Fixed ZIP SHA differs')
    selection_path = verified_ref(source['selection'])
    selection = load(selection_path)
    require(selection['originalNativePathCount'] == 365 and selection['excludedAlreadyPreparedCount'] == 6,
            'Cladorn365 minus6 selection census differs')
    catalog = load(verified_ref(selection['catalog']))
    previous = load(verified_ref(selection['alreadyPreparedInventoryManifest']))
    previous_cladorns = {item['nativePath']: item for item in previous['items']
                     if item['nativePath'].casefold().startswith('res/uires/icon/cladorn/')}
    require(len(previous_cladorns) == 6 and set(previous_cladorns) == set(selection['excludedNativePaths']),
            'Old6 explicit cladorn exclusions differ')
    selection_rows = {row['nativePath']: row for row in selection['resources']}
    catalog_rows = {row['item_id']: row for row in catalog['items'] if row['category'] == 'cladorn'}
    require(len(selection_rows) == TOTAL and len(catalog_rows) == 365, 'Selection/catalog cladorn path census differs')
    package = verified_ref(source['sourcePackage'])
    index_path = verified_ref(source['sourceIndex'])
    index_bytes = index_path.read_bytes()
    paths = direct_index(index_bytes, package.stat().st_size)
    require(not any(p.startswith('res/uires/icon/cladorn/') for p in paths), 'Unexpected packed cladorn mirror')
    class_positions = defaultdict(list)
    source_keys, rows, modes, versions = set(), {}, Counter(), Counter()
    with zipfile.ZipFile(archive_path) as archive:
        actual_cladorn_members = {name for name in archive.namelist()
                              if name.startswith(PREFIX + 'res/uiRes/icon/cladorn/') and name.endswith('.img')}
        require(len(actual_cladorn_members) == 365, 'Actual ZIP cladorn path census differs')
        index_record = selection['sourceArchiveRestorationIndex']
        restored_raw = archive.read(index_record['member'])
        require(sha(restored_raw) == index_record['sha256'] == catalog['sourceMemberSha256']
                and index_record['member'] == catalog['sourceMember']
                and catalog['sourceArchiveSha256'] == ARCHIVE_SHA, 'Explicit catalog restoration index differs')
        restored_items = {row['item_id']: row for row in json.loads(restored_raw)['items']}
        native_paths = {name[len(PREFIX):] for name in actual_cladorn_members}
        require(set(selection_rows) | set(previous_cladorns) == native_paths
                and not set(selection_rows).intersection(previous_cladorns), '359 plus old6 paths do not close over actual365')
        for native_path, item in previous_cladorns.items():
            require(sha(archive.read(PREFIX + native_path)) == item['sourceSha256'], 'Old exclusion source SHA differs')
        require(sha(archive.read(PREFIX + 'data/object.idx')) == source['sourceIndex']['sha256']
                and archive.getinfo(PREFIX + 'data/object.pkg').file_size == package.stat().st_size,
                'Recorded index/package are not from fixed ZIP')
        require(len({r['nativePath'] for r in resources}) == TOTAL, 'Duplicate native path in source records')
        for original in resources:
            require(original['sourceLoose'] is True and original['sourcePacked'] is False
                    and original['declaredFramePositions'] == original['decodedNonemptyPositions'] == 1,
                    'Unexpected cladorn source position or storage class')
            catalog_row = catalog_rows[original['itemId']]
            restored = restored_items[original['itemId']]
            fields = ('item_id', 'category', 'resource_id', 'name', 'description', 'installed_files')
            require(all(original['catalogRecord'][k] == catalog_row[k] == restored[k] for k in fields)
                    and original['category'] == catalog_row['category'] == 'cladorn'
                    and original['resourceNumber'] == catalog_row['resource_id']
                    and original['sourceName'] == catalog_row['name']
                    and original['sourceDescription'] == catalog_row['description']
                    and original['nativePath'] in catalog_row['installed_files'], 'Explicit item/category/resource/native binding differs')
            require(all(selection_rows[original['nativePath']][k] == original[k]
                        for k in ('itemId', 'category', 'resourceNumber', 'sourceName', 'sourceDescription', 'sourceSha256')),
                    'Source records differ from selected catalog source tuple')
            member = original['sourceArchiveMember']
            require(member == PREFIX + original['nativePath'] and member in actual_cladorn_members,
                    'Source native/archive-member binding differs')
            raw = archive.read(member)
            actual, picture = direct_dimg(raw, original['nativePath'], source=True)
            compare_source_metadata(actual, original['metadata'])
            require(actual['sha256'] == original['sourceSha256'], 'Source file SHA differs')
            require(len(original['positions']) == 1 and original['positions'][0]['empty'] is False,
                    'Source cladorn unexpectedly empty or multiframe')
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
            require(source_key not in source_keys, 'Source359 contains an unrecorded exactRGBA alias')
            source_keys.add(source_key)
            class_positions[index].append(binding)
            modes[actual['pixelMode']] += 1
            versions[actual['version']] += 1
            rows[original['nativePath']] = {'record': original, 'metadata': actual, 'bytes': raw,
                                          'sourceRgbaSha256': source_key[1], 'classIndex': index}
        body_summary = body_and_source_contacts(source, rows, archive)
    require(set(class_positions) == set(range(TOTAL))
            and all(classes[i]['positions'] == class_positions[i] for i in range(TOTAL)),
            'Source class position lists or aliases differ')
    require(dict(modes) == {3: 315, 8: 44} and dict(versions) == {65536: 315, 65537: 44},
            'Observed cladorn version/mode distribution differs')
    return source, rows, {'sourceRecords': ref(source_path), 'sourceSelection': ref(selection_path),
        'sourceArchiveSha256': ARCHIVE_SHA, 'sourceResources': TOTAL, 'sourceNonemptyPositions': TOTAL,
        'sourceCompleteRgbaClasses': len(source_keys), 'sourceLooseResources': TOTAL, 'sourcePackedResources': 0,
        'sourcePixelModeCounts': dict(modes), 'sourceVersionCounts': dict(versions),
        'sourceDeclaredFrameRangesAndExactRgbaVerified': True, 'sourceSuffixBytes': 516,
        'sourceZeroSuffixResources': 358, 'sourceDeclaredFrameOnlyOpaqueSuffixResources': 1,
        'sourceOpaqueSuffixPath': OPAQUE_PATH, 'sourceOpaqueSuffixFullOriginalSha256': OPAQUE_SOURCE_SHA,
        'sourceOpaqueSuffixSha256': OPAQUE_TAIL_SHA, 'sourceCompleteOpaqueContainerVerified': False,
        'opaqueTailSemanticsVerified': False, 'containerNormalizationPerformed': False,
        'sourceIndexParsedIndependently': True, 'sourceIndexEntryCount': len(paths), 'packedCladornMirrors': 0,
        'explicitArchiveCatalogBindingsVerified': TOTAL, 'source365EqualsSelected359PlusExcluded6': True, **body_summary}


def direct_encode(picture, mode):
    values = struct.iter_unpack('4B', picture.tobytes())
    if mode == 8:
        return bytes(value for r, g, b, a in values for value in (b, g, r, a))
    require(mode == 3, 'Unsupported actual cladorn pixel mode')
    colors, alpha = bytearray(), bytearray()
    for r, g, b, a in values:
        value = ((r * 31 + 127) // 255 << 11) | ((g * 63 + 127) // 255 << 5) | ((b * 31 + 127) // 255)
        colors.extend(struct.pack('<H', value))
        alpha.append((a * 32 + 127) // 255)
    return bytes(colors + alpha)


def inspect_cell(provenance, raw, padded, target):
    """Measure preserved raw/pad and cladorn's explicit content-only native fit."""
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
            'Recorded cladorn native scale differs from explicit .96 fit')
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


def verify_native_contacts(manifest):
    groups = {g['jobId']: g for g in load(HERE / 'source-job-groups.json')['groups']}
    natives = {item['nativePath']: item for item in manifest['items']}
    require(len(manifest['previews']) == 15 and {p['jobId'] for p in manifest['previews']} == set(groups),
            'Native contact page identity differs')
    for preview in manifest['previews']:
        group = groups[preview['jobId']]
        originals = {p['classIndex']: p for p in group['sourceContactOriginals']}
        columns, rows = group['grid']['columns'], group['grid']['rows']
        sheet = Image.new('RGB', (columns * 224, rows * 360), '#eee8dc')
        draw = ImageDraw.Draw(sheet)
        for ordinal, cell in enumerate(group['cells']):
            source_png = verified_ref(originals[cell['classIndex']])
            native_png = verified_ref(natives[cell['nativePath']]['frames'][0])
            left, top = ordinal % columns * 224, ordinal // columns * 360
            for row, (path, background, label) in enumerate([
                    (source_png, '#eee8dc', 'body-ref-f1' if cell['resourceNumber'] == 5 else 'source'),
                    (native_png, '#eee8dc', 'own-light'), (native_png, '#173e36', 'own-dark')]):
                y = top + row * 120
                draw.rectangle((left, y, left + 223, y + 119), fill=background)
                with Image.open(path) as image:
                    picture = image.convert('RGBA')
                scale = min(2, 204 / picture.width, 92 / picture.height)
                picture = picture.resize((max(1, round(picture.width * scale)), max(1, round(picture.height * scale))),
                                         Image.Resampling.NEAREST)
                sheet.paste(picture, (left + (224 - picture.width) // 2, y + 23 + (92 - picture.height) // 2), picture)
                draw.text((left + 4, y + 4), f'{label} C{cell["classIndex"]:03} r{cell["resourceNumber"]}',
                          fill='#f7efd8' if row == 2 else '#243d3a')
        with Image.open(verified_ref(preview)) as actual:
            require(actual.mode == 'RGB' and actual.size == sheet.size and actual.tobytes() == sheet.tobytes(),
                    'Native source/light/dark contact composition differs from actual PNG inputs')
    return groups


def verify_request_selection(groups, manifest, history):
    originals, known = {}, {}
    for job_id, group in groups.items():
        request_path = HERE / ('imagegen-job-' + job_id + '.json')
        job = load(request_path)
        require(job['jobId'] == job_id and job['category'] == 'cladorn' and job['grid'] == group['grid']
                and len(job['cells']) == len(group['cells']), 'Original request/source group identity differs')
        notes = load(verified_ref(job['sourceSemanticPage']))
        require(notes['jobId'] == job_id and notes['actualSourceContactOpened'] is True
                and notes['sourceContact'] == group['sourceContact'], 'Original semantic observation is unbound/unviewed')
        for cell, source_cell in zip(job['cells'], group['cells'], strict=True):
            require(all(cell[k] == value for k, value in source_cell.items())
                    and cell['sourceVisualObservation'] == notes['classes'][str(cell['classIndex'])]['sourceVisualObservation']
                    and cell['ownArtworkRequest'] == notes['classes'][str(cell['classIndex'])]['ownArtworkRequest'],
                    'Immutable source request differs from its exact observed source class')
        refs = job['referencesInActualAttachmentOrder']
        require(len(refs) == 4 and [Path(r['file']).name for r in refs[:3]]
                == ['01-mail-event.png', 'team-ui-v2.png', 'character-calligrapher-style.png']
                and refs[-1] == group['sourceContact'], 'Original body request required four-image input differs')
        require(job['input'] == {'prompt': verified_ref(job['prompt']).read_text(encoding='utf-8'),
            'referenced_image_paths': [str(verified_ref(r)) for r in refs], 'transparent_background': True},
            'Original immutable actual input differs from prompt/real image files')
        for attached, origin in zip(refs[:3], job['styleSnapshotSources'], strict=True):
            source_record = load(verified_ref(origin['sourceRecord']))
            require(origin['snapshot'] == attached and source_record['file'] == attached['file']
                    and source_record['sha256'] == attached['sha256']
                    and source_record['sourceAbsolutePath'] == origin['sourceAbsolutePath'],
                    'Original request style snapshot/source identity differs')
        originals[job_id] = job
        known[job_id] = job
    registry_path = HERE / 'fix-generation-jobs.json'
    fixes = load(registry_path)['jobs'] if registry_path.is_file() else []
    for fix in fixes:
        job_id = fix['jobId']
        require(job_id not in known and load(HERE / ('imagegen-job-' + job_id + '.json')) == fix,
                'Repair registry does not match individually issued immutable request')
        original = originals[fix['repairsJobId']]
        require(fix['cells'] == original['cells'] and fix['grid'] == original['grid']
                and fix['originalFailedMother'] == ref(ROOT / original['motherOutput'])
                and fix['originalGenerationRecord'] == ref(ROOT / original['generationRecordOutput']),
                'Repair source classes or actual original mother binding differs')
        target = fix.get('actualEditTargetMother', fix['originalFailedMother'])
        require(fix['referencesInActualAttachmentOrder'][0] == target, 'Repair actual edit target not first actual attachment')
        verified_ref(target)
        known[job_id] = fix
    choices = {}
    pending = [(path, load(path)) for path in sorted((HERE / 'repair-request-selections').glob('*.json'))]
    while pending:
        remaining, progressed = [], False
        for path, choice in pending:
            previous = choices.get(choice['paintJobId'])
            if choice.get('supersedesRequest') != (previous['request'] if previous else None):
                remaining.append((path, choice))
                continue
            require(choice['fixJobId'] in known and known[choice['fixJobId']]['repairsJobId'] == choice['paintJobId']
                    and choice['request'] == ref(HERE / ('imagegen-job-' + choice['fixJobId'] + '.json')),
                    'Explicit repair choice differs from immutable issued request')
            choices[choice['paintJobId']] = {**choice, 'selectionRecord': ref(path)}
            progressed = True
        require(progressed, 'Repair choices conflict or omit an explicit superseded predecessor')
        pending = remaining
    selected_history = {row['sourceJobId']: row for row in history if row['selectedForNativeExport']}
    require(len(selected_history) == 15 and set(selected_history) == set(originals), 'Selected history missing/duplicate source pages')
    selection_path = HERE / 'selected-mothers.json'
    selection = load(selection_path) if selection_path.is_file() else {'overrides': {}}
    require(set(selection['overrides']) == set(choices), 'Latest explicit repair is pending, omitted or selected without authorization')
    if choices:
        require(manifest['selectedMothers'] == ref(selection_path)
                and selection['pendingReturnedRepairs'] == selection['pendingTechnicalRepairs'] == selection['pendingSemanticReviews'] == [],
                'Final mother selection still has a pending actual/technical/semantic repair')
    actual_outputs = {}
    for path in sorted(HERE.glob('imagegen-job-*.json')):
        job = load(path)
        require(job['jobId'] in known and known[job['jobId']] == job, 'Orphaned/unregistered immutable original/repair request')
        if all((ROOT / job[key]).is_file() for key in ('motherOutput', 'generationRecordOutput')):
            require(job['motherOutput'] not in actual_outputs, 'Duplicate real output claimed by multiple immutable requests')
            actual_outputs[job['motherOutput']] = job['jobId']
    require(set(actual_outputs) == {row['image']['file'] for row in history}, 'Actual history omits/duplicates a retained real return')
    for paint_id, original in originals.items():
        selected = selected_history[paint_id]
        choice = choices.get(paint_id)
        expected_id = choice['fixJobId'] if choice else paint_id
        require(selected['jobId'] == expected_id, 'Native export ignored latest explicit repair choice')
        if not choice:
            continue
        fix, override = known[expected_id], selection['overrides'][paint_id]
        require(override['fixJobId'] == expected_id and override['mother'] == selected['image']
                and override['generationRecord'] == selected['generationRecord']
                and override['repairJobFile'] == choice['request']
                and override['requestSelectionRecord'] == choice['selectionRecord'], 'Actual selected repair evidence differs')
        if fix.get('semanticCorrections'):
            review_ref = override['semanticCorrectionReview']
            review = load(verified_ref(review_ref))
            require(review_ref in manifest['semanticRepairCriterionReviews']
                    and review['actualReturnedImageOpened'] is True and review['criterionChecksPassed'] is True
                    and review['reviewedClassIndexes'] == sorted(c['classIndex'] for c in fix['semanticCorrections'])
                    and review['mother'] == selected['image'] and review['generationRecord'] == selected['generationRecord'],
                    'Semantic repair has no actual-return criterion review')
    return {'originalImmutableRequestsVerified': len(originals), 'issuedImmutableRepairsVerified': len(fixes),
        'latestExplicitSelectedRepairsVerified': len(choices), 'retainedActualReturnsExactlyCovered': len(actual_outputs)}


def audit(manifest_sha=None):
    manifest_path = HERE / 'manifest.json'
    require(manifest_path.is_file(), 'Pending actual cladorn359 native export: final manifest does not exist')
    frozen_sha = file_sha(manifest_path)
    require(manifest_sha is None or frozen_sha == manifest_sha, 'Pinned cladorn manifest SHA differs')
    manifest = load(manifest_path)
    source, source_rows, source_summary = source_probe()
    contract_path = verified_ref(manifest['sourceContract'])
    contract = load(contract_path)
    require(contract['items'] == source['resources'] and contract['sourceRecords'] == source_summary['sourceRecords']
            and len(manifest['items']) == TOTAL,
            'Final source contract/native census differs')
    require(manifest['outerCanvasExceptionsAllowed'] is False
            and manifest['convertedNativeResourceCount'] == TOTAL, 'Cladorn final scope/outer exceptions differ')
    require(contract['sourceOpaqueSuffixContract'] == manifest['sourceOpaqueSuffixContract'] == source['sourceOpaqueSuffixContract']
            and contract['opaqueSuffixSemanticsVerified'] is False
            and contract['sourceCompleteOpaqueContainerVerified'] is False
            and contract['containerNormalizationPerformed'] is manifest['containerNormalizationPerformed'] is False
            and contract['bodyGeometrySupplements'] == manifest['bodyGeometrySupplements'] == source['bodyGeometrySupplements']
            and contract['crossCategoryCapArtworkReused'] is manifest['crossCategoryCapArtworkReused'] is False,
            'Final opaque/body source scope or no-normalization contract differs')
    opaque_proof = load(verified_ref(manifest['opaqueTailStaticEnvelopeProof']))
    require(contract['opaqueTailStaticEnvelopeProof'] == manifest['opaqueTailStaticEnvelopeProof']
            and opaque_proof['artworkFileWrittenByTest'] is False
            and opaque_proof['sourceVersionChanged'] is False
            and opaque_proof['sourceCompleteContainerVerified'] is False
            and opaque_proof['opaqueTailSemanticsVerified'] is False
            and opaque_proof['sourceWholeSha256'] == OPAQUE_SOURCE_SHA
            and opaque_proof['sourceTailSha256'] == OPAQUE_TAIL_SHA,
            'Static opaque-envelope proof was mislabeled as artwork or format/runtime acceptance')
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
        after, picture = direct_dimg(disk, item['nativePath'])
        require(raw != disk and len(raw) == len(disk) and raw[:68] == disk[:68]
                and raw[before['payloadEnd']:] == disk[after['payloadEnd']:], 'Source/native nonpixel bytes or extent changed')
        require({k: v for k, v in before.items() if k not in ('sha256', 'encodedPixelSha256')}
                == {k: v for k, v in after.items() if k not in ('sha256', 'encodedPixelSha256')},
                'Complete observed native metadata differs')
        if item['nativePath'] == OPAQUE_PATH:
            tail = item['preservedOpaqueTail']
            require(tail['sourceVersion'] == 65537 and tail['fullSourceSha256'] == OPAQUE_SOURCE_SHA
                    and tail['fullSourceByteLength'] == 5228 and tail['declaredPrefixByteLength'] == 4712
                    and tail['pixelRangeHalfOpen'] == [68, 4712] and tail['tailRangeHalfOpen'] == [4712, 5228]
                    and tail['trailingByteLength'] == 516
                    and tail['trailingBytesSha256'] == tail['outputTrailingBytesSha256'] == OPAQUE_TAIL_SHA
                    and tail['sourceTailBytesExactlyPreserved'] is True
                    and tail['containerVersionChanged'] is False
                    and tail['opaqueTailSemanticsVerified'] is False
                    and tail['sourceCompleteContainerVerified'] is False
                    and tail['nativeRuntimeVerified'] is False,
                    'Actual pinned568 preserved-opaque-tail metadata differs or is overstated')
        else:
            require(not item.get('preservedOpaqueTail'), 'Opaque suffix exception applied to another native resource')
        if item['resourceNumber'] == 5:
            require(item['sourceInventoryIsCrossCategoryPlaceholderAlias'] is True and item['cap52OwnArtworkReused'] is False
                    and item['actualBodyGeometryReference'] == source_summary['item5OwnBodySupplementEvidence'],
                    'Body5 reused/misidentified its cap52 placeholder instead of item-owned body geometry')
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
        require(key not in native_keys, 'Independent cladorn source classes collapsed into one native raster')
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
        require(direct_encode(expected_native, after['pixelMode']) == disk[68:after['payloadEnd']],
                'Recorded raw content crop/resize does not produce actual encoded native payload')
        raw_low_total += measurements['rawAlpha1To7Pixels']
        omitted_low_total += measurements['contentCropOmittedAlpha1To7Pixels']
        mother_groups[mother_path].append({'classIndex': class_index, 'rectangle': rectangle, 'rawPath': raw_path,
                                         'generationRecord': provenance['generationRecord']})
        records.append({'nativePath': item['nativePath'], 'resourceNumber': item['resourceNumber'],
            'itemId': item['itemId'], 'classIndex': class_index, 'native': ref(native_path), 'decodedPng': ref(png_path),
            'nativeRgbaSha256': key[1], 'actualMetadata': after,
            'exactNonpixelByteRangesHalfOpen': [[0, 68], [after['payloadEnd'], len(disk)]],
            'preservedOpaqueTail': item.get('preservedOpaqueTail'),
            'completeMetadataAndNonpixelBytesPreserved': True, 'actualNativeDimgRgbaEqualsPng': True,
            'rawOwnershipCell': ref(raw_path), 'paddedCell': ref(padded_path), 'provenance': ref(provenance_path),
            'recordedContentFitToActualNativePayloadVerified': True, **measurements})
    require(len(records) == len(native_keys) == len(class_images) == TOTAL and len(mother_groups) == 15,
            'Final cladorn native/class/selected-mother census differs')
    gutter_path = verified_ref(manifest['motherGutterAudit'])
    gutter = load(gutter_path)
    require(gutter['visibleAlphaThreshold'] == 8 and gutter['actualRequiredEmptyCutGutterPx'] == 3,
            'Final ownership gutter threshold differs')
    by_mother = {row['mother']['file']: row for row in gutter['items']}
    require(len(by_mother) == 15, 'Final gutter audit selected mother census differs')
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
                    '359 saved raw cells fail complete mother RGBA reassembly')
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
    groups = verify_native_contacts(manifest)
    contacts = [{**ref(verified_ref(p)), 'actualViewByThisCheckerOperator': False,
                 'visualAcceptanceClaimed': False} for p in manifest['previews']]
    require(len(contacts) == len({p['file'] for p in contacts}) == 15, 'Native contact count/path uniqueness differs')
    delivery_path = verified_ref(manifest['deliveryReferenceList'])
    delivery = load(delivery_path)
    require(delivery['actualMotherCount'] == 15 and delivery['nativeDecodedImageCount'] == TOTAL,
            'Delivery actual-reference coverage differs')
    require(delivery['nativeContactCount'] == len(delivery['nativeContacts']) == 15
            and {p['image']['file'] for p in delivery['nativeContacts']} == {p['file'] for p in contacts},
            'Actual reference list/contact image coverage differs')
    contact_inputs = Counter(p['file'] for row in delivery['nativeContacts'] for p in row['directCompositionInputImages'])
    expected_contact_inputs = {row['decodedPng']['file'] for row in records}
    expected_contact_inputs.update(p['file'] for group in groups.values() for p in group['sourceContactOriginals'])
    require(set(contact_inputs) == expected_contact_inputs and all(count == 1 for count in contact_inputs.values()),
            '15 contact input manifests do not cover each original/source and own native PNG exactly once')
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
                and generation['actualQuality'] is None, 'Actual cladorn history output/request/submission identity differs')
        expected_attachments = [str(Path(value).resolve()) for value in submission['referenced_image_paths']]
        attached = [str(verified_ref(value)) for value in row['referencesActuallyAttached']]
        require(attached == expected_attachments, 'History reference list does not match actual input attachment order')
        for attached_ref in row['referencesActuallyAttached']:
            if attached_ref.get('snapshotSourceRecord'):
                origin = load(verified_ref(attached_ref['snapshotSourceRecord']))
                require(origin['file'] == attached_ref['file'] and origin['sha256'] == attached_ref['sha256']
                        and origin['sourceAbsolutePath'] == attached_ref['sourceAbsolutePath'],
                        'Actual style snapshot cannot be traced to its recorded original F/E path/SHA')
            if attached_ref.get('compositeContainsOriginalImages'):
                members = attached_ref['compositeContainsOriginalImages']
                require([c['classIndex'] for c in members] == [c['classIndex'] for c in request['cells']],
                        'Actual source contact member/slot list differs from immutable request')
                group = next(g for g in groups.values() if g['sourceContact']['file'] == attached_ref['file'])
                expected_members = group['sourceContactOriginals']
                require(len(members) == len(expected_members)
                        and all(all(member[k] == expected[k] for k in ('file', 'sha256', 'classIndex', 'purpose'))
                                for member, expected in zip(members, expected_members, strict=True)),
                        'Actual source contact member does not match actual displayed inventory/body-supplement original PNG')
                if any(c['classIndex'] == 2 for c in members):
                    require(attached_ref['bodyGeometrySupplementEvidence'] == source_summary['item5OwnBodySupplementEvidence'],
                            'Actual body source contact missing its precise item-owned stand-frame provenance')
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
    require(selected_request_classes == set(range(TOTAL)), 'Selected immutable requests do not cover all359 source classes')
    request_summary = verify_request_selection(groups, manifest, history)
    check_receipt_ref = contact_receipt_ref = None
    check_receipt_path = HERE / 'native-export-check-20261127.json'
    contact_receipt_path = HERE / 'native-contact-observations-20261127.json'
    if check_receipt_path.exists() or contact_receipt_path.exists():
        require(check_receipt_path.is_file() and contact_receipt_path.is_file(), 'Cladorn final QA receipt pair incomplete')
        check_receipt_ref, contact_receipt_ref = ref(check_receipt_path), ref(contact_receipt_path)
        check_receipt, contact_receipt = load(check_receipt_path), load(contact_receipt_path)
        expected_manifest = {'file': manifest_path.relative_to(ROOT).as_posix(), 'sha256': frozen_sha}
        require(check_receipt['manifest'] == contact_receipt['manifest'] == expected_manifest
                and check_receipt['exitCode'] == 0 and check_receipt['beforeAndAfterBytesSizesAndMtimesEqual'] is True
                and check_receipt['filesChanged'] == check_receipt['filesCreated'] == check_receipt['filesDeleted'] == [],
                'Cladorn final read-only reproduction receipt does not pass or references another manifest')
        require(contact_receipt['readOnlyCheck'] == check_receipt_ref
                and contact_receipt['actualHostViewImageContactCount'] == 15
                and contact_receipt['comparedNativeResourceCount'] == TOTAL
                and contact_receipt['pendingNewTypeOrClippingBlockers'] == []
                and {p['file'] for p in contact_receipt['contacts']} == {p['file'] for p in contacts},
                'Cladorn delegated contact view receipt does not cover all final359 items/15 contacts')
        for contact in contact_receipt['contacts']:
            verified_ref(contact)
            require(contact['actualContactOpenedWithHostViewImage'] is True
                    and contact['sourceOwnLightAndOwnDarkActuallyCompared'] is True
                    and contact['newTypeOrClippingBlockerObserved'] is False,
                    'Cladorn contact receipt has an unopened/blocked actual contact')
        require(sum(p['nativeResourceCount'] for p in contact_receipt['contacts']) == TOTAL,
                'Cladorn contact receipt resource count differs')
        for path, record in ((check_receipt_path, check_receipt_ref), (contact_receipt_path, contact_receipt_ref)):
            verified_files[str(path.resolve())] = record['sha256']
    verified_ref(source_summary['sourceRecords'])
    verified_ref(source_summary['sourceSelection'])
    require(file_sha(manifest_path) == frozen_sha, 'Final cladorn manifest changed during independent audit')
    return {'schemaVersion': 1, 'id': 'native-cladorn-extra-v1-independent-readback',
        'auditedAt': datetime.now(timezone.utc).isoformat(), 'frozenManifest': ref(manifest_path),
        'sourceContract': ref(contract_path),
        'auditor': ref(Path(__file__).resolve()), 'pillowVersion': PILLOW_VERSION,
        'method': 'Direct struct DIMG/RGB565/BGRA and index parsing plus independent Pillow cladorn registration replay; no project codec/exporter/client imported',
        **source_summary, **request_summary, 'nativeDiskResources': TOTAL, 'nativeNonemptyFrames': TOTAL,
        'independentOwnNativeRgbaClasses': len(native_keys), 'sourceAliases': 0, 'sourceEmptyPositions': 0,
        'selectedRealMotherCount': 15, 'completeRawCellsReassembled': TOTAL,
        'rawRequested24pxMarginShortfallCells': sum(row['rawRequested24pxMarginShortfallCells'] for row in mother_reports),
        'rawRequested48pxCorridorShortfallCuts': sum(row['rawRequested48pxCorridorShortfallCuts'] for row in mother_reports),
        'internal3pxAlpha8EmptyCutsChecked': checked_cuts, 'outerCanvasExceptionsUsed': False,
        'rawAlpha1To7PixelsPreservedInRawAndPaddedCells': raw_low_total,
        'contentBoundsOmittedRawAlpha1To7PixelsFromNativeFit': omitted_low_total,
        'contentBoundsDiscardedRawAlpha8Pixels': 0, 'scaledNativeAlpha8PixelsClipped': 0,
        'nativeRegistration': 'A>=8 complete content bbox -> recorded .96 nominal uniform scale with integer extent rounding -> centered premultiplied LANCZOS -> original native mode; not frame whole-cell affine',
        'rawMotherAndCellLowAlphaNotClaimedAsAlpha0': True, 'verifiedEvidenceGraphFileCount': len(verified_files),
        'allMetadataRawOffsetsAndNonpixelBytesPreserved': True, 'actualNativePayloadAndPngRgbaVerified': True,
        'nativeContactsRgbRecomposedExactly': len(contacts), 'allSourceAndNativeContactsUseActualDisplayedOriginals': True,
        'mothers': mother_reports, 'resources': records, 'contacts': contacts, 'actualReferenceList': ref(delivery_path),
        'readOnlyReproductionReceipt': check_receipt_ref, 'delegatedActualContactViewReceipt': contact_receipt_ref,
        'actualCladornMotherGenerationHistoryCount': delivery['actualReturnedGenerationCount'],
        'nonselectedActualMotherCount': delivery['nonselectedActualMotherCount'],
        'existingCladornFilesModifiedByChecker': False, 'imageModelInvokedByChecker': False,
        'originalProgramsExecuted': False, 'providedClientMutated': False, 'nativeRuntimeVerified': False,
        'visualAccepted': False, 'nativeTimingVerified': False, 'worldAnimationIncluded': False, 'fullGameArtComplete': False}


def write_reports(result):
    require(not REPORT.exists() and not REPORT_MD.exists(), 'Dated cladorn readback freeze report already exists; refusing overwrite')
    require(result['readOnlyReproductionReceipt'] is not None and result['delegatedActualContactViewReceipt'] is not None,
            'Dated cladorn freeze requires the completed same-manifest read-only check and delegated actual contact view receipts')
    REPORT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    lines = ['# cladorn359 独立磁盘回读（2026-11-27）', '',
        '359资源／359非空单帧／359独立完整RGBA类已用直接struct/Pillow程序核验。此检查器没有导入项目codec/exporter或执行原程序。', '',
        '| 对象 | SHA-256 |', '|---|---|',
        f'| cladorn manifest | `{result["frozenManifest"]["sha256"]}` |',
        f'| 独立回读JSON | `{file_sha(REPORT)}` |', '',
        f'- 359个原生文件保留原尺寸、mode、raw offset和全部非pixel字节；磁盘DIMG直接解码逐RGBA等于PNG。',
        '- cladorn568仅静态解释65537的声明帧：43×27/mode8、像素[68,4712)、原总长5228；原头部及尾[4712,5228)的516字节逐字节保留，尾SHA固定。未知尾缀语义、完整容器认可与运行均未证实，没有删尾或降版本。',
        '- cladorn5原库存旧字节虽等于cap52，本批实际身体几何来自自身stand第1帧；该49×30身体PNG已由直接四帧struct解码验证，源与原生联系图均核对实际display原图表，不把帽子当身体。',
        '- 15张源联系图和15张原生source/own浅/own深联系图均按实际输入PNG重拼逐RGB相同；这是组成字节证明，不代替人工画风验收。',
        f'- 359个完整raw格与24px真Alpha0包装内区逐RGBA相同，并完整重拼15张选中真实母图；内部{result["internal3pxAlpha8EmptyCutsChecked"]}个3px切带没有Alpha≥8，外边无例外。',
        f'- raw及包装格完整保留{result["rawAlpha1To7PixelsPreservedInRawAndPaddedCells"]:,}个Alpha1..7像素。',
        f'- cladorn原生注册采用Alpha≥8内容框后.96名义scale、尺寸取整及居中LANCZOS；框外{result["contentBoundsOmittedRawAlpha1To7PixelsFromNativeFit"]:,}个低Alpha尾样本不进入native，完整raw/pad仍保留。不能把该操作称为frame整格仿射或native无低Alpha省略。',
        '- 内容框裁切丢失Alpha≥8为0，缩放后原生画布裁失Alpha≥8为0。原24px／48px留白不足及真实Alpha分布逐母图保留。',
        f'- {result["verifiedEvidenceGraphFileCount"]:,}个证据文件SHA引用核验通过。选中15张母图与全部真实历史返回分列，不把选中数当总调用数。', '',
        '逐成图实际参考清单：[' + Path(result['actualReferenceList']['file']).name + ']('
            + (ROOT / result['actualReferenceList']['file']).as_posix() + ')。', '',
        '同一冻结清单的只读重放回执：[' + Path(result['readOnlyReproductionReceipt']['file']).name + ']('
            + (ROOT / result['readOnlyReproductionReceipt']['file']).as_posix() + ')；SHA `'
            + result['readOnlyReproductionReceipt']['sha256'] + '`。', '',
        'cladorn代理实际打开15张接触表的回执：[' + Path(result['delegatedActualContactViewReceipt']['file']).name + ']('
            + (ROOT / result['delegatedActualContactViewReceipt']['file']).as_posix() + ')；SHA `'
            + result['delegatedActualContactViewReceipt']['sha256'] + '`。', '',
        '本独立检查器未宣称实际打开15张接触表；接触表由cladorn代理另行实际查看。用户视觉验收、客户端运行、原时序、世界动画与整款完成均保持false。未修改cladorn目录/exporter、bundle、client或Git。', '',
        '只读复查：', '', '```powershell',
        "& 'C:\\Users\\luyua\\.codex\\runtimes\\agent-sprite-forge\\Scripts\\python.exe' -B scripts/verify-native-cladorn-extra-readback.py --manifest-sha256 "
            + result['frozenManifest']['sha256'], '```', '']
    REPORT_MD.write_text('\n'.join(lines), encoding='utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-only', action='store_true', help='Read real359 ZIP/source PNGs only; no report or native claim')
    parser.add_argument('--manifest-sha256')
    parser.add_argument('--write-report', action='store_true')
    args = parser.parse_args()
    require(not args.source_only or not args.write_report, 'Source-only probe cannot freeze a final native report')
    if args.source_only:
        _, _, summary = source_probe()
        print(json.dumps(summary | {'nativeExportClaimed': False, 'reportWritten': False}, ensure_ascii=False))
        return
    require(not args.write_report or args.manifest_sha256 is not None, 'Final cladorn freeze requires explicit actual manifest SHA')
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
