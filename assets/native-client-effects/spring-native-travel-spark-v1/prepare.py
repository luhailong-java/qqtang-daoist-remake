"""Compile original upright light fragments for the shared native travel trail."""

import argparse
import ast
from math import pi, sin
from pathlib import Path
import re
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageFilter


HERE = Path(__file__).resolve().parent
BASE = runpy.run_path(str(HERE.parent / 'spring-native-ground-lightning-v1/prepare.py'))
FIT, IO, CODEC, READER, PREFIX, RANK = (BASE[key] for key in ('FIT', 'IO', 'CODEC', 'READER', 'PREFIX', 'place_opacity'))
ROOT = HERE.parents[2]
NATIVE = 'object/magic/magic0048.img'
COUNTS = {'chongci_yaoshui':1, 'sudu_yaoshui':2, 'TransDoor_Enter':1, 'TransDoor_Trans':1, 'xuli1':1}
REFS = (
    ('assets/native-client-effects/spring-native-ground-lightning-v1/descending-bolt-master.png',
     'assets/native-client-effects/spring-native-ground-lightning-v1/descending-bolt-master.png.generation.json',
     (249,29,288,104), 6),
    ('assets/effects/states/cloudburst-explosion/01.png',
     'assets/effects/states/cloudburst-explosion/01.png.provenance.json', (274,14,300,52), 6),
    ('assets/effects/spring-sky-bubble-landing-v1/01-cue.png',
     'assets/effects/spring-sky-bubble-landing-v1/master-v1.png.generation.json', (201,155,218,175), 3),
)
# Each lane stays independently readable at native scale. Heights and pauses are staggered vertically.
LANES = (
    (.021,.46,.12), (.082,.27,.49), (.135,.66,.84), (.164,.44,.18),
    (.227,.17,.35), (.291,.72,.61), (.357,.48,.94), (.418,.61,.26),
    (.486,.33,.73), (.541,.78,.04), (.607,.43,.62), (.669,.63,.37),
    (.727,.25,.89), (.788,.53,.55), (.873,.71,.19), (.961,.39,.71),
)
RESAMPLE = Image.Resampling.LANCZOS


def expected_track(name):
    if name.startswith('TransDoor'):
        rgba = (255,255,128)
        return (43,0), [(0,(0,0,0),(1.2,2.0),0,rgba,0.0), (300,(0,0,0),(1.2,2.0),0,rgba,0.5),
                        (2160,(0,0,0),(1.2,2.0),0,rgba,0.5), (2890,(0,-60,0),(1.2,2.0),0,rgba,0.0)]
    if name == 'xuli1':
        return (52,0), [(time,(0,0,0),(.8,1.0),0,(255,0,0),1.0) for time in (0,1400)]
    position, angle = ((50,-95,0),-90) if name == 'chongci_yaoshui' else ((0,-60,0),0)
    return (33,5), [(time,position,(.7,1.5),angle,(0,128,255),alpha) for time,alpha in ((0,0.0),(300,1.0),(600,0.0))]


def effect_contract(target):
    proof = []
    with ZipFile(FIT['ARCHIVE']) as archive:
        exe = archive.read(PREFIX+'Client.exe').lower()
        for member in archive.namelist():
            if not (member.startswith(PREFIX+'effect/') and member.endswith('.eff')):
                continue
            raw = archive.read(member)
            if not re.search(rb"['\"]magic48['\"]",raw):
                continue
            path = member.removeprefix(PREFIX)
            name = Path(path).stem
            version, tracks, initial = ast.literal_eval(raw.decode('ascii'))
            matched = [(slot,keys) for slot,keys in tracks if slot[0] == 48]
            if version != 9 or name not in COUNTS or len(matched) != COUNTS[name]:
                raise ValueError('Unexpected shared travel consumer: '+path)
            interval, keys = expected_track(name)
            expected = [[ms,(position,scale,angle,tint,alpha)] for ms,position,scale,angle,tint,alpha in keys]
            expected_slot = (48, ('magic48',0,*interval), (0,) if name == 'xuli1' else (1,), (0,), 1, (0,0))
            if any(slot != expected_slot or schedule != expected for slot,schedule in matched):
                raise ValueError('Original timing, tint or slot changed: '+path)
            direct = any(path.casefold().replace('/',separator).encode('ascii')+b'\0' in exe for separator in ('/','\\'))
            if name.startswith('TransDoor') and not direct:
                raise ValueError('Fixed native executable lost the portal effect binding')
            if target and (target/path).read_bytes() != raw:
                raise ValueError('Target descriptor differs: '+path)
            proof.append({'file':path, 'sha256':IO['digest'](raw), 'directClientLiteral':direct,
                          'version':version, 'initial':initial,
                          'tracks':[{'slot':slot,'keys':schedule} for slot,schedule in matched]})
    if {Path(item['file']).stem for item in proof} != COUNTS.keys():
        raise ValueError('Original shared travel consumer set changed')
    return proof


def glint_parts():
    parts, sources = [], []
    for image,receipt,rectangle,feather in REFS:
        with Image.open(ROOT/image) as original:
            if original.mode != 'RGBA':
                raise ValueError('Expected project-authored transparent light')
            sprite = original.crop(rectangle)
        alpha = sprite.getchannel('A')
        width,height = sprite.size
        opacity = []
        for i,value in enumerate(alpha.tobytes()):
            x,y = i%width,i//width
            distance = min(x,width-1-x,y,height-1-y)
            opacity.append(round(value*min(1.0,distance/feather)))
        sprite.putalpha(Image.frombytes('L',sprite.size,bytes(opacity)))
        parts.append(sprite.convert('RGBa'))
        sources.append({'image':IO['record'](ROOT/image), 'sourceReceipt':IO['record'](ROOT/receipt),
                        'sourceCrop':rectangle, 'cropEdgeFeatherPixels':feather})
    return parts,sources


def spread(frame, size, parts):
    width,height = size
    picture = Image.new('RGBA',size)
    placements = []
    for index,(lane,level,phase) in enumerate(LANES):
        t = 2*pi*(frame/13.5 + phase)
        x = round((width-1)*(lane+.019*sin(t)))
        y = round((height-1)*(level+.12*sin(t+.9)))
        part_index = index%len(parts)
        power = .52+.48*sin(t+1.7)**2
        rw = 3 + ((index+1)%3) + round(.9*power)
        rh = 7 + 2*(index%4) + round(8*power)
        tile = parts[part_index].resize((rw,rh),RESAMPLE).convert('RGBA')
        opacity = tile.getchannel('A').point([round(a*power) for a in range(256)])
        tile.putalpha(opacity)
        left, top = x-rw//2,y-rh//2
        picture.alpha_composite(tile,(left,top))
        placements.append({'part':part_index, 'placedXYWH':[left,top,rw,rh], 'sourceStrength':round(power,4)})
    return picture,placements


def register(original, art):
    alpha = original.getchannel('A')
    histogram = alpha.histogram()
    visible, core = FIT['coverage'](alpha)
    own = art.getchannel('A')
    crisp, mist = (own.filter(ImageFilter.GaussianBlur(radius)).tobytes() for radius in (.77,2.18))
    originals = list(art.get_flattened_data())
    prominence = [a*.74 + fine*.12 + glow*.14 for (r,g,b,a),fine,glow in zip(originals,crisp,mist,strict=True)]
    feather = [fine*.41 + glow*.59 for fine,glow in zip(crisp,mist,strict=True)]
    rendered = bytearray(art.width*art.height)
    for lower,upper,window,rank in ((32,256,core,prominence),(8,32,visible,feather)):
        budget = [a for a in range(upper-1,lower-1,-1) for _ in range(histogram[a])]
        RANK(rendered,art.width,window['box'],rank,budget)
    pixels = []
    # Preserve vermilion edges and a nearly white light core. The potion tracks remove red,
    # and charging removes green and blue, so bright cores retain energy in all channels.
    for (r,g,b,_),opacity in zip(originals,rendered,strict=True):
        if opacity:
            strength = (opacity/255)**1.37
            glaze = (r*.23+g*.62+b*.15)/255
            pixels.append((255,round(32+220*strength*(.91+.09*glaze)),
                           round(40+215*strength*(.90+.10*glaze)),opacity))
        else:
            pixels.append((0,0,0,0))
    output = Image.new('RGBA',art.size)
    output.putdata(pixels)
    return output


def color_context(image,tint,opacity):
    out = image.convert('RGB').point([round(x*c/255) for c in tint for x in range(256)])
    out.putalpha(image.getchannel('A').point([round(a*opacity) for a in range(256)]))
    return out


def visible_glints(image):
    alpha = image.getchannel('A')
    visible = alpha.load()
    remaining = {(x,y) for y in range(alpha.height) for x in range(alpha.width) if visible[x,y] >= 32}
    count = 0
    while remaining:
        pending = [remaining.pop()]
        size = 1
        while pending:
            x,y = pending.pop()
            for point in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
                if point in remaining:
                    remaining.remove(point)
                    pending.append(point)
                    size += 1
        count += size >= 4
    return count


def review(decoded):
    chosen = (0,3,6,9,12,15,18,21,26)
    width,height = 112,145
    contexts = (('source', (255,255,255),1.,(1.,1.),0),
                ('portal', (255,255,128),.5,(1.2,2.),0),
                ('speed', (0,128,255),1.,(.7,1.5),0),
                ('dash', (0,128,255),1.,(.7,1.5),90),
                ('charge', (255,0,0),1.,(.8,1.),0))
    picture = Image.new('RGBA',(width*len(chosen),height*len(contexts)),'#253832')
    picture.paste('#dac59b',(0,height*2,picture.width,picture.height))
    draw = ImageDraw.Draw(picture)
    for row,(label,tint,opacity,scale,angle) in enumerate(contexts):
        for column,i in enumerate(chosen):
            frame,image = decoded[i]
            lit = color_context(image,tint,opacity)
            scaled = lit.resize(tuple(round(a*b) for a,b in zip(lit.size,scale,strict=True)),RESAMPLE)
            if angle:
                scaled = scaled.rotate(angle,expand=True)
            x = column*width+(width-scaled.width)//2
            y = row*height+(height-scaled.height)//2
            picture.alpha_composite(scaled,(x,y))
            draw.text((column*width+4,row*height+4),f'{label} / {frame["index"]}',
                      fill='#ede6cb' if row<2 else '#252e2a')
    return picture.convert('RGB')


def build(args):
    effects = effect_contract(args.verify_effect_root)
    parts,sources = glint_parts()
    package,_,rows = FIT['package'](FIT['ORIGINAL'])
    contract_row = next(row for row in rows if row['path'].replace('\\','/').casefold()==NATIVE)
    stock,compressed = READER.unpack_resource(package,contract_row)
    base,index,rows = FIT['package'](args.base_data)
    selected = next(row for row in rows if row['path'].replace('\\','/').casefold()==NATIVE)
    if selected != contract_row or READER.unpack_resource(base,selected) != (stock,compressed):
        raise ValueError('Target native travel resource already differs from its fixed source')
    metadata,_ = CODEC['inspect_native'](stock,metadata_only=True)
    frames = metadata['frames']
    if (metadata['version'] != 65536 or metadata['directions'] != 1 or metadata['trailingByteLength']
            or len(frames)!=27 or any(f['empty'] or f['pixelMode'] != 3 for f in frames)):
        raise ValueError('Original travel DIMG framing changed')
    poses, measures = {},[]
    for frame in frames:
        i = frame['index']
        original = CODEC['decode_native_frame'](stock,frame)
        art, placements = spread(i,original.size,parts)
        poses[i] = register(original,art)
        measures.append({'index':i,'nativeOffset':frame['frameOffset'],'size':original.size,
                         'sourceAlpha':FIT['coverage'](original.getchannel('A')),'sources':placements})
    native,_,decoded = CODEC['replace_frames'](stock,poses)
    after,_ = CODEC['inspect_native'](native,metadata_only=True)
    if len(native)!=len(stock) or IO['framing'](stock,frames)!=IO['framing'](native,after['frames']):
        raise ValueError('Native travel framing changed')
    paths,pixels = [],set()
    for source, encoded, (_,picture), measure in zip(frames,after['frames'],decoded,measures,strict=True):
        observed = FIT['coverage'](picture.getchannel('A'))
        pixel_hash = encoded['encodedPixelSha256']
        glints = visible_glints(picture)
        if (observed != measure['sourceAlpha'] or encoded['frameOffset'] != source['frameOffset']
                or picture.size != tuple(measure['size']) or pixel_hash == source['encodedPixelSha256']
                or not 12 <= glints <= 18):
            raise ValueError(f'Original frame window or bitmap differs at {source["index"]}: {observed}')
        pixels.add(pixel_hash)
        frame_art = IO['png_write'](HERE/'frames'/f'frame-{source["index"]:02d}.png',picture,args.check)
        paths.append({'index':source['index'], **frame_art})
        measure.update({'readbackAlpha':observed,'separateVisibleGlints':glints,'decodedFrame':frame_art})
    if len(pixels)!=27:
        raise ValueError('All original travel positions require unique animated paint')
    preview = IO['png_write'](HERE/'native-contact.png',review(decoded),args.check)
    IO['json_write'](HERE/'render-evidence.json',{'schemaVersion':1,'paintedSources':sources,'effects':effects,
                     'nativePath':NATIVE,'frames':measures,'preview':preview,'alphaThresholds':[8,32]},args.check)
    data = {'nativePath':NATIVE,'sourceSha256':IO['digest'](stock),'sourcePacked':True,'sourceLoose':False}
    replacement = IO['write'](HERE/'magic0048.img',native,args.check)
    contract = {'schemaVersion':1,'sourceArchiveSha256':'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7',
                'sourcePackage':{'sha256':IO['digest'](base)}, 'sourceIndex':{'sha256':IO['digest'](index)},
                'items':[{**data,'sourcePackageEntry':selected,'sourceCompressedSha256':compressed,'metadata':metadata}]}
    folder=HERE/args.overlay
    pin=IO['json_write'](folder/'source-contract.json',contract,args.check)
    manifest=folder/'manifest.json'
    IO['json_write'](manifest,{'schemaVersion':1,'purpose':'Shared original native travel light fragments',
                    'sourceContract':pin,'items':[{**data,**replacement,'frames':paths}]},args.check)
    if args.fixture:
        FIT['UTIL']['fixture'](args.base_data,manifest,contract,args.check)
    print('27 native travel frames and six unchanged tracks in five effect descriptors verified.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    parser.add_argument('--base-data',type=Path,default=FIT['ORIGINAL'])
    parser.add_argument('--verify-effect-root',type=Path)
    parser.add_argument('--overlay',choices=('travel-spark-fixture-v1','travel-spark-live-v1'),default='travel-spark-fixture-v1')
    build(parser.parse_args())
