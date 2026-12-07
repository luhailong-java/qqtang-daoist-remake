"""Compile original thunder and arc art for two gameplay effect tracks."""

import argparse
import ast
from pathlib import Path
import re
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageFilter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FIT = runpy.run_path(str(ROOT / 'assets/maps/spring-native-treasure-break-props-v1/prepare.py'))
IO = runpy.run_path(str(ROOT / 'assets/maps/spring-native-tutorial-bun-completion-v1/standing/native_frame_codec.py'))
CODEC = IO['NATIVE']
READER = CODEC['reader']
PREFIX = 'QQTang-Local/runtime/client-patched/'
EFFECTS = {
    'effect/leidian1.eff': [(20, 66, (0, 390)), (13, 66, (370, 895)),
                            (39, 45, (310, 665)), (39, 45, (310, 665))],
    'effect/emo.eff': [(39, 100, (205, 1005))],
    'effect/shandiandikang.eff': [(39, 100, (0, 785))],
}
CLIPS = {20: ('descending-bolt', 3, 6), 39: ('local-discharge', 4, 8)}
REFERENCE_FILES = [
    'assets/native-client-effects/spring-native-combat-warnings-v1/lightning.png',
    'assets/effects/states/cloudburst-explosion/01.png',
]


def effect_evidence(verify_root):
    tracks_by_id = {20: [], 39: []}
    with ZipFile(FIT['ARCHIVE']) as archive:
        client = archive.read(PREFIX + 'Client.exe')
        if b'effect\\leidian1.eff\0' not in client:
            raise ValueError('The fixed client does not select the asserted lightning descriptor')
        found = set()
        for member in archive.namelist():
            if not (member.startswith(PREFIX + 'effect/') and member.endswith('.eff')):
                continue
            raw = archive.read(member)
            if not re.search(rb"['\"]magic(?:20|39)['\"]", raw):
                continue
            path = member.removeprefix(PREFIX)
            found.add(path)
            version, tracks, initial = ast.literal_eval(raw.decode('ascii'))
            relevant = (20, 13, 39) if path == 'effect/leidian1.eff' else (20, 39)
            shape = [(slot[0], slot[1][2], tuple(m[0] for m in keys)) for slot, keys in tracks if slot[0] in relevant]
            if version != 9 or shape != EFFECTS.get(path):
                raise ValueError('Ground lightning timing or source tracks changed: ' + path)
            if verify_root and (verify_root / path).read_bytes() != raw:
                raise ValueError('Target client effect descriptor differs: ' + path)
            evidence = {'file': path, 'sha256': IO['digest'](raw), 'archiveMember': member,
                        'version': version, 'initial': initial,
                        'tracks': [{'slot': slot, 'keys': keys} for slot, keys in tracks]}
            for image_id in {slot[0] for slot, _ in tracks} & tracks_by_id.keys():
                if not all(slot[1][0] == f'magic{image_id}' for slot, _ in tracks if slot[0] == image_id):
                    raise ValueError('Incorrect magic label for effect ' + path)
                tracks_by_id[image_id].append(evidence)
        if found != EFFECTS.keys():
            raise ValueError('Fixed stock archive effect consumers changed')
    return tracks_by_id, IO['digest'](client)


def open_atlas(label):
    path = HERE / f'{label}-master.png'
    receipt_path = path.with_suffix('.png.generation.json')
    prompt = HERE / f'{label}-prompt.txt'
    receipt = IO['read'](receipt_path)
    expected_refs = [IO['record'](ROOT / file) for file in REFERENCE_FILES]
    actual_refs = [{k: reference[k] for k in ('file', 'sha256')} for reference in receipt['references']]
    record = IO['record'](path)
    if (receipt['sha256'] != record['sha256'] or receipt['file'] != record['file']
            or receipt['prompt'] != IO['record'](prompt) or actual_refs != expected_refs
            or not receipt['submittedParameters']['transparent_background']):
        raise ValueError('Master or used reference evidence differs for ' + label)
    atlas = IO['load_image'](path)
    if atlas.getchannel('A').getextrema()[0] != 0 or list(atlas.size) != [receipt['width'], receipt['height']]:
        raise ValueError('A true transparent master is required: ' + label)
    return atlas, {'master': record, 'generation': IO['record'](receipt_path),
                   'prompt': IO['record'](prompt), 'referencesActuallySubmitted': expected_refs}


def edge_points(width, box):
    left, top, right, bottom = box
    yield [y * width + left for y in range(top, bottom)]
    yield [y * width + right - 1 for y in range(top, bottom)]
    yield [top * width + x for x in range(left, right)]
    yield [(bottom - 1) * width + x for x in range(left, right)]


def place_opacity(output, width, box, scores, opacity):
    """Place aggregate opacity budget using the original painting's salience."""
    left, top, right, bottom = box
    candidates = [y * width + x for y in range(top, bottom) for x in range(left, right)
                  if not output[y * width + x]]
    if len(candidates) < len(opacity):
        raise ValueError('Native size/opacity metadata does not fit the requested window')
    # Register one subtle sample per empty edge. All remaining samples follow the painted shape.
    anchors = set()
    for edge in edge_points(width, box):
        if not any(output[i] or i in anchors for i in edge):
            anchors.add(max(edge, key=scores.__getitem__))
    if len(anchors) > len(opacity):
        raise ValueError('Too little native opacity to register all edges')
    ranked = sorted(candidates, key=scores.__getitem__, reverse=True)
    free_count = len(opacity) - len(anchors)
    chosen = [i for i in ranked if i not in anchors][:free_count]
    chosen.extend(sorted(anchors, key=scores.__getitem__, reverse=True))
    for index, value in zip(chosen, opacity, strict=True):
        output[index] = value


def register(tile, reference, image_id):
    width, height = reference.size
    reference_alpha = reference.getchannel('A')
    visible, core = FIT['coverage'](reference_alpha)
    core_box = core['box']
    core_alpha = tile.getchannel('A')
    shape = core_alpha.point(lambda a: 255 if a >= 54 else 0).getbbox()
    if shape is None:
        shape = core_alpha.getbbox()
    if shape is None:
        raise ValueError('An authored lightning pose is empty')
    if min(shape[0], shape[1], tile.width - shape[2], tile.height - shape[3]) < 3:
        raise ValueError('Atlas pose crosses its cell gutter')
    left, top, right, bottom = core_box
    paint = tile.crop(shape).convert('RGBa').resize((right-left, bottom-top), Image.Resampling.LANCZOS).convert('RGBA')
    canvas = Image.new('RGBA', reference.size)
    canvas.paste(paint, (left, top))
    alpha = canvas.getchannel('A')
    narrow = alpha.filter(ImageFilter.GaussianBlur(max(0.65, width * 0.026)))
    halo = alpha.filter(ImageFilter.GaussianBlur(max(0.95, width * (0.11 if image_id == 20 else 0.055))))
    source_colors = list(canvas.get_flattened_data())
    primary = [(a*0.76 + n*0.20 + (r*0.2+g*0.55+b*0.25)*a*0.04/255)
               for (r,g,b,a), n in zip(source_colors, narrow.tobytes(), strict=True)]
    halo_scores = [n*0.40 + h*0.60 for n,h in zip(narrow.tobytes(), halo.tobytes(), strict=True)]
    histogram = reference_alpha.histogram()
    def alpha_values(low, high):
        return [a for a in range(high - 1, low - 1, -1) for _ in range(histogram[a])]

    output = bytearray(width * height)
    place_opacity(output, width, core_box, primary, alpha_values(32, 256))
    place_opacity(output, width, visible['box'], halo_scores, alpha_values(8, 32))
    # Glows retain the authored ice hue at diffuse pixels with zero source opacity.
    cold = (159, 205, 251) if image_id == 20 else (96, 163, 204)
    pixels = []
    for (r,g,b,a), opacity in zip(source_colors, output, strict=True):
        if not opacity:
            pixels.append((0, 0, 0, 0))
            continue
        mix = a / 255
        color = tuple(round(near*mix + diffuse*(1-mix)) for near,diffuse in zip((r,g,b), cold, strict=True))
        pixels.append((*color, opacity))
    canvas.putdata(pixels)
    return canvas, {'artCropInCell': shape, 'coreTargetBounds': core_box, 'glowTargetBounds': visible['box']}


def build(base_data, verify_root, check):
    fixed_package, _, fixed_rows = FIT['package'](FIT['ORIGINAL'])
    fixed = {row['path'].replace('\\','/').casefold():row for row in fixed_rows}
    base_package, base_index, base_rows = FIT['package'](base_data)
    base = {row['path'].replace('\\','/').casefold():row for row in base_rows}
    evidence, client_digest = effect_evidence(verify_root)
    review = Image.new('RGBA', (1200, 880), '#273d39')
    review.paste('#dbc497', (0, 255, 1200, 510))
    review.paste('#dbc497', (0, 695, 1200, 880))
    draw = ImageDraw.Draw(review)
    items, sources, proofs = [], [], []
    for image_id, (name, columns, frame_count) in CLIPS.items():
        native = f'object/magic/magic{image_id:04d}.img'
        row = fixed[native]
        raw, compressed = READER.unpack_resource(fixed_package, row)
        current = base[native]
        if current != row or READER.unpack_resource(base_package, current) != (raw, compressed):
            raise ValueError('The target slot already differs from the pinned source: ' + native)
        metadata, _ = CODEC['inspect_native'](raw, metadata_only=True)
        frames = metadata['frames']
        if (metadata['version'] != 65536 or metadata['directions'] != 1 or metadata['trailingByteLength']
                or len(frames) != frame_count or any(frame['empty'] or frame['pixelMode'] != 3 for frame in frames)):
            raise ValueError('Packed ground-lightning framing changed: ' + native)
        atlas, provenance = open_atlas(name)
        poses, window_proof = {}, []
        for frame in frames:
            i = frame['index']
            column, row_index = i % columns, i // columns
            cell = (atlas.width * column // columns, atlas.height * row_index // 2,
                    atlas.width * (column + 1) // columns, atlas.height * (row_index + 1) // 2)
            original = CODEC['decode_native_frame'](raw, frame)
            poses[i], placement = register(atlas.crop(cell), original, image_id)
            window_proof.append({'cell': cell, 'sourceAlpha': FIT['coverage'](original.getchannel('A')), **placement})
        out, _, decoded = CODEC['replace_frames'](raw, poses)
        encoded, _ = CODEC['inspect_native'](out, metadata_only=True)
        if len(out) != len(raw) or IO['framing'](raw, frames) != IO['framing'](out, encoded['frames']):
            raise ValueError('DIMG headers or native frame addressing changed: ' + native)
        renders = []
        seen = set()
        proof = {'resource': native, 'purpose': name, 'generation': provenance,
                 'effectDescriptors': evidence[image_id], 'frames': window_proof}
        for old, new, (_, picture), sample in zip(frames, encoded['frames'], decoded, window_proof, strict=True):
            i = old['index']
            actual = FIT['coverage'](picture.getchannel('A'))
            if (new['frameOffset'] != old['frameOffset'] or picture.size != (old['width'],old['height'])
                    or actual != sample['sourceAlpha'] or new['encodedPixelSha256'] == old['encodedPixelSha256']):
                raise ValueError(f'Native geometry or visibility diverges at {native} frame {i}: {actual}')
            seen.add(new['encodedPixelSha256'])
            frame_record = IO['png_write'](HERE / str(image_id) / f'frame-{i:02d}.png', picture, check)
            renders.append({'index': i, **frame_record})
            sample.update(index=i, nativeOffset=old['frameOffset'], size=picture.size, readbackAlpha=actual, decoded=frame_record)
            x = i * (1200 // frame_count) + (1200 // frame_count) // 2
            top, bottom, origin_y, label_y = (0, 255, 254, 239) if image_id == 20 else (510, 695, 75, 155)
            origin_x = x if image_id == 20 else x - 30
            for y, label_color in ((top, '#eaddb5'), (bottom, '#263833')):
                review.alpha_composite(picture, (origin_x + old['frameOffset'][0], y + origin_y + old['frameOffset'][1]))
                draw.text((x - 22, y + label_y), f'{image_id} / {i}', fill=label_color)
        if len(seen) != frame_count:
            raise ValueError('A thunder pose was duplicated')
        common = {'nativePath': native, 'sourceSha256': IO['digest'](raw), 'sourcePacked': True, 'sourceLoose': False}
        items.append({**common, **IO['write'](HERE / str(image_id) / Path(native).name, out, check), 'frames': renders})
        sources.append({**common, 'sourcePackageEntry': current, 'sourceCompressedSha256': compressed, 'metadata': metadata})
        proofs.append(proof)
    preview = IO['png_write'](HERE / 'native-contact.png', review.convert('RGB'), check)
    IO['json_write'](HERE / 'render-evidence.json', {'schemaVersion':1,'fixedClientExecutableSha256':client_digest,
                    'alphaThresholds':[8,32],'items':proofs,'review':preview}, check)
    source = {'schemaVersion': 1, 'sourceArchiveSha256': 'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7',
              'sourcePackage': {'sha256': IO['digest'](base_package)}, 'sourceIndex': {'sha256': IO['digest'](base_index)},
              'items': sources}
    return items, source


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--verify-effect-root', type=Path)
    parser.add_argument('--base-data', type=Path, default=FIT['ORIGINAL'])
    parser.add_argument('--overlay', choices=('ground-lightning-fixture-v1','ground-lightning-live-v1'),
                        default='ground-lightning-fixture-v1')
    args = parser.parse_args()
    items, contract = build(args.base_data, args.verify_effect_root, args.check)
    folder = HERE / args.overlay
    source = IO['json_write'](folder / 'source-contract.json', contract, args.check)
    manifest = folder / 'manifest.json'
    IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': 'Original ground lightning and local arc',
                    'sourceContract': source, 'items': items}, args.check)
    if args.fixture:
        FIT['UTIL']['fixture'](args.base_data, manifest, contract, args.check)
    print('Two native lightning clips, 14 source frame positions and all shared gameplay keys verified.')


if __name__ == '__main__':
    main()
