"""Install the original four-direction short walk of the Cloud Duck transformation."""

import argparse
from pathlib import Path
import runpy

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
STAND = runpy.run_path(str(ROOT/'assets/native-client-characters/player-pilot-v1/native-transformation-standing-v1/prepare.py'))
IO = runpy.run_path(str(ROOT/'assets/maps/spring-native-tutorial-bun-completion-v1/standing/native_frame_codec.py'))
FIT,CODEC,READER,STOCK = (STAND[k] for k in ('FIT','CODEC','READER','STOCK'))
REGISTER = runpy.run_path(str(ROOT/'assets/native-client-effects/spring-native-four-way-guide-v1/prepare.py'))['register']
PATH = 'object/body/body14101_walk.img'
MASTER = HERE/'walk-master.png'
GENERATION = MASTER.with_suffix('.png.generation.json')
DIRECTIONS = ('right','back','left','front')


def load_art():
    receipt=IO['read'](GENERATION)
    for item in (receipt,receipt['prompt'],*receipt['references']):
        if IO['record'](ROOT/item['file'])['sha256']!=item['sha256']:
            raise ValueError('Owned duck source or an actual generation input changed')
    with Image.open(MASTER) as image:
        if image.mode!='RGBA' or image.getchannel('A').getextrema()[0]!=0:
            raise ValueError('Expected a transparent painted walk atlas')
        tiles=[]
        for row in range(4):
            for col in range(4):
                region=(col*image.width//4,row*image.height//4,(col+1)*image.width//4,(row+1)*image.height//4)
                tile=image.crop(region)
                box=tile.getchannel('A').point(lambda value:255 if value>=90 else 0).getbbox()
                if not box or min(box[0],box[1],tile.width-box[2],tile.height-box[3])<2:
                    raise ValueError(f'Duck position {row}/{col} is empty or crosses its atlas cell: {box}')
                tiles.append((tile,region))
    return tiles


def build(base_data,client,check):
    roles,historical,selector=STAND['consumers'](client)
    reg=roles[41]
    previous,= [row for row in historical[41]['actions'] if row['action']=='walk']
    if reg['neighborWalkPath']!=PATH or previous['path']!=PATH:
        raise ValueError('Cloud Duck changed its registered native walk')
    if client and (client/PATH).exists():
        raise ValueError('Loose image would shadow the native walking body')
    entries=lambda rows:{STAND['key'](r['path']):r for r in rows}
    stock,_,baseline=FIT['package'](STOCK)
    base,index,active=FIT['package'](base_data)
    row=entries(baseline)[PATH]
    current=entries(active)[PATH]
    raw,z=READER.unpack_resource(stock,row)
    if (row,z,raw[:40].hex())!=(previous['index'],previous['compressedSha256'],previous['headerHex']):
        raise ValueError('Historical walk index and original entry differ')
    if current!=row or READER.unpack_resource(base,current)!=(raw,z):
        raise ValueError('Cloud Duck walk already has a packed replacement')
    metadata,_=CODEC['inspect_native'](raw,metadata_only=True)
    frames=metadata['frames']
    if metadata['directions']!=4 or metadata['declaredCanvas']!=[100,100] or len(frames)!=16:
        raise ValueError('Walk is not four directions with four frames')
    fitted,notes={},[]
    for frame,(tile,region) in zip(frames,load_art(),strict=True):
        if frame['empty'] or frame['pixelMode']!=3:
            raise ValueError('Unexpected empty or non-RGB565 pose')
        alpha=CODEC['decode_native_frame'](raw,frame).getchannel('A')
        slot=frame['index']
        image,fit=REGISTER(tile,alpha)
        fitted[slot]=image
        notes.append({'sourceCellLTRB':region,'expectedCoverage':FIT['coverage'](alpha),**fit})

    output,_,verified=CODEC['replace_frames'](raw,fitted)
    board=Image.new('RGBA',(480,960),'#274239')
    board.paste('#e7d8b7',(0,480,480,960))
    draw=ImageDraw.Draw(board)
    prev=0
    sequence=[]
    for (slot,image),old,record in zip(verified,frames,notes,strict=True):
        n=slot['index']
        start=old['pixelDataOffset']
        measured=FIT['coverage'](image.getchannel('A'))
        if output[prev:start]!=raw[prev:start] or slot['frameOffset']!=old['frameOffset'] or measured!=record['expectedCoverage']:
            raise ValueError(f'Cloud Duck native body window or ground mask moved in frame {n}')
        prev=start+old['pixelByteLength']
        frame=IO['png_write'](HERE/'frames'/f'{n:02d}.png',image,check)
        sequence.append({'index':n,**frame})
        direction,phase=divmod(n,4)
        dx,dy=slot['frameOffset']
        record.update({'phase':phase+1,'facing':DIRECTIONS[direction],'image':frame,
                       'bodyOriginXY':slot['frameOffset'],'readback':measured})
        for origin,ink in ((0,'#f4e9d3'),(480,'#294238')):
            x=phase*120
            y=direction*120+origin
            board.alpha_composite(image,(x+10+dx,y+4+dy))
            draw.text((x+11,y+103),f'{DIRECTIONS[direction]} / {phase+1}',fill=ink)
    if len(output)!=len(raw) or output[prev:]!=raw[prev:]:
        raise ValueError('Cloud Duck closing byte window changed')
    if len({image.tobytes() for _,image in verified})!=16:
        raise ValueError('Walking frames collapsed after native color encoding')
    shared={'nativePath':PATH,'sourceSha256':IO['digest'](raw),'sourcePacked':True,'sourceLoose':False}
    item={**shared,**IO['write'](HERE/Path(PATH).name,output,check),'frames':sequence}
    source={**shared,'sourcePackageEntry':row,'sourceCompressedSha256':z,'metadata':metadata}
    IO['json_write'](HERE/'art-evidence.json',{'schemaVersion':1,'registration':reg,'selector':selector,
                     'drawnFrames':notes,'atlas':IO['record'](MASTER),'generation':IO['record'](GENERATION),
                     'review':IO['png_write'](HERE/'native-contact.png',board,check)},check)
    return item,source,IO['digest'](base),IO['digest'](index)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    parser.add_argument('--base-data',type=Path,default=STOCK)
    parser.add_argument('--verify-client',type=Path)
    parser.add_argument('--overlay',choices=('cloud-duck-walk-fixture-v1','cloud-duck-walk-live-v1'),
                        default='cloud-duck-walk-fixture-v1')
    args=parser.parse_args()
    item,source,base,index=build(args.base_data,args.verify_client,args.check)
    folder=HERE/args.overlay
    contract={'schemaVersion':1,
               'sourceArchiveSha256':'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7',
               'sourcePackage':{'sha256':base},'sourceIndex':{'sha256':index},'items':[source]}
    evidence=IO['json_write'](folder/'source-contract.json',contract,args.check)
    manifest=folder/'manifest.json'
    IO['json_write'](manifest,{'schemaVersion':1,'purpose':'Original Cloud Duck transformation walk',
                     'sourceContract':evidence,'items':[item]},args.check)
    if args.fixture:
        FIT['UTIL']['fixture'](args.base_data,manifest,contract,args.check)
    print('Four Cloud Duck walk directions and sixteen native poses verified.')


if __name__=='__main__':
    main()
