"""Export one own64 ICO from its full transparent master; retain exact source framing."""
import argparse
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import zipfile
from PIL import Image,ImageDraw

ROOT=Path(__file__).resolve().parents[1]
HERE=ROOT/'assets/native-client-ui/launcher-icon-v1'
ARCHIVE=ROOT/'.artifacts/reference-inputs/QQTang-Local-v1.3.4.zip'
ARCHIVE_SHA='fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7'
SOURCE_SHA='1e1e145591bef479002988d349457c1cd7150d4ecfa7e90f29d133cf8e25857a'
MEMBER='QQTang-Local/runtime/client-patched/icon/jade.ico'
spec=importlib.util.spec_from_file_location('own_launcher_exact_ico',ROOT/'scripts/native-ico-format.py')
ico=importlib.util.module_from_spec(spec);spec.loader.exec_module(ico)

def sha(data):return hashlib.sha256(data).hexdigest()
def ref(path):
    path=path.resolve(strict=True)
    if not path.is_relative_to(ROOT):raise ValueError('Launcher reference escaped repository')
    return {'file':path.relative_to(ROOT).as_posix(),'sha256':sha(path.read_bytes())}
def put(path,data,check):
    if not path.resolve().is_relative_to(HERE.resolve()):raise ValueError('Launcher output escaped its batch')
    if check:
        if path.read_bytes()!=data:raise ValueError('Launcher byte replay differs: '+str(path))
    else:
        path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(data)
def put_json(path,data,check):put(path,(json.dumps(data,ensure_ascii=False,indent=2)+'\n').encode(),check)
def put_png(path,image,check):
    buffer=io.BytesIO();image.save(buffer,format='PNG');put(path,buffer.getvalue(),check)
    return ref(path)
def read_ref(record):
    path=(ROOT/record['file']).resolve(strict=True)
    if ref(path)!=record:raise ValueError('Launcher input changed: '+record['file'])
    return path

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--check',action='store_true');args=parser.parse_args()
    if sha(ARCHIVE.read_bytes())!=ARCHIVE_SHA:raise ValueError('Fixed launcher archive SHA differs')
    with zipfile.ZipFile(ARCHIVE) as archive:source=archive.read(MEMBER)
    if sha(source)!=SOURCE_SHA:raise ValueError('Original source ICO differs')
    source_metadata,_=ico.inspect_ico(source)
    source_image=ico.decode_ico(source)
    source_png=HERE/'source-icon-64.png'
    with Image.open(source_png) as loaded:
        if loaded.mode!='RGBA' or loaded.size!=(64,64) or loaded.tobytes()!=source_image.tobytes():
            raise ValueError('Existing source reference PNG differs from exact ICO pixels')
    contract={'schemaVersion':1,'sourceArchiveSha256':ARCHIVE_SHA,
              'reader':ref(ROOT/'scripts/native-ico-format.py'),
              'scope':'Exact single64 icon/jade.ico; PE-embedded icons and launcher executable are outside this batch',
              'items':[{'nativePath':'icon/jade.ico','sourceSha256':SOURCE_SHA,'sourcePacked':False,'sourceLoose':True,
                        'archiveMember':MEMBER,'metadata':source_metadata,'decodedReference':ref(source_png)}]}
    put_json(HERE/'source-contract.json',contract,args.check)
    job_path=HERE/'imagegen-job-launcher-gourd-01.json';job=json.loads(job_path.read_bytes())
    master=ROOT/job['motherFile'];generation_path=Path(str(master)+'.generation.json')
    generation=json.loads(generation_path.read_bytes())
    if generation['file']!=master.relative_to(ROOT).as_posix() or generation['sha256']!=sha(master.read_bytes()):
        raise ValueError('Launcher generation output SHA differs')
    submission=HERE/'submission-launcher-gourd-01-actual-20261127.json'
    prompt=HERE/'actual-prompt-launcher-gourd-01-20261127.txt'
    if json.loads(submission.read_bytes())['input']!=job['input'] or prompt.read_text(encoding='utf-8')!=job['input']['prompt']:
        raise ValueError('Launcher actual prompt/reference input differs from frozen request')
    actual_refs=[]
    for role in job['references']:
        path=Path(role['file']).resolve(strict=True)
        actual_refs.append({'absolutePath':str(path),'purpose':role['purpose'],**ref(path)})
    if [(entry['file'],entry['sha256']) for entry in generation['references']] != [(entry['file'],entry['sha256']) for entry in actual_refs]:
        raise ValueError('Launcher actual generation reference order/SHA differs')
    for field in ('prompt','submission','returnedMetadata'):read_ref(generation[field])
    if generation.get('tool')!='image_gen.imagegen' or generation.get('route')!='builtin':
        raise ValueError('Launcher mother does not have the actual builtin image record')
    with Image.open(master) as loaded:original=loaded.convert('RGBA')
    alpha=original.getchannel('A');hist=alpha.histogram()
    if min(alpha.getextrema())!=0 or not sum(hist[8:]):raise ValueError('Launcher master lacks real transparent/visible alpha')
    if any(sum(alpha.crop(box).histogram()[8:]) for box in ((0,0,original.width,3),(0,original.height-3,original.width,original.height),(0,0,3,original.height),(original.width-3,0,original.width,original.height))):
        raise ValueError('Visible launcher art intersects outer3px safety band')
    # One fixed full-canvas resample: no source-alpha mask, content-bbox crop,
    # keyed background, erased low-alpha pixels or per-part translation.
    native=original.convert('RGBa').resize((64,64),Image.Resampling.LANCZOS).convert('RGBA')
    native_png=put_png(HERE/'decoded/icon-jade-64.png',native,args.check)
    output,metadata=ico.encode_ico(native)
    if output[:62]!=source[:62] or len(output)!=len(source) or sha(output)==SOURCE_SHA:
        raise ValueError('ICO original header/length changed or source pixel bytes were reused')
    patch=HERE/'patch/icon/jade.ico';put(patch,output,args.check)
    diagnostics=[]
    for size in (32,16):
        image=native.convert('RGBa').resize((size,size),Image.Resampling.LANCZOS).convert('RGBA')
        diagnostics.append((size,image,put_png(HERE/f'diagnostics/own-{size}.png',image,args.check)))
    sheet=Image.new('RGB',(760,360),(238,232,220));draw=ImageDraw.Draw(sheet)
    for top,color in ((0,(238,232,220)),(180,(25,62,55))):
        draw.rectangle((0,top,759,top+179),fill=color)
        samples=[('source64',source_image,24),('own64',native,148),('own64 view2x',native.resize((128,128),Image.Resampling.NEAREST),272)]
        samples += [(f'64-derived diag{size}',image,left) for (size,image,_),left in zip(diagnostics,(464,624))]
        for label,image,left in samples:
            draw.text((left,top+8),label,fill=(35,67,60) if top==0 else (226,230,213))
            sheet.paste(image,(left,top+36),image)
    preview=put_png(HERE/'contact-source-own-light-dark.png',sheet,args.check)
    geometry={key:metadata['frames'][0][key] for key in ('index','width','height','frameOffset','pixelMode','empty')}
    processing={'operation':'Full-master premultiplied-alpha LANCZOS resample, then64x64 RGBA to bottom-up BGRA XOR and alpha-zero AND mask',
                'masterCanvas':list(original.size),'nativeCanvas':[64,64],'sourceHeaderPrefixBytesPreserved':62,
                'sourceMaskReused':False,'sourceAlphaReused':False,'sourceRgbReused':False,
                'wholeMasterRgbaUsed':True,'contentBboxCrop':False,'keyingOrBackgroundErasure':False,
                'sourceStructurePreserved':True,'nativeRuntimeVerified':False}
    item={'nativePath':'icon/jade.ico',**ref(patch),'sourceSha256':SOURCE_SHA,'sourcePacked':False,'sourceLoose':True,
          'nativeFormat':'ICO','frames':[{**native_png,**geometry}],
          'mother':ref(master),'generationRecord':ref(generation_path),'request':ref(job_path),
          'processing':processing,'visualAccepted':False,'nativeRuntimeVerified':False}
    manifest={'schemaVersion':1,'scope':'One own standalone64 ICO; no executable or full-UI completion claim',
              'sourceContract':ref(HERE/'source-contract.json'),'items':[item],
              'nativeResources':1,'sourcePositions':1,'nonemptyPositions':1,'previews':[preview],
              'reader':ref(ROOT/'scripts/native-ico-format.py'),'builder':ref(Path(__file__).resolve()),
              'master':ref(master),'generationRecord':ref(generation_path),'request':ref(job_path),
              'successfulReturnedImages':1,'knownToolSubmissions':1,'actualModelSideGenerationCount':None,
              'actualModel':None,'actualQuality':None,'sourceProgramsExecuted':False,
              'visualAccepted':False,'nativeRuntimeVerified':False,'fullGameArtComplete':False}
    outputs=[{'absoluteOutputPath':str(path),'output':ref(path),'references':actual_refs}
             for path in [master,patch,HERE/'decoded/icon-jade-64.png',HERE/'contact-source-own-light-dark.png',
                          HERE/'diagnostics/own-32.png',HERE/'diagnostics/own-16.png']]
    outputs[3]['diagnosticCompositeMembers']=[{'absolutePath':str(ROOT/member['file']),**member}
                                            for member in [ref(source_png),native_png,*[entry[2] for entry in diagnostics]]]
    reference_report={'schemaVersion':1,'referenceImagesRequiredAndActuallyAttached':True,
                      'frozenActualInput':ref(submission),'actualPrompt':ref(prompt),
                      'referenceOnlySourceIcon':ref(source_png),'outputs':outputs}
    put_json(HERE/'reference-inputs.json',reference_report,args.check)
    lines=['# 独立玉葫芦ICO：逐成图参考图','',
           '本批沿用本项目自有字标身份，未把旧图标的QQ堂字形作成品。仅替换独立icon/jade.ico；原EXE/PE内嵌图标、字体、启动视频和原生运行仍待验。','']
    for row in outputs:
        lines += ['## '+row['absoluteOutputPath'],'']
        lines += [f'- `{entry["absolutePath"]}` — {entry["purpose"]}' for entry in actual_refs]
        for member in row.get('diagnosticCompositeMembers',[]):lines.append(f'- 诊断拼图原图：`{member["absolutePath"]}`。')
        lines.append('')
    lines += ['母图本身全RGBA保留，整画布预乘透明LANCZOS缩至64；未按A8内容框裁剪或借旧Alpha蒙皮。ICO原62字节头/64x64/32bit-DIB/总长度保留，XOR颜色与AND透明mask均为自有像素数据。',
              '32/16仅为从本批64图派生的诊断PNG，ICO仍只有原来一个64子图；没有冒称新增系统分辨率或手游运行通过。',
              '独立回读、原尺寸明暗实际查看、安装及用户接受分别记录；此处不宣称运行或整款完成。','']
    put(HERE/'REFERENCE_IMAGES.md','\n'.join(lines).encode(),args.check)
    manifest['referenceImages']=ref(HERE/'reference-inputs.json')
    put_json(HERE/'manifest.json',manifest,args.check)
    print(json.dumps({'manifest':ref(HERE/'manifest.json'),'nativeResources':1,'nativeSize':[64,64],
                      'icoHeaderUnchanged':True,'andMaskRebuiltFromOwnAlpha':True,'sourceProgramsExecuted':False,'check':args.check}))

if __name__=='__main__':main()
