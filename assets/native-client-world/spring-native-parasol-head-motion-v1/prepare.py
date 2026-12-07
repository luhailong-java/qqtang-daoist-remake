"""Register the original jade leaf and red silk parasols in their native equipment banks."""

import argparse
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
HEAD = runpy.run_path(str(HERE.parent / 'spring-native-sun-moon-head-hearts-v1/prepare.py'))
IO, CODEC, READER = (HEAD[key] for key in ('IO', 'CODEC', 'READER'))
SOURCE = HERE / 'source-geometry.json'
OVERLAY = HERE / 'parasol-head-loose-overlay-v1'
LAYER = 'object/player/player_z.ini'
SETS = {
    4134: (74, '4134-jade-lotus-leaf-umbrella', 65536, 3, (15,34,241,159), (174,144,216,221)),
    4499: (96, '4499-red-silk-wedding-parasol', 65537, 8, (15,19,241,157), (116,150,177,236)),
}
ANGLES = ((-4,-2,0,3,2,-1),(3,1,-2,-3,0,2),(0,0,0,0,0,0),(0,1,3,-2,-3,-1))


def measure(slots, images, actors):
    results = []
    for name, layers in actors.items():
        for slot, image in zip(slots, images, strict=True):
            i = slot['index']
            portrait = Image.new('RGBA', (100,100))
            origin, face = layers['face'][i]
            portrait.alpha_composite(face, tuple(origin))
            results.append({'actor': name, 'index':i, 'faceOverlapAlpha':HEAD['coverage'](image,portrait,slot['nativeOffset'])})
    return results


def capture():
    registry = IO['read'](HEAD['CATALOG'])
    context = {actor: {part:IO['record'](path) for part,path in paths.items()} for actor,paths in HEAD['ACTORS'].items()}
    actors = HEAD['load_actors'](context)
    all_items, originals = [], {}
    with ZipFile(HEAD['ARCHIVE']) as archive:
        prefix = HEAD['PREFIX']
        registry_sha = IO['digest'](archive.read(registry['sourceMember']))
        if registry_sha != registry['sourceMemberSha256']:
            raise ValueError('Fixed equipment registrations differ')
        index = archive.read(prefix+'data/object.idx')
        size = archive.getinfo(prefix+'data/object.pkg').file_size
        packed = {entry['path'].replace('\\','/').lower() for entry in READER.parse_index(index,size)['entries']}
        layer = archive.read(prefix+LAYER)
        exe_sha = IO['digest'](archive.read(prefix+'Client.exe'))
        for item,(resource,stem,version,mode,canopy,shaft) in SETS.items():
            paths = [f'object/thadorn/thadorn{resource}_{action}.img' for action in ('stand','walk')]
            reg, = (row for row in registry['items'] if row['item_id']==item)
            if reg['resource_id']!=resource or reg['category']!='thadorn' or not set(paths)<=set(reg['installed_files']) or set(paths)&packed:
                raise ValueError(f'Expected unshadowed registered parasol {item}')
            stand,walk = (archive.read(prefix+path) for path in paths)
            metadata,_ = CODEC['inspect_native'](stand,metadata_only=True)
            if stand!=walk or (metadata['version'],metadata['declaredCanvas'],metadata['directions'],
                              metadata['frameCount'],metadata['trailingByteLength'])!=(version,[100,100],4,24,0):
                raise ValueError(f'Original stand/walk banks differ at {item}')
            frames, history, exact = [], [], {}
            for frame in metadata['frames']:
                i = frame['index']
                image = CODEC['decode_native_frame'](stand,frame)
                alpha = image.getchannel('A')
                bottom = alpha.crop((0,58,image.width,image.height)).point(lambda a:255 if a>=64 else 0).getbbox()
                mirror = i-12 if 12<=i<18 else None
                if frame['pixelMode'] != mode or not bottom:
                    raise ValueError(f'Unexpected parasol stem and codec at {item}/{i}')
                if mirror is not None and image.tobytes()!=ImageOps.mirror(history[mirror]).tobytes():
                    raise ValueError(f'Original side-facing mirror differs at {item}/{i}')
                frames.append({'index':i,'nativeOffset':frame['frameOffset'],'size':list(image.size),
                               'sourceAlpha':IO['measure'](image),'stemTopBandX':(bottom[0]+bottom[2])//2,
                               'stemBottom':58+bottom[3],'mirrorOf':mirror,
                               'repeatOf':exact.setdefault(frame['encodedPixelSha256'],i)})
                history.append(image)
            path = HEAD['ICON_DIR']/f'{stem}.png'
            art, derivation = IO['record'](path), IO['record'](path.with_suffix('.png.provenance.json'))
            if IO['read'](HEAD['checked'](derivation))['sha256']!=art['sha256']:
                raise ValueError(f'Original parasol art provenance differs at {item}')
            all_items.append({'itemId':item,'resourceId':resource,'nativePaths':paths,'sourceSha256':IO['digest'](stand),
                              'originalArt':art,'provenance':derivation,'canopyCrop':canopy,'stemCrop':shaft,
                              'frames':frames,'metadata':metadata,'nonPixelChunks':IO['framing'](stand,metadata['frames']),
                              'sourceOverlap':measure(frames,history,actors)})
            originals.update(dict.fromkeys(paths,stand))
    layers = HEAD['RawConfigParser']()
    layers.read_string(layer.decode('gb18030'))
    parts = ('leg','cloth','face','hair','cap','thadorn')
    order = [sorted(parts,key=lambda part:layers.getint('walk',f'{part}_z_{direction}')) for direction in HEAD['DIRECTIONS']]
    if any(row[-1]!='thadorn' for row in order):
        raise ValueError('Native layer-depth ordering differs')
    return {'schemaVersion':1, 'sourceArchiveSha256':registry['sourceArchiveSha256'],'clientExeSha256':exe_sha,
            'catalogMemberSha256':registry_sha,'layerDepthConfig':{'nativePath':LAYER,'sha256':IO['digest'](layer)},
            'items':all_items,'previewRoleLayers':context,'previewLayerOrder':order}, originals


def crop_alpha(sprite):
    visible = sprite.getchannel('a').point(lambda v:255 if v>=8 else 0).getbbox()
    return sprite.crop(visible)


def paint(canopy, stem, item, row):
    width,height = row['size']
    heading,phase = divmod(row['index'],6)
    angle = ANGLES[heading][phase]
    width_out = width - (3 if item==4499 else 1)
    height_out = ((30,32,31,33,31,32) if item==4134 else (32,31,34,32,31,34))[phase]
    height_out += (0,1,0,-1)[heading]
    leaf = ImageOps.mirror(canopy) if heading==3 else canopy
    brim = leaf.resize((width_out*4,height_out*4),Image.Resampling.LANCZOS)
    brim = crop_alpha(brim.rotate(angle,resample=Image.Resampling.BICUBIC,expand=True))
    brim = brim.resize((width_out,height_out),Image.Resampling.LANCZOS).convert('RGBA')
    # Place the original stem at the source's lower hardware line. The canopy covers its upper joint.
    joint_y = height_out - 6
    stem_h = min(height,row['stemBottom'])-joint_y
    stem_w = 7 if item==4134 else 8
    shape = ImageOps.mirror(stem) if heading in (1,3) else stem
    shaft = shape.resize((stem_w,stem_h),Image.Resampling.LANCZOS).convert('RGBA')
    shaft_x = min(max(0,row['stemTopBandX']-stem_w//2),width-stem_w)
    picture = Image.new('RGBA',(width,height))
    picture.alpha_composite(shaft,(shaft_x,joint_y))
    picture.alpha_composite(brim,((width-width_out)//2,2))
    return picture


def rebuild(entry, check):
    item = entry['itemId']
    with Image.open(HEAD['checked'](entry['originalArt'])) as image:
        owned = image.convert('RGBa')
        canopy = crop_alpha(owned.crop(tuple(entry['canopyCrop'])))
        stem = crop_alpha(owned.crop(tuple(entry['stemCrop'])))
    template = bytearray(entry['metadata']['byteLength'])
    for chunk in entry['nonPixelChunks']:
        offset, raw = chunk['offset'], bytes.fromhex(chunk['hex'])
        template[offset:offset+len(raw)] = raw
    rendered = {}
    for row in entry['frames']:
        index,alias,mirror = (row[k] for k in ('index','repeatOf','mirrorOf'))
        if index!=alias:
            rendered[index] = rendered[alias]
        elif mirror is not None:
            rendered[index] = ImageOps.mirror(rendered[mirror])
        else:
            rendered[index] = paint(canopy,stem,item,row)
    output,_,decoded = CODEC['replace_frames'](bytes(template),rendered)
    metadata,_ = CODEC['inspect_native'](output,metadata_only=True)
    if IO['framing'](output,metadata['frames'])!=entry['nonPixelChunks']:
        raise ValueError(f'Parasol non-pixel bytes differ for item {item}')
    previews,images,seen = [],[],{}
    for reference,frame,(_,image) in zip(entry['frames'],metadata['frames'],decoded,strict=True):
        index = frame['index']
        mirror = reference['mirrorOf']
        if (list(image.size)!=reference['size'] or frame['frameOffset']!=reference['nativeOffset']
                or seen.setdefault(frame['encodedPixelSha256'],index)!=reference['repeatOf']
                or mirror is not None and image.tobytes()!=ImageOps.mirror(images[mirror]).tobytes()
                or not image.getchannel('A').getbbox()):
            raise ValueError(f'Parasol index, mirror, geometry or alias differs at {item}/{index}')
        images.append(image)
        previews.append({'index':index,**IO['png_write'](HERE/str(item)/'frames'/f'{index:02}.png',image,check),
                         'alpha':IO['measure'](image),'offset':frame['frameOffset']})
    items = [{**IO['write'](HERE/str(item)/Path(path).name,output,check),'nativePath':path,
              'sourcePacked':False,'sourceLoose':True,'sourceSha256':entry['sourceSha256'],'frames':previews}
             for path in entry['nativePaths']]
    return items,images


def review(frozen, art, check):
    actors = HEAD['load_actors'](frozen['previewRoleLayers'])
    board = Image.new('RGB',(1272,900),'#263b34')
    labels = ImageDraw.Draw(board)
    records = []
    for item_idx,(entry,images) in enumerate(zip(frozen['items'],art,strict=True)):
        own = measure(entry['frames'],images,actors)
        for candidate, source in zip(own,entry['sourceOverlap'],strict=True):
            if (candidate['actor'],candidate['index'])!=(source['actor'],source['index']):
                raise ValueError('Parasol face samples differ')
            if any(candidate['faceOverlapAlpha'][k]>n for k,n in source['faceOverlapAlpha'].items()):
                raise ValueError(f'Face coverage increased in item {entry["itemId"]}: {candidate} vs {source}')
        records.append({'itemId':entry['itemId'],'sourceOverlap':entry['sourceOverlap'],'authoredOverlap':own})
        for j,(name,layers) in enumerate(actors.items()):
            for row,image in zip(entry['frames'],images,strict=True):
                direction,phase = divmod(row['index'],6)
                x,y = j*636+phase*106, item_idx*450+direction*112
                tile = Image.new('RGBA',(100,100),'#486051' if j==0 else '#745639')
                for layer in frozen['previewLayerOrder'][direction]:
                    if layer in layers:
                        offset, body = layers[layer][row['index']]
                        tile.alpha_composite(body,tuple(offset))
                tile.alpha_composite(image,tuple(row['nativeOffset']))
                board.paste(tile.convert('RGB'),(x+2,y))
                labels.text((x+4,y+100),f'{entry["itemId"]} {name} {direction+1}.{phase+1}',fill='#f8e4c1')
    return IO['json_write'](HERE/'render-evidence.json',{'schemaVersion':1,
        'nativeContact':IO['png_write'](HERE/'native-contact.png',board,check),'items':records,
        'nativeRuntimeVerified':False,'userVisualAccepted':False},check)


def fixture(manifest, record, originals, check):
    with TemporaryDirectory(prefix='spring-parasol-head-fixture-') as directory:
        client = Path(directory)
        sentinel = b'Inert review marker.'
        (client/'Client.exe').write_bytes(sentinel)
        for path,data in originals.items():
            target = client/path
            target.parent.mkdir(parents=True,exist_ok=True)
            target.write_bytes(data)

        def run(*flags):
            p = subprocess.run([sys.executable,'-B','scripts/install-native-ui.py','--client-root',str(client),
                                '--manifest',str(manifest),*flags],cwd=ROOT,check=True,capture_output=True,encoding='utf-8')
            return json.loads(p.stdout.splitlines()[-1])

        preflight, applied = run(),run('--apply')
        actual = {path:IO['digest']((client/path).read_bytes()) for path in originals}
        expected = {row['nativePath']:row['sha256'] for row in IO['read'](manifest)['items']}
        same, restored = run('--apply'),run('--restore')
        if (preflight['patchedLooseResources']!=4 or preflight['patchedPackedResources']!=0 or not applied['applied']
                or not same.get('alreadyInstalled') or restored['restoredFiles']!=4 or actual!=expected
                or (client/'Client.exe').read_bytes()!=sentinel
                or any((client/path).read_bytes()!=raw for path,raw in originals.items())):
            raise ValueError('Isolated parasol install/restore differs')
    IO['json_write'](OVERLAY/'fixture-receipt.json',{'schemaVersion':1,'manifest':record,'installedSha256ByPath':actual,
        'preflightApplyIdempotencyAndRestorationVerified':True,'nativeRuntimeVerified':False,'userVisualAccepted':False},check)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--verify-source',action='store_true')
    parser.add_argument('--verify-client',type=Path)
    args = parser.parse_args()
    originals = None
    if args.capture or args.fixture or args.verify_source:
        raw, originals = capture()
        IO['json_write'](SOURCE,raw,args.check or not args.capture)
    source = IO['read'](SOURCE)
    rebuilt = [rebuild(row,args.check) for row in source['items']]
    items = [entry for bank,_ in rebuilt for entry in bank]
    evidence = review(source,[images for _,images in rebuilt],args.check)
    contract = IO['json_write'](OVERLAY/'source-contract.json',{'schemaVersion':1,'sourceArchiveSha256':source['sourceArchiveSha256'],
        'items':[{'nativePath':path,'sourcePacked':False,'sourceLoose':True,'sourceSha256':row['sourceSha256'],
                  'metadata':row['metadata']} for row in source['items'] for path in row['nativePaths']]},args.check)
    IO['json_write'](HERE/'manifest.json',{'schemaVersion':1,'sourceGeometry':IO['record'](SOURCE),
                     'renderEvidence':evidence,'items':items},args.check)
    manifest = OVERLAY/'manifest.json'
    record = IO['json_write'](manifest,{'schemaVersion':1,'purpose':__doc__,'sourceContract':contract,'items':items},args.check)
    if args.fixture:
        fixture(manifest,record,originals,args.check)
    if args.verify_client:
        HEAD['verify_client'](args.verify_client,source,items)
    print('Parasol motion verified: 4 loose paths, 96 native frame positions.')


if __name__=='__main__':
    main()
