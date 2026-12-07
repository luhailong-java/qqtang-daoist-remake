"""Fit 24 painted Jade Electric Orb phases into its native stand and walk graphics."""

import argparse
import json
from pathlib import Path
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
HALO = runpy.run_path(str(HERE.parent/'spring-native-clear-sky-halo-v1/prepare.py'))
SHARED, IO, CODEC, READER = (HALO[key] for key in ('SHARED','IO','CODEC','READER'))
PATHS = tuple(f'object/thadorn/thadorn37_{action}.img' for action in ('stand','walk'))
REFERENCES = ('assets/items/head-adornments/icons/192-jade-electric-orb.png',
              'assets/native-client-effects/spring-native-combat-warnings-v1/lightning.png')
OVERLAY = HERE/'loose-overlay'


def capture():
    registry = IO['read'](SHARED['CATALOG'])
    item, = (row for row in registry['items'] if row['item_id'] == 192)
    if item['category'] != 'thadorn' or item['resource_id'] != 37 or not set(PATHS) <= set(item['installed_files']):
        raise ValueError('The source wearable registry changed')
    prefix = SHARED['PREFIX']
    geometry = IO['read'](HALO['SOURCE'])
    with ZipFile(SHARED['ARCHIVE']) as archive:
        if IO['digest'](archive.read(registry['sourceMember'])) != registry['sourceMemberSha256']:
            raise ValueError('Wearable registry bytes differ')
        if IO['digest'](archive.read(prefix+'Client.exe')) != geometry['clientExeSha256']:
            raise ValueError('The source executable differs')
        layer = geometry['layerDepthConfig']
        if IO['digest'](archive.read(prefix+layer['nativePath'])) != layer['sha256']:
            raise ValueError('The wearable draw order differs')
        index = archive.read(prefix+'data/object.idx')
        allocated = archive.getinfo(prefix+'data/object.pkg').file_size
        packed = {row['path'].replace('\\','/').casefold() for row in READER.parse_index(index,allocated)['entries']}
        if packed & set(PATHS):
            raise ValueError('A packed route would shadow the two loose wearable images')
        stand, walk = (archive.read(prefix+path) for path in PATHS)
    info,_ = CODEC['inspect_native'](stand,metadata_only=True)
    if stand != walk or (info['declaredCanvas'],info['directions'],info['frameCount'],info['version']) != ([100,100],4,24,65536):
        raise ValueError('The original two wearable containers differ')
    frames, originals = SHARED['banks'](info,stand)
    return geometry,stand,info,frames,originals


def atlas(check):
    path = HERE/'master.png'
    tool_output = (HERE/'tool-output.txt').read_text(encoding='ascii').strip()
    with Image.open(path) as source:
        if source.mode != 'RGBA' or source.getchannel('A').getextrema() != (0,254):
            raise ValueError('The original 6 × 4 atlas does not have its reviewed transparency')
        proof = IO['json_write'](HERE/'master.png.generation.json',{
            **IO['record'](path),'provider':'built-in image_gen','output':tool_output,
            'transparentBackgroundRequested':True,'reportedModel':None,'reportedQuality':None,
            'size':list(source.size),'prompt':IO['record'](HERE/'prompt.txt'),
            'references':[IO['record'](ROOT/ref) for ref in REFERENCES],
        },check)
        sprites = []
        for row in range(4):
            for col in range(6):
                cell = (col*source.width//6,row*source.height//4,(col+1)*source.width//6,(row+1)*source.height//4)
                tile = source.crop(cell)
                alpha = tile.getchannel('A').point(lambda a:max(0,min(255,round((a-64)*255/185))))
                bounds = alpha.point(lambda a:255 if a>=26 else 0).getbbox()
                if not bounds or min(*bounds[:2],tile.width-bounds[2],tile.height-bounds[3]) < 9:
                    raise ValueError(f'Atlas cel {row}/{col} has no isolated contact area')
                tile.putalpha(alpha)
                sprites.append(tile.crop(bounds))
    return proof,sprites


def build(check):
    source, original, metadata, shapes, originals = capture()
    painting, sprites = atlas(check)
    replacements = {}
    for i,(frame,sprite) in enumerate(zip(shapes,sprites,strict=True)):
        width,height = frame['size']
        h = height-1
        w = min(width,max(1,round(h*sprite.width/sprite.height*1.12)))
        painted = sprite.convert('RGBa').resize((w,h),Image.Resampling.LANCZOS).convert('RGBA')
        tile = Image.new('RGBA',(width,height))
        tile.alpha_composite(painted,((width-w)//2,0))
        replacements[i] = tile
    binary, result, decoded = CODEC['replace_frames'](original,replacements)
    if IO['framing'](original,metadata['frames']) != IO['framing'](binary,result['frames']):
        raise ValueError('A native offset, frame window or non-pixel byte changed')
    if len({frame['encodedPixelSha256'] for frame in result['frames']}) != len(shapes):
        raise ValueError('Reviewed unique phases collapsed after encoding')
    actors = SHARED['load_actors'](source['previewRoleLayers'])
    before = HALO['measure'](shapes,originals,actors)
    after = HALO['measure'](shapes,[image for _,image in decoded],actors)
    for old,new in zip(before,after,strict=True):
        if any(new['alpha'][threshold] > count for threshold,count in old['alpha'].items()):
            raise ValueError(f'New face overlap in frame {new["index"]} on {new["actor"]}')
    proof_frames=[]
    board = Image.new('RGBA',(6*112,4*105),'#29463d')
    labels = ImageDraw.Draw(board)
    for i,((frame,image),old) in enumerate(zip(decoded,shapes,strict=True)):
        x,y = i%6*112,i//6*105
        root_x,root_y = old['nativeOffset']
        board.alpha_composite(image,(x+root_x,y+root_y+17))
        labels.text((x+8,y+78),f'{i:02} · {root_x},{root_y}',fill='#fff2ce')
        proof_frames.append({'index':i,**IO['png_write'](HERE/'frames'/f'{i:02}.png',image,check)})
    preview = IO['png_write'](HERE/'native-contact.png',board,check)
    items = [{**IO['write'](HERE/Path(path).name,binary,check),'nativePath':path,'sourcePacked':False,
              'sourceLoose':True,'sourceSha256':IO['digest'](original),'frames':proof_frames} for path in PATHS]
    contract = IO['json_write'](OVERLAY/'source-contract.json', {'schemaVersion':1,
        'sourceArchiveSha256':source['sourceArchiveSha256'],'items':[{key:item[key] for key in
        ('nativePath','sourcePacked','sourceLoose','sourceSha256')}|{'metadata':metadata} for item in items]},check)
    manifest = OVERLAY/'manifest.json'
    manifest_entry = IO['json_write'](manifest,{'schemaVersion':1,'items':items,'sourceContract':contract,
        'preview':preview,'sourceArt':painting,'sourceFaceOverlap':before,'paintedFaceOverlap':after,
        'nativeRuntimeVerified':False,'userVisualAccepted':False},check)
    return manifest,manifest_entry,original,source,items


def exercise(manifest, manifest_entry, original, items, check):
    with TemporaryDirectory(prefix='linghu-electric-orb-') as tmp:
        client=Path(tmp)
        sentinel=b'Offline artwork fixture sentinel'
        (client/'Client.exe').write_bytes(sentinel)
        for path in PATHS:
            target=client/path
            target.parent.mkdir(parents=True,exist_ok=True)
            target.write_bytes(original)
        command=[sys.executable,'-B','scripts/install-native-ui.py','--client-root',str(client),'--manifest',str(manifest)]
        first=json.loads(subprocess.check_output([*command,'--apply'],cwd=ROOT).splitlines()[-1])
        repeated=json.loads(subprocess.check_output([*command,'--apply'],cwd=ROOT).splitlines()[-1])
        installed={path:IO['digest']((client/path).read_bytes()) for path in PATHS}
        reverted=json.loads(subprocess.check_output([*command,'--restore'],cwd=ROOT).splitlines()[-1])
        if (not first['applied'] or not repeated.get('alreadyInstalled') or reverted['restoredFiles'] != 2
            or installed != {item['nativePath']:item['sha256'] for item in items}
            or any((client/path).read_bytes()!=original for path in PATHS) or (client/'Client.exe').read_bytes()!=sentinel):
            raise ValueError('The isolated install, repeat or restore differs')
    IO['json_write'](OVERLAY/'fixture-receipt.json',{'manifest':manifest_entry,'installed':installed,
        'preflightApplyIdempotencyAndRestorationVerified':True,'nativeRuntimeVerified':False},check)


if __name__ == '__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--check',action='store_true')
    cli.add_argument('--fixture',action='store_true')
    cli.add_argument('--verify-client',type=Path)
    args=cli.parse_args()
    manifest,entry,original,source,items=build(args.check)
    if args.fixture:
        exercise(manifest,entry,original,items,args.check)
    if args.verify_client:
        SHARED['verify_client'](args.verify_client,source,items)
