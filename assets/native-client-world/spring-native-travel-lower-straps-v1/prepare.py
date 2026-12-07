"""Widen only inward side windows to attach four original travel items by a lower strap."""

import argparse
from configparser import ConfigParser
from pathlib import Path
import runpy
from struct import pack_into

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
M = runpy.run_path(str(ROOT/'assets/maps/spring-native-production-motion-v1/prepare.py'))
CODEC, READER = M['CODEC'], M['READER']
PRIOR = HERE.parent/'spring-native-travel-backpack-motion-v1/manifest.json'
PLACEMENTS = HERE/'placements.json'
ROLE_VALIDATION = HERE/'role-validation.json'
ROLE15 = ROOT/'assets/native-client-characters/player-pilot-v1/classics-lin-native-locomotion-v1/manifest.json'
THREAD_COLORS = {1169: ((105, 83, 43), (177, 141, 74)), 1329: ((100, 91, 54), (157, 145, 94)),
                 1553: ((112, 72, 45), (169, 115, 66)), 3027: ((128, 75, 43), (196, 130, 73))}


def confirmed(test, reason):
    if not test:
        raise ValueError(reason)


def encode_thread(item, paint):
    graphic = Image.new('RGBA', (len(paint), 1))
    shadow, thread = THREAD_COLORS[item]
    graphic.putdata([(*(shadow if i in (0, len(paint)-1) else thread), 232) for i in range(len(paint))])
    rgb_alpha = CODEC['encode_pixels'](graphic, 3)
    return [(rgb_alpha[2*i:2*i+2], rgb_alpha[2*len(paint)+i]) for i in range(len(paint))]


def widen_frame(raw, frame, row, item_id):
    start, payload = frame['offset'], frame['pixelDataOffset']
    end = payload + frame['pixelByteLength']
    if row is None:
        return raw[start:end]
    old_width, height = frame['width'], frame['height']
    growth, mirrored, paint = row['widthIncrease'], row['mirror'], row['paint']
    width = old_width + growth
    old_x, y = frame['frameOffset']
    shift = growth if mirrored else 0
    new_x = old_x - shift
    confirmed(1 <= growth <= 7 and 0 <= new_x <= 100-width and 0 <= y <= 100-height,
              'The lower strap leaves the native actor canvas')
    header = bytearray(raw[start:payload])
    pack_into('<i', header, 4, new_x)
    pack_into('<I', header, 16, width)
    colors = bytearray(2*width*height)
    alpha = bytearray(width*height)
    for line in range(height):
        old = line*old_width
        new = line*width + shift
        colors[2*new:2*(new+old_width)] = raw[payload+2*old:payload+2*(old+old_width)]
        start_alpha = payload + 2*old_width*height + old
        alpha[new:new+old_width] = raw[start_alpha:start_alpha+old_width]
    for (x, qy), (rgb, opacity) in zip(paint, encode_thread(item_id, paint), strict=True):
        confirmed(old_width <= x < width and 64 <= y+qy <= 72 and 0 <= qy < height,
                  'Paint is limited to the lower inward extension')
        column = width-1-x if mirrored else x
        point = width*qy + column
        colors[2*point:2*point+2], alpha[point] = rgb, opacity
    return bytes(header + colors + alpha)


def verify_retained(original, before, result, after, growth, mirror):
    ow, height, width = before['width'], before['height'], after['width']
    x0, y0 = before['frameOffset']
    x1, y1 = after['frameOffset']
    shift = growth if mirror else 0
    confirmed((width,height,x1,y1) == (ow+growth,after['height'],x0-shift,y0), 'Unexpected change to frame geometry')
    source, dest = before['pixelDataOffset'], after['pixelDataOffset']
    header = bytearray(result[after['offset']:dest])
    pack_into('<i',header,4,x0)
    pack_into('<I',header,16,ow)
    confirmed(header == original[before['offset']:source], 'A non-window frame field changed')
    for y in range(height):
        io, ip = y*ow, y*width+shift
        confirmed(original[source+2*io:source+2*(io+ow)] == result[dest+2*ip:dest+2*(ip+ow)], 'Original RGB565 changed')
        ao, ap = source+2*ow*height+io, dest+2*width*height+ip
        confirmed(original[ao:ao+ow] == result[ap:ap+ow], 'Original alpha plane changed')


def raster(image, offset, threshold):
    rows = {}
    ox, oy = offset
    for index, opacity in enumerate(image.getchannel('A').get_flattened_data()):
        if opacity >= threshold:
            x,y = index%image.width+ox, index//image.width+oy
            rows[y] = rows.get(y,0) | (1<<x)
    return rows


def assess(mask, native):
    near, head, torso = (native[name] for name in ('near','head','torso'))
    return (any(row&near.get(y,0) for y,row in mask.items()),
            sum((row&head.get(y,0)).bit_count() for y,row in mask.items()),
            sum((row&torso.get(y,0)).bit_count() for y,row in mask.items()))


def verify_contact(i, originals, candidate, maps, roles):
    outcome = []
    for threshold in (32,128):
        old, new = (raster(image, offset, threshold) for image, offset in (originals, candidate))
        added = {y:word &~ old.get(y,0) for y,word in new.items()}
        if threshold == 32:
            rim = {y:(word | word<<1 | word>>1) for y,word in old.items()}
            confirmed(any(word & (rim.get(y,0)|rim.get(y-1,0)|rim.get(y+1,0)) for y,word in added.items()),
                      f'Lower strap does not join the original item: {i}')
        for role in roles:
            for action in ('stand','walk'):
                masks = maps[f'{role}/{action}/{i}/{threshold}']
                before, after = assess(old,masks), assess(new,masks)
                head_added, torso_added = (after[j]-before[j] for j in (1,2))
                confirmed(after[0] and head_added == 0 and torso_added <= 9,
                          f'Failed attachment limit for role {role}, {action}, slot {i}, A{threshold}: {after}, {before}')
                outcome.append({'role':role,'action':action,'threshold':threshold,'slot':i,'beforeContact':before[0],
                                'afterContact':after[0],'addedHeadPixels':head_added,'addedTorsoPixels':torso_added})
    return outcome


def canonical_aliases(frames):
    seen = {}
    return [seen.setdefault((pixels.size,M['hash_bytes'](pixels.tobytes())),i) for i,pixels in enumerate(frames)]


def item_candidate(geom, original, placement, masks, roles, check):
    item_id = geom['itemId']
    relevant = {}
    for a,b in geom['sourceMirroredPairs']:
        drawing = placement[str(a)]
        confirmed(drawing['mirrored']==b,'Source side mirror keys differ')
        for row in geom['frames']:
            if row['canonical'] in (a,b):
                relevant[row['index']] = {**drawing,'mirror':row['canonical']==b}
    confirmed(set(relevant)==set(range(6))|set(range(12,18)), 'A source side slot is absent')
    old_meta,_ = CODEC['inspect_native'](original,metadata_only=True)
    old_frames = old_meta['frames']
    candidate = original[:old_frames[0]['offset']] + b''.join(
        widen_frame(original, frame, relevant.get(frame['index']), item_id) for frame in old_frames)
    current,_ = CODEC['inspect_native'](candidate,metadata_only=True)
    fields=('declaredCanvas','directions','version','frameInfoSize','frameCount','unknownHeaderWordsAt24And28')
    confirmed(all(old_meta[key]==current[key] for key in fields) and current['strictDeclaredStructureAccepted'] and
              not current['trailingByteLength'] and current['declaredCanvas']==[100,100],'Container declaration changed')
    before_pixels, after_pixels, metrics, shapes, positions = [],[],[],[],[]
    for before,after in zip(old_frames,current['frames'],strict=True):
        i=before['index']; rule=relevant.get(i,{}); growth=rule.get('widthIncrease',0)
        verify_retained(original,before,candidate,after,growth,rule.get('mirror',False))
        old,new=(CODEC['decode_native_frame'](data,frame) for data,frame in ((original,before),(candidate,after)))
        before_pixels.append(old); after_pixels.append(new)
        if growth and masks is not None:
            metrics.extend(verify_contact(i,(old,before['frameOffset']),(new,after['frameOffset']),masks,roles))
        positions.append({'index':i,**M['persist_png'](HERE/str(item_id)/f'frame-{i:02}.png',new,check)})
        shapes.append({'index':i,'oldOffset':before['frameOffset'],'newOffset':after['frameOffset'],
                       'oldSize':[before['width'],before['height']],'newSize':[after['width'],after['height']]})
    confirmed(canonical_aliases(before_pixels)==canonical_aliases(after_pixels)==[row['canonical'] for row in geom['frames']],
              'Global original pixel alias relationship changed')
    confirmed(all(after_pixels[i].transpose(Image.Transpose.FLIP_LEFT_RIGHT).tobytes()==after_pixels[i+12].tobytes()
                  for i in range(6)),'Mirrored side pixels changed')
    output=M['persist'](HERE/str(item_id)/f'npack{geom["resourceId"]}.img',candidate,check)
    paths=[{'nativePath':name,'sourceSha256':M['hash_bytes'](original),'sourceLoose':True,'sourcePacked':False,
            **output,'frames':positions} for name in geom['nativePaths']]
    return paths,{'itemId':item_id,'frames':shapes,'sideMeasurements':metrics},(original,candidate)


def preview(items, paths_by_item, check):
    board=Image.new('RGB',(854,720),'#22312d')
    labels=ImageDraw.Draw(board)
    for row,item in enumerate(items):
        prior,candidate=paths_by_item[item['itemId']]
        geometry=[CODEC['inspect_native'](data,metadata_only=True)[0]['frames'] for data in (prior,candidate)]
        for column,(slot,after) in enumerate(((0,False),(0,True),(12,False),(12,True))):
            frame=item['frames'][slot]
            image=CODEC['decode_native_frame'](candidate if after else prior,geometry[after][slot])
            native=Image.new('RGBA',(100,100),'#2c4038')
            native.alpha_composite(image,tuple(frame['newOffset'] if after else frame['oldOffset']))
            left=min(frame['oldOffset'][0],frame['newOffset'][0])-3
            top=frame['oldOffset'][1]-2
            right=max(frame['oldOffset'][0]+frame['oldSize'][0],frame['newOffset'][0]+frame['newSize'][0])+3
            trim=native.crop((left,top,right,top+frame['oldSize'][1]+4))
            scaled=trim.resize((trim.width*2,trim.height*2),Image.Resampling.NEAREST)
            x,y=14+column*210,14+row*180
            direction,variant=('right' if slot==0 else 'left'),('candidate' if after else 'prior')
            labels.text((x,y),f'{item["itemId"]}  {direction}  {variant}',fill='#f4e6bc')
            board.paste(scaled,(x,y+22))
    return M['persist_png'](HERE/'native-side-preview.png',board,check)


def prepare(check, masks=None):
    previous=M['load'](PRIOR)
    specs=M['load'](M['checked'](previous['sourceGeometry']))['items']
    slices=M['load'](PLACEMENTS)
    proof=M['load'](ROLE_VALIDATION)
    roles=proof['roles']
    frozen={row['itemId']:row['sideMeasurements'] for row in proof['items']}
    index={row['nativePath']:row for row in previous['items']}
    results,measurements,raws,preview_inputs=[],[],{},{}
    for geometry in specs:
        item=str(geometry['itemId'])
        if item not in slices:
            continue
        stand,walk=(index[name] for name in geometry['nativePaths'])
        confirmed(stand['sha256']==walk['sha256'],'Stand/walk predecessor bytes differ')
        old=M['checked'](stand).read_bytes()
        outputs,report,pixels=item_candidate(geometry,old,slices[item],masks,roles,check)
        rows=frozen[geometry['itemId']]
        expected={(role,a,s,t) for role in roles for a in ('stand','walk') for s in (*range(6),*range(12,18))
                  for t in (32,128)}
        confirmed(len(rows)==len(expected) and {(r['role'],r['action'],r['slot'],r['threshold']) for r in rows}==expected and
                  all(r['afterContact'] is True and r['addedHeadPixels']==0 and 0<=r['addedTorsoPixels']<=9 for r in rows),
                  'Frozen measurement rows are incomplete or violate the attachment gate')
        if masks is not None:
            confirmed(report['sideMeasurements']==rows,f'Live comparison differs for wardrobe item {item}')
        report['sideMeasurements']=rows
        results.extend(outputs);measurements.append(report)
        raws.update({name:pixels for name in geometry['nativePaths']})
        preview_inputs[geometry['itemId']]=pixels
    M['persist_json'](HERE/'geometry-evidence.json',{'schemaVersion':1,'roleValidation':M['evidence'](ROLE_VALIDATION),
        'placements':M['evidence'](PLACEMENTS),'items':measurements,'preview':preview(measurements,preview_inputs,check),
        'nativeRuntimeVerified':False},check)
    manifest={'schemaVersion':1,'sourceManifest':M['evidence'](PRIOR),'items':results,
              'nativeRuntimeVerified':False,'userVisualAccepted':False}
    M['persist_json'](HERE/'manifest.json',manifest,check)
    print(f'Verified {len(results)} paths and {sum(len(row["sideMeasurements"]) for row in measurements)} role/alpha side-position checks.')
    return proof,raws


def union_masks(parts):
    result={}
    for data in parts:
        for y,row in data.items():
            result[y]=result.get(y,0)|row
    return result


def nearby(data):
    result={}
    for y,row in data.items():
        widened=row|(row<<1)|(row>>1)
        for y2 in (y-1,y,y+1):
            result[y2]=result.get(y2,0)|widened
    return result


def reconstruct_client(client, proof):
    for path,pin in proof['filePins'].items():
        confirmed(M['hash_bytes']((client/path).read_bytes())==pin,f'Active comparison input changed: {path}')
    for role in (4,16):
        confirmed(not (client/f'object/player/player{role}.cfg').exists(),f'Role {role} INI is shadowed')
    package=(client/'data/object.pkg').read_bytes()
    index={row['path'].replace('\\','/').casefold():row for row in READER.parse_index(
        (client/'data/object.idx').read_bytes(),len(package))['entries']}
    layers={}
    for path,pin in proof['packedPins'].items():
        raw=READER.unpack_resource(package,index[path])[0]
        confirmed(not (client/path).exists() and M['hash_bytes'](raw)==pin,
                  f'Active comparison layer changed: {path}')
        meta,_=CODEC['inspect_native'](raw,metadata_only=True)
        layers[path]=[(CODEC['decode_native_frame'](raw,f),f['frameOffset']) for f in meta['frames']]
    z=ConfigParser()
    z.read_string((client/'object/player/player_z.ini').read_text(encoding='ascii'))
    out={}
    for role in proof['roles']:
        if role==15:
            paths={action:{} for action in ('stand','walk')}
            for row in M['load'](ROLE15)['items']:
                path=row['nativePath']
                action=path.rsplit('_',1)[1].removesuffix('.img')
                paths[action][path.split('/')[1]]=path
        else:
            ini=ConfigParser()
            ini.read_string((client/f'object/player/player{role}.ini').read_text(encoding='ascii'))
            paths={action:{layer:f'object/{layer}/{layer}{resource}_{action}.img' for layer,resource in ini[action].items()}
                   for action in ('stand','walk')}
        for action,actors in paths.items():
            for i in (*range(6),*range(12,18)):
                direction='right' if i<6 else 'left'
                actor_slot=i//6 if action=='stand' else i
                below_pack=[name for name in ('head','face','hair','mouth','cap') if name in actors and
                            z.getint(action,f'{name}_z_{direction}')<z.getint(action,f'npack_z_{direction}')]
                for threshold in (32,128):
                    def layer_mask(name):
                        return raster(*layers[actors[name]][actor_slot],threshold)
                    torso=union_masks(layer_mask(name) for name in ('body','cloth'))
                    out[f'{role}/{action}/{i}/{threshold}']={'torso':torso,'head':union_masks(map(layer_mask,below_pack)),
                                                           'near':nearby(torso)}
    return index,out


def verify_client_paths(client, index, raws):
    for path, known in raws.items():
        confirmed(path not in index and (client/path).read_bytes() in known,f'Active travel item differs: {path}')
    print('Read-only proof: exact Lin, Zhao, Zhang layers, Z table and eight backpack paths.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--verify-client',type=Path)
    args=parser.parse_args()
    masks=None
    if args.verify_client:
        index,masks=reconstruct_client(args.verify_client,M['load'](ROLE_VALIDATION))
    _,raws=prepare(args.check or args.verify_client is not None,masks)
    if args.verify_client:
        verify_client_paths(args.verify_client,index,raws)
