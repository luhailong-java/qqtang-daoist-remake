"""Compile the Reef Conch Guard and Wind Ray Child on the native Role140 layout."""

import argparse
import json
from math import ceil
from pathlib import Path
import runpy

from PIL import ImageOps


HERE = Path(__file__).resolve().parent
LANTERN = HERE.parent / 'spring-native-lotus-lantern-role126-v1'
PIPELINE = runpy.run_path(str(LANTERN / 'prepare.py'))
ADVENTURE, FIT, IO, READER, STOCK, TOOLS, SHARED = (
    PIPELINE[key] for key in ('ADVENTURE', 'FIT', 'IO', 'READER', 'STOCK', 'TOOLS', 'SHARED')
)
DONOR_ROLE = 140
DONOR_CLOTH = 18806
DESIGNS = ((30099, 172, 37201), (30100, 173, 37301))


def ray_walk(cels, direction, phase, tilt):
    cel, evidence = PIPELINE['walk'](cels, direction, phase, tilt)
    if direction in (0, 2):
        # Match profile height across the two source sheets while keeping fins and feet intact.
        profiles = (cels[half][row * 4 + direction][0] for half in ('half1', 'half2') for row in range(3))
        aspect = max(profile.width / profile.height for profile in profiles)
        padding = ceil(cel.height * aspect) - cel.width
        if padding > 0:
            left = padding // 2
            cel = ImageOps.expand(cel, (left, 0, padding - left, 0), fill=0)
        evidence['profileHorizontalPadding'] = padding
    return cel, evidence


def compile_art(check):
    source = json.loads(ADVENTURE['CATALOG'].read_bytes())
    package, _, entries = FIT['package'](STOCK)
    stock = TOOLS['entries_by_path'](entries)
    plans, witnesses = [], []
    for entity, role, cloth in DESIGNS:
        masters = {name: PIPELINE['sheet'](entity, name, check, folder=HERE, reference=LANTERN / f'30079-{name}.png')
                   for name in ('idle', 'half1', 'half2')}
        banks, positions = {}, {}
        walk = ray_walk if entity == 30100 else PIPELINE['walk']
        for action, pose in (('stand', PIPELINE['idle']), ('walk', walk)):
            source_name = f'object/cloth/cloth{DONOR_CLOTH}_{action}.img'
            original, _ = READER.unpack_resource(package, stock[source_name])
            banks[action], positions[action] = SHARED['make_bank'](
                HERE / str(role), f'cloth{cloth}_{action}.img', (action, DONOR_CLOTH),
                original, masters, check, pose, True,
            )
        maps = {str(mid): count for mid, npc, donor, count, _ in source['placements']
                if (npc, donor) == (entity, DONOR_ROLE)}
        plans.append({'npcId': entity, 'sourceImageId': DONOR_ROLE, 'privateImageId': role,
                      'privateCloth': cloth, 'maps': maps, 'frames': banks})
        witnesses.append({'npcId': entity, 'sourceImageId': DONOR_ROLE, 'privateImageId': role,
                          'maps': maps, 'positions': positions})
    manifest = HERE / 'appearance-manifest.json'
    IO['json_write'](manifest, {'nativeAdventureAppearanceVersion': 1, 'appearances': plans}, check)
    IO['json_write'](HERE / 'render-evidence.json', {'schemaVersion': 1, 'render': witnesses}, check)
    banks, _, _, maps, rows = ADVENTURE['load'](manifest)
    print(f'{len(banks)} images, {sum(row["nonemptyPositions"] for row in rows)} visible slots, '
          f'{len(maps)} maps, {sum(sum(role["maps"].values()) for role in plans)} placements')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    compile_art(parser.parse_args().check)
