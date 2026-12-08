"""Use registered original companion crops to author matched native stage poses."""

import argparse
from math import cos, hypot, sin
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps, ImageStat


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = runpy.run_path(str(HERE.parent / 'spring-native-catalog-pets-next-v1/prepare.py'))
IO, CODEC, WORLD, FIRST, AUDIT = (BASE[k] for k in ('IO', 'CODEC', 'WORLD', 'FIRST', 'AUDIT'))
ICON_MANIFEST = ROOT / 'assets/native-client-ui/extra-icons-v1/manifest.json'
# Per-original crop coordinates for rear material and the visible near-side facial sector.
# All coordinates are relative to the original sprite's transparent trim.
PROFILES = {
    8: {'swatch': (.18,.63,.24,.77), 'face': (.18,.35,.81,.78), 'near': (.45,.39,.79,.74)},
    10: {'swatch': (.22,.78,.33,.85), 'face': (.25,.39,.78,.88), 'near': (.43,.48,.78,.82), 'flame': True},
    12: {'swatch': (.64,.79,.74,.86), 'face': (.19,.42,.80,.86), 'near': (.41,.47,.77,.82), 'flame': True},
    14: {'swatch': (.22,.60,.29,.66), 'face': (.17,.40,.80,.79), 'near': (.45,.41,.77,.75)},
    18: {'swatch': (.17,.44,.23,.55), 'face': (.16,.19,.84,.74), 'near': (.39,.24,.83,.75)},
    109: {'swatch': (.14,.71,.21,.80), 'face': (.16,.40,.86,.94), 'near': (.44,.48,.80,.86), 'rabbit': True},
    110: {'swatch': (.15,.69,.23,.79), 'face': (.16,.37,.86,.78), 'near': (.43,.46,.82,.76), 'rabbit': True},
    125: {'swatch': (.19,.38,.28,.48), 'face': (.16,.51,.84,.83), 'near': (.47,.54,.81,.80)},
}
ORDER = BASE['SIDES']


def rect(image, values):
    return tuple(round(x * image.size[i % 2]) for i, x in enumerate(values))


def open_image(source):
    path = WORLD['verified'](source)
    with Image.open(path) as painting:
        raw = painting.convert('RGBA')
        alpha = raw.getchannel('A').point(lambda a: max(0,(a-32)*255//223))
        raw.putalpha(alpha)
        return raw.crop(alpha.getbbox())


def material_pattern(sprite, profile):
    swatch = sprite.crop(rect(sprite,profile['swatch'])).filter(ImageFilter.GaussianBlur(.85))
    average = ImageStat.Stat(swatch).mean[:3]
    if swatch.getchannel('A').getextrema()[1] < 160:
        raise ValueError('Painted body swatch lacks enough visible material')
    sample = swatch.load()
    w, h = sprite.size
    material = Image.new('RGBA',sprite.size)
    pixels = material.load()
    for y in range(h):
        for x in range(w):
            u, v = x/(w-1), y/(h-1)
            a = int((x*.56+y*.20+4*sin(y/7))%swatch.width)
            b = int((y*.69+x*.12+3*cos(x/9))%swatch.height)
            highlight = max(0, 1-hypot((u-.32)*1.66,(v-.41)*1.70))
            shadow = max(0, hypot((u-.5)*1.62,(v-.43)*1.5)-.52)
            level = 36*highlight - 39*shadow
            grain = .19 if profile.get('flame') else .24
            pixels[x,y] = tuple(max(0,min(255,round(v*grain+m*(1-grain)+level)))
                                for v,m in zip(sample[a,b][:3],average,strict=True))+(255,)
    return material.filter(ImageFilter.GaussianBlur(1.10))


def ellipse_mask(sprite, bounds, fade, expand=.0):
    a,b,c,d = bounds
    return BASE['smooth_mask'](sprite.size, rect(sprite,(a-expand,b-expand,c+expand,d+expand)),fade)


def angles(front, profile):
    w, h = front.size
    alpha = front.getchannel('A')
    back = front.copy()
    covering = ellipse_mask(front,profile['face'], 4, .095)
    material = material_pattern(front, profile)
    material.putalpha(ImageChops.multiply(alpha,covering))
    back.alpha_composite(material)
    if profile.get('rabbit'):
        # Fur is visible on the rear of both tall ears. Keep bows and mount
        # points below the ear base using a separate short mask for each ear.
        for bounds in [(-.02,-.02,.43,.43),(.57,-.02,1.02,.43)]:
            ear = material_pattern(front,profile)
            ear.putalpha(ImageChops.multiply(alpha,ellipse_mask(front,bounds,4)))
            back.alpha_composite(ear)
    back.putalpha(alpha)
    near = front.copy()
    near.putalpha(ImageChops.multiply(alpha,ellipse_mask(front,profile['near'],2)))
    bounds = near.getchannel('A').getbbox()
    face = near.crop(bounds)
    width = round(face.width * .81)
    face = face.convert('RGBa').resize((width,face.height),Image.Resampling.LANCZOS).convert('RGBA')
    side = back.copy()
    side.alpha_composite(face,(min(w-width,round(w*.53)),bounds[1]))
    side.putalpha(alpha)
    return {'east': side,'north': back,'south': front}


def swing(picture, amount):
    if not amount:
        return picture
    # Shift the top more strongly than the lowest edge. A clear margin
    # prevents ears, leaves, and live flames from being cropped at extremes.
    w, h = picture.size
    padding = round(w*.18)
    premul = Image.new('RGBa',(w+2*padding,h))
    premul.paste(picture.convert('RGBa'),(padding,0))
    transformed = premul.transform(premul.size,Image.Transform.AFFINE,
        (1,amount,-amount*h,0,1,0),resample=Image.Resampling.BICUBIC).convert('RGBA')
    return transformed.crop(transformed.getchannel('A').getbbox())


def frame_art(picture, stock, phase, profile, moving):
    amount = (0,.055,.095,-.055,-.087,.035)[phase]
    if profile.get('flame'):
        amount *= 2.05
    elif not moving:
        amount *= .72
    adjusted = swing(picture,amount)
    out = BASE['fit'](adjusted,stock,phase)
    return out


def render_bank(raw, model, native, action, profile, painted, check):
    before, _ = CODEC['inspect_native'](raw,metadata_only=True)
    declared = 16 if model==14 and action=='stand' else 24
    ver, mode = (65536,3) if model < 77 else (65537,8)
    canvas = [37,45] if model==14 and action=='walk' else [100,100]
    if (before['frameCount'],before['directions'],before['declaredCanvas'],before['version'],
        before['trailingByteLength']) != (declared,4,canvas,ver,0):
        raise ValueError('Unexpected fixed companion frame register')
    if any(f['empty'] or f['pixelMode']!=mode for f in before['frames']):
        raise ValueError('Unsupported fixed companion plane')
    source = [CODEC['decode_native_frame'](raw,f) for f in before['frames']]
    order = FIRST['aliases'](source)
    stride = declared//4
    cels = {}
    for i, stock in enumerate(source):
        d,phase = divmod(i,stride)
        if order[i] < i:
            cels[i] = cels[order[i]]
        elif d==2:
            near = i-2*stride
            if stock.size!=source[near].size or stock.tobytes()!=ImageOps.mirror(source[near]).tobytes():
                raise ValueError('Fixed companion lateral views are no longer mirrored')
            cels[i] = ImageOps.mirror(cels[near])
        else:
            cels[i] = frame_art(painted[ORDER[d]],stock,phase,profile,action=='walk')
    binary, after, frames = CODEC['replace_frames'](raw,cels)
    decoded = [image for _,image in frames]
    if FIRST['aliases'](decoded)!=order:
        raise ValueError(f'{model} {action}: a repeated or unfamiliar phase collapsed')
    if IO['framing'](raw,before['frames']) != IO['framing'](binary,after['frames']):
        raise ValueError('Native companion frame structure changed')
    output = []
    folder = HERE/str(model)/action
    contact = Image.new('RGB',(stride*112,4*115),'#33483b')
    labels = ImageDraw.Draw(contact)
    for i,(f,image) in enumerate(frames):
        pane = Image.new('RGBA',(100,100),'#456250')
        pane.alpha_composite(image,tuple(f['frameOffset']))
        x,y = i%stride*112,i//stride*115
        labels.text((x+5,y+2),f'{model} {ORDER[i//stride]} {i:02}',fill='#fff2da')
        contact.paste(pane,(x+4,y+13))
        output.append({'index':i,**IO['png_write'](folder/f'{i:02}.png',image,check)})
    pin = {'nativePath': native,'sourceSha256': IO['digest'](raw),'sourcePacked':False,'sourceLoose':True}
    route = {**pin, **IO['write'](folder/Path(native).name,binary,check), 'frames':output,
             'contact':IO['png_write'](folder/'contact.png',contact,check)}
    return route,{**pin,'metadata':before}


def load_icons():
    icons = IO['read'](ICON_MANIFEST)['items']
    return {
        k:next(row for row in icons if row['nativePath']==f'res/uiRes/icon/pet/pet{k}.img')['frames'][0]['derivedFrom']
        for k in PROFILES
    }


def build(check):
    items, contracts, originals, model_art, rejected = [], [], {}, [], []
    chosen = load_icons()
    prefix = AUDIT['PREFIX']
    registry = IO['read'](ROOT/'references/qqtang-item-data/catalog.json')
    with ZipFile(WORLD['SHARED']['ARCHIVE']) as archive:
        inputs = AUDIT['audited_inputs'](archive)
        all_types = AUDIT['levels'](inputs['config/PetCfg.ini'])
        types = {k:v for k,v in all_types.items() if set(v.values()) & PROFILES.keys()}
        by_model = {row['modelId']:row for row in AUDIT['world_records'](archive,types,{})}
        for model, profile in PROFILES.items():
            icon = chosen[model]
            art = {'original':icon['paintedCell'],'provenance':icon['provenance'],
                   'modelLevels':{k:{lvl:n for lvl,n in v.items() if n==model} for k,v in types.items() if model in v.values()}}
            bank, opening, source = [],[],{}
            orientations = angles(open_image(icon['paintedCell']),profile)
            try:
                for (action,entry) in zip(('stand','walk'),by_model[model]['paths'],strict=True):
                    native = f'object/pet/pet{model}_{action}.img'
                    if entry['nativePath']!=native or tuple(entry['sourceSha256ByLane'])!=('loose',):
                        raise ValueError('Fixed companion path is not unshadowed loose art')
                    raw = archive.read(prefix+native)
                    row, proof = render_bank(raw,model,native,action,profile,orientations,check)
                    bank.append(row)
                    opening.append(proof)
                    source[native]=raw
            except ValueError as error:
                rejected.append({'modelId':model,'reason':str(error)})
                continue
            items.extend(bank)
            contracts.extend(opening)
            originals.update(source)
            model_art.append({'modelId':model,**art})
    overlay = HERE/'overlay'
    src = IO['json_write'](overlay/'source-contract.json',{'schemaVersion':1,'sourceArchiveSha256': registry['sourceArchiveSha256'],
        'items':contracts},check)
    art = IO['json_write'](overlay/'art-evidence.json',{'items':model_art,'fixedInputs':AUDIT['PINS'],
        'heldForReview':rejected},check)
    manifest = overlay/'manifest.json'
    record = IO['json_write'](manifest,{'schemaVersion':1,'purpose':__doc__,'sourceContract':src,'artEvidence':art,'items':items},check)
    WORLD['exercise'](manifest,record,originals,items,check)
    print(f'{len(items)} pet paths; {sum(len(item["frames"]) for item in items)} slots; {rejected}')


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    args=parser.parse_args()
    build(args.check)
