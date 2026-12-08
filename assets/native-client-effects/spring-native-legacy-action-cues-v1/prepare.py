"""Install twelve original active combat effects in their fixed native frame windows."""

import argparse
from ast import literal_eval
from collections import Counter
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageFilter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CUE = runpy.run_path(str(HERE.parent/'spring-native-consumable-cues-v1/prepare.py'))
LIGHTNING = runpy.run_path(str(HERE.parent/'spring-native-ground-lightning-v1/prepare.py'))
FIT, IO, CODEC, READER = (CUE[key] for key in ('FIT','IO','CODEC','READER'))
PIN = ROOT/'.artifacts/online-art-20261206/native-live-ui-and-combat-action-gaps-9918.json'
PIN_COPY = HERE/'route-contract.json'
# Frame count, peak phase index, and the color used for very faint diffuse light.
CLIPS = {
    1:(13,5,(222,65,40)), 5:(11,4,(246,140,42)), 6:(8,3,(227,98,43)), 9:(4,1,(243,107,40)),
    12:(17,7,(166,162,150)), 18:(25,11,(168,204,221)), 19:(1,0,(197,40,45)), 22:(1,0,(211,54,48)),
    23:(1,0,(235,93,115)), 25:(12,6,(251,191,69)), 26:(6,2,(47,132,218)), 27:(4,1,(255,189,69)),
}
SHEETS = {'a':(1,5,6,9), 'b':(12,18,19,22), 'c':(23,25,26,27)}
GUTTERS = {'a':(0,362,700,1027,1448)}
ARCHIVE_SHA = 'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7'


def verified(record):
    path = ROOT/record['file']
    if IO['record'](path) != record:
        raise ValueError(f'Art or readback is no longer byte-identical: {path}')
    return path


def selected_routes(check):
    if check or not PIN.is_file():
        return IO['read'](PIN_COPY)
    evidence = IO['read'](PIN)
    readback = verified(evidence['staticReadback'])
    snapshot = IO['read'](readback)
    installed = {row['nativePath'].casefold() for row in snapshot['resources']}
    wanted = {f'object/magic/magic{number:04}.img' for number in CLIPS}
    records = [row for row in evidence['legacyPositiveMagicTracks'] if row['nativePath'] in wanted]
    if ({row['nativePath'] for row in records} != wanted or wanted.intersection(installed)
            or evidence['pinnedArchiveSha256'] != ARCHIVE_SHA or snapshot['nativeResources'] != 9918):
        raise ValueError('Combat scope has changed in the selected 9918 readback')
    result = {'schemaVersion':1,'baseline':IO['record'](PIN),'staticReadback':evidence['staticReadback'],
              'fixedArchiveSha256':ARCHIVE_SHA,'selected':records}
    IO['json_write'](PIN_COPY,result,check)
    return result


def read_atlases(check):
    art, provenance = {}, {}
    for sheet, ids in SHEETS.items():
        generation = HERE/f'atlas-{sheet}.generation.json'
        receipt = IO['read'](generation)
        if (receipt['provider'] != 'built-in image_gen' or not receipt['transparentBackgroundRequested']
                or [row['imageId'] for row in receipt['actualInputs']] != list(ids)):
            raise ValueError(f'Master {sheet} lacks the actual per-effect project references')
        master = verified(receipt['localMaster'])
        with Image.open(master) as atlas:
            if atlas.mode != 'RGBA':
                raise ValueError(f'Master {sheet} needs transparent painted sprites')
            low,high = atlas.getchannel('A').getextrema()
            if low != 0 or high < 245:
                raise ValueError(f'Master {sheet} needs transparent painted sprites')
            cuts = GUTTERS.get(sheet) or tuple(round(atlas.height*i/4) for i in range(5))
            if cuts[-1] != atlas.height:
                raise ValueError(f'Master {sheet} crop geometry changed')
            for row, number in enumerate(ids):
                reference = receipt['actualInputs'][row]
                verified(reference['source'])
                art[number], poses = [], []
                for col in range(3):
                    left,right = round(atlas.width*col/3),round(atlas.width*(col+1)/3)
                    top,bottom = cuts[row:row+2]
                    tile = atlas.crop((left,top,right,bottom))
                    alpha = tile.getchannel('A')
                    box = alpha.point(lambda value: 255 if value>=76 else 0).getbbox()
                    if box is None or min(box[0],box[1],tile.width-box[2],tile.height-box[3]) < 3:
                        raise ValueError(f'{number}/{col}: Painted cell crosses its atlas gutter')
                    x0,y0,x1,y1 = box
                    crop = (x0-3,y0-3,x1+3,y1+3)
                    painted = tile.crop(crop)
                    painted.putalpha(painted.getchannel('A').point(
                        lambda value: min(255,max(0,round((value-15)*255/235)))))
                    art[number].append(painted)
                    path = HERE/f'{number:04d}'/f'pose-{col}.png'
                    poses.append({'atlasWindow':[left+crop[0],top+crop[1],left+crop[2],top+crop[3]],
                                  **IO['png_write'](path,painted,check)})
                provenance[number] = {'referenceActuallySubmitted':reference['source'],
                                      'master':receipt['localMaster'],
                                      'generation':IO['record'](generation),'poses':poses}
    return art,provenance


def descriptor_evidence(archive, number, consumers):
    expected = {}
    for row in consumers:
        expected.setdefault(row['effect'],[]).append(row)
    output = []
    for path, bindings in expected.items():
        member = CUE['ARCHIVE_ROOT']+path
        raw = archive.read(member)
        version,tracks,order = literal_eval(raw.decode('ascii'))
        selected = [index for index,(track,_) in enumerate(tracks)
                    if track[0] == number and track[1][0] == f'magic{number}']
        if version != 9 or selected != [row['trackIndex'] for row in bindings]:
            raise ValueError(f'{path}: Original effect-track numbering changed')
        for row in bindings:
            track,keys = tracks[row['trackIndex']]
            if IO['digest'](raw) != row['effectSha256'] or [key[0] for key in keys] != row['keyTimesMs']:
                raise ValueError(f'{path}: Original effect hash or timeline changed')
            output.append({**row,'archiveMember':member,'descriptorVersion':version,'sourceTrack':track,
                           'keys':keys,'drawingOrder':order})
    return output


def phase_progress(number, index):
    count, peak, _ = CLIPS[number]
    if count == 1:
        return 1.
    if number == 25:
        # The stars orbit above the head while their brightness remains present throughout the loop.
        return (0,.34,.69,1,1.32,1.64,2,1.64,1.32,1,.69,.34)[index]
    if index <= peak:
        return index/max(1,peak)
    return 1+(index-peak)/(count-1-peak)


def authored_pose(poses, phase, size):
    first = int(phase)
    a = poses[first].convert('RGBa').resize(size,Image.Resampling.LANCZOS)
    portion = phase-first
    if portion:
        b = poses[first+1].convert('RGBa').resize(size,Image.Resampling.LANCZOS)
        a = Image.blend(a,b,portion)
    return a.convert('RGBA')


def painted_distance(signal):
    """Keep faint pixels near painted contours when several alpha scores are tied."""
    width,height = signal.size
    pixels = signal.tobytes()
    threshold = min(76,max(1,max(pixels)//2))
    distance = [0 if value>=threshold else 3*(width+height) for value in pixels]
    for reverse in (False,True):
        rows = range(height-1,-1,-1) if reverse else range(height)
        columns = range(width-1,-1,-1) if reverse else range(width)
        direction = 1 if reverse else -1
        for y in rows:
            nearby = y+direction
            for x in columns:
                index = y*width+x
                previous = x+direction
                if 0 <= previous < width:
                    distance[index] = min(distance[index],distance[y*width+previous]+3)
                if 0 <= nearby < height:
                    distance[index] = min(distance[index],distance[nearby*width+x]+3)
                    for side in (x-1,x+1):
                        if 0 <= side < width:
                            distance[index] = min(distance[index],distance[nearby*width+side]+4)
    return [1/(1+value) for value in distance]


def register(number, index, poses, original):
    alpha = original.getchannel('A')
    visible, core = FIT['coverage'](alpha)
    phase = phase_progress(number,index)
    target = core['box'] or visible['box'] or alpha.getbbox()
    if not target:
        raise ValueError(f'{number}/{index}: The original frame has no visible window')
    left,top,right,bottom = target
    art = authored_pose(poses,phase,(right-left,bottom-top))
    canvas = Image.new('RGBA',original.size)
    canvas.paste(art,(left,top))
    signal = canvas.getchannel('A')
    narrow = signal.filter(ImageFilter.GaussianBlur(.65))
    soft = signal.filter(ImageFilter.GaussianBlur(max(.85,min(original.size)*.037)))
    colors = list(canvas.get_flattened_data())
    falloff = painted_distance(signal)
    sharp = [(a*.82+edge*.16+(r*.25+g*.55+b*.20)*a*.02/255+distance)
             for (r,g,b,a),edge,distance in zip(colors,narrow.tobytes(),falloff,strict=True)]
    glow = [a*.26+n*.20+h*.54+distance for a,n,h,distance in
            zip(signal.tobytes(),narrow.tobytes(),soft.tobytes(),falloff,strict=True)]
    budget = alpha.histogram()
    output = bytearray(original.width*original.height)
    for box, scores, low, high in ((core['box'],sharp,32,256),(visible['box'],glow,8,32),
                                   (alpha.getbbox(),glow,1,8)):
        levels = [value for value in range(high-1,low-1,-1) for _ in range(budget[value])]
        if levels:
            LIGHTNING['place_opacity'](output,original.width,box,scores,levels)
    diffuse = CLIPS[number][2]
    mixed = []
    for (r,g,b,a),opacity in zip(colors,output,strict=True):
        if not opacity:
            mixed.append((0,0,0,0))
            continue
        blend = min(1,a/210)
        rgb = tuple(round(component*blend+fog*(1-blend)) for component,fog in zip((r,g,b),diffuse,strict=True))
        mixed.append((*rgb,opacity))
    canvas.putdata(mixed)
    return canvas,{'phase':round(phase,5),'artTarget':target,'sourceAlpha':[visible,core]}


def contact_strip(staged, decoded, rows):
    x0 = min(row['frameOffset'][0] for row in rows)
    y0 = min(row['frameOffset'][1] for row in rows)
    x1 = max(row['frameOffset'][0]+row['width'] for row in rows)
    y1 = max(row['frameOffset'][1]+row['height'] for row in rows)
    cell_w,cell_h = max(94,x1-x0+20),y1-y0+21
    columns = min(8,len(rows))
    bands = (len(rows)+columns-1)//columns
    review = Image.new('RGBA',(columns*cell_w,(bands+2)*cell_h),'#26383a')
    labels = ImageDraw.Draw(review)
    for k,row in enumerate(rows):
        x,y = (k%columns)*cell_w,(k//columns)*cell_h
        dx,dy = row['frameOffset']
        review.alpha_composite(decoded[k],(x+10+dx-x0,y+18+dy-y0))
        labels.text((x+7,y+2),f'{k:02d} ({dx},{dy})',fill='#f4deb2')
    for offset,index in enumerate(dict.fromkeys((0,len(rows)-1))):
        for stage,data in enumerate((staged,decoded)):
            x = (stage if columns>1 else 0)*cell_w
            y = (bands+offset+(stage if columns==1 else 0))*cell_h
            dx,dy = rows[index]['frameOffset']
            label = 'pre-encode' if stage==0 else 'readback'
            labels.text((x+7,y+2),f'{index:02d} {label}',fill='#f4deb2')
            review.alpha_composite(data[index],(x+10+dx-x0,y+18+dy-y0))
    return review.convert('RGB')


def build(check):
    snapshot = selected_routes(check)
    art, provenance = read_atlases(check)
    package,index,rows = FIT['package'](CUE['SOURCE'])
    if (IO['digest'](package),IO['digest'](index)) != CUE['SOURCE_SHA']:
        raise ValueError('The fixed object pack or index changed')
    source_entries = {row['path'].replace('\\','/').casefold():row for row in rows}
    aliases = Counter(row['packageOffset'] for row in rows)
    items,contracts,proof = [],[],[]
    with ZipFile(FIT['ARCHIVE']) as archive:
        for source in snapshot['selected']:
            path = source['nativePath']
            number = int(Path(path).stem[5:])
            descriptors = descriptor_evidence(archive,number,source['consumers'])
            row = source_entries[path]
            native,compressed = READER.unpack_resource(package,row)
            metadata,_ = CODEC['inspect_native'](native,metadata_only=True)
            old_rows = metadata['frames']
            if (source['originalSha256'] != IO['digest'](native) or aliases[row['packageOffset']] != 1
                    or metadata['directions'] != 1 or metadata['version'] != 65536 or metadata['trailingByteLength']
                    or len(old_rows) != CLIPS[number][0] or len(old_rows) != source['nonemptyPositions']
                    or any(frame['empty'] or frame['pixelMode'] != 3 for frame in old_rows)):
                raise ValueError(f'{path}: Original package entry or DIMG header changed')
            staged, source_alpha = {}, []
            for frame in old_rows:
                i = frame['index']
                original = CODEC['decode_native_frame'](native,frame)
                staged[i], metrics = register(number,i,art[number],original)
                source_alpha.append(metrics)
            payload, _, frames = CODEC['replace_frames'](native,staged)
            encoded, _ = CODEC['inspect_native'](payload,metadata_only=True)
            if IO['framing'](native,old_rows) != IO['framing'](payload,encoded['frames']) or len(payload) != len(native):
                raise ValueError(f'{path}: Native headers or frame offsets changed')
            folder = HERE/f'{number:04d}'
            decoded, recordings, evidence = {}, [], []
            for (_,image), frame, old, measures in zip(frames,encoded['frames'],old_rows,source_alpha,strict=True):
                i = old['index']
                actual = FIT['coverage'](image.getchannel('A'))
                if actual != measures['sourceAlpha'] or frame['encodedPixelSha256'] == old['encodedPixelSha256']:
                    raise ValueError(f'{path}/{i}: Encoded alpha envelope or painted difference failed')
                if number in (19,22) and image.getpixel((image.width//2,image.height//2))[3] >= 32:
                    raise ValueError(f'{path}/{i}: Core of a hollow warning cue closed')
                decoded[i] = image
                png = IO['png_write'](folder/f'frame-{i:02d}.png',image,check)
                recordings.append({'index':i,**png})
                evidence.append({**measures,'frame':i,'offset':old['frameOffset'],'size':image.size,
                                 'readbackAlpha':actual,'oldPixelSha256':old['encodedPixelSha256'],
                                 'readbackPixelSha256':frame['encodedPixelSha256'],'decoded':png})
            sample = [IO['png_write'](folder/f'pre-encode-{i:02d}.png',staged[i],check)
                      for i in dict.fromkeys((0,len(old_rows)-1))]
            contact = IO['png_write'](folder/'native-contact.png',contact_strip(staged,decoded,old_rows),check)
            common = {'nativePath':path,'sourceSha256':IO['digest'](native),'sourcePacked':True,'sourceLoose':False}
            items.append({**common,**IO['write'](folder/Path(path).name,payload,check),'frames':recordings})
            contracts.append({**common,'sourcePackageEntry':row,'sourceCompressedSha256':compressed,'metadata':metadata})
            proof.append({'imageId':number,'nativePath':path,'generation':provenance[number],
                          'consumerTimelines':descriptors,'frames':evidence,'preEncodeEndpoints':sample,'contact':contact})
    receipt = IO['json_write'](HERE/'render-evidence.json',{'schemaVersion':1,'routeContract':IO['record'](PIN_COPY),
                               'items':proof,'trackDescriptorsChanged':False,'nativeRuntimeVerified':False},check)
    contract = {'schemaVersion':1,'sourceArchiveSha256':ARCHIVE_SHA,'sourcePackage':{'sha256':IO['digest'](package)},
                'sourceIndex':{'sha256':IO['digest'](index)},'items':contracts}
    source = IO['json_write'](HERE/'source-contract.json',contract,check)
    manifest = HERE/'manifest.json'
    IO['json_write'](manifest,{'schemaVersion':1,'purpose':__doc__,'sourceContract':source,'renderEvidence':receipt,
                              'items':items},check)
    return manifest,contract,items


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--check',action='store_true')
    cli.add_argument('--fixture',action='store_true')
    args = cli.parse_args()
    final, pinned, resources = build(args.check)
    if args.fixture:
        FIT['UTIL']['fixture'](CUE['SOURCE'],final,pinned,args.check)
    print(f'{len(resources)} packed combat images / {sum(len(row["frames"]) for row in resources)} frames')
