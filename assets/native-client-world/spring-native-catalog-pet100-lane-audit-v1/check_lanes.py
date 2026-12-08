"""Prove independent packed and loose Model 100 image assembly in a temporary fixture."""

import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import runpy
import struct
import zlib

from PIL import ImageChops


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = runpy.run_path(str(HERE.parent/'spring-native-catalog-pets-next-v1/prepare.py'))
IO,CODEC,WORLD,FIRST,AUDIT = (BASE[k] for k in ('IO','CODEC','WORLD','FIRST','AUDIT'))
READER = AUDIT['READER']
ARCHIVE = WORLD['SHARED']['ARCHIVE']
PACKAGE = 'data/object.pkg'
INDEX = 'data/object.idx'
ACTIONS = ('stand','walk')
DIGESTS = {
    ('loose','stand'): 'fa06a0a81c6039468f44dda873b9be1ac05b33134ce0ae7894fbb8e79f9e9b87',
    ('loose','walk'): 'ae880821a09422c39b3f84be863b04a7a2436557fdf0a36999e0ae279969b4bd',
    ('packed','stand'): 'bc894c2167c388d26b7bc12481fe1822127f6d10b9ae1d3274e04f86f82876f7',
    ('packed','walk'): '25f027dfa2ec67c9afce7b86cbdb6fce5cd176416d49ad87a0adb9c7e737144b',
}


def resource(action):
    return f'object/pet/pet100_{action}.img'


def index_keys(index, package):
    rows=READER['parse_index'](index,len(package))['entries']
    return {row['path'].replace(chr(92),'/').lower():row for row in rows}


def read_sources():
    prefix=AUDIT['PREFIX']
    with ZipFile(ARCHIVE) as archive:
        lookup=AUDIT['audited_inputs'](archive)
        levels=AUDIT['levels'](lookup['config/PetCfg.ini'])
        model_levels={p:{level:model for level,model in config.items() if model==100}
                      for p,config in levels.items() if 100 in config.values()}
        package=archive.read(prefix+PACKAGE)
        index=archive.read(prefix+INDEX)
        entries=index_keys(index,package)
        originals={}
        for action in ACTIONS:
            name=resource(action)
            originals['loose',action]=archive.read(prefix+name)
            originals['packed',action]=READER['unpack_resource'](package,entries[name])[0]
        if {key:IO['digest'](value) for key,value in originals.items()}!=DIGESTS:
            raise ValueError('Fixed Model 100 lane payloads differ')
        return package,index,originals,model_levels


def declared(raw):
    m,_=CODEC['inspect_native'](raw,metadata_only=True)
    if (m['frameCount'],m['declaredCanvas'],m['directions'],m['trailingByteLength'])!=(24,[100,100],4,0):
        raise ValueError('Unreviewed model envelope')
    return m,[CODEC['decode_native_frame'](raw,frame) for frame in m['frames']]


def synthetic(raw):
    """An ephemeral RGB inversion exercises exactly the existing alpha pixels."""
    metadata,frames=declared(raw)
    changed={}
    for i,pic in enumerate(frames):
        invert=ImageChops.invert(pic.convert('RGB')).convert('RGBA')
        invert.putalpha(pic.getchannel('A'))
        changed[i]=invert
    binary,_,_=CODEC['replace_frames'](raw,changed)
    return binary


def validate_replacement(key, old, new):
    if IO['digest'](old)!=DIGESTS[key] or old==new:
        raise ValueError('Lane source changed or replacement retained the original')
    old_meta,old_cels=declared(old)
    meta,cels=declared(new)
    if old_meta['version']!=meta['version'] or IO['framing'](old,old_meta['frames'])!=IO['framing'](new,meta['frames']):
        raise ValueError('An action was encoded for another source lane')
    if FIRST['aliases'](old_cels)!=FIRST['aliases'](cels):
        raise ValueError('Independent native repeat positions changed')
    if any(ImageChops.difference(a.getchannel('A'),b.getchannel('A')).getbbox() for a,b in zip(old_cels,cels,strict=True)):
        raise ValueError('Fixture probe did not preserve opacity')


def assemble(package,index,originals,replacements):
    if replacements.keys()!=DIGESTS.keys():
        raise ValueError('Both independent lane pairs are required')
    for lane in DIGESTS:
        validate_replacement(lane,originals[lane],replacements[lane])
    offsets=index_keys(index,package)
    new_index=bytearray(index)
    suffix=[]
    offset=len(package)
    packed_updates={}
    for action in ACTIONS:
        name=resource(action)
        entry=offsets[name]
        if READER['unpack_resource'](package,entry)[0]!=originals['packed',action]:
            raise ValueError('Packed source differs before assembly')
        payload=replacements['packed',action]
        blob=zlib.compress(payload,9)
        pointer=entry['indexOffset']+2+len(entry['path'].encode('gb18030'))+4
        struct.pack_into('<3I',new_index,pointer,offset,len(payload),len(blob))
        suffix.append(blob)
        offset+=len(blob)
        packed_updates[name]=payload
    result_package=package+b''.join(suffix)
    result_index=bytes(new_index)
    indices=index_keys(result_index,result_package)
    if indices.keys()!=offsets.keys() or not result_package.startswith(package):
        raise ValueError('Original package directory or byte prefix changed')
    for name,before in offsets.items():
        if name not in packed_updates and before!=indices[name]:
            raise ValueError(f'Unexpected package entry change: {name}')
    return {PACKAGE:result_package,INDEX:result_index,**{resource(action):replacements['loose',action] for action in ACTIONS}},len(indices)-len(packed_updates)


def fixture(package,index,originals,replacements):
    initial={PACKAGE:package,INDEX:index,**{resource(action):originals['loose',action] for action in ACTIONS}}
    after,unrelated=assemble(package,index,originals,replacements)
    # A malformed plan with the two variants interchanged must fail framing.
    swapped={key:replacements[('packed' if key[0]=='loose' else 'loose',key[1])] for key in replacements}
    try:
        assemble(package,index,originals,swapped)
    except ValueError:
        pass
    else:
        raise ValueError('Lane swap passed fixture validation')
    identities={}
    with TemporaryDirectory(prefix='pet100-lanes-') as folder:
        fixture=Path(folder)
        for name,data in initial.items():
            output=fixture/name
            output.parent.mkdir(parents=True,exist_ok=True)
            output.write_bytes(data)
        for _ in range(2):
            for name,data in after.items():
                (fixture/name).write_bytes(data)
            installed_package=(fixture/PACKAGE).read_bytes()
            installed_index=index_keys((fixture/INDEX).read_bytes(),installed_package)
            for action in ACTIONS:
                name=resource(action)
                readback={
                    'loose':(fixture/name).read_bytes(),
                    'packed':READER['unpack_resource'](installed_package,installed_index[name])[0],
                }
                if readback['loose']==readback['packed']:
                    raise ValueError('Packed and loose readbacks collapsed')
                for lane,raw in readback.items():
                    if raw!=replacements[lane,action]:
                        raise ValueError('Model 100 lane readback differs')
                identities[name]={lane:IO['digest'](raw) for lane,raw in readback.items()}
        for name,data in initial.items():
            (fixture/name).write_bytes(data)
            if (fixture/name).read_bytes()!=data:
                raise ValueError('Model 100 base fixture restore differs')
    return identities,unrelated


def main(check):
    package,index,sources,levels=read_sources()
    probes={lane:synthetic(raw) for lane,raw in sources.items()}
    installed,unrelated=fixture(package,index,sources,probes)
    source_records=[]
    for (lane,action),raw in sources.items():
        info,frames=declared(raw)
        source_records.append({'lane':lane,'action':action,'nativePath':resource(action),'sha256':IO['digest'](raw),
                               'sourceMetadata':info,'nativeRepeats':FIRST['aliases'](frames)})
    icons=IO['read'](ROOT/'assets/native-client-ui/extra-icons-v1/manifest.json')['items']
    same_art=[i['nativePath'] for i in icons if i['nativePath']=='res/uiRes/icon/pet/pet100.img']
    if same_art:
        raise ValueError('Model 100 has newly registered original art. Recheck the conclusion.')
    record={
        'schemaVersion':1,'inputSha256':{PACKAGE:IO['digest'](package),INDEX:IO['digest'](index)},
        'configuration':AUDIT['PINS'],'registeredTypeLevels':levels,'models':source_records,
        'temporaryFixture':{'probeInstalledSha256ByLane':installed,'unrelatedPackedEntriesPreserved':unrelated,
                            'swappedLaneRejected':True,'applyRepeatAndRestoreVerified':True,
                            'probeArtIsSynthetic':True},
        'originalSameModelPaintingsIndexed':same_art,'preparedReleaseArt':False,'nativeRuntimeVerified':False,
    }
    IO['json_write'](HERE/'lane-audit.json',record,check)
    print(f'{len(levels)} level-one types, {len(source_records)} separately pinned banks, {unrelated} unchanged package entries')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    main(parser.parse_args().check)
