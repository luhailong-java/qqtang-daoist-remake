"""Build the fixed four-way walking bank of the jade axe child transformation."""

import argparse
from pathlib import Path
import runpy

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
STANDING = runpy.run_path(str(HERE.parent/'native-transformation-standing-v1/prepare.py'))
FIT,PROP,MAP,UTIL,CODEC,READER,STOCK = (STANDING[k] for k in
    ('FIT','PROP','MAP','UTIL','CODEC','READER','STOCK'))
package,digest,key,record,read,write,write_png,write_json = (STANDING[k] for k in
    ('package','digest','key','record','read','write','write_png','write_json'))
PATH = 'object/body/body15501_walk.img'
ACTIVE_STAND = 'object/body/body15501_stand.img'
STANDING_MANIFEST = HERE.parent/'native-transformation-standing-v1/manifest.json'
ORDER = ('right','back','left','front')
ATLAS = {'jade-walk-right':(3,2),'jade-walk-up':(3,2),'jade-walk-left':(3,2),'jade-walk-down':(3,2),
         'jade-left-reverse':(1,1),'jade-left-weight':(1,1),'jade-right-axes':(2,1)}
CELS = {
    'right': (('jade-walk-right',0),('jade-walk-right',1),None,
              ('jade-right-axes',0),('jade-right-axes',1),None),
    'back': (('jade-walk-up',0),('jade-walk-up',1),None,('jade-walk-up',3),('jade-walk-up',4),None),
    'left': (('jade-walk-left',0),('jade-walk-left',1),None,('jade-left-reverse',0),('jade-left-weight',0),None),
    'front': (('jade-walk-down',0),('jade-walk-down',1),None,('jade-walk-down',3),('jade-walk-down',4),None),
}
def at_base(base):
    pkg,_,rows = package(base)
    return pkg,{key(row['path']):row for row in rows}


def verify_stand(client,base):
    item, = [row for row in read(STANDING_MANIFEST)['items'] if row['nativePath']==ACTIVE_STAND]
    authored = (ROOT/item['file']).read_bytes()
    if digest(authored)!=item['sha256'] or item['sha256']==item['sourceSha256']:
        raise ValueError('The inactive or damaged standing bank cannot serve as a style source')
    for directory in (client/'data' if client else None,base if base.resolve()!=STOCK.resolve() else None):
        if directory is None:
            continue
        pack,rows = at_base(directory)
        if READER.unpack_resource(pack,rows[ACTIVE_STAND])[0]!=authored:
            raise ValueError('This basis does not contain the approved 55 four-way standing bank')
    return {'installedPath':ACTIVE_STAND,'manifest':record(STANDING_MANIFEST),
            'authoredStorageSha256':item['sha256'],'art':item['frames']},authored


def active_contract(client):
    roles,historical,consumer = STANDING['consumers'](client)
    if roles[55]['neighborWalkPath']!=PATH or roles[55]['sceneObjectId']!=115:
        raise ValueError('Historical standing evidence does not bind the expected walking action')
    if client and (client/PATH).exists():
        raise ValueError('A loose walking image would shadow the actual packed path')
    data,lookup = at_base(STOCK)
    packed = lookup[PATH]
    raw,stream = READER.unpack_resource(data,packed)
    lodged = next(action for action in historical[55]['actions'] if action['action']=='walk')
    if (packed,stream,raw[:40].hex())!=(lodged['index'],lodged['compressedSha256'],lodged['headerHex']):
        raise ValueError('The previous walking archive or its fixed frame header changed')
    metadata,_ = CODEC['inspect_native'](raw,metadata_only=True)
    if ((metadata['version'],metadata['declaredCanvas'],metadata['directions'],metadata['frameCount'],
         metadata['trailingByteLength'])!=(65536,[100,100],4,24,0)
        or any(f['empty'] or f['pixelMode']!=3 for f in metadata['frames'])):
        raise ValueError('Unexpected 55 walking structure or pixel format')
    return packed,raw,stream,metadata,{'player':roles[55],'consumer':consumer}


def masters():
    result = {}
    for keyname,(cols,rows) in ATLAS.items():
        path = HERE/f'{keyname}-master.png'
        receipt_path = path.with_suffix('.png.generation.json')
        receipt = read(receipt_path)
        for file in [receipt,receipt['prompt'],*receipt['references']]:
            if record(ROOT/file['file'])['sha256']!=file['sha256']:
                raise ValueError('A walking art reference no longer matches the actual input')
        with Image.open(path) as art:
            if art.mode!='RGBA' or art.getchannel('A').getextrema()[0]!=0:
                raise ValueError('Expected real transparent walking phases for '+keyname)
            width,height = art.size
            alpha = art.getchannel('A')
            box_text = []
            for i in range(cols*rows):
                row,col = divmod(i,cols)
                box = (width*col//cols,height*row//rows,width*(col+1)//cols,height*(row+1)//rows)
                tile = alpha.crop(box)
                tight = tile.point(lambda a:255 if a>=80 else 0).getbbox()
                if not tight or min(tight[0],tight[1],tile.width-tight[2],tile.height-tight[3])<4:
                    raise ValueError(f'Walking art touches the atlas edge {keyname}/{i} {tight}')
                box_text.append(box)
        result[keyname] = (path,box_text,{'art':record(path),'generation':record(receipt_path)})
    return result


def register(source,region,reference):
    torso_width = .52 if source.name in ('jade-left-reverse-master.png','jade-left-weight-master.png') else None
    return STANDING['register_pose'](source,region,reference,torso_width)


def contact(poses,checks,check):
    board = Image.new('RGB',(894,1080),'#263f35')
    pen = ImageDraw.Draw(board)
    for direction in range(4):
        top = direction*270
        pen.rectangle((0,top+135,893,top+269),fill='#c5b38d')
        for col in range(6):
            i = direction*6+col
            frame,body = poses[i]
            x = col*149
            ground = checks[i]['bodyGroundWorldY']
            dx,dy = frame['frameOffset']
            avatar = body.resize((body.width*3//2,body.height*3//2),Image.Resampling.NEAREST)
            for offset,ink in ((0,'#f1e6c3'),(135,'#3b493b')):
                board.paste(avatar,(x+17+3*dx//2,top+offset+121-3*86//2+3*dy//2),avatar)
                pen.text((x+6,top+offset+4),f'{ORDER[direction]} / {col+1}',fill=ink)
                pen.text((x+6,top+offset+118),f'Y {ground}',fill=ink)
    return write_png(HERE/'native-review.png',board,check)


def build(base,client,check):
    entry,raw,stream,metadata,registration = active_contract(client)
    stand,stand_data = verify_stand(client,base)
    stand_meta,_ = CODEC['inspect_native'](stand_data,metadata_only=True)
    fixed_pack,fixed_rows = at_base(STOCK)
    original_stand,_ = READER.unpack_resource(fixed_pack,fixed_rows[ACTIVE_STAND])
    original_stand_meta,_ = CODEC['inspect_native'](original_stand,metadata_only=True)
    art = masters()
    pack,rows = at_base(base)
    selected = rows[PATH]
    if selected!=entry or READER.unpack_resource(pack,selected)!=(raw,stream):
        raise ValueError('The proposed walking resource slot differs from the fixed original')
    new,phase_proof,original,bodies = {},{},{},[]
    for frame in metadata['frames']:
        i = frame['index']
        facing,step = divmod(i,6)
        direction = ORDER[facing]
        expected = CODEC['decode_native_frame'](raw,frame)
        original[i] = expected
        chosen = CELS[direction][step]
        previous = next((old for old in phase_proof.values() if old['facing']==direction
                   and old['artistCell']==chosen),None)
        if previous is not None:
            new[i],own_fit = new[previous['position']],previous['registration']
        elif chosen is None:
            native = original_stand_meta['frames'][facing]
            if ((frame['frameOffset'],frame['encodedPixelSha256'])!=
                (native['frameOffset'],native['encodedPixelSha256'])):
                raise ValueError('This walking bridge no longer shares the exact original standing art')
            new[i] = CODEC['decode_native_frame'](stand_data,stand_meta['frames'][facing])
            own_fit = {'adoptedStandingFrame':stand['art'][facing],
                       'stockStandingAndWalkingPixelSha256':native['encodedPixelSha256']}
        else:
            image,cell = chosen
            master,tiles,_ = art[image]
            new[i],own_fit = register(master,tiles[cell],expected)
        phase_proof[i] = {'position':i,'facing':direction,'phaseIndex':step,'artistCell':chosen,
                          'registration':own_fit,'pixelAliasOf':previous['position'] if previous is not None else i}
    binary,_,readback = CODEC['replace_frames'](raw,new)
    previous = 0
    separate = set()
    for frame,pixels in readback:
        i = frame['index']
        start = frame['pixelDataOffset']
        if binary[previous:start]!=raw[previous:start] or pixels.size!=original[i].size:
            raise ValueError('Game anchors or the encoded frame outline changed')
        previous = start+frame['pixelByteLength']
        source_coverage = MAP['coverage'](original[i].getchannel('A'))
        decoded_coverage = MAP['coverage'](pixels.getchannel('A'))
        difference = max(abs(a['pixels']-b['pixels'])/a['pixels']
                         for a,b in zip(source_coverage,decoded_coverage,strict=True))
        edge = max(abs(a-b) for before,after in zip(source_coverage,decoded_coverage,strict=True)
                   for a,b in zip(before['box'],after['box'],strict=True))
        if (difference>.12 or edge>1 or decoded_coverage[0]['box'][3]!=source_coverage[0]['box'][3]
            or pixels.tobytes()==original[i].tobytes()):
            raise ValueError(f'Walking aperture or ground changed on phase {i}: coverage {difference:.4f}, edges {edge}')
        output = write_png(HERE/'frames'/f'walk-{i:02d}.png',pixels,check)
        alias = phase_proof[i]['pixelAliasOf']
        signature = (pixels.size,digest(pixels.tobytes()))
        if alias==i:
            separate.add(signature)
        elif pixels.tobytes()!=readback[alias][1].tobytes():
            raise ValueError(f'Second native passing phase differs from its required shared raster {i}')
        bodies.append({'index':i,**output})
        phase_proof[i].update({'art':output,'nativeOffsetXY':frame['frameOffset'],'drawSize':pixels.size,
                               'originalA8A32':source_coverage,'readbackA8A32':decoded_coverage,
                               'maxCoverageDeviation':difference,'maxBoundaryDeviationPx':edge,
                               'bodyGroundWorldY':frame['frameOffset'][1]+decoded_coverage[0]['box'][3]})
    if len(separate)!=20 or binary[previous:]!=raw[previous:]:
        raise ValueError('Native phase alias count or trailer changed')
    rendered = contact(readback,phase_proof,check)
    proof = write_json(HERE/'art-evidence.json',{'schemaVersion':1,'registration':registration,
              'installedStandingStyle':stand,'directions':ORDER,'masters':{k:v[2] for k,v in art.items()},
              'nativeFramePositions':24,'differentPaintedPositions':20,'frames':list(phase_proof.values()),
              'visualReview':rendered},check)
    source = {'nativePath':PATH,'sourcePacked':True,'sourceLoose':False,'sourceSha256':digest(raw)}
    item = {**source,**write(HERE/Path(PATH).name,binary,check),'frames':bodies}
    items = [item]
    write_json(HERE/'manifest.json',{'schemaVersion':1,'artEvidence':proof,'items':items},check)
    return items,[{**source,'sourcePackageEntry':entry,'sourceCompressedSha256':stream,'metadata':metadata}]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify-client',type=Path)
    parser.add_argument('--base-data',type=Path,default=STOCK)
    parser.add_argument('--overlay',choices=('axe-child-walk-fixture-v1','axe-child-walk-live-v1'),
                        default='axe-child-walk-fixture-v1')
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    args = parser.parse_args()
    items,contracts = build(args.base_data,args.verify_client,args.check)
    manifest,contract = PROP['overlay'](HERE/args.overlay,args.base_data,items,contracts,args.check)
    if args.fixture:
        UTIL['fixture'](args.base_data,manifest,contract,args.check)
    print('Verified the jade axe child walk: 24 original positions, 20 different readback poses, and fixed planted-foot anchors.')


if __name__=='__main__':
    main()
