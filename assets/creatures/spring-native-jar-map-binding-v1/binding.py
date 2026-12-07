"""Build a map-local appearance binding using the native map data format."""

from configparser import ConfigParser
from hashlib import file_digest, sha256
import json
from pathlib import Path
import re
import runpy
from xml.etree import ElementTree
from zipfile import ZipFile
import zlib


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ARCHIVE = ROOT / '.artifacts/reference-inputs/QQTang-Local-v1.3.4.zip'
ARCHIVE_SHA = 'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7'
SOURCE = 'https://github.com/Fireblossom/qqtang/blob/a407bd3660f2eebc383abc9ff9de7fd9705a1d3f/internal/game/mapdata/adventure_data.go'
PREFIX = 'QQTang-Local/runtime/client-patched/'
MAP = 'config/battlefield_map1603.dat'
MAP_SHA = 'b8a3cc5f8cf879e95c32f2ba79f6ff27a90e0f3cf887dfffcd090cccd98d705e'
SOURCE_ROLE, PRIVATE_ROLE, SOURCE_CLOTH, PRIVATE_CLOTH = 69, 86, 16901, 28601
NPC_ID = 30005
ROLE = f'object/player/player{PRIVATE_ROLE}.ini'
ACTIONS = ('stand', 'walk', 'die')
PRIVATE_PATHS = tuple(f'object/cloth/cloth{PRIVATE_CLOTH}_{action}.img' for action in ACTIONS)
STOCK_ROLE = f'object/player/player{SOURCE_ROLE}.ini'
ROLE_PATHS = ROLE, ROLE.removesuffix('.ini') + '.cfg'
ART = ROOT / 'assets/creatures/spring-native-jar-cloth-motion-v1'
ROUTE = ROOT / 'assets/creatures/spring-native-npc-world-route-audit-v1/prepare.py'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(payload):
    return sha256(payload).hexdigest()


def decode(raw, size):
    require(0 < size < 100_000 and 2 < len(raw) < 100_000, 'Unexpected map data extent')
    recovered = bytearray(raw)
    recovered[-1] ^= recovered[0]
    for index in range(len(raw) - 2, -1, -1):
        recovered[index] ^= recovered[index + 1]
    decompressor = zlib.decompressobj()
    xml = decompressor.decompress(recovered, size + 2)
    require(len(xml) >= size and xml[size:] in (b'', b'\n') and decompressor.eof
            and not decompressor.unused_data and not decompressor.unconsumed_tail,
            'Native map data does not match its exact declared XML length')
    return xml[:size]


def encode(xml):
    compressed = zlib.compress(xml, level=9)
    packed = bytearray(left ^ right for left, right in zip(compressed, compressed[1:]))
    packed.append(compressed[-1] ^ packed[0])
    require(decode(packed, len(xml)) == xml, 'Map data did not survive a complete round trip')
    return bytes(packed)


def rows(raw):
    text = raw.rstrip(b'\0').decode('gbk')
    require(not re.search(r'<!DOCTYPE|<!ENTITY', text, re.I), 'Expected standalone map XML')
    root = ElementTree.fromstring(text)
    return [(int(row.attrib['NPCID']), int(row.attrib['ImageID']))
            for block in root.iter('NPCInfo') for row in block.iter()
            if 'NPCID' in row.attrib and 'ImageID' in row.attrib]


def map_patch(source):
    """Replace only the six equal-width ImageID attributes for the target entity."""
    require(digest(source) == MAP_SHA, 'Map 1603 source differs from the fixed release')
    xml = decode(source, 14_433)
    target_rows = [role for npc, role in rows(xml) if npc == NPC_ID]
    require(target_rows == [SOURCE_ROLE] * 6, 'Target NPC rows do not match the confirmed source')
    tag = re.compile(rb'<[\w:.-]+\s+[^<>]*\bNPCID="30005"[^<>]*>')
    swapped = []
    for match in tag.finditer(xml):
        attrs = list(re.finditer(rb'\bImageID="(69)"', match.group()))
        require(len(attrs) == 1, 'Target ImageID attribute differs')
        swapped.append(match.start() + attrs[0].start(1))
    require(len(swapped) == len(target_rows), 'Target ImageID attributes are incomplete')
    modified = bytearray(xml)
    for pos in swapped:
        modified[pos:pos+2] = b'86'
    require(rows(modified) == [(npc, PRIVATE_ROLE if npc == NPC_ID else role) for npc, role in rows(xml)],
            'Unrelated NPC appearance or identity changed')
    require(sum(a != b for a, b in zip(xml, modified, strict=True)) == 12,
            'Map edit is outside the six two-byte attributes')
    restored = modified.copy()
    for pos in swapped:
        restored[pos:pos+2] = b'69'
    require(restored == xml, 'Restoring six ImageID tokens did not exactly restore the map')
    return encode(bytes(modified)), swapped


def canonical_role(source):
    require(source.count(b'=16901') == 8, 'Shared role no longer has exactly eight cloth bindings')
    target = source.replace(b'=16901', b'=28601')
    result = ConfigParser()
    result.read_string(target.decode('ascii'))
    require({(section, name, value) for section in result for name, value in result[section].items()}
            == {(action, 'cloth', '28601') for action in ('walk', 'stand', 'trigger', 'die', 'win', 'cry', 'lose', 'wait')},
            'Unexpected private role configuration keys')
    return target


def read_fixed():
    with ARCHIVE.open('rb') as stream:
        require(file_digest(stream, 'sha256').hexdigest() == ARCHIVE_SHA, 'The fixed reference archive differs')
    checks = runpy.run_path(str(ROUTE))
    reader = runpy.run_path(str(ROOT / 'scripts/inspect-reference-dimg.py'))
    with ZipFile(ARCHIVE) as archive:
        exe = archive.read(PREFIX + 'Client.exe')
        checks['verify_client'](exe, checks['report']())
        config = ConfigParser()
        config.read_string(archive.read(PREFIX + 'config/GameCFG.ini').decode('gbk'))
        packages = reader['parse_index'](archive.read(PREFIX + 'data/object.idx'),
                                         archive.getinfo(PREFIX + 'data/object.pkg').file_size)['entries']
        active = {entry['path'].replace('\\', '/').casefold() for entry in packages}
        active.update(name[len(PREFIX):].casefold() for name in archive.namelist() if name.startswith(PREFIX))
        require(not (active & set((*ROLE_PATHS, *PRIVATE_PATHS))), 'Private role or art collides in the fixed release')
        pve_uses = []
        for name in sorted(active):
            match = re.fullmatch(r'config/battlefield_map(\d+)\.dat', name)
            if match:
                section = name.split('/')[-1].removesuffix('.dat')
                encoded = archive.read(PREFIX + name)
                for npc, role in rows(decode(encoded, config.getint(section, 'mapCfgSize'))):
                    pve_uses.append((int(match[1]), npc, role))
        require(len(pve_uses) == 467 and not any(role == PRIVATE_ROLE for _, _, role in pve_uses),
                'The fixed battlefield inventory differs or references the private appearance')
        original = archive.read(PREFIX + MAP)
        source_role = archive.read(PREFIX + STOCK_ROLE)
        return original, source_role, [row for row in pve_uses if row[2] == SOURCE_ROLE]


def frozen_evidence():
    source, shared, consumers = read_fixed()
    replacement, offsets = map_patch(source)
    role = canonical_role(shared)
    return role, {
        'schemaVersion': 1, 'mapId': 1603, 'npcId': NPC_ID, 'sourceImageId': SOURCE_ROLE,
        'privateImageId': PRIVATE_ROLE, 'privateClothBank': PRIVATE_CLOTH, 'targetCount': len(offsets),
        'gameCfgSize': 14_433, 'originalMapSha256': MAP_SHA, 'authoredBindingSha256': digest(replacement),
        'decodedImageIdTokenOffsets': offsets, 'priorRoleConsumers': [list(row) for row in consumers],
        'stockRoleSha256': digest(shared), 'authoredRoleSha256': digest(role), 'mapFormatEvidence': SOURCE,
        'nativeFramePaths': list(PRIVATE_PATHS), 'nativeRuntimeVerified': False, 'userVisualAccepted': False,
    }
