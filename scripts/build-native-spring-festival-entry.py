"""Adapt the original Linghu Spring courtyard to one local native login slot."""

import argparse
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import struct
from zipfile import ZipFile

from PIL import Image, ImageDraw


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / 'assets/native-client-ui/spring-festival-entry-v1'
SPRING = ROOT / 'assets/ui/spring-festival-v1'
LOGIN = ROOT / 'assets/native-client-ui/login-v1'
BUNDLE = ROOT / 'assets/native-client-bundle/review-v1'
ARCHIVE = ROOT / '.artifacts/reference-inputs/QQTang-Local-v1.3.4.zip'
NATIVE_PATH = 'ui/selSect/bg_login.img'
SIZE = (800, 600)
CROP = (592, 1, 1772, 886)
HEADER_SIZE = 68
HEADER_WORDS = (65536, 24, 1, 1, 0, 0, *SIZE, 0, 0, 0, 3, *SIZE, 1600)
PIXEL_COUNT = SIZE[0] * SIZE[1]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def record(file):
    with file.open('rb') as stream:
        digest = hashlib.file_digest(stream, 'sha256').hexdigest()
    return {'file': file.relative_to(ROOT).as_posix(), 'absolutePath': file.as_posix(), 'sha256': digest}


def checked(entry):
    file = ROOT / entry['file']
    require(record(file)['sha256'] == entry['sha256'], f'Input hash differs for {file}')
    return file


def row(manifest):
    data = json.loads(manifest.read_bytes())
    hits = [item for item in data['items'] if item['nativePath'] == NATIVE_PATH]
    require(len(hits) == 1, f'Expected one entry in {manifest}')
    return data, hits[0]


def write(file, data, check):
    require(file.resolve().is_relative_to(OUTPUT), f'Output outside Spring entry scope: {file}')
    if check:
        require(file.read_bytes() == data, f'Replay differs for {file}')
    else:
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(data)
    return record(file)


def write_json(file, data, check):
    return write(file, (json.dumps(data, ensure_ascii=False, indent=2) + '\n').encode(), check)


def write_png(file, image, check):
    stream = io.BytesIO()
    image.save(stream, format='PNG')
    return write(file, stream.getvalue(), check)


def inspect_header(raw):
    require(len(raw) == HEADER_SIZE + 3 * PIXEL_COUNT and raw[:8] == b'QQF\x1aDIMG' and
            struct.unpack_from('<15I', raw, 8) == HEADER_WORDS,
            'Unexpected size, native header, or frame metadata')


def read_pixels(raw, artwork):
    """Decode the written RGB565 and verify all samples against the original artwork."""
    inspect_header(raw)
    pixel_end = HEADER_SIZE + PIXEL_COUNT * 2
    opacities = raw[pixel_end:]
    require(opacities == b'\x20' * PIXEL_COUNT, 'Expected a fully opaque replacement')
    colors = struct.iter_unpack('<H', memoryview(raw)[HEADER_SIZE:pixel_end])
    rgba = bytearray()
    for (value,), (red, green, blue, opacity) in zip(
            colors, struct.iter_unpack('4B', artwork.tobytes()), strict=True):
        levels = ((value >> 11) & 31, (value >> 5) & 63, value & 31)
        expected = ((red * 31 + 127) // 255, (green * 63 + 127) // 255, (blue * 31 + 127) // 255)
        if levels != expected or opacity != 255:
            raise ValueError('RGB565 samples differ from the original Spring crop')
        rgba.extend((levels[0] * 255 // 31, levels[1] * 255 // 63, levels[2] * 255 // 31, 255))
    return Image.frombytes('RGBA', SIZE, bytes(rgba))


def comparison(previous, current):
    board = Image.new('RGB', (988, 410), '#eadfc8')
    draw = ImageDraw.Draw(board)
    for index, (label, artwork) in enumerate((
            ('Previous project artwork', previous), ('New Spring Festival backdrop', current))):
        x = 10 + 488 * index
        draw.text((x, 13), label, fill='#29483a')
        board.paste(artwork.convert('RGB').resize((480, 360), Image.Resampling.LANCZOS), (x, 35))
    return board


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()

    codec_spec = importlib.util.spec_from_file_location('spring_entry_codec', ROOT / 'scripts/native-ui-format.py')
    codec = importlib.util.module_from_spec(codec_spec)
    codec_spec.loader.exec_module(codec)

    source, source_entry = row(LOGIN / 'source-contract.json')
    bundle, bundle_entry = row(BUNDLE / 'source-contract.json')
    _, prior = row(LOGIN / 'manifest.json')
    require(bundle_entry == source_entry and
            bundle['sourceArchiveSha256'] == source['sourceArchiveSha256'] == record(ARCHIVE)['sha256'],
            'Login and bundle contracts do not describe the pinned archive')
    require(prior['sourceLoose'] and not prior['sourcePacked'] and source_entry['packedIndexEntry'] is None,
            'Spring backdrop expects exactly one loose native destination')
    require(prior['sourceSha256'] == source_entry['sourceSha256'], 'Prior art source differs')
    with ZipFile(ARCHIVE) as archive:
        original = archive.read(source_entry['sourceArchiveMember'])
    inspect_header(original)
    require(sha(original) == source_entry['sourceSha256'], 'Fixed source member hash differs')
    source_alpha = sorted(set(original[HEADER_SIZE + PIXEL_COUNT * 2:]))
    require(source_alpha == [31, 32], 'Unexpected opacity encoding for the pinned backdrop')

    previous_native = checked(prior).read_bytes()
    inspect_header(previous_native)
    require(previous_native[:HEADER_SIZE] == original[:HEADER_SIZE], 'Previous own image has different framing')
    previous_frame = checked(prior['frames'][0])
    with Image.open(previous_frame) as opened:
        previous = opened.convert('RGBA')
    require(previous.size == SIZE and previous.getchannel('A').getextrema() == (255, 255),
            'Previous project backdrop has unexpected dimensions or opacity')

    spring_manifest = json.loads((SPRING / 'manifest.json').read_bytes())['courtyard']
    master = checked(spring_manifest['master'])
    generation = checked(spring_manifest['generation'])
    style = spring_manifest['references'][0]
    style_snapshot = checked(style)
    with Image.open(master) as opened:
        require(opened.size == (1774, 887) and opened.mode == 'RGB', 'Unexpected original Spring master')
        artwork = opened.crop(CROP).resize(SIZE, Image.Resampling.LANCZOS).convert('RGBA')

    replacement, metadata, [(frame, codec_preview)] = codec.replace_frames(original, {0: artwork})
    require(replacement != original and replacement != previous_native and
            replacement[:HEADER_SIZE] == original[:HEADER_SIZE] and metadata['trailingByteLength'] == 0,
            'Replacement must change the artwork while retaining all nonpixel bytes')
    patch = OUTPUT / 'patch' / NATIVE_PATH
    patch_record = write(patch, replacement, args.check)
    installed = patch.read_bytes()
    decoded = read_pixels(installed, artwork)
    require(decoded.tobytes() == codec_preview.tobytes() and decoded.tobytes() != previous.tobytes(),
            'Independent decode differs from the project codec, or old artwork persisted')

    frame_record = write_png(OUTPUT / 'decoded' / 'ui__selSect__bg_login-00.png', decoded, args.check)
    frame_record.update({key: frame[key] for key in ('index', 'width', 'height', 'pixelMode', 'frameOffset')})
    frame_record['decodedRgbaSha256'] = sha(decoded.tobytes())
    board = write_png(OUTPUT / 'contacts' / 'old-new.png', comparison(previous, decoded), args.check)
    contract_record = write_json(OUTPUT / 'source-contract.json', {
        'schemaVersion': 1,
        'scope': 'Fixed loose native login background framing',
        'sourceArchiveSha256': source['sourceArchiveSha256'],
        'sourcePackage': source['sourcePackage'],
        'sourceIndex': source['sourceIndex'],
        'inputSourceContracts': [record(LOGIN / 'source-contract.json'), {
            'file': (BUNDLE / 'source-contract.json').relative_to(ROOT).as_posix(),
            'selectedItemSha256': sha(json.dumps(bundle_entry, sort_keys=True, ensure_ascii=False).encode()),
        }],
        'sourceProgramsExecuted': False,
        'items': [{**source_entry, 'sourceLoose': True, 'sourcePacked': False}],
    }, args.check)
    reference_record = write_json(OUTPUT / 'reference-inputs.json', {
        'schemaVersion': 1,
        'sourceProgramsExecuted': False,
        'newImageModelCalls': 0,
        'cropLTRB': list(CROP),
        'resampling': 'Pillow LANCZOS, no aspect distortion',
        'perOutputReferences': [{
            'output': frame_record,
            'nativeOutput': patch_record,
            'onlyPixelInput': record(master),
            'generationRecord': record(generation),
            'inspectedStyleReference': {**record(style_snapshot), 'sourceAbsolutePath': style['sourceAbsolutePath'],
                                        'purpose': '核对朱砂、暖金和梅花的春节氛围'},
            'comparisonOnly': {**record(previous_frame), 'purpose': '核对此前自有登录背景的视觉密度与放置'},
        }],
        'contacts': [{**board, 'contains': [record(previous_frame), frame_record]}],
    }, args.check)
    proof_record = write_json(OUTPUT / 'readback.json', {
        'schemaVersion': 1,
        'nativePath': NATIVE_PATH,
        'nonPixelBytesUnchanged': HEADER_SIZE,
        'independentHeaderVerified': True,
        'independentPixelsCompared': PIXEL_COUNT,
        'sourceAlphaCodes': source_alpha,
        'newAlphaCodes': [32],
        'outputByteLength': len(installed),
        'outputSha256': patch_record['sha256'],
        'decodedRgbaSha256': frame_record['decodedRgbaSha256'],
        'nativeRuntimeVerified': False,
    }, args.check)
    manifest = write_json(OUTPUT / 'manifest.json', {
        'schemaVersion': 1,
        'scope': 'Original Linghu Spring Festival native login backdrop for local review',
        'sourceContract': contract_record,
        'nativePathCount': 1,
        'nonemptyFrameCount': 1,
        'referenceInputs': reference_record,
        'readback': proof_record,
        'nativeContacts': [board],
        'items': [{**patch_record, 'nativePath': NATIVE_PATH, 'sourceSha256': source_entry['sourceSha256'],
                   'sourceLoose': True, 'sourcePacked': False, 'frames': [frame_record],
                   'supersededFile': prior['file'], 'supersededSha256': prior['sha256'],
                   'rendererKind': 'background', 'purpose': 'spring-festival-login-background',
                   'sourceAlphaReused': False, 'sourceRgbReused': False, 'visualAccepted': False,
                   'nativeRuntimeVerified': False}],
        'sourceProgramsExecuted': False,
        'installedToClientByThisBuilder': False,
        'visualAccepted': False,
        'nativeRuntimeVerified': False,
    }, args.check)
    print(json.dumps({'manifest': manifest, 'readback': proof_record, 'check': args.check}, ensure_ascii=False))


if __name__ == '__main__':
    main()
