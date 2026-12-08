"""Fit original festival crowns and hoods to the native clothing banks."""

import argparse
from pathlib import Path
import runpy

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps


HERE=Path(__file__).resolve().parent
PIPELINE=runpy.run_path(str(HERE.parent/'spring-native-festival-caps-attachment-v1/pipeline.py'))
PROFILE=PIPELINE['PROFILE']
ADJUST,CLEARANCE,FOLLOW,CAP,MOUNT=(PROFILE[k] for k in ('ADJUST','CLEARANCE','FOLLOW','CAP','MOUNT'))
ITEMS=(2600,2601,2608,2707,2710,2937,3034,3610,3623,3632,3633,3872,4124,4257,4347)
VISUAL_HOLDS={}


def panel(source,sample,silhouette,parts=()):
    return PROFILE['back_panel'](source,sample,silhouette,parts)


def parts(source, placements):
    return PROFILE['finished'](source,placements)


def cap_crown(source,item):
    if item==2600:
        side=parts(source,[((8,0,70,100),(0,0,88,100),False),((70,23,100,86),(63,25,100,86),True)])
        rear=panel(source,(30,8,49,24),(12,5,88,86),[
            ((13,0,87,25),(11,0,87,31),True),((0,38,31,100),(8,33,38,100),False),
            ((68,38,100,100),(62,33,92,100),False),((36,64,64,91),(29,49,70,89),True)])
    elif item==2608:
        side=parts(source,[((0,0,69,90),(2,0,91,91),False),((0,43,37,100),(41,41,85,100),True)])
        rear=panel(source,(38,22,53,31),(8,17,92,90),[
            ((20,0,80,28),(17,0,83,34),True),((0,27,24,97),(1,27,24,96),True),
            ((76,28,100,97),(76,27,99,96),True)])
    elif item==3610:
        side=parts(source,[((0,2,100,75),(0,0,100,88),False),((35,42,66,100),(60,51,83,100),False)])
        rear=parts(source,[((0,0,100,57),(0,0,100,83),True),((6,52,35,74),(4,63,48,100),False),
                           ((65,52,94,74),(49,63,96,100),False)])
    else:
        side=parts(source,[((0,0,67,89),(0,0,89,84),False),((67,30,100,100),(41,48,83,100),False)])
        rear=panel(source,(23,19,48,43),(4,0,96,83),[
            ((22,0,80,40),(20,0,82,48),True),((65,50,100,100),(57,46,94,100),True)])
    return side,rear,'Original curved cloth, side cords or visor rim projecting away from an independently painted rear'


def knitted(source,item):
    if item==2707:
        side=panel(source,(39,5,58,12),(12,2,95,90),[
            ((0,46,26,100),(2,38,43,100),True),((78,52,100,100),(74,56,95,98),True)])
        composite=Image.new('RGBA',source.size)
        composite.alpha_composite(side,(10,1))
        composite.alpha_composite(MOUNT['painted_cell'](source,(6,15,41,39),(25,7,85,46)))
        side=ADJUST['trim'](composite)
        rear=panel(source,(38,5,55,13),(4,1,96,89),[
            ((0,57,24,100),(0,47,27,100),True),((76,56,100,100),(73,49,100,100),True)])
    elif item==2710:
        side=parts(source,[((25,0,100,100),(3,0,99,100),False)])
        rear=panel(source,(32,16,48,29),(5,10,95,99),[
            ((54,0,76,14),(27,0,62,22),True),((3,79,24,100),(2,66,24,97),True),
            ((76,79,98,100),(76,67,98,97),True)])
    else:
        side=parts(source,[((6,0,69,100),(3,0,93,100),False),((70,2,100,38),(58,3,94,45),True)])
        rear=panel(source,(30,24,47,43),(6,17,94,100),[
            ((6,0,36,36),(6,0,37,42),True),((62,0,94,36),(63,0,93,42),True),
            ((12,45,28,64),(5,49,29,71),True),((72,45,88,64),(71,49,95,71),True)])
    return side,rear,'Same stitches and fur construct a closed back; only the near lens or ear is projected sideways'


def bone_crown(source):
    side=parts(source,[((0,0,70,100),(0,0,92,100),False),((77,19,100,96),(65,19,100,92),True)])
    rear=panel(source,(28,19,47,34),(7,0,93,78),[
        ((0,0,34,100),(0,0,31,100),True),((66,0,100,100),(69,0,100,100),True),
        ((26,1,67,19),(24,0,75,20),True)])
    return side,rear,'Exact curved horns continue around the back, leaving away-facing rounded bone without eyes'


def head_buns(source):
    side=parts(source,[((0,0,55,100),(5,0,96,100),False)])
    return side,source,'Single near bun and tassel in profile; the paired ornaments use the shared north and south bank'


def pig_costume(source,item):
    rear_shell=(38,17,47,27) if item==3632 else (39,30,47,33)
    side=CAP['frontal_to_side'](source,item)
    if item==3632:
        ears=[((0,7,31,32),(0,2,33,35),True),((69,8,100,33),(67,2,100,35),True)]
    else:
        ears=[((0,0,26,32),(0,0,31,41),True),((74,0,100,32),(69,0,100,41),True)]
    rear=panel(source,rear_shell,(4,12,96,100),ears)
    return side,rear,'Rounded side has one near snout, and the same colored fleece closes the nape'


def animal(source,item):
    if item==3034:
        side=parts(source,[((0,0,58,100),(2,0,94,100),False)])
        rear=panel(source,(34,44,56,52),(5,29,95,100),[
            ((12,0,44,42),(11,0,45,49),True),((56,0,86,42),(55,0,89,49),True),
            ((4,53,18,88),(2,47,21,89),True),((83,52,98,88),(79,48,98,90),True)])
    elif item==3872:
        side=parts(source,[((0,0,65,96),(0,0,90,100),False),((66,3,94,40),(66,0,98,42),True)])
        rear=panel(source,(39,6,64,31),(7,5,93,100),[
            ((0,16,29,69),(0,16,29,69),True),((71,16,100,69),(71,16,100,69),True),
            ((25,0,75,19),(23,0,77,30),True)])
    elif item==4124:
        side=CAP['frontal_to_side'](source,item)
        rear=panel(source,(42,22,55,32),(5,15,95,98),[
            ((0,0,29,39),(0,0,32,42),True),((71,0,100,39),(68,0,100,42),True),
            ((12,39,88,49),(6,38,94,49),True)])
    else:
        side=CAP['frontal_to_side'](source,item)
        rear=panel(source,(39,25,47,30),(5,25,95,100),[
            ((10,0,43,29),(6,0,43,40),True),((58,0,90,29),(57,0,94,40),True),
            ((0,24,27,42),(0,24,28,48),True),((73,24,100,42),(72,23,100,48),True)])
    return side,rear,'A profile and plain nape derived from the same curls, ears, horns or antennas'


def artwork(item,icon):
    native,evidence=FOLLOW['cap_art'](item,icon)
    front=CLEARANCE['prepared_source'](native[3])
    if item in (2600,2608,3610,3623):
        side,rear,method=cap_crown(front,item)
    elif item in (2707,2710,4347):
        side,rear,method=knitted(front,item)
        if item==4347:
            clearance=Image.new('L',front.size)
            ImageDraw.Draw(clearance).ellipse(ADJUST['rect']((21,32,79,112)),fill=255)
            front.putalpha(ImageChops.subtract(front.getchannel('A'),clearance.filter(ImageFilter.GaussianBlur(2.4))))
    elif item==2601:
        side,rear,method=bone_crown(front)
    elif item==2937:
        side,rear,method=head_buns(front)
    elif item in (3632,3633):
        side,rear,method=pig_costume(front,item)
    else:
        side,rear,method=animal(front,item)
    return [side,rear,ImageOps.mirror(side),front],{**evidence,'authoredProjection':method}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback',type=Path)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    options=parser.parse_args()
    answer=PIPELINE['package'](HERE,ITEMS,VISUAL_HOLDS,artwork,MOUNT['register'],__doc__,options.from_readback,options.check)
    if options.fixture and answer[3]:
        CAP['exercise'](*answer,options.check)
