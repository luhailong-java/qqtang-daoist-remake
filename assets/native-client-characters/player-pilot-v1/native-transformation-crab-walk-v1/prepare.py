
"""Export two complementary original crab walk poses into the confirmed single-direction slot."""

import argparse
from pathlib import Path
import runpy

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
FIRST = runpy.run_path(str(HERE.parent / 'native-transformation-standing-v1/prepare.py'))
ROOT, STOCK, PROP, UTIL, CODEC, READER, key = (
    FIRST[name] for name in ('ROOT', 'STOCK', 'PROP', 'UTIL', 'CODEC', 'READER', 'key')
)
package, digest, record, read, write, write_png, write_json = (
    UTIL[name] for name in ('package','digest','record','read','write','write_png','write_json')
)
NATIVE = 'object/body/body15401_walk.img'
STANDING = NATIVE.replace('_walk.img','_stand.img')
SOURCE = HERE/'crab-walk-tripods-v2-master.png'
GROUND = 78
TOES = {
    'left outer upper': ((1,47),(1,45),0),
    'left outer lower': ((5,57),(4,51),0),
    'left inner boot': ((12,55),(12,56),1),
    'right inner boot': ((34,57),(32,54),0),
    'right outer lower': ((42,54),(40,56),1),
    'right outer upper': ((46,47),(44,50),1),
}


def verify_source(base_data, client):
    players, history, selector = FIRST['consumers'](client)
    info = next(row for row in history[54]['actions'] if row['action']=='walk')
    stance = read(HERE.parent/'native-transformation-standing-v1/manifest.json')
    standing, = [row for row in stance['items'] if key(row['nativePath'])==STANDING]
    source = record(ROOT/standing['file'])
    if source['sha256']!=standing['sha256']:
        raise ValueError('The original claw-up companion stance has changed')
    if base_data.resolve()!=STOCK.resolve():
        active, _, rows = package(base_data)
        row, = (entry for entry in rows if key(entry['path'])==STANDING)
        if digest(READER.unpack_resource(active,row)[0])!=source['sha256']:
            raise ValueError('Confirmed original companion stance is missing from the pinned base')
    if client and (client/NATIVE).exists():
        raise ValueError('A loose source would mask the packed crab walk')
    return players[54], info, {**selector,'companionStanding':source}


def review_contacts(frames, check):
    witness = []
    if len({phase for _,_,phase in TOES.values()})!=2 or sum(phase==0 for _,_,phase in TOES.values())!=3:
        raise ValueError('The two poses must trade exactly three support legs')
    for label,(a,b,phase) in TOES.items():
        marks = []
        for pair, (frame, image) in zip((a,b),frames,strict=True):
            if image.getpixel(pair)[3]<32:
                raise ValueError(f'No decoded toe at the pinned visual review mark: {label}')
            x,y = frame['frameOffset']
            marks.append([x+pair[0],y+pair[1]])
        lift = marks[phase][1]-marks[1-phase][1]
        if lift < (2 if 'boot' in label else 1):
            raise ValueError(f'Complementary foot motion failed at native size: {label}')
        witness.append({'leg':label,'localToeXY':[a,b],'worldToeXY':marks,
                        'supportPoseIndex':phase,'raisedPoseIndex':1-phase,'projectedLiftPixels':lift})
    image = Image.new('RGBA',(572,390),'#284337')
    draw = ImageDraw.Draw(image)
    for index,(frame,sprite) in enumerate(frames):
        left = index*286
        x,y = frame['frameOffset']
        draw.text((left+10,7),f'Crab walk / {index}',fill='#f1e3c4')
        image.alpha_composite(sprite,(left+45+x,7+y))
        draw.rectangle((left,125,left+285,388),fill='#d4c59e')
        anchor = (left+47,141)
        zoom = sprite.resize((4*sprite.width,4*sprite.height),Image.Resampling.NEAREST)
        image.alpha_composite(zoom,anchor)
        for item in witness:
            px,py = item['localToeXY'][index]
            dot_x,dot_y = anchor[0]+4*px+2, anchor[1]+4*py+2
            color = '#275782' if item['supportPoseIndex']==index else '#a94e65'
            draw.ellipse((dot_x-3,dot_y-3,dot_x+3,dot_y+3),fill=color,outline='#f6e4ab')
    return witness,write_png(HERE/'native-contact.png',image,check)


def build(base_data, client, check):
    player, historical, selector = verify_source(base_data,client)
    source_info = record(SOURCE)
    generation = SOURCE.with_suffix('.png.generation.json')
    if read(generation)['sha256']!=source_info['sha256']:
        raise ValueError('Selected tripods differ from the actual generation result')
    with Image.open(SOURCE) as atlas:
        if atlas.mode!='RGBA' or atlas.getchannel('A').getextrema()[0]!=0:
            raise ValueError('Expected transparent authored crab poses')
        w,h = atlas.size
        if atlas.getchannel('A').crop((w//2-1,0,w//2+1,h)).getextrema()[1]>=8:
            raise ValueError('Two original frames have a joined silhouette')
    cuts=((0,0,w//2,h),(w//2,0,w,h))
    data, _, rows = package(STOCK)
    row, = (x for x in rows if key(x['path'])==NATIVE)
    before, compressed = READER.unpack_resource(data,row)
    if (row,compressed,before[:40].hex())!=(historical['index'],historical['compressedSha256'],historical['headerHex']):
        raise ValueError('The indexed crab animation does not match the retained source')
    metadata,_ = CODEC['inspect_native'](before,metadata_only=True)
    if (metadata['frameCount'],metadata['directions'],metadata['declaredCanvas'])!=(2,1,[100,100]):
        raise ValueError('Unexpected crab direction or pose count')
    poses, layout = {}, []
    for frame,rect in zip(metadata['frames'],cuts,strict=True):
        n = frame['index']
        if frame['empty'] or frame['pixelMode']!=3:
            raise ValueError('Expected a visible native walking frame')
        old = CODEC['decode_native_frame'](before,frame)
        target = (0,0,old.width,GROUND-frame['frameOffset'][1])
        registered = old.crop(target)
        picture, trace = FIRST['register_pose'](SOURCE,rect,registered)
        poses[n] = Image.new('RGBA',old.size)
        poses[n].paste(picture,(0,0))
        alpha = FIRST['MAP']['coverage']
        layout.append({**trace,'groundTargetLTRB':target,'fixedSourceAlpha':alpha(old.getchannel('A')),
                       'groundRegisteredSourceAlpha':alpha(registered.getchannel('A'))})
    new,_,drawings = CODEC['replace_frames'](before,poses)
    previews, end = [], 0
    for (frame,img),original,trace in zip(drawings,metadata['frames'],layout,strict=True):
        i = frame['index']
        start = frame['pixelDataOffset']
        if before[end:start]!=new[end:start] or original['frameOffset']!=frame['frameOffset']:
            raise ValueError('Native footsteps changed anchor or framing data')
        end = start + frame['pixelByteLength']
        rgba = img.getchannel('A')
        decoded = FIRST['MAP']['coverage'](rgba)
        edge,area = FIRST['CART']['alpha_error'](trace['groundRegisteredSourceAlpha'],rgba)
        if edge>1 or area>.12 or decoded[0]['box'][3]+frame['frameOffset'][1]!=GROUND:
            raise ValueError(f'Native ground registration mismatch: pose {i}')
        png = write_png(HERE/f'walk-{i:02d}.png',img,check)
        previews.append({'index':i,**png})
        trace.update(index=i,frameOffset=frame['frameOffset'],nativeSize=img.size,
                     readbackAlpha=decoded,maximumEdgeDelta=edge,maximumAreaDelta=area,groundY=GROUND)
    if new[end:]!=before[end:] or len(new)!=len(before) or previews[0]['sha256']==previews[1]['sha256']:
        raise ValueError('Native container/trailer changed or walk exported as one unchanged stance')
    legs,review = review_contacts(drawings,check)
    source_slot = {'nativePath':row['path'].replace('\\','/'),'sourceSha256':digest(before),'sourcePacked':True,'sourceLoose':False}
    payload = write(HERE/Path(NATIVE).name,new,check)
    evidence = write_json(HERE/'art-evidence.json',{'schemaVersion':1,'player':player,'selector':selector,
                          'master':source_info,'generation':record(generation),'poseRegistration':layout,
                          'opposedNativeLegMarks':legs,'contact':review},check)
    item = {**source_slot,**payload,'frames':previews}
    write_json(HERE/'manifest.json',{'schemaVersion':1,'evidence':evidence,'items':[item]},check)
    return [item],[{**source_slot,'sourcePackageEntry':row,'sourceCompressedSha256':compressed,'metadata':metadata}]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-data',type=Path,default=STOCK)
    parser.add_argument('--verify-client',type=Path)
    parser.add_argument('--overlay',choices=('crab-walk-fixture-v1','crab-walk-live-v1'),default='crab-walk-fixture-v1')
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    args = parser.parse_args()
    items,contracts = build(args.base_data,args.verify_client,args.check)
    manifest,contract = PROP['overlay'](HERE/args.overlay,args.base_data,items,contracts,args.check)
    if args.fixture:
        UTIL['fixture'](args.base_data,manifest,contract,args.check)
    print('Verified two opposite original crab steps with six alternating toes at native size.')


if __name__=='__main__':
    main()
