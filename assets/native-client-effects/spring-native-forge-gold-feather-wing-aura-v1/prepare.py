"""Build the fifth forge wing form from the project's full phoenix silhouettes."""

from pathlib import Path
import runpy

from PIL import Image, ImageOps

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PIPE = runpy.run_path(str(HERE.parent/'spring-native-forge-cicada-wing-aura-v1/prepare.py'))
IO,FIT,READER = (PIPE[key] for key in ('IO','FIT','READER'))
MANIFEST = ROOT/'assets/native-client-world/ready-v1/manifest.json'
STANDING = 'object/fpack/fpack18_stand.img'
ALIASES = ((156,157),(176,177))
POSES = {'pair':(4,5,6),'profile':(10,9,8)}
LAYERS = {
    156: ((156,156),'pair',None,(72,46,34)),
    157: ((156,156),'pair',None,(72,46,34)),
    176: ((97,140),'profile',None,(72,46,34)),
    177: ((97,140),'profile',None,(72,46,34)),
}
PHASES = (0,.29,.62,.99,1.38,1.69,1.96,1.71,1.28,.90,.53,.23)
GOLD_TONE = ('#4d2924','#e49a46','#fff9d6')


def alias_sources():
    pack,_,entries = FIT['package'](FIT['ORIGINAL'])
    lookup = {PIPE['NORMALIZE'](row['path']):row for row in entries}
    proof = []
    for pair in ALIASES:
        paths = [f'object/magic/magic{i:04d}.img' for i in pair]
        first,second = (READER.unpack_resource(pack,lookup[path])[0] for path in paths)
        if first!=second:
            raise ValueError('The factory variant pair no longer shares identical painted payloads')
        proof.append({'paths':paths,'sharedOriginalPayloadSha256':IO['digest'](first)})
    return proof


def sources(client):
    item, = [row for row in IO['read'](MANIFEST)['items'] if row['nativePath']==STANDING]
    if item['sha256']==item['sourceSha256']:
        raise ValueError('Phoenix equipment must be the project-owned art')
    if client and IO['digest']((client/STANDING).read_bytes())!=item['sha256']:
        raise ValueError('The installed phoenix wing differs from the project receipt')
    aliases = alias_sources()
    ready = {}
    supported = {i for group in POSES.values() for i in group}
    for frame in item['frames']:
        index = frame['index']
        if index not in supported:
            continue
        origin = frame['derivedFrom']['fullRegisteredOwnFrame']
        metadata = frame['derivedFrom']['provenance']
        path = ROOT/origin['file']
        if IO['record'](path)!=origin or IO['record'](ROOT/metadata['file'])!=metadata:
            raise ValueError('Approved full-resolution phoenix art differs from the native adoption receipt')
        with Image.open(path) as file:
            if file.mode!='RGBA':
                raise ValueError('Expected true transparent phoenix material')
            alpha = file.getchannel('A')
            crop = alpha.point(lambda a:255 if a>=32 else 0).getbbox()
            original = file.crop(crop)
        ready[index] = (original,{'ownedArt':origin,'provenance':metadata,'cropLTRB':crop,
                                  'adoptedPoseIndex':index,'adoptionManifest':IO['record'](MANIFEST),
                                  'adoptedNativePath':STANDING,'adoptedNativeSha256':item['sha256']})
    if set(ready)!=supported:
        raise ValueError('The project phoenix is missing some required wing poses')
    return ready,aliases


def paint(ident,index,layer,size,assets):
    ready,aliases = assets
    phase = PHASES[index]
    start = int(phase)
    end = min(2,start+1)
    core,records = [],[]
    for step in (start,end):
        original,detail = ready[POSES[layer][step]]
        shaded = ImageOps.colorize(original.convert('L'),GOLD_TONE[0],GOLD_TONE[2],mid=GOLD_TONE[1],
                                   blackpoint=19,whitepoint=234,midpoint=128).convert('RGBA')
        shaded.putalpha(original.getchannel('A'))
        core.append(shaded.convert('RGBa').resize(size,Image.Resampling.LANCZOS))
        records.append(detail)
    pair = next(item for item in aliases if f'object/magic/magic{ident:04d}.img' in item['paths'])
    picture = Image.blend(*core,phase-start).convert('RGBA')
    return picture,{'sourcePoses':records,'phase':phase,'goldTone':GOLD_TONE,'familyPayloadAlias':pair}


if __name__=='__main__':
    PIPE['run']({'mode':5,'directory':HERE,'layers':LAYERS,'sources':sources,'paint':paint,
                 'label':'Original full golden feather light for the fifth native forge wing form'})
    for first,second in ALIASES:
        if (HERE/f'magic{first:04d}.img').read_bytes()!=(HERE/f'magic{second:04d}.img').read_bytes():
            raise ValueError('Authored art did not preserve both factory payload aliases')
