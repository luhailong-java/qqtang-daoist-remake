"""Compile the original Zhang Fei armor and leg overlays for the native action bank."""

import argparse
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
HEAD = runpy.run_path(str(HERE.parent/'classics-guan-yu-native-head-motion-v1/prepare.py'))
IO, FIT, NATIVE, READER, ORIGINAL = (HEAD[key] for key in ('IO','FIT','NATIVE','READER','ORIGINAL'))
ACTIONS, DIRECTIONS = HEAD['ACTIONS'], HEAD['DIRECTIONS']
ROOT = HEAD['ROOT']
ROLE_INI = 'object/player/player16.ini'
LAYERS = ('cloth','leg')
POSE_COLUMNS = (0,1,1,2,2,2)
PHASE_MIX = (0,.59,1,.17,.59,1)
MASTERS = {'cloth':'robe', 'leg':'leg'}
PATHS = [(action, kind, f'object/{kind}/{kind}11601_{action}.img')
         for action in ACTIONS for kind in LAYERS]
REGISTER = runpy.run_path(str(ROOT/'assets/native-client-effects/spring-native-four-way-guide-v1/prepare.py'))['register']


def route(client):
    prefix = HEAD['PREFIX']
    consumers = {f'{action}.{kind}':[] for action,kind,_ in PATHS}
    with ZipFile(HEAD['PRISTINE']) as fixed:
        for member in fixed.namelist():
            match = HEAD['INI_RE'].fullmatch(member)
            if not match:
                continue
            ini = HEAD['ini'](fixed.read(member))
            for action,kind,_ in PATHS:
                if ini.has_section(action) and ini[action].get(kind)=='11601':
                    consumers[f'{action}.{kind}'].append(int(match[1]))
        if any(ids!=[16] for ids in consumers.values()):
            raise ValueError('The layered Zhang Fei action has a different consumer')
        source = {}
        for path in (ROLE_INI,'object/player/player_z.ini'):
            raw = fixed.read(prefix+path)
            if client and (client/path).read_bytes()!=raw:
                raise ValueError('Native Zhang Fei role configuration changed: '+path)
            source[path] = IO['digest'](raw)
        return {'roleId':16, 'exclusiveConsumers':consumers, 'fixedIniSha256':source,
                'directionOrder':DIRECTIONS}


def load_sheets():
    assets={}
    for layer,name in MASTERS.items():
        master=HERE/f'{name}-master.png'
        log=master.with_suffix('.png.generation.json')
        receipt=IO['read'](log)
        for spec in (receipt,receipt['prompt'],*receipt['references']):
            if IO['record'](ROOT/spec['file'])['sha256']!=spec['sha256']:
                raise ValueError(f'The owned {layer} master or its submitted references changed')
        with Image.open(master) as image:
            if image.mode!='RGBA' or image.getchannel('A').getextrema()[0]!=0:
                raise ValueError('True transparent components are required: '+layer)
            assets[layer]=(image.copy(),{'master':IO['record'](master),'generation':IO['record'](log)})
    return assets


def select_cell(sheet, direction, column):
    w,h=sheet.size
    box=(column*w//3,direction*h//4,(column+1)*w//3,(direction+1)*h//4)
    cell=sheet.crop(box)
    bounds=cell.getchannel('A').point(lambda v:255 if v>=112 else 0).getbbox()
    if not bounds or min(bounds[0],bounds[1],cell.width-bounds[2],cell.height-bounds[3])<2:
        raise ValueError(f'One component is absent or crosses cell {direction}/{column}: {bounds}')
    return cell,box


def pose(sheet, direction, phase, reference):
    neutral,crop=select_cell(sheet,direction,0)
    first,_=REGISTER(neutral,reference.getchannel('A'))
    ref={'neutralCell':crop,'nativeAlpha':FIT['coverage'](reference.getchannel('A'))}
    mix=PHASE_MIX[phase]
    if mix:
        swing,crop=select_cell(sheet,direction,POSE_COLUMNS[phase])
        other,_=REGISTER(swing,reference.getchannel('A'))
        if mix<1:
            first=Image.blend(first.convert('RGBa'),other.convert('RGBa'),mix).convert('RGBA')
            first,_=REGISTER(first,reference.getchannel('A'))
        else:
            first=other
        ref.update({'swingCell':crop,'blend':mix})
    return first,ref


def build(base_data,client,check):
    routes=route(client)
    masters=load_sheets()
    original,_,rows=FIT['package'](ORIGINAL)
    source=HEAD['record_index'](rows)
    base,base_index,rows=FIT['package'](base_data)
    active=HEAD['record_index'](rows)
    geo=IO['capture']([path for _,_,path in PATHS])
    items,sources,evidence=[],[],[]
    board=Image.new('RGBA',(784,428),'#263e34')
    board.paste('#ede0c8',(0,214,784,428))
    pen=ImageDraw.Draw(board)
    for action,kind,path in PATHS:
        entry=source[path]
        raw,stream=READER.unpack_resource(original,entry)
        if (active[path]!=entry or READER.unpack_resource(base,active[path])!=(raw,stream)
            or client and (client/path).exists()):
            raise ValueError('The native target is already modified or shadowed: '+path)
        metadata,_=NATIVE['inspect_native'](raw,metadata_only=True)
        if (metadata['frameCount'],metadata['directions'],metadata['declaredCanvas'])!=(ACTIONS[action],4,[100,100]):
            raise ValueError('Native animation bank changed: '+path)
        frames=metadata['frames']
        canonical=HEAD['alias_groups'](frames)
        if any(f['empty'] or f['pixelMode']!=3 for f in frames):
            raise ValueError('Unexpected empty or non-RGB565 layer: '+path)
        selected={}
        for pos in sorted(set(canonical)):
            direction,phase=(pos,0) if action=='stand' else divmod(pos,6)
            source_alpha=NATIVE['decode_native_frame'](raw,frames[pos])
            selected[pos]=pose(masters[kind][0],direction,phase,source_alpha)
        output,pictures=IO['encode'](geo['resources'][path],{i:selected[pos][0] for i,pos in enumerate(canonical)})
        rebuilt,_=NATIVE['inspect_native'](output,metadata_only=True)
        if HEAD['alias_groups'](rebuilt['frames'])!=canonical:
            raise ValueError('A native frame alias changed: '+path)
        pngs,notes=[],[]
        for index,(picture,header,alias) in enumerate(zip(pictures,frames,canonical,strict=True)):
            record=selected[alias][1]
            if FIT['coverage'](picture.getchannel('A'))!=record['nativeAlpha']:
                raise ValueError(f'Native decoded matte changed: {path}, {index}')
            png=IO['png_write'](HERE/action/kind/f'frame-{index:02d}.png',picture,check)
            pngs.append({'index':index,**png})
            notes.append({**record,'index':index,'image':png,'offset':header['frameOffset'],'nativeAlias':alias})
            direction,phase=(index,0) if action=='stand' else divmod(index,6)
            x=((0 if action=='stand' else phase+1)*112)+28
            y=direction*53+(0 if kind=='cloth' else 30)
            detail=picture.resize((picture.width*2,picture.height*2),Image.Resampling.NEAREST)
            for base_y in (0,214):
                board.alpha_composite(detail,(x+(56-detail.width)//2,y+base_y+2))
        common={'nativePath':path,'sourcePacked':True,'sourceLoose':False,'sourceSha256':IO['digest'](raw)}
        items.append({**common,**IO['write'](HERE/action/Path(path).name,output,check),'frames':pngs})
        sources.append({**common,'sourcePackageEntry':entry,'sourceCompressedSha256':stream,'metadata':metadata})
        evidence.append({'nativePath':path,'frames':notes})
    for line,direction in enumerate(DIRECTIONS):
        pen.text((3,line*53+8),direction,fill='#fdf0cf')
        pen.text((3,line*53+222),direction,fill='#263b31')
    IO['json_write'](HERE/'art-evidence.json',{'schemaVersion':1,'route':routes,'masters':{k:v[1] for k,v in masters.items()},
                     'resources':evidence,'review':IO['png_write'](HERE/'native-contact.png',board,check)},check)
    return items,sources,IO['digest'](base),IO['digest'](base_index)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    parser.add_argument('--verify-client',type=Path)
    parser.add_argument('--base-data',type=Path,default=ORIGINAL)
    parser.add_argument('--overlay',choices=('zhang-robes-fixture-v1','zhang-robes-live-v1'),
                        default='zhang-robes-fixture-v1')
    args=parser.parse_args()
    items,sources,base,index=build(args.base_data,args.verify_client,args.check)
    folder=HERE/args.overlay
    contract={'schemaVersion':1,
              'sourceArchiveSha256':'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7',
              'sourcePackage':{'sha256':base},'sourceIndex':{'sha256':index},'items':sources}
    source=IO['json_write'](folder/'source-contract.json',contract,args.check)
    manifest=folder/'manifest.json'
    IO['json_write'](manifest,{'schemaVersion':1,'purpose':'Original native Zhang Fei upright and walking armor',
                     'sourceContract':source,'items':items},args.check)
    if args.fixture:
        FIT['UTIL']['fixture'](args.base_data,manifest,contract,args.check)
    print('Four native Zhang Fei costume layers and 56 registered positions verified.')


if __name__=='__main__':
    main()
