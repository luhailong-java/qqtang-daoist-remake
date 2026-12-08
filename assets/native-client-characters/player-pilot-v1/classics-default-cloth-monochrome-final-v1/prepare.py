"""Register the final ordinary cloth monochrome actions against their original color art."""

import argparse
from configparser import RawConfigParser
from io import BytesIO
from pathlib import Path
import runpy
import struct
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageDraw


HERE = Path(__file__).resolve().parent
BATCH = runpy.run_path(str(HERE.parent / 'classics-queen-sha-seng-iron-fan-monochrome-v1/prepare.py'))
ROOT, SOURCE, PREFIX, IO, NATIVE, READER, FIXTURE, INDEXED, GRAY = (
    BATCH[key] for key in ('ROOT', 'SOURCE', 'PREFIX', 'IO', 'NATIVE', 'READER', 'FIXTURE', 'INDEXED', 'GRAY')
)
SLUG = 'classics-default-cloth-monochrome-final'
ACTIONS = {**BATCH['ACTIONS'], 'die': (6, 4)}
CFG_ORDER = BATCH['CFG_CLOTH_ORDER']
GUAN = 'classics-guan-yu-native-wait-trigger-v1/stock-overlay/manifest.json'
TANG_WU = 'classics-tang-wu-native-ordinary-actions-v1/stock-overlay/manifest.json'
SUN_HU = 'classics-sun-hu-native-wait-trigger-v1/stock-overlay/manifest.json'
HU_RESULTS = 'classics-hu-sanniang-native-results-v1/stock-overlay/manifest.json'
SONG_ZHU = 'classics-song-zhuge-native-idle-trigger-v1'
SONG_RESULTS = 'classics-song-jiang-native-results-v1/{action}/stock-overlay/manifest.json'
DONORS = {
    1: ('guan-yu', dict.fromkeys(('wait', 'trigger'), GUAN)),
    6: ('tang-seng', dict.fromkeys(('wait', 'trigger'), TANG_WU)),
    7: ('wu-song', dict.fromkeys(('wait', 'trigger'), TANG_WU)),
    8: ('sun-shangxiang', dict.fromkeys(('wait', 'trigger'), SUN_HU)),
    9: ('song-jiang', {'wait': f'{SONG_ZHU}/song-wait/stock-overlay/manifest.json',
                      'trigger': f'{SONG_ZHU}/song-trigger/stock-overlay/manifest.json',
                      **dict.fromkeys(('win', 'lose', 'die'), SONG_RESULTS)}),
    18: ('hu-sanniang', {**dict.fromkeys(('wait', 'trigger'), SUN_HU),
                        **dict.fromkeys(('win', 'lose'), HU_RESULTS)}),
    20: ('zhuge-liang', {'wait': f'{SONG_ZHU}/zhu-wait/stock-overlay/manifest.json',
                        'trigger': f'{SONG_ZHU}/zhu-trigger/stock-overlay/manifest.json'}),
}
EXPECTED_ALIASES = {
    (1, 'wait'): (0, 1, 2, 3, 4, 3, 5, 3, 4, 3, 6),
    (1, 'trigger'): (0, 1, 2, 3, 4, 1, 5, 1, 6, 1, 7, 1, 5, 1, 8, 1, 5, 1, 5, 9, 10, 11, 12),
    (6, 'wait'): (0, 0, 0, 0, 0, 0, 1, 2, 3, 3),
    (6, 'trigger'): (0, 0, 1, 2, 3, 0, 4, 0, 5, 0, 6, 0, 5, 0, 7, 0, 5, 0, 5, 8, 9, 10, 11),
    (7, 'wait'): (0, 0, 1, 2, 3, 4, 0),
    (7, 'trigger'): (0, 1, 2, 3, 4, 5, 5, 1, 6, 0, 1, 1, 7, 1, 8, 1, 6, 1, 6, 9, 10, 11, 12),
    (8, 'wait'): (0, 0, 1, 2, 3, 4, 5, 6, 3, 4),
    (8, 'trigger'): (0, 1, 2, 3, 4, 0, 5, 1, 6, 1, 7, 0, 6, 0, 8, 0, 6, 0, 6, 9, 10, 11, 12),
    (9, 'wait'): (0, 1, 2, 2, 2, 2),
    (9, 'trigger'): (0, 0, 1, 2, 3, 4, 4, 0, 5, 0, 6, 0, 5, 0, 6, 0, 5, 0, 5, 7, 8, 9, 10),
    (9, 'win'): (0, 1, 2),
    (9, 'lose'): (0, 1),
    (9, 'die'): (0, 1),
    (18, 'wait'): (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 8, 9, 8, 8, 8, 10, 11, 12, 13, 1),
    (18, 'trigger'): (0, 1, 2, 3, 4, 5, 2, 6, 7, 1, 8, 1, 9, 1, 10, 1, 9, 0, 9, 11, 12, 13, 14),
    (18, 'win'): (0, 1, 2, 1, 3, 4, 5, 6, 7, 8, 0),
    (18, 'lose'): (0, 1),
    (20, 'wait'): tuple(range(16)),
    (20, 'trigger'): (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 10, 13, 1, 14, 3, 15, 5, 16, 17, 18),
}
DONOR_POSITIONS = {
    (9, 'trigger'): (1, 2, 3, 4, 5, 8, 10, 19, 20, 21, 22),
    (9, 'die'): (0, 3),
}

ACCENTS = {
    1: (('green',), 0.42),
    6: (('red', 'gold'), 0.34),
    7: (('blue', 'gold'), 0.42),
    8: (('red',), 0.41),
    9: (('green', 'blue'), 0.37),
    18: (('green', 'red'), 0.41),
    20: (('green', 'blue', 'gold'), 0.45),
}


def route_records(entries, client):
    roles = {row['roleId']: row for row in IO['read'](HERE.parent / 'source-evidence.json')['players']}
    with ZipFile(SOURCE / 'QQTang-Local-v1.3.4.zip') as archive:
        exe = archive.read(PREFIX + 'Client.exe')
        exe_sha = IO['digest'](exe)
        if (exe_sha != GRAY['EXE_SHA'] or rb'object\%s\%s%d_%s_m.img' not in exe
                or (client and IO['digest']((client / 'Client.exe').read_bytes()) != exe_sha)):
            raise ValueError('The pinned monochrome filename resolver changed')
        loose = {name.removeprefix(PREFIX).casefold(): name for name in archive.namelist()
                 if name.startswith(PREFIX)}
        for role, (identity, recipes) in DONORS.items():
            row = roles[role]
            ini = archive.read(row['archiveMember'])
            relative = Path(row['archiveMember'].removeprefix(PREFIX))
            cfg_path = relative.with_suffix('.cfg')
            cfg_member = loose.get(cfg_path.as_posix().casefold())
            archive_cfg = archive.read(cfg_member) if cfg_member else None
            cfg = archive_cfg
            settings = RawConfigParser()
            settings.read_string(ini.decode(row['encoding']))
            fields = tuple(settings.getint(action, 'cloth') for action in CFG_ORDER)
            cloth = fields[0]
            if cloth != 10001 + role * 100 or IO['digest'](ini) != row['sha256']:
                raise ValueError(f'The fixed Role{role} setting differs')
            if client:
                current = client / cfg_path
                cfg = current.read_bytes() if current.exists() else None
                if (client / relative).read_bytes() != ini or (archive_cfg is not None and cfg != archive_cfg):
                    raise ValueError(f'The client Role{role} descriptor differs')
            if cfg is not None and (len(cfg) != 532 or struct.unpack_from('<7I', cfg, 13 * 28) != fields):
                raise ValueError(f'The effective Role{role} CFG cloth fields differ')
            edition = {'roleIni': relative.as_posix(), 'roleIniSha256': row['sha256']}
            if cfg is not None:
                edition.update(roleCfg=cfg_path.as_posix(), roleCfgSha256=IO['digest'](cfg),
                               roleCfgInSourceArchive=archive_cfg is not None,
                               roleCfgClothFields=dict(zip(CFG_ORDER, fields, strict=True)))
            for action, recipe in recipes.items():
                code, bump = ACTIONS[action]
                gate = settings.getint(action, 'cloth')
                color = f'object/cloth/cloth{cloth}_{action}.img'
                gray = f'object/cloth/cloth{cloth}_{action}_m.img'
                alternate = f'object/cloth/cloth{gate}_{action}_m.img'
                if (gate != cloth + bump or not {color, gray} <= entries.keys() or alternate in entries
                        or any(path in loose or (client and (client / path).exists())
                               for path in (color, gray, alternate))):
                    raise ValueError(f'The exact native package route differs at {gray}')
                yield {'identity': identity, 'roleId': role, 'action': action, 'baseClothId': cloth,
                       'nativePath': gray, 'colorPath': color, 'configuredGate': gate,
                       'resourceKey': (22 << 24) | (cloth << 8) | code | 0x80,
                       'absentGateNumberPath': alternate, **edition,
                       'colorManifest': IO['record'](HERE.parent / recipe.format(action=action))}


def neutral_materials(image, role, fixed_slot, color_slot):
    """Extract only the tintable original fabrics and fitted headpiece trims."""
    alpha = image.getchannel('A')
    box = alpha.point(lambda value: 255 if value >= 32 else 0).getbbox()
    left, top, right, bottom = box
    center = (left + right - 1) / 2
    halfwidth = (right - left) / 2
    tall = bottom - top
    accents, head_ratio = ACCENTS[role]
    offsets = tuple(color - fixed for color, fixed in zip(color_slot['frameOffset'],
                                                           fixed_slot['frameOffset'], strict=True))
    width, height = fixed_slot['width'], fixed_slot['height']
    shade = Image.new('RGBA', (width, height))
    for y in range(height):
        source_y = y - offsets[1]
        if not top <= source_y < bottom:
            continue
        progress = (source_y - top) / tall
        for x in range(width):
            source_x = x - offsets[0]
            if not left <= source_x < right:
                continue
            red, green, blue, opacity = image.getpixel((source_x, source_y))
            if opacity < 8:
                continue
            hue = {
                'green': green >= blue + 6 and green >= red * 1.08,
                'red': red >= green * 1.45 and red >= blue * 1.35,
                'blue': blue >= red * 1.04 and blue >= green * 0.97,
                'gold': red >= blue * 1.48 and green >= blue * 1.25 and green >= red * 0.68,
            }
            # Keep skin, weapon steel, and the body beneath an inset open in this companion plane.
            skin = red >= 110 and red > green >= blue and 10 <= red - green <= 74 and (
                green >= red * .57 and blue >= red * .37 and red - blue >= 25)
            middle = 0.36 < progress < 0.68 and abs(source_x - center) < halfwidth * .44
            dark = max(red, green, blue) < (105 if progress < 0.30 else 80)
            crown = progress < min(0.25, head_ratio) and abs(source_x - center) < halfwidth * .87 and (
                max(red, green, blue) < 190 or max(red, green, blue) - min(red, green, blue) > 20)
            head = (progress < head_ratio and (dark or hue['gold'] or any(hue[key] for key in accents)))
            clothes = (progress >= 0.58 and (any(hue[key] for key in accents) or progress > 0.86 and dark))
            material = crown or (head or clothes) and not skin and not middle and (
                max(red, green, blue) - min(red, green, blue) > 9 or dark)
            if material:
                luminance = 0.2126 * red + 0.7152 * green + 0.0722 * blue
                level = round(44 + luminance * .73)
                shade.putpixel((x, y), (level, level, level, opacity))
    return shade


def spirit_seal(source, phase):
    """Draw Song Jiang's independent monochrome seal over an open center."""
    width, height = source.size
    supersampling = 4
    painted = Image.new('RGBA', (width * supersampling, height * supersampling))
    draw = ImageDraw.Draw(painted)
    for inset, value, line in ((5, 65, 11), (8, 123, 6), (10, 174, 3)):
        bounds = (inset, inset + 6, painted.width - 1 - inset, painted.height - 7 - inset)
        for start, end in ((8, 69), (92, 152), (182, 249), (271, 332)):
            tilt = phase * 13
            draw.arc(bounds, start + tilt, end + tilt, (value, value, value, 255), line)
    for n, (x, y) in enumerate(((.13, .28), (.74, .14), (.88, .66), (.27, .85))):
        dx, dy = round(x * painted.width), round(y * painted.height)
        span = 8 + n % 2 * 2
        draw.polygon(((dx - span, dy), (dx, dy - span * 2), (dx + span, dy), (dx, dy + span)),
                     fill=(157, 157, 157, 244))
        draw.ellipse((dx - 3, dy - 3, dx + 3, dy + 3), fill=(210, 210, 210, 255))
    return painted.convert('RGBa').resize((width, height), Image.Resampling.LANCZOS).convert('RGBA')


def color_support(image, color_slot, fixed_slot):
    x, y = (fixed - color for fixed, color in zip(fixed_slot['frameOffset'],
                                                  color_slot['frameOffset'], strict=True))
    return image.getchannel('A').crop((x, y, x + fixed_slot['width'], y + fixed_slot['height']))


def distinguish(painting, earlier):
    """Keep separate native phase classes when the new material pixels happen to match."""
    for delta in (0, 8, -8, 16, -16, 24, -24):
        alpha = painting.getchannel('A')
        luminance = painting.getchannel('R').point(lambda value: max(0, min(255, value + delta)))
        luminance = ImageChops.multiply(luminance, alpha.point(lambda value: 255 if value else 0))
        candidate = Image.merge('RGBA', (luminance, luminance, luminance, alpha))
        signature = IO['digest'](NATIVE['encode_pixels'](candidate, 3))
        if signature not in earlier:
            earlier.add(signature)
            return candidate, delta
    raise ValueError('Native tint phases still collide after a local shade adjustment')


def convert(original, donor, route):
    gray_meta, _ = NATIVE['inspect_native'](original, metadata_only=True)
    color_meta, _ = NATIVE['inspect_native'](donor, metadata_only=True)
    slots, color_slots = gray_meta['frames'], color_meta['frames']
    aliases = BATCH['frame_aliases'](slots)
    key = route['roleId'], route['action']
    if (aliases != EXPECTED_ALIASES[key] or (gray_meta['declaredCanvas'], gray_meta['directions']) != ([100, 100], 1)
            or any(slot['pixelMode'] != 3 for slot in slots)
            or (key != (9, 'die') and len(slots) != len(color_slots))):
        raise ValueError(f'The native monochrome frame structure changed at {route["nativePath"]}')
    phases = tuple(phase for phase in dict.fromkeys(aliases) if phase is not None)
    donor_positions = DONOR_POSITIONS.get(key, tuple(aliases.index(phase) for phase in phases))
    art, evidence, earlier = {}, {}, set()
    for phase, color_index in zip(phases, donor_positions, strict=True):
        gray_slot, color_slot = slots[aliases.index(phase)], color_slots[color_index]
        if color_slot['empty']:
            raise ValueError(f'The selected original color pose is empty at {route["colorPath"]} {color_index}')
        gray_frame = NATIVE['decode_native_frame'](original, gray_slot)
        color_frame = NATIVE['decode_native_frame'](donor, color_slot)
        if key == (9, 'die'):
            painting = spirit_seal(gray_frame, phase)
            method = 'independent_open_spirit_seal'
        else:
            painting = neutral_materials(color_frame, route['roleId'], gray_slot, color_slot)
            support = painting.getchannel('A')
            for instance, alias in enumerate(aliases):
                if alias != phase or instance == color_index:
                    continue
                other_slot = color_slots[instance]
                other_image = NATIVE['decode_native_frame'](donor, other_slot)
                supported = color_support(other_image, other_slot, slots[instance])
                support = ImageChops.darker(support, supported)
            painting.putalpha(support)
            method = 'tintable_fabrics_registered_to_original_color'
        art[phase], delta = distinguish(painting, earlier)
        evidence[phase] = {'colorFrame': color_index, 'method': method, 'localShadeDelta': delta,
                           'colorOffset': color_slot['frameOffset'], 'colorAlpha': IO['measure'](color_frame),
                           'sourceVariantAlpha': IO['measure'](gray_frame), 'authoredAlpha': IO['measure'](painting)}
    raw, _, decoded = NATIVE['replace_frames'](
        original, {i: art[phase] for i, phase in enumerate(aliases) if phase is not None})
    after, _ = NATIVE['inspect_native'](raw, metadata_only=True)
    if (BATCH['frame_aliases'](after['frames']) != aliases
            or IO['framing'](raw, after['frames']) != IO['framing'](original, slots)):
        raise ValueError(f'Native non-pixel bytes, empty slots or alias classes changed at {route["nativePath"]}')
    if key != (9, 'die'):
        for slot, image in decoded:
            index = slot['index']
            color_slot = color_slots[index]
            color_image = NATIVE['decode_native_frame'](donor, color_slot)
            visible = image.getchannel('A').point(lambda value: 255 if value >= 32 else 0)
            allowed = color_support(color_image, color_slot, slot).point(lambda value: 255 if value >= 32 else 0)
            if ImageChops.subtract(visible, allowed).getbbox():
                raise ValueError(f'The tint plane exceeds the original art silhouette at {route["nativePath"]}/{index}')
    return raw, gray_meta, aliases, decoded, evidence


def previews(folder, metadata, aliases, decoded, evidence, check):
    width, height = metadata['declaredCanvas']
    count = len(metadata['frames'])
    columns = min(8, count)
    sheet = Image.new('RGBA', (columns * width, ((count + columns - 1) // columns) * height), '#293e35')
    labels = ImageDraw.Draw(sheet)
    files, motion = [], []
    for (slot, image), phase in zip(decoded, aliases, strict=True):
        index = slot['index']
        preview = Image.new('RGBA', (width, height))
        preview.alpha_composite(image, tuple(slot['frameOffset']))
        x, y = (index % columns) * width, (index // columns) * height
        sheet.alpha_composite(preview, (x, y))
        labels.text((x + 5, y + height - 13), f'{index:02} / {phase}', fill='#f2ebd5')
        metrics = evidence[phase]
        rendered = IO['measure'](image)
        visible = rendered['32']['visiblePixels']
        fixed = metrics['sourceVariantAlpha']['32']['visiblePixels']
        authored = metrics['authoredAlpha']['32']['visiblePixels']
        if not 48 <= visible <= fixed * 1.28 or abs(visible - authored) > max(4, int(authored * .04)):
            raise ValueError(f'The companion-plane visible area changed at {folder.name} {index}: {visible}/{fixed}')
        rgb = [max(pixel[:3]) - min(pixel[:3]) for pixel in image.get_flattened_data() if pixel[3] >= 32]
        if max(rgb) > 8:
            raise ValueError(f'An encoded companion pixel is not monochrome at {folder.name} {index}')
        files.append({'index': index, 'phase': phase, 'nativeOffset': slot['frameOffset'], **metrics,
                      'decodedAlpha': rendered, 'maximumChannelDelta': max(rgb),
                      **IO['png_write'](folder / f'frame-{index:02}.png', image, check)})
        motion.append(preview)
    output = BytesIO()
    motion[0].save(output, format='PNG', save_all=True, append_images=motion[1:],
                   duration=125, loop=0, disposal=1, blend=0)
    return {'frames': files, 'contact': IO['png_write'](folder / 'contact.png', sheet, check),
            'motionPreview': IO['write'](folder / 'motion.apng', output.getvalue(), check)}


def source_crosschecks(stock, items):
    inputs, outputs = {}, {}
    for item in items:
        name = item['nativePath']
        inputs.setdefault(item['sourceSha256'], []).append(name)
        outputs.setdefault(item['sha256'], []).append(name)
    def shared(groups):
        return sorted(sorted(names) for names in groups.values() if len(names) > 1)
    if shared(inputs) != shared(outputs):
        raise ValueError('Cross-resource file repetition classes changed')
    external = []
    for path, entry in stock[2].items():
        if path.startswith('object/cloth/cloth') and path.endswith('_cry_m.img'):
            original, _ = READER.unpack_resource(stock[0], entry)
            for name in inputs.get(IO['digest'](original), []):
                external.append({'nativePath': name, 'separateStockCryPath': path})
    return {'withinCandidateOriginalAndOutput': shared(inputs), 'separateIndexedStockCryAliases': external}


def build(base, client, check):
    stock = INDEXED(SOURCE)
    target = stock if base == SOURCE else INDEXED(base)
    if not target[0].startswith(stock[0]):
        raise ValueError('The target does not retain the fixed package prefix')
    items, proofs, route_items = [], [], []
    for route in route_records(stock[2], client):
        path = route['nativePath']
        donor_manifest = IO['read'](ROOT / route['colorManifest']['file'])
        color_record, = [record for record in donor_manifest['items'] if record['nativePath'] == route['colorPath']]
        donor = GRAY['checked'](color_record)
        entry = stock[2][path]
        original, compressed = READER.unpack_resource(stock[0], entry)
        if (target[2][path] != entry or READER.unpack_resource(target[0], target[2][path]) != (original, compressed)):
            raise ValueError(f'The target already changes the native monochrome entry at {path}')
        if target is not stock and READER.unpack_resource(target[0], target[2][route['colorPath']])[0] != donor:
            raise ValueError(f'The target does not contain the approved color donor at {route["colorPath"]}')
        raw, metadata, aliases, decoded, evidence = convert(original, donor, route)
        directory = HERE / route['identity'] / route['action']
        shared = {'nativePath': path, 'sourceSha256': IO['digest'](original), 'sourcePacked': True,
                  'sourceLoose': False}
        items.append({**shared, **IO['write'](directory / Path(path).name, raw, check),
                      'sourceArtwork': {key: color_record[key] for key in ('file', 'sha256', 'nativePath')},
                      **previews(directory, metadata, aliases, decoded, evidence, check)})
        proofs.append({**shared, 'sourcePackageEntry': entry, 'sourceCompressedSha256': compressed,
                       'metadata': metadata})
        route_items.append({**route, 'nativeAliases': aliases,
                            'colorFrameByNativePhase': [value['colorFrame'] for value in evidence.values()]})
    edition = 'stock' if base == SOURCE else 'overlay'
    if base == SOURCE and client is not None:
        edition = 'stock-with-client-routing'
    folder = HERE / f'{SLUG}-{edition}-v1'
    contract = {'schemaVersion': 1, 'sourceArchiveSha256': READER.ARCHIVE_SHA256,
                'sourcePackage': {'sha256': IO['digest'](target[0])},
                'sourceIndex': {'sha256': IO['digest'](target[1])}, 'items': proofs}
    route = {'schemaVersion': 1, 'sourceClientSha256': GRAY['EXE_SHA'], 'filenameResolverVA': '0x447bd0',
             'variantFormatVA': '0x798e54', 'variantBit': 0x80, 'items': route_items,
             'crossResourceRepetition': source_crosschecks(stock, items), 'nativeRuntimeVerified': False}
    manifest = folder / 'manifest.json'
    IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': __doc__, 'items': items,
                               'sourceContract': IO['json_write'](folder / 'source-contract.json', contract, check),
                               'route': IO['json_write'](folder / 'routing-evidence.json', route, check),
                               'nativeRuntimeVerified': False}, check)
    return manifest, contract, sum(len(item['frames']) for item in items)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--base-data', type=Path, default=SOURCE)
    parser.add_argument('--client-root', type=Path)
    args = parser.parse_args()
    base = args.base_data.resolve(strict=True)
    manifest, contract, frames = build(base, args.client_root, args.check)
    if args.fixture:
        FIXTURE['fixture'](base, manifest, contract, args.check)
    print(f'{len(contract["items"])} native monochrome actions, {frames} occupied frame positions')


if __name__ == '__main__':
    main()
