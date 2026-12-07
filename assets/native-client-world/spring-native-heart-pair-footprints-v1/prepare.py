"""Register two original heart footprints in their pinned native stand and walk banks."""

import argparse
from io import BytesIO
import json
from pathlib import Path
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
STARTER = runpy.run_path(str(HERE.parent / 'spring-native-starter-footprints-v1/prepare.py'))
M, C, READER = (STARTER[key] for key in ('M','CODEC','READER'))
IO = runpy.run_path(str(ROOT / 'assets/maps/spring-native-tutorial-bun-completion-v1/standing/native_frame_codec.py'))
ASSETS = {
    1042:(5, '1042-hearts-520', ((48,29,135,111),(114,99,194,168))),
    1043:(6, '1043-peach-heart-trail', ((44,15,158,110),(113,103,210,177))),
}
SOURCE = HERE / 'source-geometry.json'
OVERLAY = HERE / 'heart-pair-footprints-loose-overlay-v1'
DIGITS = {
    '5': ('111','100','111','001','111'),
    '2': ('111','001','111','100','111'),
    '0': ('111','101','101','101','111'),
}


def clusters(alpha):
    active = {(x,y) for y in range(alpha.height) for x in range(alpha.width) if alpha.getpixel((x,y))}
    groups = []
    while active:
        region = [active.pop()]
        for x,y in region:
            adjacent = {(x-1,y-1),(x,y-1),(x+1,y-1),(x-1,y),(x+1,y),(x-1,y+1),(x,y+1),(x+1,y+1)}
            discovered = active & adjacent
            active -= discovered
            region.extend(discovered)
        cols, rows = zip(*region,strict=True)
        groups.append({'box':[min(cols),min(rows),max(cols)+1,max(rows)+1], 'pixels':len(region)})
    return sorted(groups,key=lambda group:(group['box'][1],group['box'][0]))


def capture():
    registry = M['load'](STARTER['CATALOG'])
    items, originals = [], {}
    with ZipFile(STARTER['ARCHIVE']) as archive:
        prefix = STARTER['PREFIX']
        if M['hash_bytes'](archive.read(registry['sourceMember'])) != registry['sourceMemberSha256']:
            raise ValueError('Fixed footprint catalogue differs')
        exe_hash = M['hash_bytes'](archive.read(prefix+'Client.exe'))
        index = archive.read(prefix+'data/object.idx')
        package_size = archive.getinfo(prefix+'data/object.pkg').file_size
        packed = {r['path'].replace('\\','/').lower() for r in READER.parse_index(index,package_size)['entries']}
        for item,(resource,stem,crops) in ASSETS.items():
            row, = (row for row in registry['items'] if row['item_id'] == item)
            paths = [f'object/footprint/footprint{resource}_{action}.img' for action in ('stand','walk')]
            if row['category'] != 'footprint' or row['resource_id'] != resource or not set(paths)<=set(row['installed_files']) or set(paths)&packed:
                raise ValueError(f'Expected unshadowed registered footprint {item}')
            stand,walk = (archive.read(prefix+path) for path in paths)
            metadata,_ = C['inspect_native'](stand,metadata_only=True)
            if stand!=walk or (metadata['version'],metadata['directions'],metadata['declaredCanvas'],
                              metadata['frameCount'],metadata['trailingByteLength']) != (65536,4,[40,40],24,0):
                raise ValueError(f'Native paired footprint geometry differs at {item}')
            originals.update(dict.fromkeys(paths,stand))
            frames,seen,images = [],{},[]
            for frame in metadata['frames']:
                i = frame['index']
                image = C['decode_native_frame'](stand,frame)
                alpha = image.getchannel('A')
                values = [j for j,n in enumerate(alpha.histogram()) if j and n]
                parts = clusters(alpha)
                if len(values)!=1 or len(parts)!=2 or frame['pixelMode']!=3:
                    raise ValueError(f'Expected two footprint stamps and one alpha plateau at {item}/{i}')
                mirror = i-12 if 12<=i<18 else None
                if mirror is not None and image.tobytes()!=ImageOps.mirror(images[mirror]).tobytes():
                    raise ValueError(f'The native footprint direction mirror differs at {item}/{i}')
                frames.append({'index':i,'nativeOffset':frame['frameOffset'],'size':list(image.size),
                               'stampWindows':parts,'alpha':values[0],'mirrorOf':mirror,
                               'repeatOf':seen.setdefault(frame['encodedPixelSha256'],i)})
                images.append(image)
            icon = ROOT/'assets/items/footprints/icons'/f'{stem}.png'
            art = IO['record'](icon)
            provenance = IO['record'](icon.with_suffix('.png.provenance.json'))
            if IO['read'](ROOT/provenance['file'])['sha256'] != art['sha256']:
                raise ValueError(f'Owned footprint art and provenance differ at {item}')
            items.append({
                'itemId':item,'resourceId':resource,'nativePaths':paths,'sourceSha256':M['hash_bytes'](stand),
                'sourceMetadata':metadata,'nonPixelChunks':IO['framing'](stand,metadata['frames']),
                'frames':frames,'originalArt':art,'provenance':provenance,'artCrops':crops,
            })
    return {'schemaVersion':1,'sourceArchiveSha256':registry['sourceArchiveSha256'],
            'catalogMemberSha256':registry['sourceMemberSha256'],'clientExeSha256':exe_hash,'items':items},originals


def glyph(image, text):
    width = 4*len(text)-1
    origin = ((image.width-width)//2,(image.height-5)//2)
    draw = ImageDraw.Draw(image)
    marks = [(origin[0]+4*i+x,origin[1]+y) for i,ch in enumerate(text)
             for y,row in enumerate(DIGITS[ch]) for x,on in enumerate(row) if on=='1']
    for x,y in marks:
        if image.getpixel((x+1,y+1))[3]:
            draw.point((x+1,y+1),fill='#713529')
    for xy in marks:
        if image.getpixel(xy)[3]:
            draw.point(xy,fill='#fff1b3')


def paint_pair(art, row, decimal, flip=False):
    picture = Image.new('RGBA',tuple(row['size']))
    for index,(original,window) in enumerate(zip(art,row['stampWindows'],strict=True)):
        l,t,r,b = window['box']
        width,height = r-l,b-t
        target = original.resize((width,height),Image.Resampling.LANCZOS).convert('RGBA')
        if flip:
            target = ImageOps.mirror(target)
        matte = target.getchannel('A')
        threshold = 112 if decimal else 104
        visible = matte.point(lambda opacity: 255 if opacity>=threshold else 0)
        if not (0.65*window['pixels'] <= visible.histogram()[255] <= 1.15*window['pixels']):
            raise ValueError(f'Painted tread is too dense or too sparse at slot {row["index"]}/{index}')
        target.putalpha(visible)
        if decimal:
            glyph(target,('5','20')[index])
        target.putalpha(visible.point(lambda opacity: row['alpha'] if opacity else 0))
        picture.paste(target,(l,t),visible)
    return picture


def build(entry, check):
    item = entry['itemId']
    original = M['checked'](entry['originalArt'])
    with Image.open(original) as src:
        art = tuple(src.convert('RGBa').crop(rect) for rect in entry['artCrops'])
    template = bytearray(entry['sourceMetadata']['byteLength'])
    for chunk in entry['nonPixelChunks']:
        raw = bytes.fromhex(chunk['hex'])
        offset = chunk['offset']
        template[offset:offset+len(raw)] = raw
    frames = {}
    for row in entry['frames']:
        i,prior,mirror = (row[key] for key in ('index','repeatOf','mirrorOf'))
        if i != prior:
            frames[i] = frames[prior]
        elif mirror is not None and item == 1043:
            frames[i] = ImageOps.mirror(frames[mirror])
        else:
            frames[i] = paint_pair(art,row,item==1042,flip=mirror is not None)
    payload,_,decoded = C['replace_frames'](bytes(template),frames)
    metadata,_ = C['inspect_native'](payload,metadata_only=True)
    if IO['framing'](payload,metadata['frames']) != entry['nonPixelChunks']:
        raise ValueError(f'Footprint non-pixel bytes differ at {item}')
    pictures,records,unique = [],[],{}
    for ref,frame,(_,image) in zip(entry['frames'],metadata['frames'],decoded,strict=True):
        i,mirror = ref['index'],ref['mirrorOf']
        alpha = image.getchannel('A')
        values = [j for j,n in enumerate(alpha.histogram()) if j and n]
        if (values!=[ref['alpha']] or frame['frameOffset']!=ref['nativeOffset']
                or unique.setdefault(frame['encodedPixelSha256'],i)!=ref['repeatOf']
                or list(image.size)!=ref['size']):
            raise ValueError(f'Native stamp plateau, geometry or repeats differ at {item}/{i}')
        if mirror is not None:
            east = ImageOps.mirror(pictures[mirror])
            if alpha.tobytes()!=east.getchannel('A').tobytes() or (item==1043 and image.tobytes()!=east.tobytes()):
                raise ValueError(f'Native footprint mirror differs at {item}/{i}')
        pictures.append(image)
        records.append({'index':i,**IO['png_write'](HERE/str(item)/'frames'/f'{i:02}.png',image,check),
                        'offset':ref['nativeOffset'],'alphaPlateau':ref['alpha'],
                        'authoredVisiblePixels':sum(alpha.histogram()[1:])})
    items = [{**IO['write'](HERE/str(item)/Path(path).name,payload,check),'nativePath':path,
              'sourceSha256':entry['sourceSha256'],'sourcePacked':False,'sourceLoose':True,'frames':records}
             for path in entry['nativePaths']]
    return items,pictures


def tile(index,row,frame):
    sample = Image.new('RGBA',(40,40),'#4b6151' if index==0 else '#69513e')
    sample.alpha_composite(frame,tuple(row['nativeOffset']))
    return sample.resize((80,80),Image.Resampling.NEAREST)


def previews(frozen, art, check):
    board = Image.new('RGBA',(1118,386),'#293b33')
    draw = ImageDraw.Draw(board)
    motion = [Image.new('RGBA',(760,144),'#293b33') for _ in range(6)]
    for item,(source,frames) in enumerate(zip(frozen['items'],art,strict=True)):
        for row,frame in zip(source['frames'],frames,strict=True):
            heading,phase = divmod(row['index'],6)
            x,y = item*560 + 5 + phase*92,heading*96
            sample = tile(item,row,frame)
            board.alpha_composite(sample,(x,y))
            draw.text((x+2,y+81),f'{source["itemId"]} {heading+1}.{phase+1}',fill='#f9e5bd')
            motion[phase].alpha_composite(sample,(item*382+10+heading*88,26))
            ImageDraw.Draw(motion[phase]).text((item*382+10+heading*88,108),
                                               f'{source["itemId"]} / {heading+1}',fill='#f9e5bd')
    contact = IO['png_write'](HERE/'native-contact.png',board,check)
    stream = BytesIO()
    times = [105,105,105,105,105,230]
    motion[0].save(stream,format='PNG',save_all=True,append_images=motion[1:],duration=times,
                   loop=0,disposal=0,blend=0)
    native_demo = stream.getvalue()
    with Image.open(BytesIO(native_demo)) as demo:
        if demo.n_frames != len(motion) or demo.info['loop'] != 0:
            raise ValueError('Footprint motion sample lost a phase')
        for i,original in enumerate(motion):
            demo.seek(i)
            if demo.convert('RGBA').tobytes()!=original.tobytes() or demo.info['duration']!=times[i]:
                raise ValueError(f'Footprint motion sample drive differs at {i}')
    return {'nativeContact':contact,'reviewAnimation':IO['write'](HERE/'paired-fade-review.png',native_demo,check),
            'sampleDurationMs':times,'nativeRuntimeVerified':False,'userVisualAccepted':False}


def fixture(manifest, record, originals, check):
    with TemporaryDirectory(prefix='heart-pair-loose-footprints-') as temporary:
        client = Path(temporary)
        sentinel = b'Fixture marker for the loose resource installer.'
        (client/'Client.exe').write_bytes(sentinel)
        for path,source in originals.items():
            target = client/path
            target.parent.mkdir(parents=True,exist_ok=True)
            target.write_bytes(source)

        def install(*options):
            proc = subprocess.run([sys.executable,'-B','scripts/install-native-ui.py','--client-root',str(client),
                                   '--manifest',str(manifest),*options],cwd=ROOT,encoding='utf-8',capture_output=True,check=True)
            return json.loads(proc.stdout.splitlines()[-1])

        trial,applied = install(),install('--apply')
        exact = {path:IO['digest']((client/path).read_bytes()) for path in originals}
        expected = {row['nativePath']:row['sha256'] for row in IO['read'](manifest)['items']}
        same,restored = install('--apply'),install('--restore')
        if (trial['patchedLooseResources']!=4 or trial['patchedPackedResources']!=0 or not applied['applied']
                or not same.get('alreadyInstalled') or restored['restoredFiles']!=4 or exact!=expected
                or (client/'Client.exe').read_bytes()!=sentinel
                or any((client/path).read_bytes()!=original for path,original in originals.items())):
            raise ValueError('Paired footprint isolated install did not verify')
    IO['json_write'](OVERLAY/'fixture-receipt.json',{'schemaVersion':1,'manifest':record,
        'installedSha256ByPath':exact,'preflightApplyIdempotencyAndRestorationVerified':True,
        'nativeRuntimeVerified':False,'userVisualAccepted':False},check)


def verify_client(client, source, items):
    if M['hash_bytes']((client/'Client.exe').read_bytes()) != source['clientExeSha256']:
        raise ValueError('Actual footprint adapter differs')
    idx = (client/'data/object.idx').read_bytes()
    size = (client/'data/object.pkg').stat().st_size
    names = {row['path'].replace('\\','/').lower() for row in READER.parse_index(idx,size)['entries']}
    for item in items:
        path = item['nativePath']
        probe = M['hash_bytes']((client/path).read_bytes())
        if path in names or probe not in (item['sourceSha256'],item['sha256']):
            raise ValueError(f'Unknown or shadowed paired footprint at {path}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture',action='store_true')
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--verify-source',action='store_true')
    parser.add_argument('--verify-client',type=Path)
    parser.add_argument('--fixture',action='store_true')
    args = parser.parse_args()
    originals = None
    if args.capture or args.verify_source or args.fixture:
        source, originals = capture()
        IO['json_write'](SOURCE,source,args.check or not args.capture)
    source = IO['read'](SOURCE)
    made = [build(entry,args.check) for entry in source['items']]
    paths = [item for group,_ in made for item in group]
    review = IO['json_write'](HERE/'render-evidence.json',previews(source,[frames for _,frames in made],args.check),args.check)
    contract = IO['json_write'](OVERLAY/'source-contract.json',{
        'schemaVersion':1,'sourceArchiveSha256':source['sourceArchiveSha256'],
        'items':[{'nativePath':path,'sourcePacked':False,'sourceLoose':True,
                  'sourceSha256':entry['sourceSha256'],'metadata':entry['sourceMetadata']}
                 for entry in source['items'] for path in entry['nativePaths']],
    },args.check)
    IO['json_write'](HERE/'manifest.json',{'schemaVersion':1,'sourceGeometry':IO['record'](SOURCE),
                     'renderEvidence':review,'items':paths},args.check)
    manifest = OVERLAY/'manifest.json'
    record = IO['json_write'](manifest,{'schemaVersion':1,'purpose':__doc__,
                             'sourceContract':contract,'items':paths},args.check)
    if args.fixture:
        fixture(manifest,record,originals,args.check)
    if args.verify_client:
        verify_client(args.verify_client,source,paths)
    print('Heart footprints verified: 4 native paths, 96 registered positions.')


if __name__ == '__main__':
    main()
