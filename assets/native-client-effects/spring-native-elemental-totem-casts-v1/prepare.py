"""Pack three elemental totem casts using their native frames and draw tracks."""

import argparse
import ast
from pathlib import Path
import re
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SHARED = runpy.run_path(str(HERE.parent/'spring-native-qi-and-scythe-v1/prepare.py'))
FIT,IO,CODEC,READER,STOCK,PREFIX = (SHARED[key] for key in ('FIT','IO','CODEC','READER','STOCK','PREFIX'))
ART = HERE/'totem-master.png'
EFFECTS = {
    131: ('Flame', (12, (127,127)), (107,44,37), ('Totem_Flame.eff',)),
    132: ('Ice', (12, (127,126)), (97,143,164), ('Totem_Ice.eff','binshuangtuteng.eff')),
    133: ('Lightning', (20, (120,120)), (69,86,154), ('Totem_Lightning.eff','diantuteng.eff')),
}
PHASE_RELEASE = (0,.22,.49,.74,.96,1.13,1.35,1.56,1.72,1.88,2,2)


def descriptors(client):
    direct, all_effects = {}, {}
    with ZipFile(FIT['ARCHIVE']) as archive:
        executable = archive.read(PREFIX+'Client.exe')
        lower = executable.lower()
        for ident,(name,_,_,files) in EFFECTS.items():
            path = f'effect/{files[0]}'
            actor = f'CMETotem{name}'
            if path.lower().encode()+b'\0' not in lower or actor.lower().encode()+b'\0' not in lower:
                raise ValueError('Unknown direct native actor route '+path)
            direct[ident] = {'actorType':actor,'pathLiteral':path}
        for member in archive.namelist():
            if not member.startswith(PREFIX+'effect/') or not member.endswith('.eff'):
                continue
            native_path = member.removeprefix(PREFIX)
            raw = archive.read(member)
            hit = re.findall(rb"['\"]magic(131|132|133)['\"]",raw)
            if not hit:
                continue
            ident, = [int(value) for value in hit]
            if Path(member).name not in EFFECTS[ident][3]:
                raise ValueError('Unexpected totem alias '+member)
            version, tracks, draw = ast.literal_eval(raw.decode('ascii'))
            (track,keys), = tracks
            interval = 50 if ident==133 else 100
            if version!=9 or (track[0],*track[1][:3])!=(ident,'magic'+str(ident),0,interval):
                raise ValueError('Unexpected totem route, frame delay or key structure '+native_path)
            if client and (client/native_path).read_bytes()!=raw:
                raise ValueError('Live descriptor revision differs '+native_path)
            all_effects[native_path] = {'nativePath':native_path,'archiveMember':member,'sha256':IO['digest'](raw),
                 'label':track[1][0],'frameIntervalMs':interval,'keys':keys,'drawOrder':draw}
        expected = {f'effect/{base}' for _,_,_,files in EFFECTS.values() for base in files}
        if set(all_effects)!=expected:
            raise ValueError('Incomplete archived totem aliases')
        executable_hash = IO['digest'](executable)
        if client and IO['digest']((client/'Client.exe').read_bytes())!=executable_hash:
            raise ValueError('Native consumer executable revision differs')
    return {'executableSha256':executable_hash,'direct':direct,'effects':all_effects}


def load_cells():
    origin = ART.with_suffix('.png.generation.json')
    record = IO['read'](origin)
    if record['sha256']!=IO['record'](ART)['sha256']:
        raise ValueError('Generated totem master differs from its receipt')
    for reference in [record['prompt'],*record['references']]:
        if IO['record'](ROOT/reference['file'])['sha256']!=reference['sha256']:
            raise ValueError('A totem generation input differs')
    with Image.open(ART) as raw:
        if raw.mode!='RGBA' or raw.getchannel('A').getextrema()[0]!=0:
            raise ValueError('Totem master requires an actual transparent RGBA atlas')
        master = raw.copy()
    result = []
    for row in range(3):
        phases = []
        for column in range(3):
            box = (column*master.width//3,row*master.height//3,
                   (column+1)*master.width//3,(row+1)*master.height//3)
            piece = master.crop(box)
            alpha = piece.getchannel('A').filter(ImageFilter.MedianFilter(5))
            alpha = alpha.point(lambda a: min(255,max(0,(a-26)*255//195)))
            # Roll off low, shared atlas haze before resampling each isolated
            # phase. This leaves the painted petals and bolts intact.
            rim = 21
            alpha = Image.frombytes('L',piece.size,bytes(
                alpha.getpixel((x,y))*min(rim,x,y,piece.width-1-x,piece.height-1-y)//rim
                for y in range(piece.height) for x in range(piece.width)))
            crop = alpha.point(lambda a: 255 if a>=48 else 0).getbbox()
            if not crop or min(crop[0],crop[1],piece.width-crop[2],piece.height-crop[3])<3:
                raise ValueError(f'Painted cell {row},{column} has no clean isolated aperture: {crop}')
            piece.putalpha(alpha)
            phases.append((piece.crop(crop),{'atlasCellLTRB':box,'atlasCropInCellLTRB':crop}))
        result.append(phases)
    return result, {'art':IO['record'](ART),'generation':IO['record'](origin)}


def paint_frame(ident,index,cells,source,falloff):
    reference = IO['measure'](source)
    bounds = reference['32']['bounds'] or reference['8']['bounds']
    left,top,right,bottom = bounds
    width,height = right-left,bottom-top
    phase = PHASE_RELEASE[index] if ident!=133 else index*2/19
    low = int(phase)
    high = min(2,low+1)
    # Fire and frost already contain expanding native canvases. The one
    # sparse terminal spot stays in its documented inset, whereas the larger
    # release keys describe energy opening and disintegrating in place.
    tiles = [cells[i][0].convert('RGBa').resize((width,height),Image.Resampling.LANCZOS) for i in (low,high)]
    core = Image.blend(*tiles,phase-low).convert('RGBA')
    canvas = Image.new('RGBA',source.size)
    canvas.paste(core,(left,top))
    fitted = SHARED['fit_opacity'](canvas,source.getchannel('A'),falloff,qi_hand=False)
    return fitted, {'phase':phase,'targetApertureLTRB':bounds,'sourcePhases':[cells[i][1] for i in (low,high)]}


def draw_contact(items,check):
    contact = Image.new('RGB',(876,920),'#263d34')
    pen = ImageDraw.Draw(contact)
    for row,(item,(name,_,_,_)) in enumerate(zip(items,EFFECTS.values(),strict=True)):
        first_y = row*305
        pen.text((10,first_y+6),name,fill='#f3edcc')
        frames = item['frames']
        for column,index in enumerate((0,len(frames)//4,len(frames)//2,len(frames)*3//4,len(frames)-2,len(frames)-1)):
            with Image.open(ROOT/frames[index]['file']) as source:
                view = source.copy()
            left = column*146
            pen.rectangle((left,first_y+163,left+145,first_y+296),fill='#c3b289')
            for y in (first_y+22,first_y+163):
                contact.paste(view,(left+(146-view.width)//2,y+(132-view.height)//2),view)
            pen.text((left+6,first_y+152),f'{index:02d}',fill='#f3edcc')
    return IO['png_write'](HERE/'native-review.png',contact,check)


def build(client,check):
    source,_,entries = FIT['package'](STOCK)
    packed = {SHARED['normalize_path'](row['path']):row for row in entries}
    tracks = descriptors(client)
    cells,master = load_cells()
    assets,sources,proof = [],[],[]
    for row,(ident,(name,(count,canvas),falloff,_)) in enumerate(EFFECTS.items()):
        path = f'object/magic/magic{ident:04d}.img'
        if client and (client/path).exists():
            raise ValueError('Unexpected loose masking file '+path)
        source_entry = packed[path]
        stock,source_stream = READER.unpack_resource(source,source_entry)
        metadata,_ = CODEC['inspect_native'](stock,metadata_only=True)
        if (metadata['frameCount'],tuple(metadata['declaredCanvas']),metadata['directions'])!=(count,canvas,1):
            raise ValueError('Unexpected native totem frames '+path)
        candidates,refs,windows = {},{},{}
        for frame in metadata['frames']:
            index = frame['index']
            if frame['empty'] or frame['pixelMode']!=3:
                raise ValueError('Missing expected drawable RGB565/A5 frame')
            refs[index] = CODEC['decode_native_frame'](stock,frame)
            candidates[index],windows[index] = paint_frame(ident,index,cells[row],refs[index],falloff)
        binary,_,previews = CODEC['replace_frames'](stock,candidates)
        if IO['framing'](stock,metadata['frames'])!=IO['framing'](binary,metadata['frames']):
            raise ValueError('Native totem framing, position or tail changed')
        output,visual = [],[]
        for frame,new in previews:
            index = frame['index']
            if (new.getchannel('A').histogram()!=refs[index].getchannel('A').histogram()
                or IO['measure'](new)!=IO['measure'](refs[index]) or new.tobytes()==refs[index].tobytes()):
                raise ValueError(f'Unexpected transparency window or old frame reuse {ident}/{index}')
            entry = IO['png_write'](HERE/'frames'/str(ident)/f'{index:02}.png',new,check)
            output.append({'index':index,**entry})
            visual.append({'index':index,'art':entry,'sourceAndOutputA8A32':IO['measure'](new),
                           'offset':frame['frameOffset'],**windows[index]})
        if len({frame['sha256'] for frame in output})!=count:
            raise ValueError('Unexpected duplicate raster at native frame indices '+path)
        native = {'nativePath':path,'sourceSha256':IO['digest'](stock),'sourcePacked':True,'sourceLoose':False}
        assets.append({**native,**IO['write'](HERE/Path(path).name,binary,check),'frames':output})
        sources.append({**native,'sourcePackageEntry':source_entry,'sourceCompressedSha256':source_stream,'metadata':metadata})
        proof.append({'name':name,'nativePath':path,'frames':visual,'directionCount':1,'intervalMs':50 if ident==133 else 100})
    contact = draw_contact(assets,check)
    IO['json_write'](HERE/'art-evidence.json',{'schemaVersion':1,'bindings':tracks,'master':master,
                                            'originals':proof,'contact':contact},check)
    return assets,sources


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-data',type=Path,default=STOCK)
    parser.add_argument('--verify-client',type=Path)
    parser.add_argument('--overlay',choices=('totem-fixture-v1','totem-live-v1'),default='totem-fixture-v1')
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    args = parser.parse_args()
    items,sources = build(args.verify_client,args.check)
    package,index,rows = FIT['package'](args.base_data)
    seen = {SHARED['normalize_path'](row['path']):row for row in rows}
    for source in sources:
        row = seen[source['nativePath']]
        old,stream = READER.unpack_resource(package,row)
        if (row,IO['digest'](old),stream)!=(source['sourcePackageEntry'],source['sourceSha256'],source['sourceCompressedSha256']):
            raise ValueError('The proposed base updated a totem slot '+source['nativePath'])
    folder = HERE/args.overlay
    contract = {'schemaVersion':1,'sourceArchiveSha256':IO['digest'](FIT['ARCHIVE'].read_bytes()),
                'sourcePackage':{'sha256':IO['digest'](package)},'sourceIndex':{'sha256':IO['digest'](index)},'items':sources}
    ref = IO['json_write'](folder/'source-contract.json',contract,args.check)
    manifest = folder/'manifest.json'
    IO['json_write'](manifest,{'schemaVersion':1,'purpose':'Original native Spring elemental totem casts',
                               'sourceContract':ref,'items':items},args.check)
    if args.fixture:
        FIT['UTIL']['fixture'](args.base_data,manifest,contract,args.check)
    print('Verified three elemental totem casts, five descriptors, and 44 drawable frame positions.')


if __name__=='__main__':
    main()
