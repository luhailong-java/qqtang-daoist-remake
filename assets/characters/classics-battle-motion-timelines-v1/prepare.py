"""Assemble, check or replay the authored Spring battle motion timelines."""

import argparse
from functools import cache
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path

from PIL import Image


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CHARACTERS = 'assets/characters'
HEROES = ('guan-yu', 'lin-chong', 'sun-wukong', 'zhao-yun')
DIRECTIONS = 'enws'
SIZE = (256, 256)
GROUND = [128, 224]
UNITY_PIVOT = [0.5, 0.125]


def require(condition, message):
    if not condition:
        raise ValueError(message)


@cache
def read_file(relative):
    return (ROOT / relative).read_bytes()


def file_record(relative, expected=None):
    actual = sha256(read_file(relative)).hexdigest()
    require(expected is None or actual == expected, f'Hash mismatch: {relative}')
    return {'file': relative, 'sha256': actual}


@cache
def source_manifest(folder):
    path = f'{CHARACTERS}/{folder}/manifest.json'
    return path, json.loads(read_file(path))


@cache
def static_frame(relative):
    with Image.open(BytesIO(read_file(relative))) as source:
        require(source.mode == 'RGBA' and source.size == SIZE and source.n_frames == 1,
                f'Expected a standalone 256x256 RGBA frame: {relative}')
        alpha = source.getchannel('A')
        require(alpha.getextrema() == (0, 255), f'Expected visible art and real transparency: {relative}')
        left, top, right, bottom = alpha.point(lambda value: 255 if value >= 16 else 0).getbbox()
        require(left > 0 and top > 0 and right < SIZE[0] and bottom < SIZE[1],
                f'Frame touches a canvas edge: {relative}')
        return source.copy()


def opaque_over_black(image):
    background = Image.new('RGBA', image.size, (0, 0, 0, 255))
    background.alpha_composite(image)
    return background.convert('RGB').tobytes()


def verify_preview(path, frames, durations):
    with Image.open(BytesIO(read_file(path))) as preview:
        require(preview.n_frames == len(frames), f'Wrong preview frame count: {path}')
        loops = preview.info.get('loop')
        exact = preview.format == 'PNG' and preview.size == SIZE
        for index, (frame, duration) in enumerate(zip(frames, durations, strict=True)):
            preview.seek(index)
            require(preview.info.get('duration') == duration, f'Wrong preview duration: {path}#{index}')
            if exact:
                actual = preview.convert('RGBA')
                require(actual.getchannel('A').tobytes() == frame.getchannel('A').tobytes()
                        and opaque_over_black(actual) == opaque_over_black(frame),
                        f'Preview pixels disagree with the bound frame: {path}#{index}')
        return loops, exact


def make_clip(identity, action, direction, folder, names, phases, preview, durations, seam_inputs,
              declared_order=None, *, replay=None):
    manifest_path, source = source_manifest(folder)
    siblings = f'{CHARACTERS}/{folder}'
    if 'characters' in source:
        [sprite_source] = [item for item in source['characters'] if item['identity'] == identity]
    else:
        sprite_source = source
    require(sprite_source['identity'] == identity, f'Wrong source identity: {manifest_path}')
    anchor = source.get('groundAnchorTopLeftPx', source.get('anchorTopLeftPx'))
    normalized_ground = source.get('anchorBottomLeftNormalized', source.get('groundAnchorBottomLeftNormalized'))
    pivot = source.get('pivotBottomLeftNormalized', normalized_ground)
    require(anchor == GROUND and pivot == UNITY_PIVOT, f'Wrong sprite anchor: {manifest_path}')
    index = {item['file']: item['sha256'] for item in [*sprite_source['frames'], *seam_inputs]}
    if declared_order is not None:
        order = [item if isinstance(item, str) else item['file'] for item in declared_order]
        order = [item if '/' in item else f'{siblings}/{item}' for item in order]
        require(order == names, f'Source frame order disagreement: {preview["file"]}')
    frames = [static_frame(name) for name in names]
    loops, exact = verify_preview(preview['file'], frames, durations)
    if replay is not None:
        require(loops == {'loop': 0, 'once': 1}[replay], f'Wrong preview playback: {preview["file"]}')
    clock = 0
    rows = []
    for filename, duration, phase in zip(names, durations, phases, strict=True):
        rows.append({'phase': phase, **file_record(filename, index[filename]),
                     'startMs': clock, 'durationMs': duration})
        clock += duration
    return {
        'id': f'{identity}-{action}-{direction}', 'identity': identity, 'action': action,
        'direction': direction.upper(), 'replay': replay or ('loop' if action == 'run' else 'once'),
        'durationMs': clock, 'frames': rows,
        'source': {'manifest': file_record(manifest_path),
                   'preview': file_record(preview['file'], preview['sha256']),
                   'previewLoopField': loops, 'checkedPreviewPixels': exact},
    }


def by_direction(items, direction):
    [item] = [item for item in items if item['direction'].lower() == direction]
    return item


def standing(hero, direction):
    return f'{CHARACTERS}/classics-independent-battle-v1/{hero}/{direction}.png'


def run_clip(hero, direction):
    phases = ['land-a', 'air-a', 'land-b', 'air-b']
    if hero in HEROES:
        axes = 'e-w' if direction in 'ew' else 's-n'
        folder = f'classics-{hero}-{axes}-air-phases-v1'
        _, source = source_manifest(folder)
        preview = next(item for item in source['preview']['loops']
                       if item['file'].endswith(f'/{direction}-loop.gif'))
        timing = preview['previewDurationMs']
        declared = preview['order']
        land_a, land_b = (f'{CHARACTERS}/classics-independent-run-v{n}/{hero}/{direction}.png'
                          for n in (1, 2))
    else:
        folder = f'classics-{hero}-run-air-{direction}-v1'
        _, source = source_manifest(folder)
        authored = source['preview']
        preview = authored['animation']
        timing_key = {'e': 'durationsMs', 'n': 'frameDurationMs', 'w': 'frameTimesMs', 's': 'frameTimesMs'}
        timing = (preview if direction == 'e' else authored)[timing_key[direction]]
        order_key = {'e': None, 'n': 'orderedFrames', 'w': 'order', 's': 'sequence'}
        declared = authored.get(order_key[direction])
        if direction == 'e':
            require(preview['phaseOrder'] == ['land-01', 'air-a', 'land-02', 'air-b'],
                    'Unexpected phase order in the east-facing Zhuge Liang run preview')
        land_a, land_b = (f'{CHARACTERS}/classics-{hero}-run-v1/run-{direction}-{n:02}.png'
                          for n in (1, 2))
    air_a, air_b = (f'{CHARACTERS}/{folder}/{direction}-air-{step}.png' for step in 'ab')
    return make_clip(hero, 'run', direction, folder, [land_a, air_a, land_b, air_b], phases,
                     preview, timing, source['preview']['seamInputs'], declared)


def hurt_clip(hero, direction):
    folder = f'classics-{hero}-hurt-recovery-v1'
    _, source = source_manifest(folder)
    authored = source['preview']
    preview = by_direction(authored['animations'], direction)
    names = [f'{CHARACTERS}/classics-hurt-directions-v1/{hero}/hurt-{direction}.png',
             f'{CHARACTERS}/{folder}/recover-{direction}.png', standing(hero, direction)]
    return make_clip(hero, 'hurt-recovery', direction, folder, names, ['hurt', 'recovery', 'standing'],
                     preview, preview['previewDurationMs'], authored['seamInputs'])


def zhuge_hurt_clip(direction):
    hero = 'zhuge-liang'
    folder = f'classics-{hero}-hurt-motion-v1'
    _, source = source_manifest(folder)
    preview = by_direction(source['offlineReplays'], direction)
    standing_frame = f'{CHARACTERS}/classics-{hero}-stand-directions-v1/{direction}.png'
    names = [standing_frame, f'{CHARACTERS}/{folder}/hurt-{direction}.png',
             f'{CHARACTERS}/{folder}/recover-{direction}.png', standing_frame]
    return make_clip(hero, 'hurt-recovery', direction, folder, names,
                     ['standing', 'hurt', 'recovery', 'standing'], preview,
                     preview['frameTimesMs'], source['standingFrames'], replay='once')


def eliminate_clip(hero, direction):
    folder = f'classics-{hero}-elimination-motion-v1'
    _, source = source_manifest(folder)
    authored = source['preview']
    if hero == 'guan-yu':
        preview = by_direction(authored['animations'], direction)
        timing = preview['previewDurationMs']
    elif hero == 'lin-chong':
        preview, timing = authored['apng'], authored['frameMs']
    else:
        preview = by_direction(authored['clips'], direction)
        timing = authored['frameTimesMs' if hero == 'sun-wukong' else 'durationPerFrameMs']
    middle = by_direction(source['frames'], direction)['file']
    names = [standing(hero, direction), middle,
             f'{CHARACTERS}/classics-{hero}-eliminated-v1/eliminated-{direction}.png']
    return make_clip(hero, 'elimination', direction, folder, names,
                     ['standing', 'transition', 'eliminated'], preview, timing,
                     authored['seamInputs'], preview.get('orderedFrames'))


def bubble_clip(hero, direction):
    if hero in HEROES:
        folder = 'classics-bubble-place-v1'
        _, source = source_manifest(folder)
        [character] = [item for item in source['characters'] if item['identity'] == hero]
        preview = by_direction(character['frames'], direction)['preview']
        neutral = standing(hero, direction)
        timing = source['previewFrameTimesMs']
    else:
        folder = 'classics-zhuge-liang-bubble-place-v1'
        _, source = source_manifest(folder)
        authored = source['preview']
        preview = next(item for item in authored['clips'] if item['file'].endswith(f'/{direction}-place-preview.apng'))
        neutral = f'{CHARACTERS}/classics-zhuge-liang-stand-directions-v1/{direction}.png'
        timing = authored['frameTimesMs']
    prefix = f'{hero}/' if hero in HEROES else ''
    names = [neutral, f'{CHARACTERS}/{folder}/{prefix}place-{direction}.png', neutral]
    return make_clip(hero, 'bubble-place', direction, folder, names, ['standing', 'place', 'standing'],
                     preview, timing, [preview['order'][0]], preview['order'])


def zhuge_front_motion_clips(family, phases_by_action):
    hero = 'zhuge-liang'
    folder = f'classics-{hero}-{family}-motion-v1'
    _, source = source_manifest(folder)
    authored = source['preview']
    frames_by_phase = {frame['phase']: frame['file'] for frame in source['frames']}
    frames_by_phase['standing'] = f'{CHARACTERS}/classics-{hero}-stand-directions-v1/s.png'
    require([clip['action'] for clip in authored['clips']] == list(phases_by_action),
            f'Unexpected action list or order: {folder}')
    clips = []
    for preview in authored['clips']:
        action, direction = preview['action'], preview['direction'].lower()
        replay, phases = phases_by_action[action]
        require(direction == 's' and preview['replay'] == replay and preview['phases'] == phases,
                f'Wrong direction, phases or playback: {preview["file"]}')
        names = [frames_by_phase[phase] for phase in phases]
        clips.append(make_clip(hero, action, direction, folder, names, phases, preview,
                               preview['frameTimesMs'], authored['seamInputs'], preview['order'], replay=replay))
    return clips


def assemble():
    clips = [run_clip(hero, direction) for hero in (*HEROES, 'zhuge-liang') for direction in DIRECTIONS]
    clips.extend(hurt_clip(hero, direction) for hero in HEROES for direction in DIRECTIONS)
    clips.extend(zhuge_hurt_clip(direction) for direction in DIRECTIONS)
    clips.extend(eliminate_clip(hero, direction) for hero in HEROES for direction in DIRECTIONS)
    clips.extend(bubble_clip(hero, direction) for hero in (*HEROES, 'zhuge-liang') for direction in DIRECTIONS)
    clips.extend(zhuge_front_motion_clips('bubble', {
        'bubble-capture': ('once', ['standing', 'enclose', 'sealed']),
        'bubble-hold': ('loop', ['sealed', 'lean-left', 'sealed', 'lean-right']),
        'bubble-escape': ('once', ['sealed', 'crack', 'open', 'land', 'recovery', 'standing']),
    }))
    clips.extend(zhuge_front_motion_clips('result', {
        'result-victory': ('once', ['victory-gather', 'victory-salute', 'victory-settle']),
        'result-defeat': ('once', ['defeat-lower', 'defeat-bow', 'defeat-settle']),
    }))
    return {'schemaVersion': 1, 'timingBasis': 'authored-offline-preview', 'approvedRuntimeTiming': None,
            'userVisualAccepted': False, 'canvasWH': list(SIZE), 'groundAnchorTopLeftPx': GROUND,
            'unityPivotBottomLeftNormalized': UNITY_PIVOT, 'equipmentAnchors': None, 'clips': clips}


def replay_clip(clip, target):
    frames = [static_frame(frame['file']) for frame in clip['frames']]
    durations = [frame['durationMs'] for frame in clip['frames']]
    with target.open('xb') as output:
        frames[0].save(output, 'PNG', save_all=True, append_images=frames[1:], duration=durations,
                       loop=0 if clip['replay'] == 'loop' else 1, disposal=0, blend=0)
    print(f'Replayed {clip["id"]}: {target}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--write-manifest', action='store_true')
    mode.add_argument('--check', action='store_true')
    mode.add_argument('--replay', nargs=2, metavar=('CLIP_ID', 'NEW_APNG'))
    args = parser.parse_args()
    manifest = assemble()
    encoded = (json.dumps(manifest, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
    dest = HERE / 'manifest.json'
    if args.write_manifest:
        dest.write_bytes(encoded)
    else:
        require(dest.read_bytes() == encoded, 'The saved timeline manifest differs from its source evidence')
    if args.replay:
        clip_id, target = args.replay
        clip = next((item for item in manifest['clips'] if item['id'] == clip_id), None)
        if clip is None:
            parser.error(f'Unknown clip ID: {clip_id}')
        replay_clip(clip, Path(target))
    else:
        clips = manifest['clips']
        frame_count = sum(len(clip['frames']) for clip in clips)
        print(f'{len(clips)} clips, {frame_count} frame positions, matching source previews and asset hashes')


if __name__ == '__main__':
    main()
