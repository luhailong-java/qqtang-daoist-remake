"""Build live-path DIMG replacements from original Spring map art."""

import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import runpy

from PIL import Image, ImageChops


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CODEC = runpy.run_path(str(ROOT / 'scripts/native-ui-format.py'))
BASELINE = ROOT / 'docs/native-spring-seal26-installation-20261206.json'
FRAMING = HERE / 'source-framing.json'
BRAZIER = HERE.parent / 'spring-blue-ritual-brazier-v1'
CYAN_SEAL = HERE.parent / 'spring-cyan-five-point-seal-v1'
ART = (BRAZIER, CYAN_SEAL)
SAMPLE = Image.Resampling.LANCZOS
FORMAT_KEYS = ('index', 'offset', 'rawMarker', 'frameOffset', 'pixelMode', 'width', 'height',
               'unknownImageHeaderWord', 'empty', 'pixelDataOffset', 'pixelByteLength')


def digest(data):
    return sha256(data).hexdigest()


def evidence(path):
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': digest(path.read_bytes())}


def checked(record):
    path = (ROOT / record['file']).resolve(strict=True)
    if not path.is_relative_to(ROOT) or evidence(path) != {k: record[k] for k in ('file', 'sha256')}:
        raise ValueError(f'Art evidence changed: {record["file"]}')
    return path


def read(path):
    return json.loads(path.read_bytes())


def persist(path, data, check):
    if check:
        if path.read_bytes() != data:
            raise ValueError(f'Rebuilt output differs: {path.name}')
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': digest(data)}


def persist_json(path, payload, check):
    return persist(path, (json.dumps(payload, indent=2) + '\n').encode(), check)


def capture_source():
    base = ROOT / '.artifacts/reference-inputs'
    package = (base / 'object.pkg').read_bytes()
    index = (base / 'object.idx').read_bytes()
    entries = CODEC['reader'].parse_index(index, len(package))['entries']
    frames = []
    for directory in ART:
        art = read(directory / 'manifest.json')
        source = read(checked(art['motionMetadata']))['source']
        entry = source['indexEntry']
        if digest(index) != source['indexSHA256'] or entries[entry['ordinal']] != entry:
            raise ValueError('Original archive index differs from the frozen source')
        raw, compressed_sha = CODEC['reader'].unpack_resource(package, entry)
        if digest(raw) != source['rawResourceSHA256'] or compressed_sha != source['compressedChunkSHA256']:
            raise ValueError('Original archive image differs from the frozen source')
        info, _ = CODEC['inspect_native'](raw, metadata_only=True)
        cursor = 0
        headers = []
        silhouette = []
        for slot in info['frames']:
            start = slot['pixelDataOffset']
            headers.append({'offset': cursor, 'hex': raw[cursor:start].hex()})
            cursor = start + slot['pixelByteLength']
            old_alpha = CODEC['decode_native_frame'](raw, slot).getchannel('A')
            silhouette.append(alpha32(old_alpha))
        if cursor != len(raw):
            raise ValueError('Unexpected original suffix')
        frames.append({'elementId': art['elementId'], 'resource': source, 'headers': headers,
                       'sourceAlpha32': silhouette, 'nativeMetadata': info})
    persist_json(FRAMING, {'schemaVersion': 1, 'items': frames}, FRAMING.exists())


def alpha32(alpha):
    mask = alpha.point(lambda value: 255 if value >= 32 else 0)
    return {'boundsLTRB': list(mask.getbbox()), 'visiblePixels': mask.histogram()[255]}


def render_brazier(record, info):
    shared = runpy.run_path(str(BRAZIER / 'prepare.py'))
    source = checked(record['source'])
    phases = (
        ((1, 0), (150, 95), (91, 155)),
        ((0, 1), (148, 115), (91, 182)),
        ((1, 1), (146, 122), (93, 181)),
    )
    with Image.open(source) as master:
        body, _ = shared['cut'](master, (0, 0), (130, 200))
        core = shared['at_anchor'](body, (176, 320), (94, 287))
        for (cell, size, position), slot in zip(phases, info['frames'], strict=True):
            flame, _ = shared['cut'](master, cell, size)
            canvas = shared['at_anchor'](flame, core.size, position)
            canvas.alpha_composite(core)
            shared['check_core'](core, canvas)
            crop = canvas.crop(shared['box_in_canvas'](slot))
            if crop.getchannel('A').histogram()[1:] != canvas.getchannel('A').histogram()[1:]:
                raise ValueError('The larger brazier or flame is clipped by its native window')
            yield crop


def render_seal(art, info):
    for item, slot in zip(art['positions'], info['frames'], strict=True):
        if (item['sourceFrameIndex'] != slot['index'] or item['sourceFrameOffsetRaw'] != slot['frameOffset']
                or item['sourceNativeSize'] != [slot['width'], slot['height']]):
            raise ValueError('Cyan seal does not match the exact source window')
        with Image.open(checked(item['export'])) as own:
            yield own.copy()


def export(check):
    baseline = read(BASELINE)
    sources, items, report = [], [], []
    frozen = read(FRAMING)['items']
    for directory, source in zip(ART, frozen, strict=True):
        manifest = directory / 'manifest.json'
        art = read(manifest)
        reference = read(checked(art['motionMetadata']))
        old = source['nativeMetadata']
        sha = source['resource']['rawResourceSHA256']
        if (source['elementId'] != art['elementId'] or reference['source'] != source['resource']
                or old['sha256'] != sha or old['version'] != 65536 or old['trailingByteLength']
                or old['directions'] != 1):
            raise ValueError('Unexpected map resource contract')
        raw_path = reference['resourcePath'].replace('\\', '/')
        template = bytearray(old['byteLength'])
        cursor = 0
        for row, slot in zip(source['headers'], old['frames'], strict=True):
            header = bytes.fromhex(row['hex'])
            if row['offset'] != cursor or cursor + len(header) != slot['pixelDataOffset']:
                raise ValueError('Expected only the bytes outside the original pixel windows')
            template[cursor:cursor + len(header)] = header
            cursor = slot['pixelDataOffset'] + slot['pixelByteLength']
        if cursor != len(template):
            raise ValueError('Original framing does not fill each native window')
        shape, _ = CODEC['inspect_native'](bytes(template), metadata_only=True)
        for slot, declared in zip(shape['frames'], reference['dimg']['frames'], strict=True):
            if any(slot[k] != declared[k] for k in FORMAT_KEYS) or slot['pixelMode'] != 3:
                raise ValueError('Native frame shape or mode changed')

        high = render_brazier(art, old) if directory == BRAZIER else render_seal(art, old)
        pictures = {}
        for slot, own in zip(old['frames'], high, strict=True):
            size = (slot['width'], slot['height'])
            if own.mode != 'RGBA' or own.size != tuple(side * 4 for side in size):
                raise ValueError('Expected a complete 4× transparent original frame')
            pictures[slot['index']] = own.convert('RGBa').resize(size, SAMPLE).convert('RGBA')
        native, _, decoded = CODEC['replace_frames'](bytes(template), pictures)
        for row in source['headers']:
            offset = row['offset']
            header = bytes.fromhex(row['hex'])
            if native[offset:offset + len(header)] != header:
                raise ValueError('Native encoding touched bytes outside an image region')
        previews, checks = [], []
        for slot, picture in decoded:
            i = slot['index']
            source_raster = pictures[i]
            diff = [high for _, high in ImageChops.difference(picture, source_raster).getextrema()]
            if any(actual > limit for actual, limit in zip(diff, (5, 3, 5, 4), strict=True)):
                raise ValueError('Outside established native RGB565/alpha quantization tolerance')
            if picture.getchannel('A').getextrema() != (0, 255):
                raise ValueError('Native conversion lost fully transparent or solid pixels')
            out = BytesIO()
            picture.save(out, 'PNG', optimize=True)
            previews.append({'index': i, **persist(HERE / str(art['elementId']) / f'native-{i:02d}.png',
                                                   out.getvalue(), check)})
            checks.append({'sourceFrameIndex': i, 'nativeSize': [picture.width, picture.height],
                           'sourceOffsetRaw': slot['frameOffset'], 'encodedDifferenceMaxRGBA': diff,
                           'nativeAlpha32': alpha32(picture.getchannel('A')),
                           'nativeRgbaSha256': digest(picture.tobytes())})
        uniques = len({row['nativeRgbaSha256'] for row in checks})
        if uniques != 3 or (directory == CYAN_SEAL and checks[1]['nativeRgbaSha256'] != checks[3]['nativeRgbaSha256']):
            raise ValueError('Native output changed the intended number of distinct exposures or their alias')
        item = {'nativePath': raw_path, 'sourceSha256': sha, 'sourcePacked': True, 'sourceLoose': False}
        native_file = HERE / str(art['elementId']) / Path(raw_path).name
        items.append({**item, **persist(native_file, native, check), 'frames': previews})
        sources.append({**item, 'sourcePackageEntry': source['resource']['indexEntry'],
                        'sourceCompressedSha256': source['resource']['compressedChunkSHA256'], 'metadata': old})
        report.append({'elementId': art['elementId'], 'originalArt': evidence(manifest),
                       'sourceAlpha32': source['sourceAlpha32'], 'nativeFrames': checks,
                       'indexedMaps': art['usedByMaps']})

    contract = persist_json(HERE / 'source-contract.json', {
        'schemaVersion': 1, 'baselineReceipt': evidence(BASELINE),
        'sourcePackage': {'sha256': baseline['installedPackageSha256']},
        'sourceIndex': {'sha256': baseline['installedIndexSha256']}, 'items': sources,
    }, check)
    persist_json(HERE / 'manifest.json', {
        'schemaVersion': 1, 'purpose': 'Blue flame brazier and cyan seal packed map replacement',
        'sourceContract': contract, 'items': items,
    }, check)
    persist_json(HERE / 'render-evidence.json', {
        'schemaVersion': 1, 'sourceFraming': evidence(FRAMING), 'nativeRuntimeVerified': False,
        'userVisualAccepted': False, 'items': report,
    }, check)
    print(f'{len(items)} packed map resources, {sum(len(x["frames"]) for x in items)} native slots, exact headers and decoded quantization checked')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--capture-source', action='store_true')
    args = parser.parse_args()
    if args.capture_source:
        capture_source()
    export(args.check)
