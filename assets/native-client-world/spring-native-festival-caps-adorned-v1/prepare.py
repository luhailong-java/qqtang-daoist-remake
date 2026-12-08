"""Draw side and rear mounts from the exact original festive headwear artwork."""

import argparse
from pathlib import Path
import runpy

from PIL import Image, ImageOps


HERE=Path(__file__).resolve().parent
PIPELINE=runpy.run_path(str(HERE.parent/'spring-native-festival-caps-attachment-v1/pipeline.py'))
PROFILE=PIPELINE['PROFILE']
ADJUST,CLEARANCE,FOLLOW,CAP,MOUNT=(PROFILE[key] for key in ('ADJUST','CLEARANCE','FOLLOW','CAP','MOUNT'))
ITEMS=(2481,2882,2884,2885,3630,3859,3914,3949,4103,4184,4245,4281,4346,4420)
VISUAL_HOLDS={}


def mounted(source,parts):
    return PROFILE['finished'](source,parts)


def round_piece(source,sample,area):
    return MOUNT['painted_cell'](source,sample,area)


def replace_feature(source,sample,area):
    element=round_piece(source,sample,area)
    base=source.copy()
    base.alpha_composite(element)
    base.putalpha(source.getchannel('A'))
    return base


def back_panel(source,texture,outline,fittings):
    return PROFILE['back_panel'](source,texture,outline,fittings)


def aviator(source):
    near=back_panel(source,(29,11,43,24),(8,2,96,85),[
        ((0,32,25,100),(1,35,36,100),False),((70,54,97,100),(81,61,100,100),True)])
    lens=round_piece(source,(17,16,45,46),(24,16,70,53))
    geometry=Image.new('RGBA',source.size)
    geometry.alpha_composite(near,(7,0))
    geometry.alpha_composite(lens)
    rear=back_panel(source,(42,3,60,12),(5,0,95,89),[
        ((0,43,26,100),(1,39,28,100),True),((75,41,100,100),(72,39,99,100),True)])
    return ADJUST['trim'](geometry),rear,'Connected leather cheek guard, one side lens, and separate leather nape'


def plush_duck(source,item):
    if item==2882:
        shell=(26,20,42,29)
        front=source
        profile=mounted(source,[((0,0,70,98),(0,0,83,98),False),((34,49,84,75),(34,48,100,79),False)])
        ornaments=[((39,0,86,27),(43,0,93,39),True)]
    else:
        shell=(52,20,68,33)
        front=source
        profile=CAP['frontal_to_side'](ImageOps.mirror(source),item)
        ornaments=[((66,0,100,30),(68,0,100,35),True)]
    rear=back_panel(source,shell,(3,12,97,100),ornaments)
    return profile,rear,front,'Own bill and head ornament in profile, with plumage replacing the facial panel at the back'


def rounded_hood(source,item):
    if item==2884:
        sample=(33,34,51,47)
        width=(5,18,95,99)
        trim=[((0,0,48,43),(1,0,48,62),False),((71,21,100,47),(69,25,100,56),True)]
    elif item==3630:
        sample=(37,25,49,40)
        width=(5,15,95,100)
        trim=[((0,0,31,44),(0,0,34,46),True),((69,0,100,44),(66,0,100,46),True)]
    elif item==4103:
        sample=(29,14,39,19)
        width=(6,10,94,100)
        trim=[((1,0,29,29),(1,0,28,40),True),((71,0,99,29),(72,0,99,40),True),
              ((0,32,20,62),(0,29,26,74),False),((80,32,100,62),(74,29,100,74),False)]
    elif item==4346:
        sample=(28,26,39,35)
        width=(6,9,94,96)
        trim=[((33,0,70,22),(30,0,70,31),True),((2,33,23,73),(0,31,27,79),True),
              ((77,33,98,73),(73,31,100,79),True)]
    else:
        sample=(41,7,54,16)
        width=(6,12,94,98)
        trim=[((33,0,70,20),(30,0,70,33),True),((0,52,17,72),(0,31,18,72),True),
              ((83,52,100,72),(82,31,100,72),True)]
    side=CAP['frontal_to_side'](source,item)
    rear=back_panel(source,sample,width,trim)
    return side,rear,source,'Side shares the plush front curvature and keeps the original ornament attached to a separate rear panel'


def feather_crown(source,item):
    side=mounted(source,[((0,0,66,100),(0,0,91,100),False),((67,15,99,76),(66,23,100,85),True)])
    sample=(32,34,43,49) if item==4184 else (36,25,45,43)
    rear=back_panel(source,sample,(7,10,93,98),[
        ((0,4,34,91),(0,7,37,94),True),((66,4,100,91),(63,7,100,94),True),
        ((36,0,63,36),(36,0,64,44),True)])
    return side,rear,source,'Crest and wing plates turn onto a solid metal rear without the eye recesses'


def decorated_round(source,item):
    side=CAP['frontal_to_side'](source,item)
    if item==2885:
        rear=back_panel(source,(34,42,49,49),(2,20,98,89),[
            ((0,0,100,37),(0,0,100,49),True),((2,52,14,64),(0,46,16,64),False),
            ((86,51,99,65),(84,46,100,65),False),((0,75,100,100),(0,74,100,100),True)])
    elif item==3859:
        rear=replace_feature(source,(29,27,50,40),(13,42,87,96))
    elif item==3914:
        rear=replace_feature(source,(30,15,54,28),(13,28,91,94))
    else:
        side=replace_feature(source,(26,35,42,50),(70,0,100,42))
        side=CAP['frontal_to_side'](side,item)
        rear=replace_feature(source,(37,40,49,49),(9,8,92,87))
    return side,rear,source,'Own silhouette, trim and ornaments retained while the far-facing panel has no facial marks'


def artwork(item,icon):
    views,evidence=FOLLOW['cap_art'](item,icon)
    front=CLEARANCE['prepared_source'](views[3])
    if item==2481:
        side,rear,method=aviator(front)
    elif item in (2882,4281):
        side,rear,front,method=plush_duck(front,item)
    elif item in (2884,3630,4103,4346,4420):
        side,rear,front,method=rounded_hood(front,item)
    elif item in (4184,4245):
        side,rear,front,method=feather_crown(front,item)
    else:
        side,rear,front,method=decorated_round(front,item)
    return [side,rear,ImageOps.mirror(side),front],{**evidence,'authoredProjection':method}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback',type=Path)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    options=parser.parse_args()
    result=PIPELINE['package'](HERE,ITEMS,VISUAL_HOLDS,artwork,MOUNT['register'],__doc__,options.from_readback,options.check)
    if options.fixture and result[3]:
        CAP['exercise'](*result,options.check)
