"""Prepare repeatable 2001 and 2013 snow textures for the native floor layer."""
import argparse
from collections import Counter
from pathlib import Path
import re
import runpy
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
UTILITY = runpy.run_path(str(HERE.parent / 'spring-native-exploration-jade-tree-16110-v1/prepare.py'))
FLOOR = UTILITY['FLOOR']
CODEC = UTILITY['CODEC']
READER = UTILITY['READER']
ORIGINAL = UTILITY['ORIGINAL']
MAPS = UTILITY['MAPS']
ARCHIVE = UTILITY['ARCHIVE']
REGISTRY = UTILITY['REGISTRY']
read = UTILITY['read']
record = UTILITY['record']
write = UTILITY['write']
write_json = UTILITY['write_json']
write_png = UTILITY['write_png']
digest = UTILITY['digest']
package = UTILITY['package']

TILES = {
    2001: ('Frost blossom', 18, 17, 2151),
    2013: ('Glacier grain', 8, 20, 2724),
}
TILE_SIZE = (40, 40)


def placements():
    usage = {element: [] for element in TILES}
    for map_path in sorted(MAPS.glob('*.json')):
        for layer in read(map_path)['layers']:
            counts = Counter(layer['values'])
            for element, previous in usage.items():
                if counts[-element] or (counts[element] and layer['index'] != 2):
                    raise ValueError(f'{element} is used outside the floor layer in {map_path}')
                if counts[element]:
                    previous.append({'map': map_path.stem + '.map', 'layer': 2,
                                     'placements': counts[element], 'evidence': record(map_path)})
    return usage


def tile_pixels(owned, margin, header, source):
    with Image.open(owned) as artwork:
        crop = artwork.crop((margin, margin, artwork.width - margin, artwork.height - margin))
        if artwork.mode != 'RGBA' or artwork.size != (160, 160) or crop.getchannel('A').getextrema()[0] < 247:
            raise ValueError(f'Reviewed interior crop changed or contains a cutout: {owned}')
        core = crop.convert('RGB').resize(TILE_SIZE, Image.Resampling.LANCZOS)
    painted = FLOOR['SEAMLESS'](core)
    interior = (2, 2, 38, 38)
    if ImageChops.difference(core.crop(interior), painted.crop(interior)).getbbox():
        raise ValueError('Seam repair changed the painted interior')
    native, _, [(frame, decoded)] = CODEC['replace_frames'](source, {0: painted.convert('RGBA')})
    offset = header['pixelDataOffset']
    if (native[:offset] != source[:offset] or len(native) != len(source) or frame['frameOffset'] != [0, 0]
            or decoded.getchannel('A').getextrema() != (255, 255)):
        raise ValueError('Encoding changed original window or opacity')
    edge = decoded.load()
    if any(edge[0, i] != edge[39, i] or edge[i, 0] != edge[i, 39] for i in range(40)):
        raise ValueError('The decoded texture does not tile on both axes')
    return native, decoded


def build(check):
    pack, idx, entries = package(ORIGINAL)
    definitions = {row['elementId']: row for row in read(UTILITY['PRODUCTION'])['elements']}
    with ZipFile(ARCHIVE) as archive:
        registry = archive.read(REGISTRY)
        if archive.read('QQTang-Local/runtime/client-patched/data/object.idx') != idx:
            raise ValueError('The extracted source index changed')
    sections = re.split(rb'(?m)^class\s+(QQTMapElem\d+)\b[^\r\n]*', registry)
    classes = dict(zip(sections[1::2], sections[2::2], strict=True))
    uses = placements()
    manifest_items, contracts, evidence_items = [], [], []
    board = Image.new('RGB', (276, 157), '#25413c')
    draw = ImageDraw.Draw(board)

    for slot, (element, (label, margin, map_count, count)) in enumerate(TILES.items()):
        row = definitions[element]
        entry = entries[row['packageEntry']['ordinal']]
        path = entry['path'].replace('\\', '/')
        original, compressed_hash = READER.unpack_resource(pack, entry)
        metadata, _ = CODEC['inspect_native'](original, metadata_only=True)
        frame, = metadata['frames']
        source_pixels = CODEC['decode_native_frame'](original, frame)
        alias = [r['path'] for r in entries if r['packageOffset'] == entry['packageOffset']]
        prefix = entry['path'].lower().removesuffix('_stand.img') + '_'
        variants = [r['path'] for r in entries if r['path'].lower().startswith(prefix)]
        image_id = re.findall(rb'(?m)^\s*imageID\s*=\s*(\d+)', classes[f'QQTMapElem{element}'.encode()])
        if (alias != [entry['path']] or variants != alias or image_id != [str(element).encode()]
                or row['candidatePath'].replace('\\', '/') != path or digest(original) != row['dimgSha256']
                or compressed_hash != row['compressedStreamSha256']):
            raise ValueError(f'Original image binding or package stream changed for {element}')
        if (metadata['version'], metadata['declaredCanvas'], metadata['directions'], metadata['trailingByteLength'],
                source_pixels.size, source_pixels.getchannel('A').getextrema(), frame['frameOffset'],
                frame['pixelMode'], frame['pixelDataOffset']) != (65536, [40, 40], 1, 0, TILE_SIZE, (255, 255), [0, 0], 3, 68):
            raise ValueError(f'Original snow floor frame changed for {element}')
        if (row['footprintCells'], row['mapElemOffsetRaw'], row['gridAttr'], row['lifeTime'], row['canMove']) != (
                [1, 1], [0, 0], [3855], -1, 0):
            raise ValueError(f'Original floor geometry changed for {element}')
        if (len(uses[element]) != map_count or sum(use['placements'] for use in uses[element]) != count
                or {use['map'] for use in uses[element]} != {use['file'] for use in row['usedByMaps']}):
            raise ValueError(f'Observed floor usage differs from production index for {element}')

        own = row['runtimeOriginalArt']
        owned = ROOT / own['file']
        provenance = record(ROOT / own['provenanceRecord'])
        if owned.name != f'{element}-snow-v1.png' or (record(owned)['sha256'], provenance['sha256']) != (
                own['sha256'], own['provenanceSha256']):
            raise ValueError(f'Same-ID Snow original or provenance changed for {element}')
        native, decoded = tile_pixels(owned, margin, frame, original)
        if native == original:
            raise ValueError(f'Unexpected duplicate of legacy native data for {element}')
        png = write_png(HERE / str(element) / 'native-00.png', decoded, check)
        patch = write(HERE / str(element) / Path(path).name, native, check)
        fields = {'nativePath': path, 'sourceSha256': digest(original), 'sourcePacked':True,'sourceLoose':False}
        manifest_items.append({**fields, **patch, 'frames':[{'index':0, **png}],
                               'mapCount':map_count, 'placements':count, 'elementId':element})
        contracts.append({**fields, 'sourcePackageEntry':entry,'sourceCompressedSha256':compressed_hash,
                          'metadata':metadata})
        evidence_items.append({'elementId':element,'label':label,'maps':uses[element],
                               'originalArtwork':record(owned),'originalProvenance':provenance,
                               'generationRecords':[record(ROOT / path) for path in own['generationRecords']],
                               'cropLTRB':[margin, margin, 160-margin, 160-margin],
                               'nativeSize':TILE_SIZE,'nativeOffset':frame['frameOffset'],
                               'opaqueNativePixels':1600,'decodedOppositeEdgesExactlyEqual':True})
        x = 12 + 132 * slot
        draw.text((x, 9), f'{element} / {label}', fill='#f1e6c9')
        for row_index in range(3):
            for column in range(3):
                board.paste(decoded.convert('RGB'), (x + 40 * column, 25 + 40 * row_index))

    review = write_png(HERE / 'repeat-preview.png', board, check)
    geometry = write_json(HERE / 'source-geometry.json', {'schemaVersion':1,
        'sourceArchiveMember':REGISTRY,'sourceArchiveMemberSha256':digest(registry),
        'sourcePackageSha256':digest(pack),'sourceIndexSha256':digest(idx),'items':evidence_items}, check)
    artist_manifest = {'schemaVersion':1,'sourceGeometry':geometry,'preview':review,
        'items':manifest_items,'nativeRuntimeVerified':False,'userVisualAccepted':False}
    write_json(HERE / 'manifest.json', artist_manifest, check)
    return artist_manifest, contracts


def overlay(artist_manifest, source_rows, base, directory, check):
    pack, index, entries = package(base)
    by_path = {row['path'].replace('\\', '/').lower():row for row in entries}
    for source in source_rows:
        entry = by_path[source['nativePath'].lower()]
        raw, stream = READER.unpack_resource(pack, entry)
        if (entry != source['sourcePackageEntry'] or digest(raw) != source['sourceSha256']
                or stream != source['sourceCompressedSha256']):
            raise ValueError(f'The selected base uses a different stream for {source["nativePath"]}')
    source_contract = {'schemaVersion':1,
        'sourceArchiveSha256':'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7',
        'sourcePackage':{'sha256':digest(pack)},'sourceIndex':{'sha256':digest(index)},'items':source_rows}
    contract = write_json(directory / 'source-contract.json', source_contract, check)
    manifest = directory / 'manifest.json'
    write_json(manifest, {'schemaVersion':1,'purpose':'Original snow surface floors, 2001 and 2013',
                         'sourceContract':contract,'items':artist_manifest['items']}, check)
    return manifest, source_contract


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--base-data', type=Path, default=ORIGINAL)
    parser.add_argument('--overlay', choices=('snow-floors-fixture-overlay-v1','snow-floors-live-overlay-v1'),
                        default='snow-floors-fixture-overlay-v1')
    args = parser.parse_args()
    artist, contracts = build(args.check)
    manifest, source = overlay(artist, contracts, args.base_data, HERE / args.overlay, args.check)
    if args.fixture:
        UTILITY['fixture'](args.base_data, manifest, source, args.check)
    print('2001 and 2013: opaque 40x40 native snow floors, exact source frame headers and horizontal/vertical seams.')


if __name__ == '__main__':
    main()
