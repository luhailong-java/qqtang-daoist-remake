"""Paint Jade Silk Drake and rebuild pet89's two verified pet90 suffixes."""

import argparse
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
ASSEMBLY = runpy.run_path(str(HERE.parent/'spring-native-pet-growth-jade-frost-tiger-v1/spliced.py'))
BASE = ASSEMBLY['BASE']
art, shade, translated, outline_line, oval = (
    BASE[name] for name in ('art', 'shade', 'translated', 'outline_line', 'oval')
)
REFERENCES = {
    'jadeScalesAndColourFamily': 'assets/items/entry-effects/world-1658/1658-auspicious-jade-dragon.png',
    'lightWingMembranesAndRibs': 'assets/items/wing-adornments/spirit-wings-a/133-jade-cicada-wings.png',
}
SCALE = ('#457b74', '#a6c5a8', '#3c615d')
DEEP = ('#375c61', '#75998c', '#354f56')
PEARL = ('#b2ab8f', '#f5dead', '#898a7c')
WING = ('#8faba1', '#dfe5bd', '#667f80')
FAR = ('#648987', '#a4c3aa', '#537276')
GOLD = ('#a78559', '#e9cd93', '#806c53')
PLUM = ('#865b69', '#c98b8e', '#754e62')
PACE = (0, 13, 22, -4, -20, -11)
BOB = (0, -3, -5, 0, 3, 5)
FAN = (1, .93, .83, .96, 1, .89)


def windows(cel, _has_shadow):
    body = BASE['primary_bbox'](cel)
    mask = Image.new('L', cel.size)
    mask.putdata([255 if r == g == b == 0 and a in (51, 77) else 0
                  for r,g,b,a in cel.get_flattened_data()])
    shadow = mask.getbbox()
    if not body or not shadow or body[1] >= shadow[1]:
        raise ValueError('Missing native drake body or ground position')
    return body, shadow


def membrane(pic, x, y, sign, phase, adult, side, far):
    extension = FAN[phase]*(1 if adult else .84)
    rise = BOB[phase]*2.5

    def place(dx, dy):
        return (x + sign*dx*extension, y + dy + rise*dx/82)

    ribs = [(0, 4), (16, -19), (44, -46), (70, -54), (81, -42), (76, -20),
            (71, 1), (57, -8), (47, 10), (37, 4), (25, 23), (11, 15)]
    if side:
        ribs = [(a*.87,b) for a,b in ribs]
    shade(pic, [place(a,b) for a,b in ribs], *(FAR if far else WING), poly=True)
    d = ImageDraw.Draw(pic)
    for root, mid, tip in (((1,5),(27,-27),(70,-54)), ((10,9),(33,-9),(69,0)),
                           ((13,13),(30,2),(47,10)), ((7,20),(17,12),(24,22))):
        d.line([place(*point) for point in (root,mid,tip)], fill='#6f9c91' if far else '#f1dfae', width=5, joint='curve')
    if adult and not far:
        stud = place(45,-43)
        oval(pic, stud, (18, 16), GOLD)


def coil_tail(pic, x, y, side, rear, phase, grown):
    if not side and not rear:
        return
    sway = PACE[phase]*.32
    if side:
        knots = [(x - 34,y + 12), (x - 56,y + 27), (x - 76,y + 26), (x - 94 - sway,y + 11),
                 (x - 103 - sway,y + (2 if grown else 13))]
    else:
        knots = [(x, y + 20), (x + 14, y + 34), (x + 27 + sway,y + 39),
                 (x + 48 + sway,y + 45), (x + 65,y + (33 if grown else 45))]
    outline_line(pic, knots, '#89ad99', '#4c7775', 19 if grown else 14)
    for ax,ay in knots[1:]:
        oval(pic,(ax,ay - 5),(17 if grown else 12,13),DEEP)
    tx,ty = knots[-1]
    fin = [(-8,5),(-16,-7),(-9,-20),(5,-19),(14,-8),(11,3),(1,14)]
    shade(pic, translated(fin,tx,ty), *(PLUM if grown else FAR), poly=True)


def pads(pic, x, y, side, phase, moving, far, adult):
    stride = PACE[phase]*(1 if moving else .26)
    for sign in (-1,1):
        gait = stride*sign*(1 if far else -1)
        root = (x + sign*(37 if side else 26), y)
        toe = (root[0] + gait*(.91 if side else .28), (217 if far else 234) - max(0,gait)*.58)
        knee = (root[0] - gait*.15, toe[1] - (22 if adult else 18))
        outline_line(pic,[root,knee,toe],'#83a895','#4a706e',17 if adult else 15)
        oval(pic,(toe[0] + (4 if side else 0),toe[1]),(34 if adult else 30,18),PEARL if not far else FAR)
        d = ImageDraw.Draw(pic)
        for dx in (-5,3):
            d.line((toe[0]+dx,toe[1]-1,toe[0]+dx+1,toe[1]+6),fill='#87a193',width=3)


def muzzle(pic, x, y, side, rear, grown, phase, moving):
    for sign in (-1, 1):
        hx = x + (sign*28 if not side else sign*19)
        sway = BOB[phase]*sign*.62
        horn = [(0,8),(-8,-9),(-2,-24),(10,-41+sway),(19,-34+sway),(11,-14),(10,3)] if grown else [
            (-3,6),(-6,-11),(1,-26+sway),(12,-22),(15,-7),(8,4)]
        shade(pic,[(hx+sign*a,y-22+b) for a,b in horn],*GOLD,poly=True)
    profile = [(-52,-5),(-43,-24),(-27,-37),(3,-36),(26,-24),(40,-21),(58,-10),(62,12),
               (45,26),(20,29),(-6,37),(-40,22)] if side else [
               (-52,-8),(-37,-30),(-15,-40),(22,-40),(42,-30),(56,-8),(50,11),(31,33),
               (0,42),(-29,32),(-48,15)]
    shade(pic, translated(profile,x,y),*SCALE,poly=True)
    crown = [(-26,-11),(-29,-23),(-12,-39),(-1,-32),(10,-45),(21,-37),(35,-24),(31,-11),(3,-1)]
    shade(pic,translated(crown,x,y-10),*DEEP,poly=True)
    d = ImageDraw.Draw(pic)
    if rear:
        d.arc((x-30,y-15,x+32,y+22),28,155,fill='#b2c1a6',width=5)
        return
    snout = (x + (37 if side else 0),y+18)
    oval(pic,snout,(57 if side else 79,35),PEARL)
    for ex in ([x+29] if side else [x-26,x+26]):
        if phase == 4 and not moving:
            d.arc((ex-10,y-14,ex+10,y+9),204,340,fill='#5e545c',width=4)
        else:
            oval(pic,(ex,y-3),(20,22),GOLD)
            d.ellipse((ex-5,y-11,ex+5,y+5),fill='#504e60')
            d.ellipse((ex-5,y-9,ex,y-4),fill='#fff1d2')
    nx = snout[0] + (16 if side else 0)
    d.ellipse((nx-9,y+9,nx+8,y+17),fill='#766d6d')
    d.arc((nx-15,y+14,nx+14,y+29),11,163,fill='#8d7974',width=4)
    if grown:
        oval(pic,(x+(17 if side else 0),y-27),(17,16),PLUM)


def drake(model, angle, phase, moving):
    pic = art()
    side,rear = angle in ('east','west'), angle=='north'
    grown = model==90
    x,y = (115 if side else 120),161 + BOB[phase]*(1 if moving else .52)
    if side:
        membrane(pic,x+27,y-15,-1,phase,grown,True,True)
    else:
        membrane(pic,x-32,y-17,-1,phase,grown,False,rear)
        membrane(pic,x+32,y-17,1,phase,grown,False,not rear)
    coil_tail(pic,x+(16 if side else 4),y,side,rear,phase,grown)
    pads(pic,x,y+18,side,phase,moving,True,grown)
    oval(pic,(x,y+15),(135 if side else 101,76 if grown else 69),SCALE)
    if not rear:
        oval(pic,(x+(31 if side else 0),y+17),(58,69),PEARL)
    for off in (-28,-6,17):
        plate=[(-13,-6),(-5,-16),(10,-13),(16,0),(7,11),(-8,8)]
        shade(pic,translated(plate,x+off,y-7),*DEEP,poly=True)
    pads(pic,x+(8 if side else 0),y+25,side,phase,moving,False,grown)
    if side:
        membrane(pic,x-17,y-10,-1,phase,grown,True,False)
    hx,hy = (151 if side else 120), y-(39 if grown else 28)
    muzzle(pic,hx,hy,side,rear,grown,phase,moving)
    if grown:
        clasp=[(-17,-4),(-7,-10),(14,-7),(17,3),(7,14),(-11,9)]
        shade(pic,translated(clasp,hx- (3 if side else 0),hy+40),*GOLD,poly=True)
    return ImageOps.mirror(pic) if angle=='west' else pic


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    ASSEMBLY['MOTION']['make_windows'] = lambda _ground_rgb: windows
    ASSEMBLY['build'](HERE,25054,89,'Jade Silk Drake',(261400,263008),drake,REFERENCES,parser.parse_args().check)
