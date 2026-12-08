"""Fit the independently painted festival flotation, scarf, and armor views."""

from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
ATLAS = runpy.run_path(str(HERE.parent / 'spring-native-catalog-drawn-garment-views-v1/prepare.py'))
TEXTILES = runpy.run_path(str(HERE.parent / 'spring-native-catalog-festival-textile-turns-v1/prepare.py'))
section, paint_texture = (TEXTILES[name] for name in ('section', 'paint_texture'))
MASTER_SHA256 = '8422849301e2d5f91cb8766a34e6aef0e71f29d932941523de5451eaf36cbf22'


def swan(paint, heading):
    board = Image.new('RGBA', (180, 112))
    pen = ImageDraw.Draw(board)
    low = ((10,31),(21,56),(37,77),(61,86),(111,86),(141,74),(153,58),(170,24))
    if heading == 0:
        low = ((10,26),(23,53),(34,77),(64,84),(112,84),(140,80),(156,72),(166,66))
    pen.line(low, fill='#87634a', width=20, joint='curve')
    pen.line(low, fill='#e5cfb9', width=15, joint='curve')
    pen.line(low, fill='#fff2db', width=9, joint='curve')
    pen.line(tuple((x,y+3) for x,y in low[1:-1]), fill='#ecbf7c', width=3, joint='curve')
    if heading == 0:
        head = section(paint, (.68,0,1,.51), (66,61))
        board.alpha_composite(head, (110,35))
    elif heading == 3:
        head = section(paint, (.37,0,.62,.51), (42,50))
        board.alpha_composite(head, (67,48))
    return board.crop(board.getbbox())


def leaf_suit(paint, heading):
    board = Image.new('RGBA', (186, 112))
    pen = ImageDraw.Draw(board)
    if heading == 3:
        chest = section(paint, (.21,.25,.65,.93), (126,97))
        board.alpha_composite(chest, (28,13))
    else:
        leaf = ((17,19),(45,15),(67,37),(84,39),(107,60),(126,66),(142,86),(125,96),
                (109,80),(83,72),(64,61),(45,54),(15,51),(24,36),(9,31))
        pen.polygon(leaf, fill='#89a34d', outline='#556b42', width=4)
        pen.line(((18,30),(44,40),(76,56),(104,69),(125,87)), fill='#d4d986', width=4, joint='curve')
        chest = section(paint, (.38,.40,.79,.90), (92,76)) if heading == 0 else section(paint, (.03,.39,.97,.91), (94,74))
        board.alpha_composite(chest, (92,35))
        if heading == 0:
            pen.ellipse((123,57,149,86), fill='#4c7950', outline='#e9c77d', width=5)
    return board.crop(board.getbbox())


def scarf(paint, heading):
    board = Image.new('RGBA', (202, 84))
    pen = ImageDraw.Draw(board)
    if heading == 0:
        ribbon = ((8,23),(42,14),(61,27),(79,30),(106,22),(124,25),(158,22),(191,31),
                  (176,48),(147,58),(128,65),(104,57),(88,47),(62,56),(30,50),(11,57),(31,39))
    else:
        ribbon = ((100,38),(128,21),(162,19),(195,14),(179,31),(163,36),(186,43),(161,50),
                  (134,47),(149,72),(120,68),(105,47),(85,51),(48,57),(13,58),(6,46),(48,29),(78,32))
        if heading == 3:
            ribbon = tuple((201-x,y) for x,y in ribbon)
    pen.polygon(ribbon, fill='#ac79b2', outline='#604369', width=5)
    inset = Image.new('L', board.size)
    ImageDraw.Draw(inset).polygon(ribbon, fill=255, outline=0, width=5)
    paint_texture(board, inset, paint, (.14,.10,.82,.56))
    pen.line(ribbon[:7], fill='#e0bcdf', width=4, joint='curve')
    if heading != 0:
        pen.ellipse((95,35,112,51), fill='#be646b', outline='#ffdfac', width=3)
    return board.crop(board.getbbox())


def painted_panels(views, check):
    source = ((1249, swan), (2511, leaf_suit), (4349, scarf))
    outputs = []
    for item, paint in source:
        east, north, _, south = views[item]
        east, north, south = (paint(cel, direction) for cel, direction in ((east, 0), (north, 1), (south, 3)))
        views[item] = [east, north, ImageOps.mirror(east), south]
        for heading, cel in (('east', east), ('north', north), ('south', south)):
            path = HERE / 'panels' / str(item) / f'{heading}.png'
            outputs.append({'itemId': item, 'heading': heading, **ATLAS['IO']['png_write'](path, cel, check)})
    ATLAS['IO']['json_write'](HERE / 'panel-evidence.json', {'nativePanelArtwork': outputs}, check)
    return views


if __name__ == '__main__':
    ATLAS['main'](HERE, (1249, 2511, 4349, 4350), MASTER_SHA256,
                  alpha_floor=88, crop_alpha=144, normalize=True, panel_views=painted_panels)
