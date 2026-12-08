"""Add the registered secondary stand and walk layers for Dew Jade Slime."""

from argparse import ArgumentParser
from configparser import ConfigParser
from pathlib import Path
import runpy
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = HERE.parent / 'spring-native-dew-jade-slime-role33-v1'
DEW = runpy.run_path(str(BASE / 'prepare.py'))
AUDIT, IO, CODEC = DEW['AUDIT'], DEW['IO'], DEW['NATIVE']
require = DEW['require']
LAYER_ORDER = 'object/player/player_z.ini'
ROUTES = {action: f'object/cladorn/cladorn13301_{action}.img' for action in ('stand', 'walk')}


def registration():
    _, route = DEW['routes'](None)
    with ZipFile(AUDIT['ARCHIVE']) as archive:
        prefix = AUDIT['PREFIX']
        protected = {path: archive.read(prefix + path)
                     for path in (DEW['ROLE_PATH'], DEW['MAP_PATH'], LAYER_ORDER)}
        index = archive.read(prefix + 'data/object.idx')
        package_size = archive.getinfo(prefix + 'data/object.pkg').file_size
        packed = {entry['path'].replace('\\', '/').casefold()
                  for entry in DEW['READER'].parse_index(index, package_size)['entries']}
        loose = {name.removeprefix(prefix).casefold() for name in archive.namelist() if name.startswith(prefix)}
        require(not set(ROUTES.values()) & (packed | loose), 'A fixed secondary bank now exists')
    config = ConfigParser(interpolation=None)
    config.read_string(protected[DEW['ROLE_PATH']].decode('gbk'))
    require([name for name in config.sections() if config.has_option(name, 'cladorn')] == ['walk', 'stand'],
            'Role33 secondary registration changed')
    ordering = ConfigParser(interpolation=None)
    ordering.read_string(protected[LAYER_ORDER].decode('gbk'))
    layers = {}
    for action in ROUTES:
        require(config.get(action, 'cladorn') == '13301' and config.get(action, 'cloth') == '13301',
                f'Role33 no longer registers this secondary {action} layer')
        layers[action] = {}
        for direction in route['directionOrder']:
            cloth, cladorn = [ordering.getint(action, f'{part}_z_{direction}') for part in ('cloth', 'cladorn')]
            require(cladorn == cloth + 5, f'Unexpected mount order: {action}/{direction}')
            layers[action][direction] = {'cloth': cloth, 'cladorn': cladorn}
    return {'mapId': 1601, 'npcId': 30036, 'imageId': 33, 'fixedAbsences': list(ROUTES.values()),
            'directionOrder': route['directionOrder'], 'zOrder': layers,
            'fixedRouteSha256': {path: IO['digest'](data) for path, data in protected.items()}}, protected


def accessory(body, direction, phase):
    """Draw new jewelry-scale reflections in the projected wooden bucket window."""
    width, height = body.size
    rear = direction == 1
    columns = range(round(width * .67), width) if rear else range(round(width * .36))
    rim = []
    for y in range(round(height * .65), round(height * .98)):
        for x in columns:
            red, green, blue, alpha = body.getpixel((x, y))
            if alpha >= 128 and red > 84 and red - green > 16 and green - blue > 15:
                rim.append((x, y))
    require(len(rim) > 90, 'The cedar bucket cannot be located in the approved primary frame')
    center = sum(x for x, _ in rim) / len(rim)
    near = [(x, y) for x, y in rim if abs(x - center) <= 3]
    lip = min(y for _, y in near)
    bevel = [(x, y) for x, y in near if lip <= y <= lip + 2]
    bevel.sort(key=lambda point: (point[1], abs(point[0] - center)))

    picture = Image.new('RGBA', body.size)
    draw = ImageDraw.Draw(picture)
    for x, y in bevel[:7]:
        draw.point((x, y), fill=(255, 228, 163, (62, 82, 102, 82, 62, 50)[phase]))
    # A tiny celadon dew bead follows the bucket lip while each stride lifts and settles.
    x = max(2, min(width - 3, round(center) + (2 if rear else -2)))
    y = lip - (3, 4, 6, 4, 3, 2)[phase]
    draw.polygon(((x, y - 2), (x + 2, y + 1), (x + 1, y + 2),
                  (x - 1, y + 2), (x - 2, y + 1)), fill=(107, 202, 174, 115))
    draw.point((x - 1, y + 1), fill=(212, 248, 222, 183))
    draw.point((x + 1, y + 1), fill=(61, 146, 128, 145))
    require(picture.getchannel('A').getbbox()[1] >= round(height * .49), 'The secondary art reaches the face window')
    return picture


def preview(sequence):
    board = Image.new('RGB', (648, 886), '#24433e')
    labels = ImageDraw.Draw(board)
    for action, index, offset, body, accent in sequence:
        direction, phase = (index, 0) if action == 'stand' else divmod(index, 6)
        x = (direction if action == 'stand' else phase) * 108 + 4
        y = (8 if action == 'stand' else 346 + direction * 134) + 18
        labels.text((x, y - 15), f'{action} {index:02}', fill='#d4e6d3')
        tile = Image.new('RGBA', (100, 100))
        tile.alpha_composite(body, offset)
        tile.alpha_composite(accent, offset)
        board.paste(tile, (x, y), tile.getchannel('A'))
        if action == 'stand':
            labels.text((x, y + 119), 'layer only', fill='#93c9b2')
            tile = Image.new('RGBA', (100, 100))
            tile.alpha_composite(accent, offset)
            board.paste(tile, (x, y + 126), tile.getchannel('A'))
    return board


def fixture(payloads, protected, manifest, check):
    common = ROOT / 'assets/native-client-effects/spring-native-fog-stone-ground-mist-v1/prepare.py'
    update = runpy.run_path(str(common))['update_target']
    with TemporaryDirectory(prefix='linghu-dew-layer-') as folder:
        client = Path(folder)
        for name, raw in protected.items():
            target = client / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(raw)
        for name, raw in payloads.items():
            target = client / name
            target.parent.mkdir(parents=True, exist_ok=True)
            outcomes = [update(target, raw, operation) for operation in ('apply', 'apply', 'restore', 'restore')]
            require(outcomes == [True, False, True, False] and not target.exists(), f'Fixture lifecycle differs: {name}')
            target.write_bytes(b'Unrelated fixture bank')
            for operation in ('apply', 'restore'):
                try:
                    update(target, raw, operation)
                except ValueError:
                    require(target.read_bytes() == b'Unrelated fixture bank', f'Foreign fixture bank changed: {name}')
                else:
                    raise ValueError(f'Foreign fixture bank accepted: {name}')
        require(all((client / name).read_bytes() == raw for name, raw in protected.items()),
                'Protected fixture dependencies changed')
    IO['json_write'](HERE / 'fixture-receipt.json', {
        'schemaVersion': 1, 'manifest': IO['record'](manifest),
        'installedSha256ByPath': {name: IO['digest'](raw) for name, raw in payloads.items()},
        'applyRepeatAndRestoreVerified': True, 'foreignFilesRetained': True,
        'nativeRuntimeVerified': False}, check)


def build(check, test_fixture):
    route, protected = registration()
    primary_manifest = BASE / 'manifest.json'
    primary = {item['nativePath']: item for item in IO['read'](primary_manifest)['items']}
    rendered, items, payloads = [], [], {}
    for action, native in ROUTES.items():
        dependency = primary[DEW['PATHS'][action]]
        original = (ROOT / dependency['file']).read_bytes()
        require(IO['digest'](original) == dependency['sha256'], 'The approved primary native bank changed')
        meta, _ = CODEC['inspect_native'](original, metadata_only=True)
        require((meta['version'], meta['directions'], meta['declaredCanvas'], meta['frameCount']) ==
                (65536, 4, [100, 100], 4 if action == 'stand' else 24), 'The primary frame geometry changed')
        frames = meta['frames']
        bases = [CODEC['decode_native_frame'](original, frame) for frame in frames]
        accents = {}
        for i, body in enumerate(bases):
            direction, phase = (i, 0) if action == 'stand' else divmod(i, 6)
            accents[i] = accessory(body, direction, phase)
        raw, actual, decoded = CODEC['replace_frames'](original, accents)
        framing = IO['framing']
        require(framing(raw, actual['frames']) == framing(original, frames), 'Native frame envelopes changed')
        pictures = []
        for frame, accent in decoded:
            index = frame['index']
            require(0 < sum(accent.getchannel('A').histogram()[32:]) <= 31,
                    f'The detail layer is empty or too large: {action}/{index}')
            rendered.append((action, index, tuple(frames[index]['frameOffset']), bases[index], accent))
            file = IO['png_write'](HERE / 'frames' / action / f'frame-{index:02}.png', accent, check)
            pictures.append({'index': index, **file, 'nativeOffset': frames[index]['frameOffset']})
        file = IO['write'](HERE / 'native' / Path(native).name, raw, check)
        items.append({'nativePath': native, **file, 'sourceAbsent': True, 'sourceSha256': None,
                      'sourcePacked': False, 'sourceLoose': False, 'frames': pictures,
                      'primaryNativePath': dependency['nativePath'], 'primarySha256': dependency['sha256']})
        payloads[native] = raw

    route_ref = IO['json_write'](HERE / 'source-registration.json', route, check)
    preview_ref = IO['png_write'](HERE / 'native-contact.png', preview(rendered), check)
    manifest = HERE / 'manifest.json'
    IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': __doc__, 'artSource': 'Original native-size painted details',
                     'sourceRegistration': route_ref, 'primaryManifest': IO['record'](primary_manifest),
                     'compositePreview': preview_ref, 'items': items, 'nativeRuntimeVerified': False}, check)
    if test_fixture:
        fixture(payloads, protected, manifest, check)


if __name__ == '__main__':
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('--check', action='store_true')
    cli.add_argument('--fixture', action='store_true')
    args = cli.parse_args()
    build(args.check, args.fixture)
    print('Validated 2 registered Role33 secondary banks and 28 native frames')
