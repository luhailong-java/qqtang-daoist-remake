"""Build and verify the original 3767 icon at the native shop's missing path."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import runpy
from tempfile import NamedTemporaryFile, TemporaryDirectory
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ROUTES = runpy.run_path(str(HERE.parent/'spring-native-shop-vnet-tab-v1/prepare.py'))
M, CODEC, READ = ROUTES['M'], ROUTES['CODEC'], ROUTES['READ']
ARCHIVE, PREFIX = ROUTES['ARCHIVE'], ROUTES['PREFIX']
ARCHIVE_SHA = 'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7'
ITEM_ID = 3767
TARGET = 'res/uiRes/icon/eye/eye12.img'
DONOR = 'res/uiRes/icon/eye/eye14.img'
DONOR_SHA = '72d2045f7934c33cee83b79265e989e448bf0bfa86caf7ccae790975bf5115fa'
PAINT = ROOT/'assets/items/eye-adornments/icons/3767-commemorative-red-basketball.png'
PAINT_SHA = '48202e7c52a65380b760df5bad2681118649454c8832df445a260d30f90cc300'
MAIN = 'res/uiRes/uiMain.pyc'
SHOP = 'res/uiRes/uiShop.pyc'
MARKER = b'res/uires/icon/%s/%s%d.img'
TABLES = {'object/itemCFG.py': 'itemList', 'object/commodityCFG.py': 'commodityList'}
NATIVE = HERE/'eye12.img'
PIN = HERE/'source-registration.json'
need, sha = ROUTES['need'], M['hash_bytes']


def indexed_paths(index, package_size):
    store = ROUTES['READER'].parse_index(index, package_size)
    return {entry['path'].replace('\\', '/').casefold() for entry in store['entries']}


def code_window(node, start, end):
    result = []
    for index, (opcode, argument) in ROUTES['instructions'](node):
        if not start <= index < end:
            continue
        if opcode in (95, 105):
            argument = node['names'][argument]
        elif opcode in (124, 125):
            argument = node['varnames'][argument]
        if isinstance(argument, bytes):
            argument = argument.decode('ascii')
        result.append([index, opcode, argument])
    return result


def icon_route(node, start, end, format_offset, table, destination):
    rows = code_window(node, start, end)
    ops = {offset: (op, value) for offset, op, value in rows}
    fields = [ops[offset - 4] for offset, op, value in rows
              if op == 125 and value in ('iconType', 'iconIdx')]
    need(ops[format_offset] == (100, MARKER.decode('ascii')) and
         sum((op, value) == (116, table) for _, op, value in rows) >= 2 and
         fields == [(100, 0), (100, 1)] and
         [ops[format_offset + offset] for offset in (3, 6, 9, 12, 15)] ==
         [(124, 'iconType'), (124, 'iconType'), (124, 'iconIdx'), (102, 3), (22, None)] and
         destination in [(op, value) for _, op, value in rows],
         'The native inventory path resolver changed')
    return {'bytecodeSha256': sha(node['bytecode'][start:end]), 'instructions': rows}


def route(read_asset):
    configs = {}
    for path, table in TABLES.items():
        raw = read_asset(path)
        lines = raw.splitlines()
        keys = [(index, line) for index, line in enumerate(lines, 1)
                if re.match(rb'\s*3767\s*:', line)]
        need(len(keys) == 1 and re.match(rb"\s*3767\s*:\(\s*'eye'\s*,\s*12\s*,", keys[0][1]) and
             re.search(rb'(?m)^version\s*=\s*848\s*$', raw) and
             re.search(rb'(?m)^' + table.encode() + rb'\s*=\s*{', raw),
             f'The native inventory definition changed: {path}')
        configs[path] = {'sha256': sha(raw), 'table': table, 'version': 848,
                         'keyLine': keys[0][0], 'recordSha256': sha(keys[0][1]),
                         'itemId': ITEM_ID, 'category': 'eye', 'resourceId': 12}
    main_raw, shop_raw = read_asset(MAIN), read_asset(SHOP)
    nodes = [dict(ROUTES['code_nodes'](ROUTES['CONST']['decode'](image)[0]))
             for image in (main_raw, shop_raw)]
    main, shop = nodes
    load = code_window(main['?'], 480, 500)
    need(load == [[480, 101, 'MyExecFile'], [483, 100, 'object/itemCFG.py'], [486, 131, 1],
                  [489, 1, None], [490, 101, 'MyExecFile'], [493, 100, 'object/commodityCFG.py'],
                  [496, 131, 1], [499, 1, None]], 'The native UI does not load the pinned source config paths')
    return {'configurations': configs, 'scriptSha256': {MAIN: sha(main_raw), SHOP: sha(shop_raw)},
            'directConfigLoads': load, 'routes': {
                'updateTradeInventory': icon_route(main['?.UpdateMyPropC2CDealDlg'], 444, 508, 488,
                                                   'itemList', (116, 'Win_SetImg')),
                'shopWareList': icon_route(shop['?.WareList.__get'], 214, 270, 248,
                                          'commodityList', (95, 'picName')),
                'shopItemList': icon_route(shop['?.ItemList.__get'], 115, 165, 143,
                                          'itemList', (95, 'picName')),
                'shopItemRefresh': icon_route(shop['?.ui_refreshItem'], 75, 137, 111,
                                             'commodityList', (116, 'Win_SetImg')),
            }}


def donor_shape(raw):
    info, _ = CODEC['inspect_native'](raw, metadata_only=True)
    frame = info['frames'][0]
    shape = {'version': info['version'], 'declaredCanvas': info['declaredCanvas'],
             'frames': info['frameCount'], 'directions': info['directions'], 'pixelMode': frame['pixelMode'],
             'frameSize': [frame['width'], frame['height']], 'frameOffset': frame['frameOffset']}
    need(list(shape.values()) == [65536, [56, 53], 1, 1, 3, [46, 45], [5, 4]],
         'The adjacent eye icon no longer has the expected native geometry')
    return shape


def capture_source():
    with ARCHIVE.open('rb') as handle:
        need(hashlib.file_digest(handle, 'sha256').hexdigest() == ARCHIVE_SHA, 'The fixed source archive changed')
    with ZipFile(ARCHIVE) as archive:
        read = lambda path: archive.read(PREFIX + path)
        loose_member = (PREFIX + TARGET).casefold()
        need(not any(entry.casefold() == loose_member for entry in archive.namelist()),
             'The source contains the intended loose icon path')
        idx = read('data/object.idx')
        package = archive.getinfo(PREFIX + 'data/object.pkg')
        need(TARGET.casefold() not in indexed_paths(idx, package.file_size),
             'The source contains the intended packed icon path')
        donor = read(DONOR)
        need(sha(donor) == DONOR_SHA, 'The adjacent source eye icon changed')
        return {'archiveSha256': ARCHIVE_SHA, 'objectIndexSha256': sha(idx), 'nativePath': TARGET,
                'absentLooseAndPacked': True, 'activeSourceRoutes': route(read),
                'adjacentGeometry': {'nativePath': DONOR, 'sha256': DONOR_SHA, **donor_shape(donor)}}


def active_paths(root):
    need(sha((root/'Client.exe').read_bytes()) == READ['EXE_SHA'], 'The designated Client.exe changed')
    idx = (root/'data/object.idx').read_bytes()
    size = (root/'data/object.pkg').stat().st_size
    need(TARGET.casefold() not in indexed_paths(idx, size), 'A packed icon now occupies the target path')
    target = root/TARGET
    need(target.parent.resolve(strict=True) == target.parent and not target.is_symlink(),
         'The designated icon path is redirected')
    donor_shape((root/DONOR).read_bytes())
    return target


def verify_active_route(root, captured):
    target = active_paths(root)
    active = route(lambda path: (root/path).read_bytes())
    need(all(active[key] == captured[key] for key in ('directConfigLoads', 'routes')),
         'Current shop/trade route differs from the captured native instructions')
    return target


def build(source, check):
    need(sha(PAINT.read_bytes()) == PAINT_SHA, 'The project painting changed')
    shape = source['adjacentGeometry']
    with ZipFile(ARCHIVE) as archive, Image.open(PAINT) as original:
        donor = archive.read(PREFIX + shape['nativePath'])
        need(sha(donor) == DONOR_SHA and donor_shape(donor) ==
             {key: value for key, value in shape.items() if key not in ('nativePath', 'sha256')},
             'The source geometry donor changed')
        picture = original.convert('RGBA')
    bounds = picture.getchannel('A').point(lambda alpha: 255 if alpha >= 8 else 0).getbbox()
    need(bounds is not None, 'The project painting has no visible alpha')
    cropped = picture.crop(bounds)
    width, height = shape['frameSize']
    scale = min((width - 4)/cropped.width, (height - 4)/cropped.height)
    size = (round(cropped.width * scale), round(cropped.height * scale))
    placement = ((width - size[0])//2, (height - size[1])//2)
    frame = Image.new('RGBA', (width, height))
    scaled = cropped.convert('RGBa').resize(size, Image.Resampling.LANCZOS).convert('RGBA')
    frame.alpha_composite(scaled, placement)
    raw, _, decoded = CODEC['replace_frames'](donor, {0: frame})
    need(raw != donor and raw[:68] == donor[:68], 'The authored icon reused pixels or changed framing')
    result = decoded[0][1]
    alpha = result.getchannel('A')
    need(alpha.getextrema() == (0, 255) and alpha.getbbox() is not None and
         all(alpha.getpixel(point) == 0 for point in ((0, 0), (0, height - 1), (width - 1, 0), (width - 1, height - 1))),
         'The native icon has a clipped or empty alpha edge')
    icon = Image.new('RGBA', tuple(shape['declaredCanvas']))
    icon.alpha_composite(result, tuple(shape['frameOffset']))
    panel = Image.new('RGBA', (382, 194), '#132c27')
    canvas = ImageDraw.Draw(panel)
    for x, bg in ((8, '#f3e1b9'), (195, '#234436')):
        canvas.rectangle((x, 9, x+177, 181), fill=bg)
        panel.alpha_composite(icon, (x+7, 15))
        panel.alpha_composite(icon.resize((112, 106), Image.Resampling.NEAREST), (x+63, 68))
    preview = M['persist_png'](HERE/'native-contact.png', panel, check)
    native = M['persist'](NATIVE, raw, check)
    M['persist_json'](HERE/'manifest.json', {
        'schemaVersion': 1, 'itemId': ITEM_ID, 'resourceId': 12,
        'nativePath': TARGET, 'storage': 'loose', 'operation': 'add-only', 'asset': native,
        'projectPainting': M['evidence'](PAINT), 'sourceRegistration': M['evidence'](PIN),
        'nativeContact': preview, 'nativeVisibleAlphaBBox': list(alpha.getbbox()),
        'cropAndFit': {'sourceAlpha8BBox': list(bounds), 'fittedSize': list(size), 'framePlacement': list(placement)},
        'nativeRuntimeVerified': False, 'userVisualAccepted': False,
    }, check)
    return raw


def update_target(path, raw, mode):
    need(not path.is_symlink(), 'The icon target is redirected')
    if path.exists():
        need(path.is_file() and path.read_bytes() == raw, 'An unrelated file occupies the icon target')
        if mode == 'restore':
            path.unlink()
            return True
    elif mode == 'apply':
        staged = NamedTemporaryFile(prefix='.linghu-icon-', suffix='.tmp', dir=path.parent, delete=False)
        temp = Path(staged.name)
        try:
            with staged:
                staged.write(raw)
                staged.flush()
                os.fsync(staged.fileno())
            try:
                os.link(temp, path)
            except FileExistsError:
                need(path.is_file() and not path.is_symlink() and path.read_bytes() == raw,
                     'An unrelated file appeared at the icon target')
                return False
        finally:
            temp.unlink()
        need(path.read_bytes() == raw, 'Installed icon differs from staged bytes')
        return True
    return False


def fixture(raw):
    with TemporaryDirectory(prefix='linghu-basketball-icon-') as folder:
        path = Path(folder)/Path(TARGET).name
        expected = [True, False, True, False]
        modes = ('apply', 'apply', 'restore', 'restore')
        need([update_target(path, raw, mode) for mode in modes] == expected and not path.exists(),
             'The add-only icon fixture did not return to the original absence')
        unrelated = b'an existing icon that does not belong to this batch'
        path.write_bytes(unrelated)
        for mode in ('apply', 'restore'):
            try:
                update_target(path, raw, mode)
            except ValueError:
                need(path.read_bytes() == unrelated, 'The unrelated fixture file changed')
            else:
                raise ValueError(f'The {mode} fixture accepted an unrelated file')
    return {'applyRestoreResults': dict(zip(('apply', 'repeatApply', 'restore', 'repeatRestore'), expected)),
            'unrelatedFilePreservedOnBothOperations': True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture', action='store_true')
    parser.add_argument('--verify-source', action='store_true')
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--client-root', type=Path)
    modes = parser.add_mutually_exclusive_group()
    for mode in ('apply', 'restore', 'verify-installed'):
        modes.add_argument('--'+mode, action='store_const', const=mode, dest='mode')
    args = parser.parse_args()
    if (args.mode or args.capture) and args.client_root is None:
        parser.error('Capturing or checking an installed icon requires --client-root')
    root = args.client_root.resolve(strict=True) if args.client_root else None
    if args.capture:
        source = capture_source()
        target = active_paths(root)
        need(not target.exists(), 'Capture requires the original target absence')
        active = route(lambda path: (root/path).read_bytes())
        M['persist_json'](PIN, {'fixedSource': source, 'observedDesignatedClient': active}, args.check)
    pin = M['load'](PIN)
    if args.verify_source:
        need(capture_source() == pin['fixedSource'], 'The fixed native source proof differs')
    check = args.check or not args.capture or bool(args.mode)
    raw = build(pin['fixedSource'], check)
    if args.fixture:
        M['persist_json'](HERE/'fixture-receipt.json', fixture(raw), check)
    if root:
        target = verify_active_route(root, pin['observedDesignatedClient'])
        changed = update_target(target, raw, args.mode)
        need(args.mode != 'verify-installed' or target.is_file(), 'The proposed icon is not installed')
        print(json.dumps({'nativePath': TARGET, 'sha256': sha(raw), 'installed': target.is_file(),
                          'changed': changed, 'nativeRuntimeVerified': False}, ensure_ascii=False))
    else:
        print('Verified the original native inventory icon for item 3767.')


if __name__ == '__main__':
    main()
