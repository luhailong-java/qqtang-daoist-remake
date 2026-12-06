"""Encode the original PvE chapter cards in the pinned loose DIMG slots."""

import argparse
from collections import defaultdict
import json
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile

from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageOps


HERE = Path(__file__).resolve().parent
COMMON = runpy.run_path(str(HERE.parent / 'spring-tutorial-map-previews-v1/prepare.py'))
ROOT, ARCHIVE, ARCHIVE_PREFIX, ARCHIVE_SHA = (COMMON[key] for key in ('ROOT', 'ARCHIVE', 'ARCHIVE_PREFIX', 'ARCHIVE_SHA'))
sha, record, output, as_json, as_png, codec = (COMMON[key] for key in ('sha', 'record', 'output', 'as_json', 'as_png', 'codec'))
PARSE_CATALOG = runpy.run_path(str(ROOT / 'scripts/export-reference-map-data.py'))['parse_catalog_text']
CATALOG = ROOT / 'references/qqtang-map-data/catalog.json'
MAP_DESC = 'map/mapDesc.py'
MANIFEST = HERE / 'manifest.json'
BOOK = HERE / 'crop-layout.json'
LABELS = (
    'Jade Spell Orchard', 'Moon Talisman Court', 'Bronze Clockwork Courtyard', 'Sootscale Dragon Pass',
    'Maze of the Cypress Spirits', 'Sun Dune Trail', 'Underworld Springs', 'Gale Harbor',
    'Midnight-Sun Grassland', 'Whirlwind Gorge', 'Sentinel Foothills', 'Winter Pinnacle',
)
WIDTH = 150
HEIGHTS = (130, 130, 130, 130, 130, 130, 130, 126, 126, 125, 126, 125)
NAMES = tuple(f'pve{index}.img' for index in range(1, 13))


def verify_inputs(catalog_input, archive):
    native = archive.read(ARCHIVE_PREFIX + MAP_DESC)
    if sha(native) != catalog_input['source']['sha256']:
        raise ValueError('Native catalog differs from the retained source')
    entries = PARSE_CATALOG(native.decode('gb18030'))['entries']
    select_pve = lambda rows: [row for row in rows if row['family'] == 'pve' and row['selectableFlag'] == 1]
    selected = select_pve(entries)
    if selected != select_pve(catalog_input['entries']) or [row['id'] for row in selected] != list(range(1601, 1651)):
        raise ValueError('Selectable chapter list differs from the retained catalog')
    groups = defaultdict(list)
    for row in selected:
        name = row['mapFileName']
        local_map = COMMON['MAP_SOURCE'] / Path(name).with_suffix('.json')
        original = archive.read(ARCHIVE_PREFIX + 'map/' + name)
        evidence = json.loads(local_map.read_bytes())['source']
        if sha(original) != evidence['sha256']:
            raise ValueError(f'Chapter map source differs: {name}')
        groups[row['previewFileName']].append({'id': row['id'], 'catalogName': row['name'],
            'nativePath': 'map/' + name, 'sourceSha256': evidence['sha256'], 'retainedGeometry': record(local_map)})
    if set(groups) != set(NAMES):
        raise ValueError('Expected the same twelve loose chapter labels')
    return groups, sha(native)


def input_record(image, file):
    receipt = file.with_suffix('.png.generation.json')
    settings = json.loads(receipt.read_bytes())
    if (settings['sha256'] != record(file)['sha256'] or settings['file'] != file.relative_to(ROOT).as_posix()
            or settings['route'] != 'builtin' or [settings['width'], settings['height']] != list(image.size)):
        raise ValueError('The master differs from its generation receipt')
    for entry in (settings['prompt'], *settings['references']):
        if record(ROOT / entry['file']) != {'file': entry['file'], 'sha256': entry['sha256']}:
            raise ValueError('The recorded generation input no longer matches the project file')
    return {**record(file), 'generation': record(receipt), 'width': image.width, 'height': image.height}


def contact(images):
    board = Image.new('RGB', (660, 506), '#f0e7d5')
    labels = ImageDraw.Draw(board)
    font = ImageFont.load_default(size=11)
    for index, image in enumerate(images):
        x, y = 12 + 162 * (index % 4), 10 + 165 * (index // 4)
        name = 'Clockwork Courtyard' if index == 2 else LABELS[index]
        labels.text((x, y), f'{index + 1:02d}  {name}', fill='#21483b', font=font)
        board.paste(image.convert('RGB'), (x, y + 20))
    return board


def build(archive_path, check):
    layout = json.loads(BOOK.read_bytes())
    if len(layout['masters']) != 3:
        raise ValueError('Expected three four-panel art masters')
    items, sources, pictures = [], [], []
    with COMMON['verified_archive'](archive_path) as archive:
        chapters, map_desc_digest = verify_inputs(json.loads(CATALOG.read_bytes()), archive)
        for entry in layout['masters']:
            if len(entry['panels']) != 4:
                raise ValueError('Expected four reviewed crops on each master')
            master_file = HERE / entry['file']
            with Image.open(master_file) as image:
                master = input_record(image, master_file)
                if image.convert('RGBA').getchannel('A').getextrema() != (255, 255):
                    raise ValueError('Chapter art requires a fully opaque master')
                for panel in entry['panels']:
                    index = len(items)
                    name = NAMES[index]
                    if panel['nativeName'] != name:
                        raise ValueError('Chapter master ordering no longer matches the map previews')
                    native = 'map/' + name
                    original = archive.read(ARCHIVE_PREFIX + native)
                    metadata, _ = codec['inspect_native'](original, metadata_only=True)
                    source_frame, = metadata['frames']
                    frame_size = (WIDTH, HEIGHTS[index])
                    version, mode = (65536, 3) if index < 7 else (65537, 8)
                    if (source_frame['width'], source_frame['height']) != frame_size or (
                        metadata['version'], metadata['directions'], metadata['trailingByteLength'], source_frame['pixelMode'],
                        source_frame['pixelDataOffset'], source_frame['frameOffset'], source_frame['empty']
                    ) != (version, 1, 0, mode, 68, [0, 0], False):
                        raise ValueError(f'Native source geometry differs: {native}')
                    if codec['decode_native_frame'](original, source_frame).getchannel('A').getextrema() != (255, 255):
                        raise ValueError(f'Expected fully opaque native source: {native}')
                    x0, y0, x1, y1 = panel['sourceCropLTRB']
                    if not (0 <= x0 < x1 <= image.width and 0 <= y0 < y1 <= image.height):
                        raise ValueError(f'Crop leaves the art board: {native}')
                    source_crop = image.crop((x0, y0, x1, y1)).convert('RGB')
                    picture = ImageOps.fit(source_crop, frame_size, Image.Resampling.LANCZOS).convert('RGBA')
                    encoded, _, [(new_frame, decoded)] = codec['replace_frames'](original, {0: picture})
                    if encoded[:68] != original[:68] or len(encoded) != len(original) or decoded.size != frame_size:
                        raise ValueError(f'Native frame envelope changed: {native}')
                    error = [limit for _, limit in ImageChops.difference(decoded, picture).getextrema()]
                    if error[3] or max(error[:3]) > (8 if mode == 3 else 0):
                        raise ValueError(f'Native decoding exceeds its pixel quantization allowance: {native}')
                    slug = Path(name).stem
                    preview = output(HERE / 'decoded' / f'{slug}.png', as_png(decoded), check)
                    evidence = {'nativePath': native, 'sourceSha256': sha(original), 'sourceLoose': True, 'sourcePacked': False}
                    patch = output(HERE / 'patch' / native, encoded, check)
                    pictures.append(decoded)
                    derivation = {'derivedFrom': master, 'sourceCropLTRB': panel['sourceCropLTRB'],
                        'operation': 'Crop, crop-to-fit Lanczos resize, encode in source DIMG format, decode to PNG'}
                    frame = {**preview, 'index': 0, 'width': WIDTH, 'height': frame_size[1], 'pixelMode': mode,
                        'frameOffset': new_frame['frameOffset'], 'decodedRgbaSha256': sha(decoded.tobytes()),
                        'maxRgbaQuantizationError': error, **derivation}
                    items.append({**evidence, **patch, 'purpose': LABELS[index], 'chapters': chapters[name], 'frames': [frame]})
                    sources.append({**evidence, 'sourceArchiveMember': ARCHIVE_PREFIX + native, 'metadata': metadata,
                                    'prefixByteCount': 68, 'nonPixelPrefixSha256': sha(original[:68])})
    if len({item['frames'][0]['decodedRgbaSha256'] for item in items}) != len(NAMES):
        raise ValueError('Expected distinct original pictures for all twelve chapter groups')
    board = output(HERE / 'native-contact.png', as_png(contact(pictures)), check)
    contract = output(HERE / 'source-contract.json', as_json({'schemaVersion': 1, 'sourceArchiveSha256': ARCHIVE_SHA,
                      'nativeCatalog': {'nativePath': MAP_DESC, 'sha256': map_desc_digest, 'retainedCatalog': record(CATALOG)},
                      'items': sources}), check)
    result = {'schemaVersion': 1, 'purpose': 'Twelve original Spring PvE preview cards', 'sourceContract': contract,
              'cropLayout': record(BOOK), 'contactSheet': {**board, 'derivedFrom': [entry['frames'][0]['file'] for entry in items]},
              'selectableChapterCount': 50, 'items': items, 'nativeRuntimeVerified': False, 'userVisualAccepted': False}
    output(MANIFEST, as_json(result), check)
    return result


def fixture_test(result, archive_path, date):
    with tempfile.TemporaryDirectory(prefix='pve-picker-fixture-', dir=COMMON['BATCH_ROOT']) as folder:
        fixture = Path(folder)
        (fixture / 'map').mkdir()
        (fixture / 'Client.exe').write_bytes(COMMON['STUB'])
        names = {MAP_DESC}
        for entry in result['items']:
            names.add(entry['nativePath'])
            names.update(row['nativePath'] for row in entry['chapters'])
        with COMMON['verified_archive'](archive_path) as archive:
            for name in sorted(names):
                (fixture / name).write_bytes(archive.read(ARCHIVE_PREFIX + name))

        def snapshot():
            return {path.relative_to(fixture).as_posix(): sha(path.read_bytes())
                    for path in sorted(fixture.rglob('*')) if path.is_file()}

        def install(*flags):
            process = subprocess.run([sys.executable, '-B', str(COMMON['INSTALLER']), '--client-root', str(fixture),
                                      '--manifest', str(MANIFEST), *flags], cwd=ROOT, check=True,
                                     text=True, encoding='utf-8', capture_output=True)
            return json.loads(process.stdout.splitlines()[-1])

        before = snapshot()
        expected = {**before, **{item['nativePath']: item['sha256'] for item in result['items']}}
        if install()['verifiedFileCount'] != len(NAMES):
            raise ValueError('Loose fixture preflight verified an unexpected number of files')
        installation = install('--apply')
        if not installation.get('applied') or installation['patchedPackedResources'] != 0 or snapshot() != expected:
            raise ValueError('Loose fixture did not install the exact chapter art')
        if not install('--apply').get('alreadyInstalled') or snapshot() != expected:
            raise ValueError('Repeated loose fixture installation modified bytes')
        after = install('--restore')
        if after['restoredFiles'] != len(NAMES) or snapshot() != before:
            raise ValueError('Loose fixture did not restore the exact source')
        return {'schemaVersion': 1, 'verifiedOn': date, 'manifest': record(MANIFEST), 'sourceProgramsExecuted': False,
                'applyReapplyAndRestoreVerified': True, 'protectedChapterMaps': 50, 'nativeRuntimeVerified': False,
                'before': before, 'applied': expected, 'restored': snapshot()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--archive', type=Path, default=ARCHIVE)
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--verified-on')
    args = parser.parse_args()
    if args.fixture and not args.verified_on:
        parser.error('--fixture requires --verified-on')
    result = build(args.archive, args.check)
    if args.fixture:
        output(HERE / 'fixture-receipt.json', as_json(fixture_test(result, args.archive, args.verified_on)), args.check)
    print('Verified twelve unique opaque native chapter cards for fifty selectable chapters.')


if __name__ == '__main__':
    main()
