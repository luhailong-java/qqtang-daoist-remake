"""Independent bounded DIMG8 structural/RGBA readback. No project codec imports."""
from pathlib import Path
import argparse
import hashlib
import json
import struct
import zlib

from PIL import Image

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def verify_record(record):
    p=Path(record['file'])
    if not p.is_absolute():p=ROOT/p
    raw=p.read_bytes()
    if sha(raw)!=record['sha256']:
        raise ValueError(f'Changed evidence: {p}')
    if 'bytes' in record and len(raw)!=record['bytes']:
        raise ValueError(f'Changed evidence length: {p}')
    if 'absolutePath' in record and p.resolve().as_posix()!=record['absolutePath']:
        raise ValueError('Recorded absolute path differs')
    return raw


def dimg8(raw):
    if raw[:8]!=b'QQF\x1aDIMG' or len(raw)<40:
        raise ValueError('Unexpected bounded DIMG signature')
    words=struct.unpack_from('<8I',raw,8)
    if words[0]!=65537 or words[1]!=24 or not 1<=words[2]<=2 or words[3]!=1 or words[4:6]!=(0,0):
        raise ValueError('Unexpected role UI DIMG8 subtype')
    cursor,frames=40,[]
    for i in range(words[2]):
        start=cursor
        if cursor+28>len(raw):raise ValueError('Truncated frame header')
        marker,x,y,mode,w,h,unknown=struct.unpack_from('<Iii4I',raw,cursor)
        cursor+=28
        if marker!=0 or mode!=8 or not 0<w<=512 or not 0<h<=512:
            raise ValueError('Unexpected marker/mode/dimensions')
        end=cursor+w*h*4
        if end>len(raw):raise ValueError('Truncated BGRA plane')
        picture=Image.frombytes('RGBA',(w,h),raw[cursor:end],'raw','BGRA')
        frames.append({'index':i,'width':w,'height':h,'frameOffset':[x,y],
                       'pixelMode':mode,'headerStart':start,'pixelStart':cursor,
                       'pixelEnd':end,'unknownImageHeaderWord':unknown,'picture':picture})
        cursor=end
    if cursor!=len(raw):raise ValueError('Trailing bytes are not permitted for these exact sources')
    return words,frames


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--manifest-sha256',required=True)
    p.add_argument('--write-report',action='store_true')
    args=p.parse_args()
    path=HERE/'manifest.json';raw=path.read_bytes()
    if sha(raw)!=args.manifest_sha256:raise ValueError('Expected exact frozen candidate manifest SHA')
    manifest=json.loads(raw)
    contract_raw=verify_record(manifest['sourceContract']);contract=json.loads(contract_raw)
    if contract['counts']['nativePaths']!=92 or contract['counts']['sourceNonemptyFrames']!=110:
        raise ValueError('20-role source contract count changed')
    if contract['exactWholeSourceByteAliasGroups']:
        raise ValueError('Any new source aliases need explicit same-output selection review')
    package=verify_record(contract['sourcePackage'])
    index_raw=verify_record(contract['sourceIndex'])
    # Independent full index framing to prove the individual entry addresses.
    h=struct.unpack_from('<4I',index_raw)
    if h[2]!=16 or h[3]!=len(index_raw)-16:raise ValueError('Index header changed')
    cursor,entries=16,{}
    for i in range(h[1]):
        length=struct.unpack_from('<H',index_raw,cursor)[0];cursor+=2
        name=index_raw[cursor:cursor+length].decode('gb18030');cursor+=length
        reserve,offset,size,compressed=struct.unpack_from('<4I',index_raw,cursor);cursor+=16
        if reserve or not 0<compressed or offset+compressed>len(package):raise ValueError('Index entry bounds changed')
        key=name.replace('\\','/').lower()
        if key in entries:raise ValueError('Case-colliding native path')
        entries[key]=(offset,size,compressed)
    if cursor!=len(index_raw):raise ValueError('Trailing index data')
    source_by_path={r['nativePath']:r for r in contract['resources']}
    source_raws={};source_frames={};all_source=0
    for r in contract['resources']:
        off,size,length=entries[r['nativePath'].lower()]
        entry=r['packageEntry']
        if [off,size,length]!=[entry['packageOffset'],entry['rawByteLength'],entry['compressedByteLength']]:
            raise ValueError('Source entry addresses differ from independent index')
        compressed=package[off:off+length]
        if sha(compressed)!=r['sourceCompressedSha256']:raise ValueError('Compressed source changed')
        decoder=zlib.decompressobj();data=decoder.decompress(compressed,size+1)+decoder.flush()
        if len(data)!=size or not decoder.eof or decoder.unused_data or decoder.unconsumed_tail:
            raise ValueError('Unparsed compressed source suffix')
        if sha(data)!=r['sourceSha256']:raise ValueError('Source raw SHA differs')
        words,frames=dimg8(data)
        if list(words[6:])!=r['metadata']['declaredCanvas']:
            raise ValueError('Source declared canvas mismatch')
        if len(frames)!=len(r['frames']):raise ValueError('Source frame count mismatch')
        for f,record in zip(frames,r['frames'],strict=True):
            if any(f[k]!=record[k] for k in ('index','width','height','frameOffset','pixelMode','unknownImageHeaderWord')):
                raise ValueError('Independent source framing mismatch')
            picture=f['picture']
            if sha(picture.tobytes())!=record['sourceRgbaSha256']:raise ValueError('Source decoded RGBA differs')
            png=Image.open(ROOT/record['sourcePng']['file']).convert('RGBA')
            verify_record(record['sourcePng'])
            if png.tobytes()!=picture.tobytes() or png.size!=picture.size:raise ValueError('Source PNG differs')
            all_source+=1
        source_raws[r['nativePath']]=data;source_frames[r['nativePath']]=frames
    expected_ids={1,2,3,4,5,6,7,8,9,10,11,13,14,15,16,18,19,20,21,22}
    if set(i['sourceRoleId'] for i in manifest['items'])!=expected_ids or len(manifest['items'])!=92:
        raise ValueError('Only exact twenty-role92 paths permitted')
    roster=json.loads(verify_record(manifest['classicRoster']))
    identities={r['plannedNativeRoleId']:(r['slug'],r['displayName'])for r in roster['characters']}
    if set(identities)!=expected_ids:raise ValueError('Authored classic roster changed')
    requested={r['nativePath'] for r in contract['resources']}
    if {i['nativePath'] for i in manifest['items']}!=requested:
        raise ValueError('A concrete-role UI path was omitted or an unrelated path added')
    total,gray,nonpixel=0,0,0
    for item in manifest['items']:
        if (item['identityId'],item['displayName'])!=identities[item['sourceRoleId']]:
            raise ValueError('Native role UI does not match the authored classic identity')
        source=source_by_path[item['nativePath']]
        if item['sourceSha256']!=source['sourceSha256'] or item['supersededSha256']!=source['supersededInstalledCandidate']['sha256']:
            raise ValueError('Source/old/new selection join changed')
        original=source_raws[item['nativePath']]
        data=verify_record(item)
        if len(data)!=len(original) or data[:40]!=original[:40]:raise ValueError('Original header/length changed')
        words,frames=dimg8(data)
        for f,before,png in zip(frames,source_frames[item['nativePath']],item['frames'],strict=True):
            a,b=f['headerStart'],f['pixelStart']
            if data[a:b]!=original[a:b]:raise ValueError('Per-frame original header/offset changed')
            nonpixel+=b-a
            if any(f[k]!=before[k] for k in ('index','width','height','frameOffset','pixelMode','unknownImageHeaderWord')):
                raise ValueError('Per-frame geometry changed')
            im=Image.open(ROOT/png['file']).convert('RGBA');verify_record(png)
            if f['picture'].size!=im.size or f['picture'].tobytes()!=im.tobytes():raise ValueError('Own decoded PNG is not native BGRA readback')
            if sha(im.tobytes())!=png['decodedRgbaSha256']:raise ValueError('Own RGBA digest changed')
            if item['purpose']=='room-icon' and f['index']==1:
                rgb=list(im.convert('RGB').getdata())
                if any(r!=g or g!=b for r,g,b in rgb):raise ValueError('Observed gray second source appearance lost')
                gray+=1
            if item['purpose']=='shop-banner' and im.getchannel('A').getextrema()!=(255,255):
                raise ValueError('Known opaque shop banner lost opacity')
            if item['purpose'].endswith('name'):
                box=im.getchannel('A').getbbox()
                if not box or box[0]<1 or box[1]<1 or box[2]>im.width-1 or box[3]>im.height-1:
                    raise ValueError('Own name glyph clipped at native window edge')
            total+=1
        nonpixel+=40
    derivations=json.loads(verify_record(manifest['derivations']))
    for d in derivations['items']:
        verify_record(d['job']);verify_record(d['directMaster'])
        if source_by_path[d['nativePath']]['purpose']=='room-full-display':
            if any(f['sourcePixelsDiscarded'] or f['sourceAlpha8PixelsDiscarded'] or f['sourceAlphaMassDiscarded'] for f in d['frames']):
                raise ValueError('Whole-character display cropped own subject')
        if source_by_path[d['nativePath']]['purpose']=='room-icon':
            if any(f['logicalAlpha8PixelsClippedByState'] for f in d['frames']):raise ValueError('Second icon window clips visible own portrait')
        for f in d['frames']:
            if 'font' in f:verify_record(f['font'])
            if 'nameRaster' in f:verify_record(f['nameRaster']['font'])
    references=json.loads(verify_record(manifest['referenceInputs']))
    reference_files={}
    def walk(value):
        if isinstance(value,dict):
            if isinstance(value.get('file'),str) and isinstance(value.get('sha256'),str):
                key=value['file'];digest=value['sha256']
                if key in reference_files and reference_files[key]!=digest:raise ValueError('Conflicting per-file reference hashes')
                reference_files[key]=digest;verify_record(value)
            for v in value.values():walk(v)
        elif isinstance(value,list):
            for v in value:walk(v)
    # Only explicit current output/master/contact records, not inherited historical
    # generation sidecars whose old absolute input locations may no longer exist.
    walk(references['perOutputReferences']);walk(references['directMasters']);walk(references['sourceContacts'])
    for h in references['inheritedMasterHistory']:
        verify_record(h['generationRecord'])
        if h['record']['sha256']!=h['master']['sha256']:raise ValueError('Historical master sidecar does not bind direct pixels')
        for ref in h['record'].get('references',[]):verify_record(ref)
    if total!=110 or gray!=18 or all_source!=110:raise ValueError('Final source/native census changed')
    report={'schemaVersion':1,'manifest':{'file':path.relative_to(ROOT).as_posix(),'sha256':sha(raw)},
       'sourceContract':manifest['sourceContract'],'sourcePathsIndependentlyChecked':92,
       'sourceFramesIndependentlyDecoded':all_source,'nativePatchPaths':92,'nativeFramesIndependentlyDecoded':total,
       'sourceAndOutputHeaderAndOffsetsExactlyEqual':True,'sourceNonPixelBytesPreserved':nonpixel,
       'sourceTrailingBytes':0,'wholeBodyDisplaySourceCrops':0,'observedGrayIconStatesKept':gray,
       'sourceAlphaTransferred':False,'perOutputReferenceRecords':len(references['perOutputReferences']),
       'uniqueExplicitReferenceFilesChecked':len(reference_files),'newImageModelCalls':0,
       'nativeClientExecuted':False,'nativeRuntimeVerified':False,'visualAccepted':False,'fullGameArtComplete':False}
    if args.write_report:
        target=HERE/'independent-readback-all20-20261129.json'
        with target.open('xb') as out:out.write((json.dumps(report,ensure_ascii=False,indent=2)+'\n').encode())
        print(json.dumps({'report':str(target),'sha256':sha(target.read_bytes())}))
    print(json.dumps(report,ensure_ascii=False))


if __name__=='__main__':main()
