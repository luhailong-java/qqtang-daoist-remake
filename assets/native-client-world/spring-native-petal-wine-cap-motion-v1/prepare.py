"""Build both original silk bonnets in their registered native cap assets."""

import argparse
import json
from pathlib import Path
import re
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageEnhance, ImageOps


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PREVIOUS = HERE.parent/'spring-native-sun-dawn-cap-motion-v1'
CAP = runpy.run_path(str(PREVIOUS/'prepare.py'))
HEAD, IO, CODEC, READER, WARDROBE = (CAP[k] for k in ('HEAD','IO','CODEC','READER','WARDROBE'))
SOURCE = HERE/'source-geometry.json'
OVERLAY = HERE/'petal-wine-cap-loose-overlay-v1'
REGISTRATION = PREVIOUS/'source-geometry.json'
SETS = {37:(9,[50,37],'37-pink-silk-petal-bonnet.png'),43:(15,[81,62],'43-wine-silk-cloud-bonnet.png')}
STYLE = ROOT/'assets/items/hats/morning-courtesy-b'


def capture():
    stock = IO['read'](REGISTRATION)
    catalog = IO['read'](HEAD['CATALOG'])
    roles = WARDROBE['load_actors'](stock['actorLayers'])
    items, originals = [], {}
    with ZipFile(HEAD['ARCHIVE']) as archive:
        prefix = HEAD['PREFIX']
        checks = {catalog['sourceMember']:stock['catalogMemberSha256'],
                  prefix+'Client.exe':stock['clientExeSha256'],
                  prefix+CAP['Z_INI']:stock['layerDepthConfig']['sha256'],
                  prefix+CAP['Z_CFG']:stock['compiledLayerSha256']}
        if any(IO['digest'](archive.read(name))!=sha for name,sha in checks.items()):
            raise ValueError('Fixed cap and hair registration differs')
        packed_idx = archive.read(prefix+'data/object.idx')
        pkg_size = archive.getinfo(prefix+'data/object.pkg').file_size
        packed = {i['path'].replace('\\','/').lower() for i in READER.parse_index(packed_idx,pkg_size)['entries']}
        loose = {name.removeprefix(prefix).lower() for name in archive.namelist() if name.startswith(prefix)}
        for item,(resource,canvas,icon) in SETS.items():
            row, = (row for row in catalog['items'] if row['item_id']==item)
            stem = f'object/cap/cap{resource}_'
            paths = [f'{stem}{action}.img' for action in ('stand','walk')]
            scoped = sorted(path for path in packed|loose if path.startswith(stem))
            if ((row['category'],row['resource_id'])!=('cap',resource) or not set(paths)<=set(row['installed_files'])
                    or set(paths)&packed or scoped!=sorted(paths)):
                raise ValueError(f'The two loose bonnet paths are not registered as expected for item {item}')
            still, moving = (archive.read(prefix+name) for name in paths)
            raw,_ = CODEC['inspect_native'](still,metadata_only=True)
            if still!=moving or (raw['version'],raw['declaredCanvas'],raw['directions'],raw['frameCount'],
                                 raw['trailingByteLength'])!=(65536,canvas,4,24,0):
                raise ValueError(f'Native bonnet header or action twins changed for item {item}')
            frames, images = HEAD['banks'](raw,still)
            seed = STYLE/icon
            trace = STYLE/(icon+'.provenance.json')
            if IO['read'](trace)['sha256']!=IO['digest'](seed.read_bytes()):
                raise ValueError('Original bonnet reference and provenance differ')
            items.append({'itemId':item,'resourceId':resource,'nativePaths':paths,'confirmedCapFiles':scoped,
                'sourceSha256':IO['digest'](still),'metadata':raw,'frames':frames,'nonPixelChunks':IO['framing'](still,raw['frames']),
                'projectIcon':IO['record'](seed),'iconProvenance':IO['record'](trace),
                'stockVisibility':CAP['measurements'](roles,stock['registration']['layerOrders'],frames,images)})
            originals.update(dict.fromkeys(paths,still))
    return {**{key:stock[key] for key in ('sourceArchiveSha256','catalogMemberSha256','clientExeSha256','layerDepthConfig',
                                         'compiledLayerSha256','registration','actorLayers')},
            'schemaVersion':1,'confirmedCapRegistration':IO['record'](REGISTRATION),'items':items},originals


def atlas(entry,check):
    directory = HERE/str(entry['itemId'])
    master = directory/'master.png'
    tool_result = (directory/'tool-output.txt').read_text(encoding='ascii').strip()
    timestamp = re.search(rb'c2pa\.created[^\d]{1,16}(20[\d:T.Z-]+Z)',master.read_bytes())
    if not timestamp or not re.fullmatch(r'exec-[a-f0-9-]{36}\.png',tool_result):
        raise ValueError('Bonnet original generation evidence is incomplete')
    with Image.open(master) as im:
        if im.mode!='RGBA' or im.getchannel('A').getextrema()[0]!=0:
            raise ValueError('Bonnet sprites must have a transparent matte')
        image = im.copy()
    strong = image.getchannel('A').point(lambda v:255 if v>=120 else 0)
    occupied_y = strong.getprojection()[1]
    ideals = [image.height//3,2*image.height//3]
    used = [min(range(y-74,y+43),key=lambda candidate:(occupied_y[candidate],abs(candidate-y))) for y in ideals]
    rows = [0,*used,image.height]
    cells = []
    for t,b in zip(rows,rows[1:]):
        projection = strong.crop((0,t,image.width,b)).getprojection()[0]
        xs = [image.width//3,2*image.width//3]
        cuts = [0,*[min(range(x-25,x+26),key=lambda q:(projection[q],abs(q-x))) for x in xs],image.width]
        for l,r in zip(cuts,cuts[1:]):
            v = strong.crop((l,t,r,b)).getbbox()
            if not v or min(v[0],v[1],r-l-v[2],b-t-v[3])<1:
                raise ValueError(f'Bonnet master has a clipped authored cell {entry["itemId"]}/{len(cells)}')
            cells.append([l+v[0],t+v[1],l+v[2],t+v[3]])
    generation = IO['json_write'](directory/'master.png.generation.json',{
        **IO['record'](master),'width':image.width,'height':image.height,'actualSourceFile':tool_result,
        'tool':'image_gen','route':'builtin','generatedAt':timestamp[1].decode('ascii'),
        'actualModel':None,'actualQuality':None,'alphaRequested':True,'reviewedCellRects':cells,
        'prompt':IO['record'](directory/'prompt.txt'),'actualReference':entry['projectIcon'],
        'referenceProvenance':entry['iconProvenance'],
    },check)
    return image,cells,generation


def authored(entry,image,cells,slot):
    width,height = slot['size']
    direction,phase = divmod(slot['index'],6)
    cell = (0,1,0,2)[direction]*3 + phase%3
    art = image.crop(cells[cell])
    art.putalpha(art.getchannel('A').point(lambda a:0 if a<26 else a))
    headroom = {(37,0):10,(37,1):6,(37,3):7,(43,0):9,(43,1):8,(43,3):7}
    fit = (width-(0 if entry['itemId']==37 else 4),height-headroom[entry['itemId'],direction])
    cape = art.convert('RGBa').resize(fit,Image.Resampling.LANCZOS).convert('RGBA')
    if phase>=3:
        cape = ImageEnhance.Brightness(cape).enhance(0.974)
    output = Image.new('RGBA',(width,height))
    output.alpha_composite(cape,((width-fit[0])//2,0))
    return output


def build(entry,check):
    path = HERE/str(entry['itemId'])
    image,cells,generation = atlas(entry,check)
    blank = bytearray(entry['metadata']['byteLength'])
    for chunk in entry['nonPixelChunks']:
        raw,offset = bytes.fromhex(chunk['hex']),chunk['offset']
        blank[offset:offset+len(raw)] = raw
    art = {}
    for slot in entry['frames']:
        i,repeat,mirror = (slot[k] for k in ('index','repeatOf','mirrorOf'))
        if i!=repeat:
            art[i] = art[repeat]
        elif mirror is not None:
            art[i] = ImageOps.mirror(art[mirror])
        else:
            art[i] = authored(entry,image,cells,slot)
    compiled,_,decoded = CODEC['replace_frames'](bytes(blank),art)
    actual,_ = CODEC['inspect_native'](compiled,metadata_only=True)
    if IO['framing'](compiled,actual['frames'])!=entry['nonPixelChunks']:
        raise ValueError('Native bonnet frame headers differ')
    saved,images,seen = [],[],{}
    for ref,row,(_,sprite) in zip(entry['frames'],actual['frames'],decoded,strict=True):
        i,mirror = row['index'],ref['mirrorOf']
        if (seen.setdefault(row['encodedPixelSha256'],i)!=ref['repeatOf'] or list(sprite.size)!=ref['size']
                or row['frameOffset']!=ref['nativeOffset'] or not sprite.getchannel('A').getbbox()
                or mirror is not None and sprite.tobytes()!=ImageOps.mirror(images[mirror]).tobytes()):
            raise ValueError(f'Native bonnet geometry, alias or mirror changed at {entry["itemId"]}/{i}')
        saved.append({'index':i,**IO['png_write'](path/'frames'/f'{i:02}.png',sprite,check),
                      'offset':row['frameOffset'],'visibleAlpha':IO['measure'](sprite)})
        images.append(sprite)
    return [{**IO['write'](path/Path(name).name,compiled,check),'sourceSha256':entry['sourceSha256'],
             'nativePath':name,'sourcePacked':False,'sourceLoose':True,'frames':saved}
            for name in entry['nativePaths']],images,generation


def preview(source,rebuilt,check):
    actors = WARDROBE['load_actors'](source['actorLayers'])
    order = source['registration']['layerOrders']
    board = Image.new('RGB',(1488,260),'#273d35')
    label = ImageDraw.Draw(board)
    annotated = []
    for item,(entry,(_,images,generation)) in enumerate(zip(source['items'],rebuilt,strict=True)):
        rows = CAP['measurements'](actors,order,entry['frames'],images)
        for row,original in zip(rows,entry['stockVisibility'],strict=True):
            if any(row[str(a)]['faceOverlap']>original[str(a)]['faceOverlap'] for a in (32,128)):
                raise ValueError(f'Bonnet covers new face pixels for {entry["itemId"]}: {row} versus {original}')
            if not row['128']['withinOnePixelOfHair']:
                raise ValueError(f'Bonnet no longer meets its hair mount: {entry["itemId"]}/{row}')
        annotated.append({'itemId':entry['itemId'],'sourceAtlas':generation,'original':entry['stockVisibility'],'authored':rows})
        for actor,(name,actions) in enumerate(actors.items()):
            for a,(action,parts) in enumerate(actions.items()):
                phase = 0 if action=='stand' else 2
                for direction in range(4):
                    i = 6*direction+phase
                    stack = WARDROBE['at_camera'](parts,direction,phase,action)
                    stack['cap'] = images[i],entry['frames'][i]['nativeOffset']
                    tile = Image.new('RGBA',(100,100),'#446050' if a==0 else '#735843')
                    for layer in order[action][direction]:
                        if layer in stack:
                            part,xy = stack[layer]
                            tile.alpha_composite(part,tuple(xy))
                    x,y = actor*496+a*248+direction*62,item*130+15
                    board.paste(tile.crop((19,0,81,100)).convert('RGB'),(x,y))
                    label.text((x+2,y+102),f'{a+1}.{direction+1}',fill='#f5e0bc')
                    if direction==0:
                        label.text((x+2,y-13),f'{entry["itemId"]} {name} / {action}',fill='#f5e0bc')
    return IO['json_write'](HERE/'render-evidence.json',{'schemaVersion':1,
        'nativeContact':IO['png_write'](HERE/'native-contact.png',board,check),'items':annotated,
        'nativeRuntimeVerified':False,'userVisualAccepted':False},check)


def fixture(manifest,record,originals,check):
    with TemporaryDirectory(prefix='silk-bonnet-fixture-') as tmp:
        client = Path(tmp)
        marker = b'Isolated installer fixture.'
        (client/'Client.exe').write_bytes(marker)
        for name,raw in originals.items():
            destination = client/name
            destination.parent.mkdir(parents=True,exist_ok=True)
            destination.write_bytes(raw)

        def run(*flags):
            result = subprocess.run([sys.executable,'-B','scripts/install-native-ui.py','--client-root',
                                     str(client),'--manifest',str(manifest),*flags],cwd=ROOT,check=True,
                                    capture_output=True,encoding='utf-8')
            return json.loads(result.stdout.splitlines()[-1])

        before,applied = run(),run('--apply')
        digests = {p:IO['digest']((client/p).read_bytes()) for p in originals}
        wanted = {row['nativePath']:row['sha256'] for row in IO['read'](manifest)['items']}
        repeated,restored = run('--apply'),run('--restore')
        if (before['patchedLooseResources']!=4 or before['patchedPackedResources']!=0 or not applied['applied']
                or not repeated.get('alreadyInstalled') or restored['restoredFiles']!=4 or digests!=wanted
                or (client/'Client.exe').read_bytes()!=marker
                or any((client/path).read_bytes()!=raw for path,raw in originals.items())):
            raise ValueError('Bonnet isolated install/restore did not complete exactly')
    IO['json_write'](OVERLAY/'fixture-receipt.json',{'schemaVersion':1,'manifest':record,
        'installedSha256ByPath':digests,'preflightApplyIdempotencyAndRestorationVerified':True,
        'nativeRuntimeVerified':False,'userVisualAccepted':False},check)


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
        source,originals = capture()
        IO['json_write'](SOURCE,source,args.check or not args.capture)
    source = IO['read'](SOURCE)
    produced = [build(entry,args.check) for entry in source['items']]
    entries = [row for bank,_,_ in produced for row in bank]
    review = preview(source,produced,args.check)
    contract = IO['json_write'](OVERLAY/'source-contract.json',{'schemaVersion':1,'sourceArchiveSha256':source['sourceArchiveSha256'],
        'items':[{'nativePath':path,'sourcePacked':False,'sourceLoose':True,
                  'sourceSha256':entry['sourceSha256'],'metadata':entry['metadata']} for entry in source['items'] for path in entry['nativePaths']]},args.check)
    IO['json_write'](HERE/'manifest.json',{'schemaVersion':1,'sourceGeometry':IO['record'](SOURCE),
        'renderEvidence':review,'items':entries},args.check)
    manifest = OVERLAY/'manifest.json'
    receipt = IO['json_write'](manifest,{'schemaVersion':1,'purpose':__doc__,'sourceContract':contract,'items':entries},args.check)
    if args.fixture:
        fixture(manifest,receipt,originals,args.check)
    if args.verify_client:
        HEAD['verify_client'](args.verify_client,source,entries)
        if IO['digest']((args.verify_client/CAP['Z_CFG']).read_bytes())!=source['compiledLayerSha256']:
            raise ValueError('Actual compiled cap and hair ordering differs')
    print('Two silk bonnets verified: 4 native paths, 96 occupied slots.')


if __name__=='__main__':
    main()
