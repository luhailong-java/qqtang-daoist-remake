"""Register the original Item92 festival gift bundle in its native wearable stand and walk banks."""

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
TRAVEL = runpy.run_path(str(HERE.parent / 'spring-native-travel-backpack-motion-v1/prepare.py'))
ROOT = TRAVEL['ROOT']
IO = runpy.run_path(str(ROOT / 'assets/maps/spring-native-tutorial-bun-completion-v1/standing/native_frame_codec.py'))
CODEC, READER, PREFIX, ARCHIVE = (TRAVEL[key] for key in ('CODEC','READER','PREFIX','ARCHIVE'))
SOURCE = ARCHIVE.parent
NATIVE_PATHS = tuple(f'object/npack/npack9_{action}.img' for action in ('stand','walk'))
ICON_PATH = 'res/uiRes/icon/npack/npack9.img'
ICON_BATCH = ROOT / 'assets/native-client-ui/npack-extra-v1/manifest.json'
ICON = ROOT / 'assets/native-client-ui/npack-extra-v1/decoded/res/uiRes/icon/npack/npack9/000.png'
HIGH_RES_ICON = ROOT / 'assets/native-client-ui/npack-extra-v1/painted-cells/class-003.png'
STYLE = HERE.parent / 'spring-native-travel-backpack-motion-v1/1553/native-contact.png'
AWARD = 'QQTang-Local/configs/adventure-rules.json'
HASH = '52728b6a33a0578f0194c821d26d2a4f750aecb76302a9a83f19a23a26d77985'
ART_SLOTS = (0,1,2,6,7,8,18,19,20,11)
SOURCE_ALIASES = (0,1,2,0,1,2,6,7,8,6,7,11,12,13,14,12,13,14,18,19,20,18,19,20)
FACINGS = ('east', 'north', 'west', 'south')


def sources():
    package, index = ((SOURCE / f'object.{ext}').read_bytes() for ext in ('pkg','idx'))
    indexed = {row['path'].replace(chr(92),'/').casefold()
               for row in READER.parse_index(index,len(package))['entries']}
    catalog = IO['read'](TRAVEL['SHARED']['CATALOG'])
    item, = [row for row in catalog['items'] if row['item_id']==92]
    icon, = [entry for entry in IO['read'](ICON_BATCH)['items'] if entry['nativePath']==ICON_PATH]
    if (item['category'], item['resource_id'], set(item['installed_files'])) != ('npack',9,{ICON_PATH,*NATIVE_PATHS}):
        raise ValueError('The known Item92 catalog route changed')
    if icon['itemId'] != 92 or icon['frames'][0]['sha256'] != IO['record'](ICON)['sha256']:
        raise ValueError('The project inventory identity no longer matches the registered icon')
    with ZipFile(ARCHIVE) as archive:
        catalog_sha = IO['digest'](archive.read(catalog['sourceMember']))
        if catalog_sha != catalog['sourceMemberSha256']:
            raise ValueError('The fixed equipment catalog changed')
        if (package,index) != tuple(archive.read(PREFIX+f'data/object.{ext}') for ext in ('pkg','idx')):
            raise ValueError('Extracted package or index differs from the fixed archive')
        rules = archive.read(AWARD)
        award = json.loads(rules)['npc_drop_pools'][11]['normal_items'][7]
        if award['item_id'] != 92 or award['kind'] != 'avatar-cosmetic':
            raise ValueError('The confirmed adventure award route changed')
        draw_order = TRAVEL['draw_order'](archive.read(PREFIX+TRAVEL['LAYER_PATH']))
        stand, walk = (archive.read(PREFIX+path) for path in NATIVE_PATHS)
    if stand != walk or IO['digest'](stand)!=HASH or any(path in indexed for path in NATIVE_PATHS):
        raise ValueError('Stand/walk bytes changed or a packed bank shadows the original loose files')
    geometry = TRAVEL['source_contract'](stand,92)
    if tuple(row['canonical'] for row in geometry['frames']) != SOURCE_ALIASES:
        raise ValueError('The exact native slot reuse changed')
    route = {'itemId':92,'resourceId':9,'fixedArchiveCatalog':{'member':catalog['sourceMember'],'sha256':catalog_sha},
             'adventureAward':{'member':AWARD,'sha256':IO['digest'](rules),'poolIndex':11,'itemIndex':7,'record':award},
             'inventoryArtwork':IO['record'](ICON),'inventoryPath':ICON_PATH,'nativeLoosePaths':list(NATIVE_PATHS),
             'sourceDrawOrder':draw_order, 'geometry':geometry}
    return package,index,stand,route


def cels():
    master = HERE/'master.png'
    receipt_path = master.with_suffix('.png.generation.json')
    receipt = IO['read'](receipt_path)
    if [ROOT/item['file'] for item in receipt['references']] != [ICON,HIGH_RES_ICON,STYLE]:
        raise ValueError('The actual inventory and world references changed')
    for item in [receipt,receipt['prompt'],*receipt['references']]:
        if IO['record'](ROOT/item['file'])['sha256'] != item['sha256']:
            raise ValueError(f'Original image source differs: {item["file"]}')
    figures = {}
    with Image.open(master) as sheet:
        if (sheet.mode != 'RGBA' or sheet.size != (receipt['width'],receipt['height'])
                or sheet.getchannel('A').getextrema()[0] != 0):
            raise ValueError('A transparent original atlas with recorded dimensions is required')
        for i, slot in enumerate(ART_SLOTS):
            row,col = divmod(i,3)
            x,y = col*sheet.width//3,row*sheet.height//4
            tile = sheet.crop((x,y,(col+1)*sheet.width//3,(row+1)*sheet.height//4))
            clean = TRAVEL['trim'](tile)
            alpha = tile.getchannel('A').point(lambda a:255 if a>=24 else 0)
            left,top,right,bottom = alpha.getbbox()
            if min(left,top,tile.width-right,tile.height-bottom) < 12:
                raise ValueError(f'Atlas figure crosses cell {i}')
            figures[slot] = (clean,i,[x+left,y+top,x+right,y+bottom])
    return figures,IO['record'](receipt_path)


def draw(original, route, check):
    geometry = route['geometry']
    meta,_ = CODEC['inspect_native'](original,metadata_only=True)
    figures, proof = cels()
    canonical, provenance = {}, {}
    for index,(art,cell,crop) in figures.items():
        canonical[index], fit = TRAVEL['SHARED']['fit'](art,geometry['frames'][index],1)
        provenance[index] = {'sourceCel':cell,'sourceCropLTRB':crop,**fit}
    for east, west in geometry['sourceMirroredPairs']:
        canonical[west] = canonical[east].transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        provenance[west] = {'mirroredFrom': east, **provenance[east]}
    painted = {index:canonical[pose] for index,pose in enumerate(SOURCE_ALIASES)}
    packed, after, decoded = CODEC['replace_frames'](original,painted)
    if IO['framing'](original,meta['frames']) != IO['framing'](packed,after['frames']):
        raise ValueError('The authored bag moved frame metadata or native padding')
    positions, aliases, readback = [], {}, {}
    board = Image.new('RGBA',(648,432),'#283936')
    labels = ImageDraw.Draw(board)
    for slot, image in decoded:
        index = slot['index']
        key = aliases.setdefault(image.tobytes(), index)
        alpha = TRAVEL['coverage'](image)
        edges, area = TRAVEL['alpha_difference'](geometry['frames'][index]['alpha'],alpha)
        if key != SOURCE_ALIASES[index] or edges > 1 or area > .12:
            raise ValueError(f'Original pose reuse or native coverage differs for Item92/{index}')
        direction = FACINGS[index//6]
        x,y = index%6*108,index//6*108
        ox,oy = slot['frameOffset']
        board.alpha_composite(image,(x+4+ox,y+4+oy))
        labels.text((x+5,y+3),f'{direction} {index:02}',fill='#f0dcb7')
        readback[index] = image
        positions.append({'index':index,**IO['png_write'](HERE/'frames'/f'{index:02}.png',image,check),
                          'canonical':key,'nativeOffset':slot['frameOffset'],'coverage':alpha,
                          'nearestEdgeDifference':edges,'coverageDifferenceRatio':area,**provenance[key]})
    for east, west in geometry['sourceMirroredPairs']:
        if readback[east].transpose(Image.Transpose.FLIP_LEFT_RIGHT).tobytes() != readback[west].tobytes():
            raise ValueError('Side mirror relationship changed after DIMG encoding')
    return (IO['write'](HERE/'npack9.img',packed,check),positions,meta,proof,
            IO['png_write'](HERE/'native-contact.png',board,check))


def build(check):
    package,index,original,route = sources()
    asset, positions, metadata, generation, preview = draw(original,route,check)
    output = HERE/'stock-overlay'
    items, witnesses = [], []
    for path in NATIVE_PATHS:
        common = {'nativePath':path,'sourceLoose':True,'sourcePacked':False,'sourceSha256':HASH}
        items.append({**common,**asset,'frames':positions})
        witnesses.append({**common,'sourceArchiveMember':PREFIX+path,'metadata':metadata})
    contract = {'schemaVersion':1,'sourceArchiveSha256':READER.ARCHIVE_SHA256,'sourcePackage':{'sha256':IO['digest'](package)},
                'sourceIndex':{'sha256':IO['digest'](index)},'items':witnesses}
    manifest = output/'manifest.json'
    IO['json_write'](manifest,{'schemaVersion':1,'purpose':__doc__,'items':items,'itemId':92,'resourceId':9,
                              'sourceContract':IO['json_write'](output/'source-contract.json',contract,check),
                              'routingEvidence':IO['json_write'](HERE/'routing-evidence.json',route,check),
                              'generation':generation,'preview':preview,'nativeRuntimeVerified':False,
                              'userVisualAccepted':False},check)
    return manifest


def fixture(manifest, check):
    install = ROOT/'scripts/install-native-ui.py'
    verifier = runpy.run_path(str(ROOT/'scripts/verify-native-client-art.py'))['verify']
    items = IO['read'](manifest)['items']
    protected = ('Client.exe','data/object.pkg','data/object.idx',TRAVEL['LAYER_PATH'],ICON_PATH)
    with TemporaryDirectory(prefix='item92-loose-proof-',dir=ROOT/'.artifacts') as folder:
        client = Path(folder)
        with ZipFile(ARCHIVE) as archive:
            for path in (*protected,*NATIVE_PATHS):
                target = client/path
                target.parent.mkdir(parents=True,exist_ok=True)
                target.write_bytes(archive.read(PREFIX+path))

        def snapshot():
            return {path:IO['digest']((client/path).read_bytes()) for path in (*protected,*NATIVE_PATHS)}

        def invoke(*flags):
            result = subprocess.run([sys.executable,'-B',str(install),'--client-root',str(client),
                                     '--manifest',str(manifest),*flags],cwd=ROOT,capture_output=True,
                                    check=True,encoding='utf8')
            return json.loads(result.stdout)

        before = snapshot()
        plan = invoke()
        if (plan['patchedPackedResources'],plan['patchedLooseResources'],snapshot()) != (0,2,before):
            raise ValueError('The isolated preflight targets anything beyond the two loose world files')
        applied = invoke('--apply')
        staged = snapshot()
        wanted = before | {row['nativePath']:row['sha256'] for row in items}
        if not applied['applied'] or staged != wanted:
            raise ValueError('Only the two original loose world files should receive new pixels')
        repeated = invoke('--apply')
        read = verifier(client,[manifest])
        if not repeated['alreadyInstalled'] or snapshot() != staged or (read['nativeResources'],read['nonemptyPositions']) != (2,48):
            raise ValueError('The isolated repeated install or decoded readback differs')
        restored = invoke('--restore')
        if snapshot() != before:
            raise ValueError('The isolated original package, loose files or client sentinel did not restore exactly')
    IO['json_write'](manifest.parent/'fixture-receipt.json',{
        'schemaVersion':1,'manifest':IO['record'](manifest),'installer':IO['record'](install),
        'nativeResources':2,'nonemptyPositions':48,'standAndWalkShareBytes':True,
        'repeatIsIdempotent':True,'clientPackageIndexIconAndZOrderUnchanged':True,'restoredExact':True,
        'restoredFiles':restored['restoredFiles'],'nativeRuntimeVerified':False,'userVisualAccepted':False},check)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    args = parser.parse_args()
    manifest = build(args.check)
    if args.fixture:
        fixture(manifest,args.check)
    print('Item92: 2 native loose resources, 13 unique images and 48 nonempty positions.')
