"""Build and rehearse the four loose native tutorial thumbnail replacements."""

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
TARGETS = (
    ('tutorial01_1', 'Open court', 'e54f4363c61bbbae13cd067afcbf229fcbcb7314e1b9063a53c3b07737f1be44'),
    ('tutorial02_2', 'Corner court', 'f5c1ee5a817f3b61ca2f1fcb8f8c2c2e021d9f6b966ddd4dc249df2a9ccab851'),
    ('tutorial03_1', 'Ring court', '58f9876cd493deba3f453a37580aff5e8521bdb516205f3f4456853d07ca0faa'),
    ('tutorial04_1', 'Lane court', 'b000fcc2375423367859ee0c6491989fe7102aa4d66b1972c66621c7c43a0adf'),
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
    if len(receipt['references']) != 3:
        raise ValueError('Unexpected actual reference count')
    for item in (*receipt['references'], receipt['prompt'], receipt['submission'], receipt['returnedMetadata']):
        if record(ROOT / item['file'])['sha256'] != item['sha256']:
            raise ValueError(f'Generation evidence changed: {item["file"]}')
    return record(path), receipt['references']


def contact_sheet(images):
    board = Image.new('RGB', (336, 326), '#eee5d3')
    labels = ImageDraw.Draw(board)
    font = ImageFont.load_default(size=13)
    for index, ((_, label, _), image) in enumerate(zip(TARGETS, images, strict=True)):
        x,y = 12+162*(index % 2), 12+157*(index//2)
        labels.text((x, y), label, fill='#244a3f', font=font)
        board.paste(image.convert('RGB'), (x,y+20))
    return board


def build(archive_path, check):
    receipt, refs = verify_generation_receipt()
    resources, specifications, images = [], [], []
    with verified_archive(archive_path) as archive, Image.open(MASTER) as master:
        if master.mode != 'RGB' or master.size != MASTER_SIZE:
            raise ValueError('Expected the pinned opaque RGB master dimensions')
        for index, (slug, label, old_sha) in enumerate(TARGETS):
            path = f'map/{slug}.img'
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
            region = (col*w//2,row*h//2,(col+1)*w//2,(row+1)*h//2)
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
                              'frames':[{**review,'index':0,'width':SIZE[0],'height':SIZE[1],'pixelMode':3,
                                         'frameOffset':frame['frameOffset'],'decodedRgbaSha256':sha(decoded.tobytes()),
                                         'maxRgbaQuantizationError':max_errors}]})
            specifications.append({'nativePath':path,'sourceArchiveMember':ARCHIVE_PREFIX+path,
                                   'sourceSha256':old_sha,'sourceLoose':True,'sourcePacked':False,
                                   'pixelDataOffset':offset,'nonPixelPrefixSha256':sha(original[:offset]),
                                   'sameStemMap':{'nativePath':map_path,'sourceSha256':original_map_sha,
                                                  'decodedMapEvidence':record(map_reference)},
                                   'metadata':metadata})
            images.append(decoded)
    if len({entry['frames'][0]['decodedRgbaSha256'] for entry in resources}) != len(TARGETS):
        raise ValueError('Two tutorial cards decode to the same image')
    contact = output(HERE / 'contact.png',as_png(contact_sheet(images)),check)
    contract = output(HERE / 'source-contract.json',as_json({
        'schemaVersion':1,'sourceArchiveSha256':ARCHIVE_SHA,
        'scope':'Exact loose QQTang-Local snapshot; single-frame thumbnail DIMG',
        'items':specifications,
    }),check)
    result = {'schemaVersion':1,'id':'spring-tutorial-map-previews-v1',
              'scope':'Four independent original tutorial selection thumbnails',
              'sourceContract':contract,'generatedMaster':record(MASTER),'generationReceipt':receipt,
              'actualInputs':refs,'contactSheet':contact,'items':resources,
              'sourcePixelsReused':False,'mapGeometryModified':False,
              'nativeRuntimeVerified':False,'userVisualAccepted':False}
    output(MANIFEST,as_json(result),check)
    return result


def fixture_test(result, archive_path, verified_on):
    root = Path(tempfile.mkdtemp(prefix='tutorial-native-fixture-',dir=BATCH_ROOT)).resolve()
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
    if install()['verifiedFileCount'] != 4:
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
    if restoration['restoredFiles'] != 4 or snapshot() != before:
        raise ValueError('Loose fixture restore differs from its original state')
    return {'schemaVersion':1,'verifiedOn':verified_on,'manifest':record(MANIFEST),'installer':record(INSTALLER),
            'codec':record(CODEC),'sourceArchiveSha256':ARCHIVE_SHA,
            'fixtureScope':'Isolated non-executing loose resource fixture',
            'sourceProgramsExecuted':False,'nativeRuntimeVerified':False,'verifiedResources':4,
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
    print(f'{len(result["items"])} opaque 150x125 loose tutorial DIMG thumbnails; exact 68-byte source envelopes')
    if args.fixture:
        proof = fixture_test(result,args.archive,args.verified_on)
        output(HERE / 'fixture-receipt.json',as_json(proof),args.check)
        print('Existing installer preflight, apply, idempotent reapply and restore passed for the four files.')


if __name__ == '__main__':
    main()
