"""Build original water, treasure and sculpture destruction at validated map slots."""

import argparse
from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageOps

HERE = Path(__file__).resolve().parent
PROP = runpy.run_path(str(HERE.parent / 'spring-native-frequent-props-v1/prepare.py'))
FIT = runpy.run_path(str(HERE.parent / 'spring-native-treasure-break-props-v1/prepare.py'))
MAP, UTIL, CODEC, READER, key = (PROP[k] for k in ('MATCH', 'UTIL', 'CODEC', 'READER', 'key'))
write, write_png, write_json = (UTIL[k] for k in ('write', 'write_png', 'write_json'))
MASTER = HERE / 'break-master.png'
TRACKS = {5017: (0, 4), 15017: (0, 4), 10007: (1, 4), 12020: (2, 3), 12021: (2, 3)}


def build(check, client):
    generation = MASTER.with_suffix('.png.generation.json')
    if UTIL['record'](MASTER)['sha256'] != UTIL['read'](generation)['sha256']:
        raise ValueError('Original atlas no longer matches the generation receipt')
    with Image.open(MASTER) as atlas:
        if atlas.mode != 'RGBA' or atlas.getchannel('A').getextrema() != (0, 255):
            raise ValueError('Original production atlas needs full transparency')
        width, height = atlas.size
    data, _, rows = UTIL['package'](UTIL['ORIGINAL'])
    index = {key(row['path']): row for row in rows}
    items, contracts, art_evidence, maps = [], [], [], []
    contact = Image.new('RGBA', (520, 132 * len(TRACKS)), '#29453c')
    labels = ImageDraw.Draw(contact)
    water_source = None
    for line, (ident, spec, error) in enumerate(MAP['native_sources'](TRACKS, independently_registered=True)):
        if error:
            raise ValueError(f'{ident}: {error}')
        maps.append(spec)
        path = key(spec['nativePath']).removesuffix('_stand.img') + '_die.img'
        if path not in spec['otherSourceStates']:
            raise ValueError(f'{ident} does not bind the existing native destruction')
        row = index[path]
        raw, compressed = READER.unpack_resource(data, row)
        if ident == 5017:
            water_source = raw
        if ident == 15017 and raw != water_source:
            raise ValueError('Water and practice no longer share an exact destruction envelope')
        source, _ = CODEC['inspect_native'](raw, metadata_only=True)
        source_frames = source['frames']
        atlas_row, length = TRACKS[ident]
        if len(source_frames) != length or any(f['empty'] or f['pixelMode'] != 3 for f in source_frames):
            raise ValueError(f'Unexpected declared frames in {path}')
        pictures, fits = {}, []
        for column, frame in enumerate(source_frames):
            region = (width * column // 4, height * atlas_row // 3,
                      width * (column + 1) // 4, height * (atlas_row + 1) // 3)
            stock = CODEC['decode_native_frame'](raw, frame)
            sparse_chip_radii = (-3, -5, -7, -8) if ident == 10007 and column == 3 else ()
            fitted, fit = FIT['authored_window']((MASTER, region), stock, additional_radii=sparse_chip_radii)
            if ident == 12021:
                fitted = ImageOps.mirror(fitted)
            pictures[frame['index']] = fitted
            fits.append({**fit, 'sourceAlpha': MAP['coverage'](stock.getchannel('A'))})
        encoded, _, frames = CODEC['replace_frames'](raw, pictures)
        common = {'nativePath': row['path'].replace('\\', '/'), 'sourceSha256': UTIL['digest'](raw),
                  'sourcePacked': True, 'sourceLoose': False}
        folder = HERE / str(ident)
        exported = []
        end = 0
        for position, ((fb, pixels), fit) in enumerate(zip(frames, fits, strict=True)):
            start = fb['pixelDataOffset']
            if raw[end:start] != encoded[end:start] or fb['frameOffset'] != source_frames[position]['frameOffset']:
                raise ValueError(f'Frame metadata changed at element {ident}')
            end = start + fb['pixelByteLength']
            alpha = MAP['coverage'](pixels.getchannel('A'))
            for previous, actual in zip(fit['sourceAlpha'], alpha, strict=True):
                if (abs(actual['pixels'] / previous['pixels'] - 1) > .12 or
                        max(abs(before - after) for before, after in zip(previous['box'], actual['box'], strict=True)) > 1):
                    raise ValueError(f'Readback alpha differs at element {ident} frame {position}')
            exported.append({'index': fb['index'], **write_png(folder / f'die-{position:02d}.png', pixels, check)})
            art_evidence.append({'elementId': ident, 'frame': fb['index'], 'nativeOffset': fb['frameOffset'],
                                 'mirroredJadeDirection': ident == 12021, **fit, 'decodedAlpha': alpha})
            tile = pixels.resize((pixels.width * 2, pixels.height * 2), Image.Resampling.NEAREST)
            x, y = 130 * position, 132 * line
            contact.alpha_composite(tile, (x + (130 - tile.width) // 2, y + 126 - tile.height))
            labels.text((x + 10, y + 4), f'{ident} / {position}', fill='#f5e5bb')
        if len(raw) != len(encoded) or raw[end:] != encoded[end:]:
            raise ValueError(f'Container length or trailing metadata changed at element {ident}')
        items.append({**common, **write(folder / Path(path).name, encoded, check), 'frames': exported})
        contracts.append({**common, 'sourcePackageEntry': row, 'sourceCompressedSha256': compressed,
                          'metadata': source})

    if client:
        MAP['verify_live_maps']({'items': maps}, client)
    preview = write_png(HERE / 'native-contact.png', contact, check)
    evidence = write_json(HERE / 'art-evidence.json', {'schemaVersion': 1, 'preview': preview,
                          'generation': UTIL['record'](generation), 'frames': art_evidence,
                          'mapUsesByElement': {str(item['elementId']): item['mapUses'] for item in maps}}, check)
    write_json(HERE / 'manifest.json', {'schemaVersion': 1, 'artEvidence': evidence, 'items': items}, check)
    return items, contracts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--verify-client-maps', type=Path)
    parser.add_argument('--base-data', type=Path, default=UTIL['ORIGINAL'])
    parser.add_argument('--overlay', choices=('wave-jade-break-fixture-v1','wave-jade-break-live-v2'),
                        default='wave-jade-break-fixture-v1')
    args = parser.parse_args()
    items, contracts = build(args.check, args.verify_client_maps)
    manifest, contract = PROP['overlay'](HERE / args.overlay, args.base_data, items, contracts, args.check)
    if args.fixture:
        UTIL['fixture'](args.base_data, manifest, contract, args.check)
    print(f"Verified {len(items)} native destruction tracks and {sum(len(row['frames']) for row in items)} slots.")


if __name__ == '__main__':
    main()
