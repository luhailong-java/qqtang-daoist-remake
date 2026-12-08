"""Draw the silver-spined greatsword with an independent native swing echo."""

from pathlib import Path
import runpy

from PIL import Image, ImageChops, ImageFilter


HERE=Path(__file__).resolve().parent
FRAME=runpy.run_path(str(HERE.parent/'spring-native-flame-blade-and-illusion-staff-v1/prepare.py'))
Sprite, PROPS, MOTION, FIT, MASK, segment=(FRAME[k] for k in (
    'Sprite','PROPS','MOTION','FIT','MASK','segment'))
NIGHT='#39284f'
STEEL='#786d83'
FROST='#e5dce7'
EDGE='#bca8cc'
AMETHYST='#8458a7'
PALE='#dcb4ed'
BRASS='#ae8651'
GOLD='#efd096'


def body(sprite, apex, end, width, light):
    p=lambda t,o=0:segment(apex,end,t,o*width)
    def fill(points,color):
        sprite.polygon(tuple(p(t,o) for t,o in points),color)

    def line(points,color,size):
        sprite.line(tuple(p(t,o) for t,o in points),color,size)

    fill(((0,0),(.085,-3.7),(.222,-5.45),(.51,-6.5),(.728,-7.05),(.814,-5.85),
          (.875,-2.28),(.882,2.28),(.813,5.4),(.72,7.0),(.49,6.5),(.21,5.2),(.08,3.4)),NIGHT)
    fill(((0,0),(.094,-2.6),(.225,-4.8),(.516,-5.7),(.733,-6.3),(.773,-3.78),
          (.80,-.86),(.747,-.86),(.515,-.60),(.216,-.46),(.082,-.29)),FROST)
    fill(((.007,.35),(.098,3),(.221,4.50),(.516,5.5),(.717,6.13),(.777,4.43),
          (.806,1.51),(.693,1.64),(.46,1.53),(.248,1.2),(.091,.81)),STEEL)
    fill(((.116,-.93),(.245,-2.7),(.521,-3.53),(.698,-3.85),(.749,-2.14),(.753,1.92),
          (.69,4.38),(.52,4.05),(.30,3.29),(.167,1.35)),AMETHYST)
    line(((.102,-.48),(.257,-.52),(.436,-.71),(.613,-.94),(.737,-1.07)),PALE,.82)
    line(((.08,-1.46),(.268,-4.33),(.535,-5.06),(.727,-5.54)),EDGE,.65)
    line(((.181,1.37),(.248,2.57),(.291,.5),(.338,2.78),(.389,.84),(.439,3.19),
          (.487,1),(.537,3.51),(.584,1.13),(.644,3.71),(.70,1.77)),light,1.23)
    fill(((.74,-7.34),(.727,-4.61),(.776,-2.94),(.792,-1.8),(.782,0),(.795,1.82),
          (.774,3.2),(.735,4.75),(.747,7.30),(.798,4.68),(.825,3.52),
          (.856,1.90),(.853,-2.10),(.823,-3.60),(.804,-4.70)),BRASS)
    line(((.749,-6.61),(.782,-4.39),(.798,-2.50),(.805,0),(.800,2.3),
          (.794,3.97),(.755,6.44)),GOLD,1.36)
    sprite.oval(p(.810),2.4*width,2.45*width,AMETHYST,GOLD,.75)
    sprite.oval(p(.804,-.57),.75,.90,PALE)
    line(((.837,0),(.958,0)),NIGHT,4.18*width)
    for t in (.854,.888,.925):
        line(((t,-1.89),(t+.021,1.68)),BRASS,.90)
    fill(((.942,0),(.954,-2.8),(.969,-5.85),(.990,-4.5),(.999,0),
          (.989,4.39),(.965,5.73),(.951,2.6)),STEEL)
    line(((.965,-4.62),(.980,-2.3),(.987,0),(.982,2.36),(.970,4.47)),GOLD,1.07)


def trace(sprite, apex, end, width, opacity):
    p=lambda t,o=0:segment(apex,end,t,o*width)
    outer=((0,0),(.10,-3.7),(.307,-6.04),(.54,-6.60),(.722,-7.2),
           (.802,-5.7),(.847,-2.1),(.916,-2.2),(.962,-5.7),(1.0,0),
           (.967,4.7),(.920,2.45),(.852,2.40),(.797,5.4),
           (.725,7.2),(.54,6.64),(.30,5.8),(.10,3.5))
    sprite.polygon(tuple(p(t,o) for t,o in outer),(99,72,138,opacity))
    inner=((.025,0),(.17,-2.6),(.40,-3.86),(.71,-4.55),(.78,-2.1),
           (.80,1.6),(.72,4.45),(.43,3.94),(.16,2.22))
    sprite.polygon(tuple(p(t,o) for t,o in inner),(146,94,183,max(0,opacity-9)))
    sprite.line(tuple(p(t,o) for t,o in ((.06,-1.05),(.23,-3.65),(.48,-4.94),(.73,-5.55),
                                        (.82,-2.26),(.931,-2.28),(.965,-4.18))),
                (216,182,231,opacity),1.35)
    for t in (.271,.412,.56,.697):
        sprite.line((p(t-.026,-1.9),p(t+.027,1.99)),(191,119,233,opacity),1.08)


def pose(src,direction,beat,offset,scale,wing_width):
    w,h=src.size
    alpha=MASK(src,128)
    whole=alpha.getbbox()
    first=whole[1]
    upper=alpha.crop((0,first,w,first+min(3,h-first))).getbbox()
    tx=(upper[0]+upper[2]-.9)/2
    ox,oy=offset
    side=direction in (0,2)
    if side:
        tilt=h*.175
        if direction==2:
            tilt=-tilt
    else:
        tilt=0
    bottom=whole[3]-.7
    tip=(tx+ox,first+.24+oy)
    tail=(tx+tilt+ox,bottom+oy)
    sprite=Sprite(src.size)
    if (side and w>24) or (not side and beat>0):
        aura=Sprite(src.size)
        shadow=Sprite(src.size)
        spread_left=max(0,tail[0]-.2)
        spread_right=max(0,w-tail[0]-.7)
        for sign,radius in ((-1,spread_left),(1,spread_right)):
            if side and radius<4:
                continue
            extent=(.90 if side else .968)*radius
            y=first+(h*.05 if beat in (1,2) else h*.041)
            peak=(tx+sign*extent*wing_width+offset[0]*.35,y+oy*.45)
            low=(tail[0]-sign*extent*(.20 if side else .52),bottom-(h*.008 if side else h*.105))
            opacity=(0,179,203,223,111,94)[beat]
            trace(aura,peak,low,scale*.92,max(0,opacity-33))
            trace(shadow,peak,low,scale*.78,opacity)
        sprite.art.alpha_composite(aura.art.filter(ImageFilter.GaussianBlur(1.48*FRAME['SCALE'])))
        sprite.art.alpha_composite(shadow.art)
    body(sprite,tip,tail,scale,(PALE,'#dca0e2','#e7a8eb','#e7b6f0','#db9cde','#d6afe8')[beat])
    return sprite.finish()


def candidate(_art,src,row,_item,direction,beat,limits,cache):
    reference=[MASK(src,k) for k in MOTION['LEVELS']]
    if not reference[0].getbbox():
        return Image.new('RGBA',src.size), {'projection':'transparent slot'}
    alpha=src.getchannel('A')
    cap=Image.new('L',src.size,255)
    for _,level,face,_ in limits:
        support=alpha.point(lambda a:255 if a>=level else 0)
        forbidden=ImageChops.multiply(face,ImageChops.invert(support))
        cap=ImageChops.darker(cap,forbidden.point(lambda a:level-15 if a else 255))
    key=(direction,beat,src.size,reference[1].tobytes())
    if key not in cache:
        reach=(.87,1.0,1.18) if src.width>23 else (1.0,)
        cache[key]=[(pose(src,direction,beat,(x,0),size,wing),(x,0),size,wing)
                    for x in (0,-.9,.9,-1.65,1.65)
                    for size in (.84,.94,1.05,1.15)
                    for wing in reach]
    best=None
    for raw,offset,size,wing in cache[key]:
        sprite=raw.copy()
        sprite.putalpha(ImageChops.darker(raw.getchannel('A'),cap))
        score=FIT['evaluate'](sprite,reference,limits,row['pixelMode'])
        if score is not None and (best is None or score>best[0]):
            best=score,sprite,offset,size,wing
    if best is None or best[0]<.48:
        raise ValueError(f'Audit frame {row["index"]}: sword and echo overlap {best[0] if best else 0:.3f}')
    score,image,offset,size,wing=best
    return image,{'projection':'silver blade, purple inlay, and painted swing echo',
                  'silhouetteScore':round(score,4),'offset':offset,'bodyWidth':size,'echoSpread':wing}


if __name__=='__main__':
    MOTION['render'].__globals__['choose_pose']=candidate
    PROPS['main'](HERE,(2107,),__doc__)
