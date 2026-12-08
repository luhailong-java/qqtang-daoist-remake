"""Prepare the original Sun Wukong turning and walking layers for native Role3."""

import argparse
from configparser import RawConfigParser
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageOps


HERE = Path(__file__).resolve().parent
PILOT = HERE.parent
WALK = runpy.run_path(str(PILOT / 'classics-zhao-yun-native-default-walk-v1/prepare.py'))
ENGINE = runpy.run_path(str(PILOT / 'classics-native-defeats-v1/prepare.py'))
ROOT, SOURCE, IO, NATIVE, READER, FIXTURE, PREFIX = (
    ENGINE[key] for key in ('ROOT', 'SOURCE', 'IO', 'NATIVE', 'READER', 'FIXTURE', 'PREFIX'))
ART = ROOT / 'assets/characters/classics-independent-battle-v1/sun-wukong'
ACTIONS = ('stand', 'walk')
CAMERAS = ('e', 'n', 'w', 's')
PARTS = ('cap', 'hair', 'face', 'cloth', 'npack')
LAYERS = {**dict.fromkeys(PARTS, 10301), 'head': 1, 'body': 1, 'foot': 2}
SHAPES = {
    'hair': (
        ([(71,46),(154,47),(149,91),(125,96),(109,112),(90,126),(72,116)], (71,47,158,127)),
        ([(82,45),(175,45),(178,125),(93,125),(82,108)], (82,45,178,126)),
        ([(101,47),(181,43),(185,116),(168,126),(148,105),(136,92),(101,91)], (100,46,185,127)),
        ([(79,47),(173,47),(172,105),(163,126),(151,114),(147,94),(108,94),(102,117),(89,121),(79,106)],
         (79,47,175,127)),
    ),
    'face': (
        ([(79,94),(109,89),(133,83),(151,82),(162,97),(164,119),(151,129),(119,123),(93,112)], (79,83,165,130)),
        ([(83,75),(172,75),(174,126),(149,129),(111,130),(86,121)], (84,78,175,131)),
        ([(102,82),(129,84),(150,90),(176,101),(169,124),(144,130),(104,128),(99,114)], (98,82,179,131)),
        ([(85,101),(106,91),(150,91),(170,100),(169,116),(150,132),(104,132),(86,116)], (85,91,174,132)),
    ),
    'cloth': (
        ([(99,125),(148,123),(165,149),(164,165),(170,174),(154,203),(163,224),(104,224),(91,206),(96,185),(96,158)],
         (90,124,174,225)),
        ([(99,122),(160,122),(171,141),(177,159),(179,177),(168,211),(170,225),(98,225),(95,208),(93,162)],
         (92,122,181,225)),
        ([(112,122),(162,124),(161,153),(166,170),(165,189),(154,211),(154,225),(100,225),(94,206),(93,174),(101,146)],
         (92,122,168,225)),
        ([(95,125),(158,124),(170,141),(169,162),(169,183),(162,212),(159,225),(98,225),(90,210),(90,173),(104,150)],
         (89,123,172,225)),
    ),
    'npack': (
        ([(59,144),(95,147),(110,167),(104,197),(88,203),(59,189)], (59,144,113,204)),
        ([(65,167),(98,166),(132,180),(130,199),(113,208),(68,209)], (65,166,133,210)),
        ([(150,154),(194,150),(201,165),(202,183),(181,200),(152,199)], (150,150,204,201)),
        ([(147,158),(190,152),(200,178),(189,200),(164,205),(151,194)], (148,151,201,207)),
    ),
}


def cfg(data):
    parser = RawConfigParser()
    parser.read_string(data.decode('gb18030'))
    return parser


def capture(client):
    archive_path = SOURCE / 'QQTang-Local-v1.3.4.zip'
    evidence = IO['read'](PILOT / 'source-evidence.json')
    role, = [record for record in evidence['players'] if record['roleId'] == 3]
    members = {}
    with ZipFile(archive_path) as archive:
        for name in archive.namelist():
            if name.startswith(PREFIX):
                members[name.removeprefix(PREFIX).casefold()] = name
        raw = archive.read(role['archiveMember'])
        data = cfg(raw)
        if IO['digest'](raw) != role['sha256'] or any(
                {part:data.getint(action,part) for part in LAYERS} != LAYERS for action in ACTIONS):
            raise ValueError('Sun Wukong native part registration changed')
        compiled_path = Path(role['archiveMember']).with_suffix('.cfg').as_posix().removeprefix(PREFIX)
        if compiled_path.casefold() in members or client and (client / compiled_path).exists():
            raise ValueError('The fixed Role3 skin lane now has a compiled override')
        depth_path, cfg_path = 'object/player/player_z.ini', 'object/player/player_z.cfg'
        depth = archive.read(PREFIX + depth_path)
        layer_cfg = archive.read(PREFIX + cfg_path)
        order = cfg(depth)
        depths = {action: [sorted(LAYERS, key=lambda part: order.getint(action, f'{part}_z_{direction}'))
                           for direction in WALK['DIRECTIONS']] for action in ACTIONS}
        exe = archive.read(PREFIX + 'Client.exe')
        if client and any((client / file).read_bytes() != data for file, data in (
                (role['archiveMember'].removeprefix(PREFIX), raw), (depth_path, depth), (cfg_path, layer_cfg),
                ('Client.exe', exe))):
            raise ValueError('The designated native client loader or layer registration differs')
    with ZipFile(archive_path) as archive:
        for other in evidence['players']:
            if other['roleId'] == 3:
                continue
            data = cfg(archive.read(other['archiveMember']))
            if any(data.getint(action,part,fallback=0) == LAYERS[part] for action in ACTIONS for part in PARTS):
                raise ValueError(f'The Role3 world layer has another owner: {other["roleId"]}')
    return depths, role, members, {'layerIni': IO['digest'](depth), 'layerCfg': IO['digest'](layer_cfg),
                                  'exe': IO['digest'](exe)}


def atlas():
    return {direction: IO['load_image'](ART / f'{direction}.png') for direction in CAMERAS}


def cutout(image, part, direction):
    polygon, rectangle = SHAPES[part][direction]
    mask = Image.new('L', image.size)
    ImageDraw.Draw(mask).polygon(polygon,fill=255)
    selected = image.copy()
    selected.putalpha(ImageChops.multiply(selected.getchannel('A'),mask))
    return selected.crop(rectangle)


def cap_art(size, direction, phase):
    width,height = size
    scale = 5
    w,h = width*scale,height*scale
    art = Image.new('RGBA',(w,h))
    paint = ImageDraw.Draw(art)
    offsets = (w*.1,w*.68) if direction in (1,3) else (w*.1,)
    for x in offsets:
        portion = w*.25 if len(offsets)==2 else w*.72
        y = h*(.12 + .022*phase + (.035 if direction==1 else 0))
        paint.ellipse((x,y,x+portion,y+h*.67),fill='#8e4b20')
        paint.ellipse((x+portion*.14,y+h*.06,x+portion*.85,y+h*.61),fill='#d08c35')
        paint.arc((x+portion*.18,y+h*.12,x+portion*.81,y+h*.49),165,353,
                  fill='#ffcd6b',width=max(2,round(portion*.13)))
        paint.arc((x+portion*.34,y+h*.19,x+portion*.65,y+h*.42),0,315,
                  fill='#fff0aa',width=max(2,round(portion*.08)))
    result = art.resize(size,Image.Resampling.LANCZOS)
    return ImageOps.mirror(result) if direction == 2 else result


def fitted(art, original, part, phase, source_direction):
    if part == 'cap':
        art = cap_art(original.size, source_direction, phase)
    else:
        alpha = art.getchannel('A').point(lambda value: 255 if value >= 144 else 0)
        bounds = alpha.getbbox()
        if not bounds:
            raise ValueError(f'Original world layer is empty: {part}/{source_direction}')
        cut = art.crop(bounds)
        if part in ('cloth','face','npack') and phase:
            sway = (0, -2.2, 3.6, 0.7, 3.2, -4.0)[phase]
            if source_direction == 2:
                sway = -sway
            if part == 'face':
                sway *= .42
            cut = cut.rotate(sway,Image.Resampling.BICUBIC,expand=True)
            cut = cut.crop(cut.getchannel('A').point(lambda value: 255 if value >= 144 else 0).getbbox())
        art = cut.convert('RGBa').resize(original.size,Image.Resampling.LANCZOS).convert('RGBA')
    art = ImageEnhance.Brightness(art).enhance((1, .982, 1.024, 1.012, .963, 1.045)[phase])
    return WALK['budget_alpha'](art,original)


def build(base, client, check):
    stock, _, entries = ENGINE['indexed'](SOURCE)
    package, index, active = (stock, (SOURCE / 'object.idx').read_bytes(), entries) if base == SOURCE else ENGINE['indexed'](base)
    depths, role, members, loaders = capture(client)
    images = atlas()
    result, contracts, compositing = [], [], {}
    for action in ACTIONS:
        for part in LAYERS:
            path = f'object/{part}/{part}{LAYERS[part]}_{action}.img'
            donor, compressed = READER.unpack_resource(stock, entries[path])
            meta, _ = NATIVE['inspect_native'](donor, metadata_only=True)
            positions = 24 if part == 'npack' or action == 'walk' else 4
            if (meta['frameCount'],meta['directions'],meta['declaredCanvas']) != (positions,4,[100,100]):
                raise ValueError(f'Native layer dimensions changed: {path}')
            frames = meta['frames']
            if part not in PARTS:
                shared, _ = READER.unpack_resource(package, active[path])
                compositing[action,part] = [(slot, NATIVE['decode_native_frame'](shared,slot)) for slot in frames]
                continue
            if path.casefold() in members or client and (client/path).exists() or (
                    READER.unpack_resource(package,active[path]) != (donor,compressed)):
                raise ValueError(f'Original packed role layer is shadowed or differs at {path}')
            use, alias, originals = {}, {}, {}
            for slot in frames:
                i = slot['index']
                key = slot['encodedPixelSha256']
                if key not in alias:
                    direction, phase = divmod(i,6) if positions == 24 else (i,0)
                    image = images[CAMERAS[direction]]
                    crop = image if part == 'cap' else cutout(image,part,direction)
                    raw = NATIVE['decode_native_frame'](donor,slot)
                    originals[key] = fitted(crop,raw,part,phase,direction)
                    alias[key] = i
                use[i] = originals[key]
            output, _, decoded = NATIVE['replace_frames'](donor,use)
            after,_ = NATIVE['inspect_native'](output,metadata_only=True)
            if IO['framing'](output,after['frames']) != IO['framing'](donor,frames):
                raise ValueError(f'Native layer geometry changed at {path}')
            authored_aliases = WALK['GUAN']['alias_groups'](after['frames'])
            if authored_aliases != WALK['GUAN']['alias_groups'](frames):
                raise ValueError(f'Native layer pose aliases changed at {path}: {authored_aliases}')
            compositing[action,part] = decoded
            folder = HERE/action/part
            exported = [{'index':slot['index'],**IO['png_write'](folder/f'{slot["index"]:02}.png',pic,check),
                         'nativeOffset':slot['frameOffset']} for slot,pic in decoded]
            common = {'nativePath':path,'sourceSha256':IO['digest'](donor),'sourcePacked':True,'sourceLoose':False}
            result.append({**common,**IO['write'](folder/Path(path).name,output,check),'frames':exported})
            contracts.append({**common,'sourcePackageEntry':entries[path],'sourceCompressedSha256':compressed,'metadata':meta})
    return write_review(base, check, result, contracts, compositing, depths, role, loaders, package, index)


def write_review(base, check, items, contracts, clips, depths, role, loaders, package, index):
    canvas = Image.new('RGBA',(900,800),'#2b4338')
    label = ImageDraw.Draw(canvas)
    for action in ACTIONS:
        for direction in range(4):
            for phase in range(6 if action == 'walk' else 1):
                tile = Image.new('RGBA',(100,100))
                for part in depths[action][direction]:
                    bank = clips[action,part]
                    i = direction if len(bank) == 4 else direction*6+phase
                    slot, image = bank[i]
                    tile.alpha_composite(image, tuple(slot['frameOffset']))
                if action == 'stand':
                    x,y = direction*150,0
                else:
                    x,y = phase*150,160+direction*150
                canvas.alpha_composite(tile.resize((144,144),Image.Resampling.NEAREST),(x,y))
                label.text((x+4,y+123),f'{action} {CAMERAS[direction]} {phase}',fill='#e9d8ba')
    review = IO['png_write'](HERE/'native-contact.png',canvas,check)
    routing = IO['json_write'](HERE/'routing-evidence.json', {'roleId':3,'partIds':LAYERS,'loaders':loaders,
        'roleDescriptor':role,'originalDirectionalDrawings':[IO['record'](ART/f'{a}.png') for a in CAMERAS],
        'layerOrder':depths,'preview':review},check)
    folder = HERE/('wukong-locomotion-stock-v1' if base == SOURCE else 'wukong-locomotion-overlay-v1')
    raw = {'schemaVersion':1,'sourceArchiveSha256':READER.ARCHIVE_SHA256, 'items':contracts,
           'sourcePackage':{'sha256':IO['digest'](package)},'sourceIndex':{'sha256':IO['digest'](index)}}
    contract = IO['json_write'](folder/'source-contract.json',raw,check)
    manifest = folder/'manifest.json'
    IO['json_write'](manifest,{'schemaVersion':1,'purpose':__doc__,'sourceContract':contract,
                               'routing':routing,'items':items},check)
    return manifest, raw


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    parser.add_argument('--base-data',type=Path,default=SOURCE)
    parser.add_argument('--client-root',type=Path)
    args = parser.parse_args()
    base = args.base_data.resolve(strict=True)
    manifest, contract = build(base,args.client_root,args.check)
    if args.fixture:
        FIXTURE['fixture'](base,manifest,contract,args.check)
    print('Ten native world layers for Role3.')


if __name__ == '__main__':
    main()
