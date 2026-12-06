"""Register the painted water boulders in the native 5011 standing frame."""

import argparse
from pathlib import Path
import runpy

from PIL import Image


HERE = Path(__file__).resolve().parent
GROUP = runpy.run_path(str(HERE.parent / 'spring-native-transparent-props-wave-v3/prepare.py'))
MOTION = GROUP['MOTION']
CODEC = MOTION['CODEC']
GEOMETRY = HERE / 'source-geometry.json'
ELEMENT = 5011
# Open up the immersed face of the boulders while fitting the crown and foam locally.
REGISTRATION = {
    'artCropLTRB4x': [2, 53, 638, 314],
    'targetYToCroppedArtY4x': [[0, 0], [10, 53], [52, 201], [68, 234], [79, 261]],
    'minimumAlpha': 20,
}


def capture():
    (_, source, error), = GROUP['native_sources']([ELEMENT], independently_registered=True)
    if error:
        raise ValueError(error)
    for use in source['mapUses']:
        metadata = MOTION['load'](GROUP['MAPS'] / Path(use['map']).with_suffix('.json'))
        width = metadata['header']['width']
        cells = metadata['layers'][use['layer']]['values']
        use['anchorsXY'] = [[index % width, index // width] for index, value in enumerate(cells)
                            if value == ELEMENT]
        use['signedCellsXY'] = [[index % width, index // width] for index, value in enumerate(cells)
                                if value == -ELEMENT]
    source['footprintCells'] = GROUP['catalog']()[ELEMENT]['footprintCells']
    source['registration'] = REGISTRATION
    return {'schemaVersion': 1, 'items': [source]}


def render(source):
    width, height = source['nativeSize']
    settings = source['registration']
    if (width, height) != (160, 79) or settings != REGISTRATION or source['elementId'] != ELEMENT:
        raise ValueError('Expected the reviewed 5011 frame and composition')
    MOTION['checked'](source['originalProvenance'])
    with Image.open(MOTION['checked'](source['originalArtwork'])) as art:
        if art.mode != 'RGBA' or art.size != (4 * width, 4 * height):
            raise ValueError('Expected the same-ID four-times painting')
        cropped = art.crop(settings['artCropLTRB4x']).convert('RGBa')
    knots = settings['targetYToCroppedArtY4x']
    sections = [((0, start * 4, width * 4, stop * 4),
                 (0, top, 0, bottom, cropped.width, bottom, cropped.width, top))
                for (start, top), (stop, bottom) in zip(knots, knots[1:])]
    fitted = cropped.transform((4 * width, 4 * height), Image.Transform.MESH, sections, Image.Resampling.BICUBIC)
    picture = fitted.resize((width, height), Image.Resampling.LANCZOS).convert('RGBA')
    picture.putalpha(picture.getchannel('A').point(lambda value: value if value >= settings['minimumAlpha'] else 0))
    header = bytes.fromhex(source['headerHex'])
    payload, _, [(frame, decoded)] = CODEC['replace_frames'](
        header + bytes(source['sourceLength'] - len(header)), {0: picture})
    if (payload[:len(header)] != header or frame['frameOffset'] != source['nativeOffset']
            or decoded.size != (width, height)):
        raise ValueError('Encoded frame changed its original geometry')
    alpha = MOTION['coverage'](decoded.getchannel('A'))
    for expected, actual in zip(source['sourceAlpha'], alpha, strict=True):
        if (actual['box'] != expected['box']
                or abs(actual['pixels'] / expected['pixels'] - 1) > 0.12):
            raise ValueError('Decoded alpha exceeds the native bounds or area tolerance')
    return payload, decoded, alpha


def export(geometry, check):
    source, = geometry['items']
    payload, picture, alpha = render(source)
    target = HERE / str(ELEMENT)
    native = MOTION['persist'](target / Path(source['nativePath']).name, payload, check)
    preview = MOTION['persist_png'](target / 'native-00.png', picture, check)
    MOTION['persist_json'](HERE / 'manifest.json', {
        'schemaVersion': 1,
        'sourceGeometry': MOTION['evidence'](GEOMETRY),
        'items': [{'elementId': ELEMENT, 'nativePath': source['nativePath'], 'sourceSha256': source['sourceSha256'],
                   **native, 'frames': [{'index': 0, **preview}], 'decodedAlpha': alpha}],
    }, check)
    anchors = sum(len(use['anchorsXY']) for use in source['mapUses'])
    print(f'Verified 5011 standing art at {anchors} original anchors across {len(source["mapUses"])} native maps.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture', action='store_true')
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--verify-source', action='store_true')
    parser.add_argument('--verify-client-maps', type=Path)
    options = parser.parse_args()
    if options.capture:
        MOTION['persist_json'](GEOMETRY, capture(), options.check)
    data = MOTION['load'](GEOMETRY)
    if options.verify_source and capture() != data:
        raise ValueError('Pinned map geometry or source frame has changed')
    if options.verify_client_maps:
        GROUP['verify_live_maps'](data, options.verify_client_maps)
    export(data, options.check)
