"""Independent struct/Pillow check for the exact standalone launcher ICO batch."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import struct
import zipfile
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
HERE=ROOT/'assets/native-client-ui/launcher-icon-v1'
def sha(data):return hashlib.sha256(data).hexdigest()
def ref(path):return {'file':path.relative_to(ROOT).as_posix(),'sha256':sha(path.read_bytes())}
def checked(record):
    path=(ROOT/record['file']).resolve(strict=True)
    if not path.is_relative_to(ROOT) or ref(path)!={'file':record['file'],'sha256':record['sha256']}:
        raise ValueError('Launcher independent input SHA/path differs')
    return path
def pixels(data):
    if len(data)!=16958 or struct.unpack_from('<HHH',data)!=(0,1,1):raise ValueError('ICO file envelope changed')
    if struct.unpack_from('<BBBBHHII',data,6)!=(64,64,0,0,1,32,16936,22):raise ValueError('ICO directory changed')
    if struct.unpack_from('<IiiHHIIiiII',data,22)!=(40,64,128,1,32,0,16896,0,0,0,0):raise ValueError('ICO DIB header changed')
    output=bytearray(64*64*4);transparent=0
    for y in range(64):
        for x in range(64):
            offset=62+(63-y)*256+x*4;blue,green,red,alpha=data[offset:offset+4]
            mask=(data[16446+(63-y)*8+x//8]>>(7-x%8))&1
            if bool(mask)!=(alpha==0):raise ValueError('ICO AND transparency mask changed')
            transparent+=mask;start=(y*64+x)*4;output[start:start+4]=bytes((red,green,blue,alpha))
    return bytes(output),transparent

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--manifest-sha256',required=True)
    parser.add_argument('--write-report',action='store_true')
    parser.add_argument('--check',action='store_true')
    args=parser.parse_args()
    manifest_path=HERE/'manifest.json'
    if sha(manifest_path.read_bytes())!=args.manifest_sha256:raise ValueError('Pin exact launcher manifest SHA')
    manifest=json.loads(manifest_path.read_bytes());contract=json.loads(checked(manifest['sourceContract']).read_bytes())
    with zipfile.ZipFile(ROOT/'.artifacts/reference-inputs/QQTang-Local-v1.3.4.zip') as archive:
        source=archive.read('QQTang-Local/runtime/client-patched/icon/jade.ico')
    if sha(source)!='1e1e145591bef479002988d349457c1cd7150d4ecfa7e90f29d133cf8e25857a':raise ValueError('Original ICO differs')
    source_pixels,_=pixels(source)
    item=manifest['items'][0]
    if len(manifest['items'])!=1 or item['nativePath']!='icon/jade.ico' or item['sourceSha256']!=sha(source):raise ValueError('Launcher source binding differs')
    output=checked(item).read_bytes();rgba,transparent=pixels(output)
    if output[:62]!=source[:62] or sha(output)==sha(source) or rgba==source_pixels:raise ValueError('ICO original header or own pixel provenance differs')
    if Image.open(io.BytesIO(output)).convert('RGBA').tobytes()!=rgba:raise ValueError('Pillow ICO decode differs from independent struct reader')
    preview=Image.open(checked(item['frames'][0]))
    if preview.mode!='RGBA' or preview.size!=(64,64) or preview.tobytes()!=rgba:raise ValueError('ICO PNG preview differs')
    master=Image.open(checked(manifest['master'])).convert('RGBA')
    expected=master.convert('RGBa').resize((64,64),Image.Resampling.LANCZOS).convert('RGBA')
    if expected.tobytes()!=rgba:raise ValueError('Full transparent-master resample differs')
    generation=json.loads(checked(manifest['generationRecord']).read_bytes())
    request=json.loads(checked(manifest['request']).read_bytes())
    actual=json.loads(checked(generation['submission']).read_bytes())
    if actual['input']!=request['input']:raise ValueError('Actual launcher tool input differs from frozen request')
    for record in generation['references']:checked(record)
    references=json.loads(checked(manifest['referenceImages']).read_bytes())
    for row in references['outputs']:
        checked(row['output'])
        for record in row['references']:checked(record)
        for record in row.get('diagnosticCompositeMembers',[]):checked(record)
    review_path=HERE/'native-contact-review-20261129.json';review=json.loads(review_path.read_bytes())
    if review['manifest']!=ref(manifest_path) or not review['actualImageViewPerformed'] or review['semanticBlockers']:
        raise ValueError('Launcher actual native image review is missing or bound to another manifest')
    report={'verifiedOn':'2026-11-29','manifest':ref(manifest_path),'sourceContract':manifest['sourceContract'],
            'verifier':ref(Path(__file__).resolve()),'inspection':'Independent struct and Pillow; no project codec/exporter imported',
            'nativePath':'icon/jade.ico','nativeResources':1,'nonemptyPositions':1,'nativeSize':[64,64],
            'sourceSha256':sha(source),'installedCandidateSha256':sha(output),'header62BytesPreserved':True,
            'wholeFileLengthPreserved':True,'rgbaExactlyMatchesFullMasterPremultipliedResample':True,
            'andMaskMatchesOwnZeroAlpha':True,'transparentPixels':transparent,'decodedRgbaDiffersFromSource':True,
            'actualContactReview':ref(review_path),'sourceProgramsExecuted':False,'guiUsed':False,
            'nativeRuntimeVerified':False,'userVisualAccepted':False,'peEmbeddedIconsReplaced':False,'fullGameArtComplete':False}
    target=ROOT/'docs/NATIVE_LAUNCHER_ICON_READBACK_20261129.json'
    payload=(json.dumps(report,ensure_ascii=False,indent=2)+'\n').encode()
    if args.check:
        if target.read_bytes()!=payload:raise ValueError('Launcher independent report byte replay differs')
    elif args.write_report:
        if target.exists():raise ValueError('Refuse overwrite of frozen launcher independent report')
        target.write_bytes(payload)
    print(json.dumps(report))

if __name__=='__main__':main()
