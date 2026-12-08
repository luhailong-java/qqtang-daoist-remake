"""Build the original ghost robe and register its narrow native dye windows."""

import argparse
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FITTING = runpy.run_path(str(HERE.parent / 'spring-native-catalog-apparel-held-fits-v2/prepare.py'))
BASE = FITTING['BASE']
IO, WORLD, NATIVE, SHARED = (BASE[key] for key in ('IO','WORLD','CODEC','SHARED'))
DIAO = runpy.run_path(str(ROOT / 'assets/native-client-characters/player-pilot-v1/'
                         'classics-diao-chan-native-locomotion-dye-v1/prepare.py'))
NATIVE_SIGNATURE = DIAO['DYE']['signature']
ITEM_ID, RESOURCE = 432, 13
ACTIONS = {'stand': 4, 'walk': 24}
COLOR_FOLDER = HERE/'ghost-color'
COLOR_RECEIPT = COLOR_FOLDER/'color-build-receipt.json'


def pigment(picture):
    pixels, protected = [], 0
    for red, green, blue, opacity in picture.get_flattened_data():
        # Only the charcoal textile takes dye. The ruby collar, gold
        # embroidery and jade closure stay lit in their original colors.
        selected = max(red,green,blue) - min(red,green,blue) <= 19 and max(red,green,blue) <= 170
        if selected and opacity >= 8:
            level = round(.2126*red + .7152*green + .0722*blue)
            pixels.append((level,level,level,opacity))
        else:
            pixels.append((0,0,0,0))
            protected += opacity >= 32
    matte = Image.new('RGBA', picture.size)
    matte.putdata(pixels)
    return matte, protected


def encode(raw, donor, item_id, action):
    metadata, aliases, framing = NATIVE_SIGNATURE(raw)
    color, _, _ = NATIVE_SIGNATURE(donor)
    count = ACTIONS[action]
    for info in (metadata,color):
        if (info['declaredCanvas'],info['directions'],info['frameCount'],info['trailingByteLength']) != (
                [100,100],4,count,0) or any(f['empty'] or f['pixelMode'] != 3 for f in info['frames']):
            raise ValueError(f'{item_id}/{action}: existing dye route needs a distinct format')
    mats, excluded, old = [], [], []
    for dye, normal in zip(metadata['frames'],color['frames'],strict=True):
        matte, reserved = pigment(NATIVE['decode_native_frame'](donor,normal))
        mats.append(DIAO['GZ']['at_coordinates'](matte,normal,dye))
        old.append(NATIVE['decode_native_frame'](raw,dye))
        excluded.append(reserved)
    allowed = [DIAO['support'](mat) for mat in mats]
    painted, deltas, mirrors = DIAO['encode_masks'](mats,old,aliases,count//4)
    payload, _, decoded = NATIVE['replace_frames'](raw,painted)
    _, new_aliases, new_framing = NATIVE_SIGNATURE(payload)
    if (len(payload),new_aliases,new_framing) != (len(raw),aliases,framing):
        raise ValueError(f'{item_id}/{action}: dye framing or alias class changed')
    proof = []
    for (desc,image), normal in zip(decoded,color['frames'],strict=True):
        index = desc['index']
        extent = DIAO['GZ']['area'](image)
        outside = ImageChops.subtract(DIAO['support'](image),allowed[index]).histogram()[255]
        chroma = max((max(px[:3])-min(px[:3]) for px in image.get_flattened_data() if px[3]>=8),default=0)
        if (extent < 3 or outside or chroma > 8
            or NATIVE['encode_pixels'](image,3) == NATIVE['encode_pixels'](old[index],3)):
            raise ValueError(f'{item_id}/{action}/{index}: dye support {extent}, overflow {outside}, chroma {chroma}')
        proof.append({'index':index,'dyeOffset':desc['frameOffset'],'colorOffset':normal['frameOffset'],
                      'dyeWindow':[desc['width'],desc['height']],'colorWindow':[normal['width'],normal['height']],
                      'oldAreaA32':DIAO['GZ']['area'](old[index]),'dyeAreaA32':extent,'protectedColorA32':excluded[index],
                      'outsideMaterialA8':outside,'maxChroma':chroma,'alias':aliases[index],'phaseTone':deltas[aliases[index]]})
    for right,left in mirrors:
        if ImageOps.mirror(decoded[right][1]).tobytes() != decoded[left][1].tobytes():
            raise ValueError(f'{item_id}/{action}: native dye side mirror changed')
    return payload, metadata, decoded, proof, color


def tint_preview(decoded, donor, color, count):
    cel = Image.new('RGB', (6*100, 4*115+20), '#31463d')
    labels = ImageDraw.Draw(cel)
    stride = count//4
    labels.text((6,4),'Original outfit and example material tint',fill='#fff1c4')
    for desc,dye in decoded:
        index = desc['index']
        direction, phase = divmod(index,stride)
        normal = color['frames'][index]
        pic = NATIVE['decode_native_frame'](donor,normal)
        stage = Image.new('RGBA',(100,100),'#385447')
        stage.alpha_composite(pic,tuple(normal['frameOffset']))
        tinted = ImageOps.colorize(ImageOps.grayscale(dye),'#382267','#78d7df').convert('RGBA')
        tinted.putalpha(dye.getchannel('A').point(lambda a: a*3//4))
        stage.alpha_composite(tinted,tuple(desc['frameOffset']))
        x,y = phase*100,direction*115+20
        cel.paste(stage,(x,y)); labels.text((x+5,y+102),str(index),fill='#fff1c4')
    return cel


def write_color_evidence(path, data, check):
    if path == COLOR_FOLDER/'manifest.json':
        path = COLOR_RECEIPT
    return IO['json_write'](path,data,check)


def build(check, live):
    FITTING['GARMENT']['slot_art'].__globals__['registered'] = FITTING['fitted']
    color_build = BASE['build']
    color_build.__globals__['IO'] = {**IO,'json_write':write_color_evidence}
    _, ghost, originals, items = color_build(check,True,True,None,regions=True,custom=COLOR_FOLDER)
    ghost_manifest = IO['read'](COLOR_RECEIPT)
    contract = IO['read'](WORLD['verified'](ghost_manifest['sourceContract']))
    donors = {i['nativePath']:i for i in items}
    inventory = IO['read'](SHARED['CATALOG'])
    definitions = {row['item_id']:row for row in inventory['items']}
    report = []
    with ZipFile(SHARED['ARCHIVE']) as archive:
        prefix = SHARED['PREFIX']
        packed = {entry['path'].replace('\\','/').casefold() for entry in BASE['READER'].parse_index(
            archive.read(prefix+'data/object.idx'),archive.getinfo(prefix+'data/object.pkg').file_size)['entries']}
        info = definitions[ITEM_ID]
        for action,count in ACTIONS.items():
            normal = f'object/cladorn/cladorn{RESOURCE}_{action}.img'
            path = normal.removesuffix('.img')+'_m.img'
            if ((info['category'],info['resource_id']) != ('cladorn',RESOURCE) or path in packed
                or path not in info['installed_files']):
                raise ValueError(f'{path}: registered loose dye route changed')
            original = archive.read(prefix+path)
            donor_record = {key:donors[normal][key] for key in ('file','sha256')}
            donor = WORLD['verified'](donor_record).read_bytes()
            if live and (live/path).read_bytes() != original:
                raise ValueError(f'{path}: the active dye preimage differs')
            payload, metadata, decoded, evidence, color = encode(original,donor,ITEM_ID,action)
            folder = HERE/str(ITEM_ID)/action
            frames = [{'index':slot['index'],**IO['png_write'](folder/f'{slot["index"]:02}.png',picture,check)}
                      for slot,picture in decoded]
            source = {'nativePath':path,'sourceSha256':IO['digest'](original),'sourceLoose':True,'sourcePacked':False}
            items.append({**source,**IO['write'](folder/Path(path).name,payload,check),'frames':frames})
            originals[path] = original
            contract['items'].append({**source,'metadata':metadata})
            preview = IO['png_write'](folder/'tint-preview.png',tint_preview(decoded,donor,color,count),check)
            report.append({'itemId':ITEM_ID,'nativePath':path,'colorNativePath':normal,'colorDonor':donor_record,
                           'preview':preview,'frames':evidence})
    source = IO['json_write'](HERE/'source-contract.json',contract,check)
    proof = IO['json_write'](HERE/'render-evidence.json',{'originalRobe':ghost,'dyes':report},check)
    manifest = HERE/'manifest.json'
    pinned = IO['json_write'](manifest,{'schemaVersion':1,'purpose':__doc__,'sourceContract':source,
                                        'renderEvidence':proof,'items':items},check)
    print(f'{len(items)} loose clothing resources verified across {len(report)} native dye banks')
    return manifest,pinned,originals,items


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--client-root',type=Path,help='Read and verify the original dye files in the active client.')
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    args = parser.parse_args()
    result = build(args.check,args.client_root)
    if args.fixture:
        WORLD['exercise'](*result,args.check)


if __name__ == '__main__':
    main()
