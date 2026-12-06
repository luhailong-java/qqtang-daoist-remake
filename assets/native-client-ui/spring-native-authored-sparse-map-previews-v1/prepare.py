"""Build native room cards for sparse terrain with proven authored image coverage."""

import argparse
from collections import defaultdict
import importlib.util
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
V2 = HERE.with_name('spring-native-authored-map-previews-v2')
GEOMETRY = HERE / 'source-geometry.json'
SHARED_PREPARE = V2 / 'prepare.py'
STANDING_RECEIPT = ROOT / 'assets/maps/spring-native-standing-prop-fit-v1/installation-receipt.json'
EXCLUSIONS = (
    ('spring-native-authored-map-previews-v2/manifest.json', 'items'),
    ('spring-native-authored-map-previews-v3/manifest.json', 'items'),
    ('spring-native-pve-map-previews-v1/manifest.json', 'items'),
    ('spring-replay-map-previews-v1/installation-receipt.json', 'resources'),
    ('spring-native-map-mode-select-v1/installation-receipt.json', 'resources'),
    ('spring-native-tutorial-map-art-v1/manifest.json', 'items'),
)
MATCH_ANCHORS = {(2, 1, 4, 11001), (1, 0, 0, 11004), (1, 0, 4, 11005),
                 (1, 14, 4, 11006), (1, 1, 12, 11007)}
MATCH_SEAMS = {11004: (599, 0, 159), 11001: (559, 160, 479)}
SPORTS_GROUNDS = {7012, 7013, 7014}


def load_pipeline():
    spec = importlib.util.spec_from_file_location('room_card_pipeline', SHARED_PREPARE)
    pipeline = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(pipeline)
    pipeline.HERE = HERE
    pipeline.GEOMETRY = GEOMETRY
    pipeline.BASE = STANDING_RECEIPT
    pipeline.render_board = lambda layout, art, cache: render_board(pipeline, layout, art, cache)[0]
    return pipeline


def paste_commands(pipeline, anchors, art, cache, extend):
    board = Image.new('RGBA', (600, 520))
    for _, _, x, y, ident in anchors:
        row = art[ident]
        if ident not in cache:
            with Image.open(pipeline.checked(row['art'])) as image:
                if image.mode != 'RGBA' or list(image.size) != row['size']:
                    raise ValueError(f'Unexpected authored sprite dimensions or mode: {ident}')
                cache[ident] = image.copy()
        sprite = cache[ident]
        if ident in extend:
            widened = Image.new('RGBA', (sprite.width + 1, sprite.height))
            widened.paste(sprite, (0, 0))
            widened.paste(sprite.crop((sprite.width - 1, 0, sprite.width, sprite.height)), (sprite.width, 0))
            sprite = widened
        ox, oy = row['mapElemOffset']
        fx, fy = row['nativeFrameOffset']
        board.alpha_composite(sprite, (x * pipeline.CELL - ox + fx, y * pipeline.CELL - oy + fy))
    return board


def render_board(pipeline, layout, art, cache):
    width, height, anchors = pipeline.collect_commands(layout, art)
    if (width, height, pipeline.CELL) != (15, 13, 40):
        raise ValueError('The sparse-board proof applies to 15 x 13 maps with a 40 px cell')
    terrain = layout['layers'][2]['values']
    ground, = [ident for ident in terrain if ident > 0]
    original = paste_commands(pipeline, anchors, art, cache, extend=())
    alpha = original.getchannel('A')
    if ground in SPORTS_GROUNDS:
        footprint = art[ground]
        if (terrain != [ground] + [0] * 194 or footprint['size'] != [600, 520]
                or footprint['mapElemOffset'] != [0, 0] or footprint['nativeFrameOffset'] != [0, 0]
                or cache[ground].getchannel('A').getextrema() != (255, 255)
                or alpha.getextrema() != (255, 255)):
            raise ValueError('The sports ground does not cover precisely one complete board')
        return original.convert('RGB'), {'fullBoardGroundId': ground, 'edgeExtensions': []}

    positions = {(layer, x, y, ident) for layer, _, x, y, ident in anchors}
    if (ground != 11001 or set(terrain) - {-11001, 0, 11001} or not MATCH_ANCHORS <= positions
            or sum(ident in MATCH_SEAMS for _, _, _, ident in positions) != len(MATCH_SEAMS)):
        raise ValueError('The supported match scenery anchors or terrain values changed')
    for ident, dimensions in ((11001, [520, 320]), (11004, [600, 160])):
        if (art[ident]['size'] != dimensions or art[ident]['mapElemOffset'] != [1, 0]
                or art[ident]['nativeFrameOffset'] != [0, 0]
                or cache[ident].getchannel('A').getextrema() != (255, 255)):
            raise ValueError(f'Match ground or scenery no longer supports the one-pixel seam proof: {ident}')

    seam_mask = Image.new('L', original.size)
    draw = ImageDraw.Draw(seam_mask)
    for x, top, bottom in MATCH_SEAMS.values():
        draw.line((x, top, x, bottom), fill=255)
    missing = alpha.point([255] * 255 + [0])
    if ImageChops.difference(missing, seam_mask).getbbox():
        raise ValueError('Authored art has uncovered pixels outside the recorded one-pixel seams')
    completed = paste_commands(pipeline, anchors, art, cache, extend=MATCH_SEAMS)
    if completed.getchannel('A').getextrema() != (255, 255):
        raise ValueError('One-pixel edge extension did not cover the board')
    difference = ImageChops.difference(original.convert('RGB'), completed.convert('RGB'))
    unchanged_area = ImageChops.invert(seam_mask).convert('RGB')
    if ImageChops.multiply(difference, unchanged_area).getbbox():
        raise ValueError('One-pixel extension changed preexisting opaque scenery')
    return completed.convert('RGB'), {'fullBoardGroundId': None, 'edgeExtensions': [
        {'elementId': ident, 'boardPixelColumn': x, 'inclusiveRows': [top, bottom]}
        for ident, (x, top, bottom) in MATCH_SEAMS.items()
    ]}


def stock_card(pipeline, data):
    metadata, _ = pipeline.CODEC['inspect_native'](data, metadata_only=True)
    if len(metadata['frames']) != 1:
        return None
    frame, = metadata['frames']
    if (metadata['version'] != 65536 or metadata['directions'] != 1 or metadata['trailingByteLength']
            or frame['pixelMode'] != 3 or frame['pixelDataOffset'] != 68 or frame['frameOffset'] != [0, 0]
            or frame['empty'] or not (128 <= frame['width'] <= 160 and 112 <= frame['height'] <= 136)
            or len(data) != 68 + frame['width'] * frame['height'] * 3):
        return None
    original = pipeline.CODEC['decode_native_frame'](data, frame)
    return metadata if original.getchannel('A').getextrema() == (255, 255) else None


def capture(pipeline):
    art, active = pipeline.art_registry()
    excluded_sources = []
    for relative, field in EXCLUSIONS:
        source = HERE.parent / relative
        excluded_sources.append({**pipeline.record(source), 'resourceField': field})
        active.update(pipeline.native_key(row['nativePath']) for row in pipeline.read(source)[field])
    catalog = pipeline.read(pipeline.REFERENCE / 'catalog.json')
    registry = catalog['source']
    map_index = {row['fileName']: row for row in pipeline.read(pipeline.REFERENCE / 'index.json')['maps']}
    choices_by_path = defaultdict(list)
    for row in catalog['entries']:
        if row['previewFileName']:
            choices_by_path[row['previewFileName'].lower()].append(row)

    cache, selected, source_art, rejected = {}, [], set(), []
    with pipeline.source_archive() as archive:
        if pipeline.sha(archive.read(registry['archiveEntry'])) != registry['sha256']:
            raise ValueError('The original map selector registry differs')
        index = pipeline.CODEC['reader'].parse_index(archive.read(pipeline.PREFIX + 'data/object.idx'),
            archive.getinfo(pipeline.PREFIX + 'data/object.pkg').file_size)
        packed = {pipeline.native_key(row['path']) for row in index['entries']}
        names = set(archive.namelist())
        for thumbnail, choices in sorted(choices_by_path.items()):
            maps = {row['mapFileName'] for row in choices}
            native = 'map/' + thumbnail
            if (native in active or native in packed or pipeline.PREFIX + native not in names
                    or len(maps) != 1 or any(row['selectableFlag'] != 1 for row in choices)):
                continue
            name, = maps
            if name[:-4] + '.img' != thumbnail or name not in map_index:
                continue
            evidence = map_index[name]
            map_file = pipeline.REFERENCE / evidence['jsonFile']
            layout = pipeline.read(map_file)
            terrain = layout['layers'][2]['values']
            grounds = [ident for ident in terrain if ident > 0]
            if 0 not in terrain or len(grounds) != 1 or grounds[0] not in SPORTS_GROUNDS | {11001}:
                continue
            map_evidence = pipeline.record(map_file)
            native_map = 'map/' + name
            if (map_evidence['sha256'] != evidence['exportedJsonSha256']
                    or pipeline.sha(archive.read(pipeline.PREFIX + native_map)) != evidence['sha256']
                    or layout['source']['sha256'] != evidence['sha256']):
                raise ValueError(f'Pinned native map geometry differs: {name}')
            original = archive.read(pipeline.PREFIX + native)
            metadata = stock_card(pipeline, original)
            ids = {ident for layer in layout['layers'] for ident in layer['values'] if ident > 0}
            if metadata is None or ids - art.keys():
                rejected.append({'nativePath': native, 'reason': 'Stock framing or active original sprite set differs'})
                continue
            try:
                _, coverage = render_board(pipeline, layout, art, cache)
            except ValueError as error:
                rejected.append({'nativePath': native, 'reason': str(error)})
                continue
            source_art.update(ids)
            selected.append({'nativePath': native, 'sourceSha256': pipeline.sha(original),
                'headerHex': original[:68].hex(), 'metadata': metadata, 'nativeMap': native_map,
                'mapSha256': evidence['sha256'], 'mapEvidence': map_evidence, 'standingElementIds': sorted(ids),
                'selectorEntries': [{key: row[key] for key in ('id', 'family', 'mapFileName', 'previewFileName', 'selectableFlag')}
                                    for row in choices], 'coverage': {**coverage, 'emptyGroundCells': terrain.count(0)}})
    if not selected:
        raise ValueError('No sparse-ground cards pass the pinned art and geometry proof')
    return {'schemaVersion': 1, 'sourceArchiveSha256': pipeline.ARCHIVE_SHA,
        'nativeSelectorRegistry': {'archiveMember': registry['archiveEntry'], 'sha256': registry['sha256']},
        'sharedPipeline': pipeline.record(SHARED_PREPARE), 'actualOriginalArtReadback': pipeline.record(STANDING_RECEIPT),
        'excludedPreviewSources': excluded_sources, 'standingArtwork': [art[ident] for ident in sorted(source_art)],
        'items': selected, 'rejectedAfterFramingOrLayoutGate': rejected}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture', action='store_true')
    parser.add_argument('--verify-source', action='store_true')
    parser.add_argument('--verify-client', type=Path)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()

    pipeline = load_pipeline()
    if args.capture:
        geometry = capture(pipeline)
        pipeline.emit(GEOMETRY, pipeline.json_bytes(geometry), args.check)
    else:
        geometry = pipeline.read(GEOMETRY)
    pipeline.checked(geometry['sharedPipeline'])
    if args.verify_source and not args.capture and capture(pipeline) != geometry:
        raise ValueError('Pinned sources, sparse coverage proof or existing room card exclusions changed')
    if args.verify_client:
        for row in geometry['items']:
            for path_key, sha_key in (('nativeMap', 'mapSha256'), ('nativePath', 'sourceSha256')):
                if pipeline.sha((args.verify_client / row[path_key]).read_bytes()) != row[sha_key]:
                    raise ValueError(f'Installed client input differs: {row[path_key]}')
        print(f'Verified {len(geometry["items"])} original loose room cards and their corresponding native maps.')
    pipeline.export(geometry, args.check)


if __name__ == '__main__':
    main()
