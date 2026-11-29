"""Own CWS6 Loading.swf candidate from project PNG identities and native vectors.

No Flash VM, original program or browser is executed. No image model is called.
The single exact Loading.swf envelope is preserved where explicitly contracted.
"""
import argparse
from collections import Counter
import io
from importlib import util
import json
import math
from pathlib import Path
import struct
import zlib

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT/'assets/native-client-ui/loading-movie-v1'
DOC = ROOT/'docs/NATIVE_LOADING_MOVIE_20261129.json'
DOC_MD = DOC.with_suffix('.md')
SPEC_URL = 'https://open-flash.github.io/mirrors/swf-spec-19.pdf'
spec = util.spec_from_file_location('loading_inert_source', ROOT/'scripts/inspect-loading-swf.py')
inert = util.module_from_spec(spec)
spec.loader.exec_module(inert)
require, sha, ref = inert.require, inert.sha, inert.ref
BACKGROUND = [248, 243, 229]
MASTERS = (
    ('wordmark', ROOT/'assets/branding/linghu-wordmark-v1.png', (760,326), 1, 3),
    ('gourd', ROOT/'assets/native-client-ui/launcher-icon-v1/master-launcher-gourd-v1.png', (384,384), 2, 4),
)


def save(path, data, check=False):
    require(path.resolve().is_relative_to(HERE.resolve()) or path.resolve() in (DOC.resolve(),DOC_MD.resolve()),
            'Loading writer escaped its exact scope')
    if check:
        require(path.read_bytes()==data,'Read-only loading replay differs: '+str(path))
    else:
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_bytes(data)


def jsave(path, value, check=False):
    save(path,(json.dumps(value,ensure_ascii=False,indent=2)+'\n').encode('utf-8'),check)


def png(path, im, check=False):
    buf=io.BytesIO(); im.save(buf,format='PNG',optimize=True)
    save(path,buf.getvalue(),check)
    return ref(path)


class Writer:
    def __init__(self): self.bits=[]
    def u(self,n,v):
        require(0<=v<1<<n if n else v==0,'Unsigned field overflow')
        self.bits.extend((v>>shift)&1 for shift in range(n-1,-1,-1))
    def s(self,n,v):
        require(-(1<<(n-1))<=v<(1<<(n-1)) if n else v==0,'Signed field overflow')
        self.u(n,v&((1<<n)-1))
    def finish(self):
        self.bits += [0]*((-len(self.bits))%8)
        return bytes(sum(self.bits[i+j]<<(7-j) for j in range(8)) for i in range(0,len(self.bits),8))


def signed_bits(values):
    return max(1,max(abs(int(v)).bit_length()+1 for v in values))


def rect(values):
    bits=Writer(); n=signed_bits(values); bits.u(5,n)
    for value in values: bits.s(n,value)
    return bits.finish()


def matrix_bytes(m):
    a,b,c,d,tx,ty=m; bits=Writer()
    values=[round(a*65536),round(d*65536)]
    bits.u(1,1); n=signed_bits(values); bits.u(5,n)
    for value in values: bits.s(n,value)
    values=[round(b*65536),round(c*65536)]
    bits.u(1,int(any(values)))
    if any(values):
        n=signed_bits(values); bits.u(5,n)
        for value in values: bits.s(n,value)
    values=[round(tx),round(ty)]; n=signed_bits(values); bits.u(5,n)
    for value in values: bits.s(n,value)
    return bits.finish()


def alpha_bytes(alpha):
    bits=Writer(); values=[256,256,256,alpha]; n=signed_bits(values)
    bits.u(1,0);bits.u(1,1);bits.u(4,n)
    for value in values:bits.s(n,value)
    return bits.finish()


def tag(kind,payload=b''):
    n=len(payload)
    return struct.pack('<H',(kind<<6)|(n if n<63 else 63))+(struct.pack('<I',n) if n>=63 else b'')+payload


def geometry_shape(identity,bounds,fill,line,commands):
    payload=struct.pack('<H',identity)+rect(bounds)+b'\x01'+fill
    payload+=(b'\x01'+struct.pack('<H',line[0])+bytes(line[1])) if line else b'\x00'
    bits=Writer();bits.u(4,1);bits.u(4,1 if line else 0)
    x=y=0
    for command in commands:
        kind=command[0]
        if kind=='M':
            x,y=command[1:];bits.u(1,0);bits.u(5,5+(8 if line else 0));n=signed_bits([x,y]);bits.u(5,n);bits.s(n,x);bits.s(n,y);bits.u(1,1)
            if line:bits.u(1,1)
        elif kind=='L':
            end=command[1:];dx,dy=end[0]-x,end[1]-y;n=max(2,signed_bits([dx,dy]));bits.u(1,1);bits.u(1,1);bits.u(4,n-2);bits.u(1,1);bits.s(n,dx);bits.s(n,dy);x,y=end
        elif kind=='Q':
            cx,cy,ex,ey=command[1:];deltas=[cx-x,cy-y,ex-cx,ey-cy];n=max(2,signed_bits(deltas));bits.u(1,1);bits.u(1,0);bits.u(4,n-2)
            for value in deltas:bits.s(n,value)
            x,y=ex,ey
    bits.u(1,0);bits.u(5,0)
    return tag(32,payload+bits.finish())


def bitmap_shape(identity,bitmap_id,size):
    w,h=[v*20 for v in size]
    fill=bytes([65])+struct.pack('<H',bitmap_id)+matrix_bytes([20,0,0,20,0,0])
    return geometry_shape(identity,[0,w,0,h],fill,None,[('M',0,0),('L',w,0),('L',w,h),('L',0,h),('L',0,0)])


def premult_argb(picture):
    rgba=np.asarray(picture,dtype=np.uint16);a=rgba[:,:,3:4]
    return np.concatenate([a,(rgba[:,:,:3]*a+127)//255],axis=2).astype('uint8').tobytes()


def decode_argb(raw,size):
    p=np.frombuffer(raw,dtype=np.uint8).reshape(size[1],size[0],4).astype(np.uint32)
    a=p[:,:,0:1];rgb=np.minimum(255,(p[:,:,1:]*255+a//2)//np.maximum(a,1))
    return Image.fromarray(np.concatenate([rgb,a],axis=2).astype('uint8'))


def place_tag(depth,character=None,matrix=None,alpha=None,move=False):
    flags=int(move)+(2 if character is not None else 0)+(4 if matrix is not None else 0)+(8 if alpha is not None else 0)
    payload=bytes([flags])+struct.pack('<H',depth)
    if character is not None:payload+=struct.pack('<H',character)
    if matrix is not None:payload+=matrix_bytes(matrix)
    if alpha is not None:payload+=alpha_bytes(alpha)
    return tag(26,payload)


def load_art(check=False):
    assets=[]
    for name,master,size,bitmap_id,shape_id in MASTERS:
        generation=Path(str(master)+'.generation.json')
        row=json.loads(generation.read_bytes())
        require(row['file']==master.relative_to(ROOT).as_posix() and row['sha256']==sha(master.read_bytes()),'Own master generation identity differs')
        with Image.open(master) as im:
            require(im.mode=='RGBA','Own master lacks RGBA')
            native=im.convert('RGBa').resize(size,Image.Resampling.LANCZOS).convert('RGBA')
        path=HERE/'bitmap-inputs'/(name+'.png');png(path,native,check)
        raw=premult_argb(native)
        assets.append({'name':name,'master':ref(master),'masterAbsolutePath':str(master.resolve()),'generationRecord':ref(generation),
            'bitmapInput':ref(path),'bitmapId':bitmap_id,'shapeId':shape_id,'size':list(size),'premultipliedArgbSha256':sha(raw),
            'operation':'Complete original RGBA canvas -> premultiplied LANCZOS resize -> SWF premultiplied ARGB; no crop/keying/recolour',
            'actualModel':row.get('actualModel'),'actualQuality':row.get('actualQuality'),'newModelGeneration':False,'rawArgb':raw})
    return assets


def own_bytes(assets,source):
    body=bytes.fromhex(source['rectBytesHex'])+struct.pack('<HH',source['fpsRaw8_8'],15)
    body+=tag(9,bytes(BACKGROUND))
    # New native vector paper panel and five pips, no newly painted background plate.
    body+=geometry_shape(6,[-10,7290,-10,6290],bytes([0,251,247,236,255]),(20,[208,180,112,255]),
        [('M',440,0),('L',6840,0),('Q',7280,0,7280,440),('L',7280,5840),('Q',7280,6280,6840,6280),
         ('L',440,6280),('Q',0,6280,0,5840),('L',0,440),('Q',0,0,440,0)])
    radius=65
    body+=geometry_shape(5,[-75,75,-75,75],bytes([0,37,117,94,255]),(20,[206,165,71,255]),
        [('M',radius,0),('Q',radius,radius,0,radius),('Q',-radius,radius,-radius,0),
         ('Q',-radius,-radius,0,-radius),('Q',radius,-radius,radius,0)])
    for art in assets:
        w,h=art['size']
        body+=tag(36,struct.pack('<HBHH',art['bitmapId'],5,w,h)+zlib.compress(art['rawArgb'],9))
        body+=bitmap_shape(art['shapeId'],art['bitmapId'],art['size'])
    phases=[]
    for phase in range(15):
        angle=2*math.pi*phase/15
        rotation=math.radians(4)*math.sin(angle);size=118/384*(1+.018*math.cos(angle))
        a,d=size*math.cos(rotation),size*math.cos(rotation);b,c=size*math.sin(rotation),-size*math.sin(rotation)
        center_x,center_y=200,211+4*math.sin(angle)
        gourd=[a,b,c,d,center_x*20-(a+c)*384*10,center_y*20-(b+d)*384*10]
        if phase==0:
            body+=place_tag(1,6,[1,0,0,1,18*20,18*20])
            body+=place_tag(2,3,[344/760,0,0,344/760,28*20,20*20])
        body+=place_tag(3,4 if phase==0 else None,gourd,move=phase!=0)
        strengths=[]
        for pip in range(5):
            strength=round(256*(.25+.75*((1+math.cos(angle-2*math.pi*pip/5))/2)**2))
            strengths.append(strength)
            body+=place_tag(4+pip,5 if phase==0 else None,[1,0,0,1,(172+14*pip)*20,302*20] if phase==0 else None,strength,phase!=0)
        body+=tag(1)
        phases.append({'phase':phase,'timeSeconds':phase/6,'gourdMatrixBefore16_16Quantization':gourd,'pipAlphaMultiply256':strengths})
    body+=tag(0)
    return b'CWS\x06'+struct.pack('<I',len(body)+8)+zlib.compress(body,9),phases


def parse_own(data):
    e=inert.swf_envelope(data);dictionary={};bitmaps={};display={};frames=[];background=None
    require(Counter(t['type']for t in e['tags'])=={9:1,32:4,36:2,26:92,1:15,0:1},'Own exact tag census differs')
    for record in e['tags']:
        kind,payload=record['type'],record['payload']
        if kind==9:background=list(payload)
        elif kind==36:
            identity,mode,w,h=struct.unpack_from('<HBHH',payload)
            require(mode==5 and identity in (1,2),'Own bitmap definition differs')
            decoder=zlib.decompressobj();raw=decoder.decompress(payload[7:])
            require(decoder.eof and not decoder.unused_data and len(raw)==w*h*4,'Own bitmap zlib/extent differs')
            bitmaps[identity]={'size':[w,h],'rawArgb':raw,'picture':decode_argb(raw,(w,h))}
        elif kind==32:
            value=inert.shape(payload,32,allow_bitmap=True);dictionary[value['id']]=value
        elif kind==26:inert.place(payload,dictionary,display)
        elif kind==1:frames.append(json.loads(json.dumps(display)))
    require(len(frames)==15 and len(dictionary)==4 and len(bitmaps)==2 and background==BACKGROUND,'Own complete display list differs')
    return e,dictionary,bitmaps,frames,background


def render_own(dictionary,bitmaps,display,background):
    canvas=Image.new('RGBA',(400,350),tuple(background)+(255,))
    for depth in sorted(display,key=int):
        obj=display[depth];value=dictionary[obj['characterId']]
        if value['fills'][0]['type']==65:
            fill=value['fills'][0]
            require(fill['matrix']==[20,0,0,20,0,0],'Own bitmap fill matrix differs')
            im=bitmaps[fill['bitmapId']]['picture']
            a,b,c,d,tx,ty=obj['matrix'];inv=np.linalg.inv(np.array([[a,c,tx/20],[b,d,ty/20],[0,0,1]]))
            layer=im.convert('RGBa').transform((400,350),Image.Transform.AFFINE,tuple(inv[:2].ravel()),Image.Resampling.BICUBIC).convert('RGBA')
        else:
            clean_obj={k:v for k,v in obj.items()if k!='colorTransform'}
            layer,broken=inert.render_source(dictionary,{depth:clean_obj},None)
            require(broken==0,'Own vector contour is not closed')
            if 'colorTransform'in obj:
                cx=obj['colorTransform'];pixels=np.asarray(layer,dtype=np.int32)
                pixels=np.clip(np.rint(pixels*np.array(cx['multiply256'])/256+np.array(cx['add'])),0,255).astype('uint8')
                layer=Image.fromarray(pixels)
        canvas.alpha_composite(layer)
    return canvas


def reference_delivery(assets,outputs,check=False):
    records=[];lines=['# Loading逐图实际参考与变换','','本批没有调用图像模型；复用已实际打开的自有字标、玉葫芦母图与原生矢量控件。']
    for output in outputs:
        direct_assets=[a for a in assets if a['bitmapInput']['file']==output['file']] or assets
        records.append({**output,'referenceImages':[{'file':a['master']['file'],'sha256':a['master']['sha256'],
            'absolutePath':a['masterAbsolutePath'],'purpose':'既有自有字标身份' if a['name']=='wordmark' else '既有玉葫芦形象与金玉材质，完整PNG缩放/轻摆',
            'generationRecord':a['generationRecord'],
            'historicalGenerationReferencesOnly':json.loads((ROOT/a['generationRecord']['file']).read_bytes()).get('references',[]),
            'historicalReferencesWereNotNewImageInputsThisBatch':True}for a in direct_assets],
            'newBackgroundPlate':False,'newModelGeneration':False})
        if output['file'].endswith(('contact-own-15.png','preview-6fps.apng')):
            records[-1]['compositeContainsOriginalImages']=[{'file':(HERE/'decoded'/f'phase-{i:02}.png').relative_to(ROOT).as_posix(),
                'absolutePath':str((HERE/'decoded'/f'phase-{i:02}.png').resolve()),'sha256':sha((HERE/'decoded'/f'phase-{i:02}.png').read_bytes()),
                'purpose':'Own SWF display-list decoded phase at400x350'}for i in range(15)]
        lines+=['','## '+output['absolutePath']]
        for art in direct_assets:lines+=['- `'+art['masterAbsolutePath']+'`：'+('自有字标，保持全部文字与装饰' if art['name']=='wordmark' else '完整玉葫芦，缩放及轻摆，不删流苏/瓶口')]
        for member in records[-1].get('compositeContainsOriginalImages',[]):lines+=['  - 拼图/动画所含原图：`'+member['absolutePath']+'`']
        lines+=['- 原生纸色面板和五个玉色亮点：无参考图片，按当前UI金玉/米白配色用SWF矢量与颜色变换构造。']
    source_note=json.loads((HERE/'source-inspection.json').read_bytes())
    source_frames=source_note['sourceFrames']
    for picture in [*source_frames,source_note['sourceContact']]:
        record={**picture,'absolutePath':str((ROOT/picture['file']).resolve()),'referenceOnly':True,
            'sourceSwfAbsolutePath':str(inert.SOURCE.resolve()),'sourceSwfSha256':inert.SOURCE_SHA,
            'purpose':'固定源SWF的纯数据静态矢量诊断；仅核用途/阶段/尺寸，不作自有成图或原Flash精确光栅证明',
            'newModelGeneration':False}
        if picture['file']==source_note['sourceContact']['file']:
            record['compositeContainsOriginalImages']=[{**f,'absolutePath':str((ROOT/f['file']).resolve())}for f in source_frames]
        records.append(record)
        lines+=['','## '+record['absolutePath'],'- 仅供参照：`'+str(inert.SOURCE.resolve())+'`；纯数据矢量诊断，不用于自有SWF像素。']
        for member in record.get('compositeContainsOriginalImages',[]):lines+=['  - 拼图原图：`'+member['absolutePath']+'`']
    jsave(HERE/'reference-inputs.json',{'schemaVersion':1,'outputs':records,'sourceContactGeometryOnly':ref(HERE/'source-contact-15.png'),
        'sourceContactOriginalFrames':inert.source_parse()[0]['frameCount'],'originalPixelsUsedInOwnMovie':False},check)
    save(HERE/'REFERENCE_IMAGES.md',('\n'.join(lines)+'\n').encode('utf-8'),check)


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--check',action='store_true');args=parser.parse_args()
    source,dictionary,frames,placements,bg=inert.source_parse()
    source_note=json.loads((HERE/'source-inspection.json').read_bytes())
    require(source_note['source']['sha256']==inert.SOURCE_SHA and source_note['diagnosticUnclosedContourCounts']==[0]*15,'Source diagnostics differ')
    assets=load_art(args.check);movie,phase_plan=own_bytes(assets,source)
    target=HERE/'patch/Loading.swf';save(target,movie,args.check)
    own,definitions,bitmaps,timeline,background=parse_own(target.read_bytes())
    require(own['rectBytesHex']==source['rectBytesHex'] and own['fpsRaw8_8']==source['fpsRaw8_8'] and own['frameCount']==source['frameCount'],'Original stage/rate/count differs')
    for art in assets:require(bitmaps[art['bitmapId']]['rawArgb']==art['rawArgb'],'Own embedded ARGB differs from complete resized master')
    contact=Image.new('RGB',(2000,1050),tuple(BACKGROUND));draw=ImageDraw.Draw(contact);previews=[];raster=[]
    for phase,display in enumerate(timeline):
        im=render_own(definitions,bitmaps,display,background);raster.append(im)
        record=png(HERE/'decoded'/f'phase-{phase:02}.png',im,args.check)
        previews.append({'phase':phase,**record,'rgbaSha256':sha(im.tobytes()),'size':[400,350],'display':display})
        contact.paste(im.convert('RGB'),((phase%5)*400,(phase//5)*350));draw.text(((phase%5)*400+5,(phase//5)*350+5),f'own {phase:02}',fill='#735d2d')
    contact_ref=png(HERE/'contact-own-15.png',contact,args.check)
    animation=io.BytesIO();raster[0].save(animation,format='PNG',save_all=True,append_images=raster[1:],duration=[167,166,167]*5,loop=0,disposal=0,blend=0)
    save(HERE/'preview-6fps.apng',animation.getvalue(),args.check)
    clean_assets=[{k:v for k,v in a.items()if k!='rawArgb'}for a in assets]
    contract={'schemaVersion':1,'nativePath':'Loading.swf','sourceSha256':inert.SOURCE_SHA,'sourceBytes':24589,
        'sourceArchiveSha256':'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7',
        'sourceInspection':ref(HERE/'source-inspection.json'),'sourcePreviewReferenceOnly':True,'stagePixels':[400,350],'originalRectBytesHex':source['rectBytesHex'],
        'version':6,'signature':'CWS','frameRateRaw8_8':1536,'nominalFramesPerSecond':6,'frameCount':15,
        'nominalCycleSeconds':2.5,'exactSourceOnlyWhitelist':[0,1,2,9,22,26,32],
        'sourceEmbeddedScriptsImportsNamedBindingsMasksPresent':False,'externalHostControlVerified':False,
        'originalPlaybackSpeedVerified':False,'genericSwfApproval':False,'originalProgramsExecuted':False}
    jsave(HERE/'source-contract.json',contract,args.check)
    item={'nativePath':'Loading.swf',**ref(target),'sourceSha256':inert.SOURCE_SHA,'nativeFormat':'SWF/CWS6',
        'preservedRectBytesHex':source['rectBytesHex'],'stagePixels':[400,350],'frameRateRaw8_8':1536,'frameCount':15,
        'ownTagCounts':dict(Counter(t['type']for t in own['tags'])),'ownUncompressedBytes':own['fileLength'],
        'ownCompressedBytes':len(movie),'newDefinitionsContainOnlyOwnPixelsAndVectors':True,'originalDefinitionsCopied':False,
        'AS1AS2AS3ClipActionsImportsSoundVideoPresent':False,'phasePlan':phase_plan,'frames':previews,
        'visualAccepted':False,'nativeRuntimeVerified':False}
    manifest={'schemaVersion':1,'scope':'One standalone400x350 Loading.swf visual-only candidate; no client/bundle installer changes',
        'sourceContract':ref(HERE/'source-contract.json'),'items':[item],'nativeResources':1,'sourcePositions':15,'nonemptyPositions':15,
        'assets':clean_assets,'contact':contact_ref,'animatedPreview':ref(HERE/'preview-6fps.apng'),
        'entrypoint':ref(Path(__file__).resolve()),'sourceInspector':ref(ROOT/'scripts/inspect-loading-swf.py'),
        'newModelGenerationsThisBatch':0,'existingOwnGeneratedMothersReused':2,'externalHostControlVerified':False,
        'nominalLoopAuthored':True,'actualRuntimeLoopVerified':False,'visualAccepted':False,'nativeRuntimeVerified':False,'fullGameArtComplete':False}
    outputs=[{'file':r['file'],'sha256':r['sha256'],'absolutePath':str((ROOT/r['file']).resolve())}for r in [*[a['bitmapInput']for a in assets],*previews,contact_ref,ref(HERE/'preview-6fps.apng'),ref(target)]]
    reference_delivery(assets,outputs,args.check);manifest['referenceInputs']=ref(HERE/'reference-inputs.json')
    jsave(HERE/'movie-manifest.json',manifest,args.check)
    jsave(DOC,{'schemaVersion':1,'manifest':ref(HERE/'movie-manifest.json'),'sourceContract':manifest['sourceContract'],
        'nativePath':'Loading.swf','stagePixels':[400,350],'nominalFps':6,'frames':15,'nominalCycleSeconds':2.5,
        'existingOwnGeneratedMothersReused':2,'newModelGenerationsThisBatch':0,'sourceProgramsExecuted':False,
        'runtimeAndHostControlVerified':False,'visualAccepted':False,'fullGameArtComplete':False},args.check)
    text=('# 道家Q版Loading.swf候选\n\n'
        '固定源CWS6为400×350、raw8.8帧率1536即6fps、15帧。原RECT逐字节保持，名义周期2.5秒。'
        '全部71源tag及34个PlaceObject2载荷已解码；20个shape、15帧，无未解析尾和未闭合填充轮廓，'
        '没有动作、按钮、精灵、导入、命名实例或clip动作。宿主播放/停止与实际速度未运行取证。\n\n'
        '新候选只使用既有自有字标、玉葫芦PNG，完整透明画布以预乘LANCZOS缩放后编码DefineBitsLossless2的预乘ARGB；'
        '另以原生矢量构造米白金边面板和五枚循环亮点，葫芦轻摆。没有新画背景、没有新模型调用、没有复制源logo或像素。'
        'ARGB预乘有量化，不宣称透明RGB逐字节无损；Pillow相位预览不等同原Flash光栅化或运行验收。\n\n'
        '[逐成图绝对参考与用途]('+str((HERE/'REFERENCE_IMAGES.md').resolve())+') · '
        '[15相位原尺寸对照]('+str((HERE/'contact-own-15.png').resolve())+') · '
        '[名义6fps动画预览]('+str((HERE/'preview-6fps.apng').resolve())+')。\n\n'
        '[Adobe原始SWF规范与本批边界]('+str((HERE/'SWF_SPEC_NOTES.md').resolve())+')。'
        '本批不改变安装器、统一包、客户端或Git，不把教程QBV推断为视频；其他SWF未放行。用户视觉、运行及整款仍待验。\n')
    save(DOC_MD,text.encode('utf-8'),args.check)
    print(json.dumps({'manifest':ref(HERE/'movie-manifest.json'),'ownSwf':ref(target),'compressedBytes':len(movie),
        'rect':own['rectTwips'],'fps':own['fps'],'frames':len(previews),'newModelGenerations':0,'runtimeVerified':False},ensure_ascii=False))


if __name__=='__main__':main()
