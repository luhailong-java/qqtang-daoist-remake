"""Separate the painted lion hood from its ruby and tassel dye materials."""

from pathlib import Path
import runpy

from PIL import Image, ImageChops, ImageOps


HERE = Path(__file__).resolve().parent
ATLAS = runpy.run_path(str(HERE.parent / 'spring-native-festival-caps-mascot-skins-v1/prepare.py'))
IO, CAP = (ATLAS[key] for key in ('IO', 'CAP'))


def red(color):
    r, g, b = color[:3]
    return r >= 64 and r - g >= 24 and r - b >= 22 and abs(g - b) < 52


def cut(picture, area):
    w, h = picture.size
    return picture.crop(tuple(round(d*f) for d, f in zip((w,h,w,h),area,strict=True)))


def pigment(picture):
    paint = picture.copy()
    extracted = Image.new('L',picture.size)
    extracted.putdata([px[3] if red(px) else 0 for px in picture.get_flattened_data()])
    paint.putalpha(extracted)
    return paint


def material_cut(front, region):
    material = pigment(cut(front,region))
    occupied = material.getchannel('A').point(lambda value: 255 if value >= 80 else 0).getbbox()
    if not occupied:
        raise ValueError('The generated lion hood has an empty red ornament region')
    return material.crop(occupied)


def crown(cel, bottom, left, right):
    head = cut(cel,(0,0,1,bottom))
    # Keep the original alpha when the ruby is detached for native placement.
    # Gold-tinted color fills the underlying setting rather than exposing the
    # actor's hair through a hole where the generated ruby was originally drawn.
    for y in range(round(head.height*.24)):
        for x in range(round(head.width*left),round(head.width*right)):
            r,g,b,a = head.getpixel((x,y))
            if a and r >= 88 and g < r*.64 and abs(g-b) < 34:
                head.putpixel((x,y),(r,round(r*.73),round(r*.40),a))
    occupied = head.getchannel('A').point(lambda value: 255 if value >= 80 else 0).getbbox()
    return head.crop(occupied)


def artwork(original):
    provenance = HERE/'generation.json'
    receipt = IO['read'](provenance)
    if not receipt['transparentBackgroundRequested'] or original not in receipt['actualInputs']:
        raise ValueError('The generated lion hood did not use its matching original project inventory painting')
    CAP['checked_path'](original)
    master = CAP['checked_path'](receipt['localMaster'])
    with Image.open(master) as plain:
        painted, bounds = ATLAS['isolate_wide_profile'](plain,433)
    east, north, _, face = painted
    jewel = material_cut(face,(.37,.0,.64,.24))
    silk = material_cut(face,(.12,.83,.37,1))
    side = crown(east,.80,.54,.82)
    rear = crown(north,.86,.35,.65)
    south = crown(face,.78,.37,.64)
    return (side,rear,ImageOps.mirror(side),south), (jewel,silk), {
        'record':IO['record'](provenance),'atlasWindows':bounds}


def material_at(cel, size):
    return cel.convert('RGBa').resize(size,Image.Resampling.LANCZOS).convert('RGBA')


def accrual(stock, materials, facing, phase):
    """Place fresh pigment using the registered dye bank's small geometry windows."""
    jewel, silk = materials
    support = stock.getchannel('A')
    matte = support.point(lambda value: 255 if value >= 32 else 0)
    neck = min(20, stock.height)
    ruby_box = matte.crop((0,0,stock.width,neck)).getbbox()
    if ruby_box is None:
        raise ValueError('The registered dye bank no longer contains an upper ruby area')
    left,top,right,bottom = ruby_box
    canvas = Image.new('RGBA',stock.size)
    canvas.alpha_composite(material_at(jewel,(right-left,bottom-top)),(left,top))
    lower = matte.crop((0,neck,stock.width,stock.height))
    occupied = lower.getbbox()
    hangers = []
    if occupied:
        x0,_,x1,_ = occupied
        pivot = (x0+x1)//2
        banks = ((x0,pivot),(pivot,x1)) if facing == 3 else ((x0,x1),)
        for start,end in banks:
            bounds = lower.crop((start,0,end,lower.height)).getbbox()
            if bounds is None:
                continue
            l,t,r,b = bounds
            hangers.append([start+l,neck+t,start+r,neck+b])
            canvas.alpha_composite(material_at(silk,(r-l,b-t)),(start+l,neck+t))
    pigment_alpha = pigment(canvas).getchannel('A')
    delta = (0,3,-5,0,6,-3)[phase]
    pixels = canvas.convert('RGB').point(lambda value: max(0,min(255,value+delta))).convert('RGBA')
    pixels.putalpha(pigment_alpha)
    dye = pixels.copy()
    dye.putalpha(ImageChops.darker(pigment_alpha,support))
    # The undyed silk has a continuous strip between the dyed ribs. The ruby
    # follows the separate dye window, which pins the native clasp movement.
    pixels.paste(dye.crop((0,0,stock.width,neck)),(0,0))
    return pixels, dye, {'ruby':list(ruby_box),'silk':hangers}
