"""Rebuild the private Role15 walking face and mouth with owned standing art."""

import argparse
from configparser import ConfigParser
from pathlib import Path
import re
import runpy
from zipfile import ZipFile

from PIL import Image


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
BODY_PATH = HERE.parent / 'classics-lin-private-body-motion-v1/prepare.py'
BODY = runpy.run_path(str(BODY_PATH))
IO = runpy.run_path(str(ROOT / 'assets/maps/spring-native-tutorial-bun-completion-v1/standing/native_frame_codec.py'))
NATIVE = IO['NATIVE']
HELD = HERE.parent / 'classics-lin-private-face-matte-v1/manifest.json'
REGISTRATION = HERE / 'source-registration.json'
FACINGS = BODY['FACINGS']
LAYERS = ('face', 'mouth')
PHASES = 6
HEAD_FACTOR = 0.24


def path_for(layer, action):
    return BODY['native_path'](layer, action)


def capture():
    paths = [path_for(layer, action) for layer in LAYERS for action in ('stand', 'walk')]
    source = IO['capture'](paths)
    prefix = BODY['PREFIX']
    pattern = re.compile(re.escape(prefix) + r'object/player/player(\d+)\.ini', re.IGNORECASE)
    consumers = {layer: [] for layer in LAYERS}
    with ZipFile(BODY['ARCHIVE']) as archive:
        for extension, field in (('idx', 'sourceIndexSha256'), ('pkg', 'sourcePackageSha256')):
            if IO['digest'](archive.read(prefix + f'data/object.{extension}')) != source[field]:
                raise ValueError(f'Extracted object.{extension} differs from the pinned release')
        for name in archive.namelist():
            match = pattern.fullmatch(name)
            if match:
                ini = ConfigParser(interpolation=None)
                ini.read_string(archive.read(name).decode('gb18030'))
                for layer in LAYERS:
                    if ini.getint('walk', layer, fallback=0) == BODY['BASE_ID']:
                        consumers[layer].append(int(match[1]))
        if any(prefix + path in archive.namelist() for path in paths):
            raise ValueError('A loose stock facial file shadows a registered resource')
    if consumers != {layer: [BODY['ROLE']] for layer in LAYERS}:
        raise ValueError('Walking banks must be private to the pinned Role15 defaults')
    for path in paths:
        contract = source['resources'][path]
        frame_count = len(FACINGS) if path.endswith('_stand.img') else len(FACINGS) * PHASES
        if (contract['directionCount'] != len(FACINGS) or contract['frameCount'] != frame_count
                or [frame['index'] for frame in contract['frames']] != list(range(frame_count))
                or any(frame['pixelMode'] != 3 for frame in contract['frames'])):
            raise ValueError(f'Native directional slots or transparency format changed for {path}')
    return {**source, 'roleId': BODY['ROLE'], 'defaultWalkConsumers': consumers}


def owned_stand(item, stand):
    path = (ROOT / item['file']).resolve(strict=True)
    if not path.is_relative_to(HELD.parent) or IO['record'](path) != {
        'file': item['file'], 'sha256': item['sha256'],
    }:
        raise ValueError(f'Owned standing pixels changed for {item["nativePath"]}')
    raw = path.read_bytes()
    metadata, _ = NATIVE['inspect_native'](raw, metadata_only=True)
    frames = IO['frame_data'](metadata)
    if item['sourceSha256'] != stand['sourceSha256'] or IO['framing'](raw, frames) != stand['framing']:
        raise ValueError('Owned standing art does not match its original native windows')
    if metadata['directions'] != len(FACINGS) or len(frames) != len(FACINGS):
        raise ValueError('Owned standing art changed its direction count')
    return [NATIVE['decode_native_frame'](raw, frame) for frame in frames]


def build_layer(layer, source, item, check):
    stand = source['resources'][path_for(layer, 'stand')]
    native_path = path_for(layer, 'walk')
    walk = source['resources'][native_path]
    original = owned_stand(item, stand)
    if layer == 'mouth' and original[FACINGS.index('back')].tobytes() != original[FACINGS.index('front')].tobytes():
        raise ValueError('Standing mouth no longer aliases the back and front')
    pictures = {}
    for target in walk['frames']:
        index = target['index']
        heading, phase = divmod(index, PHASES)
        source_frame = stand['frames'][heading]
        art = original[heading]
        sway = BODY['BODY_SWAY'][phase] * HEAD_FACTOR
        lift = BODY['BODY_LIFT'][phase] * HEAD_FACTOR
        if layer == 'mouth' and FACINGS[heading] == 'back':
            art = Image.new('RGBA', tuple(target['size']))
        elif sway or lift or any(source_frame[key] != target[key] for key in ('size', 'offset')):
            art = BODY['crop_placed'](art, source_frame, target, sway, lift)
        pictures[index] = art
    native, decoded = IO['encode'](walk, pictures)
    readback, _ = BODY['read_frames'](native)
    stats = []
    for index, (art, actual) in enumerate(zip(decoded, readback, strict=True)):
        if art.tobytes() != actual.tobytes() or art.size != actual.size:
            raise ValueError(f'Encoded raster differs in {native_path} slot {index}')
        heading, phase = divmod(index, PHASES)
        blank = layer == 'mouth' and FACINGS[heading] == 'back'
        alpha = IO['measure'](actual)
        if blank != (actual.getchannel('A').getbbox() is None):
            raise ValueError(f'Unexpected fully transparent state in {native_path} slot {index}')
        if not blank:
            ref = IO['alpha'](original[heading], 32)['visiblePixels']
            if alpha['32']['visiblePixels'] < ref * 0.7:
                raise ValueError(f'Excessive clipping in {native_path} slot {index}')
        stats.append({'index': index, 'facing': FACINGS[heading], 'phase': phase, 'alpha': alpha})
    output = HERE / layer / Path(native_path).name
    return {'nativePath': native_path, 'sourceSha256': walk['sourceSha256'],
            **IO['write'](output, native, check), 'ownedStandingDimg': item['file'], 'frames': stats}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--check', action='store_true')
    cli.add_argument('--verify-source', action='store_true')
    args = cli.parse_args()
    if not args.check or args.verify_source:
        source = capture()
        IO['json_write'](REGISTRATION, source, args.check)
    else:
        source = IO['read'](REGISTRATION)
    owned = IO['read'](HELD)
    if owned['roleId'] != BODY['ROLE']:
        raise ValueError('Owned standing bank is not Role15')
    items = []
    for layer in LAYERS:
        item, = [entry for entry in owned['items'] if entry['nativePath'] == path_for(layer, 'stand')]
        items.append(build_layer(layer, source, item, args.check))
    IO['json_write'](HERE / 'manifest.json', {
        'schemaVersion': 1, 'roleId': BODY['ROLE'], 'sourceGeometry': IO['record'](REGISTRATION),
        'standingManifest': IO['record'](HELD), 'headingOrder': FACINGS,
        'phaseDisplacement': {'headFactor': HEAD_FACTOR, 'sway': BODY['BODY_SWAY'], 'lift': BODY['BODY_LIFT']},
        'items': items, 'nativeRuntimeVerified': False, 'userVisualAccepted': False,
    }, args.check)
    print('Verified 24 face and 24 mouth DIMG frames. All six rear mouth rasters are transparent.')


if __name__ == '__main__':
    main()
