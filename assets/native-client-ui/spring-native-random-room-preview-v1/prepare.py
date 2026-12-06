"""Export the random map selection card from installed original map and mode art."""

import argparse
import json
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile

from PIL import Image, ImageChops, ImageOps


HERE = Path(__file__).resolve().parent
CATEGORY = runpy.run_path(str(HERE.with_name('spring-native-map-mode-select-v1') / 'prepare.py'))
TUTORIAL = runpy.run_path(str(HERE.with_name('spring-tutorial-map-previews-v1') / 'prepare.py'))
ROOT, SOURCE = TUTORIAL['ROOT'], TUTORIAL['ARCHIVE']
PREFIX, ARCHIVE_SHA = TUTORIAL['ARCHIVE_PREFIX'], TUTORIAL['ARCHIVE_SHA']
sha, emit, record = TUTORIAL['sha'], TUTORIAL['output'], TUTORIAL['record']
json_bytes, png_bytes, codec = TUTORIAL['as_json'], TUTORIAL['as_png'], TUTORIAL['codec']
CATALOG = ROOT / 'references/qqtang-map-data/catalog.json'
PARSE_CATALOG = runpy.run_path(str(ROOT / 'scripts/export-reference-map-data.py'))['parse_catalog_text']
ROOM = HERE.with_name('spring-native-authored-map-previews-v2') / 'manifest.json'
SLOTS = ('town13_8', 'snow12_8', 'field18_8', 'mine21_8')
NATIVE = 'map/rand.img'
SOURCE_MAP_DESC = 'map/mapDesc.py'
SIZE = (150, 125)
MANIFEST = HERE / 'manifest.json'


def layout(source_dir, panel_table):
    image = Image.new('RGBA', SIZE, '#776840')
    source_rows = {Path(row['nativePath']).stem: row for row in panel_table['items']}
    mosaic = []
    for index, stem in enumerate(SLOTS):
        selected = source_rows[stem]
        proof, = selected['frames']
        original = ROOT / proof['file']
        if record(original)['sha256'] != proof['sha256']:
            raise ValueError('An original terrain thumbnail changed')
        if source_dir and sha((source_dir / selected['nativePath']).read_bytes()) != selected['sha256']:
            raise ValueError('An original terrain thumbnail is missing from the specified client')
        x, y = (0, 76)[index % 2], (0, 63)[index // 2]
        with Image.open(original) as landscape:
            panel = ImageOps.fit(landscape.convert('RGBA'), (74, 62), Image.Resampling.LANCZOS)
        panel.alpha_composite(Image.new('RGBA', panel.size, (19, 50, 45, 86)))
        image.alpha_composite(panel, (x, y))
        mosaic.append({'file': proof['file'], 'sha256': proof['sha256'], 'liveNativePath': selected['nativePath'],
                       'placedXYWH': [x, y, 74, 62]})
    dice, dice_input = CATEGORY['source_art']()['rand']
    dice.thumbnail((80, 80), Image.Resampling.LANCZOS)
    position = ((SIZE[0] - dice.width) // 2, (SIZE[1] - dice.height) // 2)
    image.alpha_composite(dice, position)
    return image, {'panels': mosaic, 'panelManifest': record(ROOM), 'diceArt': dice_input,
                   'diceXYWH': [*position, *dice.size],
                   'operation': 'Trim, filter, center and composite existing original artwork; native encode and decode'}


def build(check, verify_client):
    with TUTORIAL['verified_archive'](SOURCE) as archive:
        registry = archive.read(PREFIX + SOURCE_MAP_DESC)
        archived = PARSE_CATALOG(registry.decode('gb18030'))['entries']
        retained = json.loads(CATALOG.read_bytes())
        if sha(registry) != retained['source']['sha256'] or archived != retained['entries']:
            raise ValueError('Fixed map catalog no longer matches the retained catalog')
        row, = [item for item in archived if item['family'] == 'rand' and item['selectableFlag'] == 1]
        if (row['id'], row['mapFileName'], row['previewFileName']) != (0, 'rand.map', 'rand.img'):
            raise ValueError('Random-mode selection no longer points to the expected art slot')
        if PREFIX + 'map/rand.map' in archive.namelist():
            raise ValueError('The fixed source no longer uses the geometry-free random card')
        source = archive.read(PREFIX + NATIVE)
    if verify_client:
        for name, expected in ((SOURCE_MAP_DESC, registry), (NATIVE, source)):
            if (verify_client / name).read_bytes() != expected:
                raise ValueError(f'Actual native resource differs before installation: {name}')
    metadata, _ = codec['inspect_native'](source, metadata_only=True)
    frame, = metadata['frames']
    if (metadata['version'], frame['pixelMode'], frame['pixelDataOffset'], frame['width'], frame['height'],
        frame['frameOffset']) != (65536, 3, 68, *SIZE, [0, 0]):
        raise ValueError('Random preview DIMG framing differs')
    art, provenance = layout(verify_client, json.loads(ROOM.read_bytes()))
    replacement, _, [(new_frame, decoded)] = codec['replace_frames'](source, {0: art})
    if replacement[:68] != source[:68] or len(replacement) != len(source) or decoded.size != SIZE:
        raise ValueError('Random preview DIMG changed dimension or header')
    differences = [limit for _, limit in ImageChops.difference(art, decoded).getextrema()]
    if max(differences[:3]) > 8 or differences[3] or decoded.getchannel('A').getextrema() != (255, 255):
        raise ValueError('Unexpected quantization or transparency in the random map card')
    source_entry = {'nativePath': NATIVE, 'sourceSha256': sha(source), 'sourceLoose': True, 'sourcePacked': False}
    image = emit(HERE / 'rand.png', png_bytes(decoded), check)
    patch = emit(HERE / NATIVE, replacement, check)
    proof = emit(HERE / 'source-contract.json', json_bytes({'schemaVersion': 1, 'sourceArchiveSha256': ARCHIVE_SHA,
        'selector': {'path': SOURCE_MAP_DESC, 'sha256': sha(registry), 'rowId': row['id'], 'mapFileInSource': False},
        'items': [{**source_entry, 'metadata': metadata}]}), check)
    data = {'schemaVersion': 1, 'purpose': 'Original random map thumbnail', 'sourceContract': proof,
            'items': [{**source_entry, **patch, 'derivedFrom': provenance, 'frames': [
                {**image, 'index': new_frame['index'], 'maxRgbaQuantizationError': differences}]}],
            'nativeRuntimeVerified': False, 'userVisualAccepted': False}
    emit(MANIFEST, json_bytes(data), check)
    return source, registry, patch


def fixture(source, registry, patch):
    with tempfile.TemporaryDirectory(prefix='linghu-random-preview-') as temp:
        client = Path(temp)
        (client / 'map').mkdir()
        inputs = {NATIVE: source, SOURCE_MAP_DESC: registry, 'Client.exe': TUTORIAL['STUB']}
        for name, payload in inputs.items():
            (client / name).write_bytes(payload)

        def apply(*flags):
            command = (sys.executable, '-B', str(TUTORIAL['INSTALLER']), '--client-root', str(client),
                       '--manifest', str(MANIFEST), *flags)
            result = subprocess.run(command, cwd=ROOT, check=True, capture_output=True, text=True, encoding='utf-8')
            return json.loads(result.stdout.splitlines()[-1])

        def matches(original):
            changes = {name: sha((client / name).read_bytes()) for name in inputs}
            expected = {name: sha(payload) for name, payload in inputs.items()}
            if not original:
                expected[NATIVE] = patch['sha256']
            return changes == expected and not (client / 'map/rand.map').exists()

        if apply()['verifiedFileCount'] != 1 or not apply('--apply').get('applied') or not matches(False):
            raise ValueError('Loose fixture did not install the exact artwork')
        if not apply('--apply').get('alreadyInstalled') or not matches(False):
            raise ValueError('Repeated loose fixture installation did not preserve bytes')
        if apply('--restore')['restoredFiles'] != 1 or not matches(True):
            raise ValueError('Fixture restoration differed from the pinned source')
        return {'schemaVersion': 1, 'manifest': record(MANIFEST), 'applyReapplyRestoreVerified': True,
                'sourceSha256': sha(source), 'installedSha256': patch['sha256'], 'selectorSha256': sha(registry),
                'mapGeometryWritten': False, 'nativeRuntimeVerified': False}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fixture', action='store_true')
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--verify-client', type=Path)
    args = parser.parse_args()
    assets = build(args.check, args.verify_client)
    if args.fixture:
        emit(HERE / 'fixture-receipt.json', json_bytes(fixture(*assets)), args.check)
    print('Verified one original random preview in the exact 150 x 125 loose window.')
