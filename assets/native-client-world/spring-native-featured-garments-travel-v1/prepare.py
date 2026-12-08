"""Register four original travel garments, preserving native clothing windows and pose relations."""

import argparse
from configparser import RawConfigParser
from dataclasses import dataclass
import json
from pathlib import Path
import re
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageEnhance, ImageOps


HERE = Path(__file__).resolve().parent
BUBBLES = runpy.run_path(str(HERE.parent/'spring-native-featured-bubbles-first-v1/prepare.py'))
ROOT, IO, NATIVE, READER, SOURCE, CATALOG, PREFIX, SHOP, SHOP_SHA = (
    BUBBLES[key] for key in ('ROOT','IO','NATIVE','READER','SOURCE','CATALOG','PREFIX','SHOP','SHOP_SHA')
)
STYLE = HERE.parent/'spring-native-body-adornment-motion-v1/coat-master.png'
ICON_ART = ROOT/'assets/native-client-ui/cladorn-extra-v1/painted-cells'
MIRROR = Image.Transpose.FLIP_LEFT_RIGHT
ROWS = (0,1,0,2)
WALK_PHASES = (0,1,2,0,3,4)


@dataclass(frozen=True)
class Garment:
    item: int
    resource: int
    cell: int
    icon_sha: str
    stand_count: int
    hashes: dict[str, str]

    def path(self, action):
        return f'object/cladorn/cladorn{self.resource}_{action}.img'


ITEMS = (
    Garment(4694,549,339,'e05484ba3675c1bf8eaeb0afb7bc0562c72ca6573bbace7d276da50b55716671',4,{
        'stand':'2e9cbcf4a7dcf9bca735899124b4b7388833fe88a709383d3f32cc4002f72329',
        'walk':'c689ec255dff45c8bb6e847cf7faec7cb03d30a8da2f8d24867eb9fe561da46e',
    }),
    Garment(4693,548,338,'e57537169dd910f616e6d0c788f5ea6fae61d7688bdd2f3066ebf4492306a10e',16,{
        'stand':'1a8518e95766b93445deb53a6f48d2743c6d6ee25c38f10393287011981a1ad7',
        'walk':'980cc475a504275ee4c39dd78f8f2f9bc48e7b9a7dd811dd1a7a87df8a970a73',
    }),
    Garment(4692,547,337,'c62b96d18316f90c0719da57b66e5fe615ee0926561f6f77a6f6cc9ab665af51',4,{
        'stand':'1c19e177a49c616696c4898185ff7e8015b8c35c409b485e2c29d99d5f9c10fb',
        'walk':'191037967702562fb463c677fbaf3b278fd80f1e8892460dbfe3983e730b0188',
    }),
    Garment(4691,546,336,'dd0fec4dfd265c42652321d469087e32453d31e70f2a2ca99af1c910cf38b18d',4,{
        'stand':'84cae74fd32219b8bdf80625be0f596748b719c54519975aa97037022f73a780',
        'walk':'e6db7d2fd2cac49de7938be5a04843d16b2528ffba7c253e032a63a6cf0d8f28',
        'stand_m':'44ccedf56a1b06952b63ddc76b1f15b5665c35d958c0f69bfc2619d3265eb371',
        'walk_m':'32e4d0550227cd5365c08bf0e9b735ca3b23f1b3e17577376bffe27e9f7c7ddd',
    }),
)


def capture():
    pinned = IO['read'](CATALOG)
    with ZipFile(SOURCE) as archive:
        registry = archive.read(pinned['sourceMember'])
        shop = archive.read(SHOP)
        if (IO['digest'](registry), IO['digest'](shop)) != (pinned['sourceMemberSha256'], SHOP_SHA):
            raise ValueError('Native wardrobe commerce source changed')
        restoration = json.loads(registry)
        item_index = {row['item_id']: row for row in restoration['items']}
        catalog = RawConfigParser(strict=False, interpolation=None)
        catalog.read_string(shop.decode('gb18030').replace('\r','\n'))
        if catalog.getint('public','version') != restoration['commodity_config_version']:
            raise ValueError('Wardrobe store config version changed')
        stock_pkg_len = archive.getinfo(PREFIX+'data/object.pkg').file_size
        entries = {row['path'].replace('\\','/').casefold() for row in
                   READER.parse_index(archive.read(PREFIX+'data/object.idx'), stock_pkg_len)['entries']}
        goods, originals = [], {}
        for entry in ITEMS:
            rank = f'COMMODITY.{entry.item-1865}'
            retail = catalog[rank]
            registered = item_index[entry.item]
            if (retail.getint('commodityid'), retail.getint('item.1.id'), retail.getint('commoditytype'),
                    registered['category'], registered['resource_id']) != (entry.item,entry.item,1028,'cladorn',entry.resource):
                raise ValueError(f'Store item {entry.item} native route changed')
            routes = []
            for action, expected in entry.hashes.items():
                native = entry.path(action)
                if native in entries or native not in registered['installed_files']:
                    raise ValueError(f'Store wardrobe target changed or became shadowed: {native}')
                raw = archive.read(PREFIX+native)
                if IO['digest'](raw) != expected:
                    raise ValueError(f'Original wardrobe payload changed: {native}')
                originals[native] = raw
                routes.append(native)
            goods.append({'itemId':entry.item,'resourceId':entry.resource,'shopSection':rank,
                          'shopName':retail['commodityname'],'nativePaths':routes,
                          'iconPath':f'res/uiRes/icon/cladorn/cladorn{entry.resource}.img'})
    return originals, {'schemaVersion':1,'shopMember':SHOP,'fixedShopSha256':SHOP_SHA,
        'restoredItemIndex':IO['record'](CATALOG),'restorationArchiveMemberSha256':pinned['sourceMemberSha256'],'items':goods}


def artwork(entry, check):
    master = HERE/f'{entry.item}-master.png'
    submission = HERE/f'{entry.item}-tool-output.txt'
    provider_output = submission.read_text(encoding='ascii').strip()
    authored_icon = ICON_ART/f'class-{entry.cell}.png'
    icon_record = IO['record'](authored_icon)
    if icon_record['sha256'] != entry.icon_sha or not re.fullmatch(r'exec-[a-f0-9-]{36}\.png',provider_output):
        raise ValueError(f'Existing identity artwork or generation filename missing for {entry.item}')
    stamp = re.search(rb'c2pa\.created[^\d]{1,16}(20[\d:T.Z-]+Z)',master.read_bytes())
    if stamp is None:
        raise ValueError(f'Original artwork metadata is missing for {entry.item}')
    cels, evidence = [], []
    with Image.open(master) as atlas:
        width,height = atlas.size
        if atlas.mode!='RGBA' or atlas.getchannel('A').getextrema()[0] != 0:
            raise ValueError(f'{entry.item} returned without genuine transparent art')
        for i in range(15):
            row,col = divmod(i,5)
            x,y = col*width//5,row*height//3
            sprite = atlas.crop((x,y,(col+1)*width//5,(row+1)*height//3))
            alpha = sprite.getchannel('A').point(lambda value:max(0,min(255,round((value-99)*255/148))))
            bbox = alpha.point(lambda a:255 if a>=36 else 0).getbbox()
            if bbox is None or min(*bbox[:2],sprite.width-bbox[2],sprite.height-bbox[3])<2:
                raise ValueError(f'Artwork is empty or clips into its atlas gutter at {entry.item}/{i}')
            sprite.putalpha(alpha)
            cels.append(sprite.crop(bbox))
            evidence.append({'cell':i,'cropLTRB':[x+bbox[0],y+bbox[1],x+bbox[2],y+bbox[3]]})
    record = IO['json_write'](master.with_suffix('.png.generation.json'), {
        **IO['record'](master),'provider':'built-in image_gen','reportedModel':None,'reportedQuality':None,
        'reportedOutput':provider_output,'timestampUtc':stamp[1].decode(),'transparentBackgroundRequested':True,
        'actualReferences':[icon_record,IO['record'](STYLE)],'providerOutputReceipt':IO['record'](submission),
        'prompt':IO['record'](HERE/f'{entry.item}-prompt.txt'),'sheetSizeWH':[width,height],'cels':evidence,
    },check)
    return cels,record


def raster_key(image):
    return image.size,image.tobytes()


def cel_for(entry, action, index):
    if action.startswith('stand'):
        direction,phase = divmod(index,entry.stand_count//4)
        cel = ROWS[direction]*5+(0 if phase<2 else 3)
    else:
        direction,phase = divmod(index,6)
        cel = ROWS[direction]*5+WALK_PHASES[phase]
    return cel,direction


def fit(art, original, gray):
    # Use only the fixed frame's geometric support. The output alpha comes from the new painting.
    bounds = IO['alpha'](original,32)['bounds']
    if bounds is None:
        raise ValueError('The source wearable frame is empty')
    left,top,right,bottom = bounds
    ink = art.convert('RGBa').resize((right-left,bottom-top),Image.Resampling.LANCZOS).convert('RGBA')
    if gray:
        brightness = ImageOps.grayscale(ink).point(lambda v: round(12+v*.85))
        ink = Image.merge('RGBA',(brightness,brightness,brightness,ink.getchannel('A')))
    canvas = Image.new('RGBA',original.size)
    canvas.alpha_composite(ink,(left,top))
    return canvas,bounds


def relation(images, seen, seen_flipped):
    keys, flipped_keys = [raster_key(frame) for frame in images], [raster_key(frame.transpose(MIRROR)) for frame in images]
    canonical, reflections = [], []
    for image_key, reflected_key, label in zip(keys,flipped_keys,range(len(keys)),strict=True):
        canonical.append(seen.setdefault(image_key,label))
        reflections.append(seen_flipped.get(image_key))
        seen_flipped.setdefault(reflected_key,label)
    return canonical,reflections


def bank(entry, action, raw, cels, artwork_cache, current, check):
    metadata,_ = NATIVE['inspect_native'](raw,metadata_only=True)
    slots = metadata['frames']
    stand, gray = action.startswith('stand'), action.endswith('_m')
    expected = entry.stand_count if stand else 24
    mode = 3 if gray else 8
    if (metadata['declaredCanvas']!=[100,100] or metadata['directions']!=4 or len(slots)!=expected
            or metadata['trailingByteLength']!=0 or not metadata['strictDeclaredStructureAccepted']
            or any(slot['empty'] or slot['pixelMode']!=mode for slot in slots)):
        raise ValueError(f'Native wardrobe source geometry changed for {entry.item}/{action}')
    originals = [NATIVE['decode_native_frame'](raw,slot) for slot in slots]
    own, adjustments = {}, {}
    for slot,old in zip(slots,originals,strict=True):
        n = slot['index']
        key, flipped = raster_key(old), raster_key(old.transpose(MIRROR))
        prior = artwork_cache.get(key)
        if prior is not None:
            own[n] = prior[0]
            adjustments[n] = {'reusedFrom':prior[1]}
            continue
        mate = artwork_cache.get(flipped)
        if mate is not None:
            own[n] = mate[0].transpose(MIRROR)
            adjustments[n] = {'mirroredFrom':mate[1]}
        else:
            cell,direction = cel_for(entry,action,n)
            art = cels[cell].transpose(MIRROR) if direction==2 else cels[cell]
            if entry.item==4693 and action=='walk' and n in (0,12):
                # The river robe has an independent walking contact at the same shoulder window as its standing pose.
                lit = ImageEnhance.Brightness(art.convert('RGB')).enhance(1.055)
                lit.putalpha(art.getchannel('A'))
                art = lit
            own[n],box = fit(art,old,gray)
            adjustments[n] = {'artCel':cell,'stockSupportAlpha32':box}
            if key == flipped:
                # Exactly symmetric stock poses also alias their left/right raster at rest.
                art = own[n]
                middle = (art.width + 1) // 2
                half = art.crop((0,0,middle,art.height)).transpose(MIRROR)
                art.paste(half,(art.width-middle,0))
                adjustments[n]['symmetricNativePose'] = True
        artwork_cache[key] = (own[n],f'{action}/{n:02}')
    payload, updated, decoded = NATIVE['replace_frames'](raw,own)
    if IO['framing'](raw,slots) != IO['framing'](payload,updated['frames']):
        raise ValueError(f'Output changed native frame geometry for {entry.item}/{action}')
    original_relations = relation(originals,{}, {})
    art_relations = relation([image for _,image in decoded],{}, {})
    if original_relations != art_relations:
        raise ValueError(f'Native repeated/mirrored garment frames changed for {entry.item}/{action}: {original_relations} -> {art_relations}')

    evidence, frame_files, moved = [], [], []
    for slot,image in decoded:
        i = slot['index']
        original = originals[i]
        current[0].append(original)
        current[1].append(image)
        before, after = IO['alpha'](original,32), IO['alpha'](image,32)
        bounds_difference = max(abs(a-b) for a,b in zip(before['bounds'],after['bounds'],strict=True))
        area_difference = abs(after['visiblePixels']/before['visiblePixels']-1)
        if bounds_difference > 2 or area_difference > .49:
            raise ValueError(f'Wearable footprint does not fit {entry.item}/{action}/{i}: {bounds_difference}, {area_difference:.1%}')
        frame_files.append({**IO['png_write'](HERE/str(entry.item)/action/f'{i:02}.png',image,check),'index':i})
        evidence.append({'index':i,'nativeOffsetXY':slot['frameOffset'],'nativeSizeWH':list(image.size),
                         'originalAlpha32':before,'decodedAlpha32':after,'boxDifference':bounds_difference,
                         'pixelCoverageDifference':round(area_difference,6),**adjustments[i]})
        moved.append((slot,image))
    native = entry.path(action)
    contract = {'nativePath':native,'sourceSha256':entry.hashes[action],'sourcePacked':False,'sourceLoose':True}
    resource = {**contract,**IO['write'](HERE/str(entry.item)/Path(native).name,payload,check),'frames':frame_files}
    return resource,{**contract,'metadata':metadata},evidence,moved


def contact(action, decoded):
    cols = 6 if len(decoded)==24 else 4
    rows = (len(decoded)+cols-1)//cols
    board = Image.new('RGBA',(cols*108,rows*108),'#28453b')
    draw = ImageDraw.Draw(board)
    for i,(slot,image) in enumerate(decoded):
        x,y = i%cols*108,i//cols*108
        dx,dy = slot['frameOffset']
        board.alpha_composite(image,(x+4+dx,y+dy))
        draw.text((x+4,y+7),f'{action} {i:02}',fill='#faecc9')
    return board


def build(check):
    originals, route = capture()
    resources,contracts,evidence = [],[],[]
    for entry in ITEMS:
        cels, provenance = artwork(entry,check)
        modes = {False:({},([],[])),True:({},([],[]))}
        rows = {}
        for action in entry.hashes:
            gray = action.endswith('_m')
            cache,current = modes[gray]
            item,contract,observed,decoded = bank(entry,action,originals[entry.path(action)],cels,cache,current,check)
            resources.append({**item,'sourceArtwork':provenance})
            contracts.append(contract)
            rows[action] = {'frames':observed,
                            'preview':IO['png_write'](HERE/str(entry.item)/f'{action}-native-contact.png',contact(action,decoded),check)}
        for cache,(before,after) in modes.values():
            if relation(before,{},{}) != relation(after,{},{}):
                raise ValueError(f'Cross-bank render or mirror equivalence changed for {entry.item}')
        evidence.append({'itemId':entry.item,'sourceArtwork':provenance,'actions':rows})
    dest = HERE/'overlay'
    manifest = dest/'manifest.json'
    record = IO['json_write'](manifest,{
        'schemaVersion':1,'purpose':__doc__,'items':resources,'nativeRuntimeVerified':False,'userVisualAccepted':False,
        'sourceContract':IO['json_write'](dest/'source-contract.json',{
            'schemaVersion':1,'sourceArchiveSha256':READER.ARCHIVE_SHA256,'items':contracts},check),
        'routing':IO['json_write'](HERE/'routing-evidence.json',route,check),
        'renderEvidence':IO['json_write'](HERE/'render-evidence.json',{'schemaVersion':1,'items':evidence},check),
    },check)
    return manifest,record,originals


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    parser.add_argument('--verify-baseline',type=Path)
    args = parser.parse_args()
    manifest,record,originals = build(args.check)
    if args.verify_baseline:
        BUBBLES['verify_baseline'](args.verify_baseline,originals)
    if args.fixture:
        BUBBLES['fixture'](manifest,record,originals,args.check)
    rows = IO['read'](manifest)['items']
    print(f'{len(rows)} native clothing paths, {sum(len(entry["frames"]) for entry in rows)} original frame positions.')


if __name__=='__main__':
    main()
