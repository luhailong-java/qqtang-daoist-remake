"""Replace whole-figure monochrome passes with registered native cloth dye planes."""

import argparse
from configparser import RawConfigParser
from pathlib import Path
import runpy
from statistics import median
import struct
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageDraw


HERE = Path(__file__).resolve().parent
PILOT = HERE.parent
FINAL = runpy.run_path(str(PILOT / 'classics-default-cloth-monochrome-final-v1/prepare.py'))
ROOT, SOURCE, PREFIX, INDEXED, NATIVE, IO, READER, FIXTURE = (
    FINAL[key] for key in ('ROOT', 'SOURCE', 'PREFIX', 'INDEXED', 'NATIVE', 'IO', 'READER', 'FIXTURE'))
ACTIONS = ('wait', 'trigger', 'die', 'win', 'lose')
SLUG = 'classics-cloth-dye-layer-refinement'
COHORT = HERE / 'authored-inputs.json'
ART = {
    1: ('green',), 2: ('violet', 'red'), 3: ('red', 'gold'), 4: ('blue', 'green'),
    5: ('pink', 'red'), 6: ('red', 'gold'), 7: ('red', 'gold'), 8: ('red', 'green'),
    9: ('blue', 'green'), 10: ('red', 'gold'), 11: ('green', 'gold'), 13: ('red', 'gold'),
    14: ('blue', 'violet'), 15: ('blue', 'green'), 16: ('blue', 'green'), 18: ('red', 'green'),
    19: ('pink', 'violet'), 20: ('green', 'blue'), 21: ('blue', 'red'), 22: ('red', 'green'),
}
DRAW = (
    ('native_path_formatter', 0x447bd0, 39, 'a5ddd4e661ee25792585e219188ab1bf3071899ecfd28ad56dfbb6966b12be5e'),
    ('native_dye_suffix', 0x447cfc, 34, 'b558fa8fb06aa6c2a1dcb708e54378af48ef2c4734aa09c93685564d825245e2'),
    ('cloth_layer_refresh', 0x425f99, 19, 'e79645e3075fefd800809707db5e99ce8f2bb98834d5f7a8aafabc6c679b690e'),
    ('load_base_and_dye', 0x487ae0, 129, '37dfad63d13de34c2b68b95845d4f35c608bdd330238ae672830fcea74c703eb'),
    ('cloth_layer_draw', 0x4265d0, 60, 'c06438a66ea3def66322031835b4bc7131cb3228874f09ae1c874f12d66686a2'),
    ('ordered_draw_base_and_dye', 0x48765a, 194, '45e6fedd2b75722224f110803e52e696730027d0f9aa6e811df90f517004c1d9'),
)


def checked(row):
    path = (ROOT / row['file']).resolve(strict=True)
    if not path.is_relative_to(ROOT) or IO['record'](path)['sha256'] != row['sha256']:
        raise ValueError(f'Authored art evidence changed at {row["file"]}')
    return path


def selections(stock_entries):
    actors = IO['read'](ROOT / 'assets/characters/classics-masters-v1/roster.json')['characters']
    definitions = {row['roleId']: row for row in IO['read'](PILOT / 'source-evidence.json')['players']}
    remaining, absent = [], []
    with ZipFile(SOURCE / 'QQTang-Local-v1.3.4.zip') as archive:
        for actor in actors:
            role = actor['plannedNativeRoleId']
            definition = definitions[role]
            raw = archive.read(definition['archiveMember'])
            if IO['digest'](raw) != definition['sha256']:
                raise ValueError(f'The pinned default role definition differs at {role}')
            settings = RawConfigParser()
            settings.read_string(raw.decode(definition['encoding']))
            cloth = settings.getint('stand', 'cloth')
            for action in ACTIONS:
                path = f'object/cloth/cloth{cloth}_{action}_m.img'
                if path not in stock_entries:
                    absent.append(path)
                elif (role, action) not in FINAL['EXPECTED_ALIASES']:
                    remaining.append({'roleId': role, 'identity': actor['slug'], 'action': action,
                                      'nativePath': path, 'normal': path.replace('_m.img', '.img')})
    if (len(remaining), len(absent)) != (76, 5):
        raise ValueError('The original and previously protected ordinary cloth scopes differ')
    return remaining, absent


def capture(readback, stock):
    receipt = IO['read'](readback)
    confirmed = {row['nativePath']: row for row in receipt['resources']}
    choices, absent = selections(stock[2])
    files = {}
    for item in receipt['batches']:
        manifest_path = checked(item['manifest'])
        for candidate in IO['read'](manifest_path).get('items', []):
            path = candidate.get('nativePath')
            if path in confirmed and candidate.get('sha256') == confirmed[path]['installedSha256']:
                if candidate.keys() >= {'file', 'sha256'}:
                    files[path] = {key: candidate[key] for key in ('file', 'sha256')}
    rows = []
    for route in choices:
        path, normal = route['nativePath'], route['normal']
        raw, _ = READER.unpack_resource(stock[0], stock[2][path])
        pinned = IO['digest'](raw)
        if confirmed[path]['sourceSha256'] != pinned or confirmed[path]['installedSha256'] == pinned:
            raise ValueError(f'The prior authored dye-plane receipt differs at {path}')
        rows.append({**route, 'pristineStockSha256': pinned, 'priorActiveSha256': confirmed[path]['installedSha256'],
                     'normalArtwork': files[normal]})
    return {'schemaVersion': 1, 'precedingIndexedSha256': receipt['installedIndexSha256'],
            'ordinaryDyePathsAbsentInSource': absent, 'items': rows}


def signature(raw):
    meta, _ = NATIVE['inspect_native'](raw, metadata_only=True)
    frames = meta['frames']
    return meta, FINAL['BATCH']['frame_aliases'](frames), IO['framing'](raw, frames)


def colored_materials(image, role):
    opaque = image.getchannel('A').point(lambda value: 255 if value >= 24 else 0)
    bounds = opaque.getbbox()
    if not bounds:
        raise ValueError('The selected authored normal frame has no visible pixels')
    left, top, right, bottom = bounds
    span = max(1, bottom - top)
    skin_positions = [
        x for y in range(top + round(.25 * span), top + round(.56 * span))
        for x in range(left, right) if facial_skin(*image.getpixel((x, y)))
    ]
    center = median(skin_positions) if len(skin_positions) >= 15 else (right - 1 + left) * .5
    half = (right - left) * .5
    output = Image.new('RGBA', image.size)
    for y in range(top, bottom):
        progress = (y - top) / span
        for x in range(left, right):
            r, g, b, a = image.getpixel((x, y))
            if a < 16:
                continue
            high, low = max(r, g, b), min(r, g, b)
            material = {
                'red': r >= g * 1.45 and r >= b * 1.28,
                'green': g >= r * 1.08 and g >= b + 6,
                'blue': b >= r * 1.08 and b >= g * .97,
                'violet': b >= g * 1.18 and r >= g * 1.12,
                'pink': r >= g * 1.30 and b >= g * 1.08,
                'gold': r >= b * 1.48 and g >= b * 1.25 and g >= r * .68,
            }
            skin = facial_skin(r, g, b, a)
            dark = high < (111 if progress < .42 else 85)
            accent = high - low >= 10 and any(material[name] for name in ART[role])
            width = half * (.64 if role in (1, 4) else .85)
            crown = (progress < .25 and abs(x - center) <= width
                     and (high < 160 or high - low > 23) and (progress < .15 or not skin))
            face = .28 <= progress <= .61 and abs(x - center) <= half * .48
            upper = progress < .48 and (accent or dark) and not face
            cloth = progress >= .57 and (accent or (progress >= .91 or role == 10) and dark)
            if crown or (upper or cloth) and not skin:
                light = round(44 + .73 * (0.2126 * r + 0.7152 * g + 0.0722 * b))
                output.putpixel((x, y), (light, light, light, a))
    return output


def facial_skin(r, g, b, a):
    return a >= 32 and r >= 110 and r > g >= b and 10 <= r - g <= 74 and (
        g >= r * .57 and b >= r * .37 and r - b >= 25)


def placed_material(image, frame, window, role):
    candidate = colored_materials(image, role)
    x, y = (new - old for new, old in zip(window['frameOffset'], frame['frameOffset'], strict=True))
    return candidate.crop((x, y, x + window['width'], y + window['height']))


def shade_from_stock(pristine, active, color, route):
    expected, aliases, framing = signature(pristine)
    before, _, actual_framing = signature(active)
    color_meta, _, _ = signature(color)
    frames, normal = expected['frames'], color_meta['frames']
    if ((expected['declaredCanvas'], expected['directions']) != (color_meta['declaredCanvas'], color_meta['directions'])
            or len(normal) != len(frames) or framing != actual_framing
            or any(slot['pixelMode'] != 3 for slot in frames if not slot['empty'])):
        raise ValueError(f'The native source, current alternative or normal authored structures differ at {route["nativePath"]}')
    decode = NATIVE['decode_native_frame']
    painted, phase_notes, seen = {}, {}, set()
    for phase in dict.fromkeys(value for value in aliases if value is not None):
        indices = [index for index, value in enumerate(aliases) if value == phase]
        index = indices[0]
        window = frames[index]
        if any(normal[i]['empty'] for i in indices):
            raise ValueError(f'The normal art cannot supply an occupied phase at {route["nativePath"]}/{index}')
        original = decode(pristine, window)
        candidate = placed_material(decode(color, normal[index]), normal[index], window, route['roleId'])
        allowed = candidate.getchannel('A')
        for i in indices[1:]:
            allowed = ImageChops.darker(allowed, FINAL['color_support'](decode(color, normal[i]), normal[i], frames[i]))
        candidate.putalpha(allowed)
        stock_coverage = IO['measure'](original)
        area = IO['measure'](candidate)['32']['visiblePixels']
        stock_area = stock_coverage['32']['visiblePixels']
        if area > round(stock_area * 1.24):
            # Keep connected blocks of the brightest material if an authored accent is broader than the old window.
            intensity = candidate.getchannel('R')
            cut = allowed.point(lambda opacity: 255 if opacity >= 32 else 0)
            for threshold in range(48, 193, 4):
                kept = ImageChops.multiply(intensity.point(lambda value: 255 if value >= threshold else 0), cut)
                if kept.histogram()[255] <= stock_area * 1.24:
                    candidate.putalpha(ImageChops.multiply(allowed, kept))
                    break
        painted[phase], adjustment = FINAL['distinguish'](candidate, seen)
        phase_notes[phase] = (index, adjustment, stock_coverage)
    output, _, decoded = NATIVE['replace_frames'](active, {i: painted[value] for i, value in enumerate(aliases) if value is not None})
    _, result_aliases, result_framing = signature(output)
    if aliases != result_aliases or framing != result_framing:
        raise ValueError(f'Native encoded layout, blank positions or phase classes changed at {route["nativePath"]}')
    evidence = []
    for slot, patch in decoded:
        idx = slot['index']
        matched = decode(color, normal[idx])
        is_visible = patch.getchannel('A').point(lambda value: 255 if value >= 32 else 0)
        inside_own = FINAL['color_support'](matched, normal[idx], slot).point(lambda value: 255 if value >= 32 else 0)
        alpha = IO['measure'](patch)
        if ImageChops.subtract(is_visible, inside_own).getbbox() is not None:
            raise ValueError(f'The native dye plane extends outside the authored normal frame {route["nativePath"]}/{idx}')
        original_idx, shade, stock_alpha = phase_notes[aliases[idx]]
        n = alpha['32']['visiblePixels']
        original_area = stock_alpha['32']['visiblePixels']
        if n < min(20, max(1, original_area // 8)) or n > original_area * 1.35:
            raise ValueError(f'The dye plane has implausible visible coverage at {route["nativePath"]}/{idx}: {n}/{original_area}')
        if max(max(pixel[:3]) - min(pixel[:3]) for pixel in patch.get_flattened_data() if pixel[3] >= 32) > 8:
            raise ValueError('RGB565 native dye pixels are no longer monochrome')
        evidence.append({'index': idx, 'phase': aliases[idx], 'colorFrame': original_idx, 'localShadeDelta': shade,
                         'stockVariantAlpha': stock_alpha, 'decodedAlpha': alpha,
                         'offset': slot['frameOffset']})
    return output, before, decoded, evidence, normal


def native_window(executable, va, size):
    pe = struct.unpack_from('<I', executable, 0x3c)[0]
    sections = struct.unpack_from('<H', executable, pe + 6)[0]
    optional_size = struct.unpack_from('<H', executable, pe + 20)[0]
    image_base = struct.unpack_from('<I', executable, pe + 52)[0]
    address = va - image_base
    for i in range(sections):
        row = pe + 24 + optional_size + i * 40
        _, virtual, raw_size, raw = struct.unpack_from('<4I', executable, row + 8)
        if virtual <= address and address + size <= virtual + raw_size:
            start = raw + address - virtual
            return executable[start:start + size]
    raise ValueError(f'Could not locate expected native renderer bytes at {va:#x}')


def confirm_executable(client, check):
    path = PREFIX + 'Client.exe'
    with ZipFile(SOURCE / 'QQTang-Local-v1.3.4.zip') as archive:
        executable = archive.read(path)
    digest = IO['digest'](executable)
    if digest != FINAL['GRAY']['EXE_SHA'] or (client and IO['digest']((client / 'Client.exe').read_bytes()) != digest):
        raise ValueError('The native two-plane clothing renderer changed')
    windows = []
    for name, address, size, expected in DRAW:
        if IO['digest'](native_window(executable, address, size)) != expected:
            raise ValueError(f'A verified native dye path differs at {address:#x}')
        windows.append({'scope': name, 'virtualAddress': address, 'byteLength': size, 'sha256': expected})
    record = IO['json_write'](HERE / 'native-dye-draw-evidence.json', {
        'schemaVersion': 1, 'exeSha256': digest, 'stockInstructionWindows': windows,
        'baseImageKeyFlag': 0, 'baseColorArgument': -1, 'baseImageObjectOffset': 16,
        'dyeImageKeyFlag': 128, 'dyeColorArgument': 'effective nonnegative selected color',
        'dyeImageObjectOffset': 20, 'baseDrawPrecedesDyeDraw': True,
        'sharedDirectionFrameAndDrawOrigin': True, 'nativeRuntimeVerified': False,
    }, check)
    return digest, record


def build(base, client, check, stock, cohort, picked=None):
    index = stock if base == SOURCE else INDEXED(base)
    if not index[0].startswith(stock[0]):
        raise ValueError('The selected package does not retain the original package prefix')
    exe, draw = confirm_executable(client, check)
    items, proofs = [], []
    for record in cohort['items']:
        role = record['roleId']
        if picked and role not in picked:
            continue
        path, color_path = record['nativePath'], record['normal']
        if client and ((client / path).exists() or (client / color_path).exists()):
            raise ValueError(f'A loose file shadows the native pair at {path}')
        pristine, _ = READER.unpack_resource(stock[0], stock[2][path])
        active, compressed = READER.unpack_resource(index[0], index[2][path])
        prior_hash = IO['digest'](active)
        wanted = record['pristineStockSha256'] if base == SOURCE else record['priorActiveSha256']
        if IO['digest'](pristine) != record['pristineStockSha256'] or prior_hash != wanted:
            raise ValueError(f'The native source version changed at {path}')
        color = checked(record['normalArtwork']).read_bytes()
        if base != SOURCE and READER.unpack_resource(index[0], index[2][color_path])[0] != color:
            raise ValueError(f'The active matching normal image differs at {path}')
        result, original, decoded, render, _ = shade_from_stock(pristine, active, color, record)
        folder = HERE / record['identity'] / record['action']
        prepared = []
        width, height = original['declaredCanvas']
        contact = Image.new('RGBA', (min(8, len(decoded)) * width, ((len(decoded) + 7) // 8) * height), '#293d35')
        label = ImageDraw.Draw(contact)
        for (slot, image), frame in zip(decoded, render, strict=True):
            position = slot['index']
            prepared.append({**frame, **IO['png_write'](folder / f'frame-{position:02}.png', image, check)})
            x, y = (position % 8) * width, (position // 8) * height
            a, b = slot['frameOffset']
            contact.alpha_composite(image, (x + a, y + b))
            label.text((x + 6, y + height - 13), f'{position:02}', fill='#f3e7c7')
        common = {'nativePath': path, 'sourceSha256': prior_hash, 'pristineStockSha256': record['pristineStockSha256'],
                  'sourcePacked': True, 'sourceLoose': False}
        items.append({**common, **IO['write'](folder / Path(path).name, result, check),
                      'normalArtwork': record['normalArtwork'], 'frames': prepared,
                      'contact': IO['png_write'](folder / 'contact.png', contact, check)})
        proofs.append({**common, 'sourcePackageEntry': index[2][path], 'sourceCompressedSha256': compressed,
                       'metadata': original})
    edition = 'stock' if base == SOURCE else 'install-overlay'
    folder = HERE / f'{SLUG}-{edition}-v1'
    manifest = folder / 'manifest.json'
    contract = {'schemaVersion': 1, 'sourceArchiveSha256': READER.ARCHIVE_SHA256,
                'sourcePackage': {'sha256': IO['digest'](index[0])}, 'sourceIndex': {'sha256': IO['digest'](index[1])},
                'items': proofs}
    IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': __doc__, 'clientExeSha256': exe,
                               'authoredInputs': IO['record'](COHORT), 'drawEvidence': draw,
                               'sourceContract': IO['json_write'](folder / 'source-contract.json', contract, check),
                               'items': items, 'nativeRuntimeVerified': False}, check)
    return manifest, contract, sum(len(item['frames']) for item in items)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture', type=Path)
    parser.add_argument('--base-data', type=Path, default=SOURCE)
    parser.add_argument('--client-root', type=Path)
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--preview-role', type=int, action='append')
    args = parser.parse_args()
    if args.fixture and args.preview_role:
        parser.error('The release fixture requires the complete correction batch')
    stock = INDEXED(SOURCE)
    if args.capture:
        IO['json_write'](COHORT, capture(args.capture, stock), args.check)
    cohort = IO['read'](COHORT)
    manifest, contract, positions = build(args.base_data.resolve(strict=True), args.client_root, args.check,
                                          stock, cohort, args.preview_role)
    if args.fixture:
        FIXTURE['fixture'](args.base_data.resolve(strict=True), manifest, contract, args.check)
    print(f'{len(contract["items"])} native cloth dye planes, {positions} occupied positions')


if __name__ == '__main__':
    main()
