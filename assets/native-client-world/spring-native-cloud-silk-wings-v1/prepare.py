"""Fit original Cloud Silk wing artwork to its native head equipment paths."""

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
PATHS = [f'object/thadorn/thadorn78_{action}.img' for action in ('stand', 'walk')]
SOURCE = HERE / 'source-geometry.json'
OVERLAY = HERE / 'cloud-silk-wings-loose-overlay-v1'
ICON = ROOT / 'assets/items/head-adornments/icons/3035-ivory-jade-angel-wings.png'
LAYER = 'object/player/player_z.ini'
PHASES = (
    # Feather roll and local plume height for each of the six original positions.
    (-14, 18), (-4, 23), (5, 20), (13, 21), (19, 20), (5, 22),
)


def face_measurements(frames, images, actors):
    rows = []
    for name, layers in actors.items():
        for frame, image in zip(frames, images, strict=True):
            i = frame['index']
            origin, portrait = layers['face'][i]
            face = Image.new('RGBA', (100, 100))
            face.alpha_composite(portrait, tuple(origin))
            rows.append({'actor': name, 'index': i,
                         'alpha': HEAD['coverage'](image, face, frame['nativeOffset'])})
    return rows


def capture():
    registry = IO['read'](HEAD['CATALOG'])
    entry, = (entry for entry in registry['items'] if entry['item_id'] == 3035)
    if entry['resource_id'] != 78 or entry['category'] != 'thadorn' or not set(PATHS) <= set(entry['installed_files']):
        raise ValueError('Cloud Silk wing registry differs')
    with ZipFile(HEAD['ARCHIVE']) as archive:
        prefix = HEAD['PREFIX']
        registry_sha = IO['digest'](archive.read(registry['sourceMember']))
        if registry_sha != registry['sourceMemberSha256']:
            raise ValueError('Pinned equipment registry differs')
        index = archive.read(prefix+'data/object.idx')
        package_size = archive.getinfo(prefix+'data/object.pkg').file_size
        packed = {row['path'].replace('\\', '/').lower() for row in READER.parse_index(index, package_size)['entries']}
        if set(PATHS) & packed:
            raise ValueError('A packed entry would shadow the loose Cloud Silk wing')
        stand, walk = (archive.read(prefix+path) for path in PATHS)
        layer = archive.read(prefix+LAYER)
        exe_sha = IO['digest'](archive.read(prefix+'Client.exe'))
    metadata, _ = CODEC['inspect_native'](stand, metadata_only=True)
    if stand != walk or (metadata['version'], metadata['declaredCanvas'], metadata['directions'],
                         metadata['frameCount'], metadata['trailingByteLength']) != (65536,[100,100],4,24,0):
        raise ValueError('Cloud Silk wing source windows differ')
    frames, images = HEAD['banks'](metadata, stand)
    for frame, image in zip(frames, images, strict=True):
        visible = image.getchannel('A').point(lambda v: 255 if v >= 128 else 0).getbbox()
        frame['strongAlphaBounds'] = list(visible)
    context = {actor: {part: IO['record'](path) for part,path in layers.items()}
               for actor,layers in HEAD['ACTORS'].items()}
    layer_config = HEAD['RawConfigParser']()
    layer_config.read_string(layer.decode('gb18030'))
    parts = ('leg','cloth','face','hair','cap','thadorn')
    layer_orders = [sorted(parts,key=lambda part:layer_config.getint('walk', f'{part}_z_{d}')) for d in HEAD['DIRECTIONS']]
    if not all(row[-1]=='thadorn' for row in layer_orders):
        raise ValueError('Cloud Silk wing native depth differs')
    art = IO['record'](ICON)
    derivation = IO['record'](ICON.with_name(ICON.name+'.provenance.json'))
    if IO['read'](HEAD['checked'](derivation))['sha256'] != art['sha256']:
        raise ValueError('Cloud Silk inventory original and provenance differ')
    source = {
        'schemaVersion':1, 'itemId':3035, 'resourceId':78, 'nativePaths':PATHS,
        'sourceSha256':IO['digest'](stand), 'sourceArchiveSha256':registry['sourceArchiveSha256'],
        'catalogMemberSha256':registry_sha, 'clientExeSha256':exe_sha,
        'layerDepthConfig':{'nativePath':LAYER, 'sha256':IO['digest'](layer)},
        'previewLayerOrder':layer_orders, 'art':art, 'provenance':derivation, 'metadata':metadata, 'frames':frames,
        'nativeHeaderChunks':IO['framing'](stand,metadata['frames']), 'previewRoleLayers':context,
        'sourceFaceOverlap':face_measurements(frames,images,HEAD['load_actors'](context)),
    }
    return source, dict.fromkeys(PATHS,stand)


def feather(source, width, height, angle):
    work = source.resize((width*4,height*4),Image.Resampling.LANCZOS)
    work = work.rotate(angle,resample=Image.Resampling.BICUBIC,expand=True)
    return work.resize((round(work.width/4),round(work.height/4)),Image.Resampling.LANCZOS).convert('RGBA')


def placed(canvas, sprite, x, y):
    x = min(max(x, 0), canvas.width - sprite.width)
    y = min(max(y, 0), canvas.height - sprite.height)
    if x < 0 or y < 0:
        raise ValueError('A painted wing does not fit in its native window')
    canvas.alpha_composite(sprite, (x,y))


def paint(wings, clasp, slot):
    width, height = slot['size']
    x0, y0, x1, _ = slot['strongAlphaBounds']
    direction, phase = divmod(slot['index'],6)
    angle, plume = PHASES[phase]
    if phase in (1,3,4):
        y0 = max(0,y0-(3 if phase == 3 else 1))
    useful = x1-x0
    canvas = Image.new('RGBA',(width,height))
    if direction == 0:
        plume_image = feather(wings[0],min(useful-3, width-9),plume,angle+6)
        placed(canvas,plume_image,x1-plume_image.width,y0)
        stone = clasp.resize((10,10),Image.Resampling.LANCZOS).convert('RGBA')
        placed(canvas,stone,x1-12,y0+4+max(0,phase-2))
    else:
        span = min(round(useful*0.53), (width-2)//2)
        left = feather(wings[0],span,plume,angle)
        right = feather(wings[1],span,plume,-angle)
        joint = (x0+x1)//2
        placed(canvas,left,joint-left.width+3,y0)
        placed(canvas,right,joint-3,y0)
        stone = clasp.resize((16,12),Image.Resampling.LANCZOS).convert('RGBA')
        placed(canvas,stone,joint-8,y0+4+max(0,phase-2))
    return canvas


def build(source, check):
    template = bytearray(source['metadata']['byteLength'])
    for chunk in source['nativeHeaderChunks']:
        raw = bytes.fromhex(chunk['hex'])
        start = chunk['offset']
        template[start:start+len(raw)] = raw
    with Image.open(HEAD['checked'](source['art'])) as original:
        icon = original.convert('RGBa')
        wings = (icon.crop((15,77,119,178)), icon.crop((137,77,241,178)))
        clasp = icon.crop((98,102,158,156))
    generated = {}
    for row in source['frames']:
        i, prior, reflection = (row[key] for key in ('index','repeatOf','mirrorOf'))
        if i != prior:
            generated[i] = generated[prior]
        elif reflection is not None:
            generated[i] = ImageOps.mirror(generated[reflection])
        else:
            generated[i] = paint(wings,clasp,row)
    raw, _, decoded = CODEC['replace_frames'](bytes(template),generated)
    metadata, _ = CODEC['inspect_native'](raw,metadata_only=True)
    if IO['framing'](raw,metadata['frames']) != source['nativeHeaderChunks']:
        raise ValueError('Cloud Silk wing non-pixel bytes changed')
    images, previews, groups = [], [], {}
    for frame, ref, (_, image) in zip(metadata['frames'],source['frames'],decoded,strict=True):
        i = frame['index']
        reflection = ref['mirrorOf']
        if (
            list(image.size) != ref['size'] or list(frame['frameOffset']) != ref['nativeOffset']
            or groups.setdefault(frame['encodedPixelSha256'],i) != ref['repeatOf']
            or reflection is not None and image.tobytes() != ImageOps.mirror(images[reflection]).tobytes()
            or not image.getchannel('A').getbbox()
        ):
            raise ValueError(f'Cloud Silk wing frame layout differs at native frame {i}')
        images.append(image)
        previews.append({'index':i,**IO['png_write'](HERE/'frames'/f'{i:02}.png',image,check)})
    items = [{**IO['write'](HERE/Path(path).name,raw,check), 'nativePath':path, 'sourcePacked':False,
              'sourceLoose':True, 'sourceSha256':source['sourceSha256'], 'frames':previews} for path in PATHS]
    return items, images


def review(source, images, check):
    actors = HEAD['load_actors'](source['previewRoleLayers'])
    new_overlap = face_measurements(source['frames'],images,actors)
    for own, original in zip(new_overlap,source['sourceFaceOverlap'],strict=True):
        if (own['actor'],own['index']) != (original['actor'],original['index']) or any(
            own['alpha'][key] > limit for key,limit in original['alpha'].items()
        ):
            raise ValueError(f'Increased face overlap: {own}, original {original}')
    contact = Image.new('RGB',(1320,456),'#253932')
    labels = ImageDraw.Draw(contact)
    for col,(name,layers) in enumerate(actors.items()):
        for row,image in zip(source['frames'],images,strict=True):
            direction,phase = divmod(row['index'],6)
            x,y = col*660 + phase*110, direction*114
            sample = Image.new('RGBA',(100,100),'#405b4d' if col==0 else '#765b3d')
            for part in source['previewLayerOrder'][direction]:
                if part in layers:
                    offset, art = layers[part][row['index']]
                    sample.alpha_composite(art,tuple(offset))
            sample.alpha_composite(image,tuple(row['nativeOffset']))
            contact.paste(sample.crop((0,0,100,87)).convert('RGB'),(x+5,y+11))
            labels.text((x+6,y+100),f'{name} {direction+1}.{phase+1}',fill='#ffe7b8')
    return IO['json_write'](HERE/'render-evidence.json',{
        'schemaVersion':1, 'nativeContact':IO['png_write'](HERE/'native-contact.png',contact,check),
        'authoredFaceOverlap':new_overlap, 'sourceFaceOverlap':source['sourceFaceOverlap'],
        'nativeRuntimeVerified':False, 'userVisualAccepted':False,
    },check)


def fixture(manifest, record, originals, check):
    with TemporaryDirectory(prefix='cloud-silk-wings-') as tmp:
        client = Path(tmp)
        sentinel = b'Fixture marker for the loose resource installer.'
        (client/'Client.exe').write_bytes(sentinel)
        for name,raw in originals.items():
            dest = client/name
            dest.parent.mkdir(parents=True,exist_ok=True)
            dest.write_bytes(raw)

        def install(*flags):
            proc = subprocess.run([sys.executable,'-B','scripts/install-native-ui.py','--client-root',str(client),
                                   '--manifest',str(manifest),*flags],cwd=ROOT,check=True,
                                  encoding='utf-8',capture_output=True)
            return json.loads(proc.stdout.splitlines()[-1])

        dry = install()
        applied = install('--apply')
        actual = {name:IO['digest']((client/name).read_bytes()) for name in originals}
        expected = {row['nativePath']:row['sha256'] for row in IO['read'](manifest)['items']}
        again = install('--apply')
        restored = install('--restore')
        if (dry['patchedLooseResources'] != 2 or dry['patchedPackedResources'] != 0 or not applied['applied']
                or actual != expected or not again.get('alreadyInstalled') or restored['restoredFiles'] != 2
                or (client/'Client.exe').read_bytes() != sentinel
                or any((client/name).read_bytes() != raw for name,raw in originals.items())):
            raise ValueError('Cloud Silk wing loose installation readback or restoration differs')
    IO['json_write'](OVERLAY/'fixture-receipt.json',{
        'schemaVersion':1, 'manifest':record, 'installedSha256ByPath':actual,
        'preflightApplyIdempotencyAndRestorationVerified':True, 'nativeRuntimeVerified':False,
        'userVisualAccepted':False,
    },check)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--capture',action='store_true')
    parser.add_argument('--verify-source',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    parser.add_argument('--verify-client',type=Path)
    args = parser.parse_args()
    originals = None
    if args.capture or args.verify_source or args.fixture:
        data, originals = capture()
        IO['json_write'](SOURCE,data,args.check or not args.capture)
    source = IO['read'](SOURCE)
    items, images = build(source,args.check)
    evidence = review(source,images,args.check)
    contract = IO['json_write'](OVERLAY/'source-contract.json',{
        'schemaVersion':1, 'sourceArchiveSha256':source['sourceArchiveSha256'],
        'items':[{'nativePath':path,'sourcePacked':False,'sourceLoose':True,
                  'sourceSha256':source['sourceSha256'],'metadata':source['metadata']} for path in PATHS],
    },args.check)
    IO['json_write'](HERE/'manifest.json',{
        'schemaVersion':1,'sourceGeometry':IO['record'](SOURCE),'renderEvidence':evidence,'items':items,
    },args.check)
    overlay_manifest = OVERLAY/'manifest.json'
    record = IO['json_write'](overlay_manifest,{
        'schemaVersion':1,'purpose':__doc__,'sourceContract':contract,'items':items,
    },args.check)
    if args.fixture:
        fixture(overlay_manifest,record,originals,args.check)
    if args.verify_client:
        HEAD['verify_client'](args.verify_client,source,items)
    print('Cloud Silk wings verified: 2 native paths, 48 occupied positions.')


if __name__ == '__main__':
    main()
