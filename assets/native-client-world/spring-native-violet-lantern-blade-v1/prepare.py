"""Paint a rose-violet energy blade with a separate four-direction light bank."""

import math
from pathlib import Path
import runpy

from PIL import ImageFilter, ImageOps


HERE=Path(__file__).resolve().parent
COMMON=runpy.run_path(str(HERE.parent/'spring-native-crossed-jade-and-opera-flags-v1/prepare.py'))
FRAME=COMMON['FRAME']
Sprite, segment=(FRAME[k] for k in ('Sprite','segment'))
MOTION, PROPS=(COMMON[k] for k in ('MOTION','PROPS'))
PULSE=(1.0,.94,.35,1.0,.96,.46)


def paint(size,direction,beat,offset,width):
    w,h=size
    if direction in (2,3):
        return ImageOps.mirror(paint(size,0 if direction==2 else 1,beat,(-offset[0],offset[1]),width))
    dx,dy=offset
    weak=beat==2 and w<60
    grip=(w-(7.6 if weak else 8.2)+dx,(4.65 if weak else 5.45)+dy)
    point=(w*.082+dx,h-(3.35 if weak else 5.1)+dy)
    p=lambda t,o=0:segment(grip,point,t,o*width)
    strength=PULSE[beat]
    spread=(1.0,.96,.78,1.0,.97,.80)[beat]
    oscillation=math.sin(beat*math.tau/6)
    aura=Sprite(size)
    curtain=Sprite(size)
    solid=Sprite(size)
    def shape(sprite,points,color):
        sprite.polygon(tuple(p(t,o) for t,o in points),color)

    def line(sprite,points,color,thick):
        sprite.line(tuple(p(t,o) for t,o in points),color,thick)

    for sign in (-1,1):
        def wake(v):
            return v*sign*spread

        broad=((-.02,0),(.13,wake(4.85)),(.22,wake(6.1)),(.36,wake(10.3)),
               (.41,wake(11.95)),(.53,wake(8.9)),(.66,wake(8.7)),
               (.74,wake(6.2)),(.85,wake(5.7)),(.94,wake(3.45)),(1.0,0))
        alpha=round(99+54*strength)
        shape(aura,broad,(145,104,221,alpha))
        bolts=((.08,wake(.57)),(.221,wake(4.7)),(.306,wake(4.68)),(.361,wake(8.87)),
               (.448,wake(7.4)),(.403,wake(10.3)),(.544,wake(7.2)),(.627,wake(6.3)),
               (.674,wake(4.3)),(.726,wake(4.05)),(.838,wake(3.82)),(.98,0))
        shape(curtain,bolts,(161,123,229,round(168*strength)))
        line(curtain,((.178,wake(5.15)),(.326,wake(4.81)),(.375,wake(7.82)),
                      (.505,wake(6.08)),(.548,wake(7.1)),(.644,wake(5.6)),
                      (.81,wake(3.96)),(.914,wake(1.94))),
             (210,178,246,round(154*strength)),1.56)
        line(curtain,((.239,wake(1.25)),(.415,wake(4.85)),(.48,wake(5.39)),
                      (.619,wake(4.22)),(.724,wake(2.88)),(.887,wake(.94))),
             (226,198,255,round(174*strength)),2.62)
        if beat not in (2,5):
            for j,(t,v) in enumerate(((.242,4.33),(.404,7.05),(.542,5.57),(.692,4.37))):
                t+=oscillation*(.031 if j%2 else -.022)
                o=wake(v)
                shape(curtain,((t-.035,o),(t,o-.95),(t+.036,o),(t,o+.95)),
                      (242,220,255,190-j*9))
    # Hand-authored light and steel stay on separate layers, including the weak pulses.
    halo = Sprite(size)
    halo.art.alpha_composite(aura.art.filter(ImageFilter.GaussianBlur(2.25*FRAME['SCALE'])))
    haze=curtain.art.filter(ImageFilter.GaussianBlur((1.72 if weak else .35)*FRAME['SCALE']))
    halo.art.alpha_composite(haze)
    if weak:
        halo.art.putalpha(halo.art.getchannel('A').point(lambda value:min(112,round(value*.88))))
    spine=.81 if weak else 1.0
    core=((.204,0),(.261,-1.98),(.371,-1.71),(.623,-1.15),(.820,-.61),(.997,0),
          (.823,.71),(.619,1.30),(.366,1.89),(.263,2.32))
    shape(solid,tuple((t,o*spine) for t,o in core),(172,126,216,221))
    white=((.244,-.18),(.292,-1.1),(.410,-.91),(.820,-.35),(1.,0),(.817,.44),
           (.398,1.24),(.272,1.24))
    shape(solid,tuple((t,o*spine) for t,o in white),(245,226,255,255))
    line(solid,((.290,-.23),(.43,-.34),(.659,-.17),(.934,0)),(255,246,255,249),.82)
    line(solid,((.002,0),(.075,.03),(.174,0),(.201,0)),'#30293d',3.26*width)
    line(solid,((.005,-.41),(.075,-.43),(.17,-.40)),'#a17ba6',1.17)
    for j,t in enumerate((.041,.071,.101,.131)):
        line(solid,((t,-1.28),(t+.013,1.42)),'#784f72' if j%2 else '#c398bd',.64)
    solid.oval(p(.009),1.23*width,1.29*width,'#dbb377','#916741',.73)
    shape(solid,((.147,-3.85),(.173,-4.21),(.196,-2.43),(.221,-1.84),
                 (.228,.18),(.221,2.29),(.191,2.8),(.171,4.08),(.149,3.8),
                 (.157,2.37),(.180,1.13),(.174,-.85),(.160,-2.12)), '#35605e')
    line(solid,((.165,-3.46),(.184,-2.30),(.210,-1.08),(.213,.89),(.188,2.4),
                (.166,3.5)),'#a4d4c5',1.21)
    solid.oval(p(.2),1.44*width,1.26*width,'#6cafa4','#dfbc72',.77)
    solid.oval(p(.213,-.46),.49,.55,'#f1f6e0')
    halo.art.alpha_composite(solid.art)
    return halo.finish()


def choose(_art,src,row,_item,direction,beat,limits,cache):
    picture,record=COMMON['fit_paint'](paint,src,row,direction,beat,limits,cache)
    return picture,{'projection':'cold silver edge, lavender flashes and jade hilt',**record}


if __name__=='__main__':
    MOTION['render'].__globals__['choose_pose']=choose
    PROPS['main'](HERE,(4511,),__doc__)
