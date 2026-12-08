"""Paint the fireblade and illusion staff with independent directional light and hardware."""

import math
from pathlib import Path
import runpy

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps


HERE=Path(__file__).resolve().parent
PROPS = runpy.run_path(str(HERE.parent/'spring-native-procession-props-v1/prepare.py'))
MOTION=PROPS['MOTION']
FIT, BACK, MASK = (MOTION[key] for key in ('FIT','BACK','MASK'))
SCALE=4


class Sprite:
    def __init__(self,size):
        self.size = size
        self.art = Image.new('RGBA',tuple(SCALE*n for n in size))
        self.draw = ImageDraw.Draw(self.art)

    def line(self, points, color, weight=1):
        self.draw.line(tuple(self.point(v) for v in points),fill=color,
                       width=max(1,round(weight*SCALE)),joint='curve')

    def polygon(self, points, color):
        self.draw.polygon(tuple(self.point(v) for v in points),fill=color)

    def oval(self, center, rx, ry, fill, edge=None, weight=1):
        x,y=center
        self.draw.ellipse((*self.point((x-rx,y-ry)),*self.point((x+rx,y+ry))),
                          fill=fill,outline=edge,width=max(1,round(weight*SCALE)))

    @staticmethod
    def point(pt):
        return tuple(round(n*SCALE) for n in pt)

    def finish(self):
        return self.art.convert('RGBa').resize(self.size,Image.Resampling.LANCZOS).convert('RGBA')


def segment(first,last,t,offset=0):
    dx,dy=last[0]-first[0],last[1]-first[1]
    length=math.hypot(dx,dy)
    return first[0]+dx*t+offset*dy/length, first[1]+dy*t-offset*dx/length


def sword(size,direction,beat,shift,thickness):
    w,h=size
    if direction==3:
        return ImageOps.mirror(sword(size,1,beat,(-shift[0],shift[1]),thickness))
    side=direction in (0,2)
    if side:
        first,last=(w*.647, h*.04),(w*.65,h*.953)
    else:
        first,last=(w*.085,h*.081),(w*.925,h*.962)
    first=first[0]+shift[0], first[1]+shift[1]
    last=last[0]+shift[0], last[1]+shift[1]
    p=lambda t,o=0: segment(first,last,t,o*thickness)
    scratch=Sprite(size)
    ghost,main=Sprite(size),Sprite(size)
    main.oval(p(.035),1.8 if side else 3.1,3.2,(113,47,32,255),(246,172,70,255),1)
    main.oval(p(.044,-.36),1.0 if side else 1.6,1.6,(219,72,50,255),(255,190,116,255),.62)
    main.line((p(.08),p(.30)),(82,44,38,255),2.7 if side else 4.1)
    for i in range(4):
        t=.103+i*.043
        main.line((p(t,-1.25),p(t+.013,1.25)),(211,148,83,255),.8)
    arm=2.85 if side else 5.8
    main.polygon((p(.24,-arm),p(.208,-arm*.74),p(.269,-arm*.42),p(.244,0),
                  p(.27,arm*.42),p(.208,arm*.74),p(.24,arm),p(.305,arm*.67),
                  p(.326,0),p(.306,-arm*.67)),(134,68,35,255))
    main.line((p(.241,-arm*.8),p(.289,-arm*.55),p(.277,0),p(.289,arm*.55),p(.241,arm*.8)),
              (255,201,111,255),1.35)
    gem=1.3 if side else 1.95
    main.oval(p(.283),gem,gem,(193,56,40,255),(244,157,93,255),.8)
    d=2.35 if side else 4.35
    flame=math.sin(beat*math.tau/6)
    for sign in (-1,1):
        ghost.polygon((p(.307),p(.381,sign*d*.8),p(.468,sign*d*(1.21+.12*flame)),
                       p(.410,sign*d*1.96),p(.556,sign*d*1.73),p(.627,sign*d*1.15),
                       p(.705,sign*d*1.62),p(.687,sign*d*2.08),p(.831,sign*d*1.1),
                       p(.913,sign*d*.87),p(1.0)),(247,92,35,106))
        main.polygon((p(.341),p(.482,sign*d*.76),p(.405,sign*d*1.28),p(.556,sign*d*1.20),
                      p(.622,sign*d*.64),p(.738,sign*d*.99),p(.696,sign*d*1.34),
                      p(.851,sign*d*.78),p(.96,sign*d*.24),p(1.0)),(243,118,45,190))
        main.line((p(.433,sign*d*.61),p(.493,sign*d*.79),p(.395,sign*d*(1.55+.13*flame))),
                  (255,167,59,205),.87)
    glow=ghost.art.filter(ImageFilter.GaussianBlur(.95*SCALE))
    scratch.art.alpha_composite(glow)
    main.polygon((p(.306),p(.391,-d*.91),p(.534,-d*.76),p(.726,-d*.49),p(.878,-d*.24),
                  p(1.0),p(.868,d*.28),p(.709,d*.54),p(.523,d*.77),p(.391,d*.95)),
                 (242,142,48,255))
    main.polygon((p(.321),p(.426,-d*.41),p(.789,-d*.18),p(.971),p(.648,d*.22),p(.405,d*.55)),
                 (255,217,110,255))
    main.line((p(.358),p(.608,-.2),p(.912)),(255,244,174,255),1.15)
    for index,t in enumerate((.37,.50,.60,.70,.81)):
        at=t+.024*math.sin(beat*math.tau/6+index)
        sign=1 if index%2 else -1
        spark=p(at, sign*d*(1.63+index*.06))
        main.oval(spark,.48+(index%2)*.11,.62,(255,168+index*8,78,178-index*16))
    scratch.art.alpha_composite(main.art)
    return scratch.finish()


def staff(size,direction,beat,shift,thickness):
    w,h=size
    if direction==3:
        return ImageOps.mirror(staff(size,1,beat,(-shift[0],shift[1]),thickness))
    side=direction in (0,2)
    halo_core=(w*(.48 if side else .662)+shift[0],h*(.28 if side else .365)+shift[1])
    tail=(w*(.885 if side else .065)+shift[0],h*(.952 if side else .948)+shift[1])
    p=lambda t,o=0: segment(halo_core,tail,t,o*thickness)
    outer=min(w*(.43 if side else .293),h*.27)*thickness
    tick=math.sin(beat*math.tau/6)
    scratch=Sprite(size)
    glow=Sprite(size)
    glow.oval(halo_core,outer,outer,None,(215,174,82,121),2.6)
    glow.oval(halo_core,outer*.88,outer*.88,None,(255,205,125,102),1.4)
    scratch.art.alpha_composite(glow.art.filter(ImageFilter.GaussianBlur(2.3*SCALE)))
    ring=Sprite(size)
    ring.oval(halo_core,outer*.93,outer*.93,None,(218,165,87,111),1.15)
    ring.oval(halo_core,outer*.83,outer*.83,None,(247,223,146,155),.9)
    for k in range(4):
        a=math.tau*(k*.25+.018*beat+.025)
        rx,ry=halo_core[0]+outer*.82*math.cos(a),halo_core[1]+outer*.82*math.sin(a)
        ring.polygon(((rx,ry-1.45),(rx+1,ry),(rx,ry+1.25),(rx-1,ry)),(255,209,118,206))
    scratch.art.alpha_composite(ring.art)
    main=Sprite(size)
    main.line((p(.14),p(.58),p(.92),p(1.0)),(97,60,43,255),4.45*thickness)
    main.line((p(.18,-.75),p(.68,-.65),p(.95,-.45)),(212,146,68,255),2.65*thickness)
    main.line((p(.28,.37),p(.60,.4),p(.88,.32)),(112,157,101,255),1.25*thickness)
    for i,t in enumerate((.31,.40,.52,.65,.84)):
        main.line((p(t,-1.58),p(t+.019,1.55)),(237,186+6*i,111,255),.88)
    main.oval(p(.94),2.7*thickness,2.6*thickness,(131,88,47,255),(241,181,100,255),1)
    tip=p(.971,1.6)
    main.polygon((p(.87,1.1),p(.927,2.3),tip,p(.967,5),p(.906,4.8)),(82,160,155,225))
    main.line((p(.9,1.95),p(.943,3.45),p(.968,4.6)),(186,230,185,230),.84)
    main.polygon((p(.28,-2.35),p(.175,-6.0),p(.071,-8.25),p(-.048,-7.4),
                  p(-.185,-4.2),p(-.254,1.0),p(-.12,.10),p(.001,-2.0),p(.117,-.2),
                  p(.187,2.35),p(.165,6.8),p(.28,2.75)),(121,75,45,255))
    main.polygon((p(.248,-2.6),p(.151,-5.65),p(.048,-6.72),p(-.07,-6.65),
                  p(-.176,-3.61),p(-.22,.03),p(-.104,-.75),p(.005,-.96),p(.127,1.25),
                  p(.158,3.05),p(.138,5.45),p(.239,2.75)),(222,159,75,255))
    main.line((p(-.19,-.90),p(-.112,-3.7),p(-.02,-5.73),p(.082,-5.22),p(.169,-3.23)),
              (255,219,143,255),1.7)
    stone=p(.032,.78)
    main.oval(stone,4.55*thickness,4.65*thickness,(111,60,52,255),(249,194,111,255),1.35)
    main.oval(stone,3.2*thickness,3.48*thickness,(195+round(14*tick),105,103,255),
              (239,153,132,255),.65)
    main.oval((stone[0]-1.0,stone[1]-1.35),1.06,1.13,(255,209,177,242))
    main.line((p(.22,1.05),p(.337,3.7),p(.466,4.9+.7*tick)),(207,134,73,230),1.15)
    main.polygon((p(.433,4.18+.7*tick),p(.482,4.56+.7*tick),p(.475,6.53+.7*tick),
                  p(.425,5.84+.7*tick)),(183,95,68,236))
    scratch.art.alpha_composite(main.art)
    return scratch.finish()


def candidate(art, src, row, item, direction, beat, limits, cache):
    reference=[MASK(src,k) for k in MOTION['LEVELS']]
    if not reference[0].getbbox():
        return Image.new('RGBA',src.size), {'projection':'transparent slot'}
    source_alpha=src.getchannel('A')
    cap=Image.new('L',src.size,255)
    for _,level,face,_ in limits:
        support=source_alpha.point(lambda a:255 if a>=level else 0)
        forbidden=ImageChops.multiply(face,ImageChops.invert(support))
        cap=ImageChops.darker(cap,forbidden.point(lambda a:level-15 if a else 255))
    key=(src.size,direction,beat,item)
    w,h=src.size
    factor=1 if w>42 else .75
    if key not in cache:
        painter=sword if item==198 else staff
        cache[key]=[(painter(src.size,direction,beat,(x,y),width),(x,y),width)
                    for x,y in ((0,0),(-factor,0),(factor,0),(0,-1),(0,1),
                                (-2*factor,0),(2*factor,0),(-factor,1),(factor,-1))
                    for width in (.89,1,1.10,1.20)]
    best=None
    for portrait,offset,width in cache[key]:
        safe=portrait.copy()
        safe.putalpha(ImageChops.darker(portrait.getchannel('A'),cap))
        score=FIT['evaluate'](safe,reference,limits,row['pixelMode'])
        if score is not None and (best is None or score>best[0]):
            best=score,safe,offset,width
    if best is None or best[0]<.48:
        raise ValueError(f'frame {row["index"]}: painted profile misses native mount; score {best[0] if best else 0:.3f}')
    score, safe, offset,width=best
    return safe,{'projection':'fire blade with separate ember trails' if item==198 else 'brass staff with rose stone and luminous seal',
                 'silhouetteScore':round(score,4),'localShift':offset,'widthFactor':width}


if __name__=='__main__':
    MOTION['render'].__globals__['choose_pose']=candidate
    PROPS['main'](HERE,(198,1549),__doc__)
