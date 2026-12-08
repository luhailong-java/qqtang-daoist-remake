"""Paint a stable jade shoulder accent and register the existing dragon outfit dye slots."""

import argparse
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageDraw


HERE = Path(__file__).resolve().parent
GHOST = runpy.run_path(str(HERE.parent / 'spring-native-cladorn-narrow-dyes-v1/prepare.py'))
IO, WORLD, NATIVE, SHARED = (GHOST[key] for key in ('IO','WORLD','NATIVE','SHARED'))
SIGNATURE = GHOST['NATIVE_SIGNATURE']
BASE = GHOST['BASE']
COLOR_DONORS = HERE.parent / 'spring-native-catalog-additional-garments-motion-v1/manifest.json'
RESOURCE = 'object/cladorn/cladorn5'
ACTIONS = {'stand':4,'walk':24}


def jade_pigment(picture):
    pixels, protected = [], 0
    for red,green,blue,opacity in picture.get_flattened_data():
        if opacity >= 8 and green >= red+4 and green >= blue-5 and red <= green*.96:
            tone = round(.2126*red + .7152*green + .0722*blue)
            pixels.append((tone,tone,tone,opacity))
        else:
            pixels.append((0,0,0,0))
            protected += opacity >= 32
    layer = Image.new('RGBA',picture.size)
    layer.putdata(pixels)
    return layer,protected


def collar(size):
    pane = Image.new('RGBA',(size[0]*6,size[1]*6))
    draw = ImageDraw.Draw(pane)
    wing = ((.13,.16),(.205,.10),(.30,.12),(.393,.205),(.448,.272),(.433,.336),(.379,.392),
            (.304,.378),(.234,.316),(.164,.308))
    for points in (wing,tuple((1-x,y) for x,y in wing)):
        coords = [(round(x*pane.width),round(y*pane.height)) for x,y in points]
        draw.polygon(coords,fill='#568b6c',outline='#375f50',width=4)
        draw.line(coords[1:5],fill='#8eb591',width=5,joint='curve')
        draw.line(coords[2:7],fill='#709d7c',width=4,joint='curve')
    return pane.resize(size,Image.Resampling.LANCZOS)


def tune_walk(donor, original_dye):
    cm, ca, cf = SIGNATURE(donor)
    dm, da, _ = SIGNATURE(original_dye)
    if cm['frameCount'] != 24 or dm['frameCount'] != 24:
        raise ValueError('The original walk contact banks no longer contain 24 cels')
    frames = cm['frames']
    # These six frontal phases still share a single original dye cel.
    group = [i for i,alias in enumerate(da) if alias == da[-1]]
    if group != list(range(18,24)):
        raise ValueError('The registered frontal dye group changed')
    ordered = [NATIVE['decode_native_frame'](donor,desc) for desc in frames]
    window = dm['frames'][group[0]]
    slot_size = (window['width'],window['height'])
    limits = None
    for index in group:
        dye, color = dm['frames'][index], frames[index]
        if (dye['frameOffset'],dye['width'],dye['height']) != (window['frameOffset'],*slot_size):
            raise ValueError('A native shared frame moved between world positions')
        source = GHOST['DIAO']['GZ']['at_coordinates'](ordered[index],color,dye)
        occupancy = source.getchannel('A').point(lambda alpha: 255 if alpha >= 176 else 0)
        limits = occupancy if limits is None else ImageChops.darker(limits,occupancy)
    mark = collar(slot_size)
    mark.putalpha(ImageChops.multiply(mark.getchannel('A'),limits))
    coordinates = []
    for index in group:
        frame = ordered[index]
        old = frame.copy()
        dx,dy = tuple(window_at-color_at for window_at,color_at in zip(
            window['frameOffset'],frames[index]['frameOffset'],strict=True))
        if min(dx,dy) < 0 or dx + mark.width > frame.width or dy + mark.height > frame.height:
            raise ValueError('The new collar window extends outside its native color cel')
        frame.alpha_composite(mark,(dx,dy))
        frame.putalpha(old.getchannel('A'))
        changes = sum(one != two for one,two in zip(frame.get_flattened_data(),old.get_flattened_data(),strict=True))
        coordinates.append({'index':index,'colorOffset':frames[index]['frameOffset'],'localCollar':[dx,dy],
                            'paintedPixels':changes})
    payload,_,decoded = NATIVE['replace_frames'](donor,dict(enumerate(ordered)))
    _,aliases,framing = SIGNATURE(payload)
    if (len(payload),aliases,framing) != (len(donor),ca,cf):
        raise ValueError('A prior native color alias, offset or other geometry changed')
    for desc,image in decoded:
        slot = desc['index']
        old_bytes = NATIVE['decode_native_frame'](donor,frames[slot]).tobytes()
        if (image.tobytes() == old_bytes) != (slot not in group):
            raise ValueError(f'Unexpected alteration outside the shared collar phases: {slot}')
    return payload, cm, decoded, coordinates, GHOST['DIAO']['GZ']['area'](mark)


def emit(original, payload, metadata, decoded, path, folder, check):
    source = {'nativePath':path,'sourceSha256':IO['digest'](original),'sourceLoose':True,'sourcePacked':False}
    slots = [{'index':desc['index'],**IO['png_write'](folder/f'{desc["index"]:02}.png',image,check)}
             for desc,image in decoded]
    return ({**source,**IO['write'](folder/Path(path).name,payload,check),'frames':slots},
            {**source,'metadata':metadata})


def build(check,live):
    GHOST['encode'].__globals__['pigment'] = jade_pigment
    preferences = IO['read'](SHARED['CATALOG'])
    definition = next(entry for entry in preferences['items'] if entry['item_id']==254)
    donors = {x['nativePath']:x for x in IO['read'](COLOR_DONORS)['items']}
    items, sources, originals, art = [],[],{},[]
    with ZipFile(SHARED['ARCHIVE']) as archive:
        prefix = SHARED['PREFIX']
        packed = {entry['path'].replace('\\','/').casefold() for entry in BASE['READER'].parse_index(
            archive.read(prefix+'data/object.idx'),archive.getinfo(prefix+'data/object.pkg').file_size)['entries']}
        for action,count in ACTIONS.items():
            normal = f'{RESOURCE}_{action}.img'
            dye = f'{RESOURCE}_{action}_m.img'
            if (definition['category'],definition['resource_id'])!=('cladorn',5) or any(
                name in packed or name not in definition['installed_files'] for name in (normal,dye)
            ):
                raise ValueError('The native jade item registration no longer matches the fixed route')
            original = archive.read(prefix+dye)
            donor_record = {key:donors[normal][key] for key in ('file','sha256')}
            donor = WORLD['verified'](donor_record).read_bytes()
            if live and ((live/normal).read_bytes()!=donor or (live/dye).read_bytes()!=original):
                raise ValueError(f'The active donor or dye has changed for {action}')
            if action == 'walk':
                changed, meta, frames, coordinates, area = tune_walk(donor,original)
                entry, source = emit(donor,changed,meta,frames,normal,HERE/'color-walk',check)
                items.append(entry); sources.append(source); originals[normal] = donor
                art.append({'nativePath':normal,'originalColorDonor':donor_record,'sharedAreaA32':area,
                            'newCollarInFrontWalk':coordinates})
                donor = changed
                donor_record = {key:entry[key] for key in ('file','sha256')}
            payload, meta, frames, evidence, color = GHOST['encode'](original,donor,254,action)
            if action == 'walk' and min(row['dyeAreaA32'] for row in evidence[18:]) < 18:
                raise ValueError('The six original front frames still lack enough shared jade cloth')
            folder = HERE/'planes'/action
            entry, source = emit(original,payload,meta,frames,dye,folder,check)
            items.append(entry); sources.append(source); originals[dye] = original
            preview = IO['png_write'](folder/'dye-review.png',GHOST['tint_preview'](frames,donor,color,count),check)
            art.append({'nativePath':dye,'colorNativePath':normal,'colorDonor':donor_record,
                        'preview':preview,'frames':evidence})
    source = IO['json_write'](HERE/'source-contract.json',{'schemaVersion':1,
                              'sourceArchiveSha256':preferences['sourceArchiveSha256'],'items':sources},check)
    proof = IO['json_write'](HERE/'render-evidence.json',{'itemId':254,'banks':art},check)
    manifest = HERE/'manifest.json'
    pin = IO['json_write'](manifest,{'schemaVersion':1,'purpose':__doc__,'sourceContract':source,
                                      'renderEvidence':proof,'items':items},check)
    print(f'{len(items)} loose banks verified; shared front dye support {min(row["dyeAreaA32"] for row in evidence[18:])}')
    return manifest,pin,originals,items


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--client-root',type=Path)
    parser.add_argument('--fixture',action='store_true')
    parser.add_argument('--check',action='store_true')
    args = parser.parse_args()
    output = build(args.check,args.client_root)
    if args.fixture:
        WORLD['exercise'](*output,args.check)


if __name__=='__main__':
    main()
