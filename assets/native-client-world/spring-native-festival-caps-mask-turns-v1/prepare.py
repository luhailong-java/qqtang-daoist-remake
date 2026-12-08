"""Build separate side and rear cels for the original festive masks and hoods."""

import argparse
from pathlib import Path
import runpy

from PIL import Image,ImageChops,ImageDraw,ImageFilter,ImageOps


HERE=Path(__file__).resolve().parent
PIPELINE=runpy.run_path(str(HERE.parent/'spring-native-festival-caps-attachment-v1/pipeline.py'))
PROFILE=PIPELINE['PROFILE']
ADJUST,CLEARANCE,FOLLOW,CAP,MOUNT=(PROFILE[key] for key in ('ADJUST','CLEARANCE','FOLLOW','CAP','MOUNT'))
ITEMS=(1228,1235,1297,1528,1530,1727,1729,2252,2253,2487,2578,3944)
VISUAL_HOLDS={}


def fitted(source,layout):
    return PROFILE['finished'](source,layout)


def cover(source,texture,region):
    surface=source.copy()
    surface.alpha_composite(MOUNT['painted_cell'](source,texture,region))
    surface.putalpha(source.getchannel('A'))
    return surface


def rear_with(source,patch,outline,parts):
    return PROFILE['back_panel'](source,patch,outline,parts)


def fur_plate(source,area,outline):
    tissue=source.crop(ADJUST['rect'](area))
    colors=sorted((r,g,b) for r,g,b,a in tissue.get_flattened_data() if a>=192)
    if colors:
        background=colors[len(colors)//2]
    else:
        background=source.getpixel((151,47))[:3]
    smooth=Image.new('RGB',tissue.size,background)
    smooth.paste(tissue.convert('RGB'),(0,0),tissue.getchannel('A'))
    region=smooth.resize(source.size,Image.Resampling.BICUBIC).convert('RGBA')
    matte=Image.new('L',source.size)
    ImageDraw.Draw(matte).ellipse(ADJUST['rect'](outline),fill=255)
    region.putalpha(matte.filter(ImageFilter.GaussianBlur(2)))
    return region


def silk_guard(source):
    profile=fitted(source,[((5,4,87,45),(0,0,100,36),False),((9,61,56,94),(34,59,83,100),False)])
    band=Image.new('RGBA',source.size)
    original_lining=MOUNT['painted_cell'](source,(34,71,59,86),(1,37,99,62))
    join=MOUNT['span'](source,[((7,24,41,39),(4,39,44,57),False),((59,23,89,39),(57,39,95,57),True)])
    join.putalpha(ImageChops.multiply(join.getchannel('A'),original_lining.getchannel('A')))
    band.alpha_composite(original_lining)
    band.alpha_composite(join)
    return profile,ADJUST['trim'](band),'Eye strip and chin cloth turn separately, with the original rear silk band lying flat across the hair'


def peacock(source):
    profile=fitted(source,[((0,0,70,72),(0,0,90,80),False),((0,65,58,100),(28,58,98,100),False)])
    rear=rear_with(source,(41,13,46,24),(8,24,92,99),[
        ((3,10,36,54),(0,4,39,70),True),((64,10,97,54),(61,4,100,70),True),
        ((38,1,64,54),(34,0,66,66),True)])
    return profile,rear,'Fan feathers carry through to the back while the gold brow opening stays on the front and near cheek'


def rounded_masks(source,item):
    if item==1297:
        profile=CAP['frontal_to_side'](cover(source,(25,33,37,46),(60,45,98,85)),item)
        rear=rear_with(source,(31,43,43,52),(4,10,96,99),[
            ((39,0,62,40),(31,0,69,49),True),((12,27,28,46),(2,31,30,75),True),
            ((74,27,90,46),(70,31,98,75),True)])
        note='Jade crest and scale patterns wrap behind the single profile opening'
    elif item==1528:
        profile=fitted(source,[((0,0,65,100),(0,0,91,100),False),((76,2,99,34),(69,7,100,38),True)])
        rear=rear_with(source,(34,34,47,51),(7,17,93,100),[
            ((0,0,34,47),(0,0,35,49),True),((66,0,100,47),(65,0,100,49),True),
            ((41,13,58,39),(40,37,60,68),True)])
        note='One near horn outlines the side and the two horns meet a smooth ceramic rear'
    else:
        profile=fitted(source,[((0,1,65,99),(0,0,90,100),False),((66,0,100,48),(62,9,100,56),True)])
        rear=rear_with(source,(29,28,40,38),(5,14,95,100),[
            ((0,0,42,41),(0,0,47,51),True),((58,0,100,41),(53,0,100,51),True),
            ((39,8,65,28),(34,37,66,65),True)])
        note='Purple shell with both pincers visible from behind and the near pincer driving the profile'
    return profile,rear,note


def curled_rear(source,item):
    if item==1530:
        sample=(43,7,57,12)
        central=(50,7,57,12)
        side_part=(6,12,20,28)
        far_part=(81,12,95,28)
    elif item==1727:
        sample=(44,11,53,18)
        central=(48,6,55,16)
        side_part=(11,20,19,31)
        far_part=(81,20,89,31)
    else:
        sample=(48,17,56,26)
        central=(45,13,62,35)
        side_part=(15,38,29,58)
        far_part=(73,33,88,49)
    side=fitted(source,[((0,0,69,100),(0,0,92,100),False),((68,4,97,45),(67,10,100,51),True)])
    rear=Image.new('RGBA',source.size)
    if item in (1530,1727):
        rear.alpha_composite(source)
    if item==1530:
        rear.alpha_composite(MOUNT['painted_cell'](source,(57,10,63,18),(12,16,88,99)))
        rear.alpha_composite(MOUNT['painted_cell'](source,(11,21,13,38),(9,24,34,84)))
        rear.alpha_composite(MOUNT['painted_cell'](source,(86,23,91,42),(66,24,92,84)))
        rear.alpha_composite(MOUNT['painted_cell'](source,(57,7,63,12),(16,72,84,98)))
        return side,ADJUST['trim'](rear),'White rolled cuffs turn around red brocade, with the same original lion-dance fringe'
    if item==1727:
        rear.alpha_composite(fur_plate(source,(42,8,53,17),(9,9,91,99)))
        for material,area in (
            ((17,11,24,24),(5,14,38,54)),((39,3,49,16),(28,8,65,42)),((56,4,65,19),(60,11,96,51)),
            ((5,25,16,44),(5,47,42,83)),((38,8,48,18),(34,36,67,78)),((82,26,91,43),(63,45,97,85)),
            ((20,75,30,90),(15,70,53,97)),((58,77,71,91),(47,71,86,98)),
        ):
            rear.alpha_composite(fur_plate(source,material,area))
        return side,ADJUST['trim'](rear),'Original tufted locks layered across the mane and a closed nape'
    rear.alpha_composite(MOUNT['painted_cell'](source,sample,(5,6,95,100)))
    rear.alpha_composite(MOUNT['painted_cell'](source,side_part,(0,9,39,79)))
    rear.alpha_composite(MOUNT['painted_cell'](source,far_part,(61,9,100,79)))
    rear.alpha_composite(MOUNT['painted_cell'](source,central,(27,3,73,95)))
    return side,ADJUST['trim'](rear),'Exact cheek fur and separate locks contour a closed rear without recycling a face'


def cloaks(source,item):
    if item==2252:
        material=(33,77,49,88)
        edge=(7,35,25,49),(76,35,93,54)
        outline=[(2,81),(6,60),(16,43),(27,25),(43,9),(55,2),(68,13),(82,33),(93,54),(98,75),
                 (89,91),(71,94),(51,100),(31,94),(11,91)]
    else:
        material=(55,10,69,22)
        edge=(8,36,19,78),(78,36,91,78)
        outline=[(2,66),(8,44),(16,22),(30,10),(47,4),(63,0),(82,12),(94,35),(100,61),(97,80),
                 (87,94),(73,100),(48,99),(26,95),(8,87)]
    side=CAP['frontal_to_side'](source,item)
    rear=MOUNT['painted_cell'](source,material,outline,False)
    details=MOUNT['span'](source,[(edge[0],(0,19,33,100),True),(edge[1],(67,22,100,100),True)])
    details.putalpha(ImageChops.multiply(details.getchannel('A'),rear.getchannel('A')))
    rear.alpha_composite(details)
    return side,ADJUST['trim'](rear),'Draped original fabric on the near cheek and closed nape, with separate edging and ties'


def verdigris(source):
    side=fitted(source,[((0,0,67,100),(0,0,93,100),False),((69,5,100,76),(69,10,99,80),True)])
    rear=rear_with(source,(38,24,49,37),(6,10,94,100),[
        ((0,7,32,89),(0,6,36,91),True),((68,7,100,89),(64,7,100,91),True),
        ((37,0,66,38),(30,0,70,47),True)])
    return side,rear,'Near-facing leaf blades and a separate layered rear using the same bronze and green surfaces'


def wrappings(source):
    side=CAP['frontal_to_side'](cover(source,(21,41,42,55),(61,57,100,91)),3944)
    rear=cover(source,(23,37,69,59),(4,52,96,102))
    rear=cover(rear,(26,26,56,45),(59,-5,112,55))
    return side,rear,'The original linen bands continue around the head, with no rear eye slit or front talisman'


def artwork(item,icon):
    originals,provenance=FOLLOW['cap_art'](item,icon)
    front=CLEARANCE['prepared_source'](originals[3])
    if item==1228:
        side,rear,note=silk_guard(front)
    elif item==1235:
        side,rear,note=peacock(front)
    elif item in (1297,1528,1729):
        side,rear,note=rounded_masks(front,item)
    elif item in (1530,1727,2578):
        side,rear,note=curled_rear(front,item)
    elif item in (2252,2253):
        side,rear,note=cloaks(front,item)
    elif item==2487:
        side,rear,note=verdigris(front)
    else:
        side,rear,note=wrappings(front)
    return [side,rear,ImageOps.mirror(side),front],{**provenance,'authoredProjection':note}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback',type=Path)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    cli=parser.parse_args()
    run=PIPELINE['package'](HERE,ITEMS,VISUAL_HOLDS,artwork,MOUNT['register'],__doc__,cli.from_readback,cli.check)
    if cli.fixture and run[3]:
        CAP['exercise'](*run,cli.check)
