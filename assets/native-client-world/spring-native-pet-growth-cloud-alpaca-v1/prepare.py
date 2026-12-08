"""Draw two sizes of cloud alpaca with separate native body and ground windows."""

import argparse
from pathlib import Path
import runpy

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
BASE = runpy.run_path(str(HERE.parent / 'spring-native-pet-growth-bamboo-drum-v1/ground.py'))
art, shade, translated, outline_line, oval = (
    BASE[name] for name in ('art', 'shade', 'translated', 'outline_line', 'oval')
)
REFERENCES = {
    'creamFleeceJadeBrocadeAndBell': 'assets/items/petcards/icons/28040-cloud-alpaca-card.png',
}
WOOL = ('#d0b18d', '#fff2d2', '#90775f')
FACE = ('#e4c39f', '#fff5dc', '#ac8d73')
FAR = ('#a78976', '#dac2a4', '#88695f')
HOOF = ('#74584c', '#ad886a', '#694f49')
EAR = ('#cb9985', '#f5c5aa', '#ac7e70')
JADE = ('#548273', '#b0cdb0', '#4a7269')
SILK = ('#80a494', '#dce3bb', '#5f887b')
GOLD = ('#ad7e49', '#f1d98b', '#936950')
STEP = (0, 14, 23, 4, -20, -12)
BOB = (0, -3, -5, -1, 2, 4)


def stock_windows(cel):
    opacity = cel.getchannel('A')
    body = opacity.point(lambda value: 255 if value >= 244 else 0).getbbox()
    shadow = opacity.point(lambda value: 255 if value == 183 else 0).getbbox()
    if not body or not shadow or shadow[1] < body[1] + (body[3] - body[1])*0.75:
        raise ValueError('Alpaca model and semitransparent ground plane must have separate windows')
    return body, shadow


def fit(artwork, source):
    (left, top, right, bottom), (sx, sy, sr, sb) = stock_windows(source)
    result = Image.new('RGBA', source.size)
    ImageDraw.Draw(result).ellipse((sx, sy, sr - 1, sb - 1), fill=(37, 55, 48, 88))
    layer = BASE['sized'](BASE['trim'](artwork), right - left, bottom - top)
    result.alpha_composite(layer, (left, top))
    return result


def hooves(canvas, anchors, near, phase, moving, side, grown):
    end_y = 228 if near else 216
    fur = WOOL if near else FAR
    for i, (x, y) in enumerate(anchors):
        sign = 1 if near == bool(i) else -1
        stride = STEP[phase]*sign if moving else 0
        toe = (x + stride*(.92 if side else .22), end_y - max(0, stride)*.46)
        bend = ((x + toe[0])/2 - (6 if side and i else 0), toe[1] - (27 if grown else 20))
        outline_line(canvas, [(x, y), bend, toe], fur[1], fur[2], 12 if grown else 15)
        oval(canvas, (toe[0] + (4 if side else 0), toe[1]), (22, 15), HOOF)
        ImageDraw.Draw(canvas).line((toe[0] + 1, toe[1] - 1, toe[0] + 1, toe[1] + 4), fill='#674d45', width=3)


def fleece(canvas, x, y, width, height):
    clouds = [(-.49, .07), (-.47, -.23), (-.28, -.43), (-.06, -.49), (.18, -.43),
              (.43, -.25), (.48, .04), (.40, .28), (.23, .45), (-.06, .50), (-.31, .39), (-.45, .24)]
    body = [(x + dx*width, y + dy*height) for dx, dy in clouds]
    shade(canvas, body, *WOOL, poly=True)
    pen = ImageDraw.Draw(canvas)
    for dx, dy, r in ((-.31, -.12, .14), (-.13, -.24, .14), (.08, -.25, .12), (.29, -.12, .11),
                      (-.24, .10, .10), (-.02, .14, .13), (.22, .13, .12)):
        cx, cy = x + dx*width, y + dy*height
        rad = r*width
        pen.arc((cx - rad, cy - rad*.8, cx + rad, cy + rad*.8), 165, 315, fill='#f5deb6', width=4)


def head(canvas, x, y, side, rear, grown, phase, moving):
    for sign in (-1, 1):
        ex = x + sign*(35 if not side else 25) - (9 if side else 0)
        ear_bob = BOB[phase]*sign*.45
        contour = [(0, 0), (5, -24), (12 + ear_bob, -44), (21 + ear_bob, -46),
                   (25, -35), (22, -15), (14, 5)]
        shade(canvas, [(ex + sign*dx, y - 14 + dy) for dx, dy in contour], *WOOL, poly=True)
        if not rear:
            inset = [(6, -9), (12, -25), (18 + ear_bob, -36), (20, -27), (17, -12)]
            shade(canvas, [(ex + sign*dx, y - 14 + dy) for dx, dy in inset], *EAR, poly=True)

    fleece(canvas, x, y + 8, 104 if grown else 111, 83)
    if rear:
        return
    fx = x + (18 if side else 0)
    oval(canvas, (fx, y + 20), (71 if side else 78, 61), FACE)
    d = ImageDraw.Draw(canvas)
    for ix in ([fx + 8] if side else [fx - 23, fx + 23]):
        if phase == 4 and not moving:
            d.arc((ix - 9, y + 4, ix + 9, y + 21), 210, 340, fill='#77564e', width=4)
        else:
            d.ellipse((ix - 10, y + 4, ix + 10, y + 25), fill='#694f46')
            d.ellipse((ix - 6, y + 13, ix + 6, y + 22), fill='#b88461')
            d.ellipse((ix - 6, y + 6, ix, y + 12), fill='#fff4d1')
        d.ellipse((ix - 9, y + 25, ix + 8, y + 30), fill='#e1ab94')
    nx = fx + (22 if side else 0)
    d.ellipse((nx - 7, y + 24, nx + 7, y + 32), fill='#8e6257')
    d.arc((nx - 10, y + 28, nx + 10, y + 41), 9, 170, fill='#a87a67', width=3)
    if grown:
        clasp = [(-11, 0), (0, -12), (11, 0), (0, 13)]
        shade(canvas, translated(clasp, fx + (5 if side else 0), y - 19), *GOLD, poly=True)
        oval(canvas, (fx + (5 if side else 0), y - 19), (10, 10), JADE)


def scarf(canvas, x, y, side, rear, grown, phase, moving):
    knot = y + 28
    cuff = [(-28, -13), (-7, -7), (22, -15), (29, -8), (26, 4), (4, 11), (-20, 7)]
    shade(canvas, translated(cuff, x, y), *JADE, poly=True)
    if not grown and rear:
        return
    dx = STEP[phase]*.42 if moving else BOB[phase]*.45
    bow = [(-15, -4), (2, -5), (10, 4), (17 + dx, 28), (4 + dx, 19), (-3 + dx, 26), (-5, 8)]
    shade(canvas, translated(bow, x - (17 if side else 0), y - 3), *SILK, poly=True)
    if not rear:
        x += 15 if side else 3
        outline_line(canvas, [(x, knot - 18), (x + dx*.3, knot - 3)], '#b69a6a', '#846a56', 5)
        oval(canvas, (x + dx*.3, knot), (21 if grown else 17, 18 if grown else 15), GOLD)
        d = ImageDraw.Draw(canvas)
        d.arc((x - 7 + dx*.3, knot - 5, x + 9 + dx*.3, knot + 6), 35, 160, fill='#8d6d55', width=3)


def alpaca(model, angle, phase, moving):
    canvas = art()
    side, rear = angle == 'east', angle == 'north'
    grown = model == 44
    y = (171 if grown else 175) + (BOB[phase] if moving else phase - 2)
    x = 101 if side else 120
    if side or rear:
        tx = 49 if side else x + BOB[phase]
        fleece(canvas, tx, y + (2 if side else 12), 39, 28)
    hooves(canvas, ((x - (25 if side else 19), y + 7), (x + (35 if side else 19), y + 9)),
            False, phase, moving, side, grown)
    fleece(canvas, x, y + 4, 122 if side else 87, 76 if grown else 70)
    hooves(canvas, ((x - (33 if side else 25), y + 26), (x + (38 if side else 25), y + 26)),
            True, phase, moving, side, grown)
    hx = 152 if side else x
    hy = y - (94 if grown else 80)
    neck = hx - (12 if side else 0)
    oval(canvas, (neck, y - 37), (59 if grown else 65, 108 if grown else 94), WOOL)
    if not rear:
        oval(canvas, (neck + (9 if side else 0), y - 27), (37, 76), FACE)
    scarf(canvas, neck, y - 56, side, rear, grown, phase, moving)
    head(canvas, hx, hy, side, rear, grown, phase, moving)
    return canvas


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    # The shared bank renderer normally treats this shadow's alpha as body.
    # Substitute the two-window projection only in this loader instance.
    BASE['bank'].__globals__.update(source_boxes=stock_windows, fit=fit)
    BASE['build'](HERE, 'Cloud alpaca stages for Pet25028', ((25028,), 43, 44), alpaca,
                  REFERENCES, parser.parse_args().check)
