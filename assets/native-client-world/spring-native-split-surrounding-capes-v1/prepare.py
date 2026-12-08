"""Use separate native standing and walking banks for the two festival capes."""

import argparse
from pathlib import Path
import runpy

from PIL import Image, ImageOps


HERE = Path(__file__).resolve().parent
BASE = runpy.run_path(str(HERE.parent / 'spring-native-surroundings-next-v1/prepare.py'))
AURAS = runpy.run_path(str(HERE.parent / 'spring-native-festival-aura-turns-v1/prepare.py'))
MASCOTS = runpy.run_path(str(HERE.parent / 'spring-native-festival-caps-mascot-skins-v1/prepare.py'))
IO = BASE['IO']
ITEMS = {4565: 63, 4642: 66}
NIGHT = '98e17f6433455b8ffec69f88c28fb49955cd61108adf3a9825e2fc4ab71069b5'
BROCADE = HERE.parent / 'spring-native-festival-mantle-rides-v1'


def views(check):
    authored = {}
    source = HERE/'night-feather.png'
    if IO['digest'](source.read_bytes()) != NIGHT:
        raise ValueError('Original feather mantle atlas differs')
    with Image.open(source) as image:
        front, north, _, west = MASCOTS['isolate_wide_profile'](image,4642)[0]
    authored[4642] = [ImageOps.mirror(west), north, west, front]
    records = {row['direction']: row for row in IO['read'](BROCADE/'cel-evidence.json')['views'] if row['itemId']==4565}
    embroidered = []
    for heading in ('east','north','south'):
        pin = records[heading]
        with Image.open(MASCOTS['CAP']['checked_path']({key: pin[key] for key in ('file','sha256')})) as source:
            embroidered.append(source.convert('RGBA'))
    east,north,south = embroidered
    authored[4565] = [east,north,ImageOps.mirror(east),south]
    evidence = []
    for item, pictures in authored.items():
        for heading, picture in zip(('east','north','south'),(pictures[0],pictures[1],pictures[3]),strict=True):
            stamp = IO['png_write'](HERE/'views'/str(item)/f'{heading}.png',picture,check)
            evidence.append({'itemId':item,'heading':heading,**stamp})
    IO['json_write'](HERE/'cel-evidence.json', {'nightFeatherGeneration':IO['record'](HERE/'generation.json'),
        'jadeBrocadeGeneration':IO['record'](BROCADE/'generation.json'), 'views':evidence},check)
    return authored


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback', type=Path)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    args = parser.parse_args()
    artwork = views(args.check)
    build = BASE['build']
    build.__globals__.update(HERE=HERE, ITEMS=ITEMS, distinct_views=lambda item,_icon: tuple(enumerate(artwork[item])),
                             local_fit=AURAS['fit_aura'], __doc__=__doc__)
    result = build(args.from_readback,args.check)
    if not result[3]:
        parser.exit(1,'Neither cape passed the original standing and walking placement checks.\n')
    if args.fixture:
        BASE['CAP']['exercise'](*result,args.check)
