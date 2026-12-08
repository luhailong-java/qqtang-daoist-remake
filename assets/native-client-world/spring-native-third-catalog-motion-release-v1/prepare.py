"""Install reviewed native motion for more trails, accessories, entrances and companions."""

import argparse
from pathlib import Path
import runpy


HERE = Path(__file__).resolve().parent
TOOLS = runpy.run_path(str(HERE.parent / 'spring-native-featured-wardrobe-bubbles-release-v1/prepare.py'))
SELECTED = (
    'spring-native-catalog-afterimages-fragments-v1/manifest.json',
    'spring-native-catalog-afterimages-motion-v1/manifest.json',
    'spring-native-catalog-mouth-third-v1/manifest.json',
    'spring-native-catalog-backpacks-placement-v1/manifest.json',
    'spring-native-catalog-wing-adornments-placement-v1/manifest.json',
    'spring-native-catalog-pets-matching-v1/overlay/manifest.json',
    'spring-native-catalog-entrances-next-v1/overlay/manifest.json',
    'spring-native-surroundings-next-v1/overlay/manifest.json',
)
OVERLAY = HERE / 'third-catalog-motion-loose-transaction-v1'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--client-root', type=Path)
    args = parser.parse_args()
    manifest, record, originals = TOOLS['build'](
        args.check, selected=SELECTED, overlay=OVERLAY, expected=(389, 7091), client=args.client_root)
    if args.fixture:
        TOOLS['ENGINE']['fixture'](manifest, record, originals, args.check, output=OVERLAY)
    print('389 catalog resources, 7091 occupied native positions.')


if __name__ == '__main__':
    main()
