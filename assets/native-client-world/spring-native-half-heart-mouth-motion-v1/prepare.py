"""Register the two original half-heart shell wings in their native mouth banks."""

import argparse
from io import BytesIO
import json
from pathlib import Path
import re
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
MASK = runpy.run_path(str(HERE.parent/'spring-native-mouth-adornment-motion-v1/prepare.py'))
M, CODEC, READER, ROOT = (MASK[k] for k in ('M','CODEC','READER','ROOT'))
SHARED = MASK['SHARED']
ARCHIVE = MASK['SOURCE']/'QQTang-Local-v1.3.4.zip'
PREFIX = SHARED['ARCHIVE_PREFIX']
SELECTION = ROOT/'assets/native-client-ui/mouth-extra-v1/manifest.json'
GEOMETRY = HERE/'source-geometry.json'
MANIFEST = HERE/'manifest.json'
ITEMS = {3907: (211, 'left'), 3908: (212, 'right')}
CONFIGS = ('object/itemCFG.py', 'object/commodityCFG.py')
ROLL = (0, -0.075, -0.13, 0, 0.075, 0.12)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def index_names(index, size):
    return {row['path'].replace('\\','/').casefold()
            for row in READER.parse_index(index, size)['entries']}


def frame_headers(data, frames):
    sections, end = [], 0
    for frame in frames:
        start = frame['pixelDataOffset']
        sections.append({'offset': end, 'hex': data[end:start].hex()})
        end = start + frame['pixelByteLength']
    require(end == len(data), 'The last native mouth frame is not at the container boundary')
    return sections


def catalog_row(data, item, native):
    expression = rb"(?m)^\s*" + str(item).encode() + rb"\s*:\(\s*'mouth'\s*,\s*" + str(native).encode() + rb"\s*,"
    match = re.search(expression, data)
    require(match is not None and re.search(rb'(?m)^version\s*=\s*848\s*$', data),
            f'The native catalogue no longer registers {item} as mouth/{native}')
    return data.count(b'\n', 0, match.start()) + 1


def capture():
    catalogue = {item['item_id']: item for item in M['load'](SHARED['CATALOG'])['items']}
    paintings = {item['resourceNumber']: item for item in M['load'](SELECTION)['items']}
    route = M['load'](MASK['ROUTE'])
    order = route['generalLayerOrder']
    sources, originals, aliases = [], {}, {}
    with ZipFile(ARCHIVE) as zip_file:
        require(M['hash_bytes'](zip_file.read(order['archiveMember'])) == order['sourceSha256'],
                'The fixed mouth layer order changed')
        package_info = zip_file.getinfo(PREFIX+'data/object.pkg')
        indexed = index_names(zip_file.read(PREFIX+'data/object.idx'), package_info.file_size)
        configs = {path: zip_file.read(PREFIX+path) for path in CONFIGS}
        for item, (native, side) in ITEMS.items():
            entry = catalogue[item]
            paths = [f'object/mouth/mouth{native}_{state}.img' for state in ('stand','walk')]
            require((entry['category'], entry['resource_id']) == ('mouth', native) and
                    set(paths) <= set(entry['installed_files']) and not set(paths) & indexed,
                    f'The explicit loose mouth registry changed at {item}')
            lines = {path: catalog_row(data, item, native) for path,data in configs.items()}
            original, walk = [zip_file.read(PREFIX+path) for path in paths]
            metadata, _ = CODEC['inspect_native'](original, metadata_only=True)
            require(original == walk and
                    (metadata['version'], metadata['declaredCanvas'], metadata['directions'],
                     metadata['frameCount'], metadata['trailingByteLength']) == (65536,[100,100],4,24,0),
                    f'The native stand/walk shell banks differ at {item}')
            originals.update(dict.fromkeys(paths, original))
            slots = []
            opposite = 'right' if side == 'left' else 'left'
            orientation = ('left', opposite, 'right', side)
            for frame in metadata['frames']:
                index = frame['index']
                require(not frame['empty'] and frame['pixelMode'] == 3, f'Unsupported native mouth slot {item}/{index}')
                image = CODEC['decode_native_frame'](original, frame)
                digest = M['hash_bytes'](image.tobytes())
                identity = f'{item}/{index}'
                slots.append({'index':index, 'sourceRGBA':digest, 'canonical':aliases.setdefault(digest, identity),
                              'artSide':orientation[index//6], 'size':list(image.size),
                              'offset':frame['frameOffset'], 'alpha':MASK['coverage'](image)})
            require(len({slot['sourceRGBA'] for slot in slots}) == 20, f'Expected 20 native phase classes at {item}')
            art = paintings[native]['frames'][0]['derivedFrom']
            require(art['singleSubjectModelRepair'] and art['jobId'] == f'mouth{native}-single-fix',
                    f'The paired original art selection changed at {item}')
            for record in (art, art['provenance'], art['generationRecord']):
                M['checked'](record)
            sources.append({'itemId':item,'resourceId':native,'side':side,'fixedConfigLines':lines,
                            'nativePaths':paths,'sourceSha256':M['hash_bytes'](original),
                            'sourceMetadata':metadata,'slots':slots,'sourceHeaders':frame_headers(original,metadata['frames']),
                            'originalArt':{key:art[key] for key in ('file','sha256','provenance','generationRecord')}})
    return {'schemaVersion':1,'sourceArchiveSha256':route['sourceArchive']['sha256'],
            'fixedConfigSha256':{path:M['hash_bytes'](data) for path,data in configs.items()},
            'nativeMouthDrawOrder':order,'items':sources,'distinctSourcePhasesAcrossPair':len(aliases)}, originals


def tilt(picture, side, index):
    roll = ROLL[index % 6] * (1 if side == 'left' else -1)
    width,height = picture.size
    pad = round(width*max(map(abs,ROLL))) + 4
    padded = Image.new('RGBA',(width,height+2*pad))
    padded.alpha_composite(picture,(0,pad))
    # Pin the inner edge beside the cut gem while the outer shell follows the native phase.
    hinge = width-1 if side == 'left' else 0
    turned = padded.convert('RGBa').transform(padded.size, Image.Transform.AFFINE,
               (1,0,0,roll,1,-roll*hinge), Image.Resampling.BICUBIC).convert('RGBA')
    return MASK['trim'](turned)


def fit_wing(pose, slot):
    """Compress the shell around its own silhouette centre line."""
    width,height = pose.size
    middle = []
    alpha = pose.getchannel('A')
    for x in range(0,width,16):
        edge = min(width,x+16)
        box = alpha.crop((x,0,edge,height)).getbbox()
        middle.append((x,(box[1]+box[3])/2 if box else height/2))
    middle.append((width,middle[-1][1]))
    work = pose.convert('RGBa')
    for scale in (1, .94, .88, .82, .76, .7, .64, .58, .52, .46, .42, .38, .34, .30):
        strips = []
        for (left,m0),(right,m1) in zip(middle,middle[1:]):
            y0, y1 = m0*(1-1/scale), m1*(1-1/scale)
            strips.append(((left,0,right,height),
                           (left,y0,left,y0+height/scale,right,y1+height/scale,right,y1)))
        projected = work.transform(work.size,Image.Transform.MESH,strips,Image.Resampling.BICUBIC)
        crop = projected.getchannel('a').point(lambda a: 255 if a>=16 else 0).getbbox()
        frame = projected.crop(crop).resize(tuple(slot['size']),Image.Resampling.LANCZOS).convert('RGBA')
        encoded_alpha = frame.getchannel('A').point(M['ALPHA_LUT'])
        metrics = M['coverage'](encoded_alpha)
        if all(row['box'] for row in metrics):
            error,area = MASK['alpha_difference'](slot['alpha'],metrics)
            if error <= 1 and area <= .12:
                return frame,scale
    raise ValueError(f'Painted shell projection exceeds the wearable window at frame {slot["index"]}')


def render(entry, paintings, cache, seen, check):
    item = entry['itemId']
    template = bytearray(entry['sourceMetadata']['byteLength'])
    for section in entry['sourceHeaders']:
        begin = section['offset']
        data = bytes.fromhex(section['hex'])
        template[begin:begin+len(data)] = data
    slots = entry['slots']
    replacements, scales = {}, {}
    for slot in slots:
        index, identity, side = (slot[k] for k in ('index','canonical','artSide'))
        if identity not in cache:
            pose = tilt(paintings[side], side, index)
            picture, projection = fit_wing(pose, slot)
            cache[identity] = MASK['local_lighting'](picture,index), projection
        replacements[index],scales[index] = cache[identity]
    binary, _, decoded = CODEC['replace_frames'](bytes(template), replacements)
    require(frame_headers(binary, entry['sourceMetadata']['frames']) == entry['sourceHeaders'],
            f'Native mouth framing changed at {item}')
    record = M['persist'](HERE/f'mouth{entry["resourceId"]}.img', binary, check)
    proof, frames = [], []
    for (frame,image), slot in zip(decoded, slots, strict=True):
        index = slot['index']
        appearance = MASK['coverage'](image)
        error,area = MASK['alpha_difference'](slot['alpha'],appearance)
        digest = M['hash_bytes'](image.tobytes())
        canonical = seen.setdefault(digest, f'{item}/{index}')
        require(canonical == slot['canonical'] and frame['frameOffset'] == slot['offset']
                and list(image.size) == slot['size'] and digest != slot['sourceRGBA'] and error <= 1 and area <= .12,
                f'Native shell phase, window or alpha changed at {item}/{index} ({error}px, {area:.2%})')
        sample = M['persist_png'](HERE/str(item)/'frames'/f'{index:02}.png',image,check)
        proof.append({'index':index,**sample,'rgbaSha256':digest,'canonical':canonical,'alpha':appearance,
                      'shellProjectionScale':scales[index], 'maximumAlphaBoundError':error,
                      'maximumAlphaAreaDifference':area})
        frames.append((frame,image))
    return record,proof,frames


def preview(gallery, check):
    board = Image.new('RGBA',(1080,394),'#1b3832')
    motion = [Image.new('RGBA',(800,108),'#1b3832') for _ in range(6)]
    label = ImageDraw.Draw(board)
    for item_index, (item, frames) in enumerate(gallery):
        for frame, image in frames:
            direction, phase = divmod(frame['index'],6)
            x,y = item_index*540 + phase*90, direction*96 + 10
            view = Image.new('RGBA',(100,100))
            view.alpha_composite(image,tuple(frame['frameOffset']))
            thumb = view.resize((84,84),Image.Resampling.NEAREST)
            board.alpha_composite(thumb,(x,y))
            label.text((x+6,y+1),f'{item} {direction+1}.{phase+1}',fill='#f7e5b8')
            motion[phase].alpha_composite(view,(item_index*400+direction*100,0))
    buffer = BytesIO()
    motion[0].save(buffer, format='PNG', save_all=True, append_images=motion[1:], duration=115, loop=0,
                   disposal=0, blend=0)
    return {'nativeContact':M['persist_png'](HERE/'native-contact.png',board,check),
            'frameOrderPreview':M['persist'](HERE/'native-motion.png',buffer.getvalue(),check),
            'previewFrameDelayMs':115,'nativeFrameDurationVerified':False}


def deliver(geometry, check):
    cache,seen,paintings = {},{},{}
    items,contract,review,gallery = [],[],[],[]
    for entry in geometry['items']:
        record = entry['originalArt']
        M['checked'](record['provenance'])
        M['checked'](record['generationRecord'])
        with Image.open(M['checked'](record)) as picture:
            paintings[entry['side']] = MASK['trim'](picture.convert('RGBA'))
    for entry in geometry['items']:
        result, proof, frames = render(entry,paintings,cache,seen,check)
        for path in entry['nativePaths']:
            items.append({'nativePath':path, 'sourceSha256':entry['sourceSha256'], 'sourceLoose':True,
                          'sourcePacked':False, **result, 'frames':proof})
            contract.append({'nativePath':path,'sourceLoose':True,'sourcePacked':False,
                             'sourceSha256':entry['sourceSha256'],'metadata':entry['sourceMetadata']})
        review.append({'itemId':entry['itemId'],'frames':proof})
        gallery.append((entry['itemId'],frames))
    require(len(seen) == geometry['distinctSourcePhasesAcrossPair'], 'Unique native motion phases changed')
    sheet = preview(gallery,check)
    source = M['persist_json'](HERE/'source-contract.json',
        {'schemaVersion':1,'sourceArchiveSha256':geometry['sourceArchiveSha256'],'items':contract},check)
    M['persist_json'](HERE/'render-evidence.json',{'schemaVersion':1,'review':sheet,'items':review},check)
    manifest = {'schemaVersion':1,'purpose':__doc__,'sourceContract':source,'sourceGeometry':M['evidence'](GEOMETRY),
                'items':items,'nativeRuntimeVerified':False,'userVisualAccepted':False}
    M['persist_json'](MANIFEST, manifest,check)
    return manifest


def fixture(manifest, originals, check):
    def run(root,*options):
        result = subprocess.run([sys.executable,'-B','scripts/install-native-ui.py','--client-root',str(root),
                                 '--manifest',str(MANIFEST),*options], cwd=ROOT, capture_output=True,
                                encoding='utf-8')
        require(result.returncode == 0, result.stderr)
        return json.loads(result.stdout.splitlines()[-1])
    with TemporaryDirectory(prefix='linghu-half-heart-mouth-') as scratch:
        root = Path(scratch)
        marker = b'Temporary native installer fixture marker'
        (root/'Client.exe').write_bytes(marker)
        for native,binary in originals.items():
            path = root/native
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_bytes(binary)
        require(run(root)['patchedLooseResources'] == 4 and run(root,'--apply')['applied'],
                'Native mouth fixture preflight or apply failed')
        installed = {item['nativePath']:M['hash_bytes']((root/item['nativePath']).read_bytes())
                     for item in manifest['items']}
        require(installed == {item['nativePath']:item['sha256'] for item in manifest['items']}
                and run(root,'--apply')['alreadyInstalled'] and run(root,'--restore')['restoredFiles'] == 4
                and (root/'Client.exe').read_bytes() == marker
                and all((root/native).read_bytes() == binary for native,binary in originals.items()),
                'Native mouth fixture repeat apply or restoration failed')
    M['persist_json'](HERE/'fixture-receipt.json',
        {'schemaVersion':1,'installedSha256ByPath':installed,'restoredOriginalBytes':True,
         'repeatApplyVerified':True,'nativeRuntimeVerified':False},check)


def verify_client(root, geometry, manifest):
    metadata = geometry['nativeMouthDrawOrder']
    order = metadata['archiveMember'].removeprefix(PREFIX)
    require(M['hash_bytes']((root/order).read_bytes()) == metadata['sourceSha256'],
            'The active mouth layer order changed')
    packed = index_names((root/'data/object.idx').read_bytes(),(root/'data/object.pkg').stat().st_size)
    for item,(number,_) in ITEMS.items():
        for name in CONFIGS:
            catalog_row((root/name).read_bytes(),item,number)
    for record in manifest['items']:
        name = record['nativePath']
        digest = M['hash_bytes']((root/name).read_bytes())
        require(name not in packed and digest in (record['sha256'],record['sourceSha256']),
                f'Unexpected active mouth art: {name}')
        print(name, 'authored' if digest == record['sha256'] else 'fixed original', digest)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--capture',action='store_true')
    cli.add_argument('--check',action='store_true')
    cli.add_argument('--verify-source',action='store_true')
    cli.add_argument('--fixture',action='store_true')
    cli.add_argument('--verify-client',type=Path)
    args = cli.parse_args()
    if args.capture or args.verify_source or args.fixture:
        geometry, originals = capture()
        M['persist_json'](GEOMETRY,geometry,args.check or not args.capture)
    geometry = M['load'](GEOMETRY)
    manifest = deliver(geometry,args.check)
    if args.fixture:
        fixture(manifest,originals,args.check)
    if args.verify_client:
        verify_client(args.verify_client,geometry,manifest)
    print('Four native mouth banks and 96 occupied positions verified.')


if __name__ == '__main__':
    main()
