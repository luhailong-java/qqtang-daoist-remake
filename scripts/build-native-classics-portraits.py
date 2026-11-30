"""Bounded classic-hero UI migration: inert bindings, exact source slots and own crops.

Never imports/executes original bytecode, edits old batches, changes configuration,
installs a client or calls an image model. Prepare the 20-role/92-path contract,
then export only explicitly registered hero jobs into this new batch.
"""
import argparse
import collections
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import struct
import zipfile
import zlib

from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / 'assets/native-client-ui/classics-character-portraits-v1'
PREFIX = HERE.relative_to(ROOT).as_posix()
ARCHIVE = ROOT / '.artifacts/reference-inputs/QQTang-Local-v1.3.4.zip'
ARCHIVE_SHA = 'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7'
PACKAGE_SHA = '3f5a8dfe0f629bd8bbd02ea81226f69be968e1e4c5d737ac78439a7221c1188a'
INDEX_SHA = '7f26487ceef121ab4352fab8d26051ddb88c8db8fc591c4ac4f267ac5c6e355e'
PINS = {
 'assets/native-client-ui/login-v1/manifest.json': '6d789c739fdf195b7a42e57ee391765aedf132360114d088baff4326313cbfe5',
 'assets/native-client-ui/room-extra-reference/manifest.json': '2e1cb272fac7207bd730f6f4959b6f6adc6fc5b7be1fc41cd4aea0b7cceba3fb',
 'assets/native-client-ui/shop-extra-reference/manifest.json': 'c993e1447e7c75f3a273fcaef83dc150ea0e0b97ecc8eca12ee3b4c08c778d29',
 'assets/native-client-ui/room-extra-reference/roster-mapping-audit.json': '2ce4b2290f5bc912c0fd22061b526a326a769b666db01d58299f528c93f1c73a',
 'assets/characters/classics-preview-v1/preview-three-heroes-v1.png': '0e39335d663af3ac5f9bc0cd5e99b0421f3f698c4480f6aa570c66a09cf4cc5a',
}
FONT = Path('C:/Windows/Fonts/msyh.ttc')
NEW = {1: ('guan-yu', '关羽'), 3: ('sun-wukong', '孙悟空'), 15: ('lin-chong', '林冲')}
# NEW remains the frozen preparation snapshot's first-three assignment. Export
# independently selects the current complete authored roster without rewriting it.
ALL_CLASSICS = {r['plannedNativeRoleId']:(r['slug'],r['displayName']) for r in
               json.loads((ROOT/'assets/characters/classics-masters-v1/roster.json').read_bytes())['characters']}
EXPECTED_IDS = [1,2,3,4,5,6,7,8,9,10,11,13,14,15,16,18,19,20,21,22]
if set(ALL_CLASSICS) != set(EXPECTED_IDS):
    raise ValueError('Complete classic UI roster differs from the twenty authored slots')


def load(name, file):
    spec = importlib.util.spec_from_file_location(name, ROOT / file)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


CODEC = load('classic_ui_codec', 'scripts/native-ui-format.py')
PARSER = load('classic_ui_inert', 'scripts/read-legacy-ui-constants.py')


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def rel(path):
    return Path(path).resolve().relative_to(ROOT).as_posix()


def record(path):
    path = Path(path)
    if not path.is_absolute():
        path = ROOT / path
    raw = path.read_bytes()
    return {'file': rel(path) if path.is_relative_to(ROOT) else path.as_posix(),
            'absolutePath': path.resolve().as_posix(), 'sha256': sha(raw), 'bytes': len(raw)}


def encoded_image(image):
    out = io.BytesIO()
    image.save(out, format='PNG', optimize=True)
    return out.getvalue()


def put(path, raw, check):
    path = Path(path)
    if check:
        if not path.is_file() or path.read_bytes() != raw:
            raise ValueError(f'Replay differs: {path}')
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
    return record(path)


def put_json(path, value, check):
    return put(path, (json.dumps(value, ensure_ascii=False, indent=2)+'\n').encode(), check)


def literal_stores(node):
    """Linear literal constructors only; no control flow or client operation run."""
    code, at, stack, result = node['bytecode'], 0, [], {}
    while at < len(code):
        start, op = at, code[at]
        at += 1
        arg = None
        if op >= 90:
            if at + 2 > len(code):
                raise ValueError('Truncated inert instruction')
            arg = int.from_bytes(code[at:at+2], 'little')
            at += 2
        if op == 100:
            stack.append((node['consts'][arg], start))
        elif op in (102,103):
            if arg > len(stack):
                stack = []
                continue
            part = stack[-arg:] if arg else []
            if arg:
                del stack[-arg:]
            vals = [v for v,_ in part]
            stack.append((tuple(vals) if op == 102 else vals, part[0][1] if part else start))
        elif op in (90,97):
            if len(stack) == 1:
                val, begin = stack[0]
                name = PARSER.text_value(node['names'][arg])[0]
                result[name] = {'value': text_values(val), 'byteStart': begin, 'byteEnd': at,
                                'byteSha256': sha(code[begin:at]), 'storeOpcode': op}
            stack = []
        else:
            stack = []
    return result


def text_values(value):
    if isinstance(value, bytes):
        text = PARSER.text_value(value)[0]
        return text if text is not None else {'inertBytesSha256': sha(value)}
    if isinstance(value, (tuple,list)):
        return [text_values(v) for v in value]
    return value


def scope_evidence(module, scope):
    return {'module': module, 'scope': scope['scope'], 'sourceFirstLine': scope['firstLine'],
            'bytecodeSha256': scope['bytecodeSha256'], 'referencedNames': scope['names'],
            'directStringConstants': [c.get('text') for c in scope['constants'] if c['type']=='bytes'],
            'bytecodeExecuted': False}


def bindings(archive, old_mapping):
    prior = json.loads((ROOT / 'assets/native-client-ui/room-extra-reference/extra-icon-source-semantics.json').read_bytes())
    result, modules, stores, uses, profile = [], {}, {}, [], []
    for prior_mod in prior['sourceModules']:
        member = prior_mod['archiveMember']
        raw = archive.read(member)
        if sha(raw) != prior_mod['sourceSha256']:
            raise ValueError('Pinned source UI module changed')
        tree, count = PARSER.decode(raw)
        name = Path(member).stem
        modules[name] = PARSER.collect(tree)
        stores[name] = literal_stores(tree)
        result.append({'archiveMember': member, 'sha256': sha(raw), 'bytes': len(raw),
                       'parsedInertObjects': count, 'bytecodeExecuted': False})
        for scope in modules[name]:
            strings = [c.get('text') for c in scope['constants'] if c['type']=='bytes' and c.get('text')]
            if any('object/ui/room/char/' in s or 'object/ui/shop/charIcon/' in s or
                   'object/ui/shop/rolename/' in s for s in strings):
                uses.append(scope_evidence(name, scope))
            if any('res/uiRes/avt_' in s for s in strings):
                profile.append(scope_evidence(name, scope))
    room = {k: stores['uiRoom'][k] for k in ('RoleNameList','RoleIDList')}
    shop = stores['uiShop']['charIconList']
    pve = stores['uiGame']['g_RoleNameList']
    if room != old_mapping['sourceRoomLists'] or shop != old_mapping['sourceShopAliasList'] or pve != old_mapping['sourcePveAliasTuple']:
        raise ValueError('Native role positional proof differs from frozen source evidence')
    if len(result) != 13:
        raise ValueError('Bounded UI module census changed')
    return {'sourceModules': result, 'sourceRoomLists': room, 'sourceShopAliasList': shop,
            'sourcePveAliasTuple': pve, 'characterImageUses': uses, 'defaultProfileUses': profile,
            'namespacePolicy': {
                'RoleID': 'Parallel uiRoom RoleNameList/RoleIDList; uiShop charIconList[i-1]; uiGame g_RoleNameList[m_nRoleID].',
                'm_iImageID': 'uiGame.ui_InitPVEBoss uses icon_%d.img with bossInfo.m_iImageID. No RoleID/NPC/player INI equality established.',
                'initialIconXq': 'Two uiGame widget declarations use icon_xq.img as initial image; boss updater subsequently selects m_iImageID. This does not bind bosses to Role3.',
                'lobby': 'No additional identity-bound room/char, shop/charIcon or rolename image consumers found in uiSelRoom/uiSelSect/uiMain during this 13-module bounded scan. Runtime world doll rendering is a separate player-layer scope.',
                'defaultProfiles': 'uiMain default profile GIF selection is separate from RoleID; legacy filename boy/girl is not a native identity join.',
                'scope': 'Fixed community client static data only, not all versions or native runtime activation.'}}


def non_pixel_ranges(raw, metadata):
    cursor, ranges = 0, []
    for f in metadata['frames']:
        if f['empty']:
            continue
        start = f['pixelDataOffset']
        if start > cursor:
            ranges.append({'offset': cursor, 'bytes': start-cursor, 'sha256': sha(raw[cursor:start])})
        cursor = start+f['pixelByteLength']
    if cursor < len(raw):
        ranges.append({'offset': cursor, 'bytes': len(raw)-cursor, 'sha256': sha(raw[cursor:])})
    return ranges


def unpack(package, entry):
    start = entry['packageOffset']
    packed = package[start:start+entry['compressedByteLength']]
    dec = zlib.decompressobj()
    raw = dec.decompress(packed, entry['rawByteLength']+1)
    raw += dec.flush()
    if len(raw) != entry['rawByteLength'] or not dec.eof or dec.unused_data or dec.unconsumed_tail:
        raise ValueError('Incomplete or trailing indexed zlib')
    return raw, packed


def checker(size, dark=False):
    image = Image.new('RGBA', size, '#16372e' if dark else '#faf1dc')
    d = ImageDraw.Draw(image)
    for y in range(0,size[1],8):
        for x in range(0,size[0],8):
            if (x//8+y//8)%2:
                d.rectangle((x,y,x+7,y+7), fill='#244b3d' if dark else '#e7dcc5')
    return image


def role_contact(role, frames, current, check):
    """Source/current image windows at native scale; no guessed stage placement."""
    columns = len(frames)
    cw = max(180, max(im.width+12 for _,im in frames))
    ch = max(220, max(im.height+55 for _,im in frames))
    board = Image.new('RGBA',(cw*columns,ch*2+40),'#faf1dc')
    d = ImageDraw.Draw(board)
    font = ImageFont.truetype(str(FONT),12)
    d.text((6,3),f"Role{role['sourceRoleId']} / {role['nativeAlias']} · 源 / 当前旧自有 (未改)",font=font,fill='#1b4939')
    members = []
    for i,((fr,im),(_,old)) in enumerate(zip(frames,current,strict=True)):
        for row,pic,desc in [(0,im,'source'),(1,old,'current-own')]:
            x,y = i*cw,40+row*ch
            tile = checker((cw,ch))
            tile.alpha_composite(pic,((cw-pic.width)//2,43))
            board.alpha_composite(tile,(x,y))
            d = ImageDraw.Draw(board)
            d.text((x+4,y+1),Path(fr['nativePath']).name+f" #{fr['index']}",font=font,fill='#1b4939')
            d.text((x+4,y+18),f"{desc} {pic.width}×{pic.height} off{fr['frameOffset']}",font=font,fill='#1b4939')
            members.append({'role':desc,**record(ROOT / fr['sourcePng' if row==0 else 'currentPng']['file'])})
    out = HERE / 'contacts' / f"role-{role['sourceRoleId']:02d}-source-current.png"
    rec = put(out,encoded_image(board),check)
    source = board.crop((0,0,board.width,40+ch))
    src_rec = put(HERE / 'contacts' / f"role-{role['sourceRoleId']:02d}-source-only.png",encoded_image(source),check)
    return {'roleId':role['sourceRoleId'],'contact':rec,'members':members,
            'sourceOnlyContact':src_rec,'sourceOnlyMembers':[m for m in members if m['role']=='source'],
            'referencePurpose':'Reference-only native type, frame size, offset, count, aspect; source and superseded own identities are not new art inputs.'}


def prepare(check=False):
    for file,digest in PINS.items():
        if sha((ROOT/file).read_bytes()) != digest:
            raise ValueError(f'Pinned dependency changed: {file}')
    with ARCHIVE.open('rb') as stream:
        if hashlib.file_digest(stream,'sha256').hexdigest() != ARCHIVE_SHA:
            raise ValueError('Source archive changed')
    package_path, index_path = ROOT/'.artifacts/reference-inputs/object.pkg',ROOT/'.artifacts/reference-inputs/object.idx'
    package, index_raw = package_path.read_bytes(), index_path.read_bytes()
    if sha(package)!=PACKAGE_SHA or sha(index_raw)!=INDEX_SHA:
        raise ValueError('Source package/index changed')
    idx = CODEC.reader.parse_index(index_raw,len(package))
    indexed = {e['path'].replace('\\','/').lower():e for e in idx['entries']}
    previous = json.loads((ROOT/'assets/native-client-ui/login-v1/manifest.json').read_bytes())
    existing = {i['nativePath'].lower():i for i in previous['items']}
    old = json.loads((ROOT/'assets/native-client-ui/room-extra-reference/roster-mapping-audit.json').read_bytes())
    all_old = sorted(old['entries']+old['pveAdditionalEntries'],key=lambda v:v['sourceRoleId'])
    if [e['sourceRoleId'] for e in all_old] != EXPECTED_IDS:
        raise ValueError('20 concrete source slots changed')
    resource_refs = {}
    for file in ['assets/native-client-ui/room-extra-reference/manifest.json','assets/native-client-ui/shop-extra-reference/manifest.json']:
        for item in json.loads((ROOT/file).read_bytes())['resources']:
            resource_refs[item['nativePath'].lower()] = item
    roles, resources, contacts, groups = [], [], [], collections.defaultdict(list)
    with zipfile.ZipFile(ARCHIVE) as archive:
        proof = bindings(archive,old)
        all_members = {i.filename.lower():i.filename for i in archive.infolist()}
        for entry in all_old:
            rid, alias = entry['sourceRoleId'],entry['nativeAlias']
            paths = list(entry['roomPaths'])
            if entry['shopPath']:
                paths += [entry['shopPath'],f'object/ui/shop/rolename/rolename{rid}.img']
            role = {'sourceRoleId':rid,'nativeAlias':alias,'roomSelectionListMember':rid not in (10,11),
                    'supersededIdentityId':entry['identityId'],'supersededUiName':entry['projectName'],
                    'supersededMaster':record(ROOT/entry['master']['file']),
                    'classicAssignment':{'identityId':NEW[rid][0],'displayName':NEW[rid][1],
                      'basis':'New project production slot allocation instructed by root; not source character identity/name recognition.'} if rid in NEW else None,
                    'status':'first-three-production' if rid in NEW else 'classic-identity-and-master-pending',
                    'nativePaths':[]}
            source_images,current_images = [],[]
            for lower_path in paths:
                key = lower_path.lower()
                prior, reference = existing[key],resource_refs[key]
                native = reference['nativePath']
                item = indexed[key]
                raw,packed = unpack(package,item)
                if sha(raw)!=reference['sourceSha256'] or sha(raw)!=prior['sourceSha256']:
                    raise ValueError('Source resource does not match both prior exact contracts')
                loose_key = ('QQTang-Local/runtime/client-patched/'+native).lower()
                loose = archive.read(all_members[loose_key]) if loose_key in all_members else None
                if loose is not None and loose != raw:
                    raise ValueError('Original loose/packed collision is not an exact alias')
                meta,_ = CODEC.inspect_native(raw,metadata_only=True)
                if not raw.startswith(b'QQF\x1aDIMG') or not meta['strictDeclaredStructureAccepted'] or meta['trailingByteLength'] != 0:
                    raise ValueError('Only bounded complete DIMG for these 92 slots')
                old_raw = (ROOT/prior['file']).read_bytes()
                if sha(old_raw)!=prior['sha256']:
                    raise ValueError('Superseded current own resource changed')
                old_meta,_ = CODEC.inspect_native(old_raw,metadata_only=True)
                if non_pixel_ranges(raw,meta)!=non_pixel_ranges(old_raw,old_meta):
                    raise ValueError('Old own resource no longer shares original non-pixel contract')
                frames=[]
                for f in meta['frames']:
                    if f['empty']:
                        raise ValueError('Unexpected empty role UI frame; do not invent art')
                    im,own = CODEC.decode_native_frame(raw,f),CODEC.decode_native_frame(old_raw,f)
                    stem = native.replace('/','__')[:-4]+f"-{f['index']:02d}.png"
                    src = put(HERE/'source'/stem,encoded_image(im),check)
                    cur = put(HERE/'superseded-current'/stem,encoded_image(own),check)
                    frame = {**f,'nativePath':native,'sourcePng':src,'currentPng':cur,
                             'sourceRgbaSha256':sha(im.tobytes()),'currentRgbaSha256':sha(own.tobytes()),
                             'sourceAlphaExtrema':list(im.getchannel('A').getextrema())}
                    frames.append(frame)
                    source_images.append((frame,im));current_images.append((frame,own))
                resource = {'nativePath':native,'sourceRoleId':rid,'nativeAlias':alias,
                    'purpose':'shop-name' if '/rolename/' in native else 'shop-banner' if '/charIcon/' in native else
                        'room-icon' if Path(native).stem.startswith('icon_') else 'room-name' if Path(native).stem.startswith('name_') else 'room-full-display',
                    'sourceSha256':sha(raw),'sourceBytes':len(raw),'sourceCompressedSha256':sha(packed),
                    'packageEntry':item,'sourceLoose':loose is not None,'sourcePacked':True,
                    'metadata':meta,'nonPixelRanges':non_pixel_ranges(raw,meta),'frames':frames,
                    'supersededInstalledCandidate':{'nativePath':prior['nativePath'],**record(ROOT/prior['file'])},
                    'allSourceTailBytesParsed':True,'opaqueTailAllowed':False}
                resources.append(resource);role['nativePaths'].append(native);groups[sha(raw)].append(native)
            roles.append(role)
            contacts.append(role_contact(role,source_images,current_images,check))
    if len(resources)!=92:
        raise ValueError('Expected exactly 92 identity-bound UI paths')
    counters = {'concreteRoles':len(roles),'roomShopRoles':18,'pveOnlyRoles':2,'nativePaths':len(resources),
                'sourceNonemptyFrames':sum(len(r['frames']) for r in resources),
                'pixelModes':dict(collections.Counter(str(f['pixelMode']) for r in resources for f in r['frames'])),
                'firstThreeNativePaths':sum(r['sourceRoleId'] in NEW for r in resources),
                'pendingNativePaths':sum(r['sourceRoleId'] not in NEW for r in resources)}
    contract = {'schemaVersion':1,'scope':'Exact 20-role UI identity migration; only first three classics exported independently.',
       'sourceArchiveSha256':ARCHIVE_SHA,'sourcePackage':record(package_path),'sourceIndex':record(index_path),
       'priorContracts':[record(ROOT/p) for p in PINS if p.endswith('manifest.json') or p.endswith('audit.json')],
       'approvedDirection':{'art':record(ROOT/'assets/characters/classics-preview-v1/preview-three-heroes-v1.png'),
            'approval':record(ROOT/'assets/characters/classics-preview-v1/approval-20261129.json'),
            'scope':'Preview identities and shared art style approved. Derived standalone masters/native UI crops have not received separate user acceptance.'},
       'staticBindingProof':proof,'counts':counters,'roles':roles,'resources':resources,
       'exactWholeSourceByteAliasGroups':[{'sourceSha256':s,'nativePaths':ps} for s,ps in groups.items() if len(ps)>1],
       'excludedNamespaces':{'random':{'RoleID':23,'alias':'random','independentIdentity':False},
           'PveTupleOnlyUnassigned':{'RoleID':12,'alias':'ls','insideCurrent20':False},
           'numericBossImages':{'namespace':'PVEBossInfo.m_iImageID','suffixes':[67,69,72,73,75,77,78,79,81,85,117,118,119,124,125],'RoleIDBinding':'unknown'},
           'unboundAliases':['xxm','zjl'],'genericMascotsAndInventory':'Excluded unless a concrete superseded identity dependency is separately established.'},
       'contractsKept':'Exact headers, declared canvas, direction/frame order, native frame widths/heights, offsets, pixel modes, all non-pixel ranges and complete EOF. No source Alpha silhouette inherited.',
       'sourceContacts':contacts,'nativeProgramExecuted':False,'nativeRuntimeVerified':False,'fullGameArtComplete':False}
    rec = put_json(HERE/'source-contract.json',contract,check)
    return contract,rec,package


def fit_premul(image,size):
    return image.convert('RGBa').resize(size,Image.Resampling.LANCZOS).convert('RGBA')


def crop_account(image,box):
    alpha = image.getchannel('A')
    total = sum(alpha.histogram()[v]*v for v in range(256))
    hist = alpha.crop(box).histogram()
    kept = sum(hist[v]*v for v in range(256))
    vis = lambda a:sum(a.histogram()[8:])
    all_vis,kept_vis = vis(alpha),vis(alpha.crop(box))
    return {'sourceBox':list(box),'sourceCanvas':list(image.size),
       'sourcePixelsDiscarded':image.width*image.height-(box[2]-box[0])*(box[3]-box[1]),
       'sourceAlpha8PixelsTotal':all_vis,'sourceAlpha8PixelsKept':kept_vis,
       'sourceAlpha8PixelsDiscarded':all_vis-kept_vis,
       'sourceAlphaMassTotal':total,'sourceAlphaMassDiscarded':total-kept,
       'alphaMassDiscardedFraction':(total-kept)/total if total else 0,
       'sourceRgbaModifiedBeforeSampling':False}


def full_fit(image,size,padding=2):
    factor = min((size[0]-2*padding)/image.width,(size[1]-2*padding)/image.height)
    target = tuple(max(1,round(v*factor)) for v in image.size)
    at = ((size[0]-target[0])//2,(size[1]-target[1])//2)
    result = Image.new('RGBA',size)
    result.alpha_composite(fit_premul(image,target),at)
    return result,{'sourceBox':[0,0,image.width,image.height],'sourceCanvas':list(image.size),
        'sourcePixelsDiscarded':0,'sourceAlpha8PixelsDiscarded':0,'sourceAlphaMassDiscarded':0,
        'targetSampleSize':list(target),'targetAt':list(at),'targetCanvas':list(size),
        'operation':'Full RGBA canvas premultiplied LANCZOS uniform contain; no bbox crop, silhouette mask, color edit or clipped subject.'}


def name_image(name,size,dark_background=False):
    out = Image.new('RGBA',size)
    d = ImageDraw.Draw(out)
    n = min(22,size[1]-2)
    while n>7:
        f = ImageFont.truetype(str(FONT),n)
        box = d.textbbox((0,0),name,font=f,stroke_width=1)
        if box[2]-box[0]<=size[0]-2 and box[3]-box[1]<=size[1]-2:
            break
        n-=1
    compact=None
    if n<=7:
        # The original shop label is only29x18. Preserve all four Chinese glyphs
        # at7px with explicit6px advance rather than dropping a character or
        # changing the native frame/header. Every glyph position is recorded.
        if len(name)!=4 or size!=(29,18):
            raise ValueError('Classic display name cannot fit this source frame')
        f=ImageFont.truetype(str(FONT),7);n=7;advance=6
        boxes=[d.textbbox((i*advance,0),c,font=f,stroke_width=1) for i,c in enumerate(name)]
        box=(min(b[0]for b in boxes),min(b[1]for b in boxes),max(b[2]for b in boxes),max(b[3]for b in boxes))
        if box[2]-box[0]>size[0]-2 or box[3]-box[1]>size[1]-2:
            raise ValueError('Four-character native label still clips its fixed source window')
        compact=advance
    at=((size[0]-(box[2]-box[0]))//2-box[0],(size[1]-(box[3]-box[1]))//2-box[1])
    fill,outline=('#fff0c9','#204f3f') if dark_background else ('#204f3f','#fff0c9')
    if compact is None:d.text(at,name,font=f,fill=fill,stroke_width=1,stroke_fill=outline)
    else:
        for i,c in enumerate(name):d.text((at[0]+i*compact,at[1]),c,font=f,fill=fill,stroke_width=1,stroke_fill=outline)
    return out,{'text':name,'font':record(FONT),'fontCollectionIndex':0,'fontPixelSize':n,
       'textBoundingBox':list(box),'textAt':list(at),'targetCanvas':list(size),
       'explicitGlyphAdvancePx':compact,'nativeSmallTextWarning':compact is not None,
       'fillColor':fill,'outlineColor':outline,'outlinePixels':1,
       'sourceGlyphAlphaReused':False,'operation':'Own native-size text raster, no source glyphs or source alpha.'}


def source_pixels(package,r):
    raw,_ = unpack(package,r['packageEntry'])
    if sha(raw)!=r['sourceSha256']:
        raise ValueError('Source resource hash changed at export')
    return raw


def export(contract,contract_record,package,check=False):
    jobs=[]
    for rid in sorted(ALL_CLASSICS):
        file = HERE/'jobs'/f'role-{rid:02d}-derive-v1.json'
        if not file.is_file():
            raise ValueError(f'Immutable explicit crop job not registered: {file}')
        job = json.loads(file.read_bytes())
        ident,name = ALL_CLASSICS[rid]
        if job['sourceRoleId']!=rid or job['identityId']!=ident or job['displayName']!=name:
            raise ValueError('Unregistered classic identity assignment')
        master = ROOT/job['master']['file']
        if record(master)!=job['master']:
            raise ValueError('Job direct master changed')
        jobs.append((job,record(file)))
    items,derivations,refs,contacts=[],[],[],[]
    current_lookup={r['nativePath']:r for r in contract['resources']}
    for job,job_rec in jobs:
        rid,ident,name = job['sourceRoleId'],job['identityId'],job['displayName']
        image = Image.open(ROOT/job['master']['file']).convert('RGBA')
        if image.getchannel('A').getextrema()!=(0,255):
            raise ValueError('Own direct master must have real alpha and visible subject')
        rois = job['portraitBox']
        if len(rois)!=4 or not (0<=rois[0]<rois[2]<=image.width and 0<=rois[1]<rois[3]<=image.height):
            raise ValueError('Explicit portrait crop outside direct master')
        role_items=[r for r in contract['resources'] if r['sourceRoleId']==rid]
        if len(role_items)!=(1 if rid in (10,11) else 5):
            raise ValueError('Hero does not have its exact proven native UI path set')
        for r in role_items:
            pics,details={},[]
            for f in r['frames']:
                size=f['width'],f['height']
                if r['purpose']=='room-full-display':
                    pic,change=full_fit(image,size,2)
                    change['purpose']='Whole character display: feet, clothes, tail and complete weapon retained within existing native pixel window.'
                elif r['purpose']=='room-icon':
                    # Both source states derive one shared 55x55 registration,
                    # then sample the exact legacy window at its stored offset.
                    portrait,fit=full_fit(image.crop(rois),(55,55),2)
                    origin=f['frameOffset']
                    window=(origin[0],origin[1],origin[0]+size[0],origin[1]+size[1])
                    if not (0<=window[0]<window[2]<=55 and 0<=window[1]<window[3]<=55):
                        raise ValueError('Unknown icon frame registration')
                    pic=portrait.crop(window)
                    if f['index']==1:
                        opacity=pic.getchannel('A')
                        pic=ImageOps.grayscale(pic).convert('RGBA')
                        pic.putalpha(opacity)
                    change={**crop_account(image,rois),'logicalIconCanvas':[55,55],
                      'logicalFit':fit,'nativeWindow':list(window),
                      'logicalAlpha8PixelsClippedByState':sum(portrait.getchannel('A').histogram()[8:])-sum(pic.getchannel('A').histogram()[8:]),
                      'stateAppearance':'Color from own master' if f['index']==0 else 'Observed neutral-gray second source appearance retained using Pillow ITU-R601 luminance on own art; alpha unchanged. Runtime state name unknown.',
                      'purpose':'Explicit head/hair/face/neck portrait framing; torso, lower body and weapon may be omitted only here.'}
                elif r['purpose']=='shop-banner':
                    # Preserve known 116x35 slot; new text is code-native and
                    # subject framing is an explicit portrait (no old alpha).
                    if size!=(116,35):
                        raise ValueError('Unknown native shop banner geometry')
                    pic=Image.new('RGBA',size,'#264d40')
                    d=ImageDraw.Draw(pic);d.rectangle((0,0,115,34),outline='#c9ae6c',width=1)
                    face,fit=full_fit(image.crop(rois),(39,33),0)
                    pic.alpha_composite(face,(75,1))
                    text,txt=name_image(name,(70,25),dark_background=True)
                    pic.alpha_composite(text,(3,5))
                    change={**crop_account(image,rois),'portraitFit':fit,'portraitAt':[75,1],
                      'nameRaster':txt,'nameColor':'#fff0c9','panelColors':['#264d40','#c9ae6c'],
                      'sourceAlphaReused':False,'purpose':'Explicit head portrait on role-specific shop row; full body/weapon intentionally outside portrait framing.'}
                else:
                    pic,change=name_image(name,size)
                if pic.size!=size:
                    raise ValueError('Native image dimensions changed')
                pics[f['index']]=pic
                details.append({'sourceFrameIndex':f['index'],'nativeSize':list(size),
                                'frameOffset':f['frameOffset'],'pixelMode':f['pixelMode'],**change})
            raw=source_pixels(package,r)
            output,meta,decoded=CODEC.replace_frames(raw,pics)
            after,_=CODEC.inspect_native(output,metadata_only=True)
            if len(output)!=len(raw) or non_pixel_ranges(output,after)!=r['nonPixelRanges']:
                raise ValueError('Native non-pixel bytes changed')
            patch=put(HERE/'patch'/r['nativePath'],output,check)
            frame_records=[]
            for f,im in decoded:
                png=HERE/'decoded'/(r['nativePath'].replace('/','__')[:-4]+f"-{f['index']:02d}.png")
                pr=put(png,encoded_image(im),check)
                frame_records.append({**pr,'index':f['index'],'width':im.width,'height':im.height,
                    'pixelMode':f['pixelMode'],'frameOffset':f['frameOffset'],
                    'decodedRgbaSha256':sha(im.tobytes()),'alphaExtrema':list(im.getchannel('A').getextrema())})
                refs.append({'output':pr,'purpose':r['purpose'],
                    'directImageReferences':[] if r['purpose'].endswith('name') else [job['master']],
                    'geometryOnlySource':f'{r["nativePath"]} frame {f["index"]}; no pixel/alpha reused',
                    'operationRecord':f'{PREFIX}/derivations.json#{r["nativePath"]}:{f["index"]}',
                    'fontReferences':[record(FONT)] if r['purpose'].endswith('name') or r['purpose']=='shop-banner' else []})
            item={**patch,'nativePath':r['nativePath'],'sourceSha256':r['sourceSha256'],
                  'sourceRoleId':rid,'identityId':ident,'displayName':name,'purpose':r['purpose'],
                  'sourceLoose':r['sourceLoose'],'sourcePacked':True,
                  'supersededSha256':r['supersededInstalledCandidate']['sha256'],
                  'supersededFile':r['supersededInstalledCandidate']['file'],
                  'frames':frame_records,'nonPixelRanges':r['nonPixelRanges'],
                  'sourceHeaderAndOffsetsPreserved':True,'sourceAlphaReused':False,
                  'visualAccepted':False,'nativeRuntimeVerified':False}
            items.append(item)
            derivations.append({'nativePath':r['nativePath'],'sourceRoleId':rid,'job':job_rec,
                                'directMaster':job['master'],'frames':details})
            refs.append({'output':patch,'purpose':'Native DIMG assembled from declared own decoded frames',
                         'directImageReferences':[] if r['purpose'].endswith('name') else [job['master']],
                         'members':frame_records,'originalSourceContract':contract_record})
        # Native window views on light+dark backgrounds, with source and current
        # rows explicitly distinguished from the new classic candidate.
        selected=[i for i in items if i['sourceRoleId']==rid]
        columns=sum(len(i['frames']) for i in selected)
        cw=max(180,max(f['width']+12 for i in selected for f in i['frames']))
        ch=max(230,max(f['height']+60 for i in selected for f in i['frames']))
        board=Image.new('RGBA',(cw*columns,ch*4+35),'#faf1dc')
        draw=ImageDraw.Draw(board);font=ImageFont.truetype(str(FONT),12)
        draw.text((6,4),f'Role{rid} {name} / source · superseded-own · new-light · new-dark (native pixel windows)',font=font,fill='#1d4938')
        members=[];col=0
        for item in selected:
            r=current_lookup[item['nativePath']]
            for fr in item['frames']:
                sf=r['frames'][fr['index']]
                source_png=sf['sourcePng'];old_png=sf['currentPng']
                for row,rec in [(0,source_png),(1,old_png),(2,fr),(3,fr)]:
                    im=Image.open(ROOT/rec['file']).convert('RGBA')
                    bg=checker((cw,ch),row==3);bg.alpha_composite(im,((cw-im.width)//2,49))
                    x,y=col*cw,35+row*ch;board.alpha_composite(bg,(x,y));draw=ImageDraw.Draw(board)
                    draw.text((x+3,y+3),Path(item['nativePath']).name+f" #{fr['index']}",font=font,fill='#edddba' if row==3 else '#204d3d')
                    draw.text((x+3,y+20),f"{im.width}×{im.height} off{fr['frameOffset']}",font=font,fill='#edddba' if row==3 else '#204d3d')
                    members.append({'row':['source','superseded-own','new-light','new-dark'][row],**rec})
                col+=1
        cr=put(HERE/'contacts'/f'role-{rid:02d}-classics-native.png',encoded_image(board),check)
        contacts.append({'sourceRoleId':rid,'contact':cr,'members':members,'nativePixelWindowScale':1})
        refs.append({'output':cr,'purpose':'Offline native comparison, 1x windows on light/dark backgrounds',
                     'members':members,'directImageReferences':[job['master']]})
    derivation_rec=put_json(HERE/'derivations.json',{'schemaVersion':1,'items':derivations},check)
    reference_rec=put_json(HERE/'reference-inputs.json',{'schemaVersion':1,'newImageModelCalls':0,
      'directMasters':[j['master'] for j,_ in jobs],
      'inheritedMasterHistory':[{'master':j['master'],'generationRecord':record(ROOT/(j['master']['file']+'.generation.json')),
        'record':json.loads((ROOT/(j['master']['file']+'.generation.json')).read_bytes())} for j,_ in jobs],
      'approvedPreviewGeneration':record(ROOT/'assets/characters/classics-preview-v1/preview-three-heroes-v1.png.generation.json'),
      'perOutputReferences':refs,
      'sourceContacts':contract['sourceContacts'],
      'notNewImageGenerationInputs':'Source/current PNGs only document type/geometry and superseded identity. No old character pixels or source alpha transferred.'},check)
    manifest={'schemaVersion':1,'scope':'All twenty authored classic heroes: exact92 native role UI paths, no world animation claim.',
      'sourceContract':contract_record,'items':items,'derivations':derivation_rec,'referenceInputs':reference_rec,
      'registeredJobs':[rec for _,rec in jobs],'nativeContacts':contacts,
      'classicRoster':record(ROOT/'assets/characters/classics-masters-v1/roster.json'),
      'sourceArtworkGeneration':{'newModelCalls':0,'directMasterCount':len(jobs),
        'masterGenerationCallsInherited':len(jobs),'previewGenerationCallsInherited':1,
        'actualModel':None,'actualQuality':None},
      'approvedScope':'Three identities and shared preview style approved; standalone masters, crops and native UI are not separately user accepted.',
      'nativePathCount':len(items),'nonemptyFrameCount':sum(len(i['frames']) for i in items),
      'pendingOtherRolePaths':len(contract['resources'])-len(items),
      'supersedesFrozenOldItemsWithoutMutatingOldManifest':True,
      'sourceTimingVerified':False,'nativeRuntimeVerified':False,'visualAccepted':False,
      'installedToClientByThisBuilder':False,'fullGameArtComplete':False}
    rec=put_json(HERE/'manifest.json',manifest,check)
    return manifest,rec


def document(contract,contract_rec,manifest=None,manifest_rec=None,check=False):
    summary={'schemaVersion':1,'date':'2026-11-29','sourceContract':contract_rec,
       'frozenSourcePreparationCounts':contract['counts'],'classicRoster':record(ROOT/'assets/characters/classics-masters-v1/roster.json'),
       'exportedUi':{'mapping':{str(r):ALL_CLASSICS[r][1] for r in ALL_CLASSICS},
       'assignmentIsProjectChoiceNotSourceName':True,'manifest':manifest_rec},
       'unknownBindingsExcluded':contract['excludedNamespaces'],
       'pendingOtherClassicIdentities':0,'exportedRolePaths':manifest['nativePathCount'] if manifest else 0,
       'exportedNonemptyFrames':manifest['nonemptyFrameCount'] if manifest else 0,'standaloneMastersSeparatelyUserAccepted':False,
       'nativeRuntimeVerified':False,'fullGameArtComplete':False}
    put_json(ROOT/'docs/NATIVE_CLASSICS_PORTRAITS_20261129.json',summary,check)
    lines=['# 20位经典英雄 UI 同步：92条精确路径候选','',
      '用户批准关羽、林冲、孙悟空预览的样貌和道家Q画风，明确替换旧原创人物。独立透明母版及其UI取景尚未获得单独用户验收；原生运行/原时序/挂点仍待验。',
      '',f'20个具体角色对应92条精确路径、{contract["counts"]["sourceNonemptyFrames"]}个非空帧。18个角色各有房间展示/头像/名字和商城横条/名字；Role10/11只有有证据的PVE头像。随机23不是新人物；Role12=ls不在当前20槽。',
      '', 'Role3=xq、1=xwk、15=wll是固定源别名与RoleID的静态关系；将它们分别改作孙悟空、关羽、林冲是本项目新制作安排，不是源角色姓名识别。',
      '',f'源合同：`{contract_rec["file"]}` SHA256 `{contract_rec["sha256"]}`。当前候选：'+(f'`{manifest_rec["file"]}` SHA256 `{manifest_rec["sha256"]}`。' if manifest_rec else '尚未导出。'),
      '', '源合同保留首次准备时仅三人已分配的历史字段与SHA；当前20人分配独立绑定roster.json和20份不可变派生job，不把历史pending字段冒作当前导出进度。',
      '', '所有头像/整身展示/名字窗口保留原DIMG头、声明画布、帧数方向、每帧尺寸、偏移、像素模式和全部非像素字节。头像取景可明确省略躯干/兵器；整身展示使用完整RGBA画布等比缩小，不裁衣摆、足部或兵器。逐裁口、丢弃面积、原Alpha质量及目标采样参数见derivations.json，不借用旧Alpha外形。',
      '', '原生文字使用本机Microsoft YaHei字体栅格化，实际字体绝对路径/字节哈希、字号和文字框逐帧记录。字体本体不复制或重新分发。',
      '', '## 20角色同步清单','', '| RoleID | 原生别名 | 旧自有名（待替换） | 新身份 | 路径数 |','|---:|---|---|---|---:|']
    for role in contract['roles']:
        assignment=ALL_CLASSICS[role['sourceRoleId']]
        lines.append(f'| {role["sourceRoleId"]} | {role["nativeAlias"]} | {role["supersededUiName"]} | {assignment[1]} | {len(role["nativePaths"])} |')
    lines += ['', '## 命名空间与未完成边界','',
      'PVEBossInfo.m_iImageID格式化icon_%d.img，不等于RoleID或NPC/玩家INI号。15个数字头像及xxm/zjl保持另列未知身份；不把库存吉祥物或活动人物一概改作英雄。uiGame模板初始icon_xq也不证明Boss属于Role3。',
      '', '13个固定源UI常量树经惰性解析，原PYC没有执行/导入。uiRoom/uiShop/uiGame给出上述角色路径；本次扫描未在uiSelRoom/uiSelSect/uiMain取得另一个有RoleID的人像图绑定。大厅世界小人属于player分层动作范围。默认资料GIF和宣传图中的旧英雄另作依赖审计，不能用92路径冒充整个UI人像完成。',
      '', '## 接续与复现','',
      '`python -B scripts/build-native-classics-portraits.py --prepare --check` 只读复现20角色绑定、92原路径/源帧与旧自有对照。',
      '', '`python -B scripts/build-native-classics-portraits.py --export --check` 只读复现20角色92路径/110帧。20份jobs/role-xx-derive-v1.json明确各自取景；根构建器负责精确选择替换同路径旧SHA。',
      '', '29×18商城姓名槽的四字全名采用7px字体及显式6px字距，完整保留四字并记录nativeSmallTextWarning。原生固定尺寸限制仍在，后续手游应重新排版。',
      '', '新批不修改login-v1、原PYC/INI、Git、客户端或aggregate。通用宣传旧人像和世界角色连续动作仍待制作；所有候选visualAccepted/nativeRuntimeVerified/fullGameArtComplete=false。三国志11游戏专有美术不作为参考。', '']
    put(ROOT/'docs/NATIVE_CLASSICS_PORTRAITS_20261129.md','\n'.join(lines).encode(),check)
    if manifest:
        refs=json.loads((HERE/'reference-inputs.json').read_bytes())
        text=['# 逐成图参考图与取景记录','', '本批新生图调用0次。直接使用root已经生成的20张透明母版；用户批准的是三英雄预览及其样貌/共同画风，其他具体人物及UI派生未单独验收。所有图像规范化均为确定性裁口、预乘Alpha缩放及原生格式编码。','']
        for out in refs['perOutputReferences']:
            text += [f'## {out["output"]["absolutePath"]}', '', f'用途：{out["purpose"]}。']
            for rec in out.get('directImageReferences',[]):
                text += [f'- `{rec["absolutePath"]}` — 自有英雄母版，身份/脸/服装/道具来源，SHA256 `{rec["sha256"]}`。']
            if not out.get('directImageReferences') and not out.get('members'):
                text += ['没有图像参考：原生文字由已记录字体栅格化。']
            for font in out.get('fontReferences',[]):
                text += [f'- `{font["absolutePath"]}` — 字体，仅栅格化，不分发字体字节。']
            for member in out.get('members',[]):
                text += [f'- 拼图/容器成员：`{member["absolutePath"]}`（SHA256 `{member["sha256"]}`）。']
            text += ['']
        text += ['## 母版实际生成历史','']
        for h in refs['inheritedMasterHistory']:
            text += [f'母版 `{h["master"]["absolutePath"]}`，真实生成记录 `{h["generationRecord"]["absolutePath"]}`。']
            meta=json.loads((ROOT/h['master']['file']).with_name('master.json').read_bytes())
            request=json.loads((ROOT/meta['request']['file']).read_bytes())
            purposes={r['sha256']:r['purpose'] for r in request['references']}
            for ref in h['record'].get('references',[]):
                p=Path(ref['file']);p=p if p.is_absolute() else ROOT/p
                text += [f'- 当时实际输入 `{p.resolve().as_posix()}`，用途：{purposes[ref["sha256"]]}。SHA256 `{ref["sha256"]}`。']
            text += ['']
        text += ['获批预览自身历史五张输入和所有原位置保留在 `E:/work/qqtang-daoist-remake/assets/characters/classics-preview-v1/REFERENCE_IMAGES.md`；这些是继承历史，未在本批重新调用图像模型。源/旧自有对照不是新角色像素来源。所有20页source contact及逐格原图绝对路径完整保留在source-contract.json/sourceContacts；每页各含源和旧自有原生帧，source-only页仅含源帧。','']
        put(HERE/'REFERENCE_IMAGES.md','\n'.join(text).encode(),check)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prepare',action='store_true')
    parser.add_argument('--export',action='store_true')
    parser.add_argument('--check',action='store_true')
    args=parser.parse_args()
    if not args.prepare and not args.export:
        parser.error('Choose --prepare or --export')
    contract,contract_rec,package=prepare(args.check)
    manifest=manifest_rec=None
    if args.export:
        manifest,manifest_rec=export(contract,contract_rec,package,args.check)
    elif (HERE/'manifest.json').is_file():
        manifest=json.loads((HERE/'manifest.json').read_bytes());manifest_rec=record(HERE/'manifest.json')
    document(contract,contract_rec,manifest,manifest_rec,args.check)
    print(json.dumps({'sourceContract':contract_rec,'counts':contract['counts'],
        'manifest':manifest_rec,'nativeProgramExecuted':False},ensure_ascii=False))


if __name__=='__main__':
    main()
