"""Read only the three pinned QQTang-Local tutorial replay envelopes."""

import argparse
from collections import Counter
from hashlib import file_digest, md5, sha256
import json
from pathlib import Path
import re
import struct
from zipfile import ZipFile
import zlib


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
ARCHIVE = ROOT / '.artifacts/reference-inputs/QQTang-Local-v1.3.4.zip'
ARCHIVE_HASH = 'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7'
ARCHIVE_PREFIX = 'QQTang-Local/runtime/client-patched/'
MAPS = ROOT / 'references/qqtang-map-data/maps'
SOURCE = {
    'Tutorial1.qbv': (
        'd256b7a4770a5a5bd88e30275df76e2ecf9e54930e4a3145b25d31f4ffde10a4', 'desert11_8',
    ),
    'Tutorial2.qbv': (
        'e5eaafa5d8f29b72a03b9cb45972a0fe2c3cae51ff92c35a8341c05143159593', 'bun06_8',
    ),
    'Tutorial3.qbv': (
        '16404ed6d9b210f49f90d0b32c9bc438bf49b3ebd15be3750d247f62f20c9ab7', 'bomb04_8',
    ),
}
OUT = ROOT / 'docs/native-tutorial-qbv-readback-20261206.json'
PINNED_SOURCE = 'https://github.com/kuuhaku1314/qqtang/blob/4b3a245fd985cabd4abd68ade6c282cc163d9edb/'


def sha(data):
    return sha256(data).hexdigest()


def unpack(packed, expected):
    if sha(packed) != expected or packed[:2] != b'\x78\x9c':
        raise ValueError('QBV differs from the fixed zlib source')
    decoder = zlib.decompressobj()
    plain = decoder.decompress(packed, 1024 * 1024)
    if not decoder.eof or decoder.unused_data or decoder.unconsumed_tail:
        raise ValueError('QBV requires one complete bounded zlib stream')
    if zlib.adler32(plain) != struct.unpack_from('>I',packed,len(packed)-4)[0]:
        raise ValueError('QBV Adler32 differs')
    if plain[:4] != b'vaqq' or struct.unpack_from('<I',plain,4)[0] != 1:
        raise ValueError('QBV replay signature or version differs')
    return plain


def parse(plain):
    cursor = 24
    opaque0, _, opaque2, player_count = struct.unpack_from('<4I',plain,8)
    if player_count != 2:
        raise ValueError('Unexpected player count for the pinned tutorial recordings')
    initial = []
    for expected_type in (4001,4027,1066,1066):
        offset = cursor
        length,kind = struct.unpack_from('<II',plain,cursor)
        cursor += 8+length
        if kind != expected_type or length < 1 or cursor > len(plain):
            raise ValueError('Initialization record type or length differs')
        initial.append({'offset':offset,'type':kind,'payloadBytes':length,
                        'payloadSha256':sha(plain[offset+8:cursor])})
    count_offset = cursor
    count = struct.unpack_from('<I',plain,cursor)[0]
    cursor += 4
    if count < 1 or count > (len(plain)-cursor)//21:
        raise ValueError('Scene record count exceeds available bytes')
    start, previous, first_tick = cursor, None, None
    kinds, intervals = Counter(), Counter()
    zero_final_word_count = 0
    movement_count = 0
    movement_entries = 0
    for index in range(count):
        if cursor+20 > len(plain):
            raise ValueError('Record header exceeds replay payload')
        tick,kind,length = struct.unpack_from('<IHH',plain,cursor)
        payload_end = cursor+8+length
        if length < 1 or payload_end+12 > len(plain):
            raise ValueError('Declared payload exceeds replay boundary')
        if previous is not None:
            if tick < previous:
                raise ValueError('Replay order violates nondecreasing clock')
            intervals[tick-previous] += 1
        else:
            first_tick = tick
        kinds[(kind,length)] += 1
        if kind == 0x0FA2:
            count_at_header = plain[cursor+10]
            if length < 7 or count_at_header > 16 or length != 7+22*count_at_header:
                raise ValueError('A movement record differs from its pinned wire frame length')
            movement_count += 1
            movement_entries += count_at_header
        last_word = struct.unpack_from('<I',plain,payload_end+8)[0]
        zero_final_word_count += last_word == 0
        cursor = payload_end+12
        previous = tick
    if cursor != len(plain):
        raise ValueError('Declared records do not consume entire replay')
    records = [{'type':kind,'payloadBytes':length,'count':size}
               for (kind,length),size in sorted(kinds.items())]
    return {
        'signatureAscii':'vaqq','versionUint32LE':1,'headerBytes':24,
        'playerCount':player_count,'headerOpaqueWordOffsets':{'8':opaque0,'16':opaque2},
        'initializationRecordStructure':'uint32le payload length; uint32le type; declared payload',
        'initializationRecords':initial,'sceneCountFieldOffset':count_offset,'sceneRecordsOffset':start,
        'sceneRecordStructure':'uint32le time in milliseconds; uint16le type; uint16le payload length; declared payload; 12-byte tail',
        'sceneRecordCount':count,'sceneRecordGroups':records,'finalWordZeroCount':zero_final_word_count,
        'movement0x0fa2Count':movement_count,'movementEntriesCheckedByWireLength':movement_entries,
        'firstEventTimeMs':first_tick,'lastEventTimeMs':previous,'timeNondecreasing':True,
        'mostCommonTimeDeltasMs':[[delta,n] for delta,n in intervals.most_common(8)],
        'endOffset':cursor,'wholePayloadConsumed':True,
    }


def inspect(client):
    with ARCHIVE.open('rb') as source:
        if file_digest(source,'sha256').hexdigest() != ARCHIVE_HASH:
            raise ValueError('The fixed source archive has changed')
    rows = []
    with ZipFile(ARCHIVE) as archive:
        for name,(expected,map_slug) in SOURCE.items():
            packed = archive.read(ARCHIVE_PREFIX+name)
            if client is not None and (client/name).read_bytes() != packed:
                raise ValueError(f'Installed replay differs from source: {name}')
            plain = unpack(packed,expected)
            replay = parse(plain)
            value = plain[79:111]
            if not re.fullmatch(rb'[A-F0-9]{32}',value):
                raise ValueError('Expected an uppercase 32-digit map hash at offset 79')
            native_map = f'map/{map_slug}.map'
            map_bytes = archive.read(ARCHIVE_PREFIX+native_map)
            path = MAPS / f'{map_slug}.json'
            evidence = json.loads(path.read_bytes())
            actual_md5 = md5(map_bytes,usedforsecurity=False).hexdigest()
            if value.lower().decode() != actual_md5 or evidence['source']['md5'] != actual_md5:
                raise ValueError('Map binding does not agree with pinned source MD5')
            if evidence['source']['sha256'] != sha(map_bytes):
                raise ValueError('Native map SHA-256 differs from project evidence')
            rows.append({
                'nativePath':name,'archiveMember':ARCHIVE_PREFIX+name,
                'sourceSha256':expected,'compressedBytes':len(packed),
                'uncompressedSha256':sha(plain),'uncompressedBytes':len(plain),
                'zlibAdler32':packed[-4:].hex(),'singleBoundedZlibStream':True,
                'sourceMatchReadFromUserDirectory':client is not None,
                'mapBinding':{'offset':79,'encoding':'ASCII hex MD5','md5':actual_md5,
                              'nativePath':native_map,'sourceSha256':sha(map_bytes),
                              'projectEvidence':path.relative_to(ROOT).as_posix(),
                              'projectEvidenceSha256':sha(path.read_bytes()),
                              'catalogIds':[row['id'] for row in evidence['catalogEntries']],
                              'rule':evidence['header']['nativeRule']},
                **replay,
            })
    return {
        'schemaVersion':1,'verifiedOn':'2026-12-06','archiveSha256':ARCHIVE_HASH,
        'scope':'Static replay structure, byte boundaries, clocks and bound source maps',
        'sourceProgramsExecuted':False,'sourceFilesModified':False,
        'sourceKind':'one zlib-compressed vaqq scene-event replay per tutorial',
        'upstreamEvidence':[
            {'file':PINNED_SOURCE+'internal/game/qbv/format.go#L16-L55',
             'role':'version, two player bootstrap blocks plus two match blocks, millisecond clock and opaque tail'},
            {'file':PINNED_SOURCE+'internal/game/qbv/decode.go#L54-L126',
             'role':'serialized headers and payload boundaries'},
            {'file':PINNED_SOURCE+'internal/protocol/game/movement_event.go#L7-L69',
             'role':'0x0FA2 movement payload lengths'},
            {'file':PINNED_SOURCE+'internal/game/battlereplay/timeline.go#L74-L88',
             'role':'movement interpreted at the original replay time in milliseconds'},
        ],
        'remainingUnknown':['three opaque event trailer words and two opaque header DWORDs',
                            'semantics of all scene payloads beyond the confirmed movement framing',
                            'original native GUI playback visibility and precise resource loads'],
        'rows':rows,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--client-root',type=Path)
    args = parser.parse_args()
    result = inspect(args.client_root)
    data = (json.dumps(result,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
    if args.check:
        if OUT.read_bytes() != data:
            raise ValueError('Saved replay evidence differs from the source')
    else:
        OUT.write_bytes(data)
    for row in result['rows']:
        print(row['nativePath'], row['mapBinding']['nativePath'], row['sceneRecordCount'],
              row['firstEventTimeMs'], row['lastEventTimeMs'], row['endOffset'])


if __name__ == '__main__':
    main()
