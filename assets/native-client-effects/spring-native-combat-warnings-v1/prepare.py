"""Bind five original combat warning disks to the stock passive effect tracks."""

import argparse
import ast
from itertools import product
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FIT = runpy.run_path(str(ROOT / 'assets/maps/spring-native-treasure-break-props-v1/prepare.py'))
IO = runpy.run_path(str(ROOT / 'assets/maps/spring-native-tutorial-bun-completion-v1/standing/native_frame_codec.py'))
CODEC = IO['NATIVE']
READER = CODEC['reader']
ALPHA_NATIVE = FIT['COMMON']['ALPHA_LUT']
STOCK = FIT['ORIGINAL']
EFFECTS = {
    77: ('attack', ('gong_ji_ti_shi.eff',)),
    89: ('poison', ('duxitishi.eff', 'duxitishi1.eff')),
    90: ('fire', ('huoyantishi.eff', 'huoyantishi2.eff')),
    91: ('frost', ('binxi_tishi.eff',)),
    92: ('lightning', ('shandiantishi.eff',)),
}
LEVELS = (8, 32, 128)


def measure(alpha):
    histogram = alpha.histogram()
    return [(alpha.point(lambda a:255 if a>=level else 0).getbbox(),sum(histogram[level:])) for level in LEVELS]


def transfer_opacity(candidate, histogram, radial_weight):
    """Match aggregate visibility without using individual stock pixels or a stock mask."""
    width,height = candidate.size
    rank = []
    for index,(red,green,blue,alpha) in enumerate(candidate.get_flattened_data()):
        x,y = index%width,index//width
        distance = ((2*x+1-width)/width)**2 + ((2*y+1-height)/height)**2
        light = .24*red+.61*green+.15*blue
        salience = alpha*.66+light*.34-radial_weight*distance
        if alpha:
            rank.append((salience,index))
    opacity = [value for value,count in enumerate(histogram) if value for _ in range(count)]
    if len(rank) < len(opacity):
        return None
    rank.sort(reverse=True)
    alpha = bytearray(width*height)
    for (_,index),value in zip(rank,reversed(opacity)):
        alpha[index] = value
    return Image.frombytes('L',candidate.size,bytes(alpha))


def register(tile, reference):
    w,h=reference.size
    reference_alpha=reference.getchannel('A')
    wanted=measure(reference_alpha)
    histogram=reference_alpha.histogram()
    (_, target_count),*_=wanted
    if not target_count:
        raise ValueError('Input warning has no visible native shape')
    best=None
    for crop_threshold in (18,24,32,40,48,64):
        crop=tile.getchannel('A').point(lambda a:255 if a>=crop_threshold else 0).getbbox()
        if crop is None:
            continue
        inner=tile.crop(crop).convert('RGBa')
        for dw,dh in product((0,-1,-2),repeat=2):
            rw,rh=w+dw,h+dh
            x,y=(w-rw)//2,(h-rh)//2
            candidate=Image.new('RGBA',(w,h))
            candidate.paste(inner.resize((rw,rh),Image.Resampling.LANCZOS).convert('RGBA'),(x,y))
            for radial_weight in (24,42,66):
                output_alpha=transfer_opacity(candidate,histogram,radial_weight)
                if output_alpha is None:
                    continue
                actual=measure(output_alpha.point(ALPHA_NATIVE))
                if any(box is None for box,_ in actual):
                    continue
                overlap=max(abs(a-b) for (before,_),(after,_) in zip(wanted[:2],actual[:2],strict=True)
                            for a,b in zip(before,after,strict=True))
                delta=max(abs(result-count)/count for (_,count),(_,result) in zip(wanted,actual,strict=True))
                score=(overlap>2 or delta>.13,overlap,delta,abs(dw)+abs(dh))
                if best is None or score<best[0]:
                    fitted=candidate.copy()
                    fitted.putalpha(output_alpha)
                    best=(score,fitted,{'cropInCell':crop,'targetXYWH':[x,y,rw,rh],
                          'radialWeight':radial_weight})
    if not best or best[0][0]:
        raise ValueError(f'Warning coverage differs for {tile.size} to {reference.size}: {best[0] if best else None}')
    return best[1],best[2]


def build(verify_effect_root,check):
    data,_,rows=FIT['package'](STOCK)
    by_path={row['path'].replace('\\','/').lower():row for row in rows}
    asset=HERE/'master.png'
    generated=HERE/'master.png.generation.json'
    if IO['record'](asset)['sha256']!=IO['read'](generated)['sha256']:
        raise ValueError('Master and generation receipt differ')
    master=IO['load_image'](asset)
    if master.size!=(1536,1024):
        raise ValueError('Combat warning master dimensions differ')

    contact=Image.new('RGBA',(640,235),'#243a33')
    contact.paste('#eae0c3',(0,113,640,235))
    labels=ImageDraw.Draw(contact)
    assets,sources,proof=[],[],[]
    with ZipFile(FIT['ARCHIVE']) as archive:
        for column,(image_id,(label,names)) in enumerate(EFFECTS.items()):
            descriptors=[]
            for name in names:
                path='effect/'+name
                member='QQTang-Local/runtime/client-patched/'+path
                original=archive.read(member)
                version, tracks, _=ast.literal_eval(original.decode('ascii'))
                if version!=9 or len(tracks)!=1:
                    raise ValueError('Original warning descriptor has unexpected track structure')
                track, keys=tracks[0]
                if track[0]!=image_id or track[1][0]!='magic'+str(image_id):
                    raise ValueError('Effect descriptor does not bind its asserted image')
                if verify_effect_root and (verify_effect_root/path).read_bytes()!=original:
                    raise ValueError('Fixed effect descriptor differs in the specified client')
                descriptors.append({'file':path,'sha256':IO['digest'](original),'archiveMember':member,
                                    'preservedKeyTimesMs':[key[0] for key in keys]})
            native_path=f'object/magic/magic{image_id:04d}.img'
            row=by_path[native_path]
            stock,stream=READER.unpack_resource(data,row)
            metadata,_=CODEC['inspect_native'](stock,metadata_only=True)
            source_frame,=metadata['frames']
            ref=CODEC['decode_native_frame'](stock,source_frame)
            x,y=column%3*512,column//3*512
            cell=[x,y,x+512,y+512]
            fitted,registration=register(master.crop(cell),ref)
            binary,_,[(new_frame,decoded)]=CODEC['replace_frames'](stock,{0:fitted})
            if (binary[:source_frame['pixelDataOffset']]!=stock[:source_frame['pixelDataOffset']]
                or len(binary)!=len(stock) or new_frame['frameOffset']!=source_frame['frameOffset']
                or decoded.size!=ref.size):
                raise ValueError(f'Encoded source framing or offset changed for {native_path}')
            a,b=measure(ref.getchannel('A')),measure(decoded.getchannel('A'))
            if any(abs(s[1]-t[1])/s[1]>.13 for s,t in zip(a,b,strict=True)):
                raise ValueError(f'Actual encoded transparency differs too much for {native_path}: {a} {b}')
            frame=IO['png_write'](HERE/f'{label}.png',decoded,check)
            item={'nativePath':native_path,'sourceSha256':IO['digest'](stock),'sourcePacked':True,'sourceLoose':False}
            assets.append({**item,**IO['write'](HERE/Path(native_path).name,binary,check),'frames':[{'index':0,**frame}]})
            sources.append({**item,'sourcePackageEntry':row,'sourceCompressedSha256':stream,'metadata':metadata})
            proof.append({'purpose':label,'imageId':image_id,'nativePath':native_path,'effectTracks':descriptors,
                          'art':frame,'sourceCellLTRB':cell,'offset':source_frame['frameOffset'],'size':decoded.size,
                          'alphaThresholds':LEVELS,'sourceAlpha':a,'readbackAlpha':b,**registration})
            for y0 in (0,113):
                larger=decoded.resize((decoded.width*2,decoded.height*2),Image.Resampling.NEAREST)
                contact.alpha_composite(larger,(column*128+(128-larger.width)//2,y0+3))
                labels.text((column*128+16,y0+102),label,fill='#f4ecce' if not y0 else '#263d38')
    IO['json_write'](HERE/'art-evidence.json',{'schemaVersion':1,'master':IO['record'](asset),
                     'generation':IO['record'](generated),'effects':proof,
                     'review':IO['png_write'](HERE/'native-contact.png',contact,check)},check)
    return assets,sources


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    parser.add_argument('--verify-effect-root',type=Path)
    parser.add_argument('--base-data',type=Path,default=STOCK)
    parser.add_argument('--overlay',choices=('combat-warning-fixture-v1','combat-warning-live-v1'),
                        default='combat-warning-fixture-v1')
    args=parser.parse_args()
    items,sources=build(args.verify_effect_root,args.check)
    data,index,rows=FIT['package'](args.base_data)
    original={row['path'].replace('\\','/').lower():row for row in rows}
    for src in sources:
        current=original[src['nativePath'].lower()]
        stock,stream=READER.unpack_resource(data,current)
        if (current,IO['digest'](stock),stream)!=(src['sourcePackageEntry'],src['sourceSha256'],src['sourceCompressedSha256']):
            raise ValueError('The packed live slot was already changed: '+src['nativePath'])
    folder=HERE/args.overlay
    contract={'schemaVersion':1,'sourceArchiveSha256':'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7',
              'sourcePackage':{'sha256':IO['digest'](data)},'sourceIndex':{'sha256':IO['digest'](index)},'items':sources}
    source=IO['json_write'](folder/'source-contract.json',contract,args.check)
    manifest=folder/'manifest.json'
    IO['json_write'](manifest,{'schemaVersion':1,'purpose':'Original Native Spring combat warning effects',
                    'sourceContract':source,'items':items},args.check)
    if args.fixture:
        FIT['UTIL']['fixture'](args.base_data,manifest,contract,args.check)
    print('Five warning effects bound to seven exact stock track descriptors.')


if __name__=='__main__':
    main()
