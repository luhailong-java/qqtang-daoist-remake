"""Mount original ground halos for the two fixed state-7 halo renderers."""

import argparse
from ast import literal_eval
from pathlib import Path
import json
import runpy
import struct
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
ICE = runpy.run_path(str(HERE.parent/'spring-native-ice-stone-ground-frost-v1/prepare.py'))
ROOT, M, CODEC, READER, ROUTE, PREFIX, ARCHIVE, digest = (
    ICE[key] for key in ('ROOT','M','CODEC','READER','ROUTE','PREFIX','ARCHIVE','digest')
)
ASSETS = {
    8: HERE.parent/'spring-native-portal-transition-v1/magic0008.img',
    131: HERE.parent/'spring-native-elemental-totem-casts-v1/magic0131.img',
    133: HERE.parent/'spring-native-elemental-totem-casts-v1/magic0133.img',
}
PIN = HERE/'source-registration.json'
DURATION = 3000
SPECS = {
    'excite': ('CMEHaloExcite','effect/Halo_Excite.eff',0x7F6C18,0x7F7E3C,0x6147C4,131,250,(255,212,152)),
    'compete': ('CMEHaloCompete','effect/Halo_Compete.eff',0x7F7E54,0x7F7E64,0x61492C,133,150,(168,220,255)),
}
WINDOWS = {
    'exciteFactory':(0x6146F4,21), 'exciteInitialize':(0x6147C4,34),
    'competeFactory':(0x61485C,21), 'competeInitialize':(0x61492C,34),
    'sharedDisplay':(0x6144F0,67), 'sharedEvent':(0x614667,110), 'sharedStateExpiry':(0x61444D,90),
}


def describe(exe):
    if digest(exe) != ROUTE['EXE_SHA']:
        raise ValueError('The fixed native halo renderer differs')
    read=ROUTE['pe_reader'](exe)
    registered={}
    for name,(class_name,path,class_va,path_va,init,*_) in SPECS.items():
        for addr,value in ((class_va,class_name),(path_va,path)):
            expected=value.encode('ascii')+b'\0'
            if read(addr,len(expected))!=expected:
                raise ValueError(f'Native halo literal differs: {value}')
        if read(init+7,5)!=struct.pack('<BI',0x68,path_va):
            raise ValueError(f'Native halo initializer no longer loads {path}')
        registered[name]={'class':class_name,'effectPath':path,'initAddress':hex(init)}
    if (read(0x6144F3,4)!=b'\x83\x7e\x3c\x07' or read(0x614507,7)!=bytes.fromhex('8d04c514000000')
            or read(0x614516,7)!=bytes.fromhex('8d04c514000000')
            or read(0x6146C8,7)!=struct.pack('<3BI',0xc7,0x46,0x40,DURATION)
            or read(0x614465,7)!=bytes.fromhex('c7463c06000000')):
        raise ValueError('The halo display state, center geometry or 3,000 ms state timer differs')
    return {'clientExeSha256':digest(exe),'classes':registered,'drawOrigins':'40 * tile coordinate + 20',
            'drawOrder':['effect','base map element'],'displayState':7,'returnState':6,'visualStateDurationMs':DURATION,
            'windows':{key:{'address':hex(addr),'length':n,'sha256':digest(read(addr,n))} for key,(addr,n) in WINDOWS.items()}}


def packed_paths(index,size):
    names={row['path'].replace('\\','/').lower():row for row in READER.parse_index(index,size)['entries']}
    if any(spec[1].lower() in names for spec in SPECS.values()):
        raise ValueError('A packed entry shadows a registered loose halo path')
    return names


def capture():
    with ZipFile(ARCHIVE) as z:
        source=describe(z.read(PREFIX+'Client.exe'))
        packed_paths(z.read(PREFIX+'data/object.idx'),z.getinfo(PREFIX+'data/object.pkg').file_size)
        loose={path.lower() for path in z.namelist()}
        if any((PREFIX+spec[1]).lower() in loose for spec in SPECS.values()):
            raise ValueError('The fixed halo source recipe is present')
        analogs={}
        for ref,resource,interval in (('TransDoor.eff',8,100),('Totem_Flame.eff',131,100),('Totem_Lightning.eff',133,50)):
            raw=z.read(PREFIX+'effect/'+ref)
            version,tracks,_=literal_eval(raw.decode('ascii'))
            if version!=9 or tracks[0][0][0]!=resource or tracks[0][0][1][2]!=interval:
                raise ValueError(f'Fixed v9 transform reference differs in {ref}')
            analogs[ref]={'sha256':digest(raw),'resourceId':resource,'spriteIntervalMs':interval}
    return {'schemaVersion':1,**source,'fixedSourceRecipesAbsent':True,'textureReferences':analogs,
            'originalArt':{str(key):M['evidence'](path) for key,path in ASSETS.items()}}


def tracks(name):
    _,_,_,_,_,resource,interval,tint=SPECS[name]
    ring_id=(8,('magic8',0,100,20),(1,),(0,),1,(0,0))
    burst_id=(resource,(f'magic{resource}',0,interval,1),(1,),(0,),1,(0,0))
    # In-plane tile highlights remain on the ground throughout the native three-second state.
    ring=[(t,((0,3,0),scale,0,tint,opacity)) for t,scale,opacity in (
        (0,(0.24,0.16),0.00),(300,(0.32,0.20),0.47),(1050,(0.30,0.19),0.34),
        (1650,(0.33,0.21),0.50),(2450,(0.31,0.20),0.36),(3000,(0.30,0.19),0.00))]
    burst=[(t,((0,2,0),scale,0,tint,opacity)) for t,scale,opacity in (
        (0,(0.28,0.17),0.00),(350,(0.35,0.21),0.80),(1200,(0.40,0.24),0.88),
        (2100,(0.40,0.24),0.74),(2700,(0.36,0.22),0.30),(3000,(0.34,0.20),0.00))]
    return [(ring_id,ring),(burst_id,burst)]


def serialize(effects):
    lines=['(9,','[','']
    for descriptor,keys in effects:
        lines.extend((f'  [ {descriptor!r},','    ['))
        lines.extend(f'      {[time,key]!r},' for time,key in keys)
        lines.extend(('    ]','  ],',''))
    lines.extend(('],','[0,0,]',')'))
    raw='\r\n'.join(lines).encode('ascii')
    if literal_eval(raw.decode('ascii'))!=(9,[[d,[list(key) for key in keys]] for d,keys in effects],[0,0]):
        raise ValueError('Generated effect does not round-trip the fixed v9 list grammar')
    return raw


def art_bank(source):
    bank={}
    for resource,ref in source['originalArt'].items():
        raw=M['checked'](ref).read_bytes()
        metadata,_=CODEC['inspect_native'](raw,metadata_only=True)
        frames=[(f['frameOffset'],CODEC['decode_native_frame'](raw,f)) for f in metadata['frames']]
        bank[int(resource)]=frames
    if {key:len(v) for key,v in bank.items()}!={8:1,131:12,133:20}:
        raise ValueError('The fixed authored ground halo tile graphics have changed')
    return bank


def paint_track(field,t,track,bank):
    desc,keys=track
    resource=desc[0]
    interval=desc[1][2]
    images=bank[resource]
    offsets,pixels=images[min(t//interval,len(images)-1)]
    (ta,a),(tb,b)=next((a,b) for a,b in zip(keys,keys[1:]) if a[0]<=t<=b[0])
    step=(t-ta)/(tb-ta)
    opacity=a[4]+(b[4]-a[4])*step
    scale=tuple(x+(y-x)*step for x,y in zip(a[1],b[1],strict=True))
    if a[0]!=b[0] or a[3]!=b[3]:
        raise ValueError('Preview requires a stationary anchor and constant tint')
    channels=[channel.point(lambda value:round(value*amount))
              for channel,amount in zip(pixels.split(),(*(rgb/255 for rgb in a[3]),opacity),strict=True)]
    size=tuple(max(1,round(n*f)) for n,f in zip(pixels.size,scale,strict=True))
    if size[0]>55 or size[1]>35:
        raise ValueError('The authored halo exceeds its intended tile footprint')
    dx,dy=(round(n*f) for n,f in zip(offsets,scale,strict=True))
    art=Image.merge('RGBA',channels).convert('RGBa').resize(size,Image.Resampling.LANCZOS).convert('RGBA')
    field.alpha_composite(art,(50+a[0][0]+dx,46+a[0][1]+dy))


def preview(source):
    bank=art_bank(source)
    contact=Image.new('RGB',(742,404),'#24372f')
    text=ImageDraw.Draw(contact)
    times=(0,350,950,1500,2150,2750,3000)
    for row,name in enumerate(SPECS):
        for theme,col in enumerate(('#41554d','#806c4f')):
            for step,time in enumerate(times):
                field=Image.new('RGBA',(100,80),col)
                pen=ImageDraw.Draw(field)
                pen.rectangle((30,26,69,65),outline='#687e70' if theme==0 else '#a29368')
                for track in tracks(name):
                    paint_track(field,time,track,bank)
                x,y=4+step*105,8+row*202+theme*100
                contact.paste(field,(x,y))
                text.text((x+3,y+82),f'{name}  {time:04} ms',fill='#f9eace')
    return contact


def deliver(source,check):
    rendered={}
    for key,(_,path,*_) in SPECS.items():
        raw=serialize(tracks(key))
        rendered[key]=(raw,{'nativePath':path,**M['persist'](HERE/Path(path).name,raw,check)})
    review=M['persist_png'](HERE/'native-contact.png',preview(source),check)
    M['persist_json'](HERE/'manifest.json',{'schemaVersion':1,'sourceGeometry':M['evidence'](PIN),
        'items':[record for _,record in rendered.values()],'preview':review,
        'nativeRuntimeVerified':False,'userVisualAccepted':False},check)
    return rendered


def operate(client,source,name,raw,mode):
    scope=describe((client/'Client.exe').read_bytes())
    if any(scope[key]!=source[key] for key in scope):
        raise ValueError('The actual client halo state route differs')
    pkg=(client/'data/object.pkg').read_bytes()
    lookup=packed_paths((client/'data/object.idx').read_bytes(),len(pkg))
    texture_hashes={}
    for asset in (8,SPECS[name][5]):
        native=f'object/magic/magic{asset:04}.img'
        texture,_=READER.unpack_resource(pkg,lookup[native])
        checksum=digest(texture)
        if checksum!=source['originalArt'][str(asset)]['sha256'] or (client/native).exists():
            raise ValueError(f'Installed project halo texture differs or is shadowed: {native}')
        texture_hashes[native]=checksum
    destination=client/SPECS[name][1]
    if destination.parent.resolve(strict=True).parent != client.resolve(strict=True):
        raise ValueError('The registered effect directory escaped the requested client')
    changed=ICE['update_target'](destination,raw,mode)
    return {'nativePath':SPECS[name][1],'installed':destination.is_file() and destination.read_bytes()==raw,
            'authoredEffectSha256':digest(raw),'changed':changed,'textureHashes':texture_hashes,
            'clientExeSha256':scope['clientExeSha256'],'nativeRuntimeVerified':False}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture',action='store_true')
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--verify-source',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    parser.add_argument('--client-root',type=Path)
    parser.add_argument('--effect',choices=tuple(SPECS))
    mode=parser.add_mutually_exclusive_group()
    mode.add_argument('--apply',action='store_const',const='apply',dest='mode')
    mode.add_argument('--restore',action='store_const',const='restore',dest='mode')
    args=parser.parse_args()
    if args.mode and (args.client_root is None or args.effect is None):
        parser.error('Apply or restore requires --client-root and one exact --effect')
    if args.capture or args.verify_source:
        M['persist_json'](PIN,capture(),args.verify_source)
    source=M['load'](PIN)
    outputs=deliver(source,args.check)
    if args.fixture:
        M['persist_json'](HERE/'fixture-receipt.json',
                          {name:ICE['fixture'](raw) for name,(raw,_) in outputs.items()},args.check)
    if args.client_root:
        names=[args.effect] if args.effect else list(SPECS)
        for name in names:
            print(json.dumps(operate(args.client_root,source,name,outputs[name][0],args.mode or 'verify')))
    else:
        print('Verified two native three-second tile halos, their three original textures and state-7 draw windows.')


if __name__=='__main__':
    main()
