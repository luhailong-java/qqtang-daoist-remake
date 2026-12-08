"""Bind the original dragon guard wardrobe paintings to native stand and walk rows."""

import argparse
from pathlib import Path
import runpy


HERE = Path(__file__).resolve().parent
REFIT = runpy.run_path(str(HERE.parent / 'spring-native-catalog-band-fitted-apparel-v1/prepare.py'))
BASE, GARMENT = REFIT['BASE'], REFIT['GARMENT']
ROOT, IO = BASE['ROOT'], BASE['IO']
SOURCE = ROOT / 'assets/items/clothing-adornments/dragon-guard-a'
INVENTORY = ROOT / 'assets/native-client-ui/inventory-v1/manifest.json'


def inventory_sources():
    chosen = set(map(int, IO['read'](HERE / 'selection.json')['items']))
    generated = IO['record'](SOURCE / 'dragon-guard-a-v1.png.generation.json')
    original_icons = []
    for row in IO['read'](INVENTORY)['items']:
        if row['itemId'] not in chosen:
            continue
        painting = row['derivedFrom']
        provenance = ROOT / (painting['file'] + '.provenance.json')
        if provenance.parent != SOURCE or IO['record'](ROOT / painting['file']) != painting:
            raise ValueError(f"{row['itemId']}: dragon guard painting identity differs")
        original_icons.append({**row, 'frames': [{'derivedFrom': {
            'paintedCell': painting, 'provenance': IO['record'](provenance), 'generationRecord': generated,
        }}]})
    if len(original_icons) != len(chosen):
        raise ValueError('Some selected dragon guard icons are missing')
    return original_icons


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback', type=Path)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    args = parser.parse_args()
    GARMENT['slot_art'].__globals__['registered'] = REFIT['project']
    output = BASE['build'](args.check, True, True, args.from_readback, regions=True,
                           custom=HERE, original_icons=inventory_sources())
    if args.fixture:
        BASE['WORLD']['exercise'](*output, args.check)


if __name__ == '__main__':
    main()
