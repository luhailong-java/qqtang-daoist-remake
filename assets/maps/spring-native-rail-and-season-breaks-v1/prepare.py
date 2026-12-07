"""Bind original cart, barrel and ice break frames to their native map elements."""

import argparse
from pathlib import Path
import runpy

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
PROP = runpy.run_path(str(HERE.parent / 'spring-native-frequent-props-v1/prepare.py'))
FIT = runpy.run_path(str(HERE.parent / 'spring-native-treasure-break-props-v1/prepare.py'))
MAP, UTIL, CODEC, READER, key = (PROP[k] for k in ('MATCH', 'UTIL', 'CODEC', 'READER', 'key'))
write, write_png, write_json = (UTIL[k] for k in ('write', 'write_png', 'write_json'))
ATLASES = {'rail-cutout': (2, 3), 'barrel-ice': (4, 2), 'debris': (3, 2)}
TRACKS = {14111: ('rail-cutout', 0), 14112: ('rail-cutout', 1), 14113: ('rail-cutout', 2),
          9010: ('barrel-ice', 0), 2015: ('barrel-ice', 1)}
SOFT_TOP_ROWS = {(9010, 3): 3, (2015, 3): 6}


def opaque_crop(tile):
    path, region = tile
    with Image.open(path) as source:
        cell = source.crop(region)
    visible = cell.getchannel('A').point(lambda value: 255 if value >= 32 else 0)
    box = visible.getbbox()
    if box is None:
        raise ValueError(f'Empty original crop from {path.name}')
    return cell.crop(box).convert('RGBa')


def stage_cart_break(ident, slot, crop, debris, reference):
    """Keep the painted cart grounded while three authored fragments spread to its native bounds."""
    color_row = debris[1] if ident == 14113 else debris[0]
    chips = [opaque_crop(tile) for tile in color_row]
    body = opaque_crop(crop)
    width, height = reference.size
    expected = MAP['coverage'](reference.getchannel('A'))
    quantizer = FIT['COMMON']['ALPHA_LUT']
    art_source = {'source': UTIL['record'](crop[0]), 'sourceRegion': crop[1],
                  'originalDebris': UTIL['record'](color_row[0][0]), 'debrisRegions': [tile[1] for tile in color_row]}
    best = None
    for percent in range(94, 74, -2):
        bw, bh = round(width * percent / 100), round(height * (percent + 1) / 100)
        body_xy = ((width - bw) // 2, height - bh)
        for chip_size in (5, 7, 9):
            image = Image.new('RGBA', reference.size)
            image.alpha_composite(body.resize((bw, bh), Image.Resampling.LANCZOS).convert('RGBA'), body_xy)
            positions = ((width * (3 if slot else 2) // 5, 0),
                         (0, height * (4 if slot else 3) // 7),
                         (width - chip_size, height // 4))
            for chip, point in zip(chips, positions, strict=True):
                image.alpha_composite(chip.resize((chip_size, chip_size), Image.Resampling.LANCZOS).convert('RGBA'), point)
            actual = MAP['coverage'](image.getchannel('A').point(quantizer))
            edge = max(abs(a - b) for old, new in zip(expected, actual, strict=True)
                       for a, b in zip(old['box'], new['box'], strict=True))
            density = max(abs(new['pixels'] / old['pixels'] - 1) for old, new in zip(expected, actual, strict=True))
            score = (edge > 1 or density > .12, edge, density)
            if best is None or score < best[0]:
                stamp = {**art_source, 'cartXYWH': [*body_xy, bw, bh],
                         'debrisXY': positions, 'debrisSize': chip_size}
                best = score, image, stamp
    score, image, placement = best
    if score[0]:
        raise ValueError(f'Original cart fragments do not fit their native envelope: {ident}/{slot} {score}')
    return image, placement


def capture_masters(directory, atlases):
    tiles, receipts = {}, []
    for tag, (columns, rows) in atlases.items():
        path = directory / f'{tag}-master.png'
        receipt = path.with_suffix('.png.generation.json')
        if UTIL['record'](path)['sha256'] != UTIL['read'](receipt)['sha256']:
            raise ValueError(f'Unexpected original master {path.name}')
        with Image.open(path) as image:
            if image.mode != 'RGBA':
                raise ValueError(f'Expected transparent image for {tag}')
            clear, solid = image.getchannel('A').getextrema()
            if clear != 0 or solid < 248:
                raise ValueError(f'Expected empty and fully visible pixels for {tag}')
            width, height = image.size
        regions = [[(path, (x * width // columns, y * height // rows,
                            (x + 1) * width // columns, (y + 1) * height // rows))
                    for x in range(columns)] for y in range(rows)]
        tiles[tag] = regions
        receipts.append(UTIL['record'](receipt))
    return tiles, receipts


def build(check, client, *, directory=HERE, atlases=ATLASES, track_tiles=None, alternate_fit=None):
    tiles, receipts = capture_masters(directory, atlases)
    if track_tiles is None:
        track_tiles = {ident: [(atlas, row, column) for column in range(atlases[atlas][0])]
                       for ident, (atlas, row) in TRACKS.items()}
    packed, _, rows = UTIL['package'](UTIL['ORIGINAL'])
    index = {key(row['path']): row for row in rows}
    items, contracts, evidence, maps = [], [], [], []
    contact = Image.new('RGBA', (146 * max(map(len, track_tiles.values())), 172 * len(track_tiles)), '#29413b')
    labels = ImageDraw.Draw(contact)
    for line, (ident, spec, error) in enumerate(MAP['native_sources'](track_tiles, independently_registered=True)):
        if error:
            raise ValueError(f'{ident}: {error}')
        path = key(spec['nativePath']).removesuffix('_stand.img') + '_die.img'
        if path not in spec['otherSourceStates']:
            raise ValueError(f'{ident} does not bind this destruction slot')
        maps.append(spec)
        row = index[path]
        raw, compressed = READER.unpack_resource(packed, row)
        metadata, _ = CODEC['inspect_native'](raw, metadata_only=True)
        source_frames = metadata['frames']
        crops = [tiles[name][row][column] for name, row, column in track_tiles[ident]]
        pictures, registration = {}, []
        for frame, crop in zip(source_frames, crops, strict=True):
            if frame['pixelMode'] != 3 or frame['empty']:
                raise ValueError(f'Unsupported native frame in {path}')
            stock = CODEC['decode_native_frame'](raw, frame)
            frame_key = (ident, frame['index'])
            soft_rows = SOFT_TOP_ROWS.get(frame_key, 0)
            extra_radii = (-3, -5, -7, -8, -10, -12, -14) if soft_rows else ()
            alpha_gamma = 1.6 if frame_key == (2015, 3) else 1
            if crop[0].stem == 'rail-cutout-master' and 'debris' in tiles:
                art, fit = stage_cart_break(ident, frame['index'], crop, tiles['debris'], stock)
            elif alternate_fit:
                art, fit = alternate_fit(ident, frame['index'], crop, stock)
            else:
                art, fit = FIT['authored_window'](crop, stock, soft_top_rows=soft_rows,
                                                 additional_radii=extra_radii, alpha_gamma=alpha_gamma)
            pictures[frame['index']] = art
            registration.append({**fit, 'sourceAlpha': MAP['coverage'](stock.getchannel('A'))})
        encoded, _, frames = CODEC['replace_frames'](raw, pictures)
        folder = directory / str(ident)
        common = {'nativePath': row['path'].replace('\\', '/'), 'sourceSha256': UTIL['digest'](raw),
                  'sourcePacked': True, 'sourceLoose': False}
        previews, next_header = [], 0
        for position, ((frame, pixels), record) in enumerate(zip(frames, registration, strict=True)):
            start = frame['pixelDataOffset']
            if (encoded[next_header:start] != raw[next_header:start]
                    or frame['frameOffset'] != source_frames[position]['frameOffset']):
                raise ValueError(f'Offset or header changed for {ident}/{position}')
            next_header = start + frame['pixelByteLength']
            after = MAP['coverage'](pixels.getchannel('A'))
            for expected, actual in zip(record['sourceAlpha'], after, strict=True):
                if (abs(actual['pixels'] / expected['pixels'] - 1) > .12
                    or max(abs(a-b) for a,b in zip(expected['box'],actual['box'],strict=True)) > 1):
                    raise ValueError(f'Incompatible decoded matte for {ident}/{position}')
            previews.append({'index': frame['index'], **write_png(folder / f'die-{position:02d}.png', pixels, check)})
            evidence.append({'elementId': ident, 'frame': frame['index'], **record, 'encodedAlpha': after,
                             'nativeOffset': frame['frameOffset']})
            x, y = position * 146, line * 172
            zoom = 2 if pixels.width <= 70 and pixels.height <= 81 else 1
            scaled = pixels.resize((pixels.width * zoom, pixels.height * zoom), Image.Resampling.NEAREST)
            contact.alpha_composite(scaled, (x + (146 - scaled.width) // 2, y + 165 - scaled.height))
            labels.text((x + 10, y + 6), f'{ident} / frame {position}', fill='#f0dfb2')
        if len(raw) != len(encoded) or raw[next_header:] != encoded[next_header:]:
            raise ValueError(f'Trailing bytes changed for {ident}')
        items.append({**common, **write(folder / Path(path).name, encoded, check), 'frames': previews})
        contracts.append({**common, 'sourcePackageEntry': row, 'sourceCompressedSha256': compressed,
                          'metadata': metadata})
    if client:
        MAP['verify_live_maps']({'items': maps}, client)
    preview = write_png(directory / 'native-contact.png', contact, check)
    record = write_json(directory / 'art-evidence.json', {'schemaVersion': 1, 'review': preview,
                        'generation': receipts, 'frames': evidence,
                        'mapUsesByElement': {str(row['elementId']):row['mapUses'] for row in maps}}, check)
    write_json(directory / 'manifest.json', {'schemaVersion': 1, 'evidence': record, 'items': items}, check)
    return items, contracts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--verify-client-maps', type=Path)
    parser.add_argument('--base-data', type=Path, default=UTIL['ORIGINAL'])
    parser.add_argument('--overlay', choices=('rail-season-fixture-v1','rail-season-live-v1'),
                        default='rail-season-fixture-v1')
    args = parser.parse_args()
    items, contracts = build(args.check, args.verify_client_maps)
    manifest, contract = PROP['overlay'](HERE / args.overlay, args.base_data, items, contracts, args.check)
    if args.fixture:
        UTIL['fixture'](args.base_data, manifest, contract, args.check)
    print(f"Verified {len(items)} native destruction resources and {sum(len(row['frames']) for row in items)} slots.")


if __name__ == '__main__':
    main()
