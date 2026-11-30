"""Independent15-file native byte/semantic/RGBA audit, no project codec imports."""
from pathlib import Path
import argparse
import hashlib
import io
import json
import struct
import zipfile
from PIL import Image

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
ARCHIVE=ROOT/'.artifacts/reference-inputs/QQTang-Local-v1.3.4.zip'
ARCHIVE_SHA='fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7'

def need(value,why):
    if not value:raise ValueError(why)

def sha(data):return hashlib.sha256(data).hexdigest()

def checked(record):
    p=Path(record['file']);p=p if p.is_absolute()else ROOT/p;raw=p.read_bytes()
    need(sha(raw)==record['sha256'],'Reference hash changed: '+str(p))
    if 'bytes'in record:need(len(raw)==record['bytes'],'Reference length changed')
    return raw

def image_bytes(raw):
    with Image.open(io.BytesIO(raw))as im:im.load();return im.convert('RGBA')

def dimg(raw):
    need(raw[:8]==b'QQF\x1aDIMG','DIMG signature differs');words=struct.unpack_from('<8I',raw,8)
    need(words[:6]==(65536,24,1,1,0,0),'Exact bounded single-position DIMG subtype expected')
    marker,x,y,mode,w,h,unknown=struct.unpack_from('<Iii4I',raw,40)
    need(marker==0 and mode==3 and(w,h)==words[6:]and len(raw)==68+w*h*3,'DIMG dimensions/plane framing differs')
    count=w*h;plane=raw[68:];rgba=bytearray(count*4)
    for i,(rgb565,)in enumerate(struct.iter_unpack('<H',plane[:count*2])):
        opacity=min(32,plane[count*2+i]);rgba[i*4:i*4+4]=bytes((((rgb565>>11)&31)*255//31,((rgb565>>5)&63)*255//63,(rgb565&31)*255//31,(opacity*255+16)//32))
    return Image.frombytes('RGBA',(w,h),bytes(rgba)),{'mode':mode,'frameOffset':[x,y],'header':raw[:68],'format':'DIMG'}

def tga(raw):
    need(raw[:3]==b'\0\0\2'and raw[3:12]==b'\0'*9,'Exact bounded TGA framing expected')
    w,h,depth,descriptor=struct.unpack_from('<HHBB',raw,12);need(depth==24,'Expected24-bit TGA')
    end=18+w*h*3;need(raw[end:]==b'\0'*8+b'TRUEVISION-XFILE.\0','TGA footer differs')
    im=Image.frombytes('RGB',(w,h),raw[18:end],'raw','BGR').convert('RGBA')
    if not descriptor&32:im=im.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    if descriptor&16:im=im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    return im,{'mode':16,'frameOffset':[0,0],'header':raw[:18],'footer':raw[end:],'descriptor':descriptor,'format':'TGA'}

def gif(raw):
    need(raw[:6]==b'GIF89a','GIF89a required');w,h,lsd,background,aspect=struct.unpack_from('<HHBBB',raw,6)
    need(aspect==0 and background==0,'GIF aspect/background changed')
    at=13+3*(1<<((lsd&7)+1))if lsd&128 else 13
    control=None;loop=None;images=[]
    def blocks(cursor):
        payload=bytearray()
        while True:
            need(cursor<len(raw),'Truncated GIF blocks');n=raw[cursor];cursor+=1
            if n==0:return cursor,bytes(payload)
            need(cursor+n<=len(raw),'Truncated GIF subblock');payload+=raw[cursor:cursor+n];cursor+=n
    while at<len(raw):
        marker=raw[at];at+=1
        if marker==59:need(at==len(raw),'Trailing GIF data');break
        if marker==33:
            label=raw[at];at+=1
            if label==249:
                need(control is None and raw[at]==4 and raw[at+5]==0,'Unknown/duplicate GIF control')
                flag,delay,transparent=struct.unpack_from('<BHB',raw,at+1);control=(flag,delay,transparent);at+=6
            elif label==255:
                need(raw[at:at+12]==b'\x0bNETSCAPE2.0','Unexpected GIF application');at+=12;at,payload=blocks(at)
                need(loop is None and len(payload)==3 and payload[0]==1,'Unexpected GIF loop block');loop=struct.unpack_from('<H',payload,1)[0]
            else:raise ValueError('Unexpected GIF extension')
        elif marker==44:
            x,y,iw,ih,flags=struct.unpack_from('<HHHHB',raw,at);at+=9
            need((x,y,iw,ih)==(0,0,w,h)and not flags&24,'GIF frame bounds differ')
            images.append(bool(flags&64))
            if flags&128:at+=3*(1<<((flags&7)+1))
            need(2<=raw[at]<=8,'Unexpected LZW code width');at,_=blocks(at+1)
        else:raise ValueError('Unexpected GIF marker')
    else:raise ValueError('Missing GIF trailer')
    need(len(images)==1 and control is not None and loop==0,'GIF frame/control/loop changed')
    flag,delay,transparent=control
    need(flag==0xc4 and delay==50 and not images[0],'Pinned GIF reserved/disposal/timing/interlace changed')
    im=image_bytes(raw);need(im.size==(w,h)and im.getchannel('A').getextrema()==(255,255),'GIF opaque canvas differs')
    return im,{'mode':16,'frameOffset':[0,0],'format':'GIF','semantic':{'signature':'GIF89a','canvas':[w,h],'durationMs':delay*10,
                'loop':loop,'disposal':(flag>>2)&7,'reservedControlBits':flag&224,'backgroundIndex':background,'transparencyFlag':flag&1,'interlace':images[0],'frames':1}}

def decode(raw):
    return dimg(raw)if raw[:8]==b'QQF\x1aDIMG'else gif(raw)if raw[:6]==b'GIF89a'else tga(raw)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--manifest-sha256',required=True);p.add_argument('--write-report',action='store_true');args=p.parse_args()
    raw=(HERE/'manifest.json').read_bytes();need(sha(raw)==args.manifest_sha256,'Exact native candidate snapshot differs');m=json.loads(raw)
    need(len(m['items'])==15 and m['nativeResources']==15 and m['nonemptyPositions']==15,'Candidate census differs')
    contract=json.loads(checked(m['sourceContract']));need(len(contract['items'])==15,'Source census differs')
    source={r['nativePath']:r for r in contract['items']};need(len(source)==15,'Duplicate source paths')
    originals=json.loads((ROOT/'assets/native-client-ui/login-v1/manifest.json').read_bytes());old={r['nativePath']:r for r in originals['items']}
    derivations=json.loads(checked(m['derivations']));derivations={r['nativePath']:r for r in derivations['items']}
    need(set(derivations)==set(source),'Derivation/source coverage differs')
    need(sha(ARCHIVE.read_bytes())==ARCHIVE_SHA==contract['sourceArchiveSha256'],'Pinned source archive changed')
    formats={};results=[];nonpixel_bytes=0
    with zipfile.ZipFile(ARCHIVE)as archive:
        for item in m['items']:
            n=item['nativePath'];prior=old[n];s=source[n]
            need('sourceRoleId'not in item,'Promotional author choice was falsely labelled native RoleID')
            need(item['supersededFile']==prior['file']and item['supersededSha256']==prior['sha256'],'Old own-art selection changed');checked(prior)
            original=archive.read(s['sourceArchiveMember']);need(sha(original)==s['sourceSha256']==item['sourceSha256'],'Original native source differs')
            own=checked(item);before,bm=decode(original);after,am=decode(own)
            need(before.size==after.size and bm['mode']==am['mode']and bm['frameOffset']==am['frameOffset'],'Native geometry/mode differs')
            if bm['format']=='GIF':need(bm['semantic']==am['semantic'],'GIF semantic differs')
            else:
                need(bm['header']==am['header'],'Original native header/offset not exact');nonpixel_bytes+=len(bm['header'])
                if bm['format']=='TGA':need(bm['footer']==am['footer'],'Original TGA footer not exact');nonpixel_bytes+=len(bm['footer'])
                need(len(original)==len(own),'Native non-GIF length changed')
            frame=item['frames'][0];png=image_bytes(checked(frame))
            need(png.size==after.size and png.tobytes()==after.tobytes(),'Native RGBA differs from published preview')
            need(sha(png.tobytes())==frame['decodedRgbaSha256'],'Decoded RGBA SHA differs')
            design=image_bytes(checked(derivations[n]['design']));need(design.size==after.size,'Design size differs')
            # Independent DIMG plane/24-bit TGA decode proves no old-frame pixels
            # were silently used instead of the registered new UI composition.
            if am['format']=='DIMG':
                expected=bytearray()
                for r,g,b,a in struct.iter_unpack('4B',design.tobytes()):
                    v=(((r*31+127)//255)<<11)|(((g*63+127)//255)<<5)|((b*31+127)//255)
                    expected+=bytes((((v>>11)&31)*255//31,((v>>5)&63)*255//63,(v&31)*255//31,(((a*32+127)//255)*255+16)//32))
                need(after.tobytes()==bytes(expected),'New DIMG does not contain the registered design quantized to RGB565/A32')
            elif am['format']=='TGA':need(after.tobytes()==design.tobytes(),'TGA is not lossless registered UI design')
            d=derivations[n];job=json.loads(checked(d['job']));master=image_bytes(checked(d['directMaster']))
            need(job['authoredHeroIdentity']==item['authoredHeroIdentity']and job['nativePath']==n,'New identity authoring join differs')
            need(master.size==(1254,1254)and d['fullHeroSourceBox']==[0,0,1254,1254]and d['heroSourcePixelsDiscarded']==0,'Own hero cropped before UI fit')
            need(d['heroAlphaMassDiscardedBeforeSampling']==0 and not d['heroSourceRgbaModifiedBeforeSampling'],'Own alpha was erased/retouched')
            checked(d['masterMetadata']);checked(d['generationRecord']);checked(d['font'])
            formats[am['format']]=formats.get(am['format'],0)+1
            results.append({'nativePath':n,'format':am['format'],'sourceSha256':sha(original),'ownSha256':sha(own),'rgbaSha256':sha(after.tobytes()),
                            'canvas':list(after.size),'heroIdentity':item['authoredHeroIdentity'],'gifSemantic':am.get('semantic')})
    need(formats=={'DIMG':12,'TGA':1,'GIF':2},'Native type census differs')
    references=json.loads(checked(m['referenceInputs']));files={}
    def walk(value):
        if isinstance(value,dict):
            if isinstance(value.get('file'),str)and isinstance(value.get('sha256'),str):
                checked(value);files[value['file']]=value['sha256']
            for v in value.values():walk(v)
        elif isinstance(value,list):
            for v in value:walk(v)
    walk(references);walk(m['registeredJobs']);walk(m['nativeContacts']);checked(m['nativeOverview'])
    report={'schemaVersion':1,'verifiedOn':'2026-11-30','manifest':{'file':(HERE/'manifest.json').relative_to(ROOT).as_posix(),'sha256':sha(raw)},
      'independentVerifier':{'file':Path(__file__).relative_to(ROOT).as_posix(),'sha256':sha(Path(__file__).read_bytes())},
      'projectCodecImported':False,'sourcePathsIndependentlyChecked':15,'sourceFramesDecoded':15,'newNativeFramesDecoded':15,
      'formats':formats,'dimgAndTgaNonpixelBytesExactlyPreserved':nonpixel_bytes,'gifSemanticsAndReservedBitsPreserved':True,
      'nativeRgbaExactlyMatchesAllDecodedPngs':True,'dimgDesignQuantizationIndependentlyRecomputed':True,'tgaDesignLossless':True,
      'completeHeroSourcePixelsDiscarded':0,'explicitReferenceFilesChecked':len(files),'newImageModelCalls':0,
      'sourceProgramsExecuted':False,'nativeRuntimeVerified':False,'visualAccepted':False,'fullGameArtComplete':False,'resources':results}
    if args.write_report:
        target=HERE/'independent-readback-20261130.json'
        with target.open('xb')as stream:stream.write((json.dumps(report,ensure_ascii=False,indent=2)+'\n').encode())
        print(json.dumps({'report':str(target),'sha256':sha(target.read_bytes())}))
    print(json.dumps({k:v for k,v in report.items()if k!='resources'},ensure_ascii=False))

if __name__=='__main__':main()
