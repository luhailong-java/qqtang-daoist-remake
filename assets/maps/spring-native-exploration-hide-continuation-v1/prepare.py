
"""Export the paired exploration leaf trigger and the authored hollow-tree sway."""

import argparse
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
FIRST = runpy.run_path(str(HERE.parent / 'spring-native-active-trigger-finish-v1/prepare.py'))
PROP, MAP, UTIL, CODEC, READER, ROOT, ORIGINAL, key = (
    FIRST[name] for name in ('PROP', 'MAP', 'UTIL', 'CODEC', 'READER', 'ROOT', 'ORIGINAL', 'key')
)
package, record, digest, read, write, write_png, write_json = (
    UTIL[name] for name in ('package', 'record', 'digest', 'read', 'write', 'write_png', 'write_json')
)
PHASES = {1: (44, 3, 1), 2: (42, 3, 1), 3: (42, 2, 0), 4: (42, 1, 1)}
HIGH_RES = HERE.parent / 'exploration/pieces/16114-exploration-v3.png'
HIGH_RES_PROOF = HIGH_RES.with_suffix('.png.source.json')
WAVE = HERE.parent / 'spring-native-transparent-props-wave-v3/manifest.json'
DONOR = HERE.parent / 'spring-native-active-trigger-finish-v1/manifest.json'
TARGETS = (16104, 16114)
DONOR_PATH = 'object/mapelem/exploration/elem112_trigger.img'


def get_owned(manifest, path):
    row = next(item for item in read(manifest)['items'] if key(item['nativePath']) == path)
    file = ROOT / row['file']
    art = file.read_bytes()
    if digest(art) != row['sha256']:
        raise ValueError(f'Previously reviewed art changed: {path}')
    return file, art


def canopy_sway(master, size, offset, phase):
    """Blend the crown registration back to the same rooted base below the leaves."""
    width, height = size
    base_width, left_spread, right_spread = PHASES[phase]
    scale = 4
    base_x = -offset[0] + (47 - base_width) / 2
    source = master.resize((master.width, scale * height), Image.Resampling.LANCZOS)
    drawing = Image.new('RGBa', (scale * width, scale * height))
    for y in range(source.height):
        taper = min(1, max(0, (.4 - y / source.height) / .24))
        weight = taper * taper * (3 - 2 * taper)
        first = round(scale * ((1 - weight) * base_x - weight * left_spread))
        last = round(scale * ((1 - weight) * (base_x + base_width) + weight * (width + right_spread)))
        band = source.crop((0, y, master.width, y + 1))
        drawing.paste(band.resize((last - first, 1), Image.Resampling.BICUBIC), (first, y))
    evidence = {'operation': 'supersampled crown sway with fixed base center',
                'baseWidth': base_width, 'baseX': base_x, 'crownEdgeRegistration': [left_spread, right_spread],
                'artSource': record(HIGH_RES), 'artProvenance': record(HIGH_RES_PROOF)}
    return drawing.resize(size, Image.Resampling.LANCZOS).convert('RGBA'), evidence


def tree_track(before, frames, owned_stand):
    stand_path, stand = owned_stand
    m, _ = CODEC['inspect_native'](stand, metadata_only=True)
    pose, = m['frames']
    if pose['frameOffset'] != frames[0]['frameOffset']:
        raise ValueError('The tree opener is no longer grounded at the original standing offset')
    first = CODEC['decode_native_frame'](stand, pose)
    if read(HIGH_RES_PROOF)['sha256'] != record(HIGH_RES)['sha256']:
        raise ValueError('Source art differs from the recorded original artwork')
    with Image.open(HIGH_RES) as artwork:
        bounds = FIRST['FIT']['visible_alpha'](artwork).getbbox()
        master = artwork.crop(bounds).convert('RGBa')
    drawings, evidence = {0: first}, [{'ownedStandingStart': record(stand_path)}]
    for f in frames[1:]:
        raw_img = CODEC['decode_native_frame'](before, f)
        i, offset = f['index'], f['frameOffset']
        if raw_img.height + offset[1] != first.height + pose['frameOffset'][1]:
            raise ValueError('Fixed source baseline changed between the rooted tree poses')
        image, trace = canopy_sway(master, raw_img.size, offset, i)
        drawings[i] = image
        evidence.append({**trace, 'crop': list(bounds)})
    result, _, _ = CODEC['replace_frames'](before, drawings)
    return result, evidence


def source_maps(client):
    specs = {}
    for ident, spec, error in MAP['native_sources']((*TARGETS, 16112), independently_registered=True):
        if error or not any(use['count'] for use in spec['mapUses']):
            raise ValueError(f'No independent native map registration for {ident}: {error}')
        specs[ident] = spec
    if client:
        MAP['verify_live_maps']({'items': [specs[ident] for ident in TARGETS]}, client)
    return specs


def build(check, client, base_data):
    specs = source_maps(client)
    packed, _, rows = package(ORIGINAL)
    original = {key(row['path']): row for row in rows}
    stand_paths = {ident: key(spec['nativePath']) for ident, spec in specs.items()}
    owned_stands = {ident: get_owned(WAVE if ident in TARGETS else FIRST['STANDING'][0], path)
                   for ident, path in stand_paths.items()}
    donor_path, donor = get_owned(DONOR, DONOR_PATH)
    donor_stock, _ = READER.unpack_resource(packed, original[DONOR_PATH])
    if base_data.resolve() != ORIGINAL.resolve():
        active, _, rows = package(base_data)
        index = {key(row['path']): row for row in rows}
        for path, (_, art) in ((stand_paths[ident], item) for ident, item in owned_stands.items()):
            if READER.unpack_resource(active, index[path])[0] != art:
                raise ValueError(f'Pinned installation has a different standing pose: {path}')
        if READER.unpack_resource(active, index[DONOR_PATH])[0] != donor:
            raise ValueError('The pinned installation is missing the original sibling trigger group')

    with ZipFile(UTIL['ARCHIVE']) as archive:
        registry = archive.read(UTIL['REGISTRY'])
    board = Image.new('RGBA', (7 * 120, 2 * 154), '#284238')
    labels = ImageDraw.Draw(board)
    tracks, items, contracts = [], [], []
    for group, ident in enumerate(TARGETS):
        action = stand_paths[ident].replace('_stand.img', '_trigger.img')
        if action not in specs[ident]['otherSourceStates']:
            raise ValueError(f'The independently registered art path is missing its trigger: {ident}')
        entry = original[action]
        before, comp = READER.unpack_resource(packed, entry)
        md, _ = CODEC['inspect_native'](before, metadata_only=True)
        frames = md['frames']
        if any(frame['empty'] or frame['pixelMode'] != 3 for frame in frames):
            raise ValueError(f'Unsupported format for {ident}')
        if ident == 16104:
            if before != donor_stock:
                raise ValueError('Native shared leaf trigger no longer matches')
            output = donor
            trace = [{'originalTriggerAlias': DONOR_PATH, 'sharedSourceSha256': digest(donor_stock),
                      'ownedDonorArt': record(donor_path)} for _ in frames]
        else:
            output, trace = tree_track(before, frames, owned_stands[ident])
        after, _ = CODEC['inspect_native'](output, metadata_only=True)
        folder = HERE / str(ident)
        prev, exports = 0, []
        for original_frame, frame, evidence in zip(frames, after['frames'], trace, strict=True):
            i, start = frame['index'], frame['pixelDataOffset']
            stock = CODEC['decode_native_frame'](before, original_frame)
            actual = CODEC['decode_native_frame'](output, frame)
            alpha = actual.getchannel('A')
            old = MAP['coverage'](stock.getchannel('A'))
            edge, fill = FIRST['ALPHA_ERRORS'](old, alpha)
            if (edge > 1 or fill > .12 or actual.size != stock.size
                    or frame['frameOffset'] != original_frame['frameOffset'] or output[prev:start] != before[prev:start]):
                raise ValueError(f'Native readback mismatch: {ident}/{i}')
            prev = start + frame['pixelByteLength']
            evidence.update(index=i,nativeOffset=frame['frameOffset'],stockAlpha=old,
                            nativeAlpha=MAP['coverage'](alpha),maxEdgeDelta=edge,maxFillDelta=fill)
            frame_work = write_png(folder / f'trigger-{i:02d}.png', actual, check)
            exports.append({'index': i, **frame_work})
            x, y = i * 120, group * 154
            scale = 2 if stock.height <= 74 else 1
            view = actual.resize((actual.width * scale, actual.height * scale), Image.Resampling.NEAREST)
            px, py = frame['frameOffset']
            board.alpha_composite(view,(x + 13 + 2 * px, y + 14 + 2 * py))
            labels.text((x + 4, y + 1), f'{ident} / {i}', fill='#efd9ac')
        if len(output) != len(before) or output[prev:] != before[prev:]:
            raise ValueError(f'Trailer differed from the pinned original: {ident}')
        core = {'nativePath': entry['path'].replace('\\', '/'), 'sourceSha256': digest(before),
                'sourcePacked': True, 'sourceLoose': False}
        items.append({**core, **write(folder / Path(action).name, output, check), 'frames': exports})
        contracts.append({**core, 'sourcePackageEntry': entry, 'sourceCompressedSha256': comp, 'metadata': md})
        tracks.append({'elementId': ident, 'nativePath': core['nativePath'], 'frames': trace,
                       'standingArt': record(owned_stands[ident][0]), 'placements': specs[ident]['mapUses'],
                       'registration': FIRST['registration'](registry, ident)})
    contact = write_png(HERE / 'native-contact.png', board, check)
    evidence = write_json(HERE / 'art-evidence.json', {'schemaVersion': 1, 'contact': contact,
                          'registryPath': UTIL['REGISTRY'],'registrySha256': digest(registry), 'tracks': tracks,
                          'siblingStandingArt': record(owned_stands[16112][0]),
                          'siblingTriggerArt': record(donor_path)}, check)
    write_json(HERE / 'manifest.json', {'schemaVersion': 1, 'evidence': evidence, 'items': items}, check)
    return items, contracts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--verify-client-maps', type=Path)
    parser.add_argument('--base-data', type=Path, default=ORIGINAL)
    parser.add_argument('--overlay', choices=('exploration-hide-fixture-v1', 'exploration-hide-live-v1'),
                        default='exploration-hide-fixture-v1')
    args = parser.parse_args()
    items, contracts = build(args.check, args.verify_client_maps, args.base_data)
    manifest, contract = PROP['overlay'](HERE / args.overlay, args.base_data, items, contracts, args.check)
    if args.fixture:
        UTIL['fixture'](args.base_data, manifest, contract, args.check)
    print(f"Verified {len(items)} original exploration triggers and {sum(len(row['frames']) for row in items)} poses.")


if __name__ == '__main__':
    main()
