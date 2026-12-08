"""Validate the shared adult image suffix in the fixed young Pet67 and Pet69 files."""

from hashlib import sha256
from typing import NamedTuple


class SourcePair(NamedTuple):
    sibling: str
    length: int
    split: int
    original_sha: str
    sibling_sha: str
    frame_headers_sha: str
    tail_sha: str


PAIRS = {
    'object/pet/pet67_stand.img': SourcePair(
        'object/pet/pet68_stand.img', 484808, 236696,
        'd900e809aa84cec238aedece7f7e9a6d5c6c7551d8a8b6f732fa9b5a14ad2d45',
        'fda75deb74db55a703c748e3cfb9c2dceda1bba18c5048179fa1971a1cff1505',
        '0bed5a4b458835e967046f82a52cc45c02b31833c31d836b0ef0a6167b32c488',
        'adb09174e002b822e93026c84cbffa2d929476c53ba38d0dd2ffbebf6175b4b1',
    ),
    'object/pet/pet67_walk.img': SourcePair(
        'object/pet/pet68_walk.img', 483736, 238396,
        'ed656a5ad5d139d19ee9c2c67f633a041706e70952caaff33de04e68d9ccc603',
        '1521aabd0b3588f03f3861ca602399202d9f484880f869fc78901d096a4e982c',
        'aa8b919af4f71d2a1feb589d956c2b1c01689d6ab01b7b0ede7d94c6a463735b',
        '94940c102618023539097f2740339f697dd3721e4dd23c1aea5aac1628b88b99',
    ),
    'object/pet/pet69_stand.img': SourcePair(
        'object/pet/pet70_stand.img', 381096, 177088,
        '58484731b241cee73620cca4e17331f7a48f523b1ffcfa256ff516f0fdf9e6d3',
        'befd3bc97dc137e6fd347bdf82a684f0e135202cb7fa33c02cd0803276eed4fb',
        '375c3b98a85306637471abc92c7e53b9ca9bacd543e3cb95fc204b407fb6f3b6',
        '98aaba29236d50f6536231a60ea912f6c1518da810117f840769a2cbf7e12940',
    ),
    'object/pet/pet69_walk.img': SourcePair(
        'object/pet/pet70_walk.img', 380752, 176896,
        'cf3e2ba1ada2cdafb9725e67c603b52154c2a8d528bebbec8a892855a61a1f2e',
        '287423b656b1423f1d6639a5be289e6bbde6b7b409e91db740be22feb619a41a',
        '17dce1b79e4542f361d7b5440444de8141d372d180485d693376c9da4ee8c60e',
        'aee70331a89046b2602de9dfe262aa2287ccb11b4bf07f2178176e801533a831',
    ),
}


def digest(data):
    return sha256(data).hexdigest()


def inspect_replacement(item, source, replacement, codec, root):
    native = item['nativePath']
    pair = PAIRS[native]
    metadata = source['metadata']
    sibling = item.get('legacyPetSibling', {})
    if (source.get('nativePath') != native or item.get('sourceSha256') != pair.original_sha
            or source.get('sourceSha256') != pair.original_sha or metadata.get('sha256') != pair.original_sha
            or metadata.get('parsedByteLength') != pair.split or metadata.get('byteLength') != pair.length
            or metadata.get('trailingBytesSha256') != pair.tail_sha
            or item.get('sourcePacked') or not item.get('sourceLoose') or item.get('containerNormalization')
            or sibling.get('nativePath') != pair.sibling):
        raise ValueError(f'Unsupported legacy pet pair at {native}')

    sibling_file = (root / sibling['file']).resolve(strict=True)
    if not sibling_file.is_relative_to(root.resolve()):
        raise ValueError(f'Pet sibling art leaves the project at {native}')
    expected = sibling_file.read_bytes()
    if len(replacement) != pair.length or len(expected) != pair.length or digest(expected) != sibling['sha256']:
        raise ValueError(f'Pet pair bytes do not match the registered envelope at {native}')
    codec.inspect_native(expected, metadata_only=True)
    tail = replacement[pair.split:]
    if tail != expected[pair.split:] or digest(tail) == pair.tail_sha:
        raise ValueError(f'Pet suffix differs from its authored adult image at {native}')

    prefix = replacement[:pair.split]
    result, _ = codec.inspect_native(prefix, metadata_only=True)
    if (result['version'], result['declaredCanvas'], result['directions'], result['frameCount']) != (
            65537, [100, 100], 4, 24):
        raise ValueError(f'Pet prefix shape changed at {native}')
    headers = bytearray(prefix[:40])
    for frame in result['frames']:
        if frame['empty'] or frame['pixelMode'] != 8:
            raise ValueError(f'Pet prefix lost a BGRA frame at {native}')
        headers.extend(prefix[frame['offset']:frame['pixelDataOffset']])
    if digest(headers) != pair.frame_headers_sha:
        raise ValueError(f'Pet prefix frame offsets changed at {native}')

    result.update(byteLength=len(replacement), sha256=digest(replacement),
                  trailingByteLength=len(tail), trailingBytesSha256=digest(tail))
    return result, None


def verify_batch_links(items, loose):
    manifests = {entry['nativePath']: entry for entry in items}
    for entry in items:
        native = entry['nativePath']
        if native not in PAIRS:
            continue
        pair = PAIRS[native]
        sibling = entry['legacyPetSibling']
        adult = manifests.get(pair.sibling, {})
        if (adult.get('sourceSha256') != pair.sibling_sha or adult.get('sha256') != sibling['sha256']
                or pair.sibling not in loose or digest(loose[pair.sibling]) != sibling['sha256']):
            raise ValueError(f'Install both approved pet banks together at {native}')
