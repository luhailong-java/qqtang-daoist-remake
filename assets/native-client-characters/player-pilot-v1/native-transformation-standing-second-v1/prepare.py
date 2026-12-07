
"""Bind original standing poses for the ink fox, lingzhi spirit and bamboo bear."""

import argparse
from pathlib import Path
import re
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
FIRST = runpy.run_path(str(HERE.parent / 'native-transformation-standing-v1/prepare.py'))
ROOT, ROOT_ART, PROP, UTIL, CODEC, READER, STOCK, key = (
    FIRST[name] for name in ('ROOT', 'ROOT_ART', 'PROP', 'UTIL', 'CODEC', 'READER', 'STOCK', 'key')
)
package, digest, record, read, write, write_png, write_json = (
    UTIL[name] for name in ('package', 'digest', 'record', 'read', 'write', 'write_png', 'write_json')
)
COVERAGE = FIRST['MAP']['coverage']
ERRORS = FIRST['CART']['alpha_error']
DIRECTIONS = ('screen-right profile', 'rear view', 'screen-left profile', 'front view')
SELECTION = {
    42: (14201, 110, HERE / 'ink-fox-compact-master.png',
         ((745, 66, 1080, 558), (170, 81, 515, 557), (759, 681, 1090, 1176), (186, 689, 557, 1173)),
         (96090, 113890, 99447, 123120)),
    43: (14301, 101, HERE / 'lingzhi-compact-master.png',
         ((686, 66, 1005, 640), (116, 66, 508, 639), (693, 719, 1010, 1277), (141, 717, 521, 1277)),
         (102007, 119348, 95839, 113583)),
    44: (14401, 109, ROOT_ART / 'avatar-44-jade-palm-bamboo-bear/idle-four-directions-v1.png',
         ((755, 650, 1117, 1240), (143, 38, 601, 639), (753, 36, 1124, 643), (153, 653, 593, 1236)),
         (145218, 204076, 149178, 195307)),
}
FOX_BODY = {0: (23, 0, 71, 59), 2: (0, 0, 48, 59)}


def check_source(client):
    prior = {r['avatarRoleId']: r for r in read(FIRST['PRIOR_SOURCE'])['resources']}
    archive_prefix = FIRST['PREFIX']
    records = {}
    with ZipFile(UTIL['ARCHIVE']) as archive:
        exe = archive.read(archive_prefix + 'Client.exe')
        if FIRST['FORMAT'] not in exe or (client and (client / 'Client.exe').read_bytes() != exe):
            raise ValueError('The installed stand selector differs')
        config_members = {path: archive.read(path) for path in archive.namelist()
                          if re.fullmatch(re.escape(archive_prefix) + r'object/player/Player\d+\.ini',
                                          path, flags=re.I)}
        for role, (body, scene, _, _, _) in SELECTION.items():
            info = prior[role]
            expected = info['nativePlayerIni']['source']
            name = expected['archiveEntry']
            ini = config_members[name]
            number = str(body).encode()
            consumer = re.compile(rb'(?m)^\s*body\s*=\s*' + number + rb'\s*\r?$', flags=re.I)
            owners = [member for member, data in config_members.items() if consumer.search(data)]
            parsed = re.findall(rb'(?m)^\[(stand|walk)\]\s*\n\s*body\s*=\s*(\d+)\s*\n\s*leg\s*=\s*(\d+)',
                                ini.replace(b'\r', b''))
            if owners != [name] or digest(ini) != expected['sha256'] or parsed != [
                (b'stand', number, b'1'), (b'walk', number, b'1')
            ]:
                raise ValueError(f'Independently indexed Player registration changed: {role}')
            path = name.removeprefix(archive_prefix)
            if client and (client / path).read_bytes() != ini:
                raise ValueError(f'The installed Player registration changed: {role}')
            records[role] = {'bodyId': body, 'sceneObjectId': scene,
                             'playerIni': path, 'playerIniSha256': digest(ini),
                             'soleSourceConsumer': True}
    return prior, records, {'clientSha256':digest(exe),'checkedPlayerConfigurations':len(config_members),
                            'bodyPathStem':FIRST['FORMAT'].decode('ascii')}


def art_ownership(master, regions, connected_sizes):
    receipt = master.with_suffix('.png.generation.json')
    proof = record(master)
    if proof['sha256'] != read(receipt)['sha256']:
        raise ValueError(f'Original atlas changed after component review: {master.name}')
    with Image.open(master) as source:
        if source.mode != 'RGBA' or source.getchannel('A').getextrema()[0] != 0:
            raise ValueError('Atlas lost the original transparent matte')
        alpha = source.getchannel('A')
        counts = [sum(alpha.crop(region).histogram()[8:]) for region in regions]
        total = sum(alpha.histogram()[8:])
    if (sum(counts) > total or 1 - sum(counts) / total > .001
            or any(count < connected or count - connected > 500 for count, connected in zip(counts, connected_sizes, strict=True))):
        raise ValueError(f'Connected foreground components no longer fit their own cells: {master.name}')
    return {'source': proof, 'generation': record(receipt), 'connectedAreaA8ByPose': connected_sizes,
            'retainedVisibleAlphaCount':sum(counts),'isolatedNoiseOutsideCount':total-sum(counts)}


def normalized_body(avatar, position, source, region, reference):
    primary = FOX_BODY.get(position) if avatar == 42 else None
    stock_pose = reference.crop(primary) if primary else reference
    if primary:
        total = COVERAGE(reference.getchannel('A'))[0]['pixels']
        visible = COVERAGE(stock_pose.getchannel('A'))[0]['pixels']
        if total - visible != 1:
            raise ValueError('Unexpected fixed-source content outside the ink fox body')
    art, fit = FIRST['register_pose'](source, region, stock_pose)
    if primary:
        image = Image.new('RGBA', reference.size)
        image.paste(art, primary[:2])
        fit.update(originalForegroundRegionLTRB=primary, isolatedOriginalPixelExcluded=1)
    else:
        image = art
    return image, stock_pose, primary, fit


def build(check, client):
    history, registrations, selector = check_source(client)
    data, _, entries = package(STOCK)
    inventory = {key(row['path']): row for row in entries}
    board = Image.new('RGBA', (600, 405), '#2c4438')
    ink = ImageDraw.Draw(board)
    items, contracts, tracks = [], [], []
    for line, (role, (body, _, art, owned_cells, connected_sizes)) in enumerate(SELECTION.items()):
        native = f'object/body/body{body}_stand.img'
        if client and (client / native).exists():
            raise ValueError(f'A loose resource would hide the packed native animation: {native}')
        historic_source = next(item for item in history[role]['actions'] if item['action'] == 'stand')
        entry = inventory[native]
        raw, compressed = READER.unpack_resource(data, entry)
        if (entry, compressed, raw[:40].hex()) != (historic_source['index'],historic_source['compressedSha256'],
                                                    historic_source['headerHex']):
            raise ValueError(f'Fixed body header or pack index changed: {role}')
        meta, _ = CODEC['inspect_native'](raw, metadata_only=True)
        if (meta['frameCount'], meta['directions'], tuple(meta['declaredCanvas'])) != (4,4,(100,100)):
            raise ValueError(f'Expected four original standing pose entries: {role}')
        source = art_ownership(art, owned_cells, connected_sizes)
        pictures, before, regions, prepared = {}, {}, {}, {}
        for frame, rect in zip(meta['frames'], owned_cells, strict=True):
            n = frame['index']
            if frame['empty'] or frame['pixelMode'] != 3:
                raise ValueError(f'Expected drawable native data in {role}/{n}')
            stock = CODEC['decode_native_frame'](raw, frame)
            pictures[n], before[n], regions[n], prepared[n] = normalized_body(role,n,art,rect,stock)
        output, _, decoded = CODEC['replace_frames'](raw,pictures)
        previews, verification, prefix = [], [], 0
        for (frame, image), original in zip(decoded, meta['frames'], strict=True):
            n = frame['index']
            start = frame['pixelDataOffset']
            if (output[prefix:start] != raw[prefix:start]
                    or frame['frameOffset'] != original['frameOffset']
                    or (frame['width'],frame['height']) != (original['width'],original['height'])):
                raise ValueError(f'Native frame window or anchor changed: {role}/{n}')
            prefix = start + frame['pixelByteLength']
            primary = regions[n]
            active = image.crop(primary) if primary else image
            if primary and COVERAGE(active.getchannel('A')) != [
                {'box':[b['box'][0] - primary[0],b['box'][1] - primary[1],
                         b['box'][2] - primary[0],b['box'][3] - primary[1]], 'pixels':b['pixels']}
                for b in COVERAGE(image.getchannel('A'))
            ]:
                raise ValueError(f'Ink fox pixels extend beyond the active body window: {role}/{n}')
            source_alpha, output_alpha = (COVERAGE(raster.getchannel('A')) for raster in (before[n],active))
            edge, area = ERRORS(source_alpha, active.getchannel('A'))
            if (edge > 1 or area > .12 or source_alpha[0]['box'][3] != output_alpha[0]['box'][3]
                    or image.tobytes() == CODEC['decode_native_frame'](raw, original).tobytes()):
                raise ValueError(f'Unexpected standing ground or matte at {role}/{n}')
            file = write_png(HERE / str(role) / f'stand-{n:02d}.png',image,check)
            previews.append({'index':n,**file})
            dx, dy = frame['frameOffset']
            verification.append({'index':n,'facing':DIRECTIONS[n],'nativeSize':list(image.size),
                                 'offsetXY':frame['frameOffset'], 'edgeDelta':edge,'areaDelta':area,
                                 'groundY':dy+output_alpha[0]['box'][3],
                                 'sourceComponentAlpha':source_alpha,'readbackComponentAlpha':output_alpha,
                                 'render':file, **prepared[n]})
            right, top = n*150, line*135
            board.alpha_composite(image,(right+24+dx,top+15+dy))
            ink.text((right+6,top+6),f'{role} / {DIRECTIONS[n]}',fill='#eedebb')
        if output[prefix:] != raw[prefix:] or len(output)!=len(raw) or len({p['sha256'] for p in previews})!=4:
            raise ValueError(f'Altered container envelope or pose alias: {role}')
        slot = {'nativePath':entry['path'].replace('\\','/'),'sourceSha256':digest(raw),
                'sourcePacked':True,'sourceLoose':False}
        items.append({**slot,**write(HERE/str(role)/Path(native).name,output,check),'frames':previews})
        contracts.append({**slot,'sourcePackageEntry':entry,'sourceCompressedSha256':compressed,'metadata':meta})
        tracks.append({'avatarRoleId':role,'nativePath':native,'registration':registrations[role],
                       'artistSource':source,'frames':verification})
    contact = write_png(HERE/'native-contact.png',board,check)
    proof = write_json(HERE/'art-evidence.json',{'schemaVersion':1,'nativeSelector':selector,
                      'historicalSource':record(FIRST['PRIOR_SOURCE']),'tracks':tracks,'contact':contact},check)
    write_json(HERE/'manifest.json',{'schemaVersion':1,'evidence':proof,'items':items},check)
    return items,contracts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-data',type=Path,default=STOCK)
    parser.add_argument('--verify-client',type=Path)
    parser.add_argument('--overlay',choices=('temporary-standing-second-fixture-v1','temporary-standing-second-live-v1'),
                        default='temporary-standing-second-fixture-v1')
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    args = parser.parse_args()
    items, contracts = build(args.check,args.verify_client)
    manifest,contract = PROP['overlay'](HERE/args.overlay,args.base_data,items,contracts,args.check)
    if args.fixture:
        UTIL['fixture'](args.base_data,manifest,contract,args.check)
    print(f"Verified {len(items)} temporary standing bodies and {sum(len(item['frames']) for item in items)} poses.")


if __name__ == '__main__':
    main()
