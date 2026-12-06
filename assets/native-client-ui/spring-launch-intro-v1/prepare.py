"""Build and verify the original Spring launch film for the native QQT2.wmv surface."""

import argparse
import io
import json
import re
import runpy
import shutil
import struct
import subprocess
import tempfile
from bisect import bisect_right
from pathlib import Path
from uuid import UUID

from PIL import Image, ImageDraw, ImageFont


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
HELPER = ROOT / 'assets/effects/spring-bubble-break-v1/prepare.py'
SHARED = runpy.run_path(str(HELPER))
STARTUP = ROOT / 'assets/ui/spring-festival-entry-controls-v1/startup/startup-4x3.png'
ARENA = ROOT / 'assets/ui/spring-festival-v1/arena/master-v1.png'
WORDMARK = ROOT / 'assets/branding/linghu-wordmark-v1.png'
SOURCE_ENVELOPE = HERE / 'source-envelope.json'
ENCODE_RECEIPT = HERE / 'encoding-receipt.json'
OUTPUT = HERE / 'QQT2.wmv'
SHOT_NAMES = ('01-peach-pass', '02-plum-market', '03-gourd-shrine')
KEYFRAME_NAMES = ('01-peach-pass.png', '02-plum-market.png', '03-gourd-shrine.png', '04-wordmark.png')
SIZE = (640, 480)
FPS = 24
TOTAL_FRAMES = 1603
BEATS = (0, 384, 780, 1176, TOTAL_FRAMES)
DISSOLVE = 24
TITLE_FADE = 36
TITLE_BOX = (80, 100, 560, 240)
HEADER = UUID('75b22630-668e-11cf-a6d9-00aa0062ce6c')
FILE_PROPERTIES = UUID('8cabdca1-a947-11cf-8ee4-00c00c205365')
STREAM_PROPERTIES = UUID('b7dc0791-a9b7-11cf-8ee6-00c00c205365')
HEADER_EXTENSION = UUID('5fbf03b5-a92e-11cf-8ee3-00c00c205365')
EXTENDED_STREAM_PROPERTIES = UUID('14e6a5cb-c672-4332-8399-a96952065b5a')
DATA = UUID('75b22636-668e-11cf-a6d9-00aa0062ce6c')
VIDEO_STREAM = UUID('bc19efc0-5b4d-11cf-a8fd-00805f5c442b')
AUDIO_STREAM = UUID('f8699e40-5b4d-11cf-a8fd-00805f5c442b')
RESAMPLE = Image.Resampling.LANCZOS


def evidence(path):
    return SHARED['identify'](path, path.read_bytes())


def open_masters():
    refs = [evidence(STARTUP), evidence(ARENA)]
    records, masters = [], []
    for shot in SHOT_NAMES:
        path = HERE / f'{shot}-master.png'
        receipt_path = path.with_name(path.name + '.generation.json')
        record = evidence(path)
        receipt = json.loads(receipt_path.read_text(encoding='utf-8-sig'))
        if (receipt['sha256'] != record['sha256']
                or receipt['references'] != [ref['file'] for ref in refs]
                or receipt['route'] != 'openai_images_api'
                or receipt['model_requested'] != 'gpt-image-2.6-sunburst'
                or receipt['quality_requested'] != 'max'):
            raise ValueError(f'Unbound image-generation evidence for {shot}')
        with Image.open(path) as frame:
            if frame.width < SIZE[0] or frame.height < SIZE[1] or frame.width <= frame.height:
                raise ValueError(f'Insufficient landscape source dimensions for {shot}')
            if 'A' in frame.getbands() and frame.getchannel('A').getextrema() != (255, 255):
                raise ValueError(f'The launch film requires a full opaque shot: {shot}')
            masters.append(frame.convert('RGB'))
            records.append({**record, 'size': list(frame.size), 'references': refs,
                            'receipt': evidence(receipt_path), 'prompt': evidence(HERE / f'{shot}-prompt.txt')})
    return masters, records


def ease(value):
    clamped = max(0.0, min(1.0, value))
    return clamped * clamped * (3 - 2 * clamped)


def movie_frames(masters, indices=range(TOTAL_FRAMES)):
    """Yield the original shots, subtle camera moves, and a wordmark over the shrine."""
    with Image.open(WORDMARK) as mark:
        title = mark.convert('RGBA')
    alpha_box = title.getchannel('A').point(lambda n: 255 if n >= 8 else 0).getbbox()
    if alpha_box is None:
        raise ValueError('Project wordmark has no visible pixels')
    x1, y1, x2, y2 = TITLE_BOX
    title = title.crop(alpha_box)
    title.thumbnail((x2 - x1, y2 - y1), RESAMPLE)
    title_position = (x1 + (x2 - x1 - title.width) // 2, y1 + (y2 - y1 - title.height) // 2)

    def camera(shot, frame):
        progress = ease((frame - BEATS[shot]) / (BEATS[shot + 1] - BEATS[shot] - 1))
        image = masters[shot]
        movement = ((1.0, 1.075, 0.07, -0.04), (1.015, 1.08, 0.20, 0.10), (1.0, 1.072, 0.0, 0.0))[shot]
        initial, final, drift_x, drift_y = movement
        zoom = initial + (final - initial) * progress
        width = min(image.width, image.height * SIZE[0] / SIZE[1]) / zoom
        height = width * SIZE[1] / SIZE[0]
        x = (image.width - width) * (0.5 + drift_x * (progress - 0.5))
        y = (image.height - height) * (0.5 + drift_y * (progress - 0.5))
        return image.resize(SIZE, RESAMPLE, (x, y, x + width, y + height))

    shrine_hold = camera(2, BEATS[3] - 1)
    title_hold = shrine_hold.copy()
    title_hold.paste(title, title_position, title)
    title_alpha = title.getchannel('A')
    for frame in indices:
        shot = bisect_right(BEATS, frame) - 1
        elapsed = frame - BEATS[shot]
        if shot == 3:
            if elapsed >= TITLE_FADE:
                yield frame, title_hold
                continue
            overlay = title.copy()
            fade = ease(elapsed / (TITLE_FADE - 1))
            overlay.putalpha(title_alpha.point(lambda value: round(value * fade)))
            current = shrine_hold.copy()
            current.paste(overlay, title_position, overlay)
            yield frame, current
            continue
        current = camera(shot, frame)
        if 0 < shot < 3 and elapsed < DISSOLVE:
            previous = camera(shot - 1, BEATS[shot] - 1)
            current = Image.blend(previous, current, ease((elapsed + 1) / DISSOLVE))
        yield frame, current


def frame_outputs(masters, check, ffmpeg=None):
    key_at = {72: 0, BEATS[1] + 144: 1, BEATS[2] + 160: 2, BEATS[3] + 96: 3}
    preview_at = (0, 72, 160, 352, 395, 407, 528, 756, 791, 803, 940, 1152, 1194, 1212, 1272, 1602)
    keys, thumbs = {}, {}
    if ffmpeg is None:
        # The restored-art verification rebuilds only the selected stills.
        frames = movie_frames(masters, sorted(set(key_at) | set(preview_at)))
    else:
        frames = movie_frames(masters)
    for index, frame in frames:
        if index in key_at:
            keys[key_at[index]] = frame
        if index in preview_at:
            thumbs[index] = frame.resize((320, 240), RESAMPLE)
        if ffmpeg is not None:
            ffmpeg.write(frame.tobytes())

    outputs = [SHARED['png'](HERE / name, keys[i], check) for i, name in enumerate(KEYFRAME_NAMES)]
    board = Image.new('RGB', (664, 546), '#24463c')
    label = ImageDraw.Draw(board)
    font = ImageFont.load_default(size=13)
    for slot, text in enumerate(('01  Approach', '02  Lantern market', '03  Gourd shrine', '04  End plate')):
        x, y = 8 + (slot % 2) * 328, 8 + (slot // 2) * 269
        label.text((x, y), text, fill='#f6e9c7', font=font)
        board.paste(keys[slot].resize((320, 240), RESAMPLE), (x, y + 22))
    outputs.append(SHARED['png'](HERE / 'contact.png', board, check))

    durations = (500, 500, 500, 500, 180, 180, 650, 500, 180, 180, 650, 500, 180, 200, 850, 650)
    preview_frames = [thumbs[index] for index in preview_at]
    preview_buffer = io.BytesIO()
    preview_frames[0].save(preview_buffer, 'PNG', save_all=True, append_images=preview_frames[1:],
                           duration=durations, loop=1, disposal=0, blend=0)
    preview_bytes = preview_buffer.getvalue()
    with Image.open(io.BytesIO(preview_bytes)) as decoded:
        expected = list(zip(preview_frames, durations, strict=True))
        # Pillow can merge the final identical title-hold frames.
        merged = []
        for frame, duration in expected:
            if merged and frame.tobytes() == merged[-1][0].tobytes():
                merged[-1] = (frame, duration + merged[-1][1])
            else:
                merged.append((frame, duration))
        if decoded.n_frames != len(merged) or decoded.info.get('loop') != 1:
            raise ValueError('Offline preview frame count or loop mode changed')
        for index, (frame, duration) in enumerate(merged):
            decoded.seek(index)
            if decoded.tobytes() != frame.tobytes() or decoded.info.get('duration') != duration:
                raise ValueError(f'Offline preview frame {index} differs')
    outputs.append({**SHARED['write'](HERE / 'preview.apng', preview_bytes, check),
                    'sampledFrameIndices': preview_at, 'durationMs': sum(durations)})
    return outputs


def header_objects(payload):
    if len(payload) < 54 or UUID(bytes_le=payload[:16]) != HEADER:
        raise ValueError('Missing ASF header')
    header_size, header_count = struct.unpack_from('<QI', payload, 16)
    if not 54 <= header_size <= min(len(payload) - 24, 65536) or not 1 <= header_count <= 64:
        raise ValueError('Invalid or unexpectedly large ASF header')
    objects = list(asf_objects(payload, 30, header_size))
    if len(objects) != header_count or UUID(bytes_le=payload[header_size:header_size+16]) != DATA:
        raise ValueError('ASF data does not follow the declared header objects')
    return header_size, objects


def asf_objects(payload, position, end):
    while position < end:
        if position + 24 > end:
            raise ValueError('Truncated ASF object')
        identity = UUID(bytes_le=payload[position:position + 16])
        length = struct.unpack_from('<Q', payload, position + 16)[0]
        if length < 24 or position + length > end:
            raise ValueError('Invalid ASF object size')
        yield identity, position, length
        position += length


def video_stream_number(payload, objects):
    for identity, position, length in objects:
        if identity != STREAM_PROPERTIES or length < 78:
            continue
        if payload[position+24:position+40] == VIDEO_STREAM.bytes_le:
            return struct.unpack_from('<H', payload, position+72)[0] & 0x7f
    raise ValueError('Missing ASF video stream number')


def asf_envelope(payload):
    """Read the bounded ASF header of a passive movie without invoking the game host."""
    header_size, objects = header_objects(payload)
    video, audio, duration, packet_count = [], [], None, None
    average_times = {}
    for identity, position, length in objects:
        body = payload[position+24:position+length]
        if identity == FILE_PROPERTIES and len(body) >= 80:
            size = struct.unpack_from('<Q', body, 16)[0]
            packet_count, play_time, _, preroll = struct.unpack_from('<QQQQ', body, 32)
            if size != len(payload) or not packet_count or play_time <= preroll * 10000:
                raise ValueError('Invalid ASF file properties')
            duration = round(play_time / 10000 - preroll, 3)
        if identity == STREAM_PROPERTIES and len(body) >= 54:
            stream_type = UUID(bytes_le=body[:16])
            info_size = struct.unpack_from('<I', body, 40)[0]
            info = body[54:54+info_size]
            if len(info) != info_size:
                raise ValueError('Truncated ASF codec descriptor')
            if stream_type == VIDEO_STREAM and len(info) >= 31:
                width, height = struct.unpack_from('<II', info, 0)
                video.append({'width': width, 'height': height, 'codecFourCC': info[27:31].decode('ascii')})
            elif stream_type == AUDIO_STREAM and len(info) >= 8:
                tag, channels, sample_rate = struct.unpack_from('<HHI', info, 0)
                audio.append({'codecTag': tag, 'channels': channels, 'sampleRate': sample_rate})
            else:
                raise ValueError('Unexpected non-audio/video stream in the passive intro')
        if identity == HEADER_EXTENSION:
            if len(body) < 22 or struct.unpack_from('<I', body, 18)[0] != len(body) - 22:
                raise ValueError('Invalid ASF header extension')
            for entry, offset, extent in asf_objects(body, 22, len(body)):
                if entry == EXTENDED_STREAM_PROPERTIES and extent >= 88:
                    stream, _, frame_time = struct.unpack_from('<HHQ', body, offset + 72)
                    average_times[stream] = frame_time
    data_size = struct.unpack_from('<Q', payload, header_size + 16)[0]
    if data_size < 50 or header_size + data_size > len(payload) or duration is None or packet_count is None:
        raise ValueError('ASF data is incomplete')
    return {'container': 'ASF', 'durationMs': duration, 'dataPacketCount': packet_count,
            'video': video, 'audio': audio,
            'avgVideoFrameTime100ns': average_times.get(video_stream_number(payload, objects))}


def add_video_frame_rate(payload):
    header_size, objects = header_objects(payload)
    offsets = {kind: (offset, length) for kind, offset, length in objects}
    extension, extension_length = offsets[HEADER_EXTENSION]
    file_properties, _ = offsets[FILE_PROPERTIES]
    if extension_length != 46 or struct.unpack_from('<I', payload, extension+42)[0] != 0:
        raise ValueError('Expected FFmpeg ASF with an empty header extension')
    stream = video_stream_number(payload, objects)
    # ASF reader properties stay consistent with the encoded packet timestamps.
    # The simple index uses packet numbers, so it survives the grown header unchanged.
    profile = struct.pack('<QQ8IHHQHH', 0, 0, 720000, 2667, 0, 720000, 2667, 0, 0, 2,
                          stream, 0, round(10000000 / FPS), 0, 0)
    entry = EXTENDED_STREAM_PROPERTIES.bytes_le + struct.pack('<Q', 24 + len(profile)) + profile
    patched = bytearray(payload)
    struct.pack_into('<Q', patched, 16, header_size + len(entry))
    struct.pack_into('<Q', patched, file_properties + 40, len(payload) + len(entry))
    struct.pack_into('<Q', patched, extension + 16, extension_length + len(entry))
    struct.pack_into('<I', patched, extension + 42, len(entry))
    position = extension + extension_length
    patched[position:position] = entry
    result = bytes(patched)
    new_header_size, _ = header_objects(result)
    if result[new_header_size:] != payload[header_size:]:
        raise ValueError('Changing native frame rate metadata altered ASF packets')
    return result


def validate_envelope(payload):
    envelope = asf_envelope(payload)
    expected_video = [{'width': SIZE[0], 'height': SIZE[1], 'codecFourCC': 'WMV2'}]
    expected_audio = [{'codecTag': 0x0161, 'channels': 2, 'sampleRate': 44100}]
    intended_ms = TOTAL_FRAMES / FPS * 1000
    if (envelope['video'] != expected_video or envelope['audio'] != expected_audio
            or envelope['avgVideoFrameTime100ns'] != round(10000000 / FPS)
            or abs(envelope['durationMs'] - intended_ms) > 125):
        raise ValueError(f'Unexpected native media envelope: {envelope}')
    return envelope


def decode_receipt(executable, movie):
    result = subprocess.run([executable, '-hide_banner', '-nostats', '-v', 'info', '-i', str(movie),
                             '-map', '0:v:0', '-f', 'null', '-progress', 'pipe:1', '-'],
                            capture_output=True, text=True, check=True, timeout=90)
    frame_counts = re.findall(r'^frame=(\d+)$', result.stdout, re.MULTILINE)
    stream_line = next((line for line in result.stderr.splitlines() if 'Video: wmv2' in line), '')
    if (not frame_counts or int(frame_counts[-1]) != TOTAL_FRAMES
            or '640x480' not in stream_line or '24 fps' not in stream_line
            or 'progress=end' not in result.stdout):
        raise ValueError('Independent FFmpeg decode did not confirm 1603 frames at 640×480/24 fps')
    return {'videoFramesDecoded': TOTAL_FRAMES, 'framesPerSecond': FPS, 'size': list(SIZE)}


def build(executable, masters):
    args = [executable, '-nostdin', '-v', 'error', '-y', '-fflags', '+bitexact', '-f', 'rawvideo',
            '-pixel_format', 'rgb24', '-video_size', '640x480', '-framerate', str(FPS), '-i', 'pipe:0',
            '-f', 'lavfi', '-i', 'anullsrc=channel_layout=stereo:sample_rate=44100', '-map', '0:v:0',
            '-map', '1:a:0', '-t', f'{TOTAL_FRAMES / FPS:.9f}', '-c:v', 'wmv2', '-pix_fmt', 'yuv420p',
            '-b:v', '720k', '-maxrate', '960k', '-bufsize', '1920k', '-g', '48', '-flags:v', '+bitexact',
            '-threads:v', '1', '-c:a', 'wmav2', '-b:a', '64k', '-flags:a', '+bitexact',
            '-map_metadata', '-1', '-f', 'asf']
    with tempfile.TemporaryDirectory(prefix='.encode-', dir=HERE) as temp:
        candidate = Path(temp) / 'candidate.wmv'
        with subprocess.Popen([*args, str(candidate)], stdin=subprocess.PIPE, stderr=subprocess.PIPE) as codec:
            try:
                assets = frame_outputs(masters, check=False, ffmpeg=codec.stdin)
            except BrokenPipeError:
                details = codec.stderr.read().decode(errors='replace')
                raise RuntimeError(details) from None
            finally:
                if codec.poll() is None:
                    codec.stdin.close()
            details = codec.stderr.read().decode(errors='replace')
            if codec.wait(timeout=90) != 0:
                raise RuntimeError(details)
        payload = add_video_frame_rate(candidate.read_bytes())
        candidate.write_bytes(payload)
        envelope = validate_envelope(payload)
        playback = decode_receipt(executable, candidate)
    version = subprocess.check_output([executable, '-version'], text=True, timeout=10).splitlines()[0]
    receipt = {'movie': SHARED['write'](OUTPUT, payload, False), 'sha256Scope': 'complete ASF byte stream',
               'container': envelope, 'decodedWithFfmpeg': {**playback, 'build': version},
               'audio': 'Original silent 44.1 kHz stereo stream',
               'hostPlaybackVerified': False}
    SHARED['write'](ENCODE_RECEIPT, (json.dumps(receipt, indent=2) + '\n').encode(), False)
    return assets, receipt


def check_movie(executable):
    payload = OUTPUT.read_bytes()
    record = validate_envelope(payload)
    receipt = json.loads(ENCODE_RECEIPT.read_bytes())
    replay = receipt['decodedWithFfmpeg']
    if (receipt['movie'] != evidence(OUTPUT) or receipt['container'] != record
            or replay['videoFramesDecoded'] != TOTAL_FRAMES
            or replay['framesPerSecond'] != FPS or replay['size'] != list(SIZE)):
        raise ValueError('Launch film differs from its recorded digest or decoded metadata')
    if executable:
        decoded = decode_receipt(executable, OUTPUT)
        if decoded != {name: replay[name] for name in decoded}:
            raise ValueError('The optional live decoder differs from the recorded replay')
    return receipt


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--check', action='store_true')
    cli.add_argument('--ffmpeg', help='FFmpeg executable. Required for encoding if unavailable on PATH.')
    options = cli.parse_args()
    masters, sources = open_masters()
    if options.check:
        assets, movie = frame_outputs(masters, check=True), check_movie(options.ffmpeg)
    else:
        executable = options.ffmpeg or shutil.which('ffmpeg')
        if not executable:
            cli.error('Build requires --ffmpeg or FFmpeg on PATH')
        assets, movie = build(executable, masters)
    manifest = {'schemaVersion': 1, 'purpose': 'Passive original artwork candidate for QQT2.wmv',
                'originalMetadata': {**evidence(SOURCE_ENVELOPE), **json.loads(SOURCE_ENVELOPE.read_bytes())},
                'sources': sources, 'buildDependencies': [evidence(HELPER), evidence(WORDMARK)],
                'output': movie, 'outputEvidence': evidence(ENCODE_RECEIPT), 'assets': assets,
                'titleAreaLTRB': TITLE_BOX, 'frameBoundaries': BEATS,
                'nativeRuntimeVerified': False, 'userVisualAccepted': False}
    SHARED['write'](HERE / 'manifest.json', (json.dumps(manifest, indent=2) + '\n').encode(), options.check)
    print(f'{TOTAL_FRAMES} decoded WMV2 frames at 640x480 / 24 fps; '
          f'ASF playback envelope {movie["container"]["durationMs"]} ms; 4 exact stills and APNG preview')


if __name__ == '__main__':
    main()
