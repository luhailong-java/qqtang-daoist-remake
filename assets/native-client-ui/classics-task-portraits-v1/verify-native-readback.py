"""Independent bounded DIMG8/BGRA readback for exactly three task UI slots.

No project codec imports; no original programs, GUI or client writes.
"""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import zlib

from PIL import Image

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
EXPECTED={
 'object/ui/task/btn_free.img':{'size':(112,91),'offset':(0,0),'canvas':(112,91),'heroes':['sun-wukong']},
 'object/ui/task/btn_greenHand.img':{'size':(100,89),'offset':(3,2),'canvas':(112,91),'heroes':['lin-chong']},
 'object/ui/task/dlg_taskSelect.img':{'size':(368,326),'offset':(0,0),'canvas':(368,326),'heroes':['lin-chong','sun-wukong']},
}

def need(value,why):
    if not value:raise ValueError(why)

def sha(data):return hashlib.sha256(data).hexdigest()

def checked(record):
    p=Path(record['file']);p=p if p.is_absolute()else ROOT/p;p=p.resolve(strict=True);raw=p.read_bytes()
    need(sha(raw)==record['sha256'],'Changed evidence: '+str(p))
    if 'bytes'in record:need(len(raw)==record['bytes'],'Changed evidence byte count')
    if 'absolutePath'in record:need(p==Path(record['absolutePath']).resolve(strict=True),'Changed evidence absolute path')
    return p,raw

def dimg(raw,expected):
    need(len(raw)>=68 and raw[:8]==b'QQF\x1aDIMG','UnexpectedDIMG signature')
    version,info,count,directions,a,b,cw,ch=struct.unpack_from('<8I',raw,8)
    need((version,info,count,directions,a,b)==(65537,24,1,1,0,0),'Unexpected boundedDIMG8 header')
    need((cw,ch)==expected['canvas'],'Declared canvas changed')
    marker,x,y,mode,w,h,stride=struct.unpack_from('<Iii4I',raw,40)
    need(marker==0 and mode==8 and(w,h)==expected['size']and(x,y)==expected['offset']and stride==w*4,'Native pixel window/offset/mode changed')
    need(len(raw)==68+w*h*4,'Incomplete BGRA or trailing data')
    picture=Image.frombytes('RGBA',(w,h),raw[68:],'raw','BGRA')
    return picture,{'version':version,'frameCount':count,'directions':directions,'declaredCanvas':[cw,ch],
                    'width':w,'height':h,'frameOffset':[x,y],'pixelMode':mode,'nonPixelBytes':68,'trailingBytes':0}

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--manifest-sha256',required=True);parser.add_argument('--write-report',action='store_true');args=parser.parse_args()
    raw=(HERE/'manifest.json').read_bytes();need(sha(raw)==args.manifest_sha256,'Expected exact current task manifest SHA');manifest=json.loads(raw)
    _,contract_raw=checked(manifest['sourceContract']);contract=json.loads(contract_raw)
    _,package=checked(contract['sourcePackage']);_,index=checked(contract['sourceIndex'])
    need(sha(package)=='3f5a8dfe0f629bd8bbd02ea81226f69be968e1e4c5d737ac78439a7221c1188a','Wrong original package')
    need(sha(index)=='7f26487ceef121ab4352fab8d26051ddb88c8db8fc591c4ac4f267ac5c6e355e','Wrong original index')
    header=struct.unpack_from('<4I',index);need(header[2]==16 and header[3]==len(index)-16,'Index header differs')
    at=16;entries={}
    for ordinal in range(header[1]):
        length=struct.unpack_from('<H',index,at)[0];at+=2;name=index[at:at+length].decode('gb18030').replace('\\','/');at+=length
        reserve,offset,size,compressed=struct.unpack_from('<4I',index,at);at+=16
        need(reserve==0 and compressed>0 and offset+compressed<=len(package),'Index entry bounds differ')
        need(name.casefold()not in entries,'Windows native path collision')
        entries[name.casefold()]={'ordinal':ordinal,'offset':offset,'rawLength':size,'compressedLength':compressed}
    need(at==len(index),'Trailing original index data')
    need(len(manifest['items'])==3 and{r['nativePath']for r in manifest['items']}==set(EXPECTED),'Wrong task destination set')
    originals={r['nativePath']:r for r in contract['items']};need(set(originals)==set(EXPECTED),'Wrong source-contract paths')
    nonpixel=0;new_frames=0;source_frames=0;rows=[];negative_sources={}
    for item in manifest['items']:
        native=item['nativePath'];expected=EXPECTED[native];source=originals[native];entry=entries[native.casefold()]
        src_index=source['packedIndexEntry'];need((entry['ordinal'],entry['offset'],entry['rawLength'],entry['compressedLength'])==(src_index['ordinal'],src_index['packageOffset'],src_index['rawByteLength'],src_index['compressedByteLength']),'Source contract entry differs from independent index')
        inflater=zlib.decompressobj();source_raw=inflater.decompress(package[entry['offset']:entry['offset']+entry['compressedLength']])+inflater.flush()
        need(inflater.eof and not inflater.unused_data and not inflater.unconsumed_tail and len(source_raw)==entry['rawLength'],'Original compressed stream differs')
        need(sha(source_raw)==source['sourceSha256']==item['sourceSha256'],'Original task SHA differs')
        original_image,original_meta=dimg(source_raw,expected);source_frames+=1
        need(sha(original_image.tobytes())==source['metadata']['frames'][0]['decodedRgbaSha256'],'Independent original pixels differ')
        for reference in source['sourceFrames']:
            p,_=checked(reference)
            with Image.open(p)as im:im.load();need(im.mode=='RGBA'and im.size==original_image.size and im.tobytes()==original_image.tobytes(),'Original source PNG differs from BGRA')
        old_path,old_raw=checked({'file':item['supersededFile'],'sha256':item['supersededSha256']});dimg(old_raw,expected)
        _,new_raw=checked(item);image,metadata=dimg(new_raw,expected)
        need(new_raw[:68]==source_raw[:68]==old_raw[:68],'Original68 nonpixel bytes changed')
        need(len(new_raw)==len(source_raw) and sha(new_raw)not in {sha(source_raw),sha(old_raw)},'New artwork equals original/old artwork or framing changed')
        need(item['authoredHeroIdentities']==expected['heroes']and'sourceRoleId'not in item,'Wrong authored classic hero choice or invented sourceRole identity')
        need(item['sourcePacked']is True and item['sourceLoose']is False and item['sourceAlphaReused']is False,'Wrong task source/render selection')
        need(len(item['frames'])==1,'Unexpected candidate positions')
        preview=item['frames'][0];p,_=checked(preview)
        with Image.open(p)as im:im.load();need(im.mode=='RGBA'and im.size==image.size and im.tobytes()==image.tobytes(),'New decoded PNG differs from independently read nativeBGRA')
        need(sha(image.tobytes())==preview['decodedRgbaSha256'],'New RGBA SHA differs')
        nonpixel+=68;new_frames+=1;negative_sources[native]=source_raw
        rows.append({'nativePath':native,'sourceSha256':sha(source_raw),'supersededSha256':sha(old_raw),'newSha256':sha(new_raw),
                     'decodedRgbaSha256':sha(image.tobytes()),'authoredHeroIdentities':expected['heroes'],**metadata})
    _,derivation_raw=checked(manifest['derivations']);derivations=json.loads(derivation_raw)
    need(len(derivations['items'])==3,'Wrong derivation count')
    for d in derivations['items']:
        _,job_raw=checked(d['job']);job=json.loads(job_raw)
        need(job['authoredHeroIdentities']==EXPECTED[d['nativePath']]['heroes'],'Job authored choices differ')
        for fit in d['portraitFits']:
            need(fit['fullPortraitCanvasPixelsDiscarded']==0 and fit['fullPortraitCanvasUniformContain']and not fit['alphaBboxFit']and not fit['sourceAlphaMaskUsed'],'Portrait normalization lost pixels or reused mask')
    _,references_raw=checked(manifest['referenceInputs']);references=json.loads(references_raw);files={}
    def walk(value):
        if isinstance(value,dict):
            if isinstance(value.get('file'),str)and isinstance(value.get('sha256'),str):
                path,data=checked(value);key=path.as_posix();need(key not in files or files[key]==value['sha256'],'Conflicting reference hashes');files[key]=value['sha256']
            for v in value.values():walk(v)
        elif isinstance(value,list):
            for v in value:walk(v)
    walk(references);walk(manifest['registeredJobs']);walk(manifest['nativeContacts'])
    for h in references['directMasterHistory']:
        p,_=checked(h['master']);_,jraw=checked(h['explicitPortraitCropJob']);cropjob=json.loads(jraw)
        need(cropjob['portraitBox']==h['portraitBox'],'Inherited explicit portrait crop differs')
        with Image.open(p)as im:roi=im.convert('RGBA').crop(tuple(h['portraitBox']))
        with Image.open(HERE/'portraits'/f"{h['identityId']}-explicit-roi.png")as im:
            im.load();need(im.mode=='RGBA'and im.size==roi.size and im.tobytes()==roi.tobytes(),'Complete own portrait ROI bytes differ')
    native='object/ui/task/btn_free.img';sample=negative_sources[native];expected=EXPECTED[native];guards=[]
    cases={'wrong-version':(8,1),'wrong-frame-count':(16,2),'wrong-declared-width':(32,111),'wrong-offset':(44,3),'wrong-mode':(52,4)}
    for name,(offset,value)in cases.items():
        corrupt=bytearray(sample);struct.pack_into('<I',corrupt,offset,value)
        try:dimg(bytes(corrupt),expected)
        except ValueError:guards.append(name)
        else:raise ValueError('Negative container guard failed: '+name)
    for name,corrupt in [('truncated-BGRA',sample[:-1]),('unparsed-trailing-byte',sample+b'\x00')]:
        try:dimg(corrupt,expected)
        except ValueError:guards.append(name)
        else:raise ValueError('Negative EOF guard failed: '+name)
    report={'schemaVersion':1,'verifiedOn':'2026-11-30','manifest':{'file':(HERE/'manifest.json').relative_to(ROOT).as_posix(),'sha256':sha(raw)},
            'sourceContract':manifest['sourceContract'],'sourceIndexEntriesIndependentlyParsed':len(entries),'sourcePathsIndependentlyChecked':3,
            'sourceFramesIndependentlyDecoded':source_frames,'nativePatchPaths':3,'nativeFramesIndependentlyDecoded':new_frames,
            'sourceAndOutputHeaderAndOffsetsExactlyEqual':True,'sourceNonPixelBytesPreserved':nonpixel,'sourceTrailingBytes':0,
            'completeExplicitPortraitRoiBytesEqual':True,'uniqueReferenceFilesChecked':len(files),'inMemoryNegativeGuardsPassed':guards,
            'sourceAlphaTransferred':False,'nativeRoleIdentityRecoveredFromSource':False,'newImageModelCalls':0,'nativeClientExecuted':False,'guiUsed':False,
            'nativeRuntimeVerified':False,'visualAccepted':False,'fullGameArtComplete':False,'resources':rows}
    if args.write_report:
        target=HERE/'independent-readback-20261130.json'
        with target.open('xb')as f:f.write((json.dumps(report,ensure_ascii=False,indent=2)+'\n').encode())
        print(json.dumps({'report':target.relative_to(ROOT).as_posix(),'sha256':sha(target.read_bytes())}))
    print(json.dumps({k:v for k,v in report.items()if k!='resources'},ensure_ascii=False))

if __name__=='__main__':main()
