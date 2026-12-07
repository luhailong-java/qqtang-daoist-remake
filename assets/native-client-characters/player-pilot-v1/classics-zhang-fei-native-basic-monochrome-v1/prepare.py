"""Build the six shipped role-16 gray standing and walking companion images."""

import argparse
from pathlib import Path
import runpy
from struct import unpack_from
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageOps

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
GRAY = runpy.run_path(str(HERE.parent/'classics-zhang-fei-monochrome-v1/prepare.py'))
FIT,IO,CODEC,STOCK,GUIDE = (GRAY[k] for k in ('FIT','IO','CODEC','STOCK','GUIDE'))
READER = CODEC['reader']
PREFIX = GRAY['ARCHIVE_PREFIX']
MANIFESTS = {
    'cloth': HERE.parent/'classics-zhang-fei-native-robes-v1/zhang-robes-fixture-v1/manifest.json',
    'cap': HERE.parent/'classics-zhang-fei-native-head-layers-v1/zhang-head-fixture-v1/manifest.json',
    'hair': HERE.parent/'classics-zhang-fei-native-head-layers-v1/zhang-head-fixture-v1/manifest.json',
}
CATEGORIES = {'hair':13,'cap':8,'cloth':22,'face':15,'leg':27}
ACTIONS = {'stand':4,'walk':24}


def read_va(raw):
    # Map a fixed PE virtual address through its disk section and require
    # the entire requested range to be backed by original file bytes.
    headers, = unpack_from('<I',raw,0x3c)
    if raw[headers:headers+4]!=b'PE\0\0':
        raise ValueError('Pinned game binary is not a PE image')
    section_count, = unpack_from('<H',raw,headers+6)
    opt_length, = unpack_from('<H',raw,headers+20)
    if unpack_from('<H',raw,headers+24)[0]!=0x10b:
        raise ValueError('Expected the fixed 32-bit PE archive binary')
    base, = unpack_from('<I',raw,headers+52)
    sections = [unpack_from('<IIII',raw,headers+24+opt_length+i*40+8) for i in range(section_count)]

    def read(address,size):
        rva = address-base
        for _,start,length,offset in sections:
            index = rva-start
            if 0<=index and index+size<=length:
                return raw[offset+index:offset+index+size]
        raise ValueError(f'Unbacked PE address {address:#x}')
    return read


def branch_evidence(client,stock_rows):
    explicit = GRAY['gray_branch'](client,16,11601)
    role_path = explicit['roleIni']
    with ZipFile(FIT['ARCHIVE']) as archive:
        binary = archive.read(PREFIX+'Client.exe')
        config = archive.read(PREFIX+role_path)
        files = {name.casefold() for name in archive.namelist()}
    for action in ACTIONS:
        section = config.decode('gb18030').split(f'[{action}]',1)[1].split('[',1)[0]
        declarations = dict(row.split('=',1) for row in section.splitlines() if '=' in row)
        if any(declarations.get(part)!='11601' for part in CATEGORIES):
            raise ValueError('Archived Role16 action no longer binds all sampled categories')
    read = read_va(binary)
    variant_fmt = read(0x798e54,27).split(b'\0')[0]
    if (read(0x447be9,5)!=b'\x25\x80\x00\x00\x00'
        or int.from_bytes(read(0x447d0e,4),'little')!=0x798e54
        or variant_fmt!=rb'object\%s\%s%d_%s_m.img'):
        raise ValueError('Archive no longer contains the verified 0x80 name selector')
    proof = {}
    for part,category in CATEGORIES.items():
        target_dir, = unpack_from('<I',read(0x4478c9+(category-1)*4,4))
        if read(target_dir,1)!=b'\xb8':
            raise ValueError('Category name instruction changed')
        name, = unpack_from('<I',read(target_dir+1,4))
        switch = read(0x447fce+category-1,1)[0]
        destination, = unpack_from('<I',read(0x447faa+4*switch,4))
        if read(name,16).split(b'\0')[0].decode('ascii')!=part or destination!=0x447cfc:
            raise ValueError('The part does not reach the verified named gray resolver '+part)
        paths = {}
        for action in ACTIONS:
            path = f'object/{part}/{part}11601_{action}_m.img'
            found = path in stock_rows
            loose = (PREFIX+path).casefold() in files or (client and (client/path).exists())
            if bool(loose) or found!=(part in MANIFESTS):
                raise ValueError('Fixed companion path presence or loose state changed '+path)
            paths[action] = {'file':path,'packed':found,'loose':False}
        proof[part] = {'category':category,'categoryNameVA':hex(name),'resolverCaseVA':hex(destination),
                       'companions':paths}
    return {**explicit,'parts':proof,'evidenceBasis':'Pinned PE category-name table, resolver jump table and original package index'}


def monochrome(picture):
    luminance = ImageOps.grayscale(picture)
    return Image.merge('RGBA',(luminance,luminance,luminance,picture.getchannel('A')))


def aliases(frames):
    seen = {}
    return [seen.setdefault((item['width'],item['height'],item['encodedPixelSha256']),item['index'])
            for item in frames]


def anchor_registration(art,color_slot,gray_slot,reference):
    # Place the donor at its own absolute native origin before fitting the
    # companion pixel count. The altered cloth walk windows only clip at the
    # lower leg/side, and the companion offsets remain exactly unchanged.
    ox,oy = color_slot['frameOffset']
    gx,gy = gray_slot['frameOffset']
    width,height = reference.size
    registered = Image.new('RGBA',(width,height))
    registered.alpha_composite(art,(ox-gx,oy-gy))
    # The code base's already-shipped companion pipeline registers the same
    # paint while matching the companion alpha histogram and cleaning specks.
    base = ImageOps.expand(registered,border=2,fill=(0,0,0,0))
    normalized,placement = GUIDE['register'](base,reference)
    normalized = GRAY['suppress_specks'](monochrome(normalized))
    return normalized,{'relativeColorAnchorXY':[ox-gx,oy-gy],'colorOffsetXY':[ox,oy],
                       'companionOffsetXY':[gx,gy],**placement}


def make_contact(rendered,check):
    preview = Image.new('RGB',(864,623),'#263e34')
    pen = ImageDraw.Draw(preview)
    for row,(name,positions) in enumerate(rendered.items()):
        y = row*102
        pen.rectangle((432,y,863,y+100),fill='#e6d9bc')
        pen.text((6,y+6),name,fill='#f4e7c6')
        pen.text((438,y+6),name,fill='#37483f')
        samples = (0,1,2,3) if len(positions)==4 else (0,6,12,18)
        for col,i in enumerate(samples):
            _,sprite = positions[i]
            tile = sprite.resize((sprite.width*2,sprite.height*2),Image.Resampling.NEAREST)
            for x in (0,432):
                preview.paste(tile,(x+col*108+(108-tile.width)//2,y+22+(78-tile.height)//2),tile)
    return IO['png_write'](HERE/'native-contact.png',preview,check)


def rear_faces():
    face_sources = {row['nativePath']:row for row in IO['read'](MANIFESTS['hair'])['items']}
    coverage = {}
    for action in ACTIONS:
        source = face_sources[f'object/face/face11601_{action}.img']
        face = (ROOT/source['file']).read_bytes()
        if IO['digest'](face)!=source['sha256']:
            raise ValueError('Authored face bank differs in grayscale rear cover check')
        meta,_ = CODEC['inspect_native'](face,metadata_only=True)
        indices = (1,) if action=='stand' else tuple(range(6,12))
        for i in indices:
            f = meta['frames'][i]
            original = CODEC['decode_native_frame'](face,f)
            ox,oy = f['frameOffset']
            coverage[action,i] = {(ox+pos%original.width,oy+pos//original.width) for pos,a in
                                  enumerate(original.getchannel('A').get_flattened_data()) if a>=8}
    return coverage


def preserve_rear_cover(picture,offset,face):
    # Keep the gray layer's exact alpha count. Move coverage from the nearest
    # eligible connected contour if anti-alias matching leaves a rear gap.
    ox,oy = offset
    width,height = picture.size
    required = {(x-ox,y-oy) for x,y in face}
    alpha = picture.getchannel('A')
    bounds = alpha.getbbox()
    edits = []
    for x,y in sorted(required):
        weak = alpha.getpixel((x,y))
        if weak>=128:
            continue
        candidates = []
        for sx in range(bounds[0]+1,bounds[2]-1):
            for sy in range(bounds[1]+1,bounds[3]-1):
                point = (sx,sy)
                if point in required or alpha.getpixel(point)<224:
                    continue
                surrounding = sum(alpha.getpixel((sx+dx,sy+dy))>=32
                                  for dx in (-1,0,1) for dy in (-1,0,1)) - 1
                if 4<=surrounding<=7:
                    candidates.append((abs(sx-x)+abs(sy-y),point))
        if not candidates:
            raise ValueError('Gray rear trim has no connected contour donor')
        _,spare = min(candidates)
        bright = alpha.getpixel(spare)
        alpha.putpixel(spare,weak)
        alpha.putpixel((x,y),bright)
        donor = picture.getpixel(spare)
        picture.putpixel((x,y),(*donor[:3],bright))
        edits.append({'restoredPixelXY':[x,y],'relocatedFromXY':spare})
    picture.putalpha(alpha)
    return picture,edits


def cover_readback(rendered,faces):
    # This measures the real painted underlayer. Runtime behavior for absent
    # face companions is recorded independently as a path absence.
    proof = {}
    for (action,i),pixels in faces.items():
        covered = {}
        for part in ('cap','hair'):
            slot,picture = rendered[f'{part} {action}'][i]
            ox,oy = slot['frameOffset']
            alpha = picture.getchannel('A')
            leak = sum(alpha.getpixel((x-ox,y-oy))<128 for x,y in pixels)
            if leak:
                raise ValueError(f'The gray {part} permits painted rear face pixels {action}/{i}: {leak}')
            covered[part] = leak
        proof[f'{action}/{i}'] = covered
    return proof


def build(base_data,client,check):
    stock,_,stock_rows = GRAY['package'](STOCK)
    base,index,base_rows = GRAY['package'](base_data)
    branch = branch_evidence(client,stock_rows)
    faces = rear_faces()
    items,sources,proof,rendered = [],[],[],{}
    for part,manifest in MANIFESTS.items():
        for action,count in ACTIONS.items():
            path = branch['parts'][part]['companions'][action]['file']
            donor_path = path.replace('_m.img','.img')
            donor, = [row for row in IO['read'](manifest)['items'] if row['nativePath']==donor_path]
            art_path = ROOT/donor['file']
            color = art_path.read_bytes()
            if IO['digest'](color)!=donor['sha256']:
                raise ValueError('Color pose bank differs from its installation manifest')
            staged_donor = READER.unpack_resource(base,base_rows[donor_path])[0]
            if base_data.resolve()!=STOCK.resolve() and staged_donor!=color:
                raise ValueError('The proposed installation basis lacks the authored color companion '+donor_path)
            entry = stock_rows[path]
            raw,stream = READER.unpack_resource(stock,entry)
            here = base_rows[path]
            if entry!=here or READER.unpack_resource(base,here)!=(raw,stream):
                raise ValueError('The gray companion slot was previously changed '+path)
            meta,_ = CODEC['inspect_native'](raw,metadata_only=True)
            art,_ = CODEC['inspect_native'](color,metadata_only=True)
            topology = (meta['directions'],meta['frameCount'],meta['declaredCanvas'],meta['trailingByteLength'])
            if topology!=(4,count,[100,100],0) or art['directions']!=4 or art['frameCount']!=count:
                raise ValueError('Color and gray share an unexpected animation structure '+path)
            pictures,records = {},{}
            for old,own in zip(meta['frames'],art['frames'],strict=True):
                i = old['index']
                if old['empty'] or own['empty'] or old['pixelMode']!=3 or old['index']!=own['index']:
                    raise ValueError('Original companion contains an unsupported phase '+path)
                baseline = CODEC['decode_native_frame'](raw,old)
                source = CODEC['decode_native_frame'](color,own)
                pictures[i],details = anchor_registration(source,own,old,baseline.getchannel('A'))
                if (action,i) in faces and part in ('cap','hair'):
                    pictures[i],reviews = preserve_rear_cover(pictures[i],old['frameOffset'],faces[action,i])
                    details['rearCoverageReallocated'] = reviews
                records[i] = {'sourceRGBA':donor['frames'][i],'oldGrayAlpha':IO['measure'](baseline),**details}
            binary,_,readback = CODEC['replace_frames'](raw,pictures)
            if IO['framing'](raw,meta['frames'])!=IO['framing'](binary,meta['frames']):
                raise ValueError('Native gray headers, offsets or boundaries changed '+path)
            updated,_ = CODEC['inspect_native'](binary,metadata_only=True)
            native_aliases = aliases(meta['frames'])
            if aliases(updated['frames'])!=native_aliases:
                raise ValueError('Native repeated phase identities changed '+path)
            pngs,description = [],[]
            for frame,decoded in readback:
                i = frame['index']
                actual_alpha = IO['measure'](decoded)
                delta = {}
                for level,expected in records[i]['oldGrayAlpha'].items():
                    measured = actual_alpha[level]
                    loss = (expected['visiblePixels']-measured['visiblePixels'])/expected['visiblePixels']
                    if not 0<=loss<=.015:
                        raise ValueError(f'Native gray alpha area differs by {loss:.4f} in {path} {i}')
                    edge_delta = max(abs(a-b) for a,b in zip(expected['bounds'],measured['bounds'],strict=True))
                    if edge_delta>(3 if part=='cloth' else 0):
                        raise ValueError(f'Gray alpha bounds exceed the cleaned garment tolerance {path} {i}')
                    delta[level] = {'edgeDeltaPx':edge_delta,'lostPixels':expected['visiblePixels']-measured['visiblePixels']}
                cleaned = GRAY['suppress_specks'](decoded.copy())
                if cleaned.getchannel('A').tobytes()!=decoded.getchannel('A').tobytes():
                    raise ValueError(f'A small detached dot survived grayscale encoding {path} {i}')
                if max(max(r,g,b)-min(r,g,b) for r,g,b,a in decoded.get_flattened_data() if a>=8)>8:
                    raise ValueError(f'Non-neutral RGB565 output {path} {i}')
                frame_output = IO['png_write'](HERE/part/action/f'{i:02d}.png',decoded,check)
                pngs.append({'index':i,**frame_output})
                description.append({'index':i,'art':frame_output,'readbackAlpha':actual_alpha,
                                    'alphaDelta':delta,**records[i]})
            rendered[f'{part} {action}'] = readback
            scope = {'nativePath':path,'sourceSha256':IO['digest'](raw),'sourcePacked':True,'sourceLoose':False}
            item = IO['write'](HERE/Path(path).name,binary,check)
            items.append({**scope,**item,'frames':pngs})
            sources.append({**scope,'sourcePackageEntry':entry,'sourceCompressedSha256':stream,'metadata':meta})
            proof.append({'nativePath':path,'colorSource':{'nativePath':donor_path,'file':donor['file'],'sha256':donor['sha256']},
                          'colorManifest':IO['record'](manifest),'nativeAliases':native_aliases,'frames':description})
    review = make_contact(rendered,check)
    IO['json_write'](HERE/'art-evidence.json',{'schemaVersion':1,'resolver':branch,'items':proof,'review':review,
                                             'rearPaintUnderGrayLayerLeaks':cover_readback(rendered,faces)},check)
    return items,sources,IO['digest'](base),IO['digest'](index)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify-client',type=Path)
    parser.add_argument('--base-data',type=Path,default=STOCK)
    parser.add_argument('--overlay',choices=('zhang-basic-gray-fixture-v1','zhang-basic-gray-live-v1'),
                        default='zhang-basic-gray-fixture-v1')
    parser.add_argument('--fixture',action='store_true')
    parser.add_argument('--check',action='store_true')
    args = parser.parse_args()
    items,sources,pkg_hash,idx_hash = build(args.base_data,args.verify_client,args.check)
    folder = HERE/args.overlay
    contract = {'schemaVersion':1,'sourceArchiveSha256':IO['digest'](FIT['ARCHIVE'].read_bytes()),
                'sourcePackage':{'sha256':pkg_hash},'sourceIndex':{'sha256':idx_hash},'items':sources}
    ref = IO['json_write'](folder/'source-contract.json',contract,args.check)
    manifest = folder/'manifest.json'
    IO['json_write'](manifest,{'schemaVersion':1,'purpose':'Original native Zhang Fei standing and walking gray companion layers',
                              'sourceContract':ref,'items':items},args.check)
    if args.fixture:
        FIT['UTIL']['fixture'](args.base_data,manifest,contract,args.check)
    print('Verified six Role16 basic gray companions, 84 native frame positions, and original 0x80 routing.')


if __name__=='__main__':
    main()
