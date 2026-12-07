"""Check the frozen exploration role inventory or compare it to the fixed archive."""

import argparse
from collections import Counter
import json
from pathlib import Path
import runpy


HERE = Path(__file__).resolve().parent


def check_inventory(inventory):
    placements, summary = inventory['placements'], inventory['summary']
    keys = [(map_id, npc_id, image_id) for map_id, npc_id, image_id, _ in placements]
    maps, npc_ids, appearance = (set(value) for value in zip(*keys, strict=True))
    if keys != sorted(set(keys)) or any(occurrences < 1 for *_, occurrences in placements):
        raise ValueError('Exploration assignments are duplicated or out of order')
    counts = Counter()
    for map_id, _, _, occurrences in placements:
        counts[map_id] += occurrences
    known = {image for _, _, image, _ in placements}
    roles = [role[0] for role in inventory['roles']]
    if sorted(counts.items()) != [tuple(row) for row in inventory['maps']] or roles != sorted(known):
        raise ValueError('Map or role totals differ from placements')
    derived = (len(maps), sum(counts.values()), len(npc_ids), len(appearance),
               len({(npc, image) for _, npc, image in keys}))
    if derived != tuple(summary[key] for key in ('maps','placements','npcIds','imageIds','distinctNpcImagePairs')):
        raise ValueError('The inventory summary differs from the recorded assignments')
    if any(not row[7] or row[6] > row[5] for row in inventory['resources']):
        raise ValueError('A graphic is missing its decoded native frame proof')
    if Counter(row[2] for row in inventory['resources']) != summary['resourceKinds']:
        raise ValueError('Resource category counts differ')
    identifiers = {(map_id, npc_id): (image_id, copies) for map_id, npc_id, image_id, copies in placements}
    if identifiers.get((1603, 30005)) != (69, 6) or identifiers.get((1606, 30014)) != (85, 1):
        raise ValueError('The two fixed target assignments differ')
    return f'{len(maps)} battlefields, {sum(counts.values())} placements, {len(npc_ids)} NPC IDs, {len(appearance)} image IDs'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--verify-source', action='store_true')
    args = parser.parse_args()
    path = HERE / 'bindings.json'
    source = path.read_bytes()
    if args.verify_source:
        capture = runpy.run_path(str(HERE / 'check.py'))
        if capture['serialize'](capture['capture']()) != source:
            raise ValueError('Fixed archive does not reproduce the frozen inventory')
    print(check_inventory(json.loads(source)))


if __name__ == '__main__':
    main()
