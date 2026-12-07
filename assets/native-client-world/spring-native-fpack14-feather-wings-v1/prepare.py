"""Build the original golden feather wings in the four native equipment facings."""

import argparse
import configparser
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
PAIR = runpy.run_path(str(HERE.parent/'spring-native-half-heart-mouth-motion-v1/prepare.py'))
M, CODEC, ROOT, READER = (MASK[key] for key in ('M','CODEC','ROOT','READER'))
SHARED = MASK['SHARED']
ARCHIVE = MASK['SOURCE']/'QQTang-Local-v1.3.4.zip'
PREFIX = SHARED['ARCHIVE_PREFIX']
GEOMETRY = HERE/'source-geometry.json'
MANIFEST = HERE/'manifest.json'
FOLDERS = ('object/fpack/fpack14_stand.img','object/fpack/fpack14_walk.img')
TABLES = ('object/itemCFG.py','object/commodityCFG.py')
ORDER = 'object/player/player_z.ini'
INVENTORY = ROOT/'assets/native-client-ui/fpack-extra-v1/manifest.json'
LIFTS = (-.07,.09,-.045,.055,-.085,.12)
LIGHT = (1.0,.96,1.03,.98,1.015,.93)


def need(ok,message):
    if not ok:
        raise ValueError(message)


def registered(raw):
    entry = re.search(rb"(?m)^[ \t]*112[ \t]*:[ \t]*\([ \t]*'fpack'[ \t]*,[ \t]*14[ \t]*,",raw)
    need(entry is not None and re.search(rb'(?m)^version\s*=\s*848\s*$',raw),
         'Native item 112 no longer registers as fpack/14')
    return raw.count(b'\n',0,entry.start())+1


def layer_order(raw):
    ini = configparser.ConfigParser()
    ini.read_string(raw.decode('ascii','replace'))
    names = ('up','down','left','right')
    order = {action:{side:ini.getint(action,f'fpack_z_{side}') for side in names} for action in ('stand','walk')}
    need(all(list(by_facing.values()) == [90,5,95,95] for by_facing in order.values()),
         'The native back equipment layer order changed')
    return order


def capture():
    catalog = M['load'](SHARED['CATALOG'])
    item, = [row for row in catalog['items'] if row['item_id']==112]
    row, = [entry for entry in M['load'](INVENTORY)['items'] if entry['resourceNumber']==14]
    art = row['frames'][0]['derivedFrom']
    need((item['category'],item['resource_id'])==('fpack',14) and set(FOLDERS)<=set(item['installed_files']) and
         art['jobId']=='fpack-01' and art['cellIndex']==0, 'The fixed native catalogue or original art mapping changed')
    with ZipFile(ARCHIVE) as source:
        read = lambda name: source.read(PREFIX+name)
        native_index = PAIR['index_names'](read('data/object.idx'),source.getinfo(PREFIX+'data/object.pkg').file_size)
        need(not set(FOLDERS)&native_index, 'The original back accessory is not exclusively loose')
        original,walk = [read(path) for path in FOLDERS]
        order = read(ORDER)
        definitions = {name:{'sha256':M['hash_bytes'](data),'itemLine':registered(data)}
                       for name in TABLES for data in (read(name),)}
    info,_ = CODEC['inspect_native'](original,metadata_only=True)
    need(walk == original and (info['version'],info['frameCount'],info['directions'],info['declaredCanvas'],
                              info['trailingByteLength']) == (65536,24,4,[100,100],0),
         'Native stand and walk no longer share the expected 24-frame bank')
    pixels,slots = [],[]
    for frame in info['frames']:
        need(frame['pixelMode']==3 and not frame['empty'], 'Expected a drawable RGB565 and alpha frame')
        decoded = CODEC['decode_native_frame'](original,frame)
        pixels.append(decoded)
        slots.append({'index':frame['index'],'size':list(decoded.size),'offset':frame['frameOffset'],
                      'sourceRgbaSha256':M['hash_bytes'](decoded.tobytes()),'alpha':MASK['coverage'](decoded)})
    mirrors = [[i,i+12] for i in range(6)]
    need(len({slot['sourceRgbaSha256'] for slot in slots}) == 24 and all(
        pixels[left].transpose(Image.Transpose.FLIP_LEFT_RIGHT).tobytes()==pixels[right].tobytes()
        for left,right in mirrors), 'Native source lost phase diversity or a side mirror')
    return {'schemaVersion':1,'itemId':112,'resourceId':14,'nativePaths':list(FOLDERS),
            'sourceArchiveSha256':catalog['sourceArchiveSha256'],'sourceSha256':M['hash_bytes'](original),
            'sourceMetadata':info,'headers':PAIR['frame_headers'](original,info['frames']),
            'configurations':definitions,'nativeLayerOrder':layer_order(order),'layerOrderSha256':M['hash_bytes'](order),
            'sourceMirrors':mirrors,'slots':slots,
            'originalArt':{key:art[key] for key in ('file','sha256','provenance','generationRecord')}},original


def flap(picture,phase,profile):
    lift = LIFTS[phase]
    width,height = picture.size
    margin = 20
    padded = Image.new('RGBA',(width,height+margin*2))
    padded.alpha_composite(picture,(0,margin))
    edge = width if profile else width//2
    bottom = padded.height
    gap = lift*edge
    # The inner feather stays at the shoulder while the outer tips flex.
    grids = [((0,0,edge,bottom),(0,gap,0,bottom+gap,edge,bottom,edge,0))]
    if not profile:
        right_gap = lift*(width-edge)
        grids.append(((edge,0,width,bottom),(edge,0,edge,bottom,width,bottom+right_gap,width,right_gap)))
    pose = padded.convert('RGBa').transform(padded.size,Image.Transform.MESH,grids,
                                             Image.Resampling.BICUBIC).convert('RGBA')
    return MASK['trim'](pose)


def build(source,check):
    art = source['originalArt']
    M['checked'](art['provenance'])
    M['checked'](art['generationRecord'])
    with Image.open(M['checked'](art)) as png:
        master = MASK['trim'](png.convert('RGBA'))
    profile = MASK['trim'](master.crop((0,0,round(master.width*.62),master.height)))
    framed = bytearray(source['sourceMetadata']['byteLength'])
    for section in source['headers']:
        payload = bytes.fromhex(section['hex'])
        start = section['offset']
        framed[start:start+len(payload)] = payload

    pictures, treatments = {},{}
    mirrors = {right:left for left,right in source['sourceMirrors']}
    for slot in source['slots']:
        index = slot['index']
        if index in mirrors:
            original = mirrors[index]
            pictures[index] = pictures[original].transpose(Image.Transpose.FLIP_LEFT_RIGHT)
            treatments[index] = {**treatments[original],'mirroredFrom':original}
            continue
        direction,phase = divmod(index,6)
        tile = flap(profile if direction == 0 else master,phase,direction == 0)
        shade = LIGHT[phase]*(.9 if direction == 3 else 1)
        pictures[index], treatment = SHARED['fit'](tile,slot,shade)
        treatments[index] = {'wingLift':LIFTS[phase],'lighting':shade,**treatment}
    binary,_,decoded = CODEC['replace_frames'](bytes(framed),pictures)
    need(PAIR['frame_headers'](binary,source['sourceMetadata']['frames']) == source['headers'],
         'Native back wing framing changed')
    seen,proof,pictures = set(),[],{}
    for (frame,image),slot in zip(decoded,source['slots'],strict=True):
        index = frame['index']
        digest = M['hash_bytes'](image.tobytes())
        alpha = MASK['coverage'](image)
        error,area = MASK['alpha_difference'](slot['alpha'],alpha)
        need(frame['frameOffset']==slot['offset'] and digest not in seen and digest != slot['sourceRgbaSha256'] and
             error<=1 and area<=.12, f'Native wing phase or visible area changed at {index}: {error}px {area:.2%}')
        seen.add(digest)
        pictures[index]=image
        png = M['persist_png'](HERE/'frames'/f'{index:02d}.png',image,check)
        proof.append({'index':index,**png,'offset':frame['frameOffset'],'rgbaSha256':digest,'alpha':alpha,
                      'maxAlphaBoundError':error,'maxAlphaAreaDifference':area,**treatments[index]})
    for left,right in source['sourceMirrors']:
        need(pictures[left].transpose(Image.Transpose.FLIP_LEFT_RIGHT).tobytes()==pictures[right].tobytes(),
             f'Native decoded side mirrors differ at {left}/{right}')
    record = M['persist'](HERE/'fpack14.img',binary,check)
    return record,proof,pictures


def preview(source,pictures,check):
    board = Image.new('RGBA',(720,480),'#213d36')
    pen = ImageDraw.Draw(board)
    phase_boards = [Image.new('RGBA',(400,100),'#213d36') for _ in range(6)]
    for slot in source['slots']:
        index = slot['index']
        facing,phase = divmod(index,6)
        actor = Image.new('RGBA',(100,100))
        actor.alpha_composite(pictures[index],tuple(slot['offset']))
        x,y = phase*120+10,facing*120+6
        board.alpha_composite(actor,(x,y))
        pen.text((x+2,y+2),f'{facing+1}.{phase+1}',fill='#f5e5b8')
        phase_boards[phase].alpha_composite(actor,(facing*100,0))
    frames = BytesIO()
    phase_boards[0].save(frames,format='PNG',save_all=True,append_images=phase_boards[1:],duration=110,
                         loop=0,disposal=0,blend=0)
    return {'frameSheet':M['persist_png'](HERE/'native-contact.png',board,check),
            'motionPreview':M['persist'](HERE/'native-motion.png',frames.getvalue(),check),
            'previewFrameDelayMs':110,'nativeFrameDurationVerified':False}


def fixture(original,manifest,check):
    def command(root,*flags):
        result = subprocess.run([sys.executable,'-B','scripts/install-native-ui.py','--client-root',str(root),
                                 '--manifest',str(MANIFEST),*flags],cwd=ROOT,capture_output=True,encoding='utf-8')
        need(result.returncode==0,result.stderr)
        return json.loads(result.stdout.splitlines()[-1])
    with TemporaryDirectory(prefix='linghu-fpack14-') as scratch:
        root = Path(scratch)
        marker = b'fixed back equipment fixture marker'
        (root/'Client.exe').write_bytes(marker)
        for name in FOLDERS:
            native = root/name
            native.parent.mkdir(parents=True,exist_ok=True)
            native.write_bytes(original)
        need(command(root)['patchedLooseResources']==2 and command(root,'--apply')['applied'],
             'Native wing fixture did not install two loose paths')
        result = {path:M['hash_bytes']((root/path).read_bytes()) for path in FOLDERS}
        need(result=={item['nativePath']:item['sha256'] for item in manifest['items']} and
             command(root,'--apply')['alreadyInstalled'] and command(root,'--restore')['restoredFiles']==2 and
             all((root/path).read_bytes()==original for path in FOLDERS) and (root/'Client.exe').read_bytes()==marker,
             'Native wing loose reinstall or rollback failed')
    M['persist_json'](HERE/'fixture-receipt.json',{'schemaVersion':1,'installedSha256ByPath':result,
                    'preflightApplyIdempotencyAndRestorationVerified':True,'nativeRuntimeVerified':False},check)


def verify_client(root,source,manifest):
    active = (root/ORDER).read_bytes()
    need(M['hash_bytes'](active)==source['layerOrderSha256'] and layer_order(active)==source['nativeLayerOrder'],
         'The designated back equipment draw order changed')
    for path in TABLES:
        registered((root/path).read_bytes())
    packed = PAIR['index_names']((root/'data/object.idx').read_bytes(),(root/'data/object.pkg').stat().st_size)
    for item in manifest['items']:
        name = item['nativePath']
        digest = M['hash_bytes']((root/name).read_bytes())
        need(name not in packed and digest in (item['sourceSha256'],item['sha256']),f'Unexpected native art at {name}')
        print(name,'authored' if digest==item['sha256'] else 'fixed original',digest)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--capture',action='store_true')
    cli.add_argument('--check',action='store_true')
    cli.add_argument('--verify-source',action='store_true')
    cli.add_argument('--fixture',action='store_true')
    cli.add_argument('--verify-client',type=Path)
    args = cli.parse_args()
    if args.capture or args.verify_source or args.fixture:
        geometry, original = capture()
        M['persist_json'](GEOMETRY,geometry,args.check or not args.capture)
    geometry = M['load'](GEOMETRY)
    record,proof,pictures = build(geometry,args.check)
    samples = preview(geometry,pictures,args.check)
    paths = [{'nativePath':path,'sourcePacked':False,'sourceLoose':True,'sourceSha256':geometry['sourceSha256']}
             for path in FOLDERS]
    contract = M['persist_json'](HERE/'source-contract.json',{'schemaVersion':1,
               'sourceArchiveSha256':geometry['sourceArchiveSha256'],
               'items':[{**item,'metadata':geometry['sourceMetadata']} for item in paths]},args.check)
    M['persist_json'](HERE/'render-evidence.json',{'schemaVersion':1,'review':samples,'frames':proof},args.check)
    manifest = {'schemaVersion':1,'sourceContract':contract,'items':[{**item,**record,'frames':proof} for item in paths],
                'nativeRuntimeVerified':False,'userVisualAccepted':False}
    M['persist_json'](MANIFEST,manifest,args.check)
    if args.fixture:
        fixture(original,manifest,args.check)
    if args.verify_client:
        verify_client(args.verify_client,geometry,manifest)
    print('Two native golden feather wing paths and 48 occupied positions verified.')


if __name__ == '__main__':
    main()
