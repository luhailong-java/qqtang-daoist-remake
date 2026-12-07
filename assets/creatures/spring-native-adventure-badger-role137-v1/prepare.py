"""Replace the dedicated herb-badger graphic banks with original animation."""

import argparse
import json
from pathlib import Path
import runpy


HERE = Path(__file__).resolve().parent
ANIMATION = HERE.parent / 'spring-native-adventure-trio-role79-114-v1'
WORK = runpy.run_path(str(ANIMATION / 'prepare.py'))
ADVENTURE, FIT, IO, NATIVE, READER, STOCK, TOOLS, require = (
    WORK[key] for key in ('ADVENTURE', 'FIT', 'IO', 'NATIVE', 'READER', 'STOCK', 'TOOLS', 'require')
)
OVERLAY = runpy.run_path(str(HERE.parent / 'spring-native-lingzhi-elder-role68-v1' / 'prepare.py'))['overlay']
NPC = 30108
ROLE = 137
SOURCE = {
    'stand': ('a2351a5b1a71d5259dfbac506a3de9c0dc851b14a134103600dd583ebf806bce', (100, 100, 1, 6), {3: 0}),
    'walk': ('0b3c9b90d4e50c7141de306c08a8a2a5865116ef31d1657ab5695307bb0d656e',
             (104, 104, 4, 24), {3: 0, 9: 6, 15: 12, 21: 18}),
}


def prepare(check):
    audit = json.loads(ADVENTURE['CATALOG'].read_bytes())
    placements = [row for row in audit['placements'] if row[1]==NPC or row[2]==ROLE]
    require(placements == [[1648, NPC, ROLE, 2, 0]], 'Herb-badger role or placements changed.')
    routes = {row['nativePath']: row for row in audit['resources'] if ROLE in row['roles']}
    require(set(routes) == {f'object/cloth/cloth18803_{action}.img' for action in SOURCE}
            and all(row['roles'] == [ROLE] and not row['otherIniRoles'] for row in routes.values()),
            'Herb-badger banks are no longer exclusive to the confirmed placement.')
    package, _, rows = FIT['package'](STOCK)
    stock = TOOLS['entries_by_path'](rows)
    sheets = {
        name: WORK['ADAPTER']['sheet'](NPC, name, check, folder=HERE, grid=grid,
                                       reference=ANIMATION / f'30066-{name}.png')
        for name, grid in (('idle', (3, 2)), ('walk', (6, 3)))
    }
    items, sources, rendered = [], [], {}
    for action, (sha256, shape, aliases) in SOURCE.items():
        file = f'cloth18803_{action}.img'
        path = f'object/cloth/{file}'
        entry = stock[path]
        donor, compressed_sha = READER.unpack_resource(package, entry)
        result, rendered[action] = WORK['compile_bank'](
            HERE / 'native', file, action, donor, sheets, check,
            donor_hash=sha256, donor_shape=shape, duplicate_from=aliases,
        )
        native = {'nativePath': path, 'sourceSha256': sha256, 'sourcePacked': True, 'sourceLoose': False}
        items.append({**native, **result})
        metadata, _ = NATIVE['inspect_native'](donor, metadata_only=True)
        sources.append({**native, 'sourcePackageEntry': entry, 'sourceCompressedSha256': compressed_sha,
                        'metadata': metadata})
    IO['json_write'](HERE / 'manifest.json', {'schemaVersion': 1, 'npcId': NPC, 'role': ROLE, 'items': items}, check)
    IO['json_write'](HERE / 'render-evidence.json', {'schemaVersion': 1, 'placements': placements,
                                                  'banks': rendered}, check)
    print(f'{len(items)} paths and {sum(len(bank["frames"]) for bank in items)} native positions.')
    return items, sources


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--base-data', type=Path, default=STOCK)
    parser.add_argument('--overlay', choices=('herb-badger-fixture-v1', 'herb-badger-live-v1'),
                        default='herb-badger-fixture-v1')
    parser.add_argument('--fixture', action='store_true')
    args = parser.parse_args()
    items, sources = prepare(args.check)
    manifest, contract = OVERLAY(args.base_data, HERE / args.overlay, items, sources, args.check,
                                 purpose='Original Herb Badger NPC30108')
    if args.fixture:
        FIT['UTIL']['fixture'](args.base_data, manifest, contract, args.check)
