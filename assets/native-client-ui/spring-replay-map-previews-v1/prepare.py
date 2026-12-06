"""Build and rehearse the three loose native replay-map thumbnail replacements."""

import argparse
from hashlib import file_digest, sha256
from io import BytesIO
import json
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageOps


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ARCHIVE = ROOT / '.artifacts/reference-inputs/QQTang-Local-v1.3.4.zip'
ARCHIVE_SHA = 'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7'
ARCHIVE_PREFIX = 'QQTang-Local/runtime/client-patched/'
MASTER = HERE / 'master-v1.png'
MANIFEST = HERE / 'manifest.json'
MAP_SOURCE = ROOT / 'references/qqtang-map-data/maps'
INSTALLER = ROOT / 'scripts/install-native-ui.py'
CODEC = ROOT / 'scripts/native-ui-format.py'
STUB = b'fixture marker only; never executed'
CATALOG = MAP_SOURCE.parent / 'catalog.json'
TARGETS = (
    ('desert11_8', 'Desert lantern court', '2118fc4d20f8782d81909c3d148d0bbf4fbb146a60ee32a724c3d8614a982dd9', (311, 315)),
    ('bun06_8', 'Spring bun market', '77f5b90214277aabc7e0d3f786778d00deb53cfafff4d945fa0a386c86331330', (806,)),
    ('bomb04_8', 'Spring bomb field', 'bc4b861effdb552b36c262c3e1667a43f3179b7fde83349bff433793891b4d7f', (704,)),
)
SIZE = (150, 125)
MASTER_SIZE = (1374, 1145)
BATCH_ROOT = ROOT / '.artifacts/online-art-20261206'
codec = runpy.run_path(str(CODEC))


def sha(data):
    return sha256(data).hexdigest()


def record(path):
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': sha(path.read_bytes())}


def output(path, data, check):
    if check:
        if path.read_bytes() != data:
            raise ValueError(f'Byte replay differs: {path}')
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': sha(data)}


def as_json(data):
    return (json.dumps(data, ensure_ascii=False, indent=2)+'\n').encode('utf-8')


def as_png(image):
    buffer = BytesIO()
    image.save(buffer, format='PNG', optimize=True)
    return buffer.getvalue()


def verified_archive(path):
    with path.open('rb') as source:
        if file_digest(source, 'sha256').hexdigest() != ARCHIVE_SHA:
            raise ValueError('The pinned source ZIP has changed')
    return ZipFile(path)


def verify_generation_receipt():
    path = MASTER.with_suffix('.png.generation.json')
    receipt = json.loads(path.read_bytes())
    if receipt['sha256'] != record(MASTER)['sha256'] or receipt['route'] != 'builtin':
        raise ValueError('The master differs from the recorded generation')
    if (receipt['width'], receipt['height']) != MASTER_SIZE:
        raise ValueError('The receipt dimensions differ')
    if len(receipt['references']) != 5:
        raise ValueError('Unexpected actual reference count')
    for item in (*receipt['references'], receipt['prompt'], receipt['submission'], receipt['returnedMetadata']):
        if record(ROOT / item['file'])['sha256'] != item['sha256']:
            raise ValueError(f'Generation evidence changed: {item["file"]}')
    submission = json.loads((ROOT / receipt['submission']['file']).read_bytes())['arguments']
    if (submission['referenced_image_paths'] != [entry['actualInputAbsolutePath'] for entry in receipt['references']]
            or submission['prompt'] + '\n' != (ROOT / receipt['prompt']['file']).read_text(encoding='utf-8')
            or submission['transparent_background'] is not False):
        raise ValueError('Prompt and actual reference submission differ from recorded inputs')
    return record(path), receipt['references']


def contact_sheet(images):
    board = Image.new('RGB', (498, 169), '#eee5d3')
    labels = ImageDraw.Draw(board)
    font = ImageFont.load_default(size=13)
    for index, ((_, label, _, _), image) in enumerate(zip(TARGETS, images, strict=True)):
        x, y = 12 + 162 * index, 12
        labels.text((x, y), label, fill='#244a3f', font=font)
        board.paste(image.convert('RGB'), (x,y+20))
    return board


def build(archive_path, check):
    receipt, refs = verify_generation_receipt()
    resources, specifications, images = [], [], []
    catalog = json.loads(CATALOG.read_bytes())
    catalog_source = catalog['source']
    with verified_archive(archive_path) as archive, Image.open(MASTER) as master:
        if sha(archive.read(catalog_source['archiveEntry'])) != catalog_source['sha256']:
            raise ValueError('The pinned map selector registry differs from the catalog evidence')
        package_index = codec['reader'].parse_index(archive.read(ARCHIVE_PREFIX + 'data/object.idx'),
                                                   archive.getinfo(ARCHIVE_PREFIX + 'data/object.pkg').file_size)
        packed_paths = {entry['path'].replace('\\', '/').lower() for entry in package_index['entries']}
        if master.mode != 'RGB' or master.size != MASTER_SIZE:
            raise ValueError('Expected the pinned opaque RGB master dimensions')
        for index, (slug, label, old_sha, selector_ids) in enumerate(TARGETS):
            path = f'map/{slug}.img'
            picker_rows = [
                {'id': item['id'], 'name': item['name'], 'selectableFlag': item['selectableFlag']}
                for item in catalog['entries']
                if item['mapFileName'] == f'{slug}.map' and item['previewFileName'] == f'{slug}.img'
            ]
            if (path.lower() in packed_paths or tuple(row['id'] for row in picker_rows) != selector_ids
                    or any(row['selectableFlag'] != 1 for row in picker_rows)):
                raise ValueError(f'Selector path, storage, or IDs differ from the pinned snapshot: {path}')
            png_file = HERE / 'decoded' / f'{slug}.png'
            original = archive.read(ARCHIVE_PREFIX + path)
            if sha(original) != old_sha:
                raise ValueError(f'Unexpected native source bytes: {path}')
            map_path = path.replace('.img', '.map')
            original_map_sha = sha(archive.read(ARCHIVE_PREFIX + map_path))
            map_reference = MAP_SOURCE / f'{slug}.json'
            if json.loads(map_reference.read_bytes())['source']['sha256'] != original_map_sha:
                raise ValueError(f'Source map evidence changed: {map_path}')

            col,row = index % 2,index//2
            w,h = master.size
            # Leave two pixels beside quadrant seams to prevent resampling into the adjacent artwork.
            left, top, right, bottom = col * w // 2, row * h // 2, (col + 1) * w // 2, (row + 1) * h // 2
            region = (left + 2, top + 2, right - 2, bottom - 2)
            picture = ImageOps.fit(master.crop(region),SIZE,Image.Resampling.LANCZOS).convert('RGBA')
            encoded, metadata, [(frame, _)] = codec['replace_frames'](original,{0:picture})
            offset = frame['pixelDataOffset']
            if (offset != 68 or len(encoded) != 56318 or metadata['version'] != 65536
                    or frame['pixelMode'] != 3 or frame['frameOffset'] != [0,0]
                    or encoded[:offset] != original[:offset] or len(metadata['frames']) != 1):
                raise ValueError(f'The native DIMG structure moved: {path}')
            after,_ = codec['inspect_native'](encoded,metadata_only=True)
            decoded = codec['decode_native_frame'](encoded,after['frames'][0])
            difference = ImageChops.difference(picture,decoded)
            max_errors = [upper for _,upper in difference.getextrema()]
            if decoded.size != SIZE or max_errors[3] or max(max_errors[:3]) > 8:
                raise ValueError(f'Native quantization or alpha differs from supported RGB565: {path}')

            raw = output(HERE / 'patch' / path, encoded,check)
            review = output(png_file,as_png(decoded),check)
            resources.append({**raw,'nativePath':path,'sourceSha256':old_sha,'sourceLoose':True,'sourcePacked':False,
                              'sourceCropLTRB':region,'purpose':label,
                              'derivedFrom':{**record(MASTER),'generationRecord':receipt,
                                             'operation':'crop inside atlas quadrant, Lanczos cover, encode RGB565+A5 and decode'},
                              'frames':[{**review,'index':0,'width':SIZE[0],'height':SIZE[1],'pixelMode':3,
                                         'frameOffset':frame['frameOffset'],'decodedRgbaSha256':sha(decoded.tobytes()),
                                         'maxRgbaQuantizationError':max_errors}]})
            specifications.append({'nativePath':path,'sourceArchiveMember':ARCHIVE_PREFIX+path,
                                   'sourceSha256':old_sha,'sourceLoose':True,'sourcePacked':False,
                                   'pixelDataOffset':offset,'nonPixelPrefixSha256':sha(original[:offset]),
                                   'roomMapSelectorEntries':picker_rows,
                                   'sameStemMap':{'nativePath':map_path,'sourceSha256':original_map_sha,
                                                  'decodedMapEvidence':record(map_reference)},
                                   'metadata':metadata})
            images.append(decoded)
    if len({entry['frames'][0]['decodedRgbaSha256'] for entry in resources}) != len(TARGETS):
        raise ValueError('Two map selector cards decode to the same image')
    contact = output(HERE / 'contact.png',as_png(contact_sheet(images)),check)
    contract = output(HERE / 'source-contract.json',as_json({
        'schemaVersion':1,'sourceArchiveSha256':ARCHIVE_SHA,
        'scope':'Exact loose QQTang-Local snapshot; single-frame room map selector thumbnail DIMG',
        'roomMapSelector':{**record(CATALOG),'sourceArchiveMember':catalog_source['archiveEntry'],
                           'sourceSha256':catalog_source['sha256']},
        'items':specifications,
    }),check)
    result = {'schemaVersion':1,'id':'spring-replay-map-previews-v1',
              'scope':'Three original room map previews for maps referenced by the native tutorial replays',
              'sourceContract':contract,'generatedMaster':record(MASTER),'generationReceipt':receipt,
              'actualInputs':refs,'contactSheet':contact,'items':resources,
              'sourcePixelsReused':False,'mapGeometryModified':False,
              'nativeRuntimeVerified':False,'userVisualAccepted':False}
    output(MANIFEST,as_json(result),check)
    return result


def fixture_test(result, archive_path, verified_on):
    root = Path(tempfile.mkdtemp(prefix='replay-previews-native-fixture-',dir=BATCH_ROOT)).resolve()
    scratch = BATCH_ROOT.resolve()
    if not root.is_relative_to(scratch) or root.parent != scratch:
        raise ValueError('Fixture path left the project scratch directory')
    (root / 'Client.exe').write_bytes(STUB)
    with verified_archive(archive_path) as archive:
        for row in result['items']:
            name = row['nativePath']
            path = root / name
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_bytes(archive.read(ARCHIVE_PREFIX + name))
            map_path = name.replace('.img','.map')
            (root / map_path).write_bytes(archive.read(ARCHIVE_PREFIX + map_path))

    def snapshot():
        return {path.relative_to(root).as_posix():sha(path.read_bytes())
                for path in sorted(root.rglob('*')) if path.is_file()}

    def install(*flags):
        process = subprocess.run([sys.executable,'-B',str(INSTALLER),'--client-root',str(root),
                                  '--manifest',str(MANIFEST),*flags],cwd=ROOT,check=True,
                                  capture_output=True,text=True,encoding='utf-8')
        return json.loads(process.stdout.splitlines()[-1])

    before = snapshot()
    expected = {**before,**{row['nativePath']:row['sha256'] for row in result['items']}}
    if install()['verifiedFileCount'] != len(TARGETS):
        raise ValueError('Unexpected loose-fixture preflight count')
    installed = False
    try:
        report = install('--apply')
        installed = report.get('applied',False)
        if not installed or report.get('patchedPackedResources') != 0 or snapshot() != expected:
            raise ValueError('Loose fixture bytes differ from the manifest')
        if install('--apply').get('alreadyInstalled') is not True or snapshot() != expected:
            raise ValueError('Loose repeated install is not idempotent')
    finally:
        if installed:
            restoration = install('--restore')
    if restoration['restoredFiles'] != len(TARGETS) or snapshot() != before:
        raise ValueError('Loose fixture restore differs from its original state')
    return {'schemaVersion':1,'verifiedOn':verified_on,'manifest':record(MANIFEST),'installer':record(INSTALLER),
            'codec':record(CODEC),'sourceArchiveSha256':ARCHIVE_SHA,
            'fixtureScope':'Isolated non-executing loose resource fixture',
            'sourceProgramsExecuted':False,'nativeRuntimeVerified':False,'verifiedResources':len(TARGETS),
            'applyReapplyAndRestoreVerified':True,'unrelatedMapsUnchanged':True,
            'before':before,'applied':expected,'restored':snapshot()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    parser.add_argument('--verified-on')
    parser.add_argument('--archive',type=Path,default=ARCHIVE)
    args = parser.parse_args()
    if args.fixture and not args.verified_on:
        parser.error('--fixture requires a verified date')
    result = build(args.archive,args.check)
    print(f'{len(result["items"])} opaque 150x125 loose room map selector DIMG thumbnails; exact 68-byte source envelopes')
    if args.fixture:
        proof = fixture_test(result,args.archive,args.verified_on)
        output(HERE / 'fixture-receipt.json',as_json(proof),args.check)
        print('Existing installer preflight, apply, idempotent reapply and restore passed for all three thumbnails.')


if __name__ == '__main__':
    main()
