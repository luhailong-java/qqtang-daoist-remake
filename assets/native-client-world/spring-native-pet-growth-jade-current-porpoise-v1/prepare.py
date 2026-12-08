"""Paint the Jade Current Porpoise's two native swimming stages."""

import argparse
from pathlib import Path
import runpy

from PIL import ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
NATIVE = runpy.run_path(str(HERE/'external_suffix.py'))
BASE = NATIVE['BASE']
art, shade, translated, outline_line, oval = (
    BASE[name] for name in ('art','shade','translated','outline_line','oval')
)
REFERENCES = {
    'projectFinShapesAndWaterColoredSkin': 'assets/creatures/spring-native-crab-fish-role144-v1/30098-motion.png',
    'projectTealJadeAndRippleHighlights': 'assets/items/entry-effects/world-1658/1658-auspicious-jade-dragon.png',
}
JADE = ('#4c8d83','#b2d8b5','#426e73')
DEEP = ('#376c75','#77a9a4','#3d6671')
FAR = ('#528b91','#a8ccc0','#426f7f')
CREAM = ('#b6bbad','#ffecc6','#91a7a5')
GOLD = ('#b28955','#edd397','#927450')
ROSE = ('#b17d89','#eaa9a1','#966f87')
INK = ('#495e70','#7c8e94','#495c71')
SWIM = (0, 10, 18, -3, -16, -8)
BOB = (0,-3,-6,0,3,4)


def fluke(pic,x,y,side,rear,grown,phase,moving):
    sweep=SWIM[phase]*(1 if moving else .57)
    if side:
        spine=[(x-18,y+6),(x-48,y+9),(x-74,y+5-sweep*.82), (x-91,y-3-sweep)]
    else:
        spine=[(x,y+20),(x+8,y+12),(x+9+sweep*.41,y-19),(x+8+sweep*.51,y-40-sweep*.66)]
    outline_line(pic,spine,'#88b7aa','#56898c',17 if grown else 11)
    ox,oy=spine[-1]
    fan=[(-7,2),(-28,-4),(-39,-18),(-34,-31),(-23,-24),(-11,-17),(0,-14),(11,-20),
         (28,-22),(33,-10),(25,1),(8,9)]
    if side:
        fan=[(dx*.72,dy) for dx,dy in fan]
    shade(pic,[(ox+dx+(sweep*dy*.014),oy+dy) for dx,dy in fan],*(DEEP if rear else JADE),poly=True)
    d=ImageDraw.Draw(pic)
    d.line([(ox-21,oy-14),(ox-7,oy-4),(ox+12,oy-6),(ox+23,oy-14)],fill='#b6d1b7',width=4,joint='curve')


def fin(pic,x,y,sign,side,phase,adult,foreground):
    sway=SWIM[phase]*sign
    scale=1 if adult else .80
    fin_outline=[(-7,1),(12,-12),(25,-8),(42,-2+sway*.42),(48,10+sway*.38),
                 (39,22+sway*.35),(24,28+sway*.29),(3,20),(-5,13)]
    if side:
        fin_outline=[(dx*.83,dy) for dx,dy in fin_outline]
    shade(pic,[(x+sign*dx*scale,y+dy) for dx,dy in fin_outline],*(JADE if foreground else FAR),poly=True)
    d=ImageDraw.Draw(pic)
    d.line([(x+sign*7,y+2),(x+sign*17,y+9),(x+sign*35,y+13+sway*.32)],fill='#c0dfbb',width=4,joint='curve')


def dorsal(pic,x,y,side,grown,phase):
    bend=SWIM[phase]*.42
    shape=[(-30,21),(-30,-6),(-17,-28),(-7+bend,-56 if grown else -37),
           (11+bend,-41 if grown else -27),(18,-11),(28,9),(22,20)]
    shade(pic,translated(shape,x-(14 if side else 0),y),*DEEP,poly=True)
    rib=[(-18,12),(-13,-11),(-1+bend,-33 if grown else -22),(8+bend,-18),(14,9)]
    shade(pic,translated(rib,x-(14 if side else 0),y+1),*FAR,poly=True)
    if grown:
        oval(pic,(x-(17 if side else 2),y+6),(18,17),GOLD)


def portrait(pic,x,y,side,rear,grown,phase,moving):
    shell=[(-42,-8),(-36,-27),(-14,-38),(11,-33),(34,-19),(54,-9),(66,0),
           (64,10),(49,19),(20,28),(-13,29),(-39,15)] if side else [
           (-57,-9),(-45,-30),(-18,-40),(17,-40),(45,-27),(60,-9),(55,13),(36,32),(5,43),(-30,35),(-52,16)]
    shade(pic,translated(shell,x,y),*JADE,poly=True)
    d=ImageDraw.Draw(pic)
    if rear:
        d.arc((x-39,y-20,x+43,y+27),26,145,fill='#bbd3b7',width=5)
        if grown:
            oval(pic,(x+2,y+16),(39,16),DEEP)
        return
    mx=x+(39 if side else 0)
    oval(pic,(mx,y+17),(56 if side else 94,28 if side else 43),CREAM)
    for px in ([x+28] if side else [x-27,x+25]):
        if phase==4 and not moving:
            d.arc((px-10,y-11,px+11,y+10),198,345,fill=INK[0],width=5)
        else:
            oval(pic,(px,y-1),(23 if grown else 21,25 if grown else 23),INK)
            d.ellipse((px-6,y-10,px+1,y-4),fill='#fff2d1')
        d.ellipse((px-9,y+14,px+7,y+20),fill='#e6b7a4')
    nx=mx+(15 if side else 0)
    d.arc((nx-16,y+12,nx+10,y+25),15,166,fill='#887f8b',width=4)
    if grown:
        oval(pic,(x+(11 if side else 0),y-27),(19,15),GOLD)
        oval(pic,(x+(10 if side else -1),y-27),(9,8),ROSE)


def porpoise(model,angle,phase,moving):
    pic=art()
    side,rear=angle in ('east','west'),angle=='north'
    grown=model==108
    y=143+BOB[phase]*(1 if moving else .55)
    x=117 if side else 120
    fluke(pic,x+23 if side else x,y,side,rear,grown,phase,moving)
    dorsal(pic,x,y-19,side,grown,phase)
    fin(pic,x+(17 if side else -40),y+13,-1,side,phase,grown,False)
    if not side:
        fin(pic,x+39,y+13,1,side,phase,grown,not rear)
    oval(pic,(x,y+8),(130 if side and grown else 110 if side else 103,74 if grown else 66),JADE)
    if side:
        oval(pic,(x+15,y+23),(100 if grown else 77,40),CREAM)
    if grown:
        for dx in (-34,-18,2):
            oval(pic,(x+dx,y-13+abs(dx)*.13),(17,11),DEEP)
    hx,hy=(151 if side else 120),y-3
    portrait(pic,hx,hy,side,rear,grown,phase,moving)
    if side:
        fin(pic,x+32,y+19,-1,True,phase,grown,True)
    return ImageOps.mirror(pic) if angle=='west' else pic


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    NATIVE['build'](HERE,porpoise,REFERENCES,parser.parse_args().check)
