
"""Bind the final cart, seal, and gift box break art and the seal's trigger poses."""

import argparse
from pathlib import Path
import re
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
RAIL = runpy.run_path(str(HERE.parent / 'spring-native-rail-and-season-breaks-v1/prepare.py'))
PROP, FIT, MAP, UTIL, CODEC, READER, key = (RAIL[name] for name in ('PROP', 'FIT', 'MAP', 'UTIL', 'CODEC', 'READER', 'key'))
package, record, digest, read = (UTIL[name] for name in ('package', 'record', 'digest', 'read'))
write, write_png, write_json = (UTIL[name] for name in ('write', 'write_png', 'write_json'))
ORIGINAL = UTIL['ORIGINAL']
ROOT = MAP['ROOT']
STAND_MANIFEST = ROOT / 'assets/native-client-bundle/review-v1/manifest.json'
STANDING_SOURCE = HERE.parent / 'box/pieces/14115-red-pushbutton.png'
DEBRIS = HERE.parent / 'spring-native-rail-and-season-breaks-v1'
ELEMENTS = (14110, 14115, 14122)
SEAL = 14115
TRIGGER = 'object/mapelem/box/elem115_trigger.img'
STANDING = TRIGGER.replace('_trigger.img', '_stand.img')
ALPHA_LUT = FIT['COMMON']['ALPHA_LUT']


def alpha_error(expected, alpha):
    actual = MAP['coverage'](alpha)
    edge = max(abs(a - b) for prior, new in zip(expected, actual, strict=True)
               for a, b in zip(prior['box'], new['box'], strict=True))
    density = max(abs(new['pixels'] / prior['pixels'] - 1) for prior, new in zip(expected, actual, strict=True))
    return edge, density


def pull_chips(ident, cell, debris, stock):
    """Stage the intact cracked body with three small hand-painted fragments."""
    parts = [debris[1][1], *debris[0][1:]] if ident == SEAL else debris[0]
    body = RAIL['opaque_crop'](cell)
    fragments = [RAIL['opaque_crop'](part) for part in parts]
    width, height = stock.size
    target = MAP['coverage'](stock.getchannel('A'))
    best = None
    presence = ((2, 0), (0, 5), (7, 3)) if ident == SEAL else ((5, 0), (0, 4), (7, 3))
    for percent in range(78, 97):
        bw, bh = round(width * percent / 100), round(height * percent / 100)
        bx, by = (width - bw) // 2, height - bh
        main = body.resize((bw, bh), Image.Resampling.LANCZOS).convert('RGBA')
        for px in (5, 6, 7, 8):
            points = [(x * (width - px) // 7, y * (height - px) // 7) for x, y in presence]
            canvas = Image.new('RGBA', stock.size)
            canvas.alpha_composite(main, (bx, by))
            for fragment, point in zip(fragments, points, strict=True):
                canvas.alpha_composite(fragment.resize((px, px), Image.Resampling.LANCZOS).convert('RGBA'), point)
            edge, density = alpha_error(target, canvas.getchannel('A').point(ALPHA_LUT))
            score = (edge > 1 or density > .12, edge, density, px)
            if best is None or score < best[0]:
                best = score, canvas, {'source': record(cell[0]), 'sourceRegion': cell[1],
                                      'operation': 'anchor cracked body with three original fragments',
                                      'bodyXYWH': [bx, by, bw, bh], 'fragmentSize': px, 'fragmentXY': points,
                                      'fragments': [{'source': record(part[0]), 'sourceRegion': part[1]} for part in parts]}
    score, art, trace = best
    if score[0]:
        raise ValueError(f'Authored fragments fall outside the native geometry budget for {ident}: {score}')
    return art, trace


def approved_standing(base_data):
    row = next(item for item in read(STAND_MANIFEST)['items'] if key(item['nativePath']) == STANDING)
    path = ROOT / row['file']
    art = path.read_bytes()
    if digest(art) != row['sha256']:
        raise ValueError('The owned seal standing frame changed')
    if base_data.resolve() != ORIGINAL.resolve():
        packed, _, rows = package(base_data)
        active, _ = READER.unpack_resource(packed, next(row for row in rows if key(row['path']) == STANDING))
        if active != art:
            raise ValueError('The pinned base lacks the original seal standing frame')
    metadata, _ = CODEC['inspect_native'](art, metadata_only=True)
    return CODEC['decode_native_frame'](art, metadata['frames'][0]), path


def trigger_record():
    with ZipFile(UTIL['ARCHIVE']) as source:
        registry = source.read(UTIL['REGISTRY'])
    entry = re.search(rb'(?ms)^class QQTMapElem14115\b.*?(?=^class |\Z)', registry)[0]
    for field, expected in (('LifeTime', 1), ('canMove', 18), ('canDoSpecial', 6), ('imageID', SEAL)):
        if re.findall(rb'(?m)^\s*' + field.encode() + rb'\s*=\s*(\d+)\s*$', entry) != [str(expected).encode()]:
            raise ValueError(f'Native seal action property changed: {field}')
    return {'registryEntry': UTIL['REGISTRY'], 'registrySha256': digest(registry),
            'class': 'QQTMapElem14115', 'classRecordSha256': digest(entry),
            'lifeTime': 1, 'canMove': 18, 'canDoSpecial': 6, 'imageID': SEAL,
            'eventTimingVerifiedInClient': False}


def fit_frame(state, ident, position, stock, art, debris, owned):
    if state == 'die':
        tile = art['cart-small'][position][ELEMENTS.index(ident)]
        if position == 0:
            return pull_chips(ident, tile, debris, stock)
        return FIT['authored_window'](tile, stock, additional_radii=(-12, -16, -20, -26, -32))

    if position in (1, 3):
        tile = art['seal-trigger'][0][position // 2]
        return FIT['authored_window'](tile, stock, additional_radii=(-12, -16, -20, -26))
    frame, path = owned
    if frame.size != stock.size:
        raise ValueError('The original standing art no longer fits the return pose')
    target = MAP['coverage'](stock.getchannel('A'))
    for gamma in (1, .85, .7, .6, .5):
        output = frame.copy()
        output.putalpha(frame.getchannel('A').point(lambda a: round(255 * (a / 255) ** gamma)))
        edge, density = alpha_error(target, output.getchannel('A').point(ALPHA_LUT))
        if edge <= 1 and density <= .12:
            return output, {'source': record(path), 'originalPng': record(STANDING_SOURCE),
                            'operation': 'reuse the owned standing pose in the registered trigger window',
                            'alphaGamma': gamma}
    raise ValueError('Trigger return pose cannot inherit the owned standing geometry')


def build(check, client, base_data):
    atlases = {'cart-small': (3, 2), 'seal-trigger': (2, 1)}
    tiles, receipts = RAIL['capture_masters'](HERE, atlases)
    fragments, fragment_receipts = RAIL['capture_masters'](DEBRIS, {'debris': (3, 2)})
    receipts.extend(fragment_receipts)
    owned = approved_standing(base_data)
    packed, _, rows = package(ORIGINAL)
    sources = {key(row['path']): row for row in rows}
    items, contracts, tracks, maps = [], [], [], []
    contact = Image.new('RGBA', (584, 688), '#29413b')
    labels = ImageDraw.Draw(contact)
    catalog = MAP['catalog']()
    for ident, spec, error in MAP['native_sources'](ELEMENTS, independently_registered=True):
        if error or catalog[ident]['lifeTime'] <= 0 or not any(use['count'] for use in spec['mapUses']):
            raise ValueError(f'No registered destructible placement for {ident}: {error}')
        maps.append(spec)
        states = ('die', 'trigger') if ident == SEAL else ('die',)
        for state in states:
            native = key(spec['nativePath']).replace('_stand.img', f'_{state}.img')
            if native not in spec['otherSourceStates']:
                raise ValueError(f'Unknown action for {ident}: {state}')
            row = sources[native]
            raw, compressed = READER.unpack_resource(packed, row)
            metadata, _ = CODEC['inspect_native'](raw, metadata_only=True)
            frames = metadata['frames']
            if len(frames) != (2 if state == 'die' else 4) or any(f['empty'] or f['pixelMode'] != 3 for f in frames):
                raise ValueError(f'Unexpected frame envelope for {ident} {state}')
            rendered, registration = {}, []
            for frame in frames:
                position = frame['index']
                stock = CODEC['decode_native_frame'](raw, frame)
                picture, trace = fit_frame(state, ident, position, stock, tiles, fragments['debris'], owned)
                rendered[position] = picture
                registration.append({**trace, 'stockAlpha': MAP['coverage'](stock.getchannel('A'))})
            output, _, decoded = CODEC['replace_frames'](raw, rendered)
            exports, prev = [], 0
            for ((frame, pixels), old, trace) in zip(decoded, frames, registration, strict=True):
                position, start = frame['index'], frame['pixelDataOffset']
                edge, density = alpha_error(trace['stockAlpha'], pixels.getchannel('A'))
                if (output[prev:start] != raw[prev:start] or frame['frameOffset'] != old['frameOffset']
                        or edge > 1 or density > .12):
                    raise ValueError(f'Readback mismatch for {ident} {state} {position}')
                prev = start + frame['pixelByteLength']
                trace.update(index=position, nativeOffset=frame['frameOffset'],
                             nativeAlpha=MAP['coverage'](pixels.getchannel('A')))
                exports.append({'index': position, **write_png(HERE / str(ident) / f'{state}-{position:02d}.png', pixels, check)})
                x, y = position * 146, len(tracks) * 172
                view = pixels.resize((pixels.width * 2, pixels.height * 2), Image.Resampling.NEAREST)
                contact.alpha_composite(view, (x + (146 - view.width) // 2, y + 165 - view.height))
                labels.text((x + 10, y + 6), f'{ident} / {state} {position}', fill='#f0dfb2')
            if output[prev:] != raw[prev:] or len(output) != len(raw):
                raise ValueError(f'Trailer or native resource length changed: {native}')
            common = {'nativePath': row['path'].replace('\\', '/'), 'sourceSha256': digest(raw),
                      'sourcePacked': True, 'sourceLoose': False}
            items.append({**common, **write(HERE / str(ident) / Path(native).name, output, check), 'frames': exports})
            contracts.append({**common, 'sourcePackageEntry': row, 'sourceCompressedSha256': compressed, 'metadata': metadata})
            track = {'elementId': ident, 'nativePath': common['nativePath'], 'state': state, 'frames': registration}
            if state == 'trigger':
                track['triggerRegistration'] = trigger_record()
            tracks.append(track)
    if client:
        MAP['verify_live_maps']({'items': maps}, client)
    review = write_png(HERE / 'native-contact.png', contact, check)
    evidence = write_json(HERE / 'art-evidence.json', {'schemaVersion': 1, 'review': review,
                          'generation': receipts, 'tracks': tracks,
                          'mapUsesByElement': {str(row['elementId']): row['mapUses'] for row in maps}}, check)
    write_json(HERE / 'manifest.json', {'schemaVersion': 1, 'evidence': evidence, 'items': items}, check)
    return items, contracts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--verify-client-maps', type=Path)
    parser.add_argument('--base-data', type=Path, default=ORIGINAL)
    parser.add_argument('--overlay', choices=('final-carts-break-fixture-v1', 'final-carts-break-live-v1'),
                        default='final-carts-break-fixture-v1')
    args = parser.parse_args()
    items, contracts = build(args.check, args.verify_client_maps, args.base_data)
    manifest, contract = PROP['overlay'](HERE / args.overlay, args.base_data, items, contracts, args.check)
    if args.fixture:
        UTIL['fixture'](args.base_data, manifest, contract, args.check)
    print(f"Verified {len(items)} registered native action resources and {sum(len(row['frames']) for row in items)} poses.")


if __name__ == '__main__':
    main()
