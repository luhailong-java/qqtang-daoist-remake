"""Register original Liu Bei and Sun Erniang game actions in color and grayscale."""

import argparse
import math
from pathlib import Path
import runpy

from PIL import Image, ImageOps


HERE = Path(__file__).resolve().parent
BASE = runpy.run_path(str(HERE.parent / 'classics-sun-zhao-native-wait-v1/prepare.py'))
SOURCE, IO, READER, FIXTURE = (BASE[key] for key in ('SOURCE', 'IO', 'READER', 'FIXTURE'))
INDEXED = BASE['DEF']['indexed']
SLUG = 'liu-bei-sun-erniang-wait-trigger'
LIU_TRIGGER = (0, 0, 1, 2, 3, 0, 4, 0, 5, 0, 6, 0, 5, 0, 7, 0, 5, 0, 5, 8, 9, 10, 11)
DESIGNS = {
    (13, 'wait'): ('liu-bei', (3, 2),
                   (0, 1, 0, 1, 2, 3, 4, 5, 4, 5), (0, 1, 0, 1, 1, 2, 3, 4, 3, 4)),
    (13, 'trigger'): ('liu-bei', (4, 3), LIU_TRIGGER, LIU_TRIGGER),
    (14, 'wait'): ('sun-er-niang', (3, 2),
                   (0, 1, 2, 3, 4, 3, 4), (0, 1, 2, 3, 4, 3, 4)),
    (14, 'trigger'): ('sun-er-niang', (4, 3),
                      (0, 0, 1, 2, 3, 4, 4, 0, 5, 0, 6, 0, 7, 0, 6, 0, 5, 0, 5, 8, 9, 10, 11),
                      (0, 0, 1, 2, 3, 4, 4, 0, 5, 0, 6, 0, 5, 0, 6, 0, 5, 0, 5, 7, 8, 9, 10)),
}
# Liu Bei's grayscale window raises the actor at position 19 and returns him
# to the ground from position 20. Align the hop and the next two poses to it.
LIU_GRAY_TRIGGER_CELS = (0, 1, 2, 3, 4, 5, 6, 7, 9, 10, 11, 8)
ROW_EDGES = {}
CEL_ORDER = {}


def guarded_cels(identity, action, grid, count):
    cels, provenance = BASE['load_cels'](identity, action, grid, count, HERE, ROW_EDGES, CEL_ORDER)
    guarded = []
    for image, slot in cels:
        original_width = image.width
        if identity == 'sun-er-niang' and action == 'trigger':
            # Her crouch has a broad head scarf. Narrow the broadest cels
            # slightly so the 31-pixel window can keep the scarf and both boots.
            width = min(original_width, round(image.height * 0.69))
            image = image.convert('RGBa').resize((width, image.height), Image.Resampling.LANCZOS).convert('RGBA')
        guard = math.ceil(image.width / 25) + 2
        # The shared register tolerates two pixels of horizontal overscan. A
        # transparent guard keeps both sword fittings and the teapot in-frame.
        padded = ImageOps.expand(image, border=(guard, 0, guard, 0), fill=(0, 0, 0, 0))
        guarded.append((padded, {**slot, 'sourceWidthFit': [original_width, image.width],
                                 'transparentSideGuard': guard}))
    return guarded, provenance


def build(base, client, check):
    stock = INDEXED(SOURCE)
    target = stock if base == SOURCE else INDEXED(base)
    if not target[0].startswith(stock[0]):
        raise ValueError('The application base lacks the fixed native package prefix')
    paths = BASE['routes'](stock[2], client, DESIGNS)
    items, proofs, evidence = [], [], []
    for (role, action), (identity, grid, color_order, gray_order) in DESIGNS.items():
        artwork = guarded_cels(identity, action, grid, max(color_order) + 1)
        for gray, aliases in ((False, color_order), (True, gray_order)):
            route = paths[role, action, gray]
            donor_positions = color_order
            if gray and (role, action) == (13, 'trigger'):
                donor_positions = tuple(LIU_GRAY_TRIGGER_CELS[phase] for phase in aliases)
            item, proof = BASE['render'](
                artwork, stock, target, route, aliases, donor_positions, gray, check, HERE)
            items.append(item)
            proofs.append(proof)
            evidence.append({**route, 'grayscale': gray, 'nativeAliases': aliases,
                             'distinctNativePhases': max(aliases) + 1,
                             'sourceArtworkPhases': [frame['registration']['colorPhase'] for frame in item['frames']]})
    output = HERE / (f'{SLUG}-stock-v1' if base == SOURCE else f'{SLUG}-overlay-v1')
    contract = {'schemaVersion': 1, 'sourceArchiveSha256': READER.ARCHIVE_SHA256,
                'sourcePackage': {'sha256': IO['digest'](target[0])},
                'sourceIndex': {'sha256': IO['digest'](target[1])}, 'items': proofs}
    manifest = output / 'manifest.json'
    IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': __doc__, 'items': items,
                               'sourceContract': IO['json_write'](output / 'source-contract.json', contract, check),
                               'route': IO['json_write'](HERE / 'routing-evidence.json', {'items': evidence}, check),
                               'nativeRuntimeVerified': False}, check)
    return manifest, contract, sum(len(item['frames']) for item in items)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--base-data', type=Path, default=SOURCE)
    parser.add_argument('--client-root', type=Path)
    args = parser.parse_args()
    base = args.base_data.resolve(strict=True)
    manifest, contract, frames = build(base, args.client_root, args.check)
    if args.fixture:
        FIXTURE['fixture'](base, manifest, contract, args.check)
    print(f'{len(contract["items"])} native banks, {frames} occupied positions')


if __name__ == '__main__':
    main()
