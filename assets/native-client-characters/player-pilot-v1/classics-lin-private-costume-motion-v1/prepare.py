"""Build Lin Chong's owned robe and boot-trim walking overlays."""

import argparse
from pathlib import Path
import runpy
import struct

from PIL import Image


HERE = Path(__file__).resolve().parent
PILOTS = HERE.parent
BODY = runpy.run_path(str(PILOTS / 'classics-lin-private-body-motion-v1/prepare.py'))
IO, NATIVE = BODY['IO'], BODY['NATIVE']
BODY_MANIFEST = PILOTS / 'classics-lin-private-body-motion-v1/manifest.json'
SOURCE = HERE / 'source-registration.json'
ROBES, BOOTS = 'cloth', 'leg'
LAYERS = (ROBES, BOOTS)
PATHS = {layer: BODY['native_path'](layer, 'walk') for layer in LAYERS}
COSTUME_SWAY = 0.78
COSTUME_LIFT = 0.62


def checked(item):
    return BODY['COMPOSITE']['checked_file'](item).read_bytes()


def available_sources():
    composite = BODY['COMPOSITE']
    manifest = IO['read'](BODY_MANIFEST)
    foot, = (item for item in manifest['resources'] if item['layer'] == 'foot' and item['action'] == 'walk')
    private, notes = composite['load_private']()
    source_z = IO['read'](composite['SOURCE'])['standWindows']
    positions = {layer: source_z[composite['PRIVATE'][layer]]['frames'] for layer in LAYERS}
    stand = {layer: BODY['read_frames'](checked(notes[layer]['native']))[0] for layer in LAYERS}
    boot_rasters, boot_frames = BODY['read_frames'](checked(foot['candidate']))
    if any(len(layer) != 4 for layer in stand.values()) or len(boot_rasters) != 24:
        raise ValueError('Expected registered directional original costume and a 24-position boot bank')
    return stand, positions, boot_rasters, boot_frames, {layer: notes[layer]['native'] for layer in LAYERS}, foot


def textile_reference(art):
    # Sample darker cloth from the existing painted private leg. Select from
    # opaque pixels so a low alpha fringe never supplies a material colour.
    pixels = [(r, g, b) for r, g, b, alpha in struct.iter_unpack('4B', art.tobytes())
              if alpha > 190 and max(r, g, b) < 110]
    if not pixels:
        raise ValueError('The owned standing boot trim no longer contains dark textile paint')
    pixels.sort(key=sum)
    return pixels[len(pixels) // 2]


def leg_frame(art, bottom, boot_frame, box, bridge_x):
    width, height = box['size']
    x, y = box['offset']
    boot_x, boot_y = boot_frame['frameOffset']
    pixels = Image.new('RGBA', (width, height))
    aligned = Image.new('RGBA', (width, height))
    aligned.alpha_composite(bottom, (boot_x - x, boot_y - y))
    r, g, b = textile_reference(art)
    for inside_x in range(width):
        first = next((row for row in range(height) if aligned.getpixel((inside_x, row))[3] >= 112), None)
        if first is None:
            continue
        if x + inside_x in bridge_x:
            for row in range(max(0, first - 3), first):
                pixels.putpixel((inside_x, row), (r, g, b, 208 if row == first - 1 else 164))
        for row in range(first, height):
            red, green, blue, a = aligned.getpixel((inside_x, row))
            if a >= 144 and row < first + 3:
                # Use only interior highlights on the painted foot underneath
                # so the silhouette stays a single set of independently posed boots.
                pixels.putpixel((inside_x, row), (red * 4 // 5, green * 4 // 5, blue * 4 // 5, min(220, a)))
    return pixels


def render(source, check):
    stand, positions, boots, boot_frames, refs, foot = available_sources()
    items = []
    for layer, path in PATHS.items():
        contract = source['resources'][path]
        raster = {}
        for direction, facing in enumerate(BODY['FACINGS']):
            for phase in range(6):
                index = direction * 6 + phase
                box = contract['frames'][index]
                planted_x = (range(46, 55) if facing in ('right', 'left') else range(43, 57))
                if layer == ROBES:
                    walk_foot = {'offset': boot_frames[index]['frameOffset'],
                                 'size': [boot_frames[index]['width'], boot_frames[index]['height']]}
                    placements = BODY['boot_placements'](BODY['SOURCE_FACINGS'][direction], phase, walk_foot)
                    trousers = BODY['extract_window'](BODY['gait_trousers'](placements), box)
                    silks = BODY['crop_placed'](
                        stand[layer][direction], positions[layer][direction], box,
                        COSTUME_SWAY * BODY['BODY_SWAY'][phase], COSTUME_LIFT * BODY['BODY_LIFT'][phase])
                    trousers.alpha_composite(silks)
                    raster[index] = trousers
                else:
                    raster[index] = leg_frame(stand[layer][direction], boots[index], boot_frames[index], box, planted_x)
        native, decoded = IO['encode'](contract, raster)
        geometry, _ = NATIVE['inspect_native'](native, metadata_only=True)
        if (geometry['declaredCanvas'], geometry['directions'], geometry['frameCount']) != ([100, 100], 4, 24):
            raise ValueError(f'Invalid native costume motion bank: {layer}')
        visible = [IO['measure'](image) for image in decoded]
        if any(row['32']['visiblePixels'] < (5 if layer == BOOTS else 80) for row in visible):
            raise ValueError(f'The native movement of {layer} loses an essential painted shape')
        phase_counts = [len({IO['digest'](frame.tobytes()) for frame in decoded[direction * 6:direction * 6 + 6]})
                        for direction in range(4)]
        if min(phase_counts) < 4:
            raise ValueError(f'Walking garment poses are insufficiently distinct in one direction: {layer}')
        ref = IO['write'](HERE / 'candidate' / path, native, check)
        items.append({'nativePath': path, 'sourceSha256': contract['sourceSha256'], **ref,
                      'ownedStandingSource': refs[layer], 'phaseCounts': phase_counts, 'frames': visible})
    return items, foot['candidate']


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--verify-source', action='store_true')
    args = parser.parse_args()
    if not args.check or args.verify_source:
        source = IO['capture'](list(PATHS.values()))
        if source['sourceIndexSha256'] != BODY['BINARY']['SOURCE_INDEX_SHA']:
            raise ValueError('Expected the same original costume package as the role body proof')
        IO['json_write'](SOURCE, source, args.check)
    else:
        source = IO['read'](SOURCE)
    items, boots = render(source, args.check)
    manifest = {'schemaVersion': 1, 'roleId': 15, 'sourceGeometry': IO['record'](SOURCE),
                'scope': 'Private ordinary walking costume and trim only', 'runtimeVerified': False,
                'ownedBootMotionSource': boots, 'items': items}
    IO['json_write'](HERE / 'manifest.json', manifest, args.check)
    print('Role15 owned walking robe and boot trim: 2 banks, 48 rendered positions, exact native framing.')


if __name__ == '__main__':
    main()
