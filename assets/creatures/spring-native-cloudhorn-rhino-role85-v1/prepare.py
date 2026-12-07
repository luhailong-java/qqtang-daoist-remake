"""Register the original cloudhorn rhino in the proven stock Role85 cloth windows."""

import argparse
import configparser
from hashlib import file_digest
from pathlib import Path
import re
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
IO = runpy.run_path(str(ROOT / 'assets/maps/spring-native-tutorial-bun-completion-v1/standing/native_frame_codec.py'))
NATIVE = IO['NATIVE']
ARCHIVE = ROOT / '.artifacts/reference-inputs/QQTang-Local-v1.3.4.zip'
ARCHIVE_HASH = 'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7'
PREFIX = 'QQTang-Local/runtime/client-patched/'
ROLE = 'object/player/player85.ini'
ROLE_SHA = '86157136b4f9fef284598f7da6920dd48817422db746c5f5f2541f5846b9464d'
SOURCE = HERE / 'source-registration.json'
BINDING = HERE / 'imageid-evidence.json'
ACTIONS = ('stand', 'walk', 'die')
PATHS = {action: f'object/cloth/cloth18501_{action}.img' for action in ACTIONS}
DIRECTIONS = ('right-profile', 'rear-three-quarter', 'left-profile', 'front-three-quarter')
SOURCE_GROUND = (192, 361)
FRONT = DIRECTIONS[-1]
EXPECTED = {'stand': (1, 6, 4), 'walk': (4, 24, 16), 'die': (1, 6, 6)}
SOURCE_MANIFESTS = (
    HERE.parent / 'spring-cloudhorn-rhino-states-v1/manifest.json',
    HERE.parent / 'spring-exploration-monster-rear-states-v1/manifest.json',
    HERE.parent / 'spring-exploration-monster-profile-states-v1/manifest.json',
)
PNG = Image.Resampling.LANCZOS


def registered_file(entry):
    path = ROOT / entry['file']
    if IO['record'](path)['sha256'] != entry['sha256']:
        raise ValueError(f'Owned artwork changed: {path}')
    return path


def capture():
    geometry = IO['capture'](PATHS.values())
    with ARCHIVE.open('rb') as source:
        if file_digest(source, 'sha256').hexdigest() != ARCHIVE_HASH:
            raise ValueError('Unexpected QQTang-Local v1.3.4 release archive')
    with ZipFile(ARCHIVE) as archive:
        idx = archive.read(PREFIX + 'data/object.idx')
        package = archive.read(PREFIX + 'data/object.pkg')
        if (IO['digest'](idx) != geometry['sourceIndexSha256']
                or IO['digest'](package) != geometry['sourcePackageSha256']):
            raise ValueError('Extracted object package differs from the pinned archive')
        stock_entries = NATIVE['reader'].parse_index(idx, len(package))['entries']
        packed = {item['path'].replace('\\', '/').casefold(): item for item in stock_entries}
        loose = {name[len(PREFIX):].casefold(): name for name in archive.namelist() if name.startswith(PREFIX)}
        role = archive.read(loose[ROLE])
        cfg = ROLE.removesuffix('.ini') + '.cfg'
        if IO['digest'](role) != ROLE_SHA or ROLE in packed or cfg in (packed.keys() | loose.keys()):
            raise ValueError('Unexpected Role85 binding or package shadow')
        refs = {}
        for path in sorted(packed.keys() | loose.keys()):
            if not re.fullmatch(r'object/player/player\d+\.(ini|cfg)', path):
                continue
            raw = (archive.read(loose[path]) if path in loose else
                   NATIVE['reader'].unpack_resource(package, packed[path])[0])
            if path.endswith('.ini'):
                settings = configparser.ConfigParser(interpolation=None)
                settings.read_string(raw.decode('gb18030'))
                refs[path] = [section for section in settings.sections()
                              if settings.get(section, 'cloth', fallback='0') == '18501']
            else:
                refs[path] = [index for index in range(0, len(raw) - 3, 4)
                              if int.from_bytes(raw[index:index + 4], 'little') == 18501]
        active = {path: sections for path, sections in refs.items() if sections}
        if active != {ROLE: ['walk', 'stand', 'trigger', 'die', 'win', 'cry', 'lose', 'wait']}:
            raise ValueError('Stock Role85 cloth bindings or consumers changed')
        files = sorted(path for path in (packed.keys() | loose.keys())
                       if path.startswith('object/cloth/cloth18501_') and path.endswith('.img'))
        if files != sorted(PATHS.values()) or any(path in loose for path in files):
            raise ValueError('Stock cloth18501 action files or lookup precedence changed')
    for action, path in PATHS.items():
        source = geometry['resources'][path]
        meta = source['directionCount'], source['frameCount'], len(set(alias_groups(source['frames'])))
        if meta != EXPECTED[action] or any(frame['pixelMode'] != 3 for frame in source['frames']):
            raise ValueError(f'{path} has unexpected native frame layout')
    return {**geometry, 'sourceArchiveSha256': ARCHIVE_HASH, 'stockRoleIniSha256': ROLE_SHA,
            'inspectedPlayerConfigs': len(refs), 'cloth18501Consumers': active}


def alias_groups(frames):
    by_payload = {}
    return [by_payload.setdefault((frame['payloadSha256'], tuple(frame['size']), tuple(frame['offset'])), frame['index'])
            for frame in frames]


def read_inputs():
    front, rear, profiles = (IO['read'](path) for path in SOURCE_MANIFESTS)
    names = {'stand': 'stand', 'walk-a': 'walk-a', 'walk-b': 'walk-b', 'hit': 'hit', 'defeated': 'defeated'}
    art = {FRONT: {state: IO['load_image'](registered_file(frame)) for frame in front['frames']
                   if (state := names.get(frame['state'])) is not None}}
    original_rear, = (creature for creature in rear['creatures'] if creature['projectArtworkId'] == 30014)
    original_profiles, = (creature for creature in profiles['creatures'] if creature['projectArtworkId'] == 30014)
    for view, entry in [('rear-three-quarter', original_rear),
                        *((view['view'], view) for view in original_profiles['views'])]:
        atlas = IO['load_image'](registered_file(entry['atlas']))
        frames = {}
        for frame in entry['frames']:
            state = names.get(frame['state'])
            if state is not None:
                x, y, width, height = frame['atlasRectXYWH']
                frames[state] = atlas.crop((x, y, x + width, y + height))
        art[view] = frames
    if set(art) != set(DIRECTIONS) or any(set(v) != set(names) for v in art.values()):
        raise ValueError('Missing an original cloudhorn rhino view or pose')
    return art


def clear_noise(art):
    bounds = art.getchannel('A').point(lambda value: 255 if value >= 8 else 0).getbbox()
    return art.crop(bounds).convert('RGBa'), bounds


def fit(art, spec, center, scale, opacity):
    image, bounds = clear_noise(art)
    left, top, right, bottom = bounds
    ox, oy = spec['offset']
    width, height = spec['size']
    base_x = center - ox
    base_y = height - 2
    scale = min(scale, (base_x - 1) / (SOURCE_GROUND[0] - left),
                (width - base_x - 1) / (right - SOURCE_GROUND[0]),
                (base_y - 1) / (SOURCE_GROUND[1] - top))
    destination = int(base_x + (left - SOURCE_GROUND[0]) * scale), round(base_y - image.height * scale)
    size = max(1, round(image.width * scale)), max(1, round(image.height * scale))
    resized = image.resize(size, PNG).convert('RGBA')
    if opacity != 1:
        resized.putalpha(resized.getchannel('A').point(lambda a: round(a * opacity)))
    fitted = Image.new('RGBA', (width, height))
    fitted.paste(resized, destination)
    return fitted, [center, oy + base_y]


def phase_spec(action, index, frames):
    spec = frames[index]
    if action == 'die':
        states = ('stand', 'hit', 'defeated', 'defeated', 'defeated', 'defeated')
        views = (FRONT, FRONT, FRONT, 'right-profile', 'right-profile', 'right-profile')
        scale = (.25, .248, .238, .22, .16, .105)
        opacity = (1, 1, 1, .94, .72, .40)
        center = 50 if index == 0 else spec['offset'][0] + spec['size'][0] // 2
        return views[index], states[index], center, scale[index], opacity[index]
    if action == 'stand':
        scale = (.25, .242, .235, .242, .25, .255)
        return FRONT, 'stand', 50, scale[index], 1
    direction, phase = divmod(index, 6)
    walk_states = ('walk-a', 'stand', 'walk-b', 'stand', 'walk-b', 'stand')
    scale = (.25, .245, .245, .253, .25, .26)
    return DIRECTIONS[direction], walk_states[phase], 50, scale[phase], 1


def build_action(action, resource, art, check):
    slots = resource['frames']
    aliases = alias_groups(slots)
    paints, marks, images = {}, {}, {}
    for frame, alias in zip(slots, aliases, strict=True):
        if alias not in paints:
            view, pose, center, scale, opacity = phase_spec(action, alias, slots)
            paints[alias], contact = fit(art[view][pose], frame, center, scale, opacity)
            marks[alias] = {'sourceView': view, 'sourcePose': pose, 'contactXY': contact}
        images[frame['index']] = paints[alias]
    native, decoded = IO['encode'](resource, images)
    metadata, _ = NATIVE['inspect_native'](native, metadata_only=True)
    observed, evidence = {}, []
    for i, (art, template, frame, alias) in enumerate(zip(decoded, slots, metadata['frames'], aliases, strict=True)):
        restored = NATIVE['decode_native_frame'](native, frame)
        if restored.tobytes() != art.tobytes():
            raise ValueError(f'{action} decoded pixels differ in frame {i}')
        observed_alias = observed.setdefault((restored.tobytes(), tuple(template['size']), tuple(template['offset'])), i)
        if observed_alias != alias:
            raise ValueError(f'{action} source repeat pattern differs in frame {i}')
        measure = IO['measure'](restored)
        ink = measure['32']['bounds']
        if ink is None or template['offset'][1] + ink[3] not in range(marks[alias]['contactXY'][1] - 2,
                                                                        marks[alias]['contactXY'][1] + 2):
            raise ValueError(f'{action} loses ground registration in frame {i}')
        preview = IO['png_write'](HERE / 'decoded' / action / f'native-{i:02}.png', restored, check)
        evidence.append({'index': i, **preview, 'aliasOf': alias, **marks[alias], 'artAlpha': measure})
    path = PATHS[action]
    item = IO['write'](HERE / 'candidate' / path, native, check)
    return {**item, 'nativePath': path, 'sourceSha256': resource['sourceSha256'], 'frames': evidence}, decoded


def draw_review(positions, rendered):
    board = Image.new('RGBA', (600, 660), '#243831')
    labels = ImageDraw.Draw(board)
    rows = [('stand', 0), *(('walk', index) for index in range(4)), ('die', 0)]
    for row, (action, direction) in enumerate(rows):
        for phase in range(6):
            index = direction * 6 + phase
            x, y = positions[action][index]['offset']
            board.alpha_composite(rendered[action][index], (phase * 100 + x, row * 110 + y))
            label = DIRECTIONS[direction].split('-')[0] if action == 'walk' else action
            labels.text((phase * 100 + 4, row * 110 + 94), f'{label} {phase + 1}', fill='#ebdec5')
    return board.convert('RGB')


def build(source, check):
    art = read_inputs()
    items, rendered, positions = [], {}, {}
    for action, path in PATHS.items():
        resource = source['resources'][path]
        item, rendered[action] = build_action(action, resource, art, check)
        items.append(item)
        positions[action] = resource['frames']
    preview = IO['png_write'](HERE / 'native-motion-review.png', draw_review(positions, rendered), check)
    IO['json_write'](HERE / 'manifest.json', {
        'schemaVersion': 1, 'mapId': 1606, 'npcId': 30014, 'imageId': 85, 'clothId': 18501,
        'imageIdEvidence': IO['record'](BINDING), 'sourceGeometry': IO['record'](SOURCE),
        'originalArtManifests': [IO['record'](path) for path in SOURCE_MANIFESTS],
        'nativeWalkDirectionOrder': DIRECTIONS, 'preview': preview, 'items': items,
        'runtimeVerified': False,
    }, check)
    print('Verified Role85 source windows: 6 standing, 24 walking, and 6 defeated frames.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--verify-source', action='store_true')
    args = parser.parse_args()
    if args.verify_source or not args.check:
        registration = capture()
        IO['json_write'](SOURCE, registration, args.check)
    else:
        registration = IO['read'](SOURCE)
    build(registration, args.check)
