"""Register painted head adornments into their original native frame geometry."""

import argparse
import json
from pathlib import Path
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
HALO = runpy.run_path(str(HERE.parent/'spring-native-clear-sky-halo-v1/prepare.py'))
SHARED, IO, CODEC, READER = (HALO[key] for key in ('SHARED','IO','CODEC','READER'))
ITEM_IDS = {2001:66,2045:67,2358:70,2708:95,2886:94,3636:87,3776:88,4134:74,4556:97}
RELEASE_ITEMS = tuple(item for item in ITEM_IDS if item != 4134)
FLIPPED_EAST = {2358, 2886}
ALPHA_LUT = [(((value*32+127)//255)*255+16)//32 for value in range(256)]


def verified(ref):
    path = ROOT/ref['file']
    if IO['record'](path) != ref:
        raise ValueError(f'The generated art or reference differs from its receipt: {path}')
    return path


def tiles(item):
    folder=HERE/str(item)
    receipt=folder/'master.png.generation.json'
    proof=IO['read'](receipt)
    if proof['provider']!='built-in image_gen' or len(proof['references']) != 2:
        raise ValueError(f'{item}: two actual image generation references required')
    for ref in [proof['prompt'], *proof['references']]:
        verified(ref)
    path=verified({key:proof[key] for key in ('file','sha256')})
    rows=2 if item==4556 else 3
    threshold={2001:58,2708:112,3776:58,4556:58}.get(item,32)
    output=[]
    with Image.open(path) as atlas:
        if atlas.mode!='RGBA' or atlas.getchannel('A').getextrema()[0] >= threshold:
            raise ValueError(f'{item}: the original atlas must have real alpha transparency')
        for r in range(rows):
            for c in range(6):
                sides=tuple(k*atlas.width//6 for k in range(7))
                rect=(sides[c],r*atlas.height//rows,sides[c+1],(r+1)*atlas.height//rows)
                picture=atlas.crop(rect)
                alpha=picture.getchannel('A').point(lambda a:max(0,min(255,round((a-threshold)*255/(252-threshold)))))
                bounds=alpha.point(lambda a:255 if a>=56 else 0).getbbox()
                if not bounds or min(*bounds[:2],picture.width-bounds[2],picture.height-bounds[3])<2:
                    raise ValueError(f'{item}: no clean independent atlas cel at {r},{c}: {bounds}')
                picture.putalpha(alpha)
                picture=picture.crop(bounds)
                output.append(ImageOps.mirror(picture) if item in FLIPPED_EAST and r==0 else picture)
    return output,IO['record'](receipt)


def source_frames(raw, metadata):
    frames=metadata['frames']
    originals=[CODEC['decode_native_frame'](raw,row) for row in frames]
    first_by_payload={}
    results=[]
    for i,(row,original) in enumerate(zip(frames,originals,strict=True)):
        first=first_by_payload.setdefault(row['encodedPixelSha256'],i)
        east=i-12
        mirror=originals[east] if 12<=i<18 and first==i else None
        exact_mirror=(mirror is not None and mirror.size==original.size
                      and ImageOps.mirror(mirror).tobytes()==original.tobytes())
        results.append({'index':i,'size':list(original.size),'nativeOffset':row['frameOffset'],
                        'repeatOf':first,'mirrorOf':east if exact_mirror else None})
    return originals,results


def fits_faces(image, constraints, mode):
    alpha=image.getchannel('A')
    if mode==3:
        alpha=alpha.point(ALPHA_LUT)
    masks=[alpha.point(lambda a:255 if a>=level else 0) for level in (32,128)]
    for expected in constraints:
        for mask,(face,limit) in zip(masks,expected,strict=True):
            if ImageChops.multiply(mask,face).histogram()[255]>limit:
                return False
    return True


def fit(tile, original, item, constraints, mode):
    source_box=original.getchannel('A').point(lambda a:255 if a>=8 else 0).getbbox()
    left,top,right,bottom=source_box
    width,height=right-left,bottom-top
    ideal_x,ideal_y=width/tile.width,height/tile.height
    max_stretch=1.48 if item in (2045,3776,4134) else 1.28
    fit_x=min(ideal_x,ideal_y*max_stretch)
    fit_y=min(ideal_y,ideal_x*max_stretch)
    rgba=tile.convert('RGBa')
    max_lift=11 if item==3636 else 5
    offsets=sorted(((x,y) for x in range(-4,5) for y in range(-max_lift,3)),key=lambda xy:(abs(xy[0])+abs(xy[1]),xy[1],abs(xy[0])))
    strengths=(1,.94,.88,.82,.76,.70) if item==4556 else (1,)
    scales=(1,.97,.93,.89,.85,.81,.77,.73,.69,.65)
    if item==3636:
        scales+=(.62,.59,.56)
    tested=set()
    for strength in strengths:
        for scale in scales:
            dimensions=(max(1,round(tile.width*fit_x*scale)),max(1,round(tile.height*fit_y*scale)))
            if (strength,dimensions) in tested:
                continue
            tested.add((strength,dimensions))
            scaled=rgba.resize(dimensions,Image.Resampling.LANCZOS).convert('RGBA')
            if strength<1:
                scaled.putalpha(scaled.getchannel('A').point(lambda a:round(a*strength)))
            anchor_x=left+(width-scaled.width)//2
            anchor_y=top if item in (3636,4134) else bottom-scaled.height
            for dx,dy in offsets:
                x,y=anchor_x+dx,anchor_y+dy
                if x<0 or y<0 or x+scaled.width>original.width or y+scaled.height>original.height:
                    continue
                out=Image.new('RGBA',original.size)
                out.alpha_composite(scaled,(x,y))
                if fits_faces(out,constraints,mode):
                    return out,{'frameLocalXYWH':[x,y,*dimensions],'opacity':strength,'fitScale':scale}
    raise ValueError(f'{item}: artwork cannot fit {original.size} with artwork bounds {source_box} and the original face overlap')


def atlas_image(i, images):
    if i<12:
        tile=images[i]
    elif i<18:
        tile=ImageOps.mirror(images[i-12])
    else:
        tile=images[i-6]
    return tile


def attachment_groups(geometry, actors, source_overlap):
    links=[]
    groups={}
    stock={(row['actor'],row['index']):row['alpha'] for row in source_overlap}
    for i,frame in enumerate(geometry):
        if frame['repeatOf']<i:
            root,mirror=links[frame['repeatOf']]
        elif frame['mirrorOf'] is not None:
            root,opposite=links[frame['mirrorOf']]
            mirror=not opposite
        else:
            root,mirror=i,False
        links.append((root,mirror))
        for actor,layers in actors.items():
            offset,image=layers['face'][i]
            layer=Image.new('L',(100,100))
            layer.paste(image.getchannel('A'),tuple(offset))
            x,y=frame['nativeOffset']
            w,h=frame['size']
            cropped=layer.crop((x,y,x+w,y+h))
            if mirror:
                cropped=ImageOps.mirror(cropped)
            limits=stock[actor,i]
            masks=[(cropped.point(lambda a:255 if a>=level else 0),limits[str(level)]) for level in (32,128)]
            groups.setdefault(root,[]).append(masks)
    return groups,links


def preview(frames, pictures, actors):
    board=Image.new('RGBA',(6*104,4*185),'#2b4037')
    labels=ImageDraw.Draw(board)
    for i,(frame,img) in enumerate(zip(frames,pictures,strict=True)):
        x,y=i%6*104,i//6*185
        px,py=frame['nativeOffset']
        target=Image.new('RGBA',(100,100),'#456052')
        for layer in ('leg','cloth','face','hair','cap'):
            if layer in actors:
                offset,visual=actors[layer][i]
                target.alpha_composite(visual,tuple(offset))
        target.alpha_composite(img,(px,py))
        board.alpha_composite(target,(x+2,y+2))
        larger=img.resize((img.width*2,img.height*2),Image.Resampling.NEAREST)
        larger.thumbnail((98,65))
        board.alpha_composite(larger,(x+(104-larger.width)//2,y+107))
        labels.text((x+5,y+171),f'{i:02} · {px},{py}',fill='#fff0d0')
    return board


def build(ids, check, directory_name):
    existing=IO['read'](HALO['SOURCE'])
    registry=IO['read'](SHARED['CATALOG'])
    actors=SHARED['load_actors'](existing['previewRoleLayers'])
    items, contracts, originals, reports = [], [], {}, []
    with ZipFile(SHARED['ARCHIVE']) as archive:
        prefix=SHARED['PREFIX']
        index=archive.read(prefix+'data/object.idx')
        size=archive.getinfo(prefix+'data/object.pkg').file_size
        packed={x['path'].replace('\\','/').casefold() for x in READER.parse_index(index,size)['entries']}
        if (IO['digest'](archive.read(registry['sourceMember'])) != registry['sourceMemberSha256']
            or IO['digest'](archive.read(prefix+'Client.exe')) != existing['clientExeSha256']
            or IO['digest'](archive.read(prefix+existing['layerDepthConfig']['nativePath'])) != existing['layerDepthConfig']['sha256']):
            raise ValueError('The audited catalog, executable or character layer order differs')
        for item in ids:
            rid=ITEM_IDS[item]
            row,=(x for x in registry['items'] if x['item_id']==item)
            paths=[f'object/thadorn/thadorn{rid}_{action}.img' for action in ('stand','walk')]
            if (row['category'],row['resource_id'])!=('thadorn',rid) or not set(paths)<=set(row['installed_files']) or set(paths)&packed:
                raise ValueError(f'{item}: exact wearable routes differ')
            raw,walk=(archive.read(prefix+path) for path in paths)
            meta,_=CODEC['inspect_native'](raw,metadata_only=True)
            version,mode=(65537,8) if item==4556 else (65536,3)
            if (raw!=walk or (meta['declaredCanvas'],meta['directions'],meta['frameCount'],meta['version'],meta['trailingByteLength']) != ([100,100],4,24,version,0)
                or any(f['empty'] or f['pixelMode']!=mode for f in meta['frames'])):
                raise ValueError(f'{item}: original stand/walk framing differs')
            images,receipt=tiles(item)
            source,geometry=source_frames(raw,meta)
            src_overlap=HALO['measure'](geometry,source,actors)
            attachment, links=attachment_groups(geometry,actors,src_overlap)
            fitted={i:fit(atlas_image(i,images),source[i],item,constraints,mode) for i,constraints in attachment.items()}
            defined={i:ImageOps.mirror(fitted[root][0]) if mirror else fitted[root][0] for i,(root,mirror) in enumerate(links)}
            payload,after,decoded=CODEC['replace_frames'](raw,defined)
            if IO['framing'](raw,meta['frames'])!=IO['framing'](payload,after['frames']):
                raise ValueError(f'{item}: non-pixel bytes or metadata changed')
            output=[image for _,image in decoded]
            raw_aliases={}
            for i,frame in enumerate(geometry):
                if raw_aliases.setdefault(output[i].tobytes(),i)!=frame['repeatOf']:
                    raise ValueError(f'{item}: painted phase alias differs at {i}')
                if frame['mirrorOf'] is not None and output[i].tobytes()!=ImageOps.mirror(output[frame['mirrorOf']]).tobytes():
                    raise ValueError(f'{item}: phase {i} lost its original mirror relation')
            dst_overlap=HALO['measure'](geometry,output,actors)
            for orig,authored in zip(src_overlap,dst_overlap,strict=True):
                if any(authored['alpha'][key]>value for key,value in orig['alpha'].items()):
                    raise ValueError(f'{item}: added face overlap at {authored["actor"]}/{authored["index"]}: {authored["alpha"]} vs {orig["alpha"]}')
            directory=HERE/str(item)
            report={'itemId':item,'resourceId':rid,'generation':receipt,'layouts':geometry,
                    'uniquePhaseRegistration':{i:entry[1] for i,entry in fitted.items()},'stockFaceOverlap':src_overlap,
                    'authoredFaceOverlap':dst_overlap,'preview':IO['png_write'](directory/'native-contact.png',preview(geometry,output,next(iter(actors.values()))),check)}
            reports.append(report)
            frames=[{'index':i,**IO['png_write'](directory/'frames'/f'{i:02}.png',img,check)} for i,img in enumerate(output)]
            for path in paths:
                common={'nativePath':path,'sourceSha256':IO['digest'](raw),'sourcePacked':False,'sourceLoose':True}
                items.append({**common,**IO['write'](directory/Path(path).name,payload,check),'frames':frames})
                contracts.append({**common,'metadata':meta})
                originals[path]=raw
    root=HERE/directory_name
    contract=IO['json_write'](root/'source-contract.json',{'schemaVersion':1,'sourceArchiveSha256':registry['sourceArchiveSha256'],'items':contracts},check)
    report=IO['json_write'](root/'render-evidence.json',{'schemaVersion':1,'layerDepthConfig':existing['layerDepthConfig'],'items':reports},check)
    manifest=root/'manifest.json'
    entry=IO['json_write'](manifest,{'schemaVersion':1,'purpose':__doc__,'sourceContract':contract,'renderEvidence':report,'items':items,'nativeRuntimeVerified':False},check)
    return manifest,entry,originals,items


def exercise(manifest, entry, originals, items, check):
    with TemporaryDirectory(prefix='linghu-head-adornments-') as tmp:
        client=Path(tmp)
        sentinel=b'Native wearable fixture sentinel'
        (client/'Client.exe').write_bytes(sentinel)
        for path,raw in originals.items():
            target=client/path
            target.parent.mkdir(parents=True,exist_ok=True)
            target.write_bytes(raw)
        command=[sys.executable,'-B','scripts/install-native-ui.py','--client-root',str(client),'--manifest',str(manifest)]
        def install(*args):
            return json.loads(subprocess.check_output([*command,*args],cwd=ROOT).splitlines()[-1])
        applied=install('--apply')
        repeated=install('--apply')
        expected_hashes={item['nativePath']:item['sha256'] for item in items}
        installed={path:IO['digest']((client/path).read_bytes()) for path in originals}
        restored=install('--restore')
        if (not applied['applied'] or not repeated.get('alreadyInstalled') or restored['restoredFiles']!=len(originals)
            or installed!=expected_hashes or any((client/path).read_bytes()!=raw for path,raw in originals.items())
            or (client/'Client.exe').read_bytes()!=sentinel):
            raise ValueError('Wearable fixture failed its exact apply/repeat/restore cycle')
    IO['json_write'](manifest.parent/'fixture-receipt.json',{'manifest':entry,'installedSha256ByPath':installed,
        'preflightApplyIdempotencyAndRestorationVerified':True,'nativeRuntimeVerified':False},check)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--check',action='store_true')
    cli.add_argument('--fixture',action='store_true')
    selection=cli.add_mutually_exclusive_group()
    selection.add_argument('--item',type=int,action='append',choices=ITEM_IDS)
    selection.add_argument('--release',action='store_true',help='Keep the lotus umbrella already verified in the shared base')
    args=cli.parse_args()
    item_ids=args.item or (RELEASE_ITEMS if args.release else list(ITEM_IDS))
    if len(set(item_ids))!=len(item_ids):
        cli.error('An item may only be selected once')
    name='loose-overlay'
    if args.release:
        name='release-overlay'
    if args.item:
        name='selected-'+ '-'.join(map(str,item_ids))
    output,proof,originals,items=build(item_ids,args.check,name)
    if args.fixture:
        exercise(output,proof,originals,items,args.check)
    print(f'{len(items)} wearable graphics and {sum(len(item["frames"]) for item in items)} native positions verified.')
