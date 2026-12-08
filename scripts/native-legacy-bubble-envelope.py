"""Bounded physical framing for two exact fixed-archive BGRA bubble banks."""

from hashlib import sha256
from struct import unpack_from


PINS = {
    'object/bomb/bomb345_stand.img': {
        'sha256': '070faf19b12627b1921531864f9acde3caeeca4ee9462ca90442841734ea8ae8',
        'headerSha256': '0c56b94946495cd8f43b1893d451999814d7039bbc60f47192955db4ba780265',
        'tailSha256': '708d696a7bd6b2078f1160ae5d8b98c970d98c5c37ead045050c69cdd9de08d1',
        'length': 23864,
        'declaredEnd': 23720,
        'appendedHeaders': (),
        'fragments': ((23720, 144, 3, 5664),),
    },
    'object/bomb/bomb361_stand.img': {
        'sha256': '0bad21fdb33c3ff6a6291b33509218d5f27e4dee7bf26d4a529d8c96c11f6b4f',
        'headerSha256': '793b08b02d0ae2f9f679edf3e374518be63f7c2877660a6286ac026c53f40c7f',
        'tailSha256': 'f1450341282167935e8da80b97f6a4ec91d3ed986fd28c5f1cc5e7cea648b8ae',
        'length': 125872,
        'declaredEnd': 81492,
        'appendedHeaders': (
            (86312, 2, 7, 44, 49),
            (98728, 2, 1, 43, 55),
            (108216, 2, 5, 44, 51),
            (117220, 2, 7, 44, 49),
        ),
        'fragments': ((81492, 4820, 9, 3804), (94964, 3764, 13, 5524)),
    },
}


def digest(data):
    return sha256(data).hexdigest()


def inspect_physical(path, data, codec):
    spec = PINS[path]
    prefix = spec['declaredEnd']
    if len(data) != spec['length']:
        raise ValueError(f'Fixed legacy bubble length differs: {path}')
    parsed, _ = codec.inspect_native(data[:prefix], metadata_only=True)
    if parsed['version'] != 65537 or parsed['declaredCanvas'] != [46, 57] or parsed['directions'] != 1:
        raise ValueError(f'Fixed legacy bubble container differs: {path}')
    frames = list(parsed['frames'])
    for offset, x, y, width, height in spec['appendedHeaders']:
        header = unpack_from('<Iii4I', data, offset)
        if header != (0, x, y, 8, width, height, 176):
            raise ValueError(f'Fixed legacy bubble appended frame header differs: {path}:{offset}')
        frame = {
            'index': len(frames), 'offset': offset, 'rawMarker': 0,
            'frameOffset': [x, y], 'pixelMode': 8, 'empty': False,
            'width': width, 'height': height, 'unknownImageHeaderWord': 176,
            'pixelDataOffset': offset + 28, 'pixelByteLength': width * height * 4,
        }
        plane = data[frame['pixelDataOffset']:frame['pixelDataOffset'] + frame['pixelByteLength']]
        frames.append({**frame, 'encodedPixelSha256': digest(plane)})
    header = bytearray(data[:40])
    ranges = [(0, 40)]
    for frame in frames:
        if frame['empty'] or frame['pixelMode'] != 8:
            raise ValueError(f'Unexpected mode in fixed legacy bubble: {path}')
        offset, pixel, size = (frame[key] for key in ('offset', 'pixelDataOffset', 'pixelByteLength'))
        header.extend(data[offset:pixel])
        ranges.append((offset, pixel + size))
    if digest(header) != spec['headerSha256']:
        raise ValueError(f'Fixed legacy bubble header bytes differ: {path}')
    for dst, size, reference, start in spec['fragments']:
        if start + size > frames[reference]['pixelByteLength'] or (dst | size | start) & 3:
            raise ValueError('Legacy fragment exceeds its reviewed BGRA plane')
        ranges.append((dst, dst + size))
    cursor = 0
    for begin, end in sorted(ranges):
        if begin != cursor or end <= begin:
            raise ValueError('Legacy BGRA framing has a gap or overlap')
        cursor = end
    if cursor != len(data):
        raise ValueError('Legacy BGRA framing does not cover the complete file')
    metadata = {
        **parsed, 'byteLength': len(data), 'sha256': digest(data), 'parsedByteLength': prefix,
        'trailingByteLength': len(data) - prefix, 'trailingBytesSha256': digest(data[prefix:]),
        'physicalFrameCount': len(frames), 'legacyHeaderSha256': spec['headerSha256'],
        'strictCompleteContainerAccepted': False,
        'inspectionScope': 'Exact fixed headers, declared BGRA, appended BGRA, and bounded BGRA fragments',
    }
    return metadata, frames


def reference_slices(path, data, frames):
    for dst, size, index, relative in PINS[path]['fragments']:
        origin = frames[index]['pixelDataOffset'] + relative
        yield dst, data[dst:dst+size], data[origin:origin+size]


def inspect_replacement(path, item, source, replacement, codec):
    spec = PINS[path]
    original = source['metadata']
    if (source['nativePath'] != path or source['sourceSha256'] != spec['sha256']
        or item['sourceSha256'] != spec['sha256'] or original['sha256'] != spec['sha256']
        or original['legacyHeaderSha256'] != spec['headerSha256']
        or original['trailingBytesSha256'] != spec['tailSha256']
        or original['parsedByteLength'] != spec['declaredEnd']
        or original['byteLength'] != spec['length']
        or not item.get('sourceLoose') or item.get('sourcePacked')
        or item.get('containerNormalization')):
        raise ValueError(f'Legacy bubble source contract differs: {path}')
    metadata, frames = inspect_physical(path, replacement, codec)
    if metadata['trailingBytesSha256'] == spec['tailSha256']:
        raise ValueError(f'Legacy bubble must replace the trailing BGRA art: {path}')
    if any(actual != authored for _, actual, authored in reference_slices(path, replacement, frames)):
        raise ValueError(f'Legacy bubble derived BGRA fragment differs: {path}')
    return metadata, None
