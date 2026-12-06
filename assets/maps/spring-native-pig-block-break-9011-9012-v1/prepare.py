"""Build the original rice block and crate with both native states per prop."""
import argparse
from collections import Counter
from pathlib import Path
import re
import runpy
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TOOLS = runpy.run_path(str(HERE.parent / 'spring-native-exploration-jade-tree-16110-v1/prepare.py'))
MOTION = TOOLS['MOTION']
CODEC = TOOLS['CODEC']
READER = TOOLS['READER']
ORIGINAL = TOOLS['ORIGINAL']
MASTER = HERE / 'break-master-v1.png'
PROVENANCE = MASTER.with_suffix('.png.generation.json')
MAPS = TOOLS['MAPS']
REGISTRY = TOOLS['REGISTRY']
read = TOOLS['read']
record = TOOLS['record']
write = TOOLS['write']
write_json = TOOLS['write_json']
write_png = TOOLS['write_png']
digest = TOOLS['digest']
package = TOOLS['package']

ELEMENTS = {
    9011: ('Rice block', 19, 878, 0, '9011-rice-block-v2.png'),
    9012: ('Wooden crate', 21, 872, 2, '9012-wooden-crate-v3.png'),
}
PHASES = ('impact', 'split', 'lift', 'fragment')
MASTER_SIZE = (1774, 887)


def art_provenance():
    proof = read(PROVENANCE)
    if (proof['route'] != 'builtin' or proof['sha256'] != record(MASTER)['sha256']
            or (proof['width'], proof['height']) != MASTER_SIZE or len(proof['references']) != 5):
        raise ValueError('The rendered break atlas differs from its selected generation record')
    for item in (*proof['references'], proof['prompt'], proof['submission'], proof['returnedMetadata']):
        actual = record(ROOT / item['file'])
        if (actual['file'], actual['sha256']) != (item['file'], item['sha256']):
            raise ValueError('An original generation input or returned receipt changed')
    args = read(ROOT / proof['submission']['file'])['arguments']
    if (args['referenced_image_paths'] != [item['actualInputAbsolutePath'] for item in proof['references']]
            or not args['transparent_background']
            or args['prompt'] + '\n' != (ROOT / proof['prompt']['file']).read_text(encoding='utf-8')):
        raise ValueError('The generated atlas does not match the preserved call')
    return record(PROVENANCE)


def map_placements():
    uses = {element: [] for element in ELEMENTS}
    for path in sorted(MAPS.glob('*.json')):
        for layer in read(path)['layers']:
            counts = Counter(layer['values'])
            for element, placements in uses.items():
                if counts[-element] or (counts[element] and layer['index'] != 1):
                    raise ValueError(f'Unexpected prop placement for {element} in {path.name}')
                if counts[element]:
                    placements.append({'map': path.stem + '.map','layer':layer['index'],'count':counts[element],
                                       'evidence':record(path)})
    return uses


def break_picture(atlas, row, frame):
    col = frame['index']
    width, height = atlas.size
    rect = (col * width // 4, row * height // 2, (col + 1) * width // 4, (row + 1) * height // 2)
    cell = atlas.crop(rect)
    matte = cell.getchannel('A')
    box = matte.point(lambda alpha: 255 if alpha >= 8 else 0).getbbox()
    if box is None or min(box[0], box[1], cell.width - box[2], cell.height - box[3]) < 8:
        raise ValueError(f'Atlas pose {row}/{col} is clipped or crosses its cell')
    art = cell.crop(box)
    scale_x, scale_y = frame['width'] / art.width, frame['height'] / art.height
    aspect_adjustment = abs(scale_x / scale_y - 1)
    if aspect_adjustment > 0.15:
        raise ValueError(f'Atlas pose {row}/{col} requires excessive aspect adjustment')
    registered = art.convert('RGBa').resize((frame['width'], frame['height']),
                                           Image.Resampling.LANCZOS).convert('RGBA')
    registration = {'atlasCellLTRB':rect,'visibleCropWithinCellLTRB':box,
                    'aspectAdjustment':round(aspect_adjustment,6)}
    if row == 1 and col == 3:
        # Tighten lightly antialiased fringes inside the wider final crate separation.
        cutoff = 52
        matte = registered.getchannel('A').point(lambda a: max(0, round((a - cutoff) * 255 / (255 - cutoff))))
        registered.putalpha(matte)
        registration['fringeMatteCutoff'] = cutoff
    return registered, registration


def native_replacement(entry, source, atlas, row_index, owned, action, board, seen, check):
    meta, _ = CODEC['inspect_native'](source, metadata_only=True)
    expected_count = 4 if action == 'die' else 1
    if (meta['version'], meta['directions'], meta['frameCount'], meta['trailingByteLength']) != (65536, 1, expected_count, 0):
        raise ValueError('Native action no longer has the expected frame count and direction')
    frames = meta['frames']
    decoded_source = [CODEC['decode_native_frame'](source, frame) for frame in frames]
    original_digests = {digest(frame.tobytes()) for frame in decoded_source}
    if len(original_digests) != expected_count or any(frame['pixelMode'] != 3 or frame['empty'] for frame in frames):
        raise ValueError('Unexpected shared, empty, or incompatible native frame')
    artwork, adjustments = {}, {}
    for frame, pixels in zip(frames, decoded_source, strict=True):
        index = frame['index']
        if action == 'die':
            artwork[index], adjustments[index] = break_picture(atlas, row_index, frame)
        else:
            shape = {'index':index,'nativeSize':[frame['width'],frame['height']],
                     'sourceAlpha':MOTION['coverage'](pixels.getchannel('A'))}
            with Image.open(owned) as same_id:
                artwork[index], adjustments[index] = MOTION['registration'](same_id, shape)
            if owned.name == '9012-wooden-crate-v3.png':
                painted = artwork[index]
                # The old crate candidate fills all four square corners at native size.
                # Cut a small rounded edge so the beveled painted crate can composite.
                matte = Image.new('L', (painted.width * 4, painted.height * 4))
                ImageDraw.Draw(matte).rounded_rectangle((0, 0, matte.width - 1, matte.height - 1),
                                                        radius=18, fill=255)
                matte = matte.resize(painted.size, Image.Resampling.LANCZOS)
                painted.putalpha(ImageChops.multiply(painted.getchannel('A'), matte))
                adjustments[index]['roundedCornerMatteRadiusPx'] = 4.5

    native, _, new_frames = CODEC['replace_frames'](source, artwork)
    native_path = entry['path'].replace('\\', '/')
    basename = Path(native_path).name
    out = HERE / str(tuple(ELEMENTS)[row_index])
    patch = write(out / basename, native, check)
    records, cursor = [], 0
    for (frame, new), previous in zip(new_frames, decoded_source, strict=True):
        index = frame['index']
        offset = frame['pixelDataOffset']
        if native[cursor:offset] != source[cursor:offset]:
            raise ValueError('Encoding changed an original canvas or frame header')
        cursor = offset + frame['pixelByteLength']
        original_alpha = MOTION['coverage'](previous.getchannel('A'))
        stored_alpha = MOTION['coverage'](new.getchannel('A'))
        for orig, result in zip(original_alpha, stored_alpha, strict=True):
            delta = max(abs(a-b) for a,b in zip(orig['box'],result['box'],strict=True))
            ratio = result['pixels'] / orig['pixels']
            if delta > 1 or not 0.80 <= ratio <= 1.20:
                raise ValueError(f'{basename} frame {index} exceeds the native alpha envelope: {delta}, {ratio}')
        raster = digest(new.tobytes())
        if raster in seen or new.getchannel('A').getextrema() != (0,255):
            raise ValueError(f'{basename} frame {index} has repeated raster {raster in seen} or alpha {new.getchannel("A").getextrema()}')
        seen.add(raster)
        column = 0 if action == 'stand' else index + 1
        x, y = 15 + column * 67, 26 + row_index * 88
        dx, dy = frame['frameOffset']
        panel = Image.new('RGBA',(65,64),'#365048')
        panel.alpha_composite(new,(5+dx, 2+dy))
        board.alpha_composite(panel,(x,y))
        preview = write_png(out / f'{action}-{index:02d}.png', new, check)
        records.append({'index':index,**preview,'phase':'standing' if action=='stand' else PHASES[index],
                        'nativeSize':[new.width,new.height],'nativeOffset':frame['frameOffset'],
                        'sourceAlpha':original_alpha,'nativeAlpha':stored_alpha,'registration':adjustments[index],
                        'decodedRgbaSha256':raster})
    if cursor != len(native) or native[cursor:] != source[cursor:]:
        raise ValueError('Native trailing data is inconsistent')
    return {**patch, 'frames':records}, meta


def build(check):
    provenance = art_provenance()
    pack, idx, entries = package(ORIGINAL)
    with ZipFile(TOOLS['ARCHIVE']) as archive:
        registry = archive.read(REGISTRY)
        if archive.read('QQTang-Local/runtime/client-patched/data/object.idx') != idx:
            raise ValueError('Fixed source index differs')
    parts = re.split(rb'(?m)^class\s+(QQTMapElem\d+)\b[^\r\n]*', registry)
    classes = dict(zip(parts[1::2], parts[2::2], strict=True))
    definitions = {item['elementId']:item for item in read(TOOLS['PRODUCTION'])['elements']}
    use = map_placements()
    board = Image.new('RGBA',(366,196),'#223d36')
    labels = ImageDraw.Draw(board)
    for index,label in enumerate(('Standing',*PHASES)):
        labels.text((16+index*67,8),label,fill='#f2e1bf')
    items, contracts, geometry, seen = [], [], [], set()
    with Image.open(MASTER) as atlas:
        if atlas.size != MASTER_SIZE or atlas.mode != 'RGBA' or atlas.getchannel('A').getextrema() != (0,255):
            raise ValueError('Break atlas is missing true transparency or has changed dimensions')
        for row_index,(element,(label,map_count,count,can_move,expected_art)) in enumerate(ELEMENTS.items()):
            prop = definitions[element]
            assert_id = re.findall(rb'(?m)^\s*imageID\s*=\s*(\d+)',classes[f'QQTMapElem{element}'.encode()])
            if assert_id != [str(element).encode()] or (
                    prop['footprintCells'],prop['gridAttr'],prop['lifeTime'],prop['canMove'],prop['mapElemOffsetRaw']) != (
                    [1,1],[0],1,can_move,[1,11]):
                raise ValueError(f'Gameplay footprint or image binding changed for {element}')
            placements = use[element]
            if (len(placements) != map_count or sum(row['count'] for row in placements) != count
                    or {r['map'] for r in placements} != {r['file'] for r in prop['usedByMaps']}):
                raise ValueError(f'Map placements differ for {element}')
            own = prop['runtimeOriginalArt']
            art_path = ROOT / own['file']
            art = record(art_path)
            line = record(ROOT / own['provenanceRecord'])
            if (art_path.name, art['sha256'],line['sha256']) != (
                    expected_art, own['sha256'], own['provenanceSha256']):
                raise ValueError(f'Standing art identity or provenance changed for {element}')
            prefix = prop['candidatePath'].lower().removesuffix('_stand.img') + '_'
            variants = {entry['path'].lower().removeprefix(prefix).removesuffix('.img'):entry
                        for entry in entries if entry['path'].lower().startswith(prefix)}
            if set(variants) != {'stand','die'}:
                raise ValueError(f'Unexpected original action variants for {element}')
            geometry.append({'elementId':element,'label':label,'visibleMapUses':placements,
                'standingArtwork':art,'standingProvenance':line,
                'standingGenerations':[record(ROOT / p) for p in own['generationRecords']],
                'breakAtlasGeneration':provenance,'mapElementOffset':prop['mapElemOffsetRaw'],'canMove':can_move})
            for action in ('stand','die'):
                entry = variants[action]
                if sum(match['packageOffset']==entry['packageOffset'] for match in entries) != 1:
                    raise ValueError('The packed resource shares a stream that needs separate review')
                source, compressed = READER.unpack_resource(pack,entry)
                if action == 'stand' and (digest(source) != prop['dimgSha256']
                                         or compressed != prop['compressedStreamSha256']):
                    raise ValueError('Source standing data differs from production index')
                native_path = entry['path'].replace('\\','/')
                common = {'nativePath':native_path,'sourceSha256':digest(source),'sourcePacked':True,'sourceLoose':False}
                patch, meta = native_replacement(entry,source,atlas,row_index,art_path,action,board,seen,check)
                record_frames = patch['frames']
                items.append({**common,**patch,'elementId':element,'action':action})
                contracts.append({**common,'sourcePackageEntry':entry,'sourceCompressedSha256':compressed,'metadata':meta})
                labels.text((16,92+row_index*88),str(element),fill='#f2e1bf')
                if len(record_frames) != (1 if action=='stand' else 4):
                    raise ValueError('Native export lost a frame')

    source_proof = write_json(HERE / 'source-geometry.json',
        {'schemaVersion':1,'registry':REGISTRY,'registrySha256':digest(registry),
         'originalPackageSha256':digest(pack),'originalIndexSha256':digest(idx),'items':geometry},check)
    preview = write_png(HERE / 'native-contact.png',
                       board.convert('RGB').resize((732,392),Image.Resampling.NEAREST),check)
    artist_manifest = {'schemaVersion':1,'sourceGeometry':source_proof,'artProvenance':provenance,
          'preview':preview,'items':items,'nativeRuntimeVerified':False,'userVisualAccepted':False}
    write_json(HERE / 'manifest.json',artist_manifest,check)
    return artist_manifest, contracts


def overlay(artist, sources, base, target, check):
    pack,index,entries = package(base)
    rows = {entry['path'].replace('\\','/').lower():entry for entry in entries}
    for item in sources:
        current = rows[item['nativePath'].lower()]
        raw, compressed = READER.unpack_resource(pack,current)
        if (current != item['sourcePackageEntry'] or digest(raw) != item['sourceSha256']
                or compressed != item['sourceCompressedSha256']):
            raise ValueError(f'Active source stream differs: {item["nativePath"]}')
    specs = {'schemaVersion':1,
             'sourceArchiveSha256':'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7',
             'sourcePackage':{'sha256':digest(pack)}, 'sourceIndex':{'sha256':digest(index)},'items':sources}
    contract = write_json(target / 'source-contract.json',specs,check)
    manifest = target / 'manifest.json'
    write_json(manifest,{'schemaVersion':1,'purpose':'Original pig arena rice block and crate standing plus break actions',
          'sourceContract':contract,'items':artist['items']},check)
    return manifest,specs


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--check',action='store_true')
    cli.add_argument('--fixture',action='store_true')
    cli.add_argument('--base-data',type=Path,default=ORIGINAL)
    cli.add_argument('--overlay',choices=('pig-block-fixture-overlay-v1','pig-block-live-overlay-v1'),
                     default='pig-block-fixture-overlay-v1')
    args = cli.parse_args()
    art,sources = build(args.check)
    manifest, specs = overlay(art,sources,args.base_data,HERE / args.overlay,args.check)
    if args.fixture:
        TOOLS['fixture'](args.base_data,manifest,specs,args.check)
    print('4 original DIMG resources and 10 distinct frames validated for 9011 and 9012.')


if __name__ == '__main__':
    main()
