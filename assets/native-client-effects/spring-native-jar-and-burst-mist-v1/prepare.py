"""Author the two original plume animations bound to the native jar-trap tracks."""

import argparse
import ast
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageDraw


HERE = Path(__file__).resolve().parent
BASE = runpy.run_path(str(HERE.parent / 'spring-native-combat-warnings-v1/prepare.py'))
ROOT, FIT, IO, CODEC, READER = (BASE[key] for key in ('ROOT', 'FIT', 'IO', 'CODEC', 'READER'))
SOURCE = BASE['STOCK']
GAPS = ROOT / '.artifacts/online-art-20261206/native-live-ui-and-combat-action-gaps-9918.json'
PREFIX = 'QQTang-Local/runtime/client-patched/'
TRACK_IDS = (44, 45)


def capture_reference(gap_path):
    data = IO['read'](gap_path)
    selected = [r for r in data['legacyPositiveMagicTracks'] if Path(r['nativePath']).stem in ('magic0044', 'magic0045')]
    if len(selected) != 2:
        raise ValueError('The native plume consumer audit has changed')
    return {'schemaVersion': 1, 'sourceArchiveSha256': data['pinnedArchiveSha256'], 'tracks': [
        {**{k: v for k, v in r.items() if k != 'consumers'}, 'consumers': [
            {k: c[k] for k in ('effect', 'effectSha256', 'trackIndex', 'keyTimesMs', 'registeredNpcSkills', 'consumable')}
            for c in r['consumers']]} for r in selected]}


def authored_keys():
    generation = IO['read'](HERE / 'generation.json')
    for ref in ({'file': generation['file'], 'sha256': generation['sha256']}, generation['prompt'],
                *generation['references']):
        if IO['record'](ROOT / ref['file'])['sha256'] != ref['sha256']:
            raise ValueError('The painted effect provenance bytes changed')
    with Image.open(HERE / 'master.png') as master:
        if master.mode != 'RGBA' or master.size != (1536, 1024):
            raise ValueError('Expected the original transparent 3-by-2 image')
        for row in range(2):
            cells = []
            for column in range(3):
                x, y = 512 * column, 512 * row
                cell = master.crop((x, y, x + 512, y + 512))
                alpha = cell.getchannel('A').point(lambda v: max(0, v - 4))
                if row == 1:
                    margin = Image.new('L', (512, 1))
                    margin.putdata([max(0, min(255, 255 * (min(x, 511-x) - 17) // 22)) for x in range(512)])
                    alpha = ImageChops.multiply(alpha, margin.resize(cell.size))
                bounds = alpha.point(lambda v: 255 if v >= 11 else 0).getbbox()
                if not bounds or any(delta <= 0 for delta in (bounds[2] - bounds[0], bounds[3] - bounds[1])):
                    raise ValueError('A painted plume key is missing')
                cell.putalpha(alpha)
                cells.append(cell.crop(bounds).convert('RGBa'))
            yield cells


def fit_frame(keys, stock, phase):
    target = stock.getchannel('A')
    bounds = target.point(lambda v: 255 if v >= 8 else 0).getbbox()
    if bounds is None:
        raise ValueError('A registered plume cel lost its visible range')
    left, top, right, bottom = bounds
    size = right - left, bottom - top
    key = min(1, int(phase))
    mix = phase - key
    start = keys[key].resize(size, Image.Resampling.LANCZOS)
    end = keys[key + 1].resize(size, Image.Resampling.LANCZOS)
    painter = Image.blend(start, end, mix).convert('RGBA')
    image = Image.new('RGBA', stock.size)
    image.alpha_composite(painter, (left, top))
    opacity = BASE['transfer_opacity'](image, target.histogram(), 21)
    if opacity is not None:
        image.putalpha(opacity)
    else:
        hist = target.histogram()
        desired = sum(i * n for i, n in enumerate(hist))
        alpha = image.getchannel('A')
        painted = sum(i * n for i, n in enumerate(alpha.histogram()))
        if not painted or not desired:
            raise ValueError('A fitted plume cel has no usable alpha')
        image.putalpha(alpha.point(lambda value: min(255, round(value * desired / painted))))
    return image


def build_bank(row, stock, keys, check):
    name = Path(row['nativePath']).stem
    metadata, _ = CODEC['inspect_native'](stock, metadata_only=True)
    frames = metadata['frames']
    if (metadata['version'], len(frames), sum(not f['empty'] for f in frames)) != (
            65536, row['originalDeclaredPositions'], row['nonemptyPositions']):
        raise ValueError(f'{name}: pinned plume framing changed')
    original_frames = {f['index']: CODEC['decode_native_frame'](stock, f) for f in frames if not f['empty']}
    variants, raster = {}, {}
    count = len(frames)
    for frame in frames:
        if frame['empty'] or frame['pixelMode'] != 3:
            raise ValueError(f'{name}: unsupported plume plane')
        index = frame['index']
        identity = frame['width'], frame['height'], frame['encodedPixelSha256']
        phase = 2 * index / (count - 1)
        if identity not in variants:
            variants[identity] = fit_frame(keys, original_frames[index], phase)
        raster[index] = variants[identity]
    rebuilt, output, decoded = CODEC['replace_frames'](stock, raster)
    if (len(rebuilt) != len(stock) or output['frameCount'] != metadata['frameCount']
            or IO['framing'](stock, frames) != IO['framing'](rebuilt, output['frames'])):
        raise ValueError(f'{name}: an original frame header or slot changed')
    result, proof = [], []
    active = {}
    for frame, picture in decoded:
        index = frame['index']
        alpha = picture.getchannel('A')
        stock_alpha = original_frames[index].getchannel('A')
        stock_hist = stock_alpha.histogram()
        authored_hist = alpha.histogram()
        before = sum(i * n for i, n in enumerate(stock_hist))
        after = sum(i * n for i, n in enumerate(authored_hist))
        if (not after or abs(after - before) / before > .24
                or picture.tobytes() == original_frames[index].tobytes()):
            raise ValueError(f'{name} {index}: new painted silhouette does not keep source visibility')
        result.append({'index': index, **IO['png_write'](HERE / name / f'{index:02}.png', picture, check)})
        proof.append({'index': index, 'offsetPx': frame['frameOffset'], 'size': list(picture.size),
                      'sourceIntegratedAlpha': before, 'paintedIntegratedAlpha': after,
                      'sourceAlphaBounds': stock_alpha.getbbox(), 'paintedAlphaBounds': alpha.getbbox()})
        active[index] = frame, picture
    return rebuilt, metadata, result, proof, active


def get_tracks(registration, archive):
    decoded, evidence = {}, {}
    for row in registration['tracks']:
        for record in row['consumers']:
            file = record['effect']
            raw = archive.read(PREFIX + file)
            if IO['digest'](raw) != record['effectSha256']:
                raise ValueError(f'{file}: pinned descriptor timing bytes changed')
            version, tracks, _ = ast.literal_eval(raw.decode('ascii'))
            slot = record['trackIndex']
            track, keys = tracks[slot]
            resource_id = int(Path(row['nativePath']).stem.removeprefix('magic'))
            if version != 9 or track[0] != resource_id or [key[0] for key in keys] != record['keyTimesMs']:
                raise ValueError(f'{file}: pinned native track binding changed')
            decoded.setdefault(file, []).append((slot, track, keys))
            evidence.setdefault(file, []).append({'trackIndex': slot, 'sampleIntervalMs': track[1][2],
                    'descriptor': track, 'keys': keys, 'effectSha256': record['effectSha256'],
                    'configurationBytesUnchanged': True})
    return decoded, evidence


def effects_at(track, keys, frames, when):
    start, finish = keys[0][0], keys[-1][0]
    if not start <= when < finish:
        return None
    step = (when - start) // track[1][2]
    frame, original = frames[min(step, len(frames) - 1)]
    for (t0, before), (t1, after) in zip(keys[:-1], keys[1:], strict=True):
        if t0 <= when < t1:
            break
    part = (when - t0) / (t1 - t0)
    values = [tuple(a + (b - a) * part for a, b in zip(p, q, strict=True)) if isinstance(p, tuple)
              else p + (q - p) * part for p, q in zip(before, after, strict=True)]
    xyz, scale, rotation, color, opacity = values
    alpha = original.getchannel('A').point(lambda value: min(255, round(value * opacity)))
    picture = ImageChops.multiply(original.convert('RGB'), Image.new('RGB', original.size, tuple(map(round, color))))
    picture.putalpha(alpha)
    picture = picture.convert('RGBa').resize(tuple(max(1, round(p * q)) for p, q in zip(picture.size, scale,
                         strict=True)), Image.Resampling.LANCZOS)
    if rotation:
        picture = picture.rotate(rotation, Image.Resampling.BICUBIC, expand=True)
    x, y = frame['frameOffset']
    shift = round(x * scale[0] + xyz[0]), round(y * scale[1] + xyz[1])
    return picture.convert('RGBA'), shift, step


def review_tracks(decoded, frames, check):
    receipts = {}
    for file, tracks in decoded.items():
        begin = min(keys[0][0] for _, _, keys in tracks)
        end = max(keys[-1][0] for _, _, keys in tracks)
        samples = {begin - 1, begin, begin + (end - begin) // 2, end - 1, end}
        samples.update(time for _, _, keys in tracks for time, _ in keys)
        samples = sorted(samples)
        width, height = 246, 248
        board = Image.new('RGB', (width * len(samples), height), '#324b3d')
        labels = ImageDraw.Draw(board)
        shots = []
        for number, value in enumerate(samples):
            pane = Image.new('RGBA', (width, height), '#385347')
            active = []
            for slot, track, keys in tracks:
                rendered = effects_at(track, keys, frames[track[0]], value)
                if rendered:
                    picture, (x, y), phase = rendered
                    pane.alpha_composite(picture, (width // 2 + x, height // 2 + y + 12))
                    active.append({'trackIndex': slot, 'frameIndex': phase})
            stem = Path(file).stem
            capture = IO['png_write'](HERE / 'time-windows' / stem / f'{value:04}.png', pane, check)
            shots.append({'timeMs': value, 'activeAuthoredTracks': active, **capture})
            board.paste(pane, (number * width, 0))
            labels.text((number * width + 7, 7), f'{stem} / {value} ms', fill='#fff4db')
        receipts[file] = {'samples': shots, 'contact': IO['png_write'](
            HERE / 'time-windows' / Path(file).stem / 'contact.png', board, check)}
    return receipts


def register(check, fixture, coverage):
    registration_output = HERE / 'source-registration.json'
    registration = capture_reference(coverage) if coverage else IO['read'](registration_output)
    registration_ref = IO['json_write'](registration_output, registration, check)
    data, index, entries = FIT['package'](SOURCE)
    by_path = {row['path'].replace(chr(92), '/').lower(): row for row in entries}
    with ZipFile(FIT['ARCHIVE']) as archive:
        descriptors, descriptor_proof = get_tracks(registration, archive)
    items, inputs, shapes, all_frames = [], [], [], {}
    for route, keys, resource_id in zip(registration['tracks'], authored_keys(), TRACK_IDS, strict=True):
        native = route['nativePath']
        entry = by_path[native]
        stock, stream = READER.unpack_resource(data, entry)
        original = IO['digest'](stock)
        if original != route['originalSha256']:
            raise ValueError(f'{native}: source archive image changed')
        binary, metadata, files, details, frames = build_bank(route, stock, keys, check)
        pin = {'nativePath': native, 'sourceSha256': original, 'sourcePacked': True, 'sourceLoose': False}
        items.append({**pin, **IO['write'](HERE / Path(native).name, binary, check), 'frames': files})
        inputs.append({**pin, 'sourcePackageEntry': entry, 'sourceCompressedSha256': stream, 'metadata': metadata})
        shapes.append({'nativePath': native, 'frames': details})
        all_frames[resource_id] = frames
    proof = IO['json_write'](HERE / 'art-evidence.json', {'schemaVersion': 1,
        'generation': IO['record'](HERE / 'generation.json'), 'sourceRegistration': registration_ref,
        'nativeFrames': shapes, 'nativeTrackProof': descriptor_proof,
        'staticTimeWindowReviews': review_tracks(descriptors, all_frames, check),
        'nativeRuntimeVerified': False}, check)
    overlay = HERE / 'jar-and-burst-mist-packed-transaction-v1'
    contract = {'schemaVersion': 1, 'sourceArchiveSha256': registration['sourceArchiveSha256'],
                'sourcePackage': {'sha256': IO['digest'](data)}, 'sourceIndex': {'sha256': IO['digest'](index)},
                'items': inputs}
    source = IO['json_write'](overlay / 'source-contract.json', contract, check)
    manifest = overlay / 'manifest.json'
    receipt = IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': __doc__,
               'sourceContract': source, 'artEvidence': proof, 'items': items}, check)
    if fixture:
        FIT['UTIL']['fixture'](SOURCE, manifest, contract, check)
    print(f"{len(items)} original plume resources and {sum(len(r['frames']) for r in items)} readback frames. {receipt['sha256']}")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--from-coverage', type=Path, default=None)
    args = parser.parse_args()
    register(args.check, args.fixture, args.from_coverage)
