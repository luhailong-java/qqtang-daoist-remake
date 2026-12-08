"""Assemble the two missing, registered adventure preparation recipes."""

import argparse
from ast import literal_eval
from configparser import ConfigParser
from hashlib import file_digest
from pathlib import Path
import re
import runpy
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import zlib

from PIL import Image, ImageChops, ImageDraw


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SCYTHE = runpy.run_path(str(HERE.parent/'spring-native-scythe-move-route-v1/verify.py'))
FOG = runpy.run_path(str(HERE.parent/'spring-native-fog-stone-ground-mist-v1/prepare.py'))
IO = runpy.run_path(str(ROOT/'assets/maps/spring-native-tutorial-bun-completion-v1/standing/native_frame_codec.py'))
CODEC = IO['NATIVE']
PREFIX, ARCHIVE = (SCYTHE[key] for key in ('PREFIX','ARCHIVE'))
EXE_SHA = '670af4f24b3db6bac030a61d628cedc8e4522468f4ef4cb88a2239ad6b946f74'
ARCHIVE_SHA = 'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7'
PROPERTY_SHA = 'e2d68c6ac6a77e010435a7de4038d3a6bb5be67a504b292157a56b5f3054f8f8'
CONFIG_SHA = 'f22921281661c246b88cbb17e9cfafd0cb295399ed6b69b82628f9f2352a884e'
TARGETS = {
    'effect/xuli2.eff': ('effect/xuli.eff','2c7ea3e29289dc132ec74d019d8e928c250c5e1602adf6fdc5c3a2dfd731670c', (21025,)),
    'effect/zhangyuguangquan1.eff': ('effect/zhangyu_guangquan1.eff',
                                  'b7ca7585e5df6944bf58bfc1625b27a04b62a3dea3a85913eb1dfb1be8820ee3', (21041,21042)),
}
SKILLS = {21025:('xuli2.eff',500,0),21029:('xuli.eff',500,0),
          21041:('zhangyuguangquan1.eff',10000,12),21042:('zhangyuguangquan1.eff',5000,0)}
SPRITES = {
    7:('spring-native-forge-bubble-secondary-v1/forge-secondary-live-v1/manifest.json',
       '713e98b224c11dab485794fc90854218073524e9a49266fc5b419b6b437135cb'),
    8:('spring-native-portal-transition-v1/portal-ring-live-v1/manifest.json',
       'ac641d9195dc4fea97e99d35c6d9e68fc0c8fb3e8068c447a2b84dc6b1a1c145'),
    49:('spring-native-adventure-impact-phases-v1/manifest.json',
        '3692561773743f5b1a93415d90a94c84229488b893e88d2ad0be39e3c3ea4d87'),
}


def recipe(raw):
    metadata = literal_eval(raw.decode('ascii'))
    version,tracks,order = metadata
    if (version != 9 or sorted(order) != list(range(len(tracks)))
            or any(head[1][0] != f'magic{head[0]}' or head[1][2] <= 0
                   or sorted({row[0] for row in keys}) != [row[0] for row in keys]
                   for head,keys in tracks)):
        raise ValueError('Unexpected preparation effect descriptor')
    return metadata


def registration():
    with ARCHIVE.open('rb') as game_archive:
        if file_digest(game_archive,'sha256').hexdigest() != ARCHIVE_SHA:
            raise ValueError('The fixed game archive changed')
    with ZipFile(ARCHIVE) as archive:
        config_raw = archive.read(PREFIX+SCYTHE['CONFIG'])
        props_raw = archive.read(PREFIX+SCYTHE['PROP'])
        if (IO['digest'](config_raw),IO['digest'](props_raw)) != (CONFIG_SHA,PROPERTY_SHA):
            raise ValueError('The pinned preparation property table changed')
        config = ConfigParser(interpolation=None)
        config.read_string(config_raw.decode('gbk'))
        root = SCYTHE['unpack_props'](props_raw,config.getint('prop','propCfgSize'))
        packed = bytearray(props_raw)
        packed[-1] ^= packed[0]
        for i in range(len(packed)-2,-1,-1):
            packed[i] ^= packed[i+1]
        xml = zlib.decompress(packed)
        fields = []
        for number,(leaf,duration,hint) in SKILLS.items():
            item = root.find(f'ID{number}')
            values = item.find('PrepareState').attrib
            (anim,time,factor,x,y) = (values[key] for key in ('PrepareAnim','PrepareTime','HintFactor','OffsetX','OffsetY'))
            if (anim,int(time),int(factor),int(x),int(y)) != (leaf,duration,hint,10,20):
                raise ValueError(f'Preparation registration changed for {number}')
            block = re.search(rb'<ID'+str(number).encode()+rb'(?=[\s>]).*?</ID'+str(number).encode()+rb'>',xml,re.S)
            prepare = re.search(rb'<PrepareState\b[^>]*>',block[0])
            fields.append({'skillId':number,'nativePath':'effect/'+leaf,'prepareTimeMs':duration,'offsetXY':[10,20],
                           'hintFactor':hint,'prepareByteOffset':block.start()+prepare.start(),
                           'prepareBytesAscii':prepare[0].decode('ascii'),'prepareBytesSha256':IO['digest'](prepare[0])})
        slots = SCYTHE['name_index'](archive.read(PREFIX+'data/object.idx'),
                                     archive.getinfo(PREFIX+'data/object.pkg').file_size)
        names = {name.removeprefix(PREFIX).casefold() for name in archive.namelist() if name.startswith(PREFIX)}
        source, originals = [], {}
        for target,(comparison,sha,consumers) in TARGETS.items():
            variants = {target.casefold(), *(target.removesuffix('.eff')+s+'.eff' for s in ('_right','_up','_left','_down'))}
            if variants.intersection(names) or variants.intersection(slots):
                raise ValueError(f'The registered target or directional family is no longer missing: {target}')
            raw = archive.read(PREFIX+comparison)
            if IO['digest'](raw) != sha:
                raise ValueError(f'Fixed comparison descriptor differs: {comparison}')
            source.append({'nativePath':target,'sourceAbsent':True,'comparisonNativePath':comparison,
                           'comparisonArchiveMember':PREFIX+comparison,'comparisonSha256':sha,
                           'comparisonRecipe':recipe(raw),'registeredSkillIds':consumers})
            originals[comparison] = raw
        if archive.read(PREFIX+'effect/huoqiu_xuli.eff') != originals['effect/zhangyu_guangquan1.eff']:
            raise ValueError('The fixed octopus and fireball charge recipes no longer match')
    return {'schemaVersion':1,'sourceArchiveSha256':ARCHIVE_SHA,'clientExeSha256':EXE_SHA,
            'fixedConfiguration':{SCYTHE['CONFIG']:CONFIG_SHA, SCYTHE['PROP']:PROPERTY_SHA},
            'decodedPropertySha256':IO['digest'](xml),'registeredSkills':fields,'recipes':source,
            'sameFixedOctopusBytes':'effect/huoqiu_xuli.eff'},originals,{
                SCYTHE['PROP']:props_raw,SCYTHE['CONFIG']:config_raw,**originals}


def charge_recipe(original):
    _,tracks,order = recipe(original)
    if [head[0] for head,_ in tracks] != [7,49]:
        raise ValueError('The comparison scythe charge no longer uses the reviewed original art routes')
    opacity_keys = (((0,.19),(80,.55),(210,.91),(370,.74),(500,0.0)),
                    ((0,.08),(120,.46),(245,.82),(390,.64),(500,0.0)))
    authored = []
    for (head,keys),envelope in zip(tracks,opacity_keys,strict=True):
        tone = keys[0][1][:4]
        authored.append([head,[[time,(*tone,opacity)] for time,opacity in envelope]])
    lines = ['(9,','[']
    for head,keys in authored:
        lines.extend((f'  [ {head!r},','    ['))
        lines.extend(f'      {row!r},' for row in keys)
        lines.extend(('    ]','  ],'))
    lines.extend(('],',repr(order),')'))
    payload = '\r\n'.join(lines).encode('ascii')
    if recipe(payload) != (9,authored,order):
        raise ValueError('The new 500 ms charge recipe did not read back')
    return payload


def load_sprites():
    pictures,dependencies = {},{}
    for number,(location,sha) in SPRITES.items():
        manifest = HERE.parent/location
        native = f'object/magic/magic{number:04d}.img'
        item, = [row for row in IO['read'](manifest)['items'] if row['nativePath'] == native]
        raw = (ROOT/item['file']).read_bytes()
        if IO['digest'](raw) != sha or item['sha256'] != sha:
            raise ValueError(f'Combat sprite dependency changed: {native}')
        meta,_ = CODEC['inspect_native'](raw,metadata_only=True)
        pictures[number] = [(slot,CODEC['decode_native_frame'](raw,slot)) for slot in meta['frames']]
        dependencies[number] = {'nativePath':native,'sha256':sha,'artManifest':IO['record'](manifest),
                                'frames':meta['frameCount']}
    return pictures,dependencies


def image_at(pictures, effect, time):
    _,tracks,order = effect
    background = Image.new('RGB',(123,113),'#334b43')
    floor = ImageDraw.Draw(background)
    floor.ellipse((30,82,91,102),fill='#40564c',outline='#526b60')
    for track_index in order:
        head,keys = tracks[track_index]
        if time < keys[0][0] or time > keys[-1][0]:
            continue
        before,after = next((a,b) for a,b in zip(keys,keys[1:]) if a[0] <= time <= b[0])
        portion = (time-before[0])/(after[0]-before[0])
        source,destination = before[1],after[1]
        alpha = source[4]*(1-portion)+destination[4]*portion
        scale = tuple(a*(1-portion)+b*portion for a,b in zip(source[1],destination[1],strict=True))
        offset = tuple(a*(1-portion)+b*portion for a,b in zip(source[0][:2],destination[0][:2],strict=True))
        frames = pictures[head[0]]
        index = min(len(frames)-1,(time-keys[0][0])//head[1][2])
        frame,original = frames[index]
        size = tuple(max(1,round(k*s)) for k,s in zip(original.size,scale,strict=True))
        paint = original.convert('RGBa').resize(size,Image.Resampling.LANCZOS)
        glow = Image.merge('RGB',tuple(channel.point(lambda value:round(value*alpha))
                                     for channel in paint.split()[:3]))
        x,y = (round(k*s+d+anchor) for k,s,d,anchor in zip(frame['frameOffset'],scale,offset,(61,80),strict=True))
        panel = Image.new('RGB',background.size)
        panel.paste(glow,(x,y))
        background = ImageChops.add(background,panel)
    return background


def preview(pictures,payloads):
    board = Image.new('RGB',(620,276),'#263b39')
    labels = ImageDraw.Draw(board)
    samples = ((0,120,245,390,500),(0,250,500,750,1000))
    for row,((path,payload),times) in enumerate(zip(payloads.items(),samples,strict=True)):
        labels.text((6,row*135+2),Path(path).name,fill='#f7dfb6')
        descriptor = recipe(payload)
        for column,time in enumerate(times):
            x,y = column*124,row*135+14
            board.paste(image_at(pictures,descriptor,time),(x,y))
            labels.text((x+5,y+114),f'{time} ms',fill='#f7dfb6')
    return board


def fixture(payloads, protected, manifest, check):
    scratch = ROOT/'.artifacts/online-art-20261206'
    update = FOG['update_target']
    with TemporaryDirectory(prefix='prepare-recipes-',dir=scratch) as directory:
        root = Path(directory).resolve()
        if root.parent != scratch.resolve():
            raise ValueError('Preparation fixture escaped the project scratch directory')
        (root/'effect').mkdir()
        (root/'config').mkdir()
        for path,raw in protected.items():
            (root/path).write_bytes(raw)
        if any((root/path).exists() for path in payloads):
            raise ValueError('The preparation fixtures should begin absent')
        for mode,expected in (('apply',True),('apply',False),('restore',True),('restore',False)):
            if any(update(root/path,payload,mode) != expected for path,payload in payloads.items()):
                raise ValueError(f'Preparation fixture did not round-trip: {mode}')
            for path,payload in payloads.items():
                installed = (root/path).read_bytes() if (root/path).is_file() else None
                if installed != (payload if mode=='apply' else None):
                    raise ValueError(f'Preparation fixture byte readback differs: {path}')
        for path,payload in payloads.items():
            target = root/path
            other = b'unrelated fixture recipe; retain byte-for-byte'
            target.write_bytes(other)
            for mode in ('apply','restore'):
                try:
                    update(target,payload,mode)
                except ValueError:
                    if target.read_bytes() != other:
                        raise ValueError(f'Foreign fixture bytes changed: {path}') from None
                else:
                    raise ValueError(f'Unrelated fixture recipe was accepted: {path}')
        if any((root/path).read_bytes() != raw for path,raw in protected.items()):
            raise ValueError('Fixed native recipes or property settings changed in the fixture')
    IO['json_write'](HERE/'fixture-receipt.json',{'schemaVersion':1,'manifest':IO['record'](manifest),
                     'appliedByteReadback':{path:IO['digest'](payload) for path,payload in payloads.items()},
                     'protectedSourceSha256':{path:IO['digest'](raw) for path,raw in protected.items()},
                     'repeatIdempotent':True,'restoredOriginalAbsence':True,'unrelatedFilesRetained':True,
                     'nativeRuntimeVerified':False},check)


def build(check, run_fixture):
    source,comparators,protected = registration()
    pictures,dependencies = load_sprites()
    evidence = IO['json_write'](HERE/'source-registration.json',source,check)
    payloads = {'effect/xuli2.eff':charge_recipe(comparators['effect/xuli.eff']),
                'effect/zhangyuguangquan1.eff':comparators['effect/zhangyu_guangquan1.eff']}
    entries = []
    for path,raw in payloads.items():
        _,tracks,_ = recipe(raw)
        file = IO['write'](HERE/Path(path).name,raw,check)
        entries.append({'nativePath':path,**file,'sourceSha256':None,'sourceAbsent':True,
                        'construction':'original 500 ms preparation assembly' if path.endswith('/xuli2.eff')
                                        else 'byte-identical alias of the fixed underscored recipe',
                        'requires':[dependencies[number] for number in dict.fromkeys(head[0] for head,_ in tracks)],
                        'keyTimesMs':[[key[0] for key in keys] for _,keys in tracks]})
    review = IO['png_write'](HERE/'static-timeline-preview.png',preview(pictures,payloads),check)
    manifest = HERE/'manifest.json'
    IO['json_write'](manifest,{'schemaVersion':1,'purpose':__doc__,'clientExeSha256':EXE_SHA,
                     'sourceRegistration':evidence,'staticTimelinePreview':review,'items':entries,
                     'nativeRuntimeVerified':False},check)
    if run_fixture:
        fixture(payloads,protected,manifest,check)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    args = parser.parse_args()
    build(args.check,args.fixture)
    print('2 previously missing preparation recipes / 3 registered adventure skills')
