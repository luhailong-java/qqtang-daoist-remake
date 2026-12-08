"""Mount three original spirit heads and a jade ritual mask in all native poses."""

import argparse
from pathlib import Path
import runpy

from PIL import Image


HERE = Path(__file__).resolve().parent
MASCOTS = runpy.run_path(str(HERE.parent / 'spring-native-festival-caps-mascot-skins-v1/prepare.py'))
PIPELINE, IO, CAP, FOLLOW, MOUNT = (MASCOTS[key] for key in ('PIPELINE', 'IO', 'CAP', 'FOLLOW', 'MOUNT'))
ITEMS = (1632, 2342, 2471, 1734)
ROW_EDGES = (0, 380, 685, 1047, 1448)
MASTER = 'e873e64b7bd5bb3aa566dd980ca4053ee1cd7eb9defed78bb53d91db8ee0a6f8'


def read_artwork(check, here=HERE, items=ITEMS, master_sha=MASTER, bounds=(1086, 1448), row_edges=ROW_EDGES):
    source = CAP['checked_path']({'file': IO['record'](here/'master.png')['file'], 'sha256': master_sha})
    saved = {}
    with Image.open(source) as master:
        if master.mode != 'RGBA' or master.size != bounds:
            raise ValueError('Original mask atlas dimensions or alpha changed')
        for row, item in enumerate(items):
            top, bottom = row_edges[row:row+2]
            strip = master.crop((0, top, master.width, bottom))
            strip.putalpha(strip.getchannel('A').point(lambda alpha: 0 if alpha < 144 else alpha))
            poses, edges = MASCOTS['isolate_wide_profile'](strip, item)
            entries = []
            for heading, pose, (x0,y0,x1,y1) in zip(('east', 'north', 'south'),
                                                   (poses[0],poses[1],poses[3]), edges, strict=True):
                path = here/'views'/str(item)/f'{heading}.png'
                entries.append({'heading': heading, 'atlasBounds': [x0,y0+top,x1,y1+top],
                                **IO['png_write'](path, pose, check)})
            saved[item] = (poses, entries)
    return saved


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback', type=Path)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    args = parser.parse_args()
    generated = HERE/'generation.json'
    receipt = IO['read'](generated)
    sources = {row['itemId']: {key: row[key] for key in ('file', 'sha256')} for row in receipt['actualInputs']}
    artwork = read_artwork(args.check)

    def same_item_art(item, icon):
        source, refs = FOLLOW['art_records'](icon)
        if source != sources[item] or not receipt['transparentBackgroundRequested']:
            raise ValueError(f'{item}: actual generated input must match the project inventory painting')
        CAP['checked_path'](sources[item])
        poses, views = artwork[item]
        return poses, {'originalInventoryArt': source, 'provenance': refs,
                       'actualGeneration': IO['record'](generated), 'views': views,
                       'independentlyPaintedDirections': ['east', 'north', 'south'],
                       'newImageGeneration': True}

    result = PIPELINE['package'](HERE, ITEMS, {}, same_item_art, MOUNT['register'],
                                 __doc__, args.from_readback, args.check)
    if args.fixture and result[3]:
        CAP['exercise'](*result, args.check)
