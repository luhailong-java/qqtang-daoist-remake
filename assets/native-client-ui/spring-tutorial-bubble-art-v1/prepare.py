"""Build the original Spring bubble guide and verify its export bytes."""

import argparse
import json
import runpy
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
WRITER = ROOT / 'assets/effects/spring-bubble-break-v1/prepare.py'
SHARED = runpy.run_path(str(WRITER))
MASTER = HERE / 'backdrop-master.png'
GUIDE_SIZE = (640, 480)
GRID = (110, 108)
CELL = 84
RESAMPLE = Image.Resampling.LANCZOS
JADE = '#255849'
JADE_DEEP = '#173e34'
LIME = '#b8cdb0'
GOLD = '#bca168'
IVORY = '#fff6dd'

ACTUAL_ART_INPUTS = (
    'assets/ui/spring-festival-v1/arena/master-v1.png',
    'assets/ui/spring-festival-entry-controls-v1/startup/startup-4x3.png',
)
SPRITES = {
    'bubble': 'assets/effects/bubbles/bomb-1/00.png',
    'frontal': 'assets/characters/classics-independent-battle-v1/guan-yu/s.png',
    'back': 'assets/characters/classics-independent-battle-v1/guan-yu/n.png',
    'trapped': 'assets/characters/classics-independent-trapped-v1/guan-yu.png',
    'teammate': 'assets/characters/classics-independent-battle-v1/lin-chong/e.png',
    'needle': 'assets/runtime/battle-props-20261112/needle.png',
    'rescued': 'assets/effects/spring-festival-player-events-v1/rescued.png',
}
PAGES = (
    ('01-bubble-and-escape', 'Place and escape', '放糖泡，离开爆炸线路',
     '空格放下糖泡。爆开前用方向键或 WASD 离开横、竖爆炸线路。'),
    ('02-team-rescue', 'Teammate rescue', '相邻队友营救',
     '糖泡困住队友后，等火焰散开，从安全方向走到队友正相邻的一格。'),
    ('03-needle-escape', 'Needle escape', '持针时可以自救',
     '先拾取针道具。被困且针仍在道具栏时，按 1 消耗一枚针解除困泡。'),
)


def evidence(path):
    return SHARED['identify'](path, path.read_bytes())


def live_source():
    receipt = MASTER.with_name(MASTER.name + '.generation.json')
    metadata = json.loads(receipt.read_text(encoding='utf-8-sig'))
    source = evidence(MASTER)
    if source['sha256'] != metadata['sha256'] or metadata['references'] != list(ACTUAL_ART_INPUTS):
        raise ValueError('Backdrop bytes or actual generation inputs differ')
    if metadata['model_requested'] != 'gpt-image-2.6-sunburst' or metadata['quality_requested'] != 'max':
        raise ValueError('Recorded generation parameters differ')
    with Image.open(MASTER) as artwork:
        if artwork.size != (1536, 1024):
            raise ValueError(f'Unexpected source art dimensions: {artwork.size}')
        if artwork.mode == 'RGBA' and artwork.getchannel('A').getextrema() != (255, 255):
            raise ValueError('Paper backing must be opaque')
        fitted = ImageOps.fit(artwork.convert('RGB'), GUIDE_SIZE, method=RESAMPLE).convert('RGBA')
    return fitted, {
        **source, 'receipt': evidence(receipt), 'prompt': evidence(HERE / 'backdrop-prompt.txt'),
        'actualReferences': [evidence(ROOT / value) for value in ACTUAL_ART_INPUTS],
    }


def center(column, row):
    return GRID[0] + CELL * column + CELL // 2, GRID[1] + CELL * row + CELL // 2


def read_sprites():
    result = {}
    for key, name in SPRITES.items():
        with Image.open(ROOT / name) as raster:
            image = raster.convert('RGBA')
        bounds = image.getchannel('A').getbbox()
        if bounds is None:
            raise ValueError(f'Invisible guide sprite: {name}')
        result[key] = image.crop(bounds)
    return result


def place(back, raster, point, fit):
    image = ImageOps.contain(raster, (fit, fit), method=RESAMPLE)
    x, y = point
    back.alpha_composite(image, (x-image.width//2, y-image.height//2))


def cell(back, column, row, fill):
    x, y = center(column, row)
    bounds = (x-CELL//2+3, y-CELL//2+3, x+CELL//2-3, y+CELL//2-3)
    ImageDraw.Draw(back).rounded_rectangle(bounds, radius=7, fill=fill, outline=GOLD, width=2)
    return bounds


def hazard(back, column, row):
    block = Image.new('RGBA', (CELL-6, CELL-6), '#efd4b9')
    draw = ImageDraw.Draw(block)
    last = block.width - 1
    for offset in range(-last, last, 15):
        draw.line((offset, last, offset+last, 0), fill='#d9a485', width=3)
    alpha = Image.new('L', block.size, 0)
    ImageDraw.Draw(alpha).rounded_rectangle((0, 0, last, last), radius=6, fill=255)
    block.putalpha(alpha)
    x, y = center(column, row)
    left, top = x-CELL//2+3, y-CELL//2+3
    back.alpha_composite(block, (left, top))
    ImageDraw.Draw(back).rounded_rectangle((left, top, left+last, top+last), 6, outline='#ac6c56', width=2)


def grid(back, fill_special=None):
    x, y = GRID
    border = (x-12, y-12, x+5*CELL+12, y+3*CELL+12)
    ImageDraw.Draw(back).rounded_rectangle(border, radius=25, fill=JADE_DEEP, outline='#d8af6c', width=4)
    for row in range(3):
        for col in range(5):
            cell(back, col, row, '#e8d8b3' if (row+col)%2 else '#f1e4c5')
    if fill_special is not None:
        col, row = fill_special
        cell(back, col, row, LIME)


def arrow(back, path, color=JADE):
    draw = ImageDraw.Draw(back)
    draw.line(path, fill=IVORY, width=13, joint='curve')
    draw.line(path, fill=color, width=7, joint='curve')
    px, py = path[-2]
    x, y = path[-1]
    length = abs(x-px) + abs(y-py)
    dx, dy = (x-px)//length, (y-py)//length
    points = ((x+5*dx, y+5*dy), (x-13*dx+10*dy, y-13*dy-10*dx),
              (x-13*dx-10*dy, y-13*dy+10*dx))
    draw.polygon(points, fill=color, outline=IVORY, width=2)


def team_dot(back, point):
    draw = ImageDraw.Draw(back)
    x, y = point
    draw.ellipse((x-8, y-8, x+8, y+8), fill='#9c3d35', outline='#fff1cf', width=2)
    draw.polygon(((x,y-4),(x+4,y),(x,y+4),(x-4,y)), fill='#fff1cf')


def key_cap(back, x, y, number=False):
    draw = ImageDraw.Draw(back)
    width = 36 if number else 70
    draw.rounded_rectangle((x-width//2,y-20,x+width//2,y+22), radius=9, fill=JADE_DEEP, outline='#e5c58b', width=3)
    if number:
        draw.text((x, y+1), '1', fill=IVORY, font=ImageFont.load_default(size=27), anchor='mm')
    else:
        draw.line(((x-17,y-3),(x-17,y+6),(x+17,y+6),(x+17,y-3)), fill=IVORY, width=3)


def placement(back, art):
    grid(back, (3,0))
    for row in range(3):
        for col in range(5):
            if col == 2 or row == 1:
                hazard(back, col, row)
    x, y = center(2,1)
    arrow(back, [(x+36,y), (x+84,y), (x+84,y-50)])
    place(back, art['bubble'], (x,y), 57)
    place(back, art['back'], center(3,0), 66)
    key_cap(back, 320, 411)


def team(back, art):
    grid(back, (1,1))
    trap_x, trap_y = center(2,1)
    friend_x, friend_y = center(1,1)
    old_x, old_y = center(1,2)
    arrow(back, [(old_x,old_y+9),(friend_x,friend_y+37)])
    place(back, art['teammate'], (friend_x,friend_y-4), 62)
    place(back, art['trapped'], (trap_x,trap_y-3), 65)
    team_dot(back, (friend_x,friend_y+29))
    team_dot(back, (trap_x,trap_y+30))


def needle(back, art):
    draw = ImageDraw.Draw(back)
    for center_x in (201, 439):
        draw.rounded_rectangle((center_x-90,130,center_x+90,334), radius=23,
                               fill=JADE_DEEP, outline='#d8af6c', width=4)
        draw.rounded_rectangle((center_x-76,144,center_x+76,320), radius=13,
                               fill='#e8d8b3', outline=GOLD, width=2)
        for y in (184, 276):
            draw.line((center_x-74, y, center_x+74, y), fill='#c9b788', width=2)
        draw.rounded_rectangle((center_x-44,186,center_x+44,274), radius=6,
                               fill='#f5ebd0', outline='#c9b788', width=2)
    place(back, art['trapped'], (201,230), 76)
    place(back, art['rescued'], (439,229), 111)
    place(back, art['frontal'], (439,231), 70)
    arrow(back, [(292,255),(347,255)])
    place(back, art['needle'], (320,186), 46)
    key_cap(back, 320, 306, number=True)


def guide_sheet(plates):
    contact = Image.new('RGB', (1008, 282), JADE_DEEP)
    draw = ImageDraw.Draw(contact)
    font = ImageFont.load_default(size=15)
    for index, (page, plate) in enumerate(zip(PAGES, plates, strict=True)):
        x = 12+332*index
        draw.text((x+160, 17), page[1], fill=IVORY, anchor='mm', font=font)
        contact.paste(plate.resize((320, 240), RESAMPLE), (x, 29))
    return contact


def main(check):
    back, provenance = live_source()
    art = read_sprites()
    plates = []
    atlas = Image.new('RGB', (1920, 480))
    exports = []
    for index, ((slug, _, title, caption), draw_page) in enumerate(zip(PAGES, (placement, team, needle), strict=True)):
        canvas = back.copy()
        draw_page(canvas, art)
        if canvas.getchannel('A').getextrema() != (255,255):
            raise ValueError(f'Unexpected alpha in {slug}')
        plate = canvas.convert('RGB')
        top_left = (640*index,0)
        atlas.paste(plate, top_left)
        plates.append(plate)
        exports.append({**SHARED['png'](HERE/f'{slug}.png', plate, check),
                        'id': slug, 'title': title, 'caption': caption,
                        'atlasRectXYWH': (*top_left,*GUIDE_SIZE)})
    if len({record['sha256'] for record in exports}) != len(PAGES):
        raise ValueError('Guide pages must be distinct')
    atlas_path = HERE/'guide-atlas.png'
    atlas_record = SHARED['png'](atlas_path, atlas, check)
    with Image.open(atlas_path) as decoded:
        for record, plate in zip(exports, plates, strict=True):
            x, y, w, h = record['atlasRectXYWH']
            if decoded.crop((x,y,x+w,y+h)).tobytes() != plate.tobytes():
                raise ValueError('Guide atlas differs from standalone drawing')
    behavior_path = HERE/'behavior-proof.json'
    observed = json.loads(behavior_path.read_bytes())
    if observed['observed'] != {'orthogonalBlast': True, 'placementEscapePath': [[8,6],[9,6],[9,5]],
                                'diagonalAdjacentRescue': False, 'sameTeamOrthogonalRescue': True,
                                'needlePickupAndConsumption': True}:
        raise ValueError('Guide rule proof differs from drawn example')
    guide = {'schemaVersion': 1, 'target': 'independent-classic-in-game-guide',
             'source': provenance, 'pages': exports, 'atlas': atlas_record,
             'buildDependencies': [evidence(WRITER)],
             'compositionInputs': {name: evidence(ROOT/path) for name, path in SPRITES.items()},
             'contactAt320x240': SHARED['png'](HERE/'contact.png', guide_sheet(plates), check),
             'ruleEvidence': evidence(behavior_path), 'ruleReproduction': evidence(HERE/'check-behavior.mjs'),
             'runtimeAdopted': False, 'qbvCandidate': False, 'userVisualAccepted': False}
    SHARED['write'](HERE/'manifest.json', (json.dumps(guide, indent=2, ensure_ascii=False)+'\n').encode(), check)
    print('Three distinct 640x480 plates, exact atlas crops, 320x240 contact, bound classic behavior evidence')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    main(parser.parse_args().check)
