"""Install reviewed native catalog bubbles, travel garments, mounts and crowns."""

import argparse
from pathlib import Path
import runpy


HERE = Path(__file__).resolve().parent
ENGINE = runpy.run_path(str(HERE.parent / 'spring-native-featured-wardrobe-bubbles-release-v1/prepare.py'))
SELECTED = (
    'spring-native-catalog-bubbles-motion-v1/manifest.json',
    'spring-native-featured-garments-travel-v1/overlay/manifest.json',
    'spring-native-featured-ear-automaton-v1/stock-overlay/manifest.json',
    'spring-native-festival-caps-next-v1/overlay/manifest.json',
)
OVERLAY = HERE / 'reviewed-catalog-motion-loose-transaction-v1'
ATTACHMENTS = (
    'spring-native-catalog-backpacks-motion-v1/manifest.json',
    'spring-native-catalog-wing-adornments-motion-v1/manifest.json',
    'spring-native-extended-bubbles-v1/overlay/manifest.json',
)
ATTACHMENT_OVERLAY = HERE / 'reviewed-catalog-attachments-loose-transaction-v1'
WEARABLES = (
    'spring-native-festival-caps-followup-v1/overlay/manifest.json',
    'spring-native-catalog-mouth-motion-v1/manifest.json',
)
WEARABLE_OVERLAY = HERE / 'reviewed-catalog-wearables-loose-transaction-v1'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--client-root', type=Path)
    batches = parser.add_mutually_exclusive_group()
    batches.add_argument('--attachments', action='store_true')
    batches.add_argument('--wearables', action='store_true')
    args = parser.parse_args()
    if args.attachments:
        selected, overlay, totals = ATTACHMENTS, ATTACHMENT_OVERLAY, (100, 2375)
        registry = 'attachment-candidates.json'
    elif args.wearables:
        selected, overlay, totals = WEARABLES, WEARABLE_OVERLAY, (156, 3412)
        registry = 'wearable-candidates.json'
    else:
        selected, overlay, totals = SELECTED, OVERLAY, (313, 1744)
        registry = 'reviewed-candidates.json'
    manifest, receipt, originals = ENGINE['build'](
        args.check, selected=selected, overlay=overlay, expected=totals, client=args.client_root,
        registry_name=registry)
    if args.fixture:
        ENGINE['ENGINE']['fixture'](manifest, receipt, originals, args.check, output=overlay)
    print(f'{totals[0]} reviewed native catalog paths, {totals[1]} occupied frame positions.')


if __name__ == '__main__':
    main()
