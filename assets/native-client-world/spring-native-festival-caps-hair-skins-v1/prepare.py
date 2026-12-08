"""Fit original three-view festival hairstyle heads to registered native frames."""

import argparse
from pathlib import Path
import runpy

from PIL import Image


HERE=Path(__file__).resolve().parent
PORTRAITS=runpy.run_path(str(HERE.parent/'spring-native-festival-caps-skins-v1/prepare.py'))
PIPELINE,IO,CAP,FOLLOW,MOUNT=(PORTRAITS[key] for key in ('PIPELINE','IO','CAP','FOLLOW','MOUNT'))
ITEMS=(1140,1142,1143,1145)
VISUAL_HOLDS={}


def artwork(item,icon):
    source,provenance=FOLLOW['art_records'](icon)
    receipt_path=HERE/str(item)/'master.png.generation.json'
    receipt=IO['read'](receipt_path)
    references=receipt['references']
    if (receipt['provider']!='built-in image_gen' or not receipt['transparentBackgroundRequested']
        or not references or references[0]!=source or len(references)!=len(receipt['actualUploadedReferencePaths'])):
        raise ValueError(f'{item}: generation did not use the matching original painting')
    if len(references)>1:
        layout=IO['record'](HERE/'1140/master.png')
        if references[1:]!=[layout] or item not in (1142,1143):
            raise ValueError(f'{item}: the transparent layout reference differs')
    for record in (*references,receipt['prompt'],receipt['inputs']):
        CAP['checked_path'](record)
    master_path=CAP['checked_path']({name:receipt[name] for name in ('file','sha256')})
    with Image.open(master_path) as master:
        cels,windows=PORTRAITS['isolate_directions'](master,item)
    return cels,{'originalInventoryArt':source,'provenance':provenance,
        'actualGeneration':IO['record'](receipt_path),'independentlyPaintedDirections':['east','north','south'],
        'westConstruction':'Horizontal reflection of the original east master cell',
        'masterWindowsLeftTopRightBottom':windows,'newImageGeneration':True}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback',type=Path)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    options=parser.parse_args()
    result=PIPELINE['package'](HERE,ITEMS,VISUAL_HOLDS,artwork,MOUNT['register'],__doc__,options.from_readback,options.check)
    if options.fixture and result[3]:
        CAP['exercise'](*result,options.check)
