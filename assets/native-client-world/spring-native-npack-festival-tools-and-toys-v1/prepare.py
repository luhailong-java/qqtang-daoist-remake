"""Install original festival tools and toys in their native back-attachment banks."""

import argparse
from pathlib import Path
import runpy


HERE = Path(__file__).resolve().parent
RITUAL = runpy.run_path(str(HERE.parent/'spring-native-npack-ritual-polearms-and-charms-v1/prepare.py'))
ITEMS = (2521,2647,3939)
ROWS = {2521:('a',0),2647:('a',1),3939:('a',3)}
PALETTES = {2521:((163,177,168),(231,222,191)), 2647:((31,161,162),(197,237,120))}


def separate(strip, item):
    alpha = strip.getchannel('A')
    low,high = alpha.getextrema()
    if low == 0 and 252 <= high < 255:
        strip = strip.copy()
        strip.putalpha(alpha.point(lambda value: 255 if value>=high else value))
    return RITUAL['SPLIT'](strip,item)


def build(snapshot, check):
    implementation = RITUAL['build']
    implementation.__globals__.update(HERE=HERE,ITEMS=ITEMS,GROUPS=ROWS,
                                      SWEEP_PALETTES=PALETTES,split_row=separate,__doc__=__doc__)
    return implementation(snapshot,check)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback',type=Path)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    args = parser.parse_args()
    output = build(args.from_readback,args.check)
    if not output[3]:
        raise SystemExit('No verified festival tool or toy was written')
    if args.fixture:
        RITUAL['BASE']['WORLD']['exercise'](*output,args.check)
