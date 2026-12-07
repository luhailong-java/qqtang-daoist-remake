"""Export the original portal and charge ring into its native additive slot."""

import argparse
import ast
from pathlib import Path
import re
import runpy
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageDraw

HERE = Path(__file__).resolve().parent
TOOL = runpy.run_path(str(HERE.parent/'spring-native-ground-lightning-v1/prepare.py'))
FIT, IO, CODEC, READER = (TOOL[k] for k in ('FIT','IO','CODEC','READER'))
STOCK = FIT['ORIGINAL']
PREFIX = 'QQTang-Local/runtime/client-patched/'
PORTAL_EFFECTS = {'TransDoor.eff','TransDoor_Enter.eff','TransDoor_Trans.eff'}
CONSUMERS = {
    'TransDoor.eff', 'TransDoor_Enter.eff', 'TransDoor_Trans.eff',
    'chongci_yaoshui.eff', 'sudu_yaoshui.eff', 'emo.eff', 'shengguang.eff',
    'huoqiu_xuli.eff', 'xuli1.eff', 'zhangyu_guangquan.eff', 'zhangyu_guangquan1.eff',
}
COUNTS = {8:1, 35:21, 48:27}


def native_descriptors(client):
    proofs = {}
    with ZipFile(FIT['ARCHIVE']) as archive:
        executable = archive.read(PREFIX+'Client.exe')
        for name in PORTAL_EFFECTS:
            if ('effect/'+name).encode('ascii') + bytes(1) not in executable:
                raise ValueError(f'Missing direct portal descriptor {name}')
        if client and IO['digest']((client/'Client.exe').read_bytes()) != IO['digest'](executable):
            raise ValueError('Client executable differs from fixed decode evidence')
        for member in archive.namelist():
            if not member.startswith(PREFIX+'effect/') or not member.endswith('.eff'):
                continue
            native = member.removeprefix(PREFIX)
            raw = archive.read(member)
            if not re.search(rb"['\"]magic(?:8|35|48)['\"]",raw):
                continue
            version, layers, _ = ast.literal_eval(raw.decode('ascii'))
            if version != 9:
                raise ValueError(f'Unrecognized descriptor: {native}')
            if client and (client/native).read_bytes() != raw:
                raise ValueError(f'Target descriptor changed: {native}')
            tracks = []
            for layer, keys in layers:
                image_id = layer[0]
                if image_id not in COUNTS:
                    continue
                if layer[1][0] != f'magic{image_id}':
                    raise ValueError(f'Misnamed image track {native}')
                tracks.append({'imageId': image_id, 'track': layer, 'keys': keys})
            proofs[Path(native).name] = {
                'file': native, 'sha256': IO['digest'](raw), 'effectTracks': tracks,
            }
    if proofs.keys() != CONSUMERS:
        raise ValueError(f'Unreviewed shared portal track references: {proofs.keys() ^ CONSUMERS}')
    return proofs


def load_master(tag):
    image_path = HERE/f'{tag}-master.png'
    receipt_path = image_path.with_suffix('.png.generation.json')
    receipt = IO['read'](receipt_path)
    for item in (receipt, receipt['prompt'], *receipt['references']):
        if IO['record'](HERE.parents[2]/item['file'])['sha256'] != item['sha256']:
            raise ValueError(f'An actual generation input changed: {item["file"]}')
    with Image.open(image_path) as image:
        if image.mode != 'RGBA' or image.getchannel('A').getextrema()[0] != 0:
            raise ValueError(f'The {tag} atlas has an opaque sheet or fake matte')
        return image.copy(), {'art': IO['record'](image_path), 'generation': IO['record'](receipt_path)}


def align(tile, size):
    box = tile.getchannel('A').point(lambda a:255 if a>=42 else 0).getbbox()
    if box is None or min(box[0], box[1], tile.width-box[2], tile.height-box[3]) < 2:
        raise ValueError(f'Atlas pose is empty or crosses its cell {tile.size}: {box}')
    return tile.crop(box).convert('RGBa').resize(size, Image.Resampling.LANCZOS)


def register(tile, reference):
    visible, core = FIT['coverage'](reference)
    art = Image.new('RGBA', reference.size, '#000000')
    art.alpha_composite(align(tile, reference.size).convert('RGBA'))
    histogram = reference.histogram()
    width, height = art.size
    scores = [-((i%width+.5)/width-.5)**2 - ((i//width+.5)/height-.5)**2
              for i in range(width*height)]
    shape = bytearray(width*height)
    for low, high, bounds in ((32,256,core['box']), (8,32,visible['box'])):
        levels = [v for v in range(high-1,low-1,-1) for _ in range(histogram[v])]
        if levels:
            TOOL['place_opacity'](shape,width,bounds,scores,levels)
    pixels = [(*rgba[:3], opacity) if opacity else (0,0,0,0)
              for rgba,opacity in zip(art.get_flattened_data(),shape,strict=True)]
    art.putdata(pixels)
    return art


def build(base_data, client, check):
    descriptors = native_descriptors(client)
    art, reference = load_master('ring')
    groups = ((8, art),)
    data,_,stock_rows = FIT['package'](STOCK)
    base,index,base_rows = FIT['package'](base_data)
    table = lambda rows:{r['path'].casefold().replace(chr(92),'/'):r for r in rows}
    stock, installed = table(stock_rows), table(base_rows)
    width, split = 200, 135
    review = Image.new('RGBA',(width,2*split),'#233b34')
    review.paste('#e8dac0',(0,split,width,2*split))
    title = ImageDraw.Draw(review)
    items,sources,records = [],[],[]
    for line,(image_id,poses) in enumerate(groups):
        path = f'object/magic/magic{image_id:04d}.img'
        row = stock[path]
        raw,packed = READER.unpack_resource(data,row)
        if installed[path]!=row or READER.unpack_resource(base,installed[path])!=(raw,packed):
            raise ValueError(f'Portal slot was already changed {path}')
        metadata,_ = CODEC['inspect_native'](raw,metadata_only=True)
        slots = metadata['frames']
        if len(slots)!=COUNTS[image_id] or any(slot['empty'] for slot in slots):
            raise ValueError(f'Unexpected visible frame count for {path}')
        buffers,proof = {},[]
        for slot in slots:
            frame = slot['index']
            stock_alpha = CODEC['decode_native_frame'](raw,slot).getchannel('A')
            buffers[frame] = register(poses,stock_alpha)
            proof.append({'phase': 'shared-ring', 'nativeOpacity': list(stock_alpha.histogram()),
                          'coverage': FIT['coverage'](stock_alpha), 'frameOffset': slot['frameOffset']})
        binary,_,output = CODEC['replace_frames'](raw,buffers)
        end,pngs = 0,[]
        keep = sorted({0,len(slots)//4,len(slots)//2,3*len(slots)//4,len(slots)-1})
        for (slot, decoded), original, rec in zip(output,slots,proof,strict=True):
            frame = slot['index']
            start = original['pixelDataOffset']
            if binary[end:start]!=raw[end:start] or slot['frameOffset']!=original['frameOffset']:
                raise ValueError(f'Effect frame layout changed {path}/{frame}')
            end = start+original['pixelByteLength']
            alpha = decoded.getchannel('A')
            if alpha.histogram()!=rec['nativeOpacity'] or FIT['coverage'](alpha)!=rec['coverage']:
                raise ValueError(f'Effect opacity or bound changed {path}/{frame}')
            png = IO['png_write'](HERE/str(image_id)/f'{frame:02d}.png',decoded,check)
            pngs.append({'index':frame,**png})
            rec.update({'image':png,'index':frame})
            if frame in keep:
                preview = decoded.copy()
                preview.thumbnail((121,111),Image.Resampling.LANCZOS)
                x = keep.index(frame)*139
                for offset,ink in ((0,'#faead1'),(split,'#263c31')):
                    y = line*135+offset
                    px = x+(width-preview.width)//2
                    window = review.crop((px,y+7,px+preview.width,y+7+preview.height)).convert('RGB')
                    glow = Image.new('RGB',preview.size)
                    alpha = preview.getchannel('A').point(lambda a:round(a*.6))
                    glow.paste(preview.convert('RGB'),mask=alpha)
                    review.paste(ImageChops.add(window,glow),(px,y+7))
                    title.text((x+12,y+121),f'{image_id} / {frame}',fill=ink)
        if len(binary)!=len(raw) or binary[end:]!=raw[end:]:
            raise ValueError(f'Effect framing trailer changed {path}')
        common = {'nativePath':path,'sourcePacked':True,'sourceLoose':False,'sourceSha256':IO['digest'](raw)}
        items.append({**common,**IO['write'](HERE/Path(path).name,binary,check),'frames':pngs})
        sources.append({**common,'sourcePackageEntry':row,'sourceCompressedSha256':packed,'metadata':metadata})
        records.append({'nativePath':path,'frames':proof})
    tag = 'ring'
    IO['json_write'](HERE/f'{tag}-art-evidence.json', {'schemaVersion':1,'masters':[reference],
                     'descriptors':descriptors,'resources':records,
                     'review':IO['png_write'](HERE/f'{tag}-native-contact.png',review,check)},check)
    return items,sources,IO['digest'](base),IO['digest'](index)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    parser.add_argument('--base-data',type=Path,default=STOCK)
    parser.add_argument('--verify-client',type=Path)
    parser.add_argument('--overlay',choices=('portal-ring-fixture-v1','portal-ring-live-v1'),
                        default='portal-ring-fixture-v1')
    args = parser.parse_args()
    items,sources,base,index = build(args.base_data,args.verify_client,args.check)
    folder = HERE/args.overlay
    contract = {'schemaVersion':1,
                'sourceArchiveSha256':'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7',
                'sourcePackage':{'sha256':base},'sourceIndex':{'sha256':index},'items':sources}
    result = IO['json_write'](folder/'source-contract.json',contract,args.check)
    manifest = folder/'manifest.json'
    IO['json_write'](manifest, {'schemaVersion':1,'purpose':'Original portal and shared aura animation',
                     'sourceContract':result,'items':items},args.check)
    if args.fixture:
        FIT['UTIL']['fixture'](args.base_data,manifest,contract,args.check)
    print(f'Verified {len(items)} portal resources and {sum(len(i["frames"]) for i in items)} native frames.')


if __name__=='__main__':
    main()
