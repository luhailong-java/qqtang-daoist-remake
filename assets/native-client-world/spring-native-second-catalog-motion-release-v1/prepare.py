"""Install reviewed companion, cap, mouth and formal clothing groups as one loose batch."""

import argparse
from pathlib import Path
import runpy


HERE = Path(__file__).resolve().parent
ENGINE = runpy.run_path(str(HERE.parent / 'spring-native-featured-wardrobe-bubbles-release-v1/prepare.py'))
SELECTED = (
    'spring-native-catalog-pets-next-v1/overlay/manifest.json',
    'spring-native-catalog-pets-two-more-v1/overlay/manifest.json',
    'spring-native-festival-caps-third-v1/overlay/manifest.json',
    'spring-native-festival-caps-fourth-v1/overlay/manifest.json',
    'spring-native-catalog-mouth-followup-v1/manifest.json',
    'spring-native-catalog-formal-garments-motion-v1/manifest.json',
)
OVERLAY = HERE / 'second-catalog-motion-loose-transaction-v1'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--client-root', type=Path)
    args = parser.parse_args()
    manifest, receipt, originals = ENGINE['build'](
        args.check, selected=SELECTED, overlay=OVERLAY, expected=(532, 12276), client=args.client_root)
    if args.fixture:
        ENGINE['ENGINE']['fixture'](manifest, receipt, originals, args.check, output=OVERLAY)
    print('532 native companion and wardrobe paths, 12276 occupied frame positions.')


if __name__ == '__main__':
    main()
