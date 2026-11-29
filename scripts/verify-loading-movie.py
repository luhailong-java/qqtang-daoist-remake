"""Independent bounded CWS6/ARGB/shape/display-list readback; no project imports.

Writes only one new loading-batch report when --write-report is requested.
Never invokes a Flash runtime, original program, browser or image model.
"""
import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import io
import json
import math
from pathlib import Path
import struct
import zlib

import numpy as np
from PIL import Image, ImageChops, ImageDraw

ROOT=Path(__file__).resolve().parents[1]
HERE=ROOT/'assets/native-client-ui/loading-movie-v1'
SOURCE=ROOT/'.artifacts/startup-surfaces-20261129/Loading.swf'
SOURCE_SHA='c1042c8dd4fbd31d29f65c6a3cc3edfed6b4d520ece1813938456044d44af0ea'
REPORT=HERE/'independent-readback-20261129.json'


def need(condition,reason):
    if not condition:raise ValueError(reason)


def digest(data):return hashlib.sha256(data).hexdigest()


def ref(path):return {'file':path.relative_to(ROOT).as_posix(),'sha256':digest(path.read_bytes())}


def checked(record):
    path=(ROOT/record['file']).resolve()
    need(path.is_relative_to(ROOT)and path.is_file()and digest(path.read_bytes())==record['sha256'],'Evidence SHA differs: '+str(path))
    return path


class Reader:
    def __init__(self,data):self.data=data;self.cursor=0
    def bits(self,n,signed=False):
        need(0<=n<=64 and self.cursor+n<=len(self.data)*8,'Truncated bit field')
        value=0
        for i in range(n):
            value=(value<<1)|((self.data[self.cursor//8]>>(7-self.cursor%8))&1);self.cursor+=1
        return value-(1<<n)if signed and n and value&(1<<(n-1))else value
    def align(self):self.cursor=(self.cursor+7)//8*8
    def take(self,n):
        need(self.cursor%8==0 and self.cursor//8+n<=len(self.data),'Unaligned/truncated bytes')
        start=self.cursor//8;self.cursor+=n*8;return self.data[start:start+n]
    def u8(self):return self.take(1)[0]
    def u16(self):return int.from_bytes(self.take(2),'little')
    def rect(self):
        n=self.bits(5);value=[self.bits(n,True)for i in range(4)];self.align();return value
    def matrix(self):
        a=d=1.;b=c=0.
        if self.bits(1):
            n=self.bits(5);a=self.bits(n,True)/65536;d=self.bits(n,True)/65536
        if self.bits(1):
            n=self.bits(5);b=self.bits(n,True)/65536;c=self.bits(n,True)/65536
        n=self.bits(5);tx=self.bits(n,True);ty=self.bits(n,True);self.align();return [a,b,c,d,tx,ty]
    def color_transform(self):
        add,mult,n=self.bits(1),self.bits(1),self.bits(4)
        values=[self.bits(n,True)for i in range(4)]if mult else [256]*4
        offsets=[self.bits(n,True)for i in range(4)]if add else [0]*4
        self.align();return {'multiply256':values,'add':offsets}


def inflate(data,maximum):
    decoder=zlib.decompressobj();plain=decoder.decompress(data,maximum+1)
    need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail and len(plain)<=maximum,
         'Invalid/bomb/trailing zlib stream')
    return plain


def envelope(data):
    need(data[:4]==b'CWS\x06','Only exact CWS6 surface is accepted')
    size=int.from_bytes(data[4:8],'little');need(20<=size<=16*1024*1024,'SWF size bound differs')
    plain=inflate(data[8:],size-8);need(len(plain)==size-8,'Uncompressed FileLength differs')
    reader=Reader(plain);rectangle=reader.rect();rect_bytes=plain[:reader.cursor//8];rate=reader.u16();count=reader.u16();tags=[]
    while reader.cursor<len(plain)*8:
        offset=reader.cursor//8+8;header=reader.u16();kind,length=header>>6,header&63
        if length==63:length=int.from_bytes(reader.take(4),'little')
        payload=reader.take(length);tags.append((kind,payload,offset))
        if kind==0:
            need(not payload and reader.cursor==len(plain)*8,'End has payload or source/own trailing bytes')
            break
    need(tags and tags[-1][0]==0 and rectangle==[0,8000,0,7000]and rect_bytes.hex()=='70000fa00000dac0'
         and rate==1536 and count==15,'Preserved stage/rate/frameCount differs')
    return {'rectangle':rectangle,'rectBytesHex':rect_bytes.hex(),'rate':rate,'frames':count,'fileLength':size,'tags':tags}


def placement(payload,display,known):
    reader=Reader(payload);flags,depth=reader.u8(),reader.u16()
    need(flags&0xf0==0,'Name/ratio/mask/clip-actions outside this bounded surface')
    value=dict(display.get(depth,{}))if flags&1 else {}
    if flags&2:value['characterId']=reader.u16()
    if flags&4:value['matrix']=reader.matrix()
    if flags&8:value['colorTransform']=reader.color_transform()
    need(reader.cursor==len(payload)*8 and value.get('characterId')in known and 'matrix'in value,'Unconsumed/invalid placement')
    display[depth]=value
    return flags


def source_probe():
    data=SOURCE.read_bytes();need(len(data)==24589 and digest(data)==SOURCE_SHA,'Pinned source SHA differs')
    source=envelope(data);counts=Counter(t[0]for t in source['tags'])
    need(counts=={9:1,22:3,26:34,2:15,32:2,1:15,0:1},'Source tag scope differs')
    dictionary=set();display={};frames=0;flags=[]
    for kind,payload,offset in source['tags']:
        if kind in (2,22,32):
            identity=int.from_bytes(payload[:2],'little');need(identity not in dictionary,'Duplicate source definition');dictionary.add(identity)
        elif kind==26:flags.append(placement(payload,display,dictionary))
        elif kind==1:need(not payload,'Source ShowFrame payload');frames+=1
        elif kind==9:need(payload==b'\xff\xff\xff','Source background changed')
    need(frames==15 and len(dictionary)==20 and Counter(flags)=={6:6,14:2,9:13,3:13},'Source timeline/flags differ')
    note=json.loads((HERE/'source-inspection.json').read_bytes())
    need(note['source']['sha256']==SOURCE_SHA and note['diagnosticUnclosedContourCounts']==[0]*15
         and note['externalHostControlAndLoopPolicyVerified']is False,'Source diagnostics have been promoted to runtime proof')
    return source,{'source':ref(SOURCE),'sourceShapes':20,'sourcePlacementsFullyDecoded':34,'sourceTimelineFrames':15,
        'sourceNumericTagCounts':dict(counts),'sourceNamesRatioClipDepthClipActionsPresent':False,
        'sourceActionButtonSpriteImportMediaTagsPresent':False,'sourceStaticVectorPreviewReferenceOnly':True,
        'sourcePreviewExactFlashRasterAgreementVerified':False,'sourceUnparsedTailBytes':0}


def own_shape(data):
    reader=Reader(data);identity=reader.u16();bounds=reader.rect();need(reader.u8()==1,'Own shape requires one fill')
    kind=reader.u8()
    if kind==0:fill={'type':0,'color':list(reader.take(4))}
    else:
        need(kind==65,'Unexpected own bitmap fill style');fill={'type':65,'bitmapId':reader.u16(),'matrix':reader.matrix()}
    line_count=reader.u8();need(line_count in(0,1),'Unexpected own line array')
    line={'width':reader.u16(),'color':list(reader.take(4))}if line_count else None
    fb,lb=reader.bits(4),reader.bits(4);x=y=0;f1=li=0;edges=[];moves=0
    while True:
        if reader.bits(1):
            straight=reader.bits(1);n=reader.bits(4)+2;start=(x,y);control=None
            if straight:
                if reader.bits(1):dx,dy=reader.bits(n,True),reader.bits(n,True)
                elif reader.bits(1):dx,dy=0,reader.bits(n,True)
                else:dx,dy=reader.bits(n,True),0
                x+=dx;y+=dy
            else:
                control=(x+reader.bits(n,True),y+reader.bits(n,True));x=control[0]+reader.bits(n,True);y=control[1]+reader.bits(n,True)
            need(f1==1 and li==line_count,'Unexpected own edge style index');edges.append((start,control,(x,y)))
        else:
            flags=reader.bits(5)
            if flags==0:break
            need(flags==(13 if line_count else 5),'Own shape changes unexpected styles')
            n=reader.bits(5);x,y=reader.bits(n,True),reader.bits(n,True);f1=reader.bits(fb)
            if line_count:li=reader.bits(lb)
            moves+=1
    reader.align();need(reader.cursor==len(data)*8 and moves==1 and edges[0][0]==edges[-1][-1],'Own shape not fully consumed/closed')
    return {'id':identity,'bounds':bounds,'fill':fill,'line':line,'edges':edges}


def vector_layer(shape,obj):
    matrix=obj['matrix'];a,b,c,d,tx,ty=matrix
    def coords(p):return ((a*p[0]+c*p[1]+tx)/10,(b*p[0]+d*p[1]+ty)/10)
    paths=[]
    for start,control,end in shape['edges']:
        if control is None:points=[start,end]
        else:
            steps=max(4,min(24,math.ceil((math.dist(start,control)+math.dist(control,end))/100)))
            points=[((1-t)**2*start[0]+2*(1-t)*t*control[0]+t*t*end[0],
                     (1-t)**2*start[1]+2*(1-t)*t*control[1]+t*t*end[1])for t in(i/steps for i in range(steps+1))]
        paths.append([coords(p)for p in points])
    polygon=[p for path in paths for p in path[:-1]]+[paths[-1][-1]]
    mask=Image.new('L',(800,700));ImageDraw.Draw(mask).polygon(polygon,fill=255)
    color=shape['fill']['color'];layer=Image.new('RGBA',(800,700),tuple(color));layer.putalpha(ImageChops.multiply(layer.getchannel('A'),mask))
    if shape['line']:
        line=shape['line'];width=max(1,round(line['width']*math.hypot(a,b)/10))
        for path in paths:
            stroke=Image.new('RGBA',(800,700));ImageDraw.Draw(stroke).line(path,fill=tuple(line['color']),width=width);layer.alpha_composite(stroke)
    layer=layer.resize((400,350),Image.Resampling.LANCZOS)
    if 'colorTransform'in obj:
        cx=obj['colorTransform'];pixels=np.asarray(layer,dtype=np.int32)
        layer=Image.fromarray(np.clip(np.rint(pixels*np.array(cx['multiply256'])/256+np.array(cx['add'])),0,255).astype('uint8'))
    return layer


def raster(shapes,bitmaps,display,background):
    image=Image.new('RGBA',(400,350),tuple(background)+(255,))
    for depth in sorted(display,key=int):
        obj=display[depth];shape=shapes[obj['characterId']]
        if shape['fill']['type']==65:
            need(shape['fill']['matrix']==[20,0,0,20,0,0],'Unexpected bitmap mapping')
            bitmap=bitmaps[shape['fill']['bitmapId']]['picture'];a,b,c,d,tx,ty=obj['matrix']
            inverse=np.linalg.inv(np.array([[a,c,tx/20],[b,d,ty/20],[0,0,1]]))
            layer=bitmap.convert('RGBa').transform((400,350),Image.Transform.AFFINE,tuple(inverse[:2].ravel()),Image.Resampling.BICUBIC).convert('RGBA')
        else:layer=vector_layer(shape,obj)
        image.alpha_composite(layer)
    return image


def audit(expected):
    manifest_path=HERE/'movie-manifest.json';need(digest(manifest_path.read_bytes())==expected,'Frozen movie manifest SHA differs')
    m=json.loads(manifest_path.read_bytes());source,source_summary=source_probe();contract=json.loads(checked(m['sourceContract']).read_bytes())
    need(len(m['items'])==1 and contract['nativePath']=='Loading.swf'and contract['sourceSha256']==SOURCE_SHA
         and contract['sourcePreviewReferenceOnly']is True and contract['genericSwfApproval']is False,'Wrong surface/source contract')
    need(m['newModelGenerationsThisBatch']==0 and m['existingOwnGeneratedMothersReused']==2
         and m['visualAccepted']is m['nativeRuntimeVerified']is m['fullGameArtComplete']is False,'False generation/runtime/complete claim')
    item=m['items'][0];path=checked(item);data=path.read_bytes();movie=envelope(data)
    need(item['nativePath']=='Loading.swf'and item['sourceSha256']==SOURCE_SHA and data!=SOURCE.read_bytes(),'Wrong native path or old movie retained')
    need(Counter(t[0]for t in movie['tags'])=={9:1,32:4,36:2,26:92,1:15,0:1},'Own exact tag envelope differs')
    shapes={};bitmaps={};display={};frames=[];background=None
    for kind,payload,offset in movie['tags']:
        if kind==9:need(len(payload)==3,'Bad own background');background=list(payload)
        elif kind==32:
            shape=own_shape(payload);need(shape['id']not in shapes,'Duplicate own shape');shapes[shape['id']]=shape
        elif kind==36:
            identity,mode,w,h=struct.unpack_from('<HBHH',payload);need(identity in(1,2)and mode==5 and w<=760 and h<=384,'Unexpected bitmap envelope')
            raw=inflate(payload[7:],w*h*4);need(len(raw)==w*h*4,'ARGB payload extent differs')
            p=np.frombuffer(raw,dtype=np.uint8).reshape(h,w,4).astype(np.uint32);a=p[:,:,0:1]
            need(np.all(p[:,:,1:]<=a),'RGB was not premultiplied by alpha')
            rgba=np.concatenate([np.minimum(255,(p[:,:,1:]*255+a//2)//np.maximum(a,1)),a],axis=2).astype('uint8')
            bitmaps[identity]={'raw':raw,'size':[w,h],'picture':Image.fromarray(rgba)}
        elif kind==26:placement(payload,display,shapes)
        elif kind==1:need(not payload,'Own ShowFrame payload');frames.append(json.loads(json.dumps(display)))
    need(set(shapes)=={3,4,5,6}and set(bitmaps)=={1,2}and len(frames)==15 and background==[248,243,229],'Own display dictionary incomplete')
    need(shapes[3]['fill']['bitmapId']==1 and shapes[4]['fill']['bitmapId']==2 and len(shapes[3]['edges'])==len(shapes[4]['edges'])==4
         and len(shapes[5]['edges'])==4 and len(shapes[6]['edges'])==8,'Own shapes/bitmaps are misbound')
    bitmap_reports=[]
    for asset in m['assets']:
        master=checked(asset['master']);record=json.loads(checked(asset['generationRecord']).read_bytes());need(record['sha256']==asset['master']['sha256'],'Historical own master SHA differs')
        with Image.open(master)as original:resized=original.convert('RGBa').resize(tuple(asset['size']),Image.Resampling.LANCZOS).convert('RGBA')
        with Image.open(checked(asset['bitmapInput']))as saved:need(saved.mode=='RGBA'and saved.size==resized.size and saved.tobytes()==resized.tobytes(),'Complete original canvas resize differs')
        pixels=np.asarray(resized,dtype=np.uint16);a=pixels[:,:,3:4];raw=np.concatenate([a,(pixels[:,:,:3]*a+127)//255],axis=2).astype('uint8').tobytes()
        need(raw==bitmaps[asset['bitmapId']]['raw']and digest(raw)==asset['premultipliedArgbSha256'],'SWF bitmap pixels differ from full resized own source')
        bitmap_reports.append({'name':asset['name'],'master':asset['master'],'bitmapId':asset['bitmapId'],'fullCanvasResizeAndPremultipliedArgbVerified':True,'alphaEncodingRoundingClaimedLosslessStraightRgba':False})
    pictures=[];frame_reports=[];contact=Image.new('RGB',(2000,1050),tuple(background));draw=ImageDraw.Draw(contact)
    for phase,frame in enumerate(frames):
        need(set(frame)=={str(x)for x in range(1,9)}and frame==item['frames'][phase]['display'],'Actual display list differs from phase record')
        for depth,obj in frame.items():
            value=shapes[obj['characterId']];xmin,xmax,ymin,ymax=value['bounds'];a,b,c,d,tx,ty=obj['matrix']
            corners=[(a*x+c*y+tx,b*x+d*y+ty)for x,y in ((xmin,ymin),(xmax,ymin),(xmin,ymax),(xmax,ymax))]
            need(all(0<=x<=8000 and 0<=y<=7000 for x,y in corners),'Full own object bounds extend beyond source stage')
        theta=2*math.pi*phase/15;rotation=math.radians(4)*math.sin(theta);s=118/384*(1+.018*math.cos(theta));a=d=s*math.cos(rotation);b=s*math.sin(rotation);c=-b
        want=[round(v*65536)/65536 for v in (a,b,c,d)]+[round(4000-(a+c)*3840),round((211+4*math.sin(theta))*20-(b+d)*3840)]
        need(frame['3']['matrix']==want,'Gourd matrix not its independent15-phase periodic authoring')
        for pip in range(5):
            strength=round(256*(.25+.75*((1+math.cos(theta-2*math.pi*pip/5))/2)**2))
            need(frame[str(4+pip)]['colorTransform']=={'multiply256':[256,256,256,strength],'add':[0,0,0,0]},'Pip alpha phase differs')
        picture=raster(shapes,bitmaps,frame,background);record=item['frames'][phase]
        with Image.open(checked(record))as saved:need(saved.mode=='RGBA'and saved.size==(400,350)and saved.tobytes()==picture.tobytes(),'Independent actual SWF phase raster differs from PNG')
        need(digest(picture.tobytes())==record['rgbaSha256'],'Phase completeRGBA SHA differs');pictures.append(picture)
        contact.paste(picture.convert('RGB'),((phase%5)*400,(phase//5)*350));draw.text(((phase%5)*400+5,(phase//5)*350+5),f'own {phase:02}',fill='#735d2d')
        frame_reports.append({'phase':phase,'png':ref(checked(record)),'actualSwfDisplayListAndCompleteRgbaVerified':True,'wholeObjectStageBoundsVerified':True})
    with Image.open(checked(m['contact']))as actual:need(actual.mode=='RGB'and actual.size==contact.size and actual.tobytes()==contact.tobytes(),'Contact did not recompose actual15 PNGs')
    with Image.open(checked(m['animatedPreview']))as apng:
        need(apng.n_frames==15,'APNG phase count differs');duration=0
        for i,picture in enumerate(pictures):
            apng.seek(i);need(apng.convert('RGBA').tobytes()==picture.tobytes(),'APNG phase differs');duration+=apng.info['duration']
        need(abs(duration-2500)<.01,'APNG does not represent nominal2.5s cycle')
    refs=json.loads(checked(m['referenceInputs']).read_bytes());need(len(refs['outputs'])==36,'Per-output reference coverage differs')
    for output in refs['outputs']:
        checked(output)
        for image in output.get('referenceImages',[]):checked(image);checked(image['generationRecord'])
        for member in output.get('compositeContainsOriginalImages',[]):checked(member)
    need(digest(manifest_path.read_bytes())==expected,'Manifest changed during independent readback')
    return {'schemaVersion':1,'auditedAt':datetime.now(timezone.utc).isoformat(),'frozenMovieManifest':ref(manifest_path),
        'ownSwf':ref(path),'sourceContract':m['sourceContract'],'auditor':ref(Path(__file__).resolve()),**source_summary,
        'ownStagePixels':[400,350],'originalRectBytesExactlyPreserved':True,'originalFixed8_8RateExactlyPreserved':1536,
        'nominalFps':6,'nominalCycleSeconds':2.5,'ownShowFramesVerified':15,'ownIndependentCompleteRgbaClasses':len({digest(p.tobytes())for p in pictures}),
        'ownExactTagCounts':dict(Counter(t[0]for t in movie['tags'])),'ownBitmaps':bitmap_reports,'phases':frame_reports,
        'ownContactRgbRecomposedExactly':True,'ownApngAll15PhasesAnd2500msVerified':True,'everyOwnObjectBoundsInsideStage':True,
        'perOutputReferenceRecordsVerified':len(refs['outputs']),'originalSourceDefinitionsOrPixelsUsedInOwnMovie':False,
        'imageModelInvoked':False,'newModelGenerationsThisBatch':0,'originalProgramsExecuted':False,'guiOrBrowserUsed':False,
        'FlashExactRasterAgreementVerified':False,'externalHostControlVerified':False,'actualPlaybackSpeedVerified':False,
        'visualAccepted':False,'nativeRuntimeVerified':False,'fullGameArtComplete':False}


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--manifest-sha256',required=True);parser.add_argument('--write-report',action='store_true');args=parser.parse_args()
    result=audit(args.manifest_sha256)
    if args.write_report:
        need(not REPORT.exists(),'Refusing to overwrite a loading freeze report')
        readonly=HERE/'readonly-replay-20261129.json';view=HERE/'actual-phase-review-20261129.json'
        need(readonly.exists()and view.exists(),'Final freeze requires read-only replay and actual phase-view receipts')
        replay=json.loads(readonly.read_bytes());review=json.loads(view.read_bytes())
        need(replay['movieManifest']==review['movieManifest']==result['frozenMovieManifest']and replay['exitCode']==0
             and replay['beforeAndAfterBytesSizesAndMtimesEqual']is True and review['actualOwnNativePhasesViewed']==15
             and review['actualSourceNativePhasesViewed']==15 and review['pendingVisualBlockers']==[], 'Final QA receipt pair incomplete')
        result.update(readOnlyReplay=ref(readonly),actualSourceAndOwnPhaseReview=ref(view))
        REPORT.write_bytes((json.dumps(result,ensure_ascii=False,indent=2)+'\n').encode('utf-8'))
    print(json.dumps({k:result[k]for k in ('frozenMovieManifest','ownSwf','ownShowFramesVerified','ownIndependentCompleteRgbaClasses','perOutputReferenceRecordsVerified','nativeRuntimeVerified')},ensure_ascii=False))
    if args.write_report:print(json.dumps({'report':ref(REPORT)},ensure_ascii=False))


if __name__=='__main__':main()
