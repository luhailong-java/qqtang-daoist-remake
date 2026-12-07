"""Author a ground-level frost cue for the registered native Ice Stone state."""

import argparse
from ast import literal_eval
from io import BytesIO
from pathlib import Path
import json
import os
import runpy
import struct
from tempfile import NamedTemporaryFile, TemporaryDirectory
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
M = runpy.run_path(str(ROOT/'assets/maps/spring-native-production-motion-v1/prepare.py'))
ROUTE = runpy.run_path(str(ROOT/'assets/native-client-characters/player-pilot-v1/classics-native-cloth-action-routing-v1/prepare.py'))
CODEC, READER = (M[key] for key in ('CODEC','READER'))
digest = M['hash_bytes']
PREFIX = 'QQTang-Local/runtime/client-patched/'
ARCHIVE = M['SOURCE']/'QQTang-Local-v1.3.4.zip'
EFFECT = 'effect/Stone_Ice.eff'
ART = ROOT/'assets/native-client-effects/spring-native-elemental-totem-casts-v1/magic0132.img'
ART_PATH = 'object/magic/magic0132.img'
SCENE_STONE = ROOT/'assets/maps/exploration/pieces/16202-frosted-stone-pillar.png'
PIN = HERE/'source-registration.json'
SOURCE_WINDOWS = {
    'classRegistration': (0x61A0FA, 16),
    'effectInitializer': (0x61A203, 32),
    'stateUpdate': (0x61A223, 51),
    'stateRender': (0x61A2CF, 67),
    'stateEntry': (0x61A328, 36),
}
TRACK = (132, ('magic132',0,100,1), (0,), (0,), 1, (0,0))
KEYS = (
    (0, ((0,11,0), (0.44,0.24), 0, (176,220,255), 0.55)),
    (330, ((0,13,0), (0.54,0.27), 0, (209,239,255), 0.82)),
    (650, ((0,14,0), (0.60,0.30), 0, (235,249,255), 0.90)),
    (920, ((0,14,0), (0.60,0.30), 0, (192,231,255), 0.64)),
    (1195, ((0,14,0), (0.58,0.28), 0, (172,221,255), 0.10)),
)


def describe(exe):
    if digest(exe) != ROUTE['EXE_SHA']:
        raise ValueError('The client is outside the audited native Ice Stone branch')
    read = ROUTE['pe_reader'](exe)
    if (read(0x7F6C54,12) != b'CMEIceStone\0' or read(0x7F7FA4,21) != EFFECT.encode() + b'\0'
            or struct.unpack('<4I',read(0x7A4EFC,16)) != (0x61A199,0x61A203,0x5C45DD,0x61A2CF)):
        raise ValueError('The registered Ice Stone factory or initializer differs')
    if (read(0x61A20A,5) != struct.pack('<BI',0x68,0x7F7FA4)
            or read(0x61A227,4) != b'\x83\x7f\x0c\x02' or read(0x61A2D2,4) != b'\x83\x7e\x0c\x02'
            or read(0x61A2E6,7) != bytes.fromhex('8d04c514000000')
            or read(0x61A2F5,7) != bytes.fromhex('8d04c514000000')):
        raise ValueError('The fixed path, display state or 40-pixel center alignment differs')
    return {'clientExeSha256':digest(exe), 'mapElementClass':'CMEIceStone','nativePath':EFFECT,
            'factoryClassLiteralAddress':'0x7f6c54','effectPathLiteralAddress':'0x7f7fa4',
            'displayStateValue':2,'displayTileCenter':'(40 * column + 20, 40 * row + 20)',
            'drawOrder':['effect','base map element'],
            'windows':{key:{'address':hex(address),'size':size,'sha256':digest(read(address,size))}
                       for key,(address,size) in SOURCE_WINDOWS.items()}}


def entries(package,index):
    by_name = {x['path'].replace('\\','/').lower():x for x in READER.parse_index(index,len(package))['entries']}
    if EFFECT.lower() in by_name:
        raise ValueError('A packed resource shadows the loose Ice Stone effect')
    return by_name


def capture():
    with ZipFile(ARCHIVE) as zip_file:
        exe = zip_file.read(PREFIX+'Client.exe')
        effect = zip_file.read(PREFIX+'effect/Totem_Ice.eff')
        package = zip_file.read(PREFIX+'data/object.pkg')
        index = zip_file.read(PREFIX+'data/object.idx')
        absent = (PREFIX+EFFECT).lower() not in {name.lower() for name in zip_file.namelist()}
    if not absent:
        raise ValueError('The fixed Ice Stone recipe is present and needs a source review')
    entries(package,index)
    version, tracks, flags = literal_eval(effect.decode('ascii'))
    if (version, tracks[0][0], [key[0] for key in tracks[0][1]], flags) != (9,TRACK,[0,1195],[0,0]):
        raise ValueError('The fixed ice sprite track grammar and cadence differ')
    return {'schemaVersion':1, **describe(exe), 'fixedSourceRecipeAbsent':True,
            'formatReference':{'nativePath':'effect/Totem_Ice.eff','sha256':digest(effect),
                               'version':9,'spriteIntervalMs':100,'referenceEndMs':1195},
            'originalSprite':M['evidence'](ART),'diagnosticStone':M['evidence'](SCENE_STONE)}


def build_effect():
    # Match the game's bracket syntax, tuple fields, ASCII and CRLF style.
    text = ['(9,','[','',f'  [ {TRACK!r},','    [']
    text.extend(f'      {[time,key]!r},' for time,key in KEYS)
    text.extend(('    ]','  ],','','],','[0,0,]',')'))
    payload = '\r\n'.join(text).encode('ascii')
    version, expected, flags = literal_eval(payload.decode('ascii'))
    if version != 9 or expected != [[TRACK,[list(row) for row in KEYS]]] or flags != [0,0]:
        raise ValueError('Authored Ice Stone effect is not a complete v9 recipe')
    return payload


def preview(source):
    raw = M['checked'](source['originalSprite']).read_bytes()
    metadata,_ = CODEC['inspect_native'](raw,metadata_only=True)
    if metadata['frameCount'] != 12 or metadata['declaredCanvas'] != [127,126]:
        raise ValueError('Original ice animation bank has changed')
    with Image.open(M['checked'](source['diagnosticStone'])) as file:
        stone = ImageOps.contain(file.convert('RGBA'),(35,58),Image.Resampling.LANCZOS)
    contact = Image.new('RGB',(640,300),'#253d36')
    labels = ImageDraw.Draw(contact)
    for y, ground in enumerate(('#405954','#77674e')):
        for i, time in enumerate((200,400,650,800,1000)):
            index = time // 100
            frame = metadata['frames'][index]
            image = CODEC['decode_native_frame'](raw,frame)
            left,right = next((a,b) for a,b in zip(KEYS,KEYS[1:]) if a[0]<=time<=b[0])
            weight = (time-left[0])/(right[0]-left[0])

            def interpolate(a,b):
                return a + (b-a) * weight

            scale = tuple(interpolate(a,b) for a,b in zip(left[1][1],right[1][1],strict=True))
            tint = tuple(interpolate(a,b)/255 for a,b in zip(left[1][3],right[1][3],strict=True))
            offset_y = interpolate(left[1][0][1],right[1][0][1])
            opacity = interpolate(left[1][4],right[1][4])
            channels = image.split()
            filtered = tuple(channel.point(lambda value: round(value*amount))
                             for channel,amount in zip(channels,(*tint,opacity),strict=True))
            image = Image.merge('RGBA',filtered)
            size = tuple(max(1,round(n*f)) for n,f in zip(image.size,scale,strict=True))
            image = image.convert('RGBa').resize(size,Image.Resampling.LANCZOS).convert('RGBA')
            field = Image.new('RGBA',(122,108),ground)
            dx,dy = (round(n*f) for n,f in zip(frame['frameOffset'],scale,strict=True))
            field.alpha_composite(image,(61+dx,67+round(offset_y)+dy))
            field.alpha_composite(stone,((122-stone.width)//2,85-stone.height))
            contact.paste(field,(4+i*127,7+y*145))
            labels.text((10+i*127,122+y*145),f'{time:04} ms',fill='#f4e5c4')
            if time == 650 and not 62 <= size[0] <= 76:
                raise ValueError('The ice cue no longer fits within its intended ground footprint')
    return contact


def deliver(source, check):
    payload = build_effect()
    target = M['persist'](HERE/Path(EFFECT).name,payload,check)
    contact = M['persist_png'](HERE/'native-contact.png',preview(source),check)
    M['persist_json'](HERE/'manifest.json',{'schemaVersion':1,'sourceGeometry':M['evidence'](PIN),
                      'effect':{'nativePath':EFFECT,**target},'review':contact,'authoredEndMs':KEYS[-1][0],
                      'nativeRuntimeVerified':False,'userVisualAccepted':False},check)
    return payload


def update_target(destination,payload,mode):
    if destination.is_symlink():
        raise ValueError('An external link uses the native Ice Stone effect path')
    old = destination.read_bytes() if destination.is_file() else None
    if old not in (None,payload):
        raise ValueError('An unrelated effect already occupies the native Ice Stone path')
    if mode == 'apply' and old is None:
        with NamedTemporaryFile(suffix='.eff',prefix='.linghu-',dir=destination.parent,delete=False) as stream:
            stage = Path(stream.name)
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        try:
            os.link(stage,destination)
        finally:
            stage.unlink()
        if destination.read_bytes()!=payload:
            raise ValueError('The live Ice Stone recipe differs after writing')
        return True
    if mode == 'restore' and old == payload:
        destination.unlink()
        return True
    return False


def fixture(payload):
    with TemporaryDirectory(prefix='linghu-ice-stone-') as folder:
        file=Path(folder)/'Stone_Ice.eff'
        expected = [True,False,True,False]
        if [update_target(file,payload,mode) for mode in ('apply','apply','restore','restore')] != expected or file.exists():
            raise ValueError('Ice Stone exact install and restore fixture failed')
        source = b'Existing unrelated fixture file'
        file.write_bytes(source)
        try:
            update_target(file,payload,'apply')
        except ValueError:
            if file.read_bytes()!=source:
                raise ValueError('The installer modified an unrelated effect')
        else:
            raise ValueError('The installer accepted an unrelated effect')
    return {'applied':True,'repeatIdempotent':True,'restoredOriginalAbsence':True,'unrelatedFileRetained':True}


def operate(client,source,payload,mode):
    exe = (client/'Client.exe').read_bytes()
    scope = describe(exe)
    if any(source[key]!=scope[key] for key in scope):
        raise ValueError('The current Ice Stone rendering scope differs')
    package = (client/'data/object.pkg').read_bytes()
    index = (client/'data/object.idx').read_bytes()
    paths = entries(package,index)
    raw,_ = READER.unpack_resource(package,paths[ART_PATH])
    if digest(raw)!=source['originalSprite']['sha256'] or (client/ART_PATH).exists():
        raise ValueError('The project frost art is unavailable or shadowed')
    target = client/EFFECT
    if target.parent.resolve(strict=True).parent != client.resolve(strict=True):
        raise ValueError('The effect directory does not belong to the requested client')
    changed = update_target(target,payload,mode)
    present = target.is_file() and target.read_bytes() == payload
    if mode == 'apply' and not present or mode == 'restore' and present:
        raise ValueError('The native effect does not match the requested state')
    return {'nativePath':EFFECT, 'authoredEffectSha256':digest(payload),'installed':present,'changed':changed,
            'existingFrostGraphicSha256':digest(raw),'clientExeSha256':digest(exe),'nativeRuntimeVerified':False}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture',action='store_true')
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--verify-source',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    parser.add_argument('--client-root',type=Path)
    mode=parser.add_mutually_exclusive_group()
    mode.add_argument('--apply',action='store_const',const='apply',dest='mode')
    mode.add_argument('--restore',action='store_const',const='restore',dest='mode')
    args=parser.parse_args()
    if args.mode and args.client_root is None:
        parser.error('A native installation or restore requires --client-root')
    if args.capture or args.verify_source:
        M['persist_json'](PIN,capture(),args.verify_source)
    source=M['load'](PIN)
    payload=deliver(source,args.check)
    if args.fixture:
        M['persist_json'](HERE/'fixture-receipt.json',fixture(payload),args.check)
    if args.client_root:
        print(json.dumps(operate(args.client_root,source,payload,args.mode or 'verify'),ensure_ascii=False))
    else:
        print('Verified Ice Stone v9 effect, 12 original frost frames and exact state-2 resource route.')


if __name__ == '__main__':
    main()
