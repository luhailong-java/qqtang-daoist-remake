"""Compose the registered travel light from existing original painted filaments."""

import argparse
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageFilter, ImageOps

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PORTAL = runpy.run_path(str(HERE.parent/'spring-native-portal-transition-v1/prepare.py'))
FIT, IO, CODEC, READER, STOCK = (PORTAL[k] for k in ('FIT','IO','CODEC','READER','STOCK'))
FILL = PORTAL['TOOL']['place_opacity']
DONOR = HERE.parent/'spring-native-ground-lightning-v1/descending-bolt-master.png'
PALETTE = HERE.parent/'spring-native-portal-transition-v1/ring-master.png'
CROP_BOXES = ((248,25,289,83),(749,25,789,83),(1248,26,1288,84),(1174,661,1196,698))
THREAD_DIGEST = 'descending-bolt-master.png.generation.json'
PATH = 'object/magic/magic0035.img'
EMITTERS = (
    (.12,.48,.10,.54), (.24,.54,.13,.73), (.38,.49,.16,.79),
    (.48,.52,.17,.86), (.59,.47,.17,.82), (.73,.53,.13,.73), (.87,.49,.10,.64),
)


def donor_art():
    generation = DONOR.with_name(THREAD_DIGEST)
    if IO['record'](DONOR)['sha256'] != IO['read'](generation)['sha256']:
        raise ValueError('Original painted stroke source changed')
    with Image.open(DONOR) as source:
        elements = []
        for box in CROP_BOXES:
            tile = source.crop(box).convert('RGBA')
            matte = tile.getchannel('A').point(lambda a: 0 if a < 24 else a)
            cropped = matte.getbbox()
            if not cropped:
                raise ValueError('Blank filament or point source')
            signal = ImageOps.grayscale(tile)
            pigment = ImageOps.colorize(signal, black='#603519', white='#fff6c6')
            pigment.putalpha(matte)
            elements.append(pigment.crop(cropped))
    return elements


def compose(strokes, size, index):
    width, height = size
    scene = Image.new('RGBA',size)
    peak = 1 - abs(index-10)/10
    if index >= 19:
        active = (3,)
    else:
        active = (0,2,4,6) if index < 4 else tuple(range(7))
    for emitter in active:
        cx, cy, spread, length = EMITTERS[emitter]
        phase = (index+emitter*2)%6-2.5
        w = max(1,round(width*(spread if index<19 else .52)))
        h = max(1,round(height*(length + phase*.014 if index<19 else .95)))
        tex = strokes[(emitter+index//5)%3].convert('RGBa').resize((w,h),Image.Resampling.LANCZOS).convert('RGBA')
        tex.putalpha(tex.getchannel('A').point(lambda a: round(a*(.72+.24*max(0,peak)))))
        x = round(width*cx - w/2)
        y = round(height*(cy + phase*.005) - h/2)
        scene.alpha_composite(tex,(x,y))
    if 4 <= index <= 17:
        for seed in range(4):
            x = round(width*(.16+.21*seed))
            y = round(height*(.13+((seed*3+index)%11)*.053))
            w = max(2,round(width*.04))
            h = max(3,round(height*.083))
            spark = strokes[3].convert('RGBa').resize((w,h),Image.Resampling.LANCZOS).convert('RGBA')
            scene.alpha_composite(spark,(x,y))
    return scene


def fit_matte(scene, alpha):
    visible, core = FIT['coverage'](alpha)
    hist = alpha.histogram()
    base = scene.getchannel('A')
    near = base.filter(ImageFilter.GaussianBlur(1.5))
    far = base.filter(ImageFilter.GaussianBlur(3.2))
    painted_rank = [p*5+n*5 for p,n in zip(base.tobytes(),near.tobytes(),strict=True)]
    haze_rank = [n*6+f*4 for n,f in zip(near.tobytes(),far.tobytes(),strict=True)]
    opacity = bytearray(alpha.width*alpha.height)
    for lower, upper, bounds, rank in ((32,256,core['box'],painted_rank),(8,32,visible['box'],haze_rank)):
        values = [a for a in range(upper-1,lower-1,-1) for _ in range(hist[a])]
        if values:
            FILL(opacity,alpha.width,bounds,rank,values)
    pixels = []
    for (r,g,b,a), output in zip(scene.get_flattened_data(),opacity,strict=True):
        influence = a/255
        color = tuple(round(p*influence+q*(1-influence)) for p,q in zip((r,g,b),(232,141,36),strict=True))
        pixels.append((*color,output) if output else (0,0,0,0))
    scene.putdata(pixels)
    return scene


def build(base_path, client, check):
    all_descriptors = PORTAL['native_descriptors'](client)
    descriptors = {name:row for name,row in all_descriptors.items()
                   if any(track['imageId']==35 for track in row['effectTracks'])}
    data,_,stock = FIT['package'](STOCK)
    base,idx,installed = FIT['package'](base_path)
    exact = lambda rows: next(row for row in rows if row['path'].casefold().replace(chr(92),'/')==PATH)
    row = exact(stock)
    raw,compressed = READER.unpack_resource(data,row)
    if exact(installed)!=row or READER.unpack_resource(base,exact(installed))!=(raw,compressed):
        raise ValueError('The travel light source slot already changed')
    metadata,_ = CODEC['inspect_native'](raw,metadata_only=True)
    frames = metadata['frames']
    if len(frames)!=21 or any(slot['empty'] for slot in frames):
        raise ValueError('The registered light track must contain 21 visible slots')
    strokes = donor_art()
    replacements, evidence = {}, []
    for slot in frames:
        index = slot['index']
        alpha = CODEC['decode_native_frame'](raw,slot).getchannel('A')
        replacements[index] = fit_matte(compose(strokes,alpha.size,index),alpha)
        evidence.append({'originalAlpha':FIT['coverage'](alpha),'alphaDistribution':alpha.histogram()})
    binary,_,decoded = CODEC['replace_frames'](raw,replacements)
    review = Image.new('RGBA',(780,280),'#223a34')
    review.paste('#eadcc5',(0,140,780,280))
    draw = ImageDraw.Draw(review)
    previews = []
    previous = 0
    picks = (0,4,8,12,16,20)
    for (slot,frame),old,rec in zip(decoded,frames,evidence,strict=True):
        ix = slot['index']
        start = old['pixelDataOffset']
        alpha = frame.getchannel('A')
        if (binary[previous:start]!=raw[previous:start] or slot['frameOffset']!=old['frameOffset']
            or FIT['coverage'](alpha)!=rec['originalAlpha'] or alpha.histogram()!=rec['alphaDistribution']):
            raise ValueError(f'Encoded layout or opacity changed in light frame {ix}')
        previous = start+old['pixelByteLength']
        item = IO['png_write'](HERE/'frames'/f'{ix:02d}.png',frame,check)
        previews.append({'index':ix,**item})
        rec.update({'index':ix,'frameOffset':slot['frameOffset'],'image':item})
        if ix in picks:
            x = picks.index(ix)*130
            for y,ink in ((0,'#eeddbf'),(140,'#2b4233')):
                review.alpha_composite(frame,(x+(130-frame.width)//2,y+4))
                draw.text((x+7,y+123),f'35 / {ix:02d}',fill=ink)
    if len(binary)!=len(raw) or raw[previous:]!=binary[previous:]:
        raise ValueError('Travel light trailer changed')
    if len({frame.tobytes() for _,frame in decoded}) != 21:
        raise ValueError('Travel light poses became indistinguishable')
    record = {'nativePath':PATH,'sourcePacked':True,'sourceLoose':False,'sourceSha256':IO['digest'](raw)}
    item = {**record,**IO['write'](HERE/'magic0035.img',binary,check),'frames':previews}
    source = {**record,'sourcePackageEntry':row,'sourceCompressedSha256':compressed,'metadata':metadata}
    IO['json_write'](HERE/'art-evidence.json',{'schemaVersion':1,'nativePath':PATH,'tracks':descriptors,
                     'derivedFrom':{'filamentAtlas':IO['record'](DONOR),'cropsLTRB':CROP_BOXES,
                                    'generation':IO['record'](DONOR.with_name(THREAD_DIGEST)),
                                    'paletteDirection':IO['record'](PALETTE)},
                     'transform':'Crop owned filaments, grade to warm amber, animate vertical emitters and register exact native slots.',
                     'frames':evidence,'review':IO['png_write'](HERE/'native-contact.png',review,check)},check)
    return [item],[source],IO['digest'](base),IO['digest'](idx)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    parser.add_argument('--base-data',type=Path,default=STOCK)
    parser.add_argument('--verify-client',type=Path)
    parser.add_argument('--overlay',choices=('travel-light-fixture-v1','travel-light-live-v1'),
                        default='travel-light-fixture-v1')
    args = parser.parse_args()
    items,sources,base,index = build(args.base_data,args.verify_client,args.check)
    folder = HERE/args.overlay
    contract = {'schemaVersion':1,'sourceArchiveSha256':'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7',
                'sourcePackage':{'sha256':base},'sourceIndex':{'sha256':index},'items':sources}
    source = IO['json_write'](folder/'source-contract.json',contract,args.check)
    manifest = folder/'manifest.json'
    IO['json_write'](manifest,{'schemaVersion':1,'purpose':'Original compiled travel light particles',
                    'sourceContract':source,'items':items},args.check)
    if args.fixture:
        FIT['UTIL']['fixture'](args.base_data,manifest,contract,args.check)
    print('Four native effect consumers and all 21 travel-light frames verified.')


if __name__=='__main__':
    main()
