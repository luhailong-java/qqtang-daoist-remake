"""Prepare the final three registered native map cards from installed originals."""

import argparse
import json
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile

from PIL import Image


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
V4 = runpy.run_path(str(HERE.with_name('spring-native-authored-map-previews-v4') / 'prepare.py'))
MAP_EXPORT = runpy.run_path(str(ROOT / 'scripts/export-reference-map-data.py'))
MAPS = {
    'town16_8': ((150, 137), {217, 219}),
    'town17_8': ((150, 131), {218, 220}),
    'water16_8': ((152, 126), {17}),
}
REGISTRY = 'map/mapDesc.py'
DEFAULT_READBACK = ROOT / '.artifacts/online-art-20261206/relief-exploration-break-live-combined.json'
GEOMETRY = HERE / 'source-geometry.json'
MANIFEST = HERE / 'manifest.json'


def pipeline():
    tool = V4['load_pipeline']()
    tool.HERE = HERE
    tool.GEOMETRY = GEOMETRY
    return tool


def capture(tool, readback):
    catalog = tool.read(tool.REFERENCE / 'catalog.json')
    index = {row['fileName']: row for row in tool.read(tool.REFERENCE / 'index.json')['maps']}
    elements = {row['elementId']: row for row in tool.read(tool.PRODUCTION)['elements']}
    installed = V4['manifest_items'](tool, V4['readback_from'](readback.read_bytes()))
    items, standing = [], {}
    with tool.source_archive() as archive:
        registry_path = tool.PREFIX + REGISTRY
        registry = archive.read(registry_path)
        if tool.sha(registry) != catalog['source']['sha256']:
            raise ValueError('Native map selector registry differs')
        fixed_selector = MAP_EXPORT['parse_catalog_text'](registry.decode(catalog['source']['encoding']))
        registered = {row['id']: row for row in fixed_selector['entries']}
        for name, (size, selection_ids) in MAPS.items():
            native = 'map/' + name + '.img'
            map_name = name + '.map'
            map_path = 'map/' + map_name
            if native in installed:
                raise ValueError('The expected uninstalled selector has already been supplied: ' + native)
            choices = [row for row in catalog['entries'] if row['previewFileName'].casefold() == name + '.img']
            if {row['id'] for row in choices} != selection_ids or any(
                    row['selectableFlag'] != 1 or row['mapFileName'] != map_name
                    or row['rawFields'] != registered[row['id']]['rawFields'] for row in choices):
                raise ValueError('The native selector does not point to the exact verified map: ' + native)
            map_entry = index[map_name]
            layout_path = tool.REFERENCE / map_entry['jsonFile']
            layout_record = tool.record(layout_path)
            layout = tool.read(layout_path)
            map_sha = tool.sha(archive.read(tool.PREFIX + map_path))
            if (map_sha != map_entry['sha256'] or map_sha != layout['source']['sha256']
                    or layout_record['sha256'] != map_entry['exportedJsonSha256']):
                raise ValueError('Installed project map geometry differs from retained native layout')
            ids = sorted({value for layer in layout['layers'] for value in layer['values'] if value > 0})
            for ident in ids:
                element = elements[ident]
                key = tool.native_key(element['candidatePath'])
                manifest, patch = installed[key]
                if (patch['sourceSha256'] != element['dimgSha256'] or patch['sha256'] == patch['sourceSha256']
                        or not element['runtimeOriginalArt']):
                    raise ValueError('The map uses a mismatched or non-original object: ' + key)
                position = element['selectedFrame']
                frame, = [value for value in patch['frames'] if value['index'] == position]
                paint = {'file': frame['file'], 'sha256': frame['sha256']}
                tool.checked(paint)
                standing[ident] = {'elementId': ident, 'nativeStandingPath': patch['nativePath'],
                                   'originalStandingSha256': patch['sourceSha256'], 'installedStandingSha256': patch['sha256'],
                                   'installedManifest': manifest, 'selectedFrame': position, 'art': paint,
                                   'size': element['selectedFrameSize'], 'footprint': element['footprintCells'],
                                   'mapElemOffset': element['mapElemOffsetRaw'],
                                   'nativeFrameOffset': element['selectedFrameOffsetRaw']}
            board = tool.render_board(layout, standing, {})
            if board.size != (600, 520):
                raise ValueError('Unevidenced map canvas for ' + native)
            original = archive.read(tool.PREFIX + native)
            metadata, _ = tool.CODEC['inspect_native'](original, metadata_only=True)
            frame, = metadata['frames']
            if (metadata['version'], metadata['directions'], metadata['trailingByteLength'],
                    frame['pixelMode'], frame['pixelDataOffset'], tuple(frame['frameOffset']),
                    frame['width'], frame['height'], frame['empty']) != (65536, 1, 0, 3, 68, (0, 0), *size, False):
                raise ValueError('Unexpected native card frame contract: ' + native)
            if tool.CODEC['decode_native_frame'](original, frame).getchannel('A').getextrema() != (255,255):
                raise ValueError('Unexpected native card transparency: ' + native)
            items.append({'nativePath': native,'sourceSha256': tool.sha(original),'headerHex': original[:68].hex(),
                          'metadata': metadata,'nativeMap': map_path,'mapSha256': map_sha,'mapEvidence': layout_record,
                          'standingElementIds': ids,'selectorEntries': choices,
                          'coverage': {'opaqueBoardPixels': board.width * board.height,
                                       'emptyTerrainCells': layout['layers'][2]['values'].count(0),
                                       'uncoveredBoardPixels': 0}})
    return {'schemaVersion':1,'sourceArchiveSha256':tool.ARCHIVE_SHA,'nativeSelectorRegistry':{
                'archiveMember':registry_path,'sha256':tool.sha(registry)}, 'actualOriginalArtReadback':tool.record(readback),
            'sharedPipeline':tool.record(HERE.with_name('spring-native-authored-map-previews-v2')/'prepare.py'),
            'items':items, 'standingArtwork': [standing[ident] for ident in sorted(standing)]}


def verify_client(tool, geometry, client):
    package=(client/'data/object.pkg').read_bytes()
    index=(client/'data/object.idx').read_bytes()
    reader=tool.CODEC['reader']
    indexed={tool.native_key(row['path']):row for row in reader.parse_index(index,len(package))['entries']}
    if tool.sha((client/REGISTRY).read_bytes())!=geometry['nativeSelectorRegistry']['sha256']:
        raise ValueError('Client selector registry differs from fixed original')
    for row in geometry['items']:
        for path_field, digest_field in (('nativeMap','mapSha256'),('nativePath','sourceSha256')):
            if tool.sha((client/row[path_field]).read_bytes())!=row[digest_field]:
                raise ValueError('Client map or pre-install preview differs: '+row[path_field])
        if row['nativePath'] in indexed:
            raise ValueError('The selector preview has a packed shadow')
    for row in geometry['standingArtwork']:
        path=tool.native_key(row['nativeStandingPath'])
        patch,=[record for record in tool.read(tool.checked(row['installedManifest']))['items']
                if tool.native_key(record['nativePath'])==path]
        loose=client/path
        if (path in indexed) != patch['sourcePacked'] or loose.is_file() != patch['sourceLoose']:
            raise ValueError('Standing art active source type differs: '+path)
        raw=[reader.unpack_resource(package,indexed[path])[0]] if path in indexed else []
        if loose.is_file():
            raw.append(loose.read_bytes())
        if not raw or any(tool.sha(source)!=row['installedStandingSha256'] for source in raw):
            raise ValueError('Live installed art digest differs: '+path)
        meta,_=tool.CODEC['inspect_native'](raw[0],metadata_only=True)
        frame,=[entry for entry in meta['frames'] if entry['index']==row['selectedFrame']]
        actual=tool.CODEC['decode_native_frame'](raw[0],frame)
        with Image.open(tool.checked(row['art'])) as expected:
            if (actual.mode,actual.size,actual.tobytes()) != (expected.mode,expected.size,expected.tobytes()):
                raise ValueError('Live original-art pixels differ: '+path)
    print(f'Verified live selector registry, 3 room cards/maps and {len(geometry["standingArtwork"])} standing frames.')


def fixture(tool, geometry):
    with tempfile.TemporaryDirectory(prefix='last-native-room-cards-') as directory:
        client=Path(directory)
        (client/'map').mkdir()
        immutable=['Client.exe',REGISTRY,*[item['nativeMap'] for item in geometry['items']]]
        cards=[item['nativePath'] for item in geometry['items']]
        (client/'Client.exe').write_bytes(b'Inert native installer fixture, not an executable.')
        with tool.source_archive() as archive:
            for path in [*immutable[1:],*cards]:
                (client/path).write_bytes(archive.read(tool.PREFIX+path))

        def sample():
            return {path:tool.sha((client/path).read_bytes()) for path in [*immutable,*cards]}

        def install(*flags):
            command=(sys.executable,'-B',str(ROOT/'scripts/install-native-ui.py'),'--client-root',str(client),
                     '--manifest',str(MANIFEST),*flags)
            proc=subprocess.run(command,cwd=ROOT,capture_output=True,text=True,encoding='utf-8',check=True)
            return json.loads(proc.stdout.splitlines()[-1])

        initial=sample()
        target={**initial,**{item['nativePath']:item['sha256'] for item in tool.read(MANIFEST)['items']}}
        if install()['verifiedFileCount']!=3 or not install('--apply').get('applied') or sample()!=target:
            raise ValueError('Fixture did not change exactly the three loose thumbnails')
        if not install('--apply').get('alreadyInstalled') or sample()!=target:
            raise ValueError('Fixture did not apply idempotently')
        if install('--restore')['restoredFiles']!=3 or sample()!=initial:
            raise ValueError('Fixture did not restore exact original bytes')
        return {'schemaVersion':1,'manifest':tool.record(MANIFEST),'applyReapplyRestoreVerified':True,
                'nativeRuntimeVerified':False,'before':initial,'after':target,'restored':sample()}


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--capture',action='store_true')
    cli.add_argument('--verify-source',action='store_true')
    cli.add_argument('--verify-client',type=Path)
    cli.add_argument('--readback',type=Path,default=DEFAULT_READBACK)
    cli.add_argument('--fixture',action='store_true')
    cli.add_argument('--check',action='store_true')
    args=cli.parse_args()
    tool=pipeline()
    if args.capture:
        geometry=capture(tool,args.readback.resolve(strict=True))
        tool.emit(GEOMETRY,tool.json_bytes(geometry),args.check)
    else:
        geometry=tool.read(GEOMETRY)
    tool.checked(geometry['sharedPipeline'])
    if args.verify_source and capture(tool,args.readback.resolve(strict=True))!=geometry:
        raise ValueError('Fixed source, lookup registry or verified scene assets differ')
    if args.verify_client:
        verify_client(tool,geometry,args.verify_client.resolve(strict=True))
    tool.export(geometry,args.check)
    if args.fixture:
        proof=fixture(tool,geometry)
        tool.emit(HERE/'fixture-receipt.json',tool.json_bytes(proof),args.check)


if __name__=='__main__':
    main()
