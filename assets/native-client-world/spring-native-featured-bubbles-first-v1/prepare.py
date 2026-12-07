"""Animate the first six original catalog bubble designs in their exact native DIMG windows."""

import argparse
from configparser import RawConfigParser
from dataclasses import dataclass
import json
from math import exp
from pathlib import Path
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageFilter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
IO = runpy.run_path(str(ROOT/'assets/maps/spring-native-tutorial-bun-completion-v1/standing/native_frame_codec.py'))
NATIVE, READER = IO['NATIVE'], IO['NATIVE']['reader']
SOURCE = ROOT/'.artifacts/reference-inputs/QQTang-Local-v1.3.4.zip'
CATALOG = ROOT/'references/qqtang-item-data/catalog.json'
SHOP = 'QQTang-Local/runtime/client-patched/config/Commodity.ini'
SHOP_SHA = '8a589a1251dd7a32fc32de08f1740ed7195f7945d281d062e91ab90b0d95964b'
PREFIX = 'QQTang-Local/runtime/client-patched/'
ICON_ART = ROOT/'assets/native-client-ui/bomb-extra-v1/painted-cells'
FRUIT_ART = ROOT/'assets/items/bubble-skins/fruit-dessert/icons'
INSTALLER = ROOT/'scripts/install-native-ui.py'


@dataclass(frozen=True)
class Bubble:
    item: int
    resource: int
    art: Path
    art_sha: str
    bank_sha: str
    repeats: tuple[int, ...]
    title: str

    @property
    def native_path(self):
        return f'object/bomb/bomb{self.resource}_stand.img'

    @property
    def icon_path(self):
        return f'res/uiRes/icon/bomb/bomb{self.resource}.img'


DISTINCT = (0, 1, 2, 3)
REPEAT = (0, 1, 0, 3)
BUBBLES = (
    Bubble(119, 3, ICON_ART/'class-000.png', '468875b3e1b1037078456707a0cc06318852c212349a12b635f69cb2dd365e5f',
           '3fc1b8bd2c3996871f8e442be9be8f04f153ffa1a30371b68876627bb8dbd1e3', DISTINCT, '星河蓝玉泡'),
    Bubble(153, 6, ICON_ART/'class-002.png', '44016d22491d5c94d44e6e74cb4b3713007a69bc532d81b0ecc11dfa40edb09e',
           '877918d77bf74a1a479d61efc8ac3f547b8af1ef08f3acf172257eecfa146a66', DISTINCT, '朱砂熔纹泡'),
    Bubble(154, 5, ICON_ART/'class-001.png', '2ef53d752a9dcdf1e9cc1da925996bbc48a08acf16587b118b16a10f35f186d6',
           'b935ae2a380050b2964371122b5a67712c2b1af927d4b651a41a308e640a4f0d', DISTINCT, '暖阳金漩泡'),
    Bubble(244, 7, ICON_ART/'class-003.png', 'dd54c4aebbf1297bfd3f700ff5de6099edb28bfa88753bde2e3fe53610760965',
           '7c89fd03991fe210d5f2cc24bd4891d8fad3f5e0719f82c84e5690bf9a6915e2', REPEAT, '桃霞星泡'),
    Bubble(256, 18, FRUIT_ART/'256-strawberry-cloud-bubble.png', '5c7aadc26e21dc84940a192bdf58439ca7fbc2940b79c7ddbe090398bd1fb34a',
           'f4b624a8c7f67d306d527eec687ad6f1deaa9066637f10ba4b6a0c9898170eb4', REPEAT, '草莓云泡'),
    Bubble(257, 19, FRUIT_ART/'257-watermelon-cloud-bubble.png', '6f66041bf12e285971f260713f12d68fbe1c0a467d841cf4ad505668e173e545',
           'ad68e489e0940df1c54cef0529ded28b488101881f401ae8fd505e5384c96cd4', REPEAT, '西瓜云泡'),
)


def source_banks():
    known = IO['read'](CATALOG)
    with ZipFile(SOURCE) as archive:
        exact_catalog = archive.read(known['sourceMember'])
        store = archive.read(SHOP)
        if IO['digest'](exact_catalog) != known['sourceMemberSha256'] or IO['digest'](store) != SHOP_SHA:
            raise ValueError('Fixed shop registry or restored item index differs')
        contents = json.loads(exact_catalog)
        shop = RawConfigParser(strict=False, interpolation=None)
        shop.read_string(store.decode('gb18030').replace('\r', '\n'))
        if shop.getint('public', 'version') != contents['commodity_config_version']:
            raise ValueError('Commodity version differs from the fixed original restoration index')
        catalog = {entry['item_id']: entry for entry in contents['items']}
        original_package = archive.read(PREFIX+'data/object.pkg')
        entries = {entry['path'].replace('\\', '/').casefold() for entry in
                   READER.parse_index(archive.read(PREFIX+'data/object.idx'), len(original_package))['entries']}
        data, rows = {}, []
        for rank, bubble in enumerate(BUBBLES, 118):
            name = f'COMMODITY.{rank}'
            commodity = shop[name]
            entry = catalog[bubble.item]
            if (commodity.getint('commodityid') != bubble.item or commodity.getint('commoditytype') != 769
                    or commodity.getint('itemcount') != 1 or commodity.getint('item.1.id') != bubble.item
                    or bubble.item not in entry['commodity_ids'] or entry['category'] != 'bomb'
                    or entry['resource_id'] != bubble.resource
                    or not {bubble.native_path, bubble.icon_path}.issubset(entry['installed_files'])
                    or bubble.native_path in entries):
                raise ValueError(f'Commodity {bubble.item} no longer resolves to the unshadowed loose bubble')
            raw = archive.read(PREFIX + bubble.native_path)
            if IO['digest'](raw) != bubble.bank_sha:
                raise ValueError(f'Fixed original native store bubble {bubble.item} changed')
            data[bubble.native_path] = raw
            rows.append({'commoditySection': name, 'commodityName': commodity['commodityname'],
                         'itemId': bubble.item, 'resourceId': bubble.resource, 'nativePath': bubble.native_path,
                         'inventoryPath': bubble.icon_path, 'appearanceName': bubble.title})
    return data, {'schemaVersion': 1, 'commodityArchiveMember': SHOP, 'commoditySha256': SHOP_SHA,
                  'sourceVersion': contents['commodity_config_version'], 'catalog': IO['record'](CATALOG),
                  'sourceCatalogArchiveMemberSha256': known['sourceMemberSha256'], 'items': rows}


def original_art(bubble):
    provenance = bubble.art.with_suffix('.png.provenance.json')
    evidence = IO['record'](bubble.art)
    if evidence['sha256'] != bubble.art_sha:
        raise ValueError(f'Project original appearance changed for {bubble.item}')
    img = IO['load_image'](bubble.art)
    alpha = img.getchannel('A').point(lambda value: max(0, min(255, round((value-22)*255/226))))
    box = alpha.getbbox()
    if box is None or min(*box[:2], img.width-box[2], img.height-box[3]) < 1:
        raise ValueError(f'Project original appearance is cut or blank for {bubble.item}')
    img.putalpha(alpha)
    return img.crop(box), {**evidence, 'provenance': IO['record'](provenance), 'cropLTRB': list(box)}


def shadow(size, width, height):
    scale = 4
    mask = Image.new('L', (size[0]*scale, size[1]*scale))
    w, h = size
    x = (w-width)*scale//2
    ImageDraw.Draw(mask).ellipse((x, (h-height)*scale, x+width*scale-1, h*scale-1), fill=106)
    alpha = mask.filter(ImageFilter.GaussianBlur(1.35)).resize(size, Image.Resampling.LANCZOS)
    art = Image.new('RGBA', size, '#273c39')
    art.putalpha(alpha)
    return art


def move_glint(image, phase):
    if phase == 0:
        return image
    width, height = image.size
    center = ((.30,.27),(.60,.25),(.62,.34),(.38,.24))[phase]
    amount = (0, .12, .17, .10)[phase]
    pixels = image.load()
    for y in range(height):
        for x in range(width):
            r,g,b,a = pixels[x,y]
            if a:
                weight = amount * exp(-((x/width-center[0])/.19)**2-((y/height-center[1])/.14)**2)
                lit = tuple(round(v+(255-v)*weight) for v in (r,g,b))
                pixels[x,y] = (*lit,a)
    return image


def render(bubble, own, source, phase):
    body = IO['alpha'](source, 180)['bounds']
    visible = IO['alpha'](source, 8)['bounds']
    x,y,right,bottom = body
    # The stock frame contains a separate ground shadow. Reconstruct a soft ellipse independently.
    remaining = visible[3] - bottom
    rendered = shadow(source.size, max(16, round(source.width*.89)), max(8, remaining+4))
    # The native idle is a deliberate squash and stretch, so use the measured body width and height per phase.
    scaled = own.convert('RGBa').resize((right-x, bottom-y), Image.Resampling.LANCZOS).convert('RGBA')
    rendered.alpha_composite(move_glint(scaled, phase), (x,y))
    return rendered, {'sourceBodyAlpha180Bounds': body, 'sourceVisibleAlpha8Bounds': visible,
                      'ownedBodyWindowLTRB': body, 'glintPhase': phase, 'itemId': bubble.item}


def aliases(images):
    seen = {}
    return tuple(seen.setdefault((image.size,image.tobytes()), i) for i,image in enumerate(images))


def preview(frames):
    board = Image.new('RGBA', (416, 696), '#293f3a')
    draw = ImageDraw.Draw(board)
    for row, (bubble, decoded) in enumerate(frames):
        draw.text((8,row*116+5), f'{bubble.item}  bomb{bubble.resource}', fill='#f8e8bd')
        for i, (slot, image) in enumerate(decoded):
            visible = image.resize((image.width*2, image.height*2), Image.Resampling.NEAREST)
            dx, dy = slot['frameOffset']
            board.alpha_composite(visible, (i*104+4+dx*2, row*116+4+dy*2))
    return board


def build(check):
    originals, route = source_banks()
    resources, contracts, graphics = [], [], []
    for bubble in BUBBLES:
        native_path = bubble.native_path
        stock = originals[native_path]
        metadata, _ = NATIVE['inspect_native'](stock, metadata_only=True)
        frames = metadata['frames']
        old = [NATIVE['decode_native_frame'](stock,row) for row in frames]
        if (metadata['directions'], metadata['strictDeclaredStructureAccepted'], metadata['trailingByteLength']) != (1, True, 0) or aliases(old) != bubble.repeats:
            raise ValueError(f'Unexpected native DIMG order or shape for {native_path}')
        own, record = original_art(bubble)
        projected = {}
        for i, first in enumerate(bubble.repeats):
            projected[i] = render(bubble,own,old[i],i) if first == i else projected[first]
        candidate, new, rendered = NATIVE['replace_frames'](stock,{i: frame[0] for i,frame in projected.items()})
        if IO['framing'](stock, frames) != IO['framing'](candidate, new['frames']) or aliases([im for _,im in rendered]) != bubble.repeats:
            raise ValueError(f'Native container, frame geometry or exact aliases changed for {native_path}')
        frames_read = []
        for slot, image in rendered:
            i = slot['index']
            visible = IO['alpha'](image,8)
            original_visible = IO['alpha'](old[i],8)
            if (visible['bounds'] is None or max(abs(a-b) for a,b in zip(visible['bounds'],original_visible['bounds'],strict=True)) > 4
                    or abs(visible['visiblePixels']/original_visible['visiblePixels'] - 1) > .25):
                raise ValueError(f'Game-scale mask differs from native body envelope for {native_path} frame {i}: {visible}')
            frames_read.append({**IO['png_write'](HERE/str(bubble.item)/f'{i:02}.png', image, check),
                                'index': i, 'nativeOffsetXY': slot['frameOffset'], 'nativeFrameWH': list(image.size),
                                'exactFrameAlias': bubble.repeats[i], 'decodedAlpha': IO['measure'](image), **projected[i][1]})
        common = {'nativePath': native_path, 'sourcePacked': False, 'sourceLoose': True, 'sourceSha256': bubble.bank_sha}
        resources.append({**common, **IO['write'](HERE/str(bubble.item)/Path(native_path).name, candidate, check),
                          'itemId': bubble.item, 'ownAppearance': record, 'frames': frames_read})
        contracts.append({**common, 'metadata': metadata})
        graphics.append((bubble, rendered))
    manifest = HERE/'overlay/manifest.json'
    data = {'schemaVersion': 1, 'sourceArchiveSha256': READER.ARCHIVE_SHA256, 'items': contracts}
    result = IO['json_write'](manifest, {'schemaVersion': 1, 'purpose': __doc__,
        'sourceContract': IO['json_write'](manifest.parent/'source-contract.json', data, check),
        'catalogRoute': IO['json_write'](HERE/'routing-evidence.json', route, check),
        'contact': IO['png_write'](HERE/'native-contact.png', preview(graphics), check),
        'artSource': 'existing original shop artwork, registered to timed native windows', 'newImageGeneration': False,
        'items': resources, 'nativeRuntimeVerified': False, 'userVisualAccepted': False}, check)
    return manifest, result, originals


def fixture(manifest, record, originals, check):
    with TemporaryDirectory(prefix='linghu-featured-bubbles-') as directory:
        client = Path(directory)
        program = client/'Client.exe'
        sentinel = b'Loose bubble fixture. Never executed.'
        program.write_bytes(sentinel)
        for path, raw in originals.items():
            out = client/path
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(raw)

        def install(*flags):
            run = subprocess.run([sys.executable,'-B',str(INSTALLER),'--client-root',str(client),
                                  '--manifest',str(manifest),*flags],cwd=ROOT,check=True,capture_output=True,encoding='utf-8')
            return json.loads(run.stdout.splitlines()[-1])

        before = install()
        applied = install('--apply')
        actual = {path:IO['digest']((client/path).read_bytes()) for path in originals}
        expected = {item['nativePath']:item['sha256'] for item in IO['read'](manifest)['items']}
        repeated = install('--apply')
        restored = install('--restore')
        if (before['patchedLooseResources'] != len(originals) or before['patchedPackedResources'] != 0
                or not applied['applied'] or expected != actual or not repeated.get('alreadyInstalled')
                or restored['restoredFiles'] != len(originals) or program.read_bytes() != sentinel
                or any((client/path).read_bytes() != raw for path,raw in originals.items())):
            raise ValueError('Isolated native bubble install and exact restoration did not round-trip')
    IO['json_write'](manifest.parent/'fixture-receipt.json', {'schemaVersion': 1, 'manifest': record,
        'installedSha256ByPath': actual, 'preflightApplyIdempotencyAndRestorationVerified': True,
        'nativeRuntimeVerified': False, 'userVisualAccepted': False}, check)


def verify_baseline(client, originals):
    package = (client/'data/object.pkg').stat().st_size
    index = (client/'data/object.idx').read_bytes()
    packed = {record['path'].replace('\\','/').casefold() for record in READER.parse_index(index,package)['entries']}
    if IO['digest']((client/'config/Commodity.ini').read_bytes()) != SHOP_SHA:
        raise ValueError('Assembled fixture does not carry the pinned store registration')
    for path, raw in originals.items():
        if path in packed or (client/path).read_bytes() != raw:
            raise ValueError(f'Assembled fixture has existing art or a shadowing bank at {path}')


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('--check', action='store_true')
    args.add_argument('--fixture', action='store_true')
    args.add_argument('--verify-baseline', type=Path)
    flags = args.parse_args()
    manifest, record, originals = build(flags.check)
    if flags.verify_baseline:
        verify_baseline(flags.verify_baseline, originals)
    if flags.fixture:
        fixture(manifest, record, originals, flags.check)
    print('Verified six original shop bubble animations, 24 native frames.')


if __name__ == '__main__':
    main()
