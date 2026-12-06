"""Tightly refit the transparent rim of original map art to exact standing slots."""

import argparse
import json
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageFilter


HERE = Path(__file__).resolve().parent
G = runpy.run_path(str(HERE.parent / 'spring-native-transparent-props-wave-v3/prepare.py'))
M = G['MOTION']
CODEC = M['CODEC']
GEOMETRY = HERE / 'source-geometry.json'


def compare(source, alpha):
    counts = M['coverage'](alpha)
    if any(not value['box'] for value in counts):
        return 100, 100
    bounds = max(abs(a-b) for x,y in zip(source,counts,strict=True) for a,b in zip(x['box'],y['box'],strict=True))
    area = max(abs(y['pixels']/x['pixels']-1) for x,y in zip(source,counts,strict=True))
    return bounds, area


def candidate(row):
    width, height = row['nativeSize']
    M['checked'](row['originalProvenance'])
    with Image.open(M['checked'](row['originalArtwork'])) as art:
        if art.mode != 'RGBA' or art.size != (width*4,height*4):
            raise ValueError('Expected the registered same-ID four-times original painting')
        crop = art.getchannel('A').point(lambda value: 255 if value >= 16 else 0).getbbox()
        if not crop:
            raise ValueError('Original drawing has no visible body')
        own = art.crop(crop)
    x, y, right, bottom = row['sourceAlpha'][0]['box']
    bw,bh = right-x,bottom-y
    sx,sy = 4*bw/own.width,4*bh/own.height
    if not (0.80 <= sx <= 1.22 and 0.80 <= sy <= 1.22 and 0.83 <= sx/sy <= 1.17):
        raise ValueError('Registration would change the authored main proportions')
    high = own.convert('RGBa').resize((4*bw,4*bh),Image.Resampling.LANCZOS).convert('RGBA')
    alpha = high.getchannel('A')
    best = None
    for radius in (0,-1,1,-2,2,-3,3,-4,4):
        if radius:
            filt = (ImageFilter.MinFilter if radius<0 else ImageFilter.MaxFilter)(2*abs(radius)+1)
            silhouette = alpha.filter(filt)
        else:
            silhouette = alpha
        rgba = high.copy()
        if radius>0:
            filled = high.convert('RGB').filter(ImageFilter.MaxFilter(2*radius+1))
            solid = alpha.point(lambda value:255 if value>=16 else 0)
            rgba = Image.composite(high.convert('RGB'),filled,solid).convert('RGBA')
        rgba.putalpha(silhouette)
        reduced = rgba.convert('RGBa').resize((bw,bh),Image.Resampling.LANCZOS).convert('RGBA')
        for floor in (0,24,32,40):
            paint = reduced.copy()
            paint.putalpha(paint.getchannel('A').point(lambda value:value if value>=floor else 0))
            picture = Image.new('RGBA',(width,height))
            picture.paste(paint,(x,y))
            edge, area = compare(row['sourceAlpha'],picture.getchannel('A').point(M['ALPHA_LUT']))
            score = (edge>1,area>0.12,abs(radius),floor,edge,area)
            if best is None or score<best[0]:
                best = (score,picture,{'cropLTRB4x':list(crop),'targetXYWH':[x,y,bw,bh],
                                      'rimPixelsAt4x':radius,'matteFloor':floor})
    if not best or best[0][0] or best[0][1]:
        raise ValueError(f'Native alpha still differs after bounded original paint adjustment: {best[0] if best else None}')
    return best[1:]


def capture(ids):
    entries = []
    for ident,row,error in G['native_sources'](ids):
        if error:
            raise ValueError(f'{ident}: {error}')
        _, registration = candidate(row)
        entries.append({**row,'registration':registration})
    return {'schemaVersion':1,'items':entries}


def export(data, check):
    items = []
    board = Image.new('RGB',(864,138*((len(data['items'])+5)//6)),'#293e3b')
    label = ImageDraw.Draw(board)
    for index,row in enumerate(data['items']):
        picture, registration = candidate(row)
        if registration != row['registration']:
            raise ValueError('The frozen registration decisions changed')
        header = bytes.fromhex(row['headerHex'])
        output,_,[(frame,decoded)] = CODEC['replace_frames'](header+bytes(row['sourceLength']-len(header)),{0:picture})
        bounds, area = compare(row['sourceAlpha'],decoded.getchannel('A'))
        if output[:68] != header or frame['frameOffset'] != row['nativeOffset'] or bounds>1 or area>0.12:
            raise ValueError(f'Encoded standing window or alpha mismatch at {row["elementId"]}')
        folder = HERE / str(row['elementId'])
        native = M['persist'](folder/Path(row['nativePath']).name,output,check)
        png = M['persist_png'](folder/'native-00.png',decoded,check)
        items.append({'nativePath':row['nativePath'],'elementId':row['elementId'],'sourceSha256':row['sourceSha256'],
                      **native,'frames':[{'index':0,**png}]})
        x,y = (index%6)*144,(index//6)*138
        label.text((x+5,y+4),str(row['elementId']),fill='#f9e8c5')
        decoded.thumbnail((135,113),Image.Resampling.LANCZOS)
        board.paste(decoded,(x+(144-decoded.width)//2,y+131-decoded.height),decoded)
    contact = M['persist_png'](HERE/'native-contact.png',board,check)
    M['persist_json'](HERE/'manifest.json',{'schemaVersion':1,'sourceGeometry':M['evidence'](GEOMETRY),
                    'preview':contact,'items':items},check)
    print(f'Verified {len(items)} original props with bounded rim registration and exact DIMG framing.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture',type=int,nargs='+')
    parser.add_argument('--scan',type=int,nargs='+')
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--verify-source',action='store_true')
    parser.add_argument('--verify-client-maps',type=Path)
    args = parser.parse_args()
    if args.scan:
        for ident,row,error in G['native_sources'](args.scan):
            if not error:
                try:
                    candidate(row)
                except ValueError as mismatch:
                    error = str(mismatch)
            print(json.dumps({'elementId':ident,'error':error}))
    else:
        if args.capture:
            M['persist_json'](GEOMETRY,capture(args.capture),args.check)
        data = M['load'](GEOMETRY)
        if args.verify_source and capture(item['elementId'] for item in data['items']) != data:
            raise ValueError('Pinned native standing registration evidence changed')
        if args.verify_client_maps:
            G['verify_live_maps'](data,args.verify_client_maps)
        export(data,args.check)
