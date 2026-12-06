"""Register the authored crimson flower wings to original fpack13 positions."""

import argparse
from math import cos, pi
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
SHARED = runpy.run_path(str(HERE.parent/'spring-native-crane-orchid-wings-v1/prepare.py'))
M, CODEC, SOURCE = SHARED['MOTION'],SHARED['CODEC'],SHARED['SOURCE']
ROOT, READER = M['ROOT'],M['READER']
GEOMETRY = HERE/'source-geometry.json'
GENERATION = HERE/'crimson-flower-master.png.generation.json'
MASTER = HERE/'crimson-flower-master.png'
PROMPT = HERE/'crimson-flower-prompt.txt'
REFERENCE = ROOT/'assets/items/wing-adornments/spirit-wings-a/111-rose-blossom-wings.png'
NATIVE_PATHS = [f'object/fpack/fpack13_{state}.img' for state in ('stand','walk')]
CANONICAL = [direction*6+phase%3 for direction in range(4) for phase in range(6)]
MIRROR_PAIRS = [[index,index+12] for index in range(3)]
PHASE_LIGHT = (0,1,-1)


def generation(check):
    with Image.open(MASTER) as master:
        dimensions = list(master.size)
        mode = master.mode
    if mode != 'RGBA' or dimensions != [1774,887]:
        raise ValueError(f'Unexpected original transparent atlas contract: {mode}, {dimensions}')
    return M['persist_json'](GENERATION,{'schemaVersion':1,'tool':'codex_builtin_imagegen',
        'requestedTransparentBackground':True,'model':None,'quality':None,
        'request':M['evidence'](PROMPT),'references':[M['evidence'](REFERENCE)],
        'output':M['evidence'](MASTER),'dimensions':dimensions,'mode':mode},check)


def alpha(image):
    return M['coverage'](image.getchannel('A'))


def capture():
    catalog = M['load'](SHARED['CATALOG'])['items']
    item, = [row for row in catalog if row['item_id'] == 111]
    if (item['category'],item['resource_id']) != ('fpack',13) or not set(NATIVE_PATHS) <= set(item['installed_files']):
        raise ValueError('Item 111 no longer selects the expected wearable wing slots')
    with ZipFile(SOURCE/'QQTang-Local-v1.3.4.zip') as archive:
        source,walk = (archive.read(SHARED['ARCHIVE_PREFIX']+native) for native in NATIVE_PATHS)
    if source != walk:
        raise ValueError('The original stand and walk rasters no longer share exact registration')
    metadata,_ = CODEC['inspect_native'](source,metadata_only=True)
    if (metadata['directions'] != 4 or len(metadata['frames']) != 24 or metadata['declaredCanvas'] != [100,100]
            or not metadata['strictDeclaredStructureAccepted'] or metadata['trailingByteLength']):
        raise ValueError('Source equipment canvas or frame sequence changed')
    headers,frames,images,recorded = [],[],[],{}
    cursor = 0
    for frame in metadata['frames']:
        index = frame['index']
        start = frame['pixelDataOffset']
        headers.append({'offset':cursor,'hex':source[cursor:start].hex()})
        cursor = start + frame['pixelByteLength']
        image = CODEC['decode_native_frame'](source,frame)
        expected_size = (34 if index//6 in (0,2) else 72,35)
        if frame['empty'] or frame['pixelMode'] != 3 or image.size != expected_size:
            raise ValueError(f'Original equipment frame changed at {index}')
        digest = M['hash_bytes'](image.tobytes())
        canonical = recorded.setdefault(digest,index)
        images.append(image)
        frames.append({'index':index,'canonical':canonical,'size':list(image.size),'offset':frame['frameOffset'],'alpha':alpha(image)})
    if cursor != len(source) or [row['canonical'] for row in frames] != CANONICAL:
        raise ValueError('The original pose repetition schedule changed')
    for raw_start in range(0,24,6):
        shapes = {images[i].getchannel('A').tobytes() for i in range(raw_start,raw_start+6)}
        if len(shapes) != 1:
            raise ValueError('One original direction no longer shares its silhouette across bobbing phases')
    for left,right in MIRROR_PAIRS:
        if images[left].transpose(Image.Transpose.FLIP_LEFT_RIGHT).tobytes() != images[right].tobytes():
            raise ValueError(f'Original exact left/right mirror differs at {left}/{right}')
    for index in (6,18):
        if images[index].getchannel('A').crop((34,0,38,35)).getbbox():
            raise ValueError('The four-pixel gap between the paired wings became occupied')
    return {'schemaVersion':1,'items':[{'itemId':111,'resourceId':13,'nativePaths':NATIVE_PATHS,
            'sourceSha256':M['hash_bytes'](source),'sourceLength':len(source),'headers':headers,
            'actorCanvas':[100,100],'positionsPerDirection':6,'sourceMirroredPairs':MIRROR_PAIRS,
            'pairedWingClearColumns':[34,38],'frames':frames,'generation':M['evidence'](GENERATION)}]}


def atmosphere(wing, phase):
    strength = PHASE_LIGHT[phase]
    if not strength:
        return wing
    native = wing.copy()
    pixels = native.load()
    for y in range(native.height):
        for x in range(native.width):
            red,green,blue,opacity = pixels[x,y]
            if opacity:
                # All phases share the same cutout. A gentle lacquer sheen moves across the outer petal.
                wave = cos((y/35+x/34)*pi)
                light = round(10*strength*(1-x/34)*wave)
                pixels[x,y] = (max(0,min(255,red+light)),max(0,min(255,green+light)),
                               max(0,min(255,blue+light)),opacity)
    return native


def interleave(wing, direction):
    if direction == 0:
        return wing
    mirrored = wing.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    if direction == 2:
        return mirrored
    pair = Image.new('RGBA',(72,35))
    pair.paste(wing,(0,0))
    pair.paste(mirrored,(38,0))
    return pair


def render(data,check):
    entry, = data['items']
    atlas_file = SHARED['generated_master'](entry['generation'])
    with Image.open(atlas_file) as atlas:
        half = atlas.width//2
        art = [SHARED['trim'](atlas.crop((column*half,0,(column+1)*half,atlas.height)),
                              'crimson flower wings',column) for column in range(2)]
    source_window = entry['frames'][0]
    leaves, fit_metrics = [], []
    for artwork in art:
        wing, fit = SHARED['fit'](artwork,source_window,1)
        # Strip faint matte pixels while keeping the lacquer edge and complete petal tips.
        floor = max(32,fit['matteFloor'])
        wing.putalpha(wing.getchannel('A').point(lambda value: value if value >= floor else 0))
        leaves.append(wing)
        fit_metrics.append({**fit,'matteFloor':floor})
    poses = {}
    for index in sorted(set(CANONICAL)):
        direction, phase = index//6,index%6
        face = int(direction==3)
        poses[index] = interleave(atmosphere(leaves[face],phase),direction)
    blank = bytearray(entry['sourceLength'])
    for header in entry['headers']:
        payload = bytes.fromhex(header['hex'])
        start = header['offset']
        blank[start:start+len(payload)] = payload
    output,_,decoded = CODEC['replace_frames'](bytes(blank),{index:poses[ref] for index,ref in enumerate(CANONICAL)})
    if any(output[ptr['offset']:ptr['offset']+len(bytes.fromhex(ptr['hex']))].hex()!=ptr['hex'] for ptr in entry['headers']):
        raise ValueError('Encoded native equipment envelope changed')
    binary = M['persist'](HERE/'fpack13.img',output,check)
    contact = Image.new('RGB',(648,432),'#2c423b')
    label = ImageDraw.Draw(contact)
    results,metrics,readback,keys = [],[],{},{}
    for slot,picture in decoded:
        index = slot['index']
        frame = entry['frames'][index]
        if (list(picture.size)!=frame['size'] or slot['frameOffset']!=frame['offset'] or
                keys.setdefault(M['hash_bytes'](picture.tobytes()),index)!=frame['canonical']):
            raise ValueError(f'Encoded native alias sequence or frame registration changed at {index}')
        native_alpha = alpha(picture)
        boundary = max(abs(a-b) for before,after in zip(frame['alpha'],native_alpha,strict=True)
                       for a,b in zip(before['box'],after['box'],strict=True))
        coverage = max(abs(after['pixels']/before['pixels']-1) for before,after in zip(frame['alpha'],native_alpha,strict=True))
        if boundary>1 or coverage>0.12:
            raise ValueError(f'Encoded native transparency differs at {index}')
        if index//6 in (1,3) and picture.getchannel('A').crop((34,0,38,35)).getbbox():
            raise ValueError(f'Encoded wing pair crossed the original central gap at {index}')
        face=int(index//6==3)
        readback[index]=picture
        results.append({'index':index,**M['persist_png'](HERE/'frames'/f'frame-{index:02}.png',picture,check)})
        metrics.append({'index':index,'nativeAlpha':native_alpha,'maximumAlphaBoundError':boundary,
                        'maximumAlphaCoverageDifference':coverage,'atlasCell':face,**fit_metrics[face]})
        x,y = (index%6)*108,(index//6)*108
        ox,oy = frame['offset']
        contact.paste(picture,(x+4+ox,y+4+oy),picture)
        label.text((x+5,y+3),str(index),fill='#f4e8ce')
    if len(keys)!=12:
        raise ValueError('The final sequence must retain twelve distinct original raster slots')
    for left,right in entry['sourceMirroredPairs']:
        if readback[left].transpose(Image.Transpose.FLIP_LEFT_RIGHT).tobytes()!=readback[right].tobytes():
            raise ValueError('Opposing side poses must remain exact mirrors')
    manifest = {'schemaVersion':1,'sourceGeometry':M['evidence'](GEOMETRY),
                'items':[{'nativePath':path,'sourceSha256':entry['sourceSha256'],**binary,'frames':results}
                         for path in entry['nativePaths']],
                'nativeRuntimeVerified':False,'userVisualAccepted':False}
    proof = M['persist_png'](HERE/'native-contact.png',contact,check)
    M['persist_json'](HERE/'manifest.json',manifest,check)
    M['persist_json'](HERE/'render-evidence.json',{'schemaVersion':1,'actorCanvasContact':proof,'frames':metrics},check)
    print('Verified 2 wing paths, 48 decoded positions, 12 unique raster classes and 3 side mirror pairs.')
    return manifest


def verify_live(manifest, client):
    index = (client/'data/object.idx').read_bytes()
    length = (client/'data/object.pkg').stat().st_size
    packed = {row['path'].replace('\\','/').lower() for row in READER.parse_index(index,length)['entries']}
    observed = set()
    for row in manifest['items']:
        if row['nativePath'].lower() in packed:
            raise ValueError('Expected a loose wearable path without a packed shadow')
        current = M['hash_bytes']((client/row['nativePath']).read_bytes())
        if current not in (row['sourceSha256'],row['sha256']):
            raise ValueError(f'Unexpected active wearable resource at {row["nativePath"]}')
        observed.add(current)
    if len(observed)!=1:
        raise ValueError('Actual stand and walk variants no longer carry the same native payload')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture',action='store_true')
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--verify-source',action='store_true')
    parser.add_argument('--verify-client',type=Path)
    args = parser.parse_args()
    if args.capture:
        generation(args.check)
        M['persist_json'](GEOMETRY,capture(),args.check)
    data = M['load'](GEOMETRY)
    if args.verify_source and capture()!=data:
        raise ValueError('Pinned original crimson flower wing source changed')
    delivery = render(data,args.check)
    if args.verify_client:
        verify_live(delivery,args.verify_client)
