"""Validate reference pet files with a suffix shared by another image bank."""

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
    installed_sibling_sha: str | None = None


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
    'object/pet/pet89_stand.img': SourcePair(
        'object/pet/pet90_stand.img', 527532, 261400,
        '138dba5d3536811d1509e20a43ba6f8064e701c06e05771372e5c6ea4fcd3ce4',
        'd37d80772268044f815f0d0c7194e314e6248c69322a345acb0b309cdd35dc44',
        'd2af6fdc64d21b58edeb8e96c2a28faf9d2d0ad2fb0b903f4f475ed8c912d247',
        '3c87bee9a8153c0185c3def1db66a44c3143f763b7464e5381c49f0aa4d6d8b5',
    ),
    'object/pet/pet89_walk.img': SourcePair(
        'object/pet/pet90_walk.img', 532112, 263008,
        'b788eb99a202fa8bc40f3f4a22f19679acbc1c176adc5d368b344130fcc711cc',
        '1c4c9a9beb870451b003b59aa41c0a09d8f79b4203e5cf05bdef2d980f167a26',
        '44454d25202152e06ad60d04a6a50d8a61870515841f944c5ad5f953fd845d6d',
        '4673f511ba0116b5b1070f782ee0affb7e4f8128822d80b43fb0d48213b0f6d0',
    ),
    'object/pet/pet107_stand.img': SourcePair(
        'object/pet/pet111_stand.img', 230224, 205416,
        '85daa504f8277a149b8f6969c5283f009b51ffa4db5aa6af2a0627810b93a344',
        'b1f715651c63823a3cf29aff5e7f0561a1e4a39a6cba22c8f5760535f0acd2e6',
        'a2ff73de3d6dda95198bf41f70621bfec07957fa1ef2d80a316b91dd7050cd38',
        '9478d4df773fd62a957d0f851adce6ca9b2aaa1f6267afee0c59386babf3b234',
        '2ce138c4048c6b702beff6b7dfddc8ca316385304ab49bc51218a6b33e81baf4',
    ),
    'object/pet/pet107_walk.img': SourcePair(
        'object/pet/pet111_walk.img', 230224, 204248,
        'd064db257367a037119637ad15fdfad771076960e9631a131285fd39eda8a19f',
        'ad0d586629d758f2b46a55b7677b0bd4298d03e872de26c1be52aa8df9ebdc60',
        '864aba355043aecd0d80d68ca7ee5e58c90d3b04e6b975c6ce66a10d36845076',
        '0079ca83b409ea64f0676899bf114879ea3c9ed1c63a652cf0655757ade2c926',
        '342840d9f9be055ded958639f04a138e6a0be8138bd73d3548558376f19dfe09',
    ),
    'object/pet/pet108_stand.img': SourcePair(
        'object/pet/pet112_stand.img', 700700, 579804,
        '0d6336d4912e1c03553ae76e1d201fded57b06ba7e9cedcf8885f88e115061af',
        'ec70faa1b9aec1d85df54935fe1eb717c182f2ed1e55ebd96dc27160b967f314',
        '310b7aad7379ad4bf57840e72081a29797c00e8261fca266af6133fd76509fb3',
        'd9e0eceafe5688c9127f5fc7cfe8806a580ae3f7311ff931273c5c3e8eb3203d',
        '0d99e491b1cd550e219593d5cc7dc7e253768d9001e49404e6cbae280215c21b',
    ),
    'object/pet/pet108_walk.img': SourcePair(
        'object/pet/pet112_walk.img', 700700, 573556,
        'ddf4dce3009026c224722e01580bc69c2a6eea13ab4978dabe0665cac01a85c0',
        'b63a3a245b89d438de814a45fa385a0d2272920b4ca98d2a689c448c49dd2c5c',
        '591ecb2900052e56f87af370974994e5c62d674feb7283aa8e2c92d34c972c13',
        '626d07d868e11e95bc7e5e5f347e51abd49241863d7986572f9832e13be88f47',
        '662ec67125df5f793bf75a129a77a9cd64092f6426b95abc8764b11d89c25786',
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


def verify_batch_links(items, loose, client):
    manifests = {entry['nativePath']: entry for entry in items}
    prerequisites = {}
    for entry in items:
        native = entry['nativePath']
        if native not in PAIRS:
            continue
        pair = PAIRS[native]
        sibling = entry['legacyPetSibling']
        if pair.installed_sibling_sha and sibling['sha256'] != pair.installed_sibling_sha:
            raise ValueError(f'Unapproved prerequisite pet bank at {pair.sibling}')
        if pair.installed_sibling_sha and pair.sibling not in loose:
            target = (client / pair.sibling).resolve()
            if (not target.is_relative_to(client) or not target.is_file()
                    or digest(target.read_bytes()) != pair.installed_sibling_sha):
                raise ValueError(f'Install the approved prerequisite pet bank first at {pair.sibling}')
            prerequisites[pair.sibling] = pair.installed_sibling_sha
            continue
        adult = manifests.get(pair.sibling, {})
        if (adult.get('sourceSha256') != pair.sibling_sha or adult.get('sha256') != sibling['sha256']
                or pair.sibling not in loose or digest(loose[pair.sibling]) != sibling['sha256']):
            raise ValueError(f'Install both approved pet banks together at {native}')
    return prerequisites
