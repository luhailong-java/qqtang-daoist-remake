"""Fit original town pavilion and guardian statue drawings to their native standing windows."""

import argparse
import runpy
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter


HERE = Path(__file__).resolve().parent
FIT = runpy.run_path(str(HERE.parent / 'spring-native-standing-prop-fit-v1/prepare.py'))
COMMON, CODEC, REFERENCE = FIT['M'], FIT['CODEC'], FIT['G']
ARTWORK, PROMPT = HERE / 'town-props-master.png', HERE / 'town-props-prompt.txt'
PROVENANCE, GEOMETRY = HERE / 'town-props-master.png.generation.json', HERE / 'source-geometry.json'
PLACEMENT = {3056: (1, 0), 3060: (2, 3)}
ORIGINAL_REFERENCES = (
    '3005-red-shrine.png', '3056-gold-pavilion.png', '3060-daoist-boy-guardian-statue.png',
)


def capture():
    records = []
    with Image.open(ARTWORK) as atlas:
        if atlas.mode != 'RGBA' or atlas.getchannel('A').getextrema() != (0, 255):
            raise ValueError('Expected an original transparent atlas')
        for ident, row, error in REFERENCE['native_sources'](PLACEMENT):
            if error:
                raise ValueError(f'{ident}: {error}')
            index, inset = PLACEMENT[ident]
            left, right = atlas.width*index//3, atlas.width*(index+1)//3
            alpha = atlas.getchannel('A').crop((left, 0, right, atlas.height))
            x, y, x2, y2 = alpha.point(lambda value: 255 if value >= 18 else 0).getbbox()
            records.append({**row, 'cropLTRB': [x+left, y, x2+left, y2], 'matteInsetAt4x': inset})
    return {'schemaVersion': 1, 'masterArtwork': COMMON['evidence'](ARTWORK),
            'generationRecord': COMMON['evidence'](PROVENANCE), 'items': records}


def provenance(check):
    return COMMON['persist_json'](PROVENANCE, {
        'schemaVersion': 1,
        'provider': 'Built-in image generation',
        'generatedOn': '2026-12-06',
        'actualModel': None,
        'actualQuality': None,
        'transparentBackgroundRequested': True,
        'prompt': COMMON['evidence'](PROMPT),
        'inputs': [COMMON['evidence'](HERE.parent / 'town/pieces' / name) for name in ORIGINAL_REFERENCES],
        'output': COMMON['evidence'](ARTWORK),
        'nativeCells': {'3056': 1, '3060': 2},
    }, check)


def export(data, check):
    COMMON['checked'](data['generationRecord'])
    items = []
    contact = Image.new('RGB', (440, 224), '#2e3e39')
    draw = ImageDraw.Draw(contact)
    with Image.open(COMMON['checked'](data['masterArtwork'])) as atlas:
        for index, row in enumerate(data['items']):
            ident = row['elementId']
            width, height = row['nativeSize']
            cropped = atlas.crop(row['cropLTRB'])
            high = cropped.convert('RGBa').resize((width*4, height*4), Image.Resampling.LANCZOS).convert('RGBA')
            if inset := row['matteInsetAt4x']:
                high.putalpha(high.getchannel('A').filter(ImageFilter.MinFilter(2*inset+1)))
            picture = high.convert('RGBa').resize((width,height), Image.Resampling.LANCZOS).convert('RGBA')
            header = bytes.fromhex(row['headerHex'])
            raw, _, [(frame, decoded)] = CODEC['replace_frames'](header+bytes(row['sourceLength']-len(header)), {0:picture})
            bounds, area = FIT['compare'](row['sourceAlpha'], decoded.getchannel('A'))
            if raw[:68] != header or frame['frameOffset'] != row['nativeOffset'] or bounds > 1 or area > .12:
                raise ValueError(f'{ident}: original frame, anchor or alpha geometry mismatch')
            target = HERE / str(ident)
            items.append({'elementId': ident, 'nativePath': row['nativePath'], 'sourceSha256': row['sourceSha256'],
                          **COMMON['persist'](target/Path(row['nativePath']).name, raw, check),
                          'frames': [{'index':0, **COMMON['persist_png'](target/'native-00.png', decoded, check)}]})
            x = index*220+11
            draw.text((x, 8), str(ident), fill='#f4e6c3')
            large = decoded.resize((width*2,height*2), Image.Resampling.NEAREST)
            contact.paste(large, (x,205-large.height), large)
            contact.paste(decoded, (x+132,205-height), decoded)
            print(f'{ident}: native {width}×{height}, maximum alpha area difference {area:.3%}')
    preview = COMMON['persist_png'](HERE/'native-contact.png', contact, check)
    COMMON['persist_json'](HERE/'manifest.json', {'schemaVersion':1,'sourceGeometry':COMMON['evidence'](GEOMETRY),
                           'items':items,'preview':preview}, check)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture', action='store_true')
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--verify-source', action='store_true')
    parser.add_argument('--verify-client-maps', type=Path)
    args = parser.parse_args()
    provenance(args.check)
    if args.capture:
        COMMON['persist_json'](GEOMETRY, capture(), args.check)
    data = COMMON['load'](GEOMETRY)
    if args.verify_source and capture() != data:
        raise ValueError('Frozen source evidence does not match')
    if args.verify_client_maps:
        REFERENCE['verify_live_maps'](data, args.verify_client_maps)
    export(data, args.check)
