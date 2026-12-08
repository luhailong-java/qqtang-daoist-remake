"""Register the original native adventure combat and use-effect artwork."""

import argparse
from pathlib import Path
import runpy
from types import SimpleNamespace
from zipfile import ZipFile

from PIL import Image, ImageChops


HERE = Path(__file__).resolve().parent
PLUME = runpy.run_path(str(HERE.parent / 'spring-native-jar-and-burst-mist-v1/prepare.py'))
ROOT, FIT, IO, CODEC, READER, SOURCE = (
    PLUME[key] for key in ('ROOT', 'FIT', 'IO', 'CODEC', 'READER', 'SOURCE'))
ARCHIVE = FIT['ARCHIVE']
IDS = (30, 31, 32, 33, 36, 37, 38, 42, 43, 46)
ART = {
    30: ('ember-and-ring', (0,)),
    31: ('ember-and-ring', (1, 2)),
    32: ('rotating-qi', (0, 1, 2)),
    33: ('rotating-qi', (3, 4, 5)),
    36: ('night-spirit', (0,)),
    37: ('night-spirit', (1, 2)),
    38: ('night-spirit', (3, 4, 5)),
    42: ('medicine-light', (0, 1, 2)),
    43: ('medicine-light', (3, 4, 5)),
    46: ('ember-and-ring', (3, 4, 5)),
}


def capture_coverage(path):
    report = IO['read'](path)
    rows = [row for row in report['legacyPositiveMagicTracks']
            if int(Path(row['nativePath']).stem.removeprefix('magic')) in IDS]
    rows.sort(key=lambda row: row['nativePath'])
    if len(rows) != len(IDS):
        raise ValueError('Some requested effect banks are missing from the source coverage')
    return {'schemaVersion': 1, 'sourceArchiveSha256': report['pinnedArchiveSha256'], 'tracks': rows}


def extract_keys():
    masters, receipts = {}, {}
    for name, _ in ART.values():
        if name in masters:
            continue
        folder = HERE / name
        generated = IO['read'](folder / 'generation.json')
        for ref in (generated['master'], generated['prompt'], *generated['references']):
            if IO['record'](ROOT / ref['file'])['sha256'] != ref['sha256']:
                raise ValueError(f'{name}: the painted reference changed')
        with Image.open(folder / 'master.png') as opened:
            if opened.mode != 'RGBA' or opened.size != (1536, 1024):
                raise ValueError(f'{name}: the verified transparent layout differs')
            master = opened.copy()
        cels = []
        feather = Image.new('L', (512, 1))
        feather.putdata([min(255, max(0, 255 * (min(x, 511-x) - 5) // 14)) for x in range(512)])
        for position in range(6):
            x, y = position % 3 * 512, position // 3 * 512
            image = master.crop((x, y, x+512, y+512))
            if (name, position) == ('night-spirit', 0):
                alpha = image.getchannel('A').point(lambda value: min(255, max(0, (value - 57) * 255 // 177)))
            else:
                alpha = image.getchannel('A').point(lambda value: max(0, value - 6))
            alpha = ImageChops.multiply(alpha, feather.resize(image.size))
            alpha = ImageChops.multiply(alpha, feather.transpose(Image.Transpose.TRANSPOSE).resize(image.size))
            shape = alpha.point(lambda value: 255 if value >= 12 else 0).getbbox()
            if shape is None:
                raise ValueError(f'{name} {position}: the reference has no independent painted cel')
            image.putalpha(alpha)
            cels.append(image.crop(shape).convert('RGBa'))
        masters[name] = cels
        receipts[name] = IO['record'](folder / 'generation.json')
    return {i: [masters[name][slot] for slot in slots] for i, (name, slots) in ART.items()}, receipts


def luminous_spiral(art, source, phase, index):
    """The original dark spiral uses a light-only layer; encode the new art on black."""
    original = source.convert('L')
    animated = art.rotate(index * 13, Image.Resampling.BICUBIC)
    if phase:
        next_turn = art.transpose(Image.Transpose.FLIP_LEFT_RIGHT).rotate(-index * 7, Image.Resampling.BICUBIC)
        animated = Image.blend(animated, next_turn, phase * .33)
    picture = Image.new('RGBA', source.size, '#000000')
    extent = round(source.width * .91)
    view = animated.resize((extent, extent), Image.Resampling.LANCZOS).convert('RGBA')
    old = sum(i * n for i, n in enumerate(original.histogram()))
    new = sum(i * n for i, n in enumerate(view.convert('L').histogram()))
    gain = min(.84, max(.13, old / max(1, new) * 1.9))
    view.putalpha(view.getchannel('A').point(lambda value: round(value * gain)))
    picture.alpha_composite(view, ((source.width - extent) // 2, (source.height - extent) // 2))
    return picture


def paint(keys, source, phase, ident, index):
    if ident == 37:
        first = keys[0].resize((256, 256), Image.Resampling.LANCZOS)
        second = keys[1].resize((256, 256), Image.Resampling.LANCZOS)
        return luminous_spiral(Image.blend(first, second, phase), source, phase, index)
    if len(keys) == 1:
        keys = keys * 3
        phase = 0
    elif len(keys) == 2:
        keys = [keys[0], keys[1], keys[0]]
    else:
        phase = phase * 2
    if ident == 42 and index == 0:
        keys = [keys[0]] * 3
        phase = 0
    return PLUME['fit_frame'](keys, source, phase)


def bank(route, raw, keys, ident, check):
    m, _ = CODEC['inspect_native'](raw, metadata_only=True)
    frames = m['frames']
    nonempty = [f for f in frames if not f['empty']]
    if (m['version'], len(frames), len(nonempty), m['trailingByteLength']) != (
            65536, route['originalDeclaredPositions'], route['nonemptyPositions'], 0):
        raise ValueError(f'{ident}: unsupported original frame header')
    variants, source, art = {}, {}, {}
    for position, frame in enumerate(nonempty):
        i = frame['index']
        if frame['pixelMode'] != 3:
            raise ValueError(f'{ident} {i}: unsupported native plane')
        original = CODEC['decode_native_frame'](raw, frame)
        sig = frame['width'], frame['height'], frame['encodedPixelSha256']
        if sig not in variants:
            variants[sig] = paint(keys, original, position / max(1, len(nonempty) - 1), ident, i)
        source[i] = original
        art[i] = variants[sig]
    binary, result, readback = CODEC['replace_frames'](raw, art)
    if (len(binary) != len(raw) or IO['framing'](raw, nonempty)
            != IO['framing'](binary, [f for f in result['frames'] if not f['empty']])):
        raise ValueError(f'{ident}: a frame offset, empty slot or nonpixel byte changed')
    bitmaps, facts, timing = [], [], {}
    for frame, image in readback:
        i = frame['index']
        alpha = image.getchannel('A')
        if not alpha.getbbox() or image.tobytes() == source[i].tobytes():
            raise ValueError(f'{ident} {i}: an authored render is blank or retains stock pixels')
        input_alpha = source[i].getchannel('A')
        before = sum(j * n for j, n in enumerate(input_alpha.histogram()))
        after = sum(j * n for j, n in enumerate(alpha.histogram()))
        if abs(after - before) / before > .34:
            raise ValueError(f'{ident} {i}: native effect visibility changed ({before}, {after})')
        record = IO['png_write'](HERE / f'{ident:04}' / f'{i:02}.png', image, check)
        bitmaps.append({'index': i, **record})
        facts.append({'index': i, 'frameOffset': frame['frameOffset'], 'size': list(image.size),
                      'sourceIntegratedAlpha': before, 'authoredIntegratedAlpha': after, 'file': record})
        if ident == 37:
            light = image.convert('L')
            preview = Image.new('RGBA', image.size, (184, 210, 229, 0))
            preview.putalpha(light.point(lambda value: min(255, value * 2)))
            timing[i] = frame, preview
        else:
            timing[i] = frame, image
    empty_slots = [f['index'] for f in frames if f['empty']]
    timing.update({i: ({'frameOffset': [0, 0]}, Image.new('RGBA', (1, 1))) for i in empty_slots})
    return binary, m, bitmaps, {'nativePath': route['nativePath'], 'originalEmptySlots': empty_slots,
                              'frames': facts}, timing


def build(register, check, exercise):
    path = HERE / 'source-registration.json'
    registration = capture_coverage(register) if register else IO['read'](path)
    origin = IO['json_write'](path, registration, check)
    master_keys, generation = extract_keys()
    data, index, package = FIT['package'](SOURCE)
    by_path = {r['path'].replace(chr(92), '/').lower(): r for r in package}
    with ZipFile(ARCHIVE) as archive:
        names = {name.casefold(): name for name in archive.namelist()}
        files = SimpleNamespace(read=lambda path: archive.read(names[path.casefold()]))
        descriptors, descriptor_proof = PLUME['get_tracks'](registration, files)
    items, sources, geometry, frames = [], [], [], {}
    for route in registration['tracks']:
        native = route['nativePath']
        ident = int(Path(native).stem.removeprefix('magic'))
        entry = by_path[native]
        raw, stream = READER.unpack_resource(data, entry)
        digest = IO['digest'](raw)
        if digest != route['originalSha256']:
            raise ValueError(f'{native}: package no longer matches the fixed source')
        binary, metadata, bitmaps, proof, frames[ident] = bank(route, raw, master_keys[ident], ident, check)
        pin = {'nativePath': native, 'sourceSha256': digest, 'sourcePacked': True, 'sourceLoose': False}
        items.append({**pin, **IO['write'](HERE / Path(native).name, binary, check), 'frames': bitmaps})
        sources.append({**pin, 'sourcePackageEntry': entry, 'sourceCompressedSha256': stream, 'metadata': metadata})
        geometry.append(proof)
    windows = PLUME['review_tracks'].__globals__
    windows['HERE'] = HERE
    review = PLUME['review_tracks'](descriptors, frames, check)
    evidence = IO['json_write'](HERE / 'art-evidence.json', {'schemaVersion': 1, 'sourceRegistration': origin,
        'generation': generation, 'nativeFrames': geometry, 'nativeTrackProof': descriptor_proof,
        'staticTimeWindowReviews': review, 'nativeRuntimeVerified': False}, check)
    overlay = HERE / 'original-adventure-action-cues-packed-v1'
    contract = {'schemaVersion': 1, 'sourceArchiveSha256': registration['sourceArchiveSha256'],
                'sourcePackage': {'sha256': IO['digest'](data)}, 'sourceIndex': {'sha256': IO['digest'](index)},
                'items': sources}
    source = IO['json_write'](overlay / 'source-contract.json', contract, check)
    manifest = overlay / 'manifest.json'
    receipt = IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': __doc__,
        'sourceContract': source, 'artEvidence': evidence, 'items': items}, check)
    if exercise:
        FIT['UTIL']['fixture'](SOURCE, manifest, contract, check)
    print(f"{len(items)} original encounter banks; {sum(len(r['frames']) for r in items)} readback frames. {receipt['sha256']}")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--from-coverage', type=Path)
    args = parser.parse_args()
    build(args.from_coverage, args.check, args.fixture)
