"""Independent direct-byte readback of frame154; imports no project/client code."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import struct
import zipfile

from PIL import Image, __version__ as PILLOW_VERSION

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / 'assets/native-client-ui/frame-extra-v1'
ARCHIVE_SHA = 'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7'
REPORT = ROOT / 'docs/NATIVE_FRAME_EXTRA_READBACK_20261127.json'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def ref(path):
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': sha(path.read_bytes())}


def read(path):
    return json.loads(path.read_bytes())


def direct_dimg(data):
    require(data[:8] == b'QQF\x1aDIMG', 'DIMG signature differs')
    header = struct.unpack_from('<8I', data, 8)
    version, info, count, directions, _, _, canvas_w, canvas_h = header
    require(version in (65536, 65537) and info == 24 and count == directions == 1, 'DIMG structure differs')
    marker, x, y, mode, width, height, unknown = struct.unpack_from('<Iii4I', data, 40)
    require(marker == 0 and mode in (3, 8) and 0 < width <= 4096 and 0 < height <= 4096, 'Frame structure differs')
    pixels = width * height
    end = 68 + pixels * (4 if mode == 8 else 3)
    require(end == len(data), 'DIMG has truncated or unparsed bytes')
    payload = data[68:end]
    if mode == 8:
        picture = Image.frombytes('RGBA', (width, height), payload, 'raw', 'BGRA')
    else:
        rgba = bytearray()
        for packed, opacity in zip(struct.unpack_from('<' + str(pixels) + 'H', payload), payload[2 * pixels:], strict=True):
            rgba.extend((((packed >> 11) & 31) * 255 // 31, ((packed >> 5) & 63) * 255 // 63,
                         (packed & 31) * 255 // 31, (min(32, opacity) * 255 + 16) // 32))
        picture = Image.frombytes('RGBA', (width, height), bytes(rgba))
    return {'headerWords': list(header), 'declaredCanvas': [canvas_w, canvas_h], 'frameOffset': [x, y],
            'pixelMode': mode, 'width': width, 'height': height, 'unknownImageHeaderWord': unknown,
            'payloadStart': 68, 'payloadEnd': end}, picture


def direct_encoded_pixels(picture, mode):
    values = struct.iter_unpack('4B', picture.tobytes())
    if mode == 8:
        return bytes(component for r, g, b, a in values for component in (b, g, r, a))
    colors, alpha = bytearray(), bytearray()
    for r, g, b, a in values:
        packed = ((r * 31 + 127) // 255 << 11) | ((g * 63 + 127) // 255 << 5) | ((b * 31 + 127) // 255)
        colors.extend(struct.pack('<H', packed))
        alpha.append((a * 32 + 127) // 255)
    return bytes(colors + alpha)


def transformed_cell(padded, operation, size):
    """Replay recorded whole-cell affine geometry and count every clipped alpha."""
    scale = operation['uniformScale']
    require(math.isfinite(scale) and scale > 0, 'Invalid uniform transform')
    extent = (math.ceil(padded.width * scale), math.ceil(padded.height * scale))
    require(list(extent) == operation['transformedWholeCellSize'], 'Whole-cell extent differs')
    transformed = padded.convert('RGBa').transform(extent, Image.Transform.AFFINE,
        (1 / scale, 0, 0, 0, 1 / scale, 0), Image.Resampling.BICUBIC).convert('RGBA')
    alpha = transformed.getchannel('A')
    bounds = alpha.point(lambda a: 255 if a >= 8 else 0).getbbox()
    require(bounds is not None and list(bounds) == operation['transformedVisibleAlpha8BBox'], 'Visible transformed bounds differ')
    drawn = (bounds[2] - bounds[0], bounds[3] - bounds[1])
    position = ((size[0] - drawn[0]) // 2 - bounds[0], (size[1] - drawn[1]) // 2 - bounds[1])
    require(list(position) == operation['placementPx'], 'Native placement differs')
    rectangle = (max(0, -position[0]), max(0, -position[1]),
                 min(extent[0], size[0] - position[0]), min(extent[1], size[1] - position[1]))
    require(list(rectangle) == operation['nativeFrameClipSourceRectLTRB'], 'Native clip rectangle differs')
    full, kept = alpha.histogram(), alpha.crop(rectangle).histogram()
    high = sum(full[8:]) - sum(kept[8:])
    low = sum(full[1:8]) - sum(kept[1:8])
    zero = full[0] - kept[0]
    require(high == operation['visibleAlpha8PixelsClipped'] == 0
            and low == operation['lowAlpha1To7PixelsClipped']
            and zero == operation['alphaZeroPixelsOutsideNativeFrame'], 'Actual clipped Alpha counts differ')
    result = Image.new('RGBA', size)
    result.alpha_composite(transformed.crop(rectangle), (max(0, position[0]), max(0, position[1])))
    return result, low


def audit(manifest_sha=None, contacts_viewed=False):
    manifest_path = HERE / 'manifest.json'
    require(manifest_path.exists(), 'Awaiting real154 native export; no manifest exists')
    frozen_sha = sha(manifest_path.read_bytes())
    require(manifest_sha is None or frozen_sha == manifest_sha, 'Pinned manifest SHA differs')
    manifest, source = read(manifest_path), read(HERE / 'source-records.json')
    contract = read(HERE / 'source-contract.json')
    require(contract['items'] == source['resources'], 'Source contract/resources differ')
    require(len(manifest['items']) == len(source['resources']) == len(source['uniqueRgbaClasses']) == 154,
            'Frame154 census differs')
    archive_path = ROOT / source['sourceArchive']['file']
    with archive_path.open('rb') as stream:
        require(hashlib.file_digest(stream, 'sha256').hexdigest() == ARCHIVE_SHA, 'Pinned source ZIP differs')
    originals = {r['nativePath']: r for r in source['resources']}
    source_unique, native_unique, records, master_cache = set(), set(), [], {}
    clipped_low_total, selected_corridor_count = 0, 0
    with zipfile.ZipFile(archive_path) as archive:
        for item in manifest['items']:
            original = originals[item['nativePath']]
            raw = archive.read(original['sourceArchiveMember'])
            require(sha(raw) == original['sourceSha256'] == item['sourceSha256'], 'Source file SHA differs')
            before, source_picture = direct_dimg(raw)
            patch_path = ROOT / item['file']
            disk = patch_path.read_bytes()
            require(sha(disk) == item['sha256'], 'Native disk SHA differs')
            after, picture = direct_dimg(disk)
            require(before == after and len(raw) == len(disk) and raw[:68] == disk[:68]
                    and raw[before['payloadEnd']:] == disk[after['payloadEnd']:], 'Native metadata/nonpixel bytes differ')
            require(len(item['frames']) == 1, 'Manifest frame count differs')
            frame = item['frames'][0]
            for key in ('width', 'height', 'pixelMode', 'frameOffset'):
                require(frame[key] == after[key], 'Recorded native frame geometry differs')
            png_path = ROOT / frame['file']
            with Image.open(png_path) as png:
                require(png.mode == 'RGBA' and png.size == picture.size and png.tobytes() == picture.tobytes(),
                        'Disk PNG does not equal direct binary decode')
            require(sha(png_path.read_bytes()) == frame['sha256']
                    and sha(picture.tobytes()) == frame['decodedRgbaSha256'], 'Decoded PNG/SHA differs')
            require(picture.getchannel('A').getextrema()[1] >= 8, 'Native has no visible art')
            class_index = original['positions'][0]['classIndex']
            source_class = source['uniqueRgbaClasses'][class_index]
            with Image.open(ROOT / source_class['sourcePng']['file']) as source_png:
                require(source_png.mode == 'RGBA' and source_png.size == source_picture.size
                        and source_png.tobytes() == source_picture.tobytes(), 'ZIP/source PNG exactRGBA differs')
            require(source_class['sourceFullyOpaque'] == item['sourceFullyOpaque']
                    == (source_picture.getchannel('A').getextrema() == (255, 255)), 'Source opacity classification differs')
            source_unique.add((source_picture.size, sha(source_picture.tobytes())))
            native_key = (picture.size, sha(picture.tobytes()))
            require(native_key not in native_unique, 'Distinct classes collapsed')
            native_unique.add(native_key)
            origin = frame['derivedFrom']
            master_path = ROOT / origin['master']['file']
            if master_path not in master_cache:
                require(ref(master_path) == origin['master'], 'Mother SHA differs')
                with Image.open(master_path) as master:
                    require(master.mode == 'RGBA', 'Mother not RGBA')
                    master_cache[master_path] = master.copy()
            master = master_cache[master_path]
            rectangle = tuple(origin['sourceRectLTRB'])
            owned = master.crop(rectangle)
            with Image.open(HERE / 'raw-cells' / f'class-{class_index:03}.png') as raw_cell:
                require(raw_cell.mode == 'RGBA' and raw_cell.size == owned.size and raw_cell.tobytes() == owned.tobytes(),
                        'Complete selected raw cell changed')
            with Image.open(ROOT / origin['file']) as padded:
                require(padded.mode == 'RGBA' and padded.size == (owned.width + 48, owned.height + 48)
                        and padded.crop((24, 24, 24 + owned.width, 24 + owned.height)).tobytes() == owned.tobytes(),
                        'Padded inner completeRGBA differs')
                alpha = padded.getchannel('A')
                for band in ((0, 0, 24, padded.height), (0, 0, padded.width, 24),
                             (padded.width - 24, 0, padded.width, padded.height),
                             (0, padded.height - 24, padded.width, padded.height)):
                    require(alpha.crop(band).getextrema() == (0, 0), 'Padding not actual Alpha0')
                fitted, clipped_low = transformed_cell(padded, frame['operation'], picture.size)
            require(direct_encoded_pixels(fitted, after['pixelMode']) == disk[68:],
                    'Recorded complete-cell affine fit does not produce actual native payload')
            clipped_low_total += clipped_low
            alpha = master.getchannel('A')
            left, top, right, bottom = rectangle
            for band in ((max(0, left - 1), top, min(master.width, left + 2), bottom),
                         (max(0, right - 1), top, min(master.width, right + 2), bottom),
                         (left, max(0, top - 1), right, min(master.height, top + 2)),
                         (left, max(0, bottom - 1), right, min(master.height, bottom + 2))):
                require(alpha.crop(band).getextrema()[1] < 8, 'Visible paint crosses selected3px corridor')
                selected_corridor_count += 1
            request_path = ROOT / origin['imagegenRequest']['file']
            require(ref(request_path) == origin['imagegenRequest'], 'Selected image request SHA differs')
            request = read(request_path)
            matching = [c for c in request['cells'] if c['classIndex'] == class_index]
            require(len(matching) == 1 and matching[0]['resourceNumber'] == item['resourceNumber']
                    and matching[0]['nativePath'] == item['nativePath'], 'Native/request source binding differs')
            records.append({'resourceNumber': item['resourceNumber'], 'classIndex': class_index,
                'nativePath': item['nativePath'], 'native': ref(patch_path), 'decoded': ref(png_path),
                'nativeRgbaSha256': native_key[1], 'geometry': after, 'sourceFullyOpaque': item['sourceFullyOpaque'],
                'wholeCellAffineToActualEncodedPayloadVerified': True, 'only24pxAlpha0Pad': True,
                'actualReferenceInputs': [{'absolutePath': str(Path(p).resolve())} for p in request['input']['referenced_image_paths']],
                'imagegenRequest': ref(request_path)})
    require(len(source_unique) == len(native_unique) == len(records) == 154, 'Independent completeRGBA census differs')
    grid = read(ROOT / manifest['masterGridAudit']['file'])
    original_snapshots, unused_original_snapshots = 0, 0
    for mother in grid['masters']:
        master_path = ROOT / mother['master']['file']
        with Image.open(master_path) as master:
            reassembled = Image.new('RGBA', master.size)
            rectangles, area = [], 0
            for cell in mother['cells']:
                rectangle = tuple(cell['sourceRectLTRB'])
                left, top, right, bottom = rectangle
                require(0 <= left < right <= master.width and 0 <= top < bottom <= master.height,
                        'Ownership rectangle escapes mother')
                require(all(min(right, r[2]) <= max(left, r[0]) or min(bottom, r[3]) <= max(top, r[1]) for r in rectangles),
                        'Ownership cells overlap')
                rectangles.append(rectangle)
                area += (right - left) * (bottom - top)
                path = HERE / 'raw-ownership' / mother['jobId'] / f'class-{cell["classIndex"]:03}.png'
                with Image.open(path) as crop:
                    require(crop.mode == 'RGBA' and crop.size == (right - left, bottom - top)
                            and crop.tobytes() == master.crop(rectangle).tobytes(), 'Saved original ownership crop changed')
                    reassembled.paste(crop, (left, top))
                original_snapshots += 1
                unused_original_snapshots += not cell['selectedForNative']
            require(area == master.width * master.height and reassembled.tobytes() == master.tobytes(),
                    'Saved ownership files fail exact complete mother RGBA reassembly')
    require(manifest['nativeClipAudit']['visibleAlpha8PixelsClipped'] == 0
            and manifest['nativeClipAudit']['lowAlpha1To7PixelsClipped'] == clipped_low_total,
            'Actual aggregate clipped alpha differs')
    verified, expanded, queue = {}, set(), [manifest_path, HERE / 'source-contract.json', HERE / 'source-records.json']
    def visit(value):
        if isinstance(value, dict):
            if isinstance(value.get('file'), str) and isinstance(value.get('sha256'), str):
                path = ROOT / value['file']
                require(path.is_file(), 'Missing referenced file: ' + str(path))
                previous = verified.get(value['file'])
                if previous is None:
                    previous = sha(path.read_bytes())
                    verified[value['file']] = previous
                require(previous == value['sha256'], 'Evidence file SHA differs: ' + str(path))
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
            visit(read(path))
    contacts = []
    for item in manifest['previews']:
        require(ref(ROOT / item['file']) == item, 'Contact SHA differs')
        contacts.append({**item, 'actualViewAttestedByOperator': contacts_viewed,
                         'lightDarkAndNative1x2xReview': contacts_viewed})
    require(sha(manifest_path.read_bytes()) == frozen_sha, 'Manifest changed during audit')
    return {'schemaVersion': 1, 'id': 'native-frame-extra-v1-independent-readback',
        'auditedAt': datetime.now(timezone.utc).isoformat(), 'frozenManifest': ref(manifest_path),
        'auditor': ref(Path(__file__).resolve()), 'pillowVersion': PILLOW_VERSION,
        'method': 'Direct struct/Pillow DIMG decoding and recorded affine-to-encoded-payload replay; no project modules imported',
        'sourceResources': 154, 'sourceNonemptyPositions': 154, 'sourceUniqueCompleteRgbaClasses': len(source_unique),
        'nativeDiskResources': 154, 'nativeNonemptyPositions': 154, 'nativeUniqueCompleteRgbaClasses': len(native_unique),
        'selectedOwnership3pxBandsChecked': selected_corridor_count, 'completeSavedOwnershipCropsChecked': original_snapshots,
        'unusedOriginalCropsRetainedAndChecked': unused_original_snapshots, 'allSavedMothersReassembledRgbaExactly': True,
        'verifiedEvidenceGraphFileCount': len(verified), 'rawWarningsRetained': manifest['rawWarningCount'],
        'actualAlpha8PixelsClipped': 0, 'actualAlpha1To7PixelsClipped': clipped_low_total,
        'sourceOpaqueSubjectsNotRequiredToHaveTransparentNativePixels': True,
        'allOriginalMetadataAndNonpixelBytesPreserved': True, 'actualBinaryToPngRgbaMatch': True,
        'resources': records, 'contacts': contacts, 'existingFilesModifiedByAudit': False,
        'newImageGenerationByAudit': False, 'originalProgramsExecuted': False, 'providedClientMutated': False,
        'nativeRuntimeVerified': False, 'visualAccepted': False, 'worldArtOrAttachmentCompleted': False,
        'sourceTimingVerified': False, 'fullGameArtComplete': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--manifest-sha256')
    parser.add_argument('--contacts-viewed', action='store_true')
    parser.add_argument('--write-report', action='store_true')
    args = parser.parse_args()
    require(not args.write_report or args.manifest_sha256 is not None,
            'Final dated report requires an explicitly pinned actual manifest SHA')
    result = audit(args.manifest_sha256, args.contacts_viewed)
    if args.write_report:
        require(not REPORT.exists(), 'Dated freeze report exists; refusing overwrite')
        REPORT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({key: result[key] for key in ('nativeDiskResources', 'nativeUniqueCompleteRgbaClasses',
        'completeSavedOwnershipCropsChecked', 'selectedOwnership3pxBandsChecked', 'rawWarningsRetained',
        'actualAlpha8PixelsClipped', 'actualAlpha1To7PixelsClipped', 'verifiedEvidenceGraphFileCount', 'frozenManifest')},
        ensure_ascii=False))
    if args.write_report:
        print(json.dumps({'report': ref(REPORT)}, ensure_ascii=False))


if __name__ == '__main__':
    main()
