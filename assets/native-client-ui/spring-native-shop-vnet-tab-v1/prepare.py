"""Build the original VNet currency tab on the registered native shop control."""

import argparse
import json
import os
from pathlib import Path
import runpy
import struct
from tempfile import NamedTemporaryFile, TemporaryDirectory
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageEnhance, ImageFont


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
M = runpy.run_path(str(ROOT/'assets/maps/spring-native-production-motion-v1/prepare.py'))
CONST = runpy.run_path(str(ROOT/'scripts/read-legacy-ui-constants.py'))
READ = runpy.run_path(str(ROOT/'assets/native-client-characters/player-pilot-v1/classics-native-cloth-action-routing-v1/prepare.py'))
CODEC, READER = M['CODEC'], M['READER']
PREFIX = 'QQTang-Local/runtime/client-patched/'
ARCHIVE = M['SOURCE']/'QQTang-Local-v1.3.4.zip'
TARGET = 'object/ui/shop/rad_VNet.img'
SIZE = (95, 23)
CAPTION = 'VNET专区'
PAINTS = (ROOT/'assets/ui/primary-normal.png', ROOT/'assets/ui/primary-hover.png')
FONT = Path('C:/Windows/Fonts/msyh.ttc')
FONT_SHA = 'd79c55e68b1131eea0cc1c47be4f572d964f28c682e143db2ad09c1e4cb07a3f'
PIN = HERE/'source-registration.json'
DONORS = {
    'object/ui/shop/rad_QB.img': 'adaa6cafd0ce55d6105250428feef60e0c0ee9a1d0a4f124d215dd55904a93d4',
    'object/ui/shop/rad_TangB.img': '78d96d8ab50de8a59d002b798a4d16c6b5ec7e8c84447e9972c4cefa00f4ef56',
}


def need(condition, message):
    if not condition:
        raise ValueError(message)


def code_nodes(node, parent=''):
    scope = parent + '.' + node['name'].decode('ascii') if parent else node['name'].decode('ascii')
    yield scope, node
    for value in node['consts']:
        if isinstance(value, dict) and value.get('inertCodeNode'):
            yield from code_nodes(value, scope)


def instructions(node):
    code, cursor = node['bytecode'], 0
    while cursor < len(code):
        start, op = cursor, code[cursor]
        cursor += 1
        arg = None
        if op >= 90:
            need(cursor + 2 <= len(code), 'Truncated inert instruction')
            arg = int.from_bytes(code[cursor:cursor+2], 'little')
            cursor += 2
        if op == 100:
            arg = node['consts'][arg]
            if isinstance(arg, dict) and arg.get('inertCodeNode'):
                arg = arg['name']
        elif op in (90, 97, 101, 116):
            arg = node['names'][arg]
        yield start, (op, arg)


def literals(node):
    def value(item):
        if item['type'] in ('tuple', 'list'):
            return [value(child) for child in item['values']]
        return item.get('text', item.get('value'))

    return {entry['name']: value(entry['literalValue']) for entry in CONST['literal_assignments'](node)}


def route(raw):
    root, _ = CONST['decode'](raw)
    shop = '?.UI_children_shop'
    nodes = dict(code_nodes(root))
    own = nodes[shop+'.children.useVNetRad']
    template = literals(own)
    need(template['rect'] == [438, 0, *SIZE] and template['bkimage'] == TARGET and template['groupstop'] == 3,
         'The VNet native widget or its registered path changed')
    parent = nodes[shop+'.children']
    inherited = [op for offset, op in instructions(parent) if 204 <= offset <= 223]
    need(inherited == [(100,b'useVNetRad'), (101,b'useQBRad'), (102,1), (100,b'useVNetRad'),
                        (132,0), (131,0), (89,None), (90,b'useVNetRad')],
         'The VNet tab no longer inherits the QBRad template')
    init = nodes[shop+'.OnInit']
    rows = dict(instructions(init))
    gates = {192: (116,b'loginType'), 195: (100,1), 198: (106,2), 201: (112,10),
             205: (116,b'loginType'), 208: (100,2), 211: (106,2), 214: (111,23),
             218: (100,b'VNet'), 221: (97,b'curMoneyType'),
             224: (116,b'Win_ShowWidget'), 227: (100,b'UI.shop.useQBRad'), 230: (116,b'False'),
             247: (116,b'Win_ShowWidget'), 250: (100,b'UI.shop.useVNetRad'), 253: (116,b'False'),
             392: (116,b'Win_SelectSelf'), 395: (100,b'UI.shop.useVNetRad'),
             402: (116,b'Win_SetCheck'), 405: (100,b'UI.shop.useVNetRad'), 408: (100,1)}
    need(all(rows[offset] == instruction for offset,instruction in gates.items()),
         'The native VNet visibility/select/check branch changed')
    return {'widgetScope': shop+'.children.useVNetRad', 'nativePath': TARGET, 'drawRectPx': template['rect'],
            'baseWidgetScope': shop+'.children.useQBRad', 'enabledByLoginType': [1, 2],
            'ordinaryLoginHidesTab': True, 'selectedAndCheckedByInit': True,
            'visibilityBranchSha256': M['hash_bytes'](init['bytecode'][192:260]),
            'selectionBranchSha256': M['hash_bytes'](init['bytecode'][379:418]),
            'inheritanceWindowSha256': M['hash_bytes'](parent['bytecode'][204:226])}


def indexed_paths(index, size):
    paths = {x['path'].replace('\\', '/').lower(): x for x in READER.parse_index(index, size)['entries']}
    need(TARGET.lower() not in paths, 'An indexed resource already occupies the missing VNet path')
    return paths


def capture():
    with ZipFile(ARCHIVE) as z:
        scope = route(z.read(PREFIX+'res/uiRes/uiShop.pyc'))
        index = z.read(PREFIX+'data/object.idx')
        package = z.read(PREFIX+'data/object.pkg')
        entries = indexed_paths(index, len(package))
        need(PREFIX.lower()+TARGET.lower() not in {name.lower() for name in z.namelist()},
             'The fixed archive already contains a standalone VNet sprite')
        templates = []
        for name, project_sha in DONORS.items():
            raw, _ = READER.unpack_resource(package, entries[name.lower()])
            info, _ = CODEC['inspect_native'](raw, metadata_only=True)
            frames = [(f['width'],f['height'],f['frameOffset'],f['pixelMode'],f['unknownImageHeaderWord'])
                      for f in info['frames']]
            need((info['version'], info['directions'], info['declaredCanvas'], info['trailingByteLength'])
                 == (65537,1,[92,30],0) and frames == [(92,30,[0,0],8,368)]*2,
                 f'The exact packed radio state template changed: {name}')
            templates.append({'nativePath': name, 'fixedSha256': M['hash_bytes'](raw), 'authoredSha256': project_sha})
    return {'schemaVersion': 1, **scope, 'fixedFileAbsent': True, 'templates': templates,
            'outputFraming': {'version': 65537, 'directions': 1, 'frames': 2, 'pixelMode': 8,
                              'frameOffset': [0,0], 'rowStrideBytes': SIZE[0]*4},
            'paintInputs': [M['evidence'](path) for path in PAINTS],
            'lettering': {'caption': CAPTION, 'font': 'Microsoft YaHei', 'fontFileSha256': FONT_SHA}}


def draw_frames(source):
    need(M['hash_bytes'](FONT.read_bytes()) == source['lettering']['fontFileSha256'],
         'The project typography raster input differs')
    font = ImageFont.truetype(str(FONT), 52)
    frames = []
    for item in source['paintInputs']:
        with Image.open(M['checked'](item)) as original:
            tab = original.convert('RGBa').resize((SIZE[0]*4, SIZE[1]*4), Image.Resampling.LANCZOS).convert('RGBA')
        txt = ImageDraw.Draw(tab)
        box = txt.textbbox((0,0), CAPTION, font=font, stroke_width=3)
        x = (tab.width-(box[2]-box[0]))//2-box[0]
        y = (tab.height-(box[3]-box[1]))//2-box[1]
        txt.text((x,y), CAPTION, font=font, fill='#fff7de', stroke_width=3, stroke_fill='#254337')
        frames.append(tab.convert('RGBa').resize(SIZE, Image.Resampling.LANCZOS).convert('RGBA'))
    return frames


def build_sprite(frames):
    width, height = SIZE
    container = b'QQF\x1aDIMG' + struct.pack('<8I',65537,24,2,1,0,0,width,height)
    for frame in frames:
        container += struct.pack('<IiiIIII',0,0,0,8,width,height,width*4) + CODEC['encode_pixels'](frame,8)
    info, _ = CODEC['inspect_native'](container, metadata_only=True)
    need(info['strictDeclaredStructureAccepted'] and info['declaredCanvas'] == list(SIZE) and info['frameCount'] == 2,
         'The new VNet resource does not conform to the native UI radio bank')
    for row, intended in zip(info['frames'], frames, strict=True):
        decoded = CODEC['decode_native_frame'](container,row)
        need(decoded.tobytes() == intended.tobytes() and decoded.getchannel('A').getextrema() == (0,255),
             'A VNet state lost its pixels or transparent corners')
    need(frames[0].tobytes() != frames[1].tobytes(), 'The radio visual states are indistinguishable')
    return container


def deliver(source, check, render):
    files = [HERE/'normal.png', HERE/'selected.png']
    if render:
        for path, picture in zip(files, draw_frames(source), strict=True):
            M['persist_png'](path,picture,check)
    frames = []
    for path in files:
        with Image.open(path) as picture:
            need(picture.mode == 'RGBA' and picture.size == SIZE, 'The project tab artwork geometry differs')
            frames.append(picture.copy())
    raw = build_sprite(frames)
    native = M['persist'](HERE/Path(TARGET).name,raw,check)
    contact = Image.new('RGBA',(630,114),'#29483c')
    draw = ImageDraw.Draw(contact)
    for index,picture in enumerate(frames):
        offset = index*315
        contact.alpha_composite(picture,(offset+12,7))
        contact.alpha_composite(picture.resize((285,69),Image.Resampling.NEAREST),(offset+12,34))
        draw.text((offset+117,12), ('NORMAL','SELECTED')[index], fill='#e9e1c4')
    preview = M['persist_png'](HERE/'native-contact.png',contact,check)
    M['persist_json'](HERE/'manifest.json', {'schemaVersion': 1, 'sourceRegistration': M['evidence'](PIN),
                     'images': [{'nativePath': TARGET, 'storage': 'loose', **native,
                                 'frameCount': 2, 'sizePx': list(SIZE), 'pixelMode': 8}],
                     'originalArtStates': [M['evidence'](p) for p in files], 'review': preview,
                     'nativeRuntimeVerified': False,'userVisualAccepted': False},check)
    return raw


def update_target(path, candidate, mode):
    need(not path.is_symlink(), 'The VNet sprite path is redirected')
    if path.exists():
        need(path.is_file() and path.read_bytes() == candidate, 'An unrelated file occupies the VNet path')
        if mode == 'restore':
            path.unlink()
            return True
    elif mode == 'apply':
        with NamedTemporaryFile(prefix='.linghu-',suffix='.img',dir=path.parent,delete=False) as staged:
            tmp = Path(staged.name)
            staged.write(candidate)
            staged.flush()
            os.fsync(staged.fileno())
        try:
            os.link(tmp,path)
        finally:
            tmp.unlink()
        need(path.read_bytes() == candidate,'VNet installation readback differs')
        return True
    return False


def fixture(candidate):
    with TemporaryDirectory(prefix='linghu-vnet-radio-') as folder:
        target = Path(folder)/Path(TARGET).name
        need([update_target(target,candidate,mode) for mode in ('apply','apply','restore','restore')]
             == [True,False,True,False] and not target.exists(), 'The VNet exact lifecycle fixture failed')
        old = b'Not the original fixture sprite'
        target.write_bytes(old)
        try:
            update_target(target,candidate,'apply')
        except ValueError:
            need(target.read_bytes() == old,'Unexpected file changed')
        else:
            raise ValueError('The VNet fixture overwrote an unrelated file')
    return {'applied': True, 'repeatIdempotent': True, 'restoredOriginalAbsence': True, 'unrelatedFileRetained': True}


def operate(root, source, candidate, mode):
    root = root.resolve(strict=True)
    need(M['hash_bytes']((root/'Client.exe').read_bytes()) == READ['EXE_SHA'], 'The client game executable changed')
    scope = route((root/'res/uiRes/uiShop.pyc').read_bytes())
    need(all(source[key] == value for key,value in scope.items()), 'The active native shop routing changed')
    bank = (root/'data/object.pkg').read_bytes()
    index = indexed_paths((root/'data/object.idx').read_bytes(), len(bank))
    for name, expected in DONORS.items():
        original, _ = READER.unpack_resource(bank,index[name.lower()])
        need(M['hash_bytes'](original) == expected and not (root/name).exists(),
             'The original sibling currency tab is missing or shadowed')
    target = root/TARGET
    need(target.parent.resolve(strict=True) == target.parent, 'The native shop directory is redirected')
    changed = update_target(target,candidate,mode)
    return {'nativePath': TARGET,'authoredSha256': M['hash_bytes'](candidate),
            'installed': target.exists(),'changed': changed,'nativeRuntimeVerified': False}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--capture',action='store_true')
    cli.add_argument('--render',action='store_true')
    cli.add_argument('--check',action='store_true')
    cli.add_argument('--verify-source',action='store_true')
    cli.add_argument('--fixture',action='store_true')
    cli.add_argument('--client-root',type=Path)
    modes = cli.add_mutually_exclusive_group()
    modes.add_argument('--apply',action='store_const',const='apply',dest='mode')
    modes.add_argument('--restore',action='store_const',const='restore',dest='mode')
    args = cli.parse_args()
    if args.mode and args.client_root is None:
        cli.error('A client action requires --client-root')
    if args.capture or args.verify_source:
        M['persist_json'](PIN,capture(),args.verify_source)
    source = M['load'](PIN)
    raw = deliver(source,args.check,args.render)
    if args.fixture:
        M['persist_json'](HERE/'fixture-receipt.json',fixture(raw),args.check)
    if args.client_root:
        print(json.dumps(operate(args.client_root,source,raw,args.mode or 'verify'),ensure_ascii=False))
    else:
        print('Verified original 95x23 VNet currency tab and two RGBA DIMG states.')


if __name__ == '__main__':
    main()
