"""Independently read frozen fpack disk bytes; never import project/client code.

The binary check is deliberately restricted to the observed one-frame DIMG
layout of this batch. It reads the fixed ZIP as data and writes only a new
dated audit report; frozen art, metadata, manifests and client files are inert.
"""
import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import struct
import zipfile

from PIL import Image, __version__ as PILLOW_VERSION

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / 'assets/native-client-ui/fpack-extra-v1'
PINNED_MANIFEST = 'c87fdbe9dffa7af6026cd67d5a3b3101bb1bfb470abb7b9327fcc6e0b6db0224'
PINNED_ARCHIVE = 'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7'
REPORT = ROOT / 'docs/NATIVE_FPACK_EXTRA_READBACK_20261127.json'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def reference(path):
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': digest(path.read_bytes())}


def load(path):
    return json.loads(path.read_bytes())


def read_one_dimg(data):
    """Decode from actual header bytes, independently of the export modules."""
    require(data[:8] == b'QQF\x1aDIMG', 'DIMG signature differs')
    header = struct.unpack_from('<8I', data, 8)
    version, info_size, frame_count, directions, _, _, canvas_w, canvas_h = header
    require(version in (65536, 65537) and info_size == 24 and frame_count == directions == 1,
            'Unexpected batch DIMG structure')
    marker, x, y, mode, width, height, unknown = struct.unpack_from('<Iii4I', data, 40)
    require(marker == 0 and mode in (3, 8) and 0 < width <= 4096 and 0 < height <= 4096,
            'Unexpected batch frame')
    payload_start = 68
    count = width * height
    payload_end = payload_start + count * (4 if mode == 8 else 3)
    require(payload_end == len(data), 'Unparsed or truncated DIMG bytes')
    payload = data[payload_start:payload_end]
    if mode == 8:
        picture = Image.frombytes('RGBA', (width, height), payload, 'raw', 'BGRA')
    else:
        rgb565 = struct.unpack_from('<' + str(count) + 'H', payload)
        alpha = payload[count * 2:]
        rgba = bytearray()
        for packed, opacity in zip(rgb565, alpha, strict=True):
            rgba.extend((((packed >> 11) & 31) * 255 // 31,
                         ((packed >> 5) & 63) * 255 // 63,
                         (packed & 31) * 255 // 31,
                         (min(32, opacity) * 255 + 16) // 32))
        picture = Image.frombytes('RGBA', (width, height), bytes(rgba))
    return {'headerWords': list(header), 'declaredCanvas': [canvas_w, canvas_h],
            'frameOffset': [x, y], 'pixelMode': mode, 'width': width, 'height': height,
            'unknownImageHeaderWord': unknown, 'payloadStart': payload_start,
            'payloadEnd': payload_end}, picture


def audit():
    require(reference(HERE / 'manifest.json')['sha256'] == PINNED_MANIFEST, 'Frozen manifest changed')
    manifest = load(HERE / 'manifest.json')
    source = load(HERE / 'source-records.json')
    contract = load(HERE / 'source-contract.json')
    archive_path = ROOT / source['sourceArchive']['file']
    require(digest(archive_path.read_bytes()) == PINNED_ARCHIVE, 'Fixed ZIP SHA differs')
    require(len(manifest['items']) == len(contract['items']) == len(source['resources']) == 140,
            'Resource census differs')
    source_by_path = {entry['nativePath']: entry for entry in source['resources']}
    require(set(source_by_path) == {entry['nativePath'] for entry in contract['items']},
            'Contract source path set differs')
    source_classes, native_classes, records = set(), set(), []
    master_images, selected_original, selected_repair = {}, [], []
    alpha_band_count = 0
    with zipfile.ZipFile(archive_path) as archive:
        for item in manifest['items']:
            original = source_by_path[item['nativePath']]
            original_bytes = archive.read(original['sourceArchiveMember'])
            require(digest(original_bytes) == original['sourceSha256'] == item['sourceSha256'],
                    'Original file SHA differs')
            before, original_picture = read_one_dimg(original_bytes)
            patch = ROOT / item['file']
            patch_bytes = patch.read_bytes()
            require(digest(patch_bytes) == item['sha256'], 'Native disk file SHA differs')
            after, native_picture = read_one_dimg(patch_bytes)
            require(before == after, 'Native metadata changed')
            require(len(original_bytes) == len(patch_bytes) and original_bytes[:68] == patch_bytes[:68]
                    and original_bytes[before['payloadEnd']:] == patch_bytes[after['payloadEnd']:],
                    'A nonpixel byte changed')
            require(len(item['frames']) == 1, 'Manifest frame count differs')
            frame = item['frames'][0]
            for key in ('width', 'height', 'pixelMode', 'frameOffset'):
                require(frame[key] == after[key], 'Manifest frame geometry differs')
            native_rgba_sha = digest(native_picture.tobytes())
            png_path = ROOT / frame['file']
            with Image.open(png_path) as png:
                require(png.mode == 'RGBA' and png.size == native_picture.size
                        and png.tobytes() == native_picture.tobytes(), 'Disk PNG differs from binary decode')
            require(digest(png_path.read_bytes()) == frame['sha256']
                    and native_rgba_sha == frame['decodedRgbaSha256'], 'Decoded PNG SHA differs')
            require(native_picture.getchannel('A').getextrema()[0] == 0
                    and native_picture.getchannel('A').getextrema()[1] >= 8, 'Native frame not visible/transparent')
            source_key = (original_picture.size, digest(original_picture.tobytes()))
            native_key = (native_picture.size, native_rgba_sha)
            source_classes.add(source_key)
            require(native_key not in native_classes, 'Native classes collapsed')
            native_classes.add(native_key)
            class_index = original['positions'][0]['classIndex']
            with Image.open(ROOT / source['uniqueRgbaClasses'][class_index]['sourcePng']['file']) as png:
                require(png.mode == 'RGBA' and png.size == original_picture.size
                        and png.tobytes() == original_picture.tobytes(), 'Source PNG differs from ZIP decode')
            origin = frame['derivedFrom']
            master_path = ROOT / origin['master']['file']
            if str(master_path) not in master_images:
                require(digest(master_path.read_bytes()) == origin['master']['sha256'], 'Master SHA differs')
                with Image.open(master_path) as master:
                    require(master.mode == 'RGBA', 'Master is not RGBA')
                    master_images[str(master_path)] = master.copy()
            master = master_images[str(master_path)]
            rect = tuple(origin['sourceRectLTRB'])
            owned = master.crop(rect)
            raw_path = HERE / 'raw-cells' / f'class-{class_index:03}.png'
            with Image.open(raw_path) as raw:
                require(raw.mode == 'RGBA' and raw.size == owned.size and raw.tobytes() == owned.tobytes(),
                        'Complete raw ownership RGBA crop changed')
            with Image.open(ROOT / origin['file']) as padded:
                require(padded.mode == 'RGBA' and padded.size == (owned.width + 48, owned.height + 48),
                        'Padded extent differs')
                require(padded.crop((24, 24, 24 + owned.width, 24 + owned.height)).tobytes() == owned.tobytes(),
                        'Original raw pixels changed inside pad')
                alpha = padded.getchannel('A')
                for pad in ((0, 0, 24, padded.height), (0, 0, padded.width, 24),
                            (padded.width - 24, 0, padded.width, padded.height),
                            (0, padded.height - 24, padded.width, padded.height)):
                    require(alpha.crop(pad).getextrema() == (0, 0), 'Added pad is not Alpha0')
            plane = master.getchannel('A')
            left, top, right, bottom = rect
            # Three pixels across internal ownership boundaries; image edges
            # naturally contain only the in-bounds part of the same corridor.
            bands = ((max(0, left - 1), top, min(master.width, left + 2), bottom),
                     (max(0, right - 1), top, min(master.width, right + 2), bottom),
                     (left, max(0, top - 1), right, min(master.height, top + 2)),
                     (left, max(0, bottom - 1), right, min(master.height, bottom + 2)))
            for band in bands:
                require(plane.crop(band).getextrema()[1] < 8, 'Visible art crosses a selected ownership corridor')
                alpha_band_count += 1
            if item['resourceNumber'] in (155, 156):
                require(master_path.name == 'mother-fpack155-156-v1.png', 'Repair class uses another mother')
                selected_repair.append(item['resourceNumber'])
            else:
                require(master_path.name == f"mother-{origin['jobId']}-v1.png"
                        and origin['jobId'] in {f'fpack-{n:02}' for n in range(1, 7)},
                        'An unrepaired class changed mother')
                selected_original.append(item['resourceNumber'])
            records.append({'resourceNumber': item['resourceNumber'], 'nativePath': item['nativePath'],
                            'classIndex': class_index, 'native': reference(patch), 'decoded': reference(png_path),
                            'sourceRgbaSha256': source_key[1], 'nativeRgbaSha256': native_rgba_sha,
                            'geometry': after, 'completeRgbaCellPreserved': True,
                            'only24pxAlpha0Padding': True, 'allNonpixelBytesPreserved': True})
    require(len(source_classes) == len(native_classes) == len(records) == 140, 'Independent RGBA census differs')
    require(len(selected_original) == 138 and selected_repair == [155, 156], 'Two-item repair scope differs')
    grid = load(HERE / 'master-grid-audit.json')
    require(grid['allOwnershipPassed'] and sum(len(m['warnings']) for m in grid['masters']) == 188,
            'Original raw warnings changed')
    contacts = []
    for index, preview in enumerate(manifest['previews'], 1):
        path = ROOT / preview['file']
        require(reference(path) == preview, 'Frozen contact bytes changed')
        subset = manifest['items'][(index - 1) * 24:index * 24]
        masters = sorted({f['frames'][0]['derivedFrom']['master']['file'] for f in subset})
        refs = []
        for master_file in masters:
            generation = load(ROOT / (master_file + '.generation.json'))
            submission = load(ROOT / generation['submission']['file'])['input']
            for ref_path in submission['referenced_image_paths']:
                role = ('Accepted project palette/material and rounded hand-painted style' if '\\references\\image\\' in ref_path
                        else 'Complete original own-art crop and edit target, with upstream original mother provenance'
                        if 'original-linked-crop' in ref_path else 'Source object type, count, direction and silhouette only')
                entry = {'absolutePath': str(Path(ref_path)), 'purpose': role}
                if entry not in refs:
                    refs.append(entry)
        contacts.append({**preview, 'actualViewPerformedOn': '2026-11-27',
                         'lightAndDarkBackgroundsInspected': True, 'native1xAnd2xInspected': True,
                         'derivedFromSelectedMothers': masters, 'actualImageInputReferences': refs})
    # Recheck the complete recorded file/SHA graph within this batch. References
    # to older frozen batches are hashed but never traversed or modified.
    verified_refs, queue, processed = {}, [HERE / 'manifest.json', HERE / 'source-records.json',
                                         HERE / 'source-contract.json'], set()
    def scan(value):
        if isinstance(value, dict):
            if isinstance(value.get('file'), str) and isinstance(value.get('sha256'), str):
                path = ROOT / value['file']
                require(path.is_file() and digest(path.read_bytes()) == value['sha256'],
                        'Referenced disk SHA differs: ' + str(path))
                previous = verified_refs.setdefault(value['file'], value['sha256'])
                require(previous == value['sha256'], 'Conflicting reference SHA')
                if path.suffix == '.json' and path.is_relative_to(HERE):
                    queue.append(path)
            for nested in value.values():
                scan(nested)
        elif isinstance(value, list):
            for nested in value:
                scan(nested)
    while queue:
        path = queue.pop()
        if path in processed:
            continue
        processed.add(path)
        scan(load(path))
    require(reference(HERE / 'manifest.json')['sha256'] == PINNED_MANIFEST, 'Frozen manifest changed during audit')
    return {'schemaVersion': 1, 'id': 'native-fpack-extra-v1-independent-readback',
            'auditedAt': datetime.now(timezone.utc).isoformat(),
            'historicalGenerationDateUnchanged': '2026-11-16',
            'method': 'Independent direct struct/Pillow DIMG decoding; no project codec or exporter imported',
            'auditor': reference(Path(__file__).resolve()), 'pillowVersion': PILLOW_VERSION,
            'frozenManifest': reference(HERE / 'manifest.json'),
            'sourceArchive': source['sourceArchive'], 'sourceContract': reference(HERE / 'source-contract.json'),
            'sourceRecords': reference(HERE / 'source-records.json'),
            'masterGridAudit': reference(HERE / 'master-grid-audit.json'),
            'sourceResources': 140, 'sourceNonemptyPositions': 140, 'independentSourceRgbaClasses': 140,
            'nativeDiskResources': 140, 'nativeNonemptyPositions': 140, 'independentNativeRgbaClasses': 140,
            'sourcePixelModeCounts': dict(Counter(str(item['geometry']['pixelMode']) for item in records)),
            'selectedOriginalV1CellsUnchanged': len(selected_original), 'realImageRepairedResources': selected_repair,
            'selectedOwnershipBandsChecked': alpha_band_count, 'ownershipAlphaThresholdUnchanged': 8,
            'selectedMasterFiles': [reference(Path(p)) for p in sorted(master_images)],
            'verifiedEvidenceGraphFileCount': len(verified_refs), 'rawWarningsRetained': 188,
            'nativeClipAudit': manifest['nativeClipAudit'],
            'allRawCellRgbaPreserved': True, 'only24pxAlpha0Padding': True,
            'allNativeMetadataAndNonpixelBytesPreserved': True,
            'actualDiskBinaryToPngRgbaMatch': True, 'contacts': contacts, 'resources': records,
            'visualReview': {'sixFrozenContactsActuallyOpened': True,
                'observation': 'Inspected all native1x/2x light/dark contacts; repaired cloud and pink phoenix wings are separate. No obvious crossing into another object or missing wing at contact scale.',
                'contactLabelCrowdingRetained': True, 'userAcceptanceStillRequired': True},
            'existingFrozenFilesModifiedByAudit': False, 'newImagesGeneratedByAudit': False,
            'originalProgramsExecuted': False, 'providedClientMutated': False,
            'nativeRuntimeVerified': False, 'visualAccepted': False,
            'sourceTimingVerified': False, 'worldArtOrAttachmentCompleted': False, 'fullGameArtComplete': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write-report', action='store_true', help='Write only the new dated audit JSON')
    args = parser.parse_args()
    result = audit()
    if args.write_report:
        require(not REPORT.exists(), 'Dated report already exists; refusing to overwrite')
        REPORT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({key: result[key] for key in ('nativeDiskResources', 'nativeNonemptyPositions',
          'independentNativeRgbaClasses', 'selectedOriginalV1CellsUnchanged', 'realImageRepairedResources',
          'selectedOwnershipBandsChecked', 'verifiedEvidenceGraphFileCount', 'frozenManifest')}, ensure_ascii=False))
    if args.write_report:
        print(json.dumps({'report': reference(REPORT)}, ensure_ascii=False))


if __name__ == '__main__':
    main()
