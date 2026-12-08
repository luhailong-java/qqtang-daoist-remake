"""Mount original festival headbands, helmets and costume hoods at their native attachment points."""

import argparse
from math import pi, sin
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageFilter, ImageOps


HERE=Path(__file__).resolve().parent
PIPELINE=runpy.run_path(str(HERE/'pipeline.py'))
PROFILE=PIPELINE['PROFILE']
ADJUST,CLEARANCE,FOLLOW,CAP,MOUNT=(PROFILE[k] for k in ('ADJUST','CLEARANCE','FOLLOW','CAP','MOUNT'))
ITEMS=(1879,1884,1529,1627,1630,1721,1722,1725,1833,1834,2122,2123,2345,2652)
VISUAL_HOLDS={}


def woven_side(source):
    pale=source.crop(ADJUST['rect']((42,3,59,60))).convert('RGB').resize((300,92),Image.Resampling.BICUBIC)
    cast=Image.new('RGBA',(300,300))
    for x in range(cast.width):
        fraction=x/(cast.width-1)
        y=round(165-128*fraction-47*sin(fraction*pi))
        breadth=round(25+46*sin(fraction*pi*.79))
        fabric=pale.crop((x,0,x+1,pale.height)).resize((1,breadth),Image.Resampling.BICUBIC).convert('RGBA')
        edge=round(255*min(1,(x+1)/7,(300-x)/7))
        fabric.putalpha(Image.new('L',fabric.size,edge))
        cast.alpha_composite(fabric,(x,y))
    ribbon=pale.crop((64,20,146,89)).resize((37,105),Image.Resampling.BICUBIC).convert('RGBA')
    silhouette=Image.new('L',ribbon.size)
    ImageDraw.Draw(silhouette).polygon([(13,0),(35,5),(30,54),(8,104),(0,84),(5,47)],fill=255)
    ribbon.putalpha(silhouette.filter(ImageFilter.GaussianBlur(1.7)))
    cast.alpha_composite(ribbon,(5,170))
    return ADJUST['trim'](cast)


def wired_side(source):
    paper=Image.new('RGBA',source.size)
    steel=source.crop(ADJUST['rect']((42,19,55,24))).convert('RGB').resize(paper.size,Image.Resampling.BICUBIC).convert('RGBA')
    shape=Image.new('L',paper.size)
    brush=ImageDraw.Draw(shape)
    brush.line([(139,169),(132,148),(134,126),(147,108),(164,97),(183,91),(200,89)],fill=255,width=21,joint='curve')
    brush.ellipse((190,79,210,99),fill=255)
    steel.putalpha(shape.filter(ImageFilter.GaussianBlur(1.3)))
    paper.alpha_composite(steel)
    pieces=[((0,48,37,100),(16,44,67,100),False),((0,5,18,39),(0,17,23,58),False),
            ((86,0,100,33),(83,0,100,36),False)]
    paper.alpha_composite(MOUNT['span'](source,pieces))
    return ADJUST['trim'](paper)


def visor(source,item):
    cut=PROFILE['side_by_parts']
    if item==1529:
        side=cut(source,(0,0,70,100),(0,0,91,99),(70,12,100,95),(63,14,100,91))
        base=(26,11,39,29)
        top=((25,0,78,18),(19,0,82,23),True)
        brim=((1,71,15,94),(1,62,21,93),True),((86,70,99,94),(79,62,99,93),True)
    elif item==1627:
        side=cut(source,(0,0,68,100),(0,0,93,100),(70,44,100,93),(66,41,100,96))
        base=(25,9,41,33)
        top=((33,1,44,22),(26,0,70,21),True)
        brim=((1,57,19,100),(0,57,25,98),True),((81,57,100,100),(75,57,100,98),True)
    else:
        return cat_pilot(source)
    back=PROFILE['back_panel'](source,base,(4,9,96,96),[top,*brim])
    return side,back,'Side visor and original guards wrap onto a dedicated solid rear shell'


def cat_pilot(source):
    side=PROFILE['back_panel'](source,(42,46,57,57),(13,25,95,88),[
        ((3,0,31,32),(13,0,41,44),False)])
    lens=MOUNT['painted_cell'](source,(16,18,46,46),(34,24,77,56))
    cup=MOUNT['painted_cell'](source,(5,59,24,83),(8,45,45,93))
    joined=Image.new('RGBA',source.size)
    joined.alpha_composite(side,(12,0))
    joined.alpha_composite(lens)
    joined.alpha_composite(cup)
    rear=PROFILE['back_panel'](source,(42,46,58,60),(8,15,92,95),[
        ((2,0,31,27),(2,0,33,36),False),((69,0,98,27),(67,0,98,36),False)])
    covered=Image.new('RGBA',source.size)
    covered.alpha_composite(rear,(5,0))
    for detail,silhouette in (((5,58,23,87),(2,42,25,88)),((78,58,95,87),(75,42,98,88))):
        covered.alpha_composite(MOUNT['painted_cell'](source,detail,silhouette))
    return ADJUST['trim'](joined),ADJUST['trim'](covered),'An individual lens and cup in profile with original fur and cups across the back'


def horned_hood(source,item):
    side=PROFILE['finished'](source,[((0,0,65,100),(0,0,89,100),False),((67,1,99,47),(64,9,100,54),True)])
    if item==1721:
        sample=(44,33,58,43)
    elif item==1722:
        sample=(24,23,36,38)
    else:
        sample=(27,30,42,41)
    back=PROFILE['back_panel'](source,sample,(4,30,96,99),[
        ((0,0,40,43),(0,0,41,49),True),((61,0,100,43),(59,0,100,49),True),
        ((2,40,20,62),(0,41,24,66),True),((80,41,99,62),(76,41,100,66),True)])
    return side,back,'Each side shows one near muzzle; the fleece and pair of horns continue around the back'


def jeweled(source,item):
    profile=CAP['frontal_to_side'](source,item)
    return profile,source,'The intact crest and goldwork fill the shared north, west, and south bank'


def spirit_hood(source,item):
    if item==2122:
        cheeks=(7,48,21,81)
        pair=[((2,0,35,42),(0,0,35,44),False),((65,0,98,41),(65,0,100,44),False)]
    else:
        cheeks=(46,20,61,30)
        pair=[((0,0,34,40),(0,0,32,45),True),((67,0,100,39),(68,0,100,45),True)]
    side=PROFILE['finished'](source,[((0,0,63,100),(0,0,88,100),False),((64,0,100,43),(62,5,100,50),True)])
    back=PROFILE['back_panel'](source,cheeks,(4,20,96,100),[*pair,
        ((0,42,27,99),(0,41,42,100),False),((73,42,100,99),(58,41,100,100),False)])
    return side,back,'Own ear, horn and whisker clusters turn into a closed tactile rear without eyes'


def restyled_center(source, pigment, position):
    left,top,right,bottom=ADJUST['rect'](position)
    cloth=source.copy()
    swatch=source.crop(ADJUST['rect'](pigment)).convert('RGB').resize((right-left,bottom-top),Image.Resampling.BICUBIC).convert('RGBA')
    matte=Image.new('L',swatch.size)
    ImageDraw.Draw(matte).ellipse((0,0,matte.width,matte.height),fill=255)
    swatch.putalpha(matte.filter(ImageFilter.GaussianBlur(2.5)))
    cloth.alpha_composite(swatch,(left,top))
    cloth.putalpha(source.getchannel('A'))
    return cloth


def rounded_character(source,item):
    if item==2345:
        side=CAP['frontal_to_side'](restyled_center(source,(40,30,55,43),(53,42,88,72)),item)
        back=restyled_center(source,(39,29,55,43),(22,40,79,77))
    else:
        side=CAP['frontal_to_side'](source,item)
        back=restyled_center(source,(44,36,54,45),(26,28,75,79))
    return side,back,'Original cloud curls or petals turn around a closed back panel with preserved ornaments'


def artwork(item,icon):
    own,evidence=FOLLOW['cap_art'](item,icon)
    face=CLEARANCE['prepared_source'](own[3])
    if item==1879:
        side=woven_side(face)
        _,rear,_=PROFILE['tied_caps'](face,1879)
        method='A continuous arc lays the exact ribbon colors against the forehead; a short near tie hangs separately'
    elif item==1884:
        side=wired_side(face)
        _,rear,_=PROFILE['headphone'](face)
        method='Near earcup and painted headband meet, with two independent musical notes from the original art'
    elif item in (1529,1627,1630):
        side,rear,method=visor(face,item)
    elif item in (1721,1722,1725):
        side,rear,method=horned_hood(face,item)
    elif item in (1833,1834):
        side,rear,method=jeweled(face,item)
    elif item in (2122,2123):
        side,rear,method=spirit_hood(face,item)
    else:
        side,rear,method=rounded_character(face,item)
    return [side,rear,ImageOps.mirror(side),face],{**evidence,'authoredProjection':method}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback',type=Path)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    flags=parser.parse_args()
    answer=PIPELINE['package'](HERE,ITEMS,VISUAL_HOLDS,artwork,MOUNT['register'],__doc__,flags.from_readback,flags.check)
    if flags.fixture and answer[3]:
        CAP['exercise'](*answer,flags.check)
