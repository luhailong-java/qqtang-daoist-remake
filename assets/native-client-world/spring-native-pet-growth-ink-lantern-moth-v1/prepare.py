"""Draw an original ink-silk lantern moth from the fixed Pet25023 growth pair."""

import argparse
from pathlib import Path
import runpy
from PIL import ImageDraw


HERE=Path(__file__).resolve().parent
BASE=runpy.run_path(str(HERE/'air.py'))
art,shade,translated,outline_line,oval,eye=(BASE[k] for k in ('art','shade','translated','outline_line','oval','eye'))
STYLE={
    'coloredSilkWingSections':'assets/items/wing-adornments/spirit-wings-a/25-orchid-butterfly-wings.png',
    'cellanLanternConstruction':'assets/characters/motion-generated/transformations/avatar-45-cloud-lantern-spirit/qa/master-ivory.jpg',
}
TURQUOISE=('#658981','#c1cba1','#566d74')
INDIGO=('#655873','#ae8c9f','#58495f')
AMBER=('#c99163','#fff0b5','#a87c66')
JADE=('#4a8474','#a9c5a0','#51716a')
FRAME=('#a37d51','#dfc180','#84664c')
ANGLES=(-12,9,29,14,-25,-37)
LIFTS=(0,-2,-5,0,4,6)


def wing(pic,x,y,sign,phase,adult,near):
    angle=ANGLES[phase]
    span=(53 if adult else 43)+(phase%3)*3
    if not near:
        span=round(span*.68)
    spread=sign*span
    rise=-28-angle
    upper=[(x,y),(x+spread*.47,y+rise*.75),(x+spread*.92,y+rise),
           (x+spread,y+rise*.34),(x+spread*.78,y+8),(x+spread*.22,y+16)]
    shade(pic,upper,*(INDIGO if adult else TURQUOISE),poly=True)
    pen=ImageDraw.Draw(pic)
    pen.line([(x+sign*4,y+3),(x+spread*.44,y+min(-7,rise*.35)),(x+spread*.82,y+rise*.75)],
             fill='#d0c59c',width=4,joint='curve')
    if adult:
        lower=[(x,y+8),(x+spread*.80,y+17),(x+spread*.98,y+32),(x+spread*.65,y+53),
               (x+spread*.40,y+46),(x+spread*.17,y+27)]
        shade(pic,lower,*TURQUOISE,poly=True)
        oval(pic,(x+spread*.69,y+28),(20,16),FRAME)
        pen.arc((min(x+spread*.65,x+spread*.36),y+19,max(x+spread*.65,x+spread*.36),y+38),
                 32,250,fill='#8ca989',width=3)
    else:
        oval(pic,(x+spread*.73,y-7),(16,12),FRAME)


def lantern_moth(model,angle,phase,moving):
    p=art()
    grown=model==46
    side=angle=='east'
    back=angle=='north'
    bob=LIFTS[phase]
    u=123 if side else 120
    wing_y=128+bob
    if side:
        wing(p,118,wing_y-10,1,(phase+1)%6,grown,False)
        wing(p,110,wing_y,-1,phase,grown,True)
    else:
        wing(p,94,wing_y,-1,phase,grown,True)
        wing(p,147,wing_y,1,(phase+1)%6 if moving else phase,grown,True)
    for sign in (-1,1):
        if side and sign==1:
            continue
        root=(u+sign*11,99+bob)
        filament=[root,(root[0]+sign*8,65+bob),(root[0]+sign*(13+phase),48+bob)]
        outline_line(p,filament,'#e2ca8b','#a38d60',5)
        oval(p,filament[-1],(11,10),FRAME if grown else JADE)
    w=44 if grown else 37
    head=[(u-w,107+bob),(u-w+8,92+bob),(u+w-8,92+bob),(u+w,109+bob),
          (u+w-3,148+bob),(u+w-12,168+bob),(u-w+12,168+bob),(u-w+2,152+bob)]
    shade(p,head,*AMBER,poly=True)
    pen=ImageDraw.Draw(p)
    for x in (u-w+12,u+w-12):
        pen.arc((x-15,99+bob,x+15,166+bob),90,267,fill='#cfa175',width=3)
    oval(p,(u,101+bob),(2*w+5,17),JADE)
    oval(p,(u,166+bob),(2*w-3,16),FRAME)
    if grown:
        oval(p,(u,102+bob),(24,21),FRAME)
        oval(p,(u,100+bob),(13,11),JADE)
    if back:
        pen.line([(u-15,120+bob),(u,131+bob),(u+16,120+bob),(u,146+bob),(u-15,120+bob)],
                 fill='#cfa96c',width=4,joint='curve')
    else:
        for x in ([u+14] if side else [u-17,u+18]):
            eye(p,x,131+bob,'#76614c',phase==3 and not moving)
        m=u+(21 if side else 0)
        pen.arc((m-9,142+bob,m+9,154+bob),23,153,fill='#886b58',width=3)
    drift=ANGLES[phase]*(.40 if moving else .20)
    knot=[(u,172+bob),(u-3+drift*.4,187+bob),(u+drift,209+bob)]
    outline_line(p,knot,'#e3bd82','#a48366',6)
    leaf=translated([(-7,-8),(7,-9),(14,15),(3,23),(-9,19)],u+drift,205+bob)
    shade(p,leaf,*(INDIGO if grown else JADE),poly=True)
    return p


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--check',action='store_true')
    BASE['build'](HERE,'New ink-silk lantern moth for Pet25023',(25023,45,46),lantern_moth,STYLE,cli.parse_args().check)
