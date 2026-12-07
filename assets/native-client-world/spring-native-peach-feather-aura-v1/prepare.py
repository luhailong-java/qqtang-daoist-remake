"""Register the original Peach Feather Aura in the native ear5 stand and walk layer."""

import argparse
from configparser import ConfigParser
from pathlib import Path
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
WING = runpy.run_path(str(HERE.parent/'spring-native-crane-orchid-wings-v1/prepare.py'))
M, CODEC = WING['MOTION'], WING['CODEC']
ROOT, STOCK, PREFIX = M['ROOT'], WING['SOURCE'], WING['ARCHIVE_PREFIX']
LAYER = 'object/player/player_z.ini'
TARGETS = [f'object/ear/ear5_{action}.img' for action in ('stand','walk')]
ALIAS = [*range(12), *range(6,12), *range(6,12)]
ORIGINAL = '0743a4b030449967ff0499554a7dbb9e9077af35a8a4ce10c62e06916e5653cd'
MASTER = HERE/'master.png'


def geometry(base):
    catalog = M['load'](WING['CATALOG'])
    item, = (row for row in catalog['items'] if row['item_id']==1259)
    if item['category']!='ear' or item['resource_id']!=5 or not set(TARGETS)<=set(item['installed_files']):
        raise ValueError('Peach Feather Aura native wear registration changed')
    with ZipFile(STOCK/'QQTang-Local-v1.3.4.zip') as archive:
        native_catalog = archive.read(catalog['sourceMember'])
        executable = archive.read(PREFIX+'Client.exe')
        order_text = archive.read(PREFIX+LAYER)
        raw = archive.read(PREFIX+TARGETS[0])
        if (M['hash_bytes'](native_catalog)!=catalog['sourceMemberSha256'] or raw!=archive.read(PREFIX+TARGETS[1])
                or M['hash_bytes'](raw)!=ORIGINAL):
            raise ValueError('Original equipment metadata or pixel source changed')
    layer_order = ConfigParser(strict=False)
    layer_order.read_string(order_text.decode('gb18030'))
    order = [layer_order.getint(action,'ear_z_'+axis) for action in ('stand','walk')
             for axis in ('up','down','left','right')]
    if order!=[85,95,90,90]*2:
        raise ValueError('Native surroundings have different stand/walk layers')
    entries = M['READER'].parse_index((base/'object.idx').read_bytes(),(base/'object.pkg').stat().st_size)['entries']
    indexed = {row['path'].replace(chr(92),'/').casefold() for row in entries}
    if indexed.intersection(TARGETS):
        raise ValueError('Packed art would cover the registered loose paths')
    metadata,_ = CODEC['inspect_native'](raw,metadata_only=True)
    if (len(metadata['frames'])!=24 or not metadata['strictDeclaredStructureAccepted']
            or metadata['trailingByteLength'] or metadata['directions']!=4 or metadata['declaredCanvas']!=[100,100]):
        raise ValueError('The original aura has unexpected frames')
    stock = [CODEC['decode_native_frame'](raw,frame) for frame in metadata['frames']]
    for i, frame in enumerate(metadata['frames']):
        if frame['pixelMode']!=3 or frame['empty'] or stock[i].tobytes()!=stock[ALIAS[i]].tobytes():
            raise ValueError(f'Original aura direction/alpha contract changed at {i}')
    for i in range(6):
        if stock[i].transpose(Image.Transpose.FLIP_LEFT_RIGHT).tobytes()!=stock[i+6].tobytes():
            raise ValueError('Original aura mirroring changed')
    proof = {'itemId':1259,'resourceId':5,'catalogSha256':catalog['sourceMemberSha256'],
             'selectorOffset':executable.index(b'object/ear/ear\0'),'layerSha256':M['hash_bytes'](order_text),
             'drawOrderUpDownLeftRight':order[:4],'nativeTimingMs':None,'aliases':ALIAS}
    return metadata, raw, stock, proof


def crop_master():
    receipt = M['load'](MASTER.with_suffix('.png.generation.json'))
    M['checked'](receipt)
    for entry in [receipt['prompt'],*receipt['references']]:
        M['checked'](entry)
    with Image.open(MASTER) as master:
        if master.mode!='RGBA' or master.size!=(1536,1024):
            raise ValueError('Aura artwork needs six transparent cells')
        for index in range(6):
            x,y = index%3*512,index//3*512
            cell = master.crop((x,y,x+512,y+512))
            visible = cell.getchannel('A').point(lambda value: 255 if value>=135 else 0).getbbox()
            if not visible or min(*visible[:2],512-visible[2],512-visible[3])<8:
                raise ValueError(f'Original aura cel crosses its boundary at {index}')
            picture = cell.crop(visible)
            picture.putalpha(picture.getchannel('A').point(
                lambda value: min(255,round((value-121)*2.8)) if value>121 else 0))
            yield picture, [x+visible[0],y+visible[1],x+visible[2],y+visible[3]]


def fit(picture, size, expected):
    width,height = size
    # Preserve the painted curls and remove their broad translucent haze while
    # keeping the original effect's small screen-area budget.
    color = picture.convert('RGBa').resize(size,Image.Resampling.LANCZOS).convert('RGBA')
    alpha = color.getchannel('A')
    best = None
    for radius in (0,1,2):
        mask = alpha.filter(ImageFilter.MaxFilter(radius*2+1)) if radius else alpha
        for floor in range(9,242,2):
            opacity = mask.point(lambda value: max(40,value) if value>=floor else 0)
            rows = M['coverage'](opacity)
            box = rows[0]['box']
            if not box:
                continue
            edge = max(abs(a-b) for a,b in zip(box,expected['box'],strict=True))
            area = abs(rows[0]['pixels']/expected['pixels']-1)
            score = (edge>1,area>.12,radius,edge,area,-floor)
            if best is None or score<best[0]:
                best = (score,opacity,radius,floor)
    if not best or best[0][0] or best[0][1]:
        raise ValueError(f'Aura fitting exceeds the native coverage budget: {best[0] if best else None}')
    score,opacity,radius,floor = best
    if radius:
        rgb = color.convert('RGB')
        spread = rgb.filter(ImageFilter.MaxFilter(radius*2+1))
        color = Image.composite(rgb,spread,alpha.point(lambda value:255 if value>=8 else 0)).convert('RGBA')
    color.putalpha(opacity)
    return color,{'matteFloor':floor,'edgeSpread':radius,'boundsDelta':score[3],'coverageDelta':score[4]}


def test_fixture(manifest, raw, payload):
    with TemporaryDirectory(dir=ROOT/'.artifacts') as folder:
        client = Path(folder)
        (client/'Client.exe').write_text('Inert fixture marker. This file is never executed.',encoding='ascii')
        for name in TARGETS:
            path = client/name
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_bytes(raw)
        cli = [sys.executable,str(ROOT/'scripts/install-native-ui.py'),'--client-root',folder,'--manifest',str(manifest)]
        for flags, expected in (((),raw),(('--apply',),payload),(('--apply',),payload),(('--restore',),raw)):
            execution = subprocess.run(cli+list(flags),capture_output=True)
            if execution.returncode:
                raise ValueError(execution.stderr.decode('utf-8','replace'))
            if any((client/name).read_bytes()!=expected for name in TARGETS):
                raise ValueError('Isolated original overlay or restore produced different bytes')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-data',type=Path,default=STOCK)
    parser.add_argument('--verify-client',type=Path)
    parser.add_argument('--overlay',choices=('peach-wear-fixture-v1','peach-wear-live-v1'),default='peach-wear-fixture-v1')
    parser.add_argument('--fixture',action='store_true')
    parser.add_argument('--check',action='store_true')
    args = parser.parse_args()
    metadata,raw,stock,binding = geometry(args.base_data)
    shapes, adjustments = {}, []
    for i,(cell,coords) in enumerate(crop_master()):
        image,trace = fit(cell,stock[i].size,M['coverage'](stock[i].getchannel('A'))[0])
        shapes[i] = image
        shapes[i+6] = image.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        adjustments.append({'imageCell':i,'cropLTRB':coords,**trace})
    output,_,decoded = CODEC['replace_frames'](raw,{i:shapes[canonical] for i,canonical in enumerate(ALIAS)})
    manifest_frames, actual, seen = [], [], {}
    board = Image.new('RGBA',(600,400),'#254239')
    label = ImageDraw.Draw(board)
    for frame, picture in decoded:
        i = frame['index']
        if seen.setdefault(M['hash_bytes'](picture.tobytes()),i)!=ALIAS[i]:
            raise ValueError(f'Encoded artwork changed the native alias at {i}')
        source_alpha, painted_alpha = (M['coverage'](image.getchannel('A')) for image in (stock[i],picture))
        for before,after in zip(source_alpha,painted_alpha,strict=True):
            if (max(abs(a-b) for a,b in zip(before['box'],after['box'],strict=True))>1
                    or abs(after['pixels']/before['pixels']-1)>.12):
                raise ValueError(f'Encoded aura matte changed beyond tolerance at {i}')
        start = frame['pixelDataOffset']
        if (raw[frame['offset']:start]!=output[frame['offset']:start] or frame['frameOffset']!=metadata['frames'][i]['frameOffset']
                or picture.size!=stock[i].size):
            raise ValueError('Encoded aura changed the non-pixel frame contract')
        manifest_frames.append({'index':i,**M['persist_png'](HERE/'frames'/f'{i:02}.png',picture,args.check)})
        px,py=i%6*100,i//6*100
        dx,dy=frame['frameOffset']
        board.alpha_composite(picture,(px+dx,py+dy))
        label.text((px+4,py+4),str(i),fill='#f9dec2')
        actual.append({'index':i,'nativeOffset':frame['frameOffset'],'nativeSize':picture.size,
                       'originalAlpha':source_alpha,'exportAlpha':painted_alpha})
    binary = M['persist'](HERE/'ear5.img',output,args.check)
    M['persist_png'](HERE/'native-contact.png',board,args.check)
    M['persist_json'](HERE/'render-evidence.json',{'schemaVersion':1,'binding':binding,
        'master':M['evidence'](MASTER),'artFit':adjustments,'nativeFrames':actual},args.check)
    items = [{'nativePath':path,'sourceSha256':ORIGINAL,'sourcePacked':False,'sourceLoose':True} for path in TARGETS]
    folder = HERE/args.overlay
    contract = M['persist_json'](folder/'source-contract.json',{'schemaVersion':1,
        'sourceArchiveSha256':M['load'](WING['CATALOG'])['sourceArchiveSha256'],
        'sourcePackage':{'sha256':M['hash_bytes']((args.base_data/'object.pkg').read_bytes())},
        'sourceIndex':{'sha256':M['hash_bytes']((args.base_data/'object.idx').read_bytes())},
        'items':[{**item,'metadata':metadata} for item in items]},args.check)
    manifest = folder/'manifest.json'
    M['persist_json'](manifest,{'schemaVersion':1,'purpose':'Original Peach Feather Aura stand and walk',
        'sourceContract':contract,'items':[{**item,**binary,'frames':manifest_frames} for item in items]},args.check)
    if args.verify_client:
        client = args.verify_client
        for name in TARGETS:
            if M['hash_bytes']((client/name).read_bytes()) not in {ORIGINAL,binary['sha256']}:
                raise ValueError('Unknown active ear5 bytes')
        if M['hash_bytes']((client/LAYER).read_bytes())!=binding['layerSha256']:
            raise ValueError('Active native ear stacking differs from source evidence')
    if args.fixture:
        test_fixture(manifest,raw,output)
    print('Two Peach Feather Aura paths, 48 native positions and six original composited stages verified.')


if __name__ == '__main__':
    main()
