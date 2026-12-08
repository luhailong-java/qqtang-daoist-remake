"""Verify the complete and partial BGRA planes in the fixed Cladorn568 banks."""

from hashlib import sha256
from struct import unpack_from


STAND = 'object/cladorn/cladorn568_stand.img'
WALK = 'object/cladorn/cladorn568_walk.img'
PINS = {
    STAND: {
        'sha256': 'f21b03ee5b89a6a294e3fa2f50e9532bad81fab5232129f06fb0686e8fbd368d',
        'legacyHeaderSha256': 'c8b3bf04224ddeed7a81284e67bda163801958ec0f14993f04e82503bfb12343',
        'trailingBytesSha256': '1be05c2b17bee8d02c60bc80fe496810b3b2cc197604a0800c2bff7b0a3166fa',
        'rawPartialSha256': '1be05c2b17bee8d02c60bc80fe496810b3b2cc197604a0800c2bff7b0a3166fa',
        'byteLength': 20072, 'parsedByteLength': 17648, 'frameCount': 4,
        'fragmentOffset': 2736, 'fragmentEnd': 20072, 'appended': (),
    },
    WALK: {
        'sha256': '85f4c47e537ce249f0c8a9d1e4c5bcaa9c81043dcf5eeedca417c0a8c3a1d2d7',
        'legacyHeaderSha256': '2c4c343b5710746b10350bf67fda94f0a12cda180a20f9fc191d0062ef36cc80',
        'trailingBytesSha256': '044dcd387c29871df94e0be1b625d0017a2948bd5fbee674d59a7b40167249c4',
        'rawPartialSha256': '2715cfd0317feb403011656611a98ae64803eb3741257a6fcfa9de822995e20f',
        'byteLength': 128152, 'parsedByteLength': 114544, 'frameCount': 24,
        'fragmentOffset': 2048, 'fragmentEnd': 117656,
        'appended': (
            (117656, 28, 43, '29ef07282d34e88d5490de7be4885559f39dc2f5ff15071d17a907f35d852cd8'),
            (122844, 27, 44, 'b53d315c858ca9bae3c9ca2f1a0e9e648ad363fdac566718f97f0ceeb875f0ea'),
        ),
    },
}


def digest(data):
    return sha256(data).hexdigest()


def inspect_physical(path, data, codec):
    pin = PINS[path]
    end = pin['parsedByteLength']
    if len(data) != pin['byteLength']:
        raise ValueError(f'Fixed apparel bank length changed: {path}')
    declared, _ = codec.inspect_native(data[:end], metadata_only=True)
    if (declared['version'], declared['declaredCanvas'], declared['directions'], declared['frameCount']) != (
            65537, [100, 100], 4, pin['frameCount']):
        raise ValueError(f'Fixed apparel bank framing changed: {path}')
    headers = bytearray(data[:40])
    for frame in declared['frames']:
        if frame['empty'] or frame['pixelMode'] != 8:
            raise ValueError(f'Fixed apparel BGRA declaration changed: {path}')
        headers.extend(data[frame['offset']:frame['pixelDataOffset']])
    fragment_end = pin['fragmentEnd']
    if 43*30*4 - pin['fragmentOffset'] != fragment_end - end:
        raise ValueError(f'Trailing apparel fragment range is inconsistent: {path}')
    appended = []
    cursor = fragment_end
    for offset, x, width, _ in pin['appended']:
        if cursor != offset or unpack_from('<Iii4I', data, offset) != (0, x, 59, 8, width, 30, 176):
            raise ValueError(f'Fixed apparel appended frame header changed: {path}:{offset}')
        start, length = offset + 28, width*30*4
        cursor = start + length
        headers.extend(data[offset:start])
        appended.append({'index': declared['frameCount'] + len(appended), 'offset': offset,
                         'rawMarker': 0, 'frameOffset': [x, 59], 'pixelMode': 8, 'width': width,
                         'height': 30, 'empty': False, 'unknownImageHeaderWord': 176,
                         'pixelDataOffset': start, 'pixelByteLength': length,
                         'encodedPixelSha256': digest(data[start:cursor])})
    if cursor != len(data) or digest(headers) != pin['legacyHeaderSha256']:
        raise ValueError(f'Fixed apparel physical envelope changed: {path}')
    return {**declared, 'byteLength': len(data), 'sha256': digest(data),
            'trailingByteLength': len(data)-end, 'trailingBytesSha256': digest(data[end:]),
            'rawPartialSha256': digest(data[end:fragment_end]),
            'legacyHeaderSha256': pin['legacyHeaderSha256'],
            'physicalFrameCount': len(declared['frames'])+len(appended)}, appended


def inspect_replacement(path, item, source, replacement, codec):
    pin = PINS[path]
    keys = ('sha256', 'byteLength', 'parsedByteLength', 'trailingBytesSha256',
            'legacyHeaderSha256', 'rawPartialSha256')
    if (source.get('nativePath') != path or any(source['metadata'].get(key) != pin[key] for key in keys)
            or source.get('sourceSha256') != pin['sha256'] or item.get('sourceSha256') != pin['sha256']
            or not item.get('sourceLoose') or item.get('sourcePacked') or item.get('containerNormalization')):
        raise ValueError(f'Fixed apparel source contract changed: {path}')
    metadata, appended = inspect_physical(path, replacement, codec)
    if metadata['rawPartialSha256'] == pin['rawPartialSha256'] or any(
        frame['encodedPixelSha256'] == entry[3] for frame, entry in zip(appended, pin['appended'], strict=True)
    ):
        raise ValueError(f'Apparel suffix retains a fixed source pixel plane: {path}')
    if appended:
        first = appended[0]['pixelDataOffset']
        fragment = replacement[pin['parsedByteLength']:pin['fragmentEnd']]
        if fragment != replacement[first+pin['fragmentOffset']:first+appended[0]['pixelByteLength']]:
            raise ValueError('Apparel walking fragment differs from its authored dress plane')
    return metadata, None
