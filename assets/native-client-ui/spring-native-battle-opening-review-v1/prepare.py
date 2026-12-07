"""Replay the original ready.eff timing with decoded project art for offline review."""

import argparse
from ast import literal_eval
from hashlib import file_digest, sha256
import json
from mmap import ACCESS_READ, mmap
from pathlib import Path
import re
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
NATIVE = ROOT / 'assets/native-client-effects/spring-native-battle-countdown-v1'
BACKGROUND = ROOT / 'assets/ui/spring-festival-v1/arena/master-v1.png'
ARCHIVE = ROOT / '.artifacts/reference-inputs/QQTang-Local-v1.3.4.zip'
ARCHIVE_SHA = 'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7'
PREFIX = 'QQTang-Local/runtime/client-patched/'
EFFECT = 'effect/ready.eff'
REGISTRATION = b'effect\\ready.eff\x00'
CODEC = runpy.run_path(str(ROOT / 'scripts/native-ui-format.py'))
READER = CODEC['reader']
SOURCE = HERE / 'source-effect.json'
SIZE = 600, 220
PLAYBACK_SIZE = 300, 110
ORIGIN = 300, 109
STEP = 50
HOLD = 250
CONTACT_TIMES = 150, 300, 400, 800, 1050, 1250, 1300, 1400, 1700, 1800, 2100, 3000


def record(path):
    with path.open('rb') as stream:
        return {'file': path.relative_to(ROOT).as_posix(), 'sha256': file_digest(stream, 'sha256').hexdigest()}


def read(record):
    path = (ROOT / record['file']).resolve(strict=True)
    if not path.is_relative_to(ROOT):
        raise ValueError(f'Art evidence escapes the repository: {path}')
    data = path.read_bytes()
    if sha256(data).hexdigest() != record['sha256']:
        raise ValueError(f'Art evidence differs: {path}')
    return data


def json_bytes(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode('utf-8')


def read_json(path):
    return json.loads(path.read_bytes())


def save_json(path, value, check):
    raw = json_bytes(value)
    if check:
        if raw != path.read_bytes():
            raise ValueError(f'Rebuilt evidence differs: {path}')
    else:
        path.write_bytes(raw)


def describe_effect(raw, exe):
    version, native_tracks, tail = literal_eval(raw.decode('ascii'))
    if version != 9 or exe.count(REGISTRATION) != 1 or tail != [0, 0]:
        raise ValueError('The fixed ready.eff registration or configuration changed')
    tracks = []
    for descriptor, keys in native_tracks:
        resource, (name, *arguments), *track_flags = descriptor
        if name != f'magic{resource}' or any(row[1:4] != ((1, 1), 0, (255, 255, 255)) for _, row in keys):
            raise ValueError(f'Unsupported transform in native opening track: {resource}')
        flags = [list(flag) if isinstance(flag, tuple) else flag for flag in track_flags]
        tracks.append({'resourceId': resource, 'trackKey': name, 'resourceArguments': arguments,
                       'trackArguments': flags, 'keys': [{'milliseconds': t, 'translation': list(row[0]),
                                                          'opacity': row[4]} for t, row in keys]})
    if [row['resourceId'] for row in tracks] != [137, 135, 136, 137]:
        raise ValueError('The native opening track order changed')
    return {'version': version, 'nativePath': EFFECT, 'sha256': sha256(raw).hexdigest(),
            'clientExeSha256': sha256(exe).hexdigest(), 'clientRegistrationOffset': exe.index(REGISTRATION),
            'unitScaleWhiteTintAndZeroRotation': True, 'tracks': tracks, 'tailArguments': tail}


def capture():
    archive_record = record(ARCHIVE)
    if archive_record['sha256'] != ARCHIVE_SHA:
        raise ValueError('Fixed reference release hash changed')
    with ZipFile(ARCHIVE) as archive:
        raw = archive.read(PREFIX + EFFECT)
        exe = archive.read(PREFIX + 'Client.exe')
        literal = re.compile(rb"['\"]magic(?:135|136|137)['\"]")
        consumers = [name.removeprefix(PREFIX) for name in archive.namelist() if name.startswith(PREFIX)
                     and name.endswith('.eff') and literal.search(archive.read(name))]
    if consumers != [EFFECT]:
        raise ValueError('Opening image consumers changed in the fixed archive')
    # The executable contains the registered path, and the effect is read as data.
    return json.loads(json_bytes({'schemaVersion': 1, 'sourceArchive': archive_record,
                                  'effect': describe_effect(raw, exe), 'effectsNamingTheseTracks': consumers}))


def image_inputs(source, basis):
    geometry_path, art_path = NATIVE / 'source-geometry.json', NATIVE / 'manifest.json'
    geometry, artwork = read_json(geometry_path), read_json(art_path)
    effect = source['effect']
    keys = [{'resourceId': row['resourceId'], 'firstConfigTime': row['keys'][0]['milliseconds'],
             'lastConfigTime': row['keys'][-1]['milliseconds']} for row in effect['tracks']]
    if (geometry['effect'] != {'nativePath': effect['nativePath'], 'sha256': effect['sha256'], 'tracks': keys}
            or geometry['sourceClientExeSha256'] != effect['clientExeSha256']):
        raise ValueError('Timing contract differs from the installed batch geometry')
    shapes = {row['resourceId']: row for row in geometry['items']}
    images, resources = {}, []
    for row in artwork['items']:
        res = row['resourceId']
        raw = read(row)
        geom = shapes[res]
        meta, _ = CODEC['inspect_native'](raw, metadata_only=True)
        frame, = meta['frames']
        if (row['nativePath'] != geom['nativePath'] or row['sourceSha256'] != geom['sourceSha256']
                or raw[:frame['pixelDataOffset']].hex() != geom['headerHex']
                or [frame['width'], frame['height']] != geom['nativeSize'] or frame['frameOffset'] != geom['nativeOffset']
                or frame['pixelMode'] != 3 or frame['empty'] or meta['trailingByteLength']):
            raise ValueError(f'Decoded native opening geometry differs at {row["nativePath"]}')
        images[res] = (CODEC['decode_native_frame'](raw, frame), tuple(frame['frameOffset']))
        resources.append({k: row[k] for k in ('nativePath', 'resourceId', 'file', 'sha256', 'sourceSha256')})
    if set(images) != {135, 136, 137}:
        raise ValueError('Expected the three installed opening sprites')
    with Image.open(BACKGROUND) as picture:
        scene = ImageOps.fit(picture.convert('RGBA'), SIZE, method=Image.Resampling.LANCZOS)
    basis.update({'effectGeometry': record(geometry_path), 'effectArt': record(art_path),
                  'background': record(BACKGROUND), 'packedArt': resources})
    return images, scene


def at_time(track, t):
    keys = track['keys']
    if not keys[0]['milliseconds'] <= t <= keys[-1]['milliseconds']:
        return None
    for a, b in zip(keys, keys[1:]):
        start, end = a['milliseconds'], b['milliseconds']
        if start <= t <= end:
            fraction = (t - start) / (end - start)
            x, y, z = (round(x0 + (x1 - x0) * fraction, 6)
                       for x0, x1 in zip(a['translation'], b['translation'], strict=True))
            alpha = round(a['opacity'] + (b['opacity'] - a['opacity']) * fraction, 6)
            return (x, y, z), alpha
    raise ValueError(f'Timing key not covered at {t}')


def composite(scene, images, tracks, t, order):
    picture = scene.copy()
    visible = []
    for position in order:
        track = tracks[position]
        res = track['resourceId']
        sample = at_time(track, t)
        if sample is None or sample[1] == 0:
            continue
        (x, y, _), opacity = sample
        art, (ox, oy) = images[res]
        art = art.copy()
        art.putalpha(art.getchannel('A').point(lambda alpha: round(alpha * opacity)))
        sx, sy = round(ORIGIN[0] + x + ox), round(ORIGIN[1] + y + oy)
        picture.alpha_composite(art, (sx, sy))
        matte = Image.new('L', SIZE)
        matte.paste(art.getchannel('A'), (sx, sy))
        if box := matte.getbbox():
            visible.append({'track': position, 'resourceId': res, 'opacity': opacity,
                            'origin': [sx, sy], 'visibleBox': list(box)})
    return picture, visible


def contact_sheet(scene, images, tracks):
    sheet = Image.new('RGB', (948, 740), '#263732')
    text = ImageDraw.Draw(sheet)
    for i, time in enumerate(CONTACT_TIMES):
        x, y = 12 + (i % 3) * 312, 28 + (i // 3) * 141
        picture, _ = composite(scene, images, tracks, time, range(4))
        sheet.paste(picture.resize(PLAYBACK_SIZE, Image.Resampling.LANCZOS).convert('RGB'), (x, y))
        text.text((x, y - 15), f'{time:04} ms', fill='#f5e7c3')
    for i, time in enumerate((1250, 1300, 1400)):
        x, y = 12 + i * 312, 624
        picture, _ = composite(scene, images, tracks, time, (0, 3, 1, 2))
        sheet.paste(picture.resize(PLAYBACK_SIZE, Image.Resampling.LANCZOS).convert('RGB'), (x, y))
        text.text((x, y - 15), f'{time:04} ms  /  sweep behind titles', fill='#f5e7c3')
    return sheet


def deliver(source, check):
    basis = {'sourceEffect': record(SOURCE)}
    images, scene = image_inputs(source, basis)
    tracks = source['effect']['tracks']
    end = max(row['keys'][-1]['milliseconds'] for row in tracks)
    times = list(range(0, end + 1, STEP))
    timeline = [composite(scene, images, tracks, t, range(len(tracks))) for t in times]
    frames = [picture.resize(PLAYBACK_SIZE, Image.Resampling.LANCZOS) for picture, _ in timeline]
    for t, picture in zip(times, frames, strict=True):
        clock = ImageDraw.Draw(picture)
        clock.rectangle((6, 93, 65, 108), fill='#263732')
        clock.text((11, 94), f'{t:04} ms', fill='#f5e7c3')
    # Preview each relative offset and native alpha on a project-owned field swatch.
    # A second contact row changes only the layer order to expose uncertainty in blending.
    sheet = contact_sheet(scene, images, tracks)
    duration = [STEP] * (len(frames) - 1) + [HOLD]
    animation, contacts = HERE / 'preview.apng', HERE / 'contact.png'
    if not check:
        sheet.save(contacts, optimize=True)
        frames[0].save(animation, format='PNG', save_all=True, append_images=frames[1:], duration=duration,
                       disposal=0, blend=0, loop=1, optimize=True)
    with Image.open(contacts) as disk:
        if disk.convert('RGB').tobytes() != sheet.tobytes():
            raise ValueError('Contact image changed')
    with Image.open(animation) as disk:
        if disk.n_frames != len(frames) or disk.info.get('loop') != 1:
            raise ValueError('APNG end hold or frame count changed')
        for i, frame in enumerate(frames):
            disk.seek(i)
            if disk.info.get('duration') != duration[i] or disk.convert('RGBA').tobytes() != frame.tobytes():
                raise ValueError(f'APNG readback differs at {times[i]} ms')
    result = {'schemaVersion': 1, 'inputs': basis, 'relativePreviewOrigin': list(ORIGIN), 'previewSize': list(SIZE),
              'interpolation': 'linear diagnostic between native keys', 'blend': 'source-over diagnostic',
              'declaredTrackOrder': [0, 1, 2, 3], 'sweepBehindTitlesComparisonOrder': [0, 3, 1, 2],
              'playbackSize': list(PLAYBACK_SIZE),
              'diagnosticHoldMilliseconds': HOLD, 'timing': [{'milliseconds': t, 'visibleLayers': visible}
                                                            for t, (_, visible) in zip(times, timeline, strict=True)],
              'preview': record(animation), 'contact': record(contacts),
              'nativeRuntimeVerified': False, 'userVisualAccepted': False}
    save_json(HERE / 'receipt.json', result, check)
    print(f'Opening timeline: {len(frames)} verified preview frames over {end} ms.')
    return result


def verify_client(client, source, receipt):
    client = client.resolve(strict=True)
    if describe_effect((client / EFFECT).read_bytes(), (client / 'Client.exe').read_bytes()) != source['effect']:
        raise ValueError('Active client opening configuration or registration differs')
    with (client / 'data/object.pkg').open('rb') as handle, mmap(handle.fileno(), 0, access=ACCESS_READ) as package:
        entries = READER.parse_index((client / 'data/object.idx').read_bytes(), len(package))['entries']
        packed = {row['path'].replace('\\', '/').casefold(): row for row in entries}
        for row in receipt['inputs']['packedArt']:
            name = row['nativePath']
            if (client / name).exists() or sha256(READER.unpack_resource(package, packed[name])[0]).hexdigest() != row['sha256']:
                raise ValueError(f'Actual opening art differs: {name}')
    print('Read-only client check: opening track registration and all three packed graphics match.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture', action='store_true')
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--verify-source', action='store_true')
    parser.add_argument('--verify-client', type=Path)
    args = parser.parse_args()
    if args.capture or args.verify_source:
        save_json(SOURCE, capture(), args.check or args.verify_source)
    source = read_json(SOURCE)
    outcome = deliver(source, args.check or args.verify_source or args.verify_client is not None)
    if args.verify_client:
        verify_client(args.verify_client, source, outcome)


if __name__ == '__main__':
    main()
