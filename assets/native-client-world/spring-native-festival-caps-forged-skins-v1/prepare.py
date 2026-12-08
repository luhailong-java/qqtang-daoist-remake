"""Put independently painted ceremonial helmet turns in native stand and walk banks."""

import argparse
from pathlib import Path
import runpy

from PIL import Image


HERE=Path(__file__).resolve().parent
MASCOTS=runpy.run_path(str(HERE.parent/'spring-native-festival-caps-mascot-skins-v1/prepare.py'))
PIPELINE,IO,CAP,FOLLOW,MOUNT,LAYOUT=(MASCOTS[key] for key in ('PIPELINE','IO','CAP','FOLLOW','MOUNT','LAYOUT'))
ITEMS=(438,2344,2881,2980,4183,4242)
VISUAL_HOLDS={}


def artwork(item,icon):
    own,origins=FOLLOW['art_records'](icon)
    path=HERE/str(item)/'master.png.generation.json'
    receipt=IO['read'](path)
    references=[own,IO['record'](LAYOUT)]
    if (receipt['references']!=references or len(receipt['actualUploadedReferencePaths'])!=2
        or receipt['provider']!='built-in image_gen' or not receipt['transparentBackgroundRequested']):
        raise ValueError(f'{item}: exact item art or verified layout reference missing from the generation')
    for file in (*references,receipt['prompt'],receipt['inputs']):
        CAP['checked_path'](file)
    source=CAP['checked_path']({key:receipt[key] for key in ('file','sha256')})
    with Image.open(source) as mother:
        cels,windows=MASCOTS['isolate_wide_profile'](mother,item)
    return cels,{'originalInventoryArt':own,'provenance':origins,
        'actualGeneration':IO['record'](path),'newImageGeneration':True,
        'independentlyPaintedDirections':['east','north','south'],
        'westConstruction':'Native horizontal reflection of the independently painted east cell',
        'masterWindowsLeftTopRightBottom':windows}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback',type=Path)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    flags=parser.parse_args()
    result=PIPELINE['package'](HERE,ITEMS,VISUAL_HOLDS,artwork,MOUNT['register'],__doc__,flags.from_readback,flags.check)
    if flags.fixture and result[3]:
        CAP['exercise'](*result,flags.check)
