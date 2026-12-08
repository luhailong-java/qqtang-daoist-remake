"""Export original snow silk, feather sleeves and ritual armor in three views."""

from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
ATLAS = runpy.run_path(str(HERE.parent / 'spring-native-catalog-drawn-garment-views-v1/prepare.py'))
section = runpy.run_path(str(HERE.parent / 'spring-native-catalog-festival-textile-turns-v1/prepare.py'))['section']
MASTER_SHA256 = 'c267934b1a1de1dd5f8dcfcaf6ac4a093548c72349ced7c9789264a89887ea52'


def centaur(paint, heading):
    board = Image.new('RGBA', (210, 126))
    pen = ImageDraw.Draw(board)
    if heading == 0:
        body = ((0,.38,1,1), (145,62), (0,62))
        arch = ((.35,.01,.74,.53), (76,92), (134,0))
        beam = ((144,85),(157,11),(190,7),(203,77))
    elif heading == 1:
        body = ((0,.29,.77,1), (125,69), (82,57))
        arch = ((.69,.03,.98,.78), (62,98), (6,0))
        beam = ((4,89),(19,5),(64,10),(70,95))
    else:
        body = ((0,.28,.64,1), (131,70), (0,56))
        arch = ((.55,.02,.99,.75), (74,102), (129,0))
        beam = ((131,94),(147,11),(195,6),(207,89))
    pen.line(beam, fill='#9b6038', width=11, joint='curve')
    pen.line(beam, fill='#e8af63', width=5, joint='curve')
    for (rectangle, size, anchor) in (arch, body):
        board.alpha_composite(section(paint, rectangle, size), anchor)
    return board.crop(board.getbbox())


def painted_panels(views, check):
    outputs = []
    item = 4126
    east, north, _, south = views[item]
    east, north, south = (centaur(cel, heading) for cel, heading in ((east, 0), (north, 1), (south, 3)))
    views[item] = [east, north, ImageOps.mirror(east), south]
    for heading, cel in (('east', east), ('north', north), ('south', south)):
        path = HERE / 'panels' / str(item) / f'{heading}.png'
        outputs.append({'itemId': item, 'heading': heading, **ATLAS['IO']['png_write'](path, cel, check)})
    ATLAS['IO']['json_write'](HERE / 'panel-evidence.json', {'nativePanelArtwork': outputs}, check)
    return views


if __name__ == '__main__':
    ATLAS['main'](HERE, (2280, 3943, 3958, 4126), MASTER_SHA256,
                  alpha_floor=88, crop_alpha=144, normalize=True,
                  row_edges=(0, 350, 713, 1031, 1448), margin=6, panel_views=painted_panels)
