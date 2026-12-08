"""Build distinct side and reverse mounts for the original festival hats."""

import argparse
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps


HERE = Path(__file__).resolve().parent
MOUNT = runpy.run_path(str(HERE.parent/'spring-native-festival-caps-mount-calibration-v1/prepare.py'))
CLEARANCE,ADJUST,FOLLOW,CAP,HEAD,IO,CODEC,READER,WARDROBE,SHOP = (MOUNT[k] for k in
    ('CLEARANCE','ADJUST','FOLLOW','CAP','HEAD','IO','CODEC','READER','WARDROBE','SHOP'))
ITEMS = (1222,1300,1301,1450,1473,1628,1876,1879,1883,1884,1885,1886,1887,2142,3948,4197)
VISUAL_HOLDS = {
    1879:'Side textile arch follows the ear instead of lying across the forehead',
    1884:'Profile headband has a visible gap at the near earcup',
}


def finished(source, parts):
    return ADJUST['trim'](MOUNT['span'](source,parts))


def side_by_parts(source, face_box=(0,0,69,100), face_slot=(0,0,88,100), near_box=(70,27,100,94),
                  near_slot=(67,27,100,94)):
    return finished(source,[(face_box,face_slot,False),(near_box,near_slot,True)])


def back_panel(source, texture, silhouette, details, rounded=True):
    rear=MOUNT['painted_cell'](source,texture,silhouette,rounded)
    rear.alpha_composite(MOUNT['span'](source,details))
    return ADJUST['trim'](rear)


def ornate_helm(source, item):
    if item==1222:
        side=side_by_parts(source,(0,0,70,100),(1,0,89,100),(70,19,100,95),(61,20,100,95))
        rear=back_panel(source,(18,24,38,43),(4,11,96,99),[
            ((40,0,63,35),(37,0,65,37),True),((0,41,28,97),(0,45,28,98),False),
            ((72,41,100,97),(72,45,100,98),False)])
    else:
        side=side_by_parts(source,(0,0,64,100),(0,0,88,100),(65,29,100,84),(60,28,100,84))
        rear=back_panel(source,(26,10,43,42),(6,5,94,95),[
            ((0,18,25,88),(0,18,26,87),False),((75,18,100,88),(74,18,100,87),False),
            ((27,4,46,16),(30,1,68,20),True)])
    return side,rear,'Separate rear shell, turning original metallic edge and projected near cheek guard'


def fur_caps(source,item):
    if item==1300:
        side=side_by_parts(source,(0,0,66,100),(1,0,91,100),(66,0,97,57),(61,10,87,63))
        rear=back_panel(source,(13,52,22,72),(5,30,95,100),[
            ((2,0,45,35),(7,0,44,44),True),((54,0,96,35),(56,0,93,44),True)])
    elif item==1301:
        side=side_by_parts(source,(0,0,65,100),(0,0,90,100),(69,17,100,69),(62,16,100,73))
        rear=back_panel(source,(37,19,63,43),(5,21,95,99),[
            ((17,1,81,36),(17,0,83,37),True),((0,19,30,66),(0,22,26,65),True),
            ((70,19,100,66),(74,22,100,65),True)])
    elif item==1473:
        side=finished(source,[((0,2,67,100),(0,0,94,100),False),((67,0,99,48),(60,2,95,53),False)])
        rear=back_panel(source,(38,17,55,37),[(6,38),(17,23),(36,15),(63,16),(86,28),(95,42),
                                             (91,74),(82,89),(66,97),(44,98),(21,87),(10,73)],
                        [((70,0,99,34),(66,6,95,44),True)],False)
    else:
        side=finished(source,[((0,0,64,100),(0,0,96,100),False),((66,17,98,95),(70,30,100,96),True)])
        rear=back_panel(source,(31,20,63,34),(5,15,95,74),[
            ((17,0,89,36),(9,0,91,34),True),((0,43,24,100),(1,43,25,100),True),
            ((73,43,100,100),(75,43,99,100),True)])
    return side,rear,'Original loops, ears or feathers turn over a rear fill without front eyes or face ornament'


def tied_caps(source,item):
    if item==1450:
        side=finished(source,[((0,0,70,59),(0,0,91,79),False),((0,15,33,100),(61,7,100,100),True)])
        rear=back_panel(source,(37,12,61,35),(8,1,92,79),[
            ((0,0,33,100),(0,5,30,100),False),((68,0,100,100),(70,5,100,100),False)])
    elif item==1628:
        side=side_by_parts(source,(0,0,69,100),(0,0,88,94),(64,18,100,91),(63,23,100,100))
        rear=back_panel(source,(24,19,48,42),(9,1,91,75),[
            ((0,48,64,94),(0,47,75,100),True),((48,27,100,100),(57,37,100,100),True),
            ((41,1,74,29),(33,0,68,32),True)])
    elif item==1879:
        strip=source.crop(ADJUST['rect']((40,17,55,50)))
        side=Image.new('RGBA',source.size)
        fold=strip.resize((105,65),Image.Resampling.BICUBIC)
        fold.putalpha(fold.getchannel('A').point(lambda a:round(a*.96)))
        ADJUST['paste'](side,source,(0,0,100,65),(0,0,100,77),True)
        side.alpha_composite(fold.rotate(28,Image.Resampling.BICUBIC,expand=True),(3,66))
        rear=finished(source,[((0,0,100,69),(0,0,100,44),True)])
        framed=Image.new('RGBA',source.size)
        framed.alpha_composite(rear.resize((290,126),Image.Resampling.BICUBIC),(5,0))
        fold=strip.resize((47,138),Image.Resampling.BICUBIC)
        for x,turn in ((97,-20),(143,23)):
            laid=fold.rotate(turn,Image.Resampling.BICUBIC,expand=True)
            framed.alpha_composite(laid,(x,85))
        rear=ADJUST['trim'](framed)
        side=ADJUST['trim'](side)
    else:
        side=side_by_parts(source,(0,0,69,100),(0,0,92,94),(67,0,100,81),(71,0,100,100))
        rear=back_panel(source,(26,12,53,39),(10,7,90,73),[
            ((0,30,100,72),(0,38,100,75),True),((67,0,100,79),(64,0,100,95),False),
            ((0,63,21,100),(9,56,18,100),True),((78,63,100,100),(82,57,91,100),True)])
    return side,rear,'Original cloth or fiber panels and independently positioned knot, trim and tassels'


def open_snap_cap(source,item):
    if item==1883:
        # The original points backward, so retain the real metal closure in the north slot.
        front=back_panel(source,(56,25,72,48),(4,1,96,97),[
            ((0,45,31,96),(0,47,31,98),False),((69,46,100,96),(69,46,100,98),False),
            ((8,5,98,56),(8,0,98,53),True)])
        silhouette=[(2,56),(8,32),(23,14),(42,3),(66,8),(81,23),(88,47),(84,66),(92,77),(99,89),
                    (86,97),(71,86),(60,68),(45,59),(28,62),(12,78),(2,91)]
        side=back_panel(source,(25,32,43,53),silhouette,
                        [((83,45,100,92),(79,41,100,98),False)],False)
        return side,source,front,'Original snap closure faces rearward and the front is covered by the same woven panels'
    if item==1885:
        side=side_by_parts(source,(0,0,74,100),(0,0,93,100),(65,0,99,97),(68,1,100,99))
        rear=back_panel(source,(19,19,44,50),(3,3,97,88),[
            ((25,57,71,70),(13,49,89,69),True),((8,72,95,99),(0,58,100,86),True)])
        return side,rear,source,'Original pinstripe in an independent back panel, with the flower facing forward'

    contour=[(0,58),(6,32),(18,18),(32,9),(47,4),(61,9),(75,17),(87,34),(93,57),(98,67),(100,83),
             (97,91),(86,94),(83,69),(72,54),(58,48),(46,53),(30,64),(16,83),(2,96)]
    tip=(2,71,45,94) if item==1876 else (3,67,40,80)
    sample=(84,25,94,57) if item==1887 else (79,20,88,49)
    side=finished(source,[((0,0,70,100),(0,0,86,100),False),((66,0,100,94),(66,0,100,97),False)])
    rear=MOUNT['painted_cell'](source,sample,contour,False)
    details=MOUNT['span'](source,[(tip,(78,57,100,93),True),((84,25,96,56),(0,24,36,74),True)])
    details.putalpha(ImageChops.multiply(details.getchannel('A'),rear.getchannel('A')))
    rear.alpha_composite(details)
    if item==1876:
        ADJUST['paste'](rear,source,(77,49,100,100),(63,39,92,97),True)
    return side,ADJUST['trim'](rear),source,'Original back cloth, opening and partial view of the far visor'


def headphone(source):
    paper=Image.new('RGBA',source.size)
    ribbon=source.crop(ADJUST['rect']((39,18,52,24))).convert('RGB').resize(paper.size,Image.Resampling.BICUBIC).convert('RGBA')
    ring=Image.new('L',paper.size)
    ImageDraw.Draw(ring).arc((41,7,288,205),193,285,fill=255,width=23)
    ribbon.putalpha(ring.filter(ImageFilter.GaussianBlur(1.2)))
    paper.alpha_composite(ribbon)
    paper.alpha_composite(MOUNT['span'](source,[((0,46,36,100),(6,35,71,100),False),
                                                ((0,2,18,41),(0,1,25,37),False)]))
    side=ADJUST['trim'](paper)
    rear=finished(source,[((3,8,97,97),(3,0,97,100),True)])
    return side,rear,'Single near earpiece in profile, original curved headband across the back'


def artwork(item, icon):
    views,origin=FOLLOW['cap_art'](item,icon)
    front=CLEARANCE['prepared_source'](views[3])
    if item in (1222,2142):
        side,rear,technique=ornate_helm(front,item)
    elif item in (1300,1301,1473,4197):
        side,rear,technique=fur_caps(front,item)
    elif item in (1450,1628,1879,3948):
        side,rear,technique=tied_caps(front,item)
    elif item==1884:
        side,rear,technique=headphone(front)
    else:
        side,rear,front,technique=open_snap_cap(front,item)
    return [side,rear,ImageOps.mirror(side),front],{**origin,'authoredProjection':technique}


def package(snapshot, check):
    inventory=IO['read'](HEAD['CATALOG'])
    registry={row['item_id']:row for row in inventory['items']}
    layer=IO['read'](CAP['REGISTER'])
    actors=WARDROBE['load_actors'](layer['actorLayers'])
    samples=CAP['fixed_actor_samples'](actors)
    icons=FOLLOW['icon_records']()
    selection_path=HERE/'selection.json'
    if snapshot:
        seen={row['nativePath'].casefold():row['installedSha256'] for row in IO['read'](snapshot)['resources']}
        requested=[]
        for item in ITEMS:
            native=FOLLOW['world_paths'](registry[item])
            icon=icons[item]
            if any(path.casefold() in seen for path in native) or seen.get(icon['nativePath'].casefold())!=icon['sha256']:
                raise ValueError(f'{item}: native appearance coverage or exact original icon differs')
            requested.append({'itemId':item,'resourceId':registry[item]['resource_id'],'paths':native,'iconSha256':icon['sha256']})
        selection={'basis':IO['record'](snapshot.resolve()),'items':requested}
    else:
        selection=IO['read'](selection_path)
    pinned=IO['json_write'](selection_path,selection,check)
    built,held,files,contracts,originals=[],[],[],[],{}
    with ZipFile(HEAD['ARCHIVE']) as archive:
        base=HEAD['PREFIX']
        pins={inventory['sourceMember']:inventory['sourceMemberSha256'],
              base+CAP['CAP']['Z_INI']:layer['layerDepthConfig']['sha256'],
              base+CAP['CAP']['Z_CFG']:layer['compiledLayerSha256']}
        if any(IO['digest'](archive.read(path))!=pin for path,pin in pins.items()):
            raise ValueError('Pinned catalog or native world draw order changed')
        packed={entry['path'].replace('\\','/').casefold() for entry in READER.parse_index(
            archive.read(base+'data/object.idx'),archive.getinfo(base+'data/object.pkg').file_size)['entries']}
        commodity=archive.read(SHOP['SHOP'])
        offers,_=SHOP['shop_routes'](commodity)
        for entry in selection['items']:
            item=entry['itemId']
            if item in VISUAL_HOLDS:
                held.append({**entry,'reason':VISUAL_HOLDS[item]})
                continue
            try:
                original,metadata=FOLLOW['inspect_world'](archive,entry,registry[item],packed)
                if item not in offers or icons[item]['sha256']!=entry['iconSha256']:
                    raise ValueError('The exact original icon or real commodity route differs')
                views,provenance=artwork(item,icons[item])
                old,repeats,mirrors=CAP['repeat_and_mirror'](original,metadata)
                new,poses,verification=MOUNT['register'](item,metadata,old,repeats,mirrors,samples,views)
                compiled,decoded,rgba=CODEC['replace_frames'](original,new)
                if IO['framing'](original,metadata['frames'])!=IO['framing'](compiled,decoded['frames']):
                    raise ValueError('Original native frame structure changed')
                pictures=[image for _,image in rgba]
                measurements=CAP['verify_pixels'](item,pictures,repeats,mirrors,verification)
            except ValueError as error:
                held.append({**entry,'reason':str(error)})
                continue
            out=HERE/str(item)
            preview=CAP['native_preview'](item,pictures,metadata['frames'],metadata,actors,layer['registration']['layerOrders'])
            contact=IO['png_write'](out/'native-contact.png',preview,check)
            angles=[IO['png_write'](out/f'view-{direction}.png',cel,check)
                    for direction,cel in zip('enws',views,strict=True)]
            frames=[{'index':i,**IO['png_write'](out/'frames'/f'{i:02}.png',im,check)} for i,im in enumerate(pictures)]
            for path in entry['paths']:
                pin={'nativePath':path,'sourceSha256':IO['digest'](original),'sourceLoose':True,'sourcePacked':False}
                files.append({**pin,**IO['write'](out/Path(path).name,compiled,check),'frames':frames})
                contracts.append({**pin,'metadata':metadata})
                originals[path]=original
            built.append({'itemId':item,'contact':contact,'views':angles,'fit':poses,'faceAndHair':measurements,
                          'commodityRoutes':offers[item],**provenance})
    render=IO['json_write'](HERE/'render-evidence.json',{'schemaVersion':1,'selection':pinned,'items':built,
                        'pending':held,'sourceCommoditySha256':IO['digest'](commodity),'nativeRuntimeVerified':False},check)
    overlay=HERE/'overlay'
    contract=IO['json_write'](overlay/'source-contract.json',{'schemaVersion':1,
                            'sourceArchiveSha256':inventory['sourceArchiveSha256'],'items':contracts},check)
    manifest=overlay/'manifest.json'
    receipt=IO['json_write'](manifest,{'schemaVersion':1,'purpose':__doc__,'sourceContract':contract,
                              'renderEvidence':render,'items':files},check)
    print(f'{len(built)} native cap designs / {len(files)} files / {sum(len(row["frames"]) for row in files)} occupied frames')
    for entry in held:
        print(entry['itemId'],entry['reason'])
    return manifest,receipt,originals,files


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-readback',type=Path)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    flags=parser.parse_args()
    result=package(flags.from_readback,flags.check)
    if flags.fixture and result[3]:
        CAP['exercise'](*result,flags.check)
