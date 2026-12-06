"""Bind the practice map's exact alias of the original water stone."""

import argparse
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
G = runpy.run_path(str(HERE.parent / 'spring-native-transparent-props-wave-v3/prepare.py'))
M, READER, SOURCE = G['MOTION'], G['READER'], G['SOURCE']
GEOMETRY = HERE / 'source-geometry.json'
DONOR = HERE.parent / 'spring-native-water-object-5011-v1/manifest.json'


def capture():
    _, source, error = next(G['native_sources']((15011,), independently_registered=True))
    if error:
        raise ValueError(error)
    original = G['catalog']()[5011]
    if original['dimgSha256'] != source['sourceSha256'] or original['runtimeOriginalArt']['sha256'] != source['originalArtwork']['sha256']:
        raise ValueError('The registered practice and water resources do not share the same original design and source')
    package = (SOURCE/'object.pkg').read_bytes()
    index = (SOURCE/'object.idx').read_bytes()
    entries = {G['key'](row['path']):row for row in READER.parse_index(index,len(package))['entries']}
    paths = source['nativePath'], original['candidatePath']
    practice, water = (READER.unpack_resource(package,entries[G['key'](path)])[0] for path in paths)
    if practice != water:
        raise ValueError('Practice and water standing DIMGs must be byte-identical')
    return {'schemaVersion':1,'items':[source],'donorManifest':M['evidence'](DONOR)}


def export(data, check):
    source, = data['items']
    art, = M['load'](M['checked'](data['donorManifest']))['items']
    M['checked'](source['originalArtwork'])
    M['checked'](source['originalProvenance'])
    replacement = M['checked']({'file':art['file'],'sha256':art['sha256']}).read_bytes()
    if art['sourceSha256'] != source['sourceSha256'] or replacement[:68].hex() != source['headerHex']:
        raise ValueError('Alias no longer has identical native framing and offsets')
    for frame in art['frames']:
        M['checked'](frame)
    item = {**art, 'elementId':source['elementId'], 'nativePath':source['nativePath']}
    M['persist_json'](HERE/'manifest.json',{'schemaVersion':1,'sourceGeometry':M['evidence'](GEOMETRY),'items':[item]},check)
    print('Verified practice water stone 15011, exact source alias of water stone 5011.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture',action='store_true')
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--verify-source',action='store_true')
    parser.add_argument('--verify-client-maps',type=Path)
    args=parser.parse_args()
    if args.capture:
        M['persist_json'](GEOMETRY,capture(),args.check)
    data=M['load'](GEOMETRY)
    if args.verify_source and capture()!=data:
        raise ValueError('The practice alias source contract changed')
    if args.verify_client_maps:
        G['verify_live_maps'](data,args.verify_client_maps)
    export(data,args.check)
