"""Inspect the exact BGRA envelopes of two fixed-archive mouth banks and their authored tails."""

from hashlib import sha256
from struct import unpack_from


MOUTH226_STAND = 'object/mouth/mouth226_stand.img'
MOUTH226_WALK = 'object/mouth/mouth226_walk.img'
MOUTH229_WALK = 'object/mouth/mouth229_walk.img'

PINS = {
    MOUTH226_STAND: {
        'sha256': '1ace56b1782dad6f54ff8acf0fce0f5ccf3b4ef89ee04df604611c0f4183dade',
        'legacyHeaderSha256': '5be003d425c2ec470b374a33c50176737d7c4623b8b3d23b2bff383e178d8db0',
        'trailingBytesSha256': 'a32c76112d094b89646dc6649c5e65a6786e54345cf239965282bb56e2c40753',
        'byteLength': 73500,
        'parsedByteLength': 12924,
        'declaredFrameCount': 4,
        'fragmentEnd': 13448,
        'appendedHeaders': (13448,16328,19828,23204,26456,29956,33332,36584,39464,
                            42220,44852,47360,49992,52872,56496,59996,63372,66872,70248),
    },
    MOUTH229_WALK: {
        'sha256': 'a2deb4529e4547cbd7baebf1faeaa97d4287fab26915a25f630b4e55a5b390fe',
        'legacyHeaderSha256': 'f9fc3f142484fae7b78ac2dc3b22d23b0ba20d8b529587cc5b78399e1de76c2f',
        'trailingBytesSha256': 'bbc4e8b328c0aacebf216fcdc59ccb2a7dd6442ed7b65a2486d270f42deec026',
        'byteLength': 119880,
        'parsedByteLength': 27544,
        'declaredFrameCount': 24,
        'fragmentEnd': 34200,
        'appendedHeaders': (34200,42740,51056,52540,54024,55508,56992,58476,59960,68500,
                            77040,85580,94120,102660,110976,112460,113944,115428,116912,118396),
    },
}

BOUNDED_DONOR_229 = (None,None,9,10,11,9,10,11,None,None,None,None,None,None,21,22,23,21,22,23)


def digest(data):
    return sha256(data).hexdigest()


def inspect_physical(path, data, codec):
    pin = PINS[path]
    end = pin['parsedByteLength']
    if len(data) != pin['byteLength']:
        raise ValueError(f'Fixed mouth image byte length changed: {path}')
    declared, _ = codec.inspect_native(data[:end], metadata_only=True)
    if (declared['version'],declared['declaredCanvas'],declared['directions'],declared['frameCount'],
        declared['trailingByteLength']) != (65537,[100,100],4,pin['declaredFrameCount'],0):
        raise ValueError(f'Fixed native mouth image framing changed: {path}')
    raw_headers = bytearray(data[:40])
    for frame in declared['frames']:
        if frame['empty'] or frame['pixelMode']!=8:
            raise ValueError(f'Unexpected declared mouth frame mode: {path}')
        raw_headers.extend(data[frame['offset']:frame['pixelDataOffset']])
    additional = []
    cursor = pin['fragmentEnd']
    for offset in pin['appendedHeaders']:
        if cursor!=offset:
            raise ValueError(f'Legacy mouth physical ranges have a gap or overlap: {path}')
        marker, x, y, mode, width, height, stride = unpack_from('<Iii4I',data,offset)
        pixel_start = offset+28
        plane_len = width*height*4
        if (marker!=0 or mode!=8 or not (0<width<=100 and 0<height<=100) or stride!=(width*4+7)//8*8
            or pixel_start+plane_len>len(data)):
            raise ValueError(f'Legacy mouth appended frame header changed: {path}:{offset}')
        cursor = pixel_start+plane_len
        raw_headers.extend(data[offset:pixel_start])
        additional.append({'index':declared['frameCount']+len(additional),'offset':offset,'rawMarker':marker,
                           'frameOffset':[x,y],'pixelMode':mode,'width':width,'height':height,'empty':False,
                           'unknownImageHeaderWord':stride,'pixelDataOffset':pixel_start,'pixelByteLength':plane_len,
                           'encodedPixelSha256':digest(data[pixel_start:cursor])})
    if cursor!=len(data) or digest(raw_headers)!=pin['legacyHeaderSha256']:
        raise ValueError(f'Original mouth physical envelope differs: {path}')
    meta = {**declared,'byteLength':len(data),'sha256':digest(data),'parsedByteLength':end,
            'trailingByteLength':len(data)-end,'trailingBytesSha256':digest(data[end:]),
            'physicalFrameCount':declared['frameCount']+len(additional),
            'rawPartialFrameByteLength':pin['fragmentEnd']-end,
            'legacyHeaderSha256':pin['legacyHeaderSha256'],'strictCompleteContainerAccepted':False}
    return meta,additional


def pixels(data, frame):
    begin = frame['pixelDataOffset']
    return data[begin:begin+frame['pixelByteLength']]


def inspect_replacement(path, item, source, replacement, codec):
    pin = PINS[path]
    fixed = source['metadata']
    if (source['nativePath']!=path or source['sourceSha256']!=pin['sha256'] or item['sourceSha256']!=pin['sha256']
        or any(fixed.get(key)!=pin[key] for key in ('sha256','legacyHeaderSha256','trailingBytesSha256','byteLength','parsedByteLength'))
        or not item.get('sourceLoose') or item.get('sourcePacked') or item.get('containerNormalization')):
        raise ValueError(f'Fixed mouth source-contract pin differs: {path}')
    inspected, body = inspect_physical(path,replacement,codec)
    if inspected['trailingBytesSha256']==pin['trailingBytesSha256']:
        raise ValueError(f'Fixed mouth source suffix must be redrawn: {path}')
    if path==MOUTH229_WALK:
        # The initial physical frame has 1,664 surviving pixels of a 38x56 right profile.
        first_body = pixels(replacement,body[0])
        if replacement[27544:34200]!=first_body[1856:]:
            raise ValueError('Mouth229 authored 38x56 fragment differs from its first complete body')
        for frame, link in zip(body,BOUNDED_DONOR_229,strict=True):
            if link is not None and pixels(replacement,frame)!=pixels(replacement,inspected['frames'][link]):
                raise ValueError('Mouth229 appended eyewear no longer repeats its declared phase')
    return inspected,None


def validate_linked_replacements(files):
    if MOUTH226_STAND not in files:
        return
    stand = files[MOUTH226_STAND]
    walk = files.get(MOUTH226_WALK)
    end = PINS[MOUTH226_STAND]['parsedByteLength']
    if walk is None or len(walk)!=len(stand) or stand[end:]!=walk[end:]:
        raise ValueError('Mouth226 standing suffix requires the matching authored walking bank in the same batch')
