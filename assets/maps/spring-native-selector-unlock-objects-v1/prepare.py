"""Register a field chest and an exact alias of the completed mine waypost."""

import argparse
from pathlib import Path
import runpy

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
FIT = runpy.run_path(str(HERE.parent / 'spring-native-standing-prop-fit-v1/prepare.py'))
COMMON, CODEC, REFERENCE = FIT['M'], FIT['CODEC'], FIT['G']
ROOT, SOURCE, READER = (REFERENCE[name] for name in ('ROOT', 'SOURCE', 'READER'))
GEOMETRY = HERE / 'source-geometry.json'
DONOR = HERE.parent / 'spring-native-mine-objects-v1/mine-objects-live-overlay-v1/manifest.json'


def capture():
    entries = []
    for ident, metadata, error in REFERENCE['native_sources']((6015, 14007), independently_registered=True):
        if error:
            raise ValueError(f'{ident}: {error}')
        entries.append(metadata)
    field, waypost = entries
    field['registration'] = FIT['candidate'](field)[1]
    donor = REFERENCE['catalog']()[4007]
    if donor['runtimeOriginalArt']['sha256'] != waypost['originalArtwork']['sha256']:
        raise ValueError('Wayposts must use the same owned design lineage')
    package = (SOURCE / 'object.pkg').read_bytes()
    index = (SOURCE / 'object.idx').read_bytes()
    all_sources = {REFERENCE['key'](row['path']): row for row in READER.parse_index(index, len(package))['entries']}
    original = READER.unpack_resource(package, all_sources[REFERENCE['key'](waypost['nativePath'])])[0]
    donor_original = READER.unpack_resource(package, all_sources[REFERENCE['key'](donor['candidatePath'])])[0]
    if original != donor_original:
        raise ValueError('Wayposts must have byte-identical original native frames')
    waypost['donor'] = COMMON['evidence'](DONOR)
    return {'schemaVersion': 1, 'items': entries}


def export(data, check):
    field, waypost = data['items']
    picture, fit = FIT['candidate'](field)
    if fit != field['registration']:
        raise ValueError('Field chest registration changed')
    header = bytes.fromhex(field['headerHex'])
    raw, _, [(frame, decoded)] = CODEC['replace_frames'](header + bytes(field['sourceLength'] - len(header)), {0: picture})
    offset_error, alpha_error = FIT['compare'](field['sourceAlpha'], decoded.getchannel('A'))
    if raw[:68] != header or frame['frameOffset'] != field['nativeOffset'] or offset_error > 1 or alpha_error > .12:
        raise ValueError('Field chest did not retain the native frame window and alpha coverage')
    target = HERE / '6015'
    image_file = COMMON['persist_png'](target / 'native-00.png', decoded, check)
    items = [{
        'elementId': 6015, 'nativePath': field['nativePath'], 'sourceSha256': field['sourceSha256'],
        **COMMON['persist'](target / 'elem15_stand.img', raw, check), 'frames': [{'index': 0, **image_file}],
    }]

    COMMON['checked'](waypost['originalArtwork'])
    COMMON['checked'](waypost['originalProvenance'])
    installed = COMMON['load'](COMMON['checked'](waypost['donor']))
    donor, = [row for row in installed['items'] if row['nativePath'].lower() == 'object/mapelem/mine/elem7_stand.img']
    if donor['sourceSha256'] != waypost['sourceSha256']:
        raise ValueError('Installed waypost source identity changed')
    original_frame, = donor['frames']
    native = COMMON['checked']({'file': donor['file'], 'sha256': donor['sha256']})
    png = COMMON['checked'](original_frame)
    if native.read_bytes()[:68].hex() != waypost['headerHex']:
        raise ValueError('Waypost no longer retains the original native frame header')
    items.append({
        'elementId': 14007, 'nativePath': waypost['nativePath'], 'sourceSha256': waypost['sourceSha256'],
        'file': donor['file'], 'sha256': donor['sha256'], 'frames': [original_frame],
    })
    board = Image.new('RGB', (512, 220), '#2b3c37')
    text = ImageDraw.Draw(board)
    with Image.open(png) as other:
        for x, ident, artwork in ((40, 6015, decoded), (285, 14007, other)):
            preview = artwork.convert('RGBA').resize((artwork.width*2, artwork.height*2), Image.Resampling.NEAREST)
            text.text((x, 29), str(ident), fill='#f2e6c7')
            board.paste(preview, (x, 181-preview.height), preview)
            board.paste(artwork, (x+130, 181-artwork.height), artwork)
    contact = COMMON['persist_png'](HERE / 'native-contact.png', board, check)
    COMMON['persist_json'](HERE / 'manifest.json', {'schemaVersion': 1, 'sourceGeometry': COMMON['evidence'](GEOMETRY),
                            'preview': contact, 'items': items}, check)
    print('Field chest and mine waypost alias retained their original native frame geometry.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture', action='store_true')
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--verify-source', action='store_true')
    parser.add_argument('--verify-client-maps', type=Path)
    args = parser.parse_args()
    if args.capture:
        COMMON['persist_json'](GEOMETRY, capture(), args.check)
    data = COMMON['load'](GEOMETRY)
    if args.verify_source and capture() != data:
        raise ValueError('Source geometry and installed donor changed')
    if args.verify_client_maps:
        REFERENCE['verify_live_maps'](data, args.verify_client_maps)
    export(data, args.check)
