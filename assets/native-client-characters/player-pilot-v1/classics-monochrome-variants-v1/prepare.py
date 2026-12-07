"""Compile the registered grayscale clothing variants of four original classic roles."""

import argparse
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
TOOL = runpy.run_path(str(HERE.parent / 'classics-zhang-fei-monochrome-v1/prepare.py'))
FIT, IO, STOCK = (TOOL[k] for k in ('FIT', 'IO', 'STOCK'))

ORDINARY = 'classics-native-ordinary-actions-continuation-v1/ordinary-actions-role10-11-live-overlay-v1'
GROUPS = {
    'guan-yu': (1, 10101, {
        'classics-guan-yu-native-robe-motion-v1/guan-robe-live-v1': ('stand', 'walk'),
    }),
    'zhu-bajie': (10, 11001, {
        'classics-zhu-bajie-native-locomotion-v1/zhu-role10-live-overlay-v1': ('stand', 'walk'),
        ORDINARY: ('wait', 'win'),
        'classics-zhu-bajie-native-defeat-trigger-v1/zhu-final-ordinary-live-overlay-v1': ('die', 'lose', 'trigger'),
    }),
    'lu-zhishen': (11, 11101, {
        'classics-lu-zhishen-native-locomotion-v1/lu-role11-live-overlay-v1': ('stand', 'walk'),
        ORDINARY: ('wait', 'win', 'trigger'),
        'classics-lu-zhishen-native-defeat-v1/lu-defeat-live-overlay-v1': ('die', 'lose'),
    }),
    'lin-chong': (15, 11501, {
        'classics-lin-idle-v1/lin-idle-overlay-v1': ('wait',),
        'classics-lin-trigger-v1/lin-trigger-overlay-v1': ('trigger',),
        'classics-lin-victory-v1/lin-victory-overlay-v1': ('win',),
        'classics-lin-defeat-v1/lin-defeat-overlay-v1': ('die', 'cry', 'lose'),
    }),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--verify-client', type=Path)
    parser.add_argument('--base-data', type=Path, default=STOCK)
    parser.add_argument('--overlay', choices=('classics-monochrome-fixture-v1','classics-monochrome-live-v1'),
                        default='classics-monochrome-fixture-v1')
    args = parser.parse_args()
    items, sources = [], []
    for slug, (role_id, cloth_id, authored) in GROUPS.items():
        bindings = {action: HERE.parent / directory / 'manifest.json'
                    for directory, actions in authored.items() for action in actions}
        role_items, role_sources, package_sha, index_sha = TOOL['prepare'](
            args.base_data, args.verify_client, args.check, output=HERE/slug,
            role_id=role_id, cloth_id=cloth_id, bindings=bindings, max_alpha_loss=.035,
        )
        items.extend(role_items)
        sources.extend(role_sources)
        print(f'{slug}: {len(role_items)} native variants, {sum(len(item["frames"]) for item in role_items)} frames')
    folder = HERE / args.overlay
    contract = {
        'schemaVersion': 1,
        'sourceArchiveSha256': 'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7',
        'sourcePackage': {'sha256': package_sha},
        'sourceIndex': {'sha256': index_sha},
        'items': sources,
    }
    record = IO['json_write'](folder / 'source-contract.json', contract, args.check)
    manifest = folder / 'manifest.json'
    IO['json_write'](manifest, {
        'schemaVersion': 1, 'purpose': 'Original classic character grayscale action variants',
        'sourceContract': record, 'items': items,
    }, args.check)
    if args.fixture:
        FIT['UTIL']['fixture'](args.base_data, manifest, contract, args.check)


if __name__ == '__main__':
    main()
