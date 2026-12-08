"""Compare registered shop and adventure wardrobe graphics with an installation readback."""

import argparse
from collections import Counter, defaultdict
from configparser import ConfigParser
from hashlib import file_digest, sha256
import json
from pathlib import Path
import re
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / 'references/qqtang-item-data/catalog.json'
SHOP = 'QQTang-Local/runtime/client-patched/config/Commodity.ini'
ADVENTURE = 'QQTang-Local/configs/adventure-rules.json'
WEARABLES = ('thadorn', 'npack', 'fpack', 'mouth', 'ear', 'cladorn', 'cap')
MOTION = ('bomb', 'footprint', 'huanying', 'enter')


def shop_routes(raw):
    config = ConfigParser(interpolation=None)
    config.read_string('\n'.join(raw.decode('gb18030').splitlines()))
    offers = defaultdict(list)
    featured = {}
    for section in config:
        row = config[section]
        if re.fullmatch(r'COMMODITY\.\d+', section, re.IGNORECASE):
            for key, value in row.items():
                if re.fullmatch(r'item\.\d+\.id', key) and value.isdecimal():
                    offers[int(value)].append({
                        'offerId': row.getint('commodityid'),
                        'dateLimit': row.getint('saledatelimit'),
                        'attribute': row.getint('attribute'),
                    })
        elif re.fullmatch(r'comment\.\d+', section, re.IGNORECASE):
            featured[section] = [int(item) for key, value in row.items() if key.startswith('item.')
                                 for item in value.split(',') if item.strip().isdecimal()]
    if len(offers) == 0 or len(featured) != config.getint('comment', 'count'):
        raise ValueError('Shop offer or featured section parsing is incomplete')
    return offers, featured


def adventure_drops(raw):
    pools = json.loads(raw)['npc_drop_pools']
    drops = defaultdict(list)
    for pool in pools:
        if not pool['enabled']:
            continue
        for lane in ('normal_items', 'boss_items'):
            for reward in pool.get(lane, []):
                drops[reward['item_id']].append({'pool': pool['id'], 'lane': lane})
    return drops


def world_paths(row):
    return [path for path in row['installed_files'] if path.casefold().startswith('object/')
            and path.casefold().endswith('.img')]


def audit(archive_path, readback_path):
    catalog = json.loads(CATALOG.read_bytes())
    with archive_path.open('rb') as source:
        if file_digest(source, 'sha256').hexdigest() != catalog['sourceArchiveSha256']:
            raise ValueError('Native input archive does not match the fixed item catalog')
    with ZipFile(archive_path) as archive:
        shop = archive.read(SHOP)
        adventure = archive.read(ADVENTURE)
    offers, featured = shop_routes(shop)
    drops = adventure_drops(adventure)
    verification = readback_path.read_bytes()
    readback = json.loads(verification)
    resources = {item['nativePath'].casefold() for item in readback['resources']}
    stock = {item['item_id']: item for item in catalog['items']}
    rows = {}

    def report(item_id):
        if item_id not in rows:
            item = stock[item_id]
            paths = world_paths(item)
            absent = [path for path in paths if path.casefold() not in resources]
            rows[item_id] = {'itemId': item_id, 'category': item['category'], 'resourceId': item['resource_id'],
                             'worldPaths': paths, 'missingWorldPaths': absent}
        return rows[item_id]

    available = [report(item_id) for item_id in offers
                 if item_id in stock and stock[item_id]['category'] in WEARABLES and world_paths(stock[item_id])]
    motion = {category: [report(item_id) for item_id in offers
                         if item_id in stock and stock[item_id]['category'] == category and world_paths(stock[item_id])]
              for category in MOTION}
    acquired = [dict(report(item_id), dropSources=sources) for item_id, sources in drops.items()
                if item_id in stock and stock[item_id]['category'] in WEARABLES and world_paths(stock[item_id])]
    highlighted = {section: [report(item_id) for item_id in ids if item_id in stock and world_paths(stock[item_id])]
                   for section, ids in featured.items()}
    totals = Counter(row['category'] for row in available)
    finished = Counter(row['category'] for row in available if not row['missingWorldPaths'])
    return {
        'schemaVersion': 1,
        'source': {SHOP: sha256(shop).hexdigest(), ADVENTURE: sha256(adventure).hexdigest()},
        'readbackSha256': sha256(verification).hexdigest(),
        'nativeResources': readback['nativeResources'],
        'shopWearableCoverage': {category: {'registered': totals[category], 'allWorldPathsReadBack': finished[category]}
                                 for category in WEARABLES},
        'shopWearables': available,
        'shopMotionCoverage': {category: {'registered': len(entries),
                                          'allWorldPathsReadBack': sum(not row['missingWorldPaths'] for row in entries)}
                               for category, entries in motion.items()},
        'shopMotionItems': motion,
        'featuredWorldItems': highlighted,
        'adventureDropWearables': acquired,
        'runtimeVisibilityVerified': False,
    }


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path)
    parser.add_argument('readback', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    result = audit(args.archive, args.readback)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    for category, row in result['shopWearableCoverage'].items():
        print(f'{category}: {row["allWorldPathsReadBack"]}/{row["registered"]}')
    for category, row in result['shopMotionCoverage'].items():
        print(f'{category}: {row["allWorldPathsReadBack"]}/{row["registered"]}')
    for section, rows in result['featuredWorldItems'].items():
        print(f'{section}: {sum(not row["missingWorldPaths"] for row in rows)}/{len(rows)}')
