"""Install new independently painted turns in original nPack attachment banks."""

import argparse
from configparser import ConfigParser
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps


HERE=Path(__file__).resolve().parent
HELD=runpy.run_path(str(HERE.parent/'spring-native-catalog-held-backpack-cels-v1/prepare.py'))
PROFILES=runpy.run_path(str(HERE.parent/'spring-native-catalog-back-ornament-profiles-v1/prepare.py'))
FIT,IO,BACK,SHARED,READER,SHOP,HALO,CODEC,WORLD=(HELD[k] for k in
    ('FIT','IO','BACK','SHARED','READER','SHOP','HALO','CODEC','WORLD'))
ITEMS=(1670,1999,4163,4293,4436,4703)
FLEXIBLE={4163,4293,4436}
VISIBLE=FIT['THRESHOLDS']
MASK=BACK['alpha_mask']
VISUAL_HOLDS={}
PHASE_TILT=(0,-2,-4,0,2,4)


def select(snapshot,inventory,icons):
    client={row['nativePath'].casefold():row['installedSha256'] for row in IO['read'](snapshot)['resources']}
    found=[]
    for item in ITEMS:
        row=inventory[item]
        index=row['resource_id']
        icon=f'res/uiRes/icon/npack/npack{index}.img'
        paths=[f'object/npack/npack{index}_{action}.img' for action in ('stand','walk')]
        if row['category']!='npack' or not set(paths)<=set(row['installed_files']):
            raise ValueError(f'{item}: the true nPack motion bank is missing')
        if client.get(icon.casefold())!=icons[icon]['sha256'] or any(p.casefold() in client for p in paths):
            raise ValueError(f'{item}: item art or motion coverage in the latest readback has changed')
        found.append({'itemId':item,'resourceId':index,'iconPath':icon,'iconSha256':icons[icon]['sha256'],
                      'nativePaths':paths})
    return {'baseline':IO['record'](snapshot.resolve()),'items':found}


def separate(sheet,item):
    if sheet.mode!='RGBA' or sheet.getchannel('A').getextrema()!=(0,255) or sheet.width%3:
        raise ValueError(f'{item}: a transparent three-angle sheet is required')
    alpha=sheet.getchannel('A')
    visible=alpha.point(lambda value:255 if value>=112 else 0).filter(ImageFilter.MedianFilter(5))
    columns,_=visible.getprojection()
    width=sheet.width//3
    cuts=[0]
    for expected in (width,2*width):
        corridor=range(expected-round(width*.25),expected+round(width*.25)+1)
        clear=[x for x in corridor if not any(columns[x-6:x+7])]
        if not clear:
            raise ValueError(f'{item}: at least two generated views touch')
        cuts.append(min(clear,key=lambda value:abs(value-expected)))
    cuts.append(sheet.width)
    limit=visible.filter(ImageFilter.MaxFilter(7))
    alpha=ImageChops.multiply(alpha,limit).point(lambda value:0 if value<24 else value)
    angles,windows=[],[]
    for left,right in zip(cuts[:-1],cuts[1:],strict=True):
        check=visible.crop((left,0,right,sheet.height)).getbbox()
        if check is None:
            raise ValueError(f'{item}: a direction was blank')
        x0,y0,x1,y1=check
        bounds=(left+x0-3,y0-3,left+x1+3,y1+3)
        if min(bounds[0],bounds[1],sheet.width-bounds[2],sheet.height-bounds[3])<0:
            raise ValueError(f'{item}: the painted shape reaches the export edge')
        paint=sheet.crop(bounds)
        paint.putalpha(alpha.crop(bounds))
        paint.thumbnail((252,252),Image.Resampling.LANCZOS)
        angles.append(paint)
        windows.append(list(bounds))
    east,north,south=angles
    return [east,north,ImageOps.mirror(east),south],windows


def authored(entry,icons):
    _,reference=BACK['own_art'](entry,icons)
    item=entry['itemId']
    receipt_path=HERE/str(item)/'master.png.generation.json'
    receipt=IO['read'](receipt_path)
    references=[reference['paintedCell']]
    if item==4436:
        references.append(IO['record'](HERE/'4293/master.png'))
    if (receipt['provider']!='built-in image_gen' or not receipt['transparentBackgroundRequested']
        or receipt['references']!=references or len(receipt['actualUploadedReferencePaths'])!=len(references)):
        raise ValueError(f'{item}: generation lacks the matching original nPack painting')
    for record in (receipt['prompt'],receipt['inputs'],*receipt['references']):
        WORLD['verified'](record)
    source=WORLD['verified']({label:receipt[label] for label in ('file','sha256')})
    with Image.open(source) as sheet:
        pieces,windows=separate(sheet,item)
    return pieces,{**reference,'actualGeneration':IO['record'](receipt_path),
                   'actualDirectionOrder':['east','north','west reflected','south'],
                   'masterWindowsLeftTopRightBottom':windows}


def fit(cel,old,row,item,direction,phase,rules,cache):
    silhouette=[MASK(old,level) for level in VISIBLE]
    mount=silhouette[0].getbbox()
    if mount is None:
        return Image.new('RGBA',old.size),{'mount':'transparent native slot'}
    anchor=PHASE_TILT[phase]*(-1 if direction==2 else 1)
    axis_key=('authored axis',direction)
    if axis_key not in cache:
        cache[axis_key]=PROFILES['principal_angle'](MASK(cel,32))
    turn=round((cache[axis_key]-PROFILES['principal_angle'](silhouette[0])+90)%180-90)
    if item not in FLEXIBLE:
        turn=max(-23,min(23,turn))
    trials=tuple(dict.fromkeys((anchor,0,turn,turn-8,turn+8,anchor-12,anchor+12,-24,24)))
    if item in FLEXIBLE:
        trials+=tuple(i for i in (turn-26,turn+26,turn-46,turn+46,-63,63) if i not in trials)
    best=None
    rejected=[]
    for angle in trials:
        key=direction,angle
        if key not in cache:
            cache[key]=FIT['transform'](cel,angle,False)
        rotated=cache[key]
        for shift,scale,axes in (((0,0),1,(1,1)),((0,0),.96,(1,1)),((0,0),.92,(1,1)),
                ((-1,0),1,(.96,1)),((1,0),1,(.96,1)),((0,-1),1,(1,.96)),((0,1),1,(1,.96)),
                ((-2,0),.94,(1,1)),((2,0),.94,(1,1)),((0,-2),.94,(1,1)),((0,2),.94,(1,1)),
                ((0,0),1,(.84,.92)),((0,0),1,(.94,.84)),((0,0),1,(.86,1)),((0,0),1,(1,.86))):
            candidate=FIT['pose_window'](rotated,old.size,mount,3.4,shift,scale,axes)
            if candidate is None:
                continue
            score=FIT['evaluate'](candidate,silhouette,rules,row['pixelMode'])
            detail={'mount':'independent painted view','nativeWindow':mount,'angle':angle,'scale':scale,'axes':axes,'shift':shift}
            if score is None:
                rejected.append((FIT['evaluate'](candidate,silhouette,(),row['pixelMode']),candidate,detail))
                continue
            objective=score-.0009*abs(angle-anchor)-.002*(abs(shift[0])+abs(shift[1]))
            if best is None or objective>best[0]:
                best=(objective,score,candidate,detail)
        if best is not None and best[1]>=.72:
            break
    if best is None or best[1]<.54:
        for axis in ('row','column'):
            for angle in (anchor,turn,turn-12,turn+12):
                for intensity in (.91,1,1.08):
                    candidate=HELD['contoured_art'](cel,old,angle,False,axis,True,intensity)
                    score=FIT['evaluate'](candidate,silhouette,rules,row['pixelMode'])
                    detail={'mount':'directional painted fabric projected along the moving envelope',
                            'nativeWindow':mount,'angle':angle,'axis':axis,'scale':intensity}
                    if score is None:
                        rejected.append((FIT['evaluate'](candidate,silhouette,(),row['pixelMode']),candidate,detail))
                    elif best is None or score-.018>best[0]:
                        best=(score-.018,score,candidate,detail)
    if item==4436 and (best is None or best[1]<.42):
        for axis in ('row','column'):
            for angle in (anchor,turn,turn-5,turn+5,turn-17,turn+17):
                for intensity in (.78,.85,.95,1.035,1.15):
                    candidate=HELD['contoured_art'](cel,old,angle,False,axis,False,intensity)
                    score=FIT['evaluate'](candidate,silhouette,rules,row['pixelMode'])
                    detail={'mount':'thin silk turns within the visible curl envelope','nativeWindow':mount,
                            'angle':angle,'axis':axis,'scale':intensity}
                    if score is None:
                        rejected.append((FIT['evaluate'](candidate,silhouette,(),row['pixelMode']),candidate,detail))
                    elif best is None or score>max(.40,best[1]):
                        best=(score,score,candidate,detail)
                if best is not None and best[1]>=.44:
                    break
            if best is not None and best[1]>=.44:
                break
    if best is None or best[1]<.40:
        for _,candidate,detail in sorted(rejected,key=lambda trial:trial[0],reverse=True)[:12]:
            cleared=FIT['clear_face_edge'](candidate,rules,row['pixelMode'])
            if cleared is None:
                continue
            safe=FIT['evaluate'](cleared,silhouette,rules,row['pixelMode'])
            if safe is not None and safe>=.40:
                best=(safe,safe,cleared,{**detail,'faceEdgeTrim':True})
                break
    if best is None or best[1]<.40:
        score='untestable' if best is None else f'{best[1]:.3f}'
        raise ValueError(f'Frame {row["index"]}: the full authored turn needs a better native silhouette ({score})')
    _,score,picture,detail=best
    return picture,{**detail,'silhouetteScore':round(score,4)}


def frame_links(images):
    aliases,links={},{}
    for index,image in images.items():
        existing=aliases.setdefault((image.size,image.tobytes()),index)
        opposite=images.get(index-12)
        if existing!=index:
            root,reflection,_=links[existing]
        elif 12<=index<18 and opposite is not None and image.size==opposite.size and image.tobytes()==ImageOps.mirror(opposite).tobytes():
            root=links[index-12][0]
            reflection=True
        else:
            root,reflection=index,False
        links[index]=root,reflection,existing
    return links


def render(raw,item,directions,actors,layers):
    meta,_=CODEC['inspect_native'](raw,metadata_only=True)
    rows=[r for r in meta['frames'] if not r['empty']]
    if (meta['declaredCanvas'],meta['directions'],meta['frameCount'],meta['trailingByteLength'])!=([100,100],4,24,0):
        raise ValueError('An alternate native envelope needs its own paint registration')
    old={r['index']:CODEC['decode_native_frame'](raw,r) for r in rows}
    links=frame_links(old)
    limits=FIT['alpha_limits'](rows,old,6,links,actors,layers)
    poses,timing,cache={},{},{}
    for row in rows:
        i=row['index']
        if links[i][0]!=i:
            continue
        view,phase=divmod(i,6)
        sprite,placement=fit(directions[view],old[i],row,item,view,phase,limits.get(i,()),cache)
        poses[i]=BACK['BACK']['light'](sprite,phase,view)
        timing[i]=placement
    native_map={i:ImageOps.mirror(poses[root]) if reflected else poses[root] for i,(root,reflected,_) in links.items()}
    encoded,decoded,images=CODEC['replace_frames'](raw,native_map)
    if IO['framing'](raw,rows)!=IO['framing'](encoded,[f for f in decoded['frames'] if not f['empty']]):
        raise ValueError('A native nonpixel byte changed')
    emitted,notes,aliases={},{},{}
    for row,image in images:
        i=row['index']
        root,reflected,prior=links[i]
        if aliases.setdefault((image.size,image.tobytes()),i)!=prior:
            raise ValueError(f'Frame {i}: original reuse relation changed')
        if reflected and image.tobytes()!=ImageOps.mirror(emitted[root]).tobytes():
            raise ValueError(f'Frame {i}: original east-west relation changed')
        outline=[MASK(old[i],level) for level in VISIBLE]
        overlap=BACK['silhouette_score'](outline,image)
        if outline[0].getbbox() and overlap<.40:
            raise ValueError(f'Frame {i}: decoded silhouette registered below 0.40')
        if i==root and FIT['evaluate'](image,outline,limits.get(root,()),8) is None:
            raise ValueError(f'Frame {i}: decoded face coverage grew')
        emitted[i]=image
        notes[i]={'index':i,'offset':row['frameOffset'],'overlap':round(overlap,4),'repeatOf':prior,
                  'mirrorOf':root if reflected else None,'placement':timing[root],
                  'faceTests':[{'actor':name,'alpha':threshold,'sourceMax':before,
                    'outputOverlap':ImageChops.darker(MASK(emitted[root],threshold),mask).histogram()[255]}
                    for name,threshold,mask,before in limits.get(root,())]}
    return encoded,meta,emitted,list(notes.values())


def phase_contact(item,meta,frames,actor,layers):
    out=Image.new('RGB',(612,438),'#314e3d')
    text=ImageDraw.Draw(out)
    for view,direction in enumerate(SHARED['DIRECTIONS']):
        for phase in range(6):
            index=view*6+phase
            assets={key:actor[key][index] for key in ('leg','cloth','face','hair','cap') if key in actor}
            if index in frames:
                assets['attachment']=meta['frames'][index]['frameOffset'],frames[index]
            original=Image.new('RGBA',(100,100),'#426551')
            for key in sorted(assets,key=layers[direction].get):
                offset,image=assets[key]
                original.alpha_composite(image,tuple(offset))
            x,y=phase*102+1,view*109+10
            out.paste(original,(x,y))
            text.text((x+1,y-10),f'{item} {direction} {phase}',fill='#ffedc3')
    return out


def build(snapshot,check):
    registry=IO['read'](BACK['CATALOG'])
    catalog={r['item_id']:r for r in registry['items']}
    icons={r['nativePath']:r for r in IO['read'](FIT['ICON_MANIFEST'])['items']}
    actors=SHARED['load_actors'](IO['read'](HALO['SOURCE'])['previewRoleLayers'])
    path=HERE/'selection.json'
    plan=select(snapshot,catalog,icons) if snapshot else IO['read'](path)
    selected=IO['json_write'](path,plan,check)
    files,source,old,built,holds,gallery=[],[],{},[],[],[]
    with ZipFile(SHARED['ARCHIVE']) as z:
        prefix=SHARED['PREFIX']
        if IO['digest'](z.read(registry['sourceMember']))!=registry['sourceMemberSha256']:
            raise ValueError('Native item registry changed')
        depth_path=BACK['BACK']['LAYER_PATH']
        raw_layers=z.read(prefix+depth_path)
        conf=ConfigParser(interpolation=None)
        conf.read_string(raw_layers.decode('gb18030'))
        layers={action:{view:{label:conf.getint(action,f'{key}_z_{view}') for label,key in
            (('leg','leg'),('cloth','cloth'),('face','face'),('hair','hair'),('cap','cap'),('attachment','npack'))}
            for view in SHARED['DIRECTIONS']} for action in ('stand','walk')}
        shop=z.read(SHOP['SHOP']); offers,_=SHOP['shop_routes'](shop)
        packed={v['path'].replace('\\','/').casefold() for v in READER.parse_index(z.read(prefix+'data/object.idx'),
            z.getinfo(prefix+'data/object.pkg').file_size)['entries']}
        for entry in plan['items']:
            i=entry['itemId']; route=entry['nativePaths']
            if i in VISUAL_HOLDS:
                holds.append({'itemId':i,'nativePaths':route,'review':VISUAL_HOLDS[i]})
                continue
            if i not in offers or any(n.casefold() in packed for n in route):
                raise ValueError(f'{i}: real commodity or loose nPack registration changed')
            pair=[]
            known={}
            try:
                pieces,art=authored(entry,icons)
                for native_path in route:
                    raw=z.read(prefix+native_path)
                    action=Path(native_path).stem.rsplit('_',1)[-1]
                    bank=(IO['digest'](raw),repr(layers[action]))
                    if bank not in known:
                        known[bank]=render(raw,i,pieces,actors,layers[action])
                    pair.append((native_path,action,raw,*known[bank]))
            except ValueError as why:
                holds.append({'itemId':i,'nativePaths':route,'review':str(why)})
                continue
            folder=HERE/str(i)
            directions=[IO['png_write'](folder/f'view-{angle}.png',picture,check)
                        for angle,picture in zip('enws',pieces,strict=True)]
            proof=[]
            for native_path,action,raw,new,meta,frames,notes in pair:
                folder_action=folder/action
                pin={'nativePath':native_path,'sourceSha256':IO['digest'](raw),'sourcePacked':False,'sourceLoose':True}
                item_file=IO['write'](folder_action/Path(native_path).name,new,check)
                cells=[{'index':index,**IO['png_write'](folder_action/f'{index:02}.png',frame,check)}
                       for index,frame in frames.items()]
                files.append({**pin,**item_file,'frames':cells})
                source.append({**pin,'metadata':meta})
                old[native_path]=raw
                contact=phase_contact(i,meta,frames,actors['Zhao Yun'],layers[action])
                reference=IO['png_write'](folder/f'{action}-contact.png',contact,check)
                proof.append({'nativePath':native_path,'frames':notes,'contact':reference})
            _,_,_,_,m,stills,_=pair[0]
            gallery.append((i,m,stills))
            built.append({'itemId':i,'originalArt':art,'views':directions,'actions':proof,'offers':offers[i]})
    previews=[IO['png_write'](HERE/'preview'/f'{i//6+1:02}.png',FIT['contact'](gallery[i:i+6],actors,layers['stand']),check)
              for i in range(0,len(gallery),6)]
    evidence=IO['json_write'](HERE/'render-evidence.json',{'selection':selected,'items':built,'pending':holds,
                 'mountDepth':{'nativePath':depth_path,'sha256':IO['digest'](raw_layers),'layers':layers},
                 'shopSha256':IO['digest'](shop),'preview':previews,'nativeRuntimeVerified':False},check)
    contract=IO['json_write'](HERE/'source-contract.json',{'sourceArchiveSha256':registry['sourceArchiveSha256'],
                             'items':source},check)
    manifest=HERE/'manifest.json'
    receipt=IO['json_write'](manifest,{'schemaVersion':1,'purpose':__doc__,'sourceContract':contract,
                                      'renderEvidence':evidence,'items':files},check)
    print(f'{len(built)} original nPack mounts / {len(files)} native paths / {sum(len(x["frames"]) for x in files)} frames')
    for review in holds:
        print(review['itemId'],review['review'])
    return manifest,receipt,old,files


if __name__=='__main__':
    command=argparse.ArgumentParser(description=__doc__)
    command.add_argument('--from-readback',type=Path)
    command.add_argument('--check',action='store_true')
    command.add_argument('--fixture',action='store_true')
    options=command.parse_args()
    output=build(options.from_readback,options.check)
    if options.fixture and output[3]:
        WORLD['exercise'](*output,options.check)
