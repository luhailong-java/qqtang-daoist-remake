"""Fit independent views of festival textiles to their native animation windows."""

from pathlib import Path
import runpy

from PIL import Image, ImageChops, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
ATLAS = runpy.run_path(str(HERE.parent / 'spring-native-catalog-drawn-garment-views-v1/prepare.py'))
MASTER_SHA256 = 'c7774af15685062ea0c42df1e6c9c715ca8aa46b4462d82d6be62b242870938f'


def section(picture, bounds, size):
    patch = ATLAS['subregion'](picture, bounds)
    return patch.convert('RGBa').resize(size, Image.Resampling.LANCZOS).convert('RGBA')


def paint_texture(board, mask, source, bounds):
    material = section(source, bounds, board.size)
    coverage = ImageChops.multiply(mask, material.getchannel('A')).point(lambda value: value*3//5)
    material.putalpha(coverage)
    board.alpha_composite(material)


def dancer(paint, heading):
    board = Image.new('RGBA', (204, 108))
    pen = ImageDraw.Draw(board)
    if heading == 0:
        ribbon = ((12,5), (39,7), (62,24), (98,31), (151,42), (192,39), (183,62),
                  (168,82), (130,73), (104,51), (54,31), (33,32), (16,49), (7,39), (30,24))
        board.alpha_composite(section(paint, (.16,.68,.90,1), (91,43)), (98,64))
    elif heading == 1:
        ribbon = ((59,56), (101,44), (145,28), (167,16), (190,9), (182,23), (167,33),
                  (160,38), (174,51), (144,49), (121,53), (112,66), (83,68))
        board.alpha_composite(section(paint, (.09,.70,.91,1), (94,41)), (53,66))
    else:
        ribbon = ((46,11), (73,20), (102,24), (135,21), (159,12), (152,30), (129,55),
                  (103,76), (77,66), (55,43))
        board.alpha_composite(section(paint, (.07,.67,.94,1), (103,46)), (50,62))
    pen.polygon(ribbon, fill='#298fb5', outline='#1b5a80', width=4)
    inset = Image.new('L', board.size)
    ImageDraw.Draw(inset).polygon(ribbon, fill=255, outline=0, width=5)
    paint_texture(board, inset, paint, (.26,.16,.74,.34))
    pen.line(ribbon[:6], fill='#80c4db', width=7, joint='curve')
    pen.line(ribbon[:5], fill='#aedee7', width=3, joint='curve')
    return board.crop(board.getbbox())


def frosted_cape(paint, heading):
    board = Image.new('RGBA', (188, 107))
    pen = ImageDraw.Draw(board)
    if heading == 0:
        tail = ((36,34),(76,39),(60,62),(55,84),(21,104),(6,104),(16,84),(28,61))
        collar = (20,5,170,54)
    elif heading == 1:
        tail = ((38,40),(144,38),(167,84),(141,75),(113,83),(77,87),(35,100),(27,81))
        collar = (5,3,180,61)
    else:
        tail = ((30,45),(67,45),(62,72),(41,93),(24,96),(29,75),(27,62))
        collar = (3,2,185,62)
    pen.polygon(tail, fill='#c2b9b6', outline='#7a7174', width=4)
    pen.line(tail[:3], fill='#fff2da', width=5, joint='curve')
    inset = Image.new('L', board.size)
    seam = ImageDraw.Draw(inset)
    seam.polygon(tail, fill=255, outline=0, width=5)
    if heading == 3:
        pen.polygon([(187-x,y) for x,y in tail], fill='#b1afa9', outline='#7a7174', width=4)
        pen.line([(187-x,y) for x,y in tail[:3]], fill='#ece2ce', width=5, joint='curve')
        seam.polygon([(187-x,y) for x,y in tail], fill=255, outline=0, width=5)
    paint_texture(board, inset, paint, (.31,.49,.65,.73))
    x0,y0,x1,y1 = collar
    scarf = section(paint, (0,0,1,.39), (x1-x0,y1-y0))
    board.alpha_composite(scarf, (x0,y0))
    return board.crop(board.getbbox())


def apricot_bib(paint, heading):
    board = Image.new('RGBA', (176, 100))
    pen = ImageDraw.Draw(board)
    if heading == 1:
        cords = ((5,26),(36,35),(69,48),(88,44),(107,48),(140,35),(170,26))
        pen.line(cords, fill='#a1632b', width=23, joint='curve')
        pen.line(cords, fill='#efb95f', width=16, joint='curve')
        pen.line(cords, fill='#ffe1a0', width=5, joint='curve')
        for left in (60, 102):
            knot = ((left,13),(left+13,1),(left+18,13),(left+15,44),
                    (left+25,72),(left+10,77),(left+4,57))
            pen.polygon(knot, fill='#eeae54', outline='#a1632b', width=4)
            pen.line(knot[:3], fill='#ffdf90', width=4)
        pen.ellipse((74,40,103,61), fill='#fece82', outline='#b47938', width=3)
    elif heading == 0:
        pen.line(((17,55),(40,56),(63,45),(80,46)), fill='#cb8c42', width=9, joint='curve')
        pen.line(((17,54),(40,54),(63,43),(80,45)), fill='#f6cb80', width=4, joint='curve')
        pen.ellipse((7,49,25,63), outline='#e7b36c', width=5)
        board.alpha_composite(section(paint, (.27,.34,.99,.95), (94,94)), (75,3))
    else:
        board.alpha_composite(section(paint, (0,.32,1,1), (167,100)), (4,0))
    return board.crop(board.getbbox())


def painted_panels(views, check):
    outputs = []
    for item, paint in ((1891,dancer), (4320,frosted_cape), (4567,apricot_bib)):
        east, north, _, south = views[item]
        east, north, south = (paint(cel, direction) for cel,direction in ((east,0),(north,1),(south,3)))
        views[item] = [east, north, ImageOps.mirror(east), south]
        for heading, cel in (('east',east),('north',north),('south',south)):
            path = HERE/'panels'/str(item)/f'{heading}.png'
            outputs.append({'itemId':item,'heading':heading,**ATLAS['IO']['png_write'](path,cel,check)})
    ATLAS['IO']['json_write'](HERE/'panel-evidence.json', {'nativePanelArtwork':outputs}, check)
    return views


if __name__ == '__main__':
    ATLAS['main'](HERE, (1891, 2279, 4320, 4567), MASTER_SHA256,
                  alpha_floor=64, crop_alpha=144, normalize=True, panel_views=painted_panels)
