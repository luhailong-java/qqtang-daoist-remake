"""Build pet107/108 with unchanged windows and pinned authored pet111/112 suffixes."""

from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import ImageDraw


HERE = Path(__file__).resolve().parent
LINK = runpy.run_path(str(HERE.parent/'spring-native-pet-growth-jade-frost-tiger-v1/spliced.py'))
AUDIT, WORLD, CODEC, IO, BASE = (LINK[key] for key in ('AUDIT', 'WORLD', 'CODEC', 'IO', 'BASE'))
BGRA, READER, ROOT = (LINK[key] for key in ('BGRA', 'READER', 'ROOT'))
SIBLING_DIRECTORY = 'assets/native-client-world/spring-native-pet-growth-vermilion-fox-v1'
PINS = {
    (107,'stand'): (111,205416,230224,'2ce138c4048c6b702beff6b7dfddc8ca316385304ab49bc51218a6b33e81baf4'),
    (107,'walk'): (111,204248,230224,'342840d9f9be055ded958639f04a138e6a0be8138bd73d3548558376f19dfe09'),
    (108,'stand'): (112,579804,700700,'0d99e491b1cd550e219593d5cc7dc7e253768d9001e49404e6cbae280215c21b'),
    (108,'walk'): (112,573556,700700,'662ec67125df5f793bf75a129a77a9cd64092f6426b95abc8764b11d89c25786'),
}


def bounds(points):
    xs, ys = zip(*points, strict=True)
    return min(xs), min(ys), max(xs)+1, max(ys)+1


def islands(points):
    points = set(points)
    objects = []
    while points:
        group = [points.pop()]
        for x,y in group:
            for dx in (-1,0,1):
                for dy in (-1,0,1):
                    node = (x+dx,y+dy)
                    if node in points:
                        points.remove(node)
                        group.append(node)
        if len(group) >= 7:
            objects.append((len(group),bounds(group)))
    return sorted(objects,reverse=True)


def windows(cel):
    raw = cel.get_flattened_data()
    w = cel.width
    solids = ((i%w,i//w) for i,(r,g,b,a) in enumerate(raw) if a >= 20 and r+g+b > 10)
    separated = islands(solids)
    dark = [(i%w,i//w) for i,pixel in enumerate(raw) if pixel == (0,0,0,77)]
    if not dark or len(separated) < 2 or separated[0][0] < 250:
        raise ValueError('Cannot recover the native porpoise, ground shadow and bubbles')
    body = separated[0][1]
    bubbles = [area for _,area in separated[1:]]
    shadow = bounds(dark)
    if body[1] >= shadow[1] or any(r-x>15 or b-y>15 for x,y,r,b in bubbles):
        raise ValueError('Unexpected architecture in the native body or bubble windows')
    return body,shadow,bubbles


def render(art, cel, bounds_for_cel):
    body, shadow, bubbles = bounds_for_cel
    image = BGRA['project'](art, cel, body, shadow)
    pen = ImageDraw.Draw(image)
    for x,y,rx,by in bubbles:
        pen.ellipse((x,y,rx-1,by-1), fill=(96,174,163,64), outline=(169,224,199,135))
        if rx-x>=5 and by-y>=4:
            pen.point((x+1,y+1), fill=(246,239,201,204))
    return image


def render_prefix(folder, model, action, prefix, paint, check):
    metadata,_ = CODEC['inspect_native'](prefix, metadata_only=True)
    frames = [CODEC['decode_native_frame'](prefix,f) for f in metadata['frames']]
    geometry = [windows(frame) for frame in frames]
    locations = {(frame.size, frame.tobytes()): position for frame,position in zip(frames,geometry,strict=True)}
    globals_ = BGRA['bank'].__globals__
    previous_windows, previous_project = globals_['windows'], globals_['project']
    globals_['windows'] = lambda cel,_shadow: locations[(cel.size,cel.tobytes())][:2]
    globals_['project'] = lambda art,cel,_body,_shadow: render(art,cel,locations[(cel.size,cel.tobytes())])
    try:
        path, data, row, _, details = LINK['draw_bank'](folder,model,action,prefix,paint,check)
    finally:
        globals_['windows'],globals_['project'] = previous_windows,previous_project
    for frame, (_, _, bubbles) in zip(details['frames'],geometry,strict=True):
        frame['sourceBubbleWindows'] = bubbles
    return path,data,row,details['frames']


def assemble(folder, archive, model, action, pin, paint, check):
    sibling, offset, length, verified_sha = pin
    name = f'object/pet/pet{model}_{action}.img'
    companion = f'object/pet/pet{sibling}_{action}.img'
    stock = archive.read(AUDIT['PREFIX']+name)
    stock_companion = archive.read(AUDIT['PREFIX']+companion)
    sibling_file = f'{SIBLING_DIRECTORY}/{sibling}/{action}/pet{sibling}_{action}.img'
    authored_companion = (ROOT/sibling_file).read_bytes()
    metadata,_ = READER.inspect_dimg(stock, reference_only_version65537_suffix=True, metadata_only=True)
    if (len(stock) != length or len(stock_companion) != length or len(authored_companion) != length
            or IO['digest'](authored_companion) != verified_sha or metadata['parsedByteLength'] != offset
            or stock[offset:] != stock_companion[offset:] or stock[offset:] == authored_companion[offset:]):
        raise ValueError(f'Fixed companion or source suffix differs for {name}')

    path,prefix,row,geometry = render_prefix(folder,model,action,stock[:offset],paint,check)
    tail = authored_companion[offset:]
    candidate = prefix+tail
    result,_ = READER.inspect_dimg(candidate,reference_only_version65537_suffix=True,metadata_only=True)
    if (len(prefix) != offset or len(candidate) != length or result['parsedByteLength'] != offset
            or result['trailingByteLength'] != metadata['trailingByteLength'] or candidate[offset:] != tail):
        raise ValueError(f'Composed porpoise does not retain the fixed length and reconstructed tail for {name}')
    verified_companion = {'nativePath':companion, 'file':sibling_file, 'sha256':verified_sha}
    src = {'nativePath':name, 'sourceSha256':IO['digest'](stock),
           'sourcePacked':False, 'sourceLoose':True, 'metadata':metadata}
    item = {**row,**IO['write'](path,candidate,check),'sourceSha256':src['sourceSha256'],
            'legacyPetSibling':verified_companion}
    art = {'nativePath': name, 'sourceSpliceOffset':offset, 'sourceByteLength':length,
           'authoredByteLength':len(candidate), 'stockLinkedSuffixSha256':IO['digest'](stock[offset:]),
           'replacementSuffixSha256':IO['digest'](tail), 'replacementDeclaredPrefixSha256':IO['digest'](prefix),
           'linkedSibling':verified_companion, 'geometry':geometry}
    return item,src,art


def build(folder, paint, refs, check):
    items, source, evidence = [], [], []
    with ZipFile(WORLD['SHARED']['ARCHIVE']) as archive:
        levels = AUDIT['levels'](AUDIT['audited_inputs'](archive)['config/PetCfg.ini'])
        route = levels[25904]
        if route != {1:100,4:107,7:108}:
            raise ValueError('The fixed Pet25904 stages changed')
        for (model,action),pin in PINS.items():
            row, contract, art = assemble(folder,archive,model,action,pin,paint,check)
            items.append(row)
            source.append(contract)
            evidence.append(art)
    stock = IO['read'](ROOT/'references/qqtang-item-data/catalog.json')
    proof = IO['json_write'](folder/'art-evidence.json',{'schemaVersion':1,'petType':25904,'levels':route,
        'fixedConfiguration':AUDIT['PINS'],'artReferences':{k:IO['record'](ROOT/v) for k,v in refs.items()},
        'resources':evidence,'nativeRuntimeVerified':False},check)
    contract = IO['json_write'](folder/'source-contract.json',{'schemaVersion':1,
        'sourceArchiveSha256':stock['sourceArchiveSha256'],'items':source},check)
    manifest=IO['json_write'](folder/'manifest.json',{'schemaVersion':1,'purpose':'Jade Current Porpoise',
        'sourceContract':contract,'artEvidence':proof,'items':items},check)
    print(f"Jade Current Porpoise: 4 full-length banks, 96 declared positions; manifest {manifest['sha256']}")
