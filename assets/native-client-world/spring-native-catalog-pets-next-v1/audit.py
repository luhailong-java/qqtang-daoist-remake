"""Audit fixed native pet type, level, shop, resource and installed-art evidence."""

import argparse
from collections import Counter, defaultdict
from configparser import ConfigParser
from hashlib import sha256
import json
from pathlib import Path
import re
import runpy
from xml.etree import ElementTree
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[3]
SHOP = runpy.run_path(str(ROOT / 'scripts/audit-native-wardrobe-routes.py'))
READER = runpy.run_path(str(ROOT / 'scripts/inspect-reference-dimg.py'))
CATALOG = ROOT / 'references/qqtang-item-data/catalog.json'
PREFIX = 'QQTang-Local/runtime/client-patched/'
RESTORATION = 'QQTang-Local/runtime/patches/pet-resource-restoration.json'
PINS = {
    'config/PetCfg.ini': '2be70df5e4f0878a04fb10c553fe3f34232ddea2cab9721ac9a58e8ac351ab0d',
    'config/DealProp2.xml': '7a85c000673dd0ba50757c72f948bd52ffe398248d1a8a1b6098d464aa3d0d53',
    'config/Commodity.ini': '8a589a1251dd7a32fc32de08f1740ed7195f7945d281d062e91ab90b0d95964b',
    'object/itemCFG.py': '7ed2f6e1a325aa1a147ed32e19fd7e7ea04d4cc835866024f2ba5aa9947cbcf0',
    'QQTSection.dll': '3121d24f1652a57a6ed80791326bdc67ab303fa04c43e0ae5d3413e27d9ebf44',
    'Client.exe': '670af4f24b3db6bac030a61d628cedc8e4522468f4ef4cb88a2239ad6b946f74',
    'res/uiRes/uiSelRoom.pyc': 'ee192f1559429bce3a1cf432df128f22b84ce4d41c5fa12ba89c0d22507f3296',
}
RESTORATION_SHA = '108481e1a905ef776e15a9b6895b683f8b498be4198c94a23eb276a4242f4416'
LOOKUP_OFFSET = 0x34e84
LOOKUP_END = 0x34f13
LOOKUP_SHA = '174d8e6b01e60de579a95dcf61700024398d74aed9eb5a35d31a2a463b61158a'


def digest(raw):
    return sha256(raw).hexdigest()


def audited_inputs(archive):
    result = {name: archive.read(PREFIX + name) for name in PINS}
    if any(digest(raw) != PINS[name] for name, raw in result.items()):
        raise ValueError('Fixed pet consumer inputs differ')
    resolver = result['QQTSection.dll'][LOOKUP_OFFSET:LOOKUP_END]
    room = result['res/uiRes/uiSelRoom.pyc']
    game = result['Client.exe']
    if (digest(resolver) != LOOKUP_SHA or room.find(b'object/pet/pet%d_stand.img') != 65535
        or room.find(b'GetPetResIds') != 66092 or b'unPetTypeId=%d,unshPetLevel=%d' not in game
        or b'object\\%s\\%s%d_%s.img' not in game):
        raise ValueError('Fixed renderer sources no longer match the reviewed evidence')
    return result


def levels(config):
    parser = ConfigParser(interpolation=None)
    parser.read_string('\n'.join(config.decode('gb18030').splitlines()))
    return {int(name[3:]): {int(key[5:]): int(value) for key, value in parser[name].items()
                           if re.fullmatch('level[0-9]+', key)}
            for name in parser.sections() if re.fullmatch(r'pet[0-9]+', name, re.IGNORECASE)}


def matching_shop_cards(inputs, catalog, routes):
    store, _ = SHOP['shop_routes'](inputs['config/Commodity.ini'])
    match_name = defaultdict(set)
    xml = ElementTree.fromstring(inputs['config/DealProp2.xml'].decode('gb18030'))
    for prop in xml.iter('prop'):
        pet_type = prop.get('id')
        if pet_type and pet_type.isdecimal() and int(pet_type) in routes:
            match_name[prop.get('name')].add(int(pet_type))
    goods = inputs['object/itemCFG.py'].decode('gb18030')
    cards = {int(item_id): name for item_id, name in
             re.findall(r"(?m)^\s*([0-9]+):\('petcard',\s*[0-9]+,\s*'([^']+)'", goods)}
    matching = []
    for row in catalog['items']:
        item_id = row['item_id']
        if row['category'] != 'petcard' or item_id not in store:
            continue
        if cards[item_id] != row['name']:
            raise ValueError('Catalog pet card name differs from fixed item definition')
        ids = sorted(match_name.get(row['name'], ()))
        matching.append({'itemId': item_id, 'sourceName': row['name'], 'shopOffers': store[item_id],
                         'sameNameTradePetTypes': ids,
                         'modelLevelsByType': {pet_type: routes[pet_type] for pet_type in ids}})
    return matching


def world_records(archive, routes, installed):
    names = frozenset(archive.namelist())
    pkg = archive.read(PREFIX + 'data/object.pkg')
    by_packed = {entry['path'].replace('\\', '/').casefold(): entry for entry in
                 READER['parse_index'](archive.read(PREFIX + 'data/object.idx'), len(pkg))['entries']}
    restoration_raw = archive.read(RESTORATION)
    if digest(restoration_raw) != RESTORATION_SHA:
        raise ValueError('Fixed pet model restoration record differs')
    restoration = {row['model_id']: row for row in json.loads(restoration_raw)['results']}
    models = sorted({model for type_levels in routes.values() for model in type_levels.values()})
    output = []
    for model in models:
        row = {'modelId': model, 'paths': []}
        for slot in ('stand', 'walk'):
            path = f'object/pet/pet{model}_{slot}.img'
            if path not in restoration[model]['installed'] or PREFIX + path not in names:
                raise ValueError('Fixed pet registry is missing a configured model route')
            raw = archive.read(PREFIX + path)
            payload = {'loose': digest(raw)}
            if path in by_packed:
                packed, _ = READER['unpack_resource'](pkg, by_packed[path])
                payload['packed'] = digest(packed)
            meta, _ = READER['inspect_dimg'](raw, metadata_only=True, reference_only_version65537_suffix=True)
            row['paths'].append({'nativePath': path, 'sourceSha256ByLane': payload, 'sourceFrameCount': meta['frameCount'],
                                 'trailingBytes': meta['trailingByteLength'],
                                 'authoredReadback': installed.get(path)})
        output.append(row)
    return output


def audit(archive_path, readback_path):
    catalog = json.loads(CATALOG.read_bytes())
    readback = readback_path.read_bytes()
    installed = {item['nativePath'].casefold(): item['installedSha256'] for item in json.loads(readback)['resources']}
    with ZipFile(archive_path) as archive:
        inputs = audited_inputs(archive)
        routes = levels(inputs['config/PetCfg.ini'])
        cards = matching_shop_cards(inputs, catalog, routes)
        world = world_records(archive, routes, installed)
    return {
        'schemaVersion': 1,
        'fixedInputs': PINS,
        'modelRestoration': {'member': RESTORATION, 'sha256': RESTORATION_SHA},
        'isolatedReadbackSha256': digest(readback),
        'petResolver': {
            'functionFileOffset': LOOKUP_OFFSET, 'functionEndOffsetExclusive': LOOKUP_END,
            'functionSha256': LOOKUP_SHA, 'roomPathLiteralOffset': 65535, 'roomGetPetResIdsOffset': 66092,
            'lookup': 'Pet<type> section; consult Level<level> then preceding levels until nonzero, using 0 if absent',
            'roomConsumer': 'object/pet/pet%d_stand.img', 'worldActionPaths': ['stand', 'walk'],
        },
        'registeredTypes': routes,
        'listedShopPetCards': cards,
        'registeredModelPaths': world,
        'runtimeOwnershipVerified': False,
        'runtimeVisibilityVerified': False,
    }


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('archive', type=Path)
    cli.add_argument('readback', type=Path)
    cli.add_argument('output', type=Path)
    args = cli.parse_args()
    evidence = audit(args.archive, args.readback)
    args.output.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    models = evidence['registeredModelPaths']
    cards = evidence['listedShopPetCards']
    paths = [item for model in models for item in model['paths']]
    print(f'{len(evidence["registeredTypes"])} configured pet types; {len(models)} models; '
          f'{len(paths)} stand/walk paths; {sum(bool(item["authoredReadback"]) for item in paths)} authored')
    print(f'{len(cards)} petcard-kind sale entries, {sum(bool(row["sameNameTradePetTypes"]) for row in cards)} exact name matches')
    print(Counter((len(row['sourceSha256ByLane']), bool(row['trailingBytes'])) for row in paths))
