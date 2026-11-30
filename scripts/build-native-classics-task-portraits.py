"""Replace only three old-hero task UI drawings using existing classic portraits.

Deterministic UI composition, not new illustration generation. Never installs a
client, executes legacy programs, edits old batches or transfers source Alpha.
"""
import argparse
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import zlib

from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parents[1]
HERE=ROOT/'assets/native-client-ui/classics-task-portraits-v1'
FONT=Path('C:/Windows/Fonts/msyh.ttc')
TARGETS={
 'object/ui/task/btn_free.img':('storage-practice','free',['sun-wukong']),
 'object/ui/task/btn_greenHand.img':('storage-practice','new',['lin-chong']),
 'object/ui/task/dlg_taskSelect.img':('storage-task-select',None,['lin-chong','sun-wukong']),
}
PIN={
 'scripts/native-ui-format.py':'44c2643eb25b28daaaa4c0f914072bf249b8bf22c4161a5ee4e4c1d46d138508',
 'scripts/native-ui-storage-task-art.py':'c945e4f3e96e4fb16afc8e67fbe596afc952515c35516b08376a4c117970ba9a',
 'assets/native-client-ui/login-v1/manifest.json':'6d789c739fdf195b7a42e57ee391765aedf132360114d088baff4326313cbfe5',
 'assets/native-client-ui/login-v1/source-contract.json':'0373891384e55730916fdb8e07c4ef2e40c149a722830af2513fccc5a496cd51',
 '.artifacts/reference-inputs/QQTang-Local-v1.3.4.zip':'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7',
}

def need(value,why):
    if not value:raise ValueError(why)

def sha(data):return hashlib.sha256(data).hexdigest()

def record(path):
    p=Path(path).resolve(strict=True);raw=p.read_bytes()
    return {'file':p.relative_to(ROOT).as_posix() if p.is_relative_to(ROOT) else p.as_posix(),
            'absolutePath':p.as_posix(),'sha256':sha(raw),'bytes':len(raw)}

def checked(entry):
    p=Path(entry['file']);p=p if p.is_absolute() else ROOT/p
    need(sha(p.read_bytes())==entry['sha256'],'Changed reference: '+str(p));return p

def load(name,path):
    spec=importlib.util.spec_from_file_location(name,ROOT/path);mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);return mod

def put(path,data,check):
    p=Path(path);need(p.resolve().is_relative_to(HERE) or p.parent==ROOT/'docs','Output escaped assigned scope')
    if check:need(p.is_file() and p.read_bytes()==data,'Readonly replay differs: '+str(p))
    else:p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
    return record(p)

def jsave(path,value,check):return put(path,(json.dumps(value,ensure_ascii=False,indent=2)+'\n').encode(),check)

def frozen(path,value,check):
    data=(json.dumps(value,ensure_ascii=False,indent=2)+'\n').encode()
    if path.exists():need(path.read_bytes()==data,'Immutable derive job differs: '+str(path));return record(path)
    need(not check,'Missing immutable derive job');return put(path,data,False)

def png(path,im,check):
    out=io.BytesIO();im.save(out,format='PNG',optimize=True);return put(path,out.getvalue(),check)

def scaled(image,size):return image.convert('RGBa').resize(size,Image.Resampling.LANCZOS).convert('RGBA')

def nine_slice(image,size,inset):
    w,h=size;edge=min(inset,w//3,h//3);sx=(0,inset,image.width-inset,image.width);sy=(0,inset,image.height-inset,image.height)
    dx=(0,edge,w-edge,w);dy=(0,edge,h-edge,h);out=Image.new('RGBA',size)
    for y in range(3):
        for x in range(3):out.alpha_composite(scaled(image.crop((sx[x],sy[y],sx[x+1],sy[y+1])),(dx[x+1]-dx[x],dy[y+1]-dy[y])),(dx[x],dy[y]))
    return out

def checker(size,dark=False):
    im=Image.new('RGBA',size,'#143e35'if dark else'#eee5cd');draw=ImageDraw.Draw(im)
    for y in range(0,size[1],8):
        for x in range(0,size[0],8):
            if (x//8+y//8)%2:draw.rectangle((x,y,x+7,y+7),fill='#1e493e'if dark else'#faf1d9')
    return im

def ui_fit_metadata(portrait,extent):
    logical=(extent[0]-8,extent[1]-20);factor=min((logical[0]-2)/portrait.width,(logical[1]-2)/portrait.height)
    sample=[max(1,round(portrait.width*factor)),max(1,round(portrait.height*factor))]
    return {'explicitPortraitCanvas':list(portrait.size),'logicalIconCanvas':list(logical),'sampleSize':sample,
            'portraitAtWithinPractice':[4+(logical[0]-sample[0])//2,(logical[1]-sample[1])//2],
            'fullPortraitCanvasPixelsDiscarded':0,'fullPortraitCanvasUniformContain':True,
            'alphaBboxFit':False,'sourceAlphaMaskUsed':False,'resampling':'Pillow premultiplied-alpha LANCZOS'}

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--check',action='store_true');args=parser.parse_args()
    for name,digest in PIN.items():need(sha((ROOT/name).read_bytes())==digest,'Pinned task dependency changed: '+name)
    codec=load('classic_task_codec','scripts/native-ui-format.py');layout=load('classic_task_old_own_layout','scripts/native-ui-storage-task-art.py')
    old=json.loads((ROOT/'assets/native-client-ui/login-v1/manifest.json').read_bytes());base=json.loads((ROOT/'assets/native-client-ui/login-v1/source-contract.json').read_bytes())
    package_path=checked(base['sourcePackage']);checked(base['sourceIndex']);package=package_path.read_bytes()
    before={i['nativePath']:i for i in old['items']};original={i['nativePath']:i for i in base['items']}
    portraits={};histories=[];reference_rows=[];portrait_refs={};master_refs={};crop_jobs={}
    for slug,role in [('sun-wukong',3),('lin-chong',15)]:
        master_folder=ROOT/'assets/characters/classics-masters-v1'/slug;meta=json.loads((master_folder/'master.json').read_bytes())
        direct=checked(meta['rawMaster']);job_path=ROOT/f'assets/native-client-ui/classics-character-portraits-v1/jobs/role-{role:02d}-derive-v1.json';job=json.loads(job_path.read_bytes())
        need(job['identityId']==slug and job['master']['sha256']==sha(direct.read_bytes()),'Frozen classic portrait crop master differs')
        with Image.open(direct)as im:
            im.load();need(im.mode=='RGBA'and im.size==(1254,1254),'Complete1254RGBA required');roi=im.crop(tuple(job['portraitBox']))
        portraits[slug]=roi;crop_jobs[slug]=record(job_path);master_refs[slug]=record(direct)
        portrait_refs[slug]=png(HERE/'portraits'/f'{slug}-explicit-roi.png',roi,args.check)
        histories.append({'identityId':slug,'master':record(direct),'masterMetadata':record(master_folder/'master.json'),
                          'generation':record(checked(meta['generation'])),'request':record(checked(meta['request'])),
                          'actualGenerationReferences':meta['actualReferences'],'explicitPortraitCropJob':record(job_path),'portraitBox':job['portraitBox']})
        reference_rows.append({'output':portrait_refs[slug],'purpose':'Explicit inherited head/hair/neck crop, intentionally omits torso and weapon; no painting edits',
                               'directImageReferences':[record(direct)],'cropJob':record(job_path)})
    paints={'panel':Image.open(ROOT/'assets/ui/window-frame.png').convert('RGBA'),
            'normal':Image.open(ROOT/'assets/ui/primary-normal.png').convert('RGBA'),
            'storage-task-free-portrait':portraits['sun-wukong'],'storage-task-new-portrait':portraits['lin-chong']}
    def no_source_alpha(*unused):raise ValueError('These three selected renderers must never read source Alpha')
    def only_own_material(selected,key):need(key in selected,'Missing own paint; old hero fallback is forbidden');return selected[key]
    layout.source_alpha=no_source_alpha;layout.material=only_own_material
    source_items=[];source_images={};old_images={};jobs=[]
    for native,(kind,label,identities)in TARGETS.items():
        src=original[native];prior=before[native];entry=src['packedIndexEntry'];start=entry['packageOffset'];end=start+entry['compressedByteLength']
        inflater=zlib.decompressobj();raw=inflater.decompress(package[start:end])+inflater.flush()
        need(inflater.eof and not inflater.unused_data and not inflater.unconsumed_tail and len(raw)==entry['rawByteLength']and sha(raw)==src['sourceSha256'],'Bounded original task resource differs')
        metadata,_=codec.inspect_native(raw,metadata_only=True);need(metadata['frameCount']==1 and metadata['directions']==1 and metadata['trailingByteLength']==0,'Unexpected original task framing')
        f=metadata['frames'][0];need(f['pixelMode']==8 and f['pixelDataOffset']==68,'Expected exact one-frameDIMG8')
        source_image=codec.decode_native_frame(raw,f);old_raw=checked(prior).read_bytes();need(old_raw[:68]==raw[:68]and len(old_raw)==len(raw),'Superseded own UI has changed source framing')
        old_image=codec.decode_native_frame(old_raw,f);stem=native.replace('/','__')[:-4]
        source_ref=png(HERE/'source'/f'{stem}-00.png',source_image,args.check)
        old_ref=png(HERE/'superseded-current'/f'{stem}-00.png',old_image,args.check)
        source_images[native]=source_ref;old_images[native]=old_ref
        source_items.append({**src,'sourceFrames':[source_ref],'nonPixelPrefixBytes':68,'nonPixelPrefixSha256':sha(raw[:68]),'sourceLoose':prior['sourceLoose'],'sourcePacked':prior['sourcePacked']})
        direct=[master_refs[s]for s in identities]+[record(ROOT/'assets/ui/primary-normal.png')]
        if label is None:direct.append(record(ROOT/'assets/ui/window-frame.png'))
        job={'schemaVersion':1,'immutableJobId':f'classics-task-{Path(native).stem}-derive-v1','nativePath':native,
             'authoredHeroIdentities':identities,'allocationMeaning':'Project UI art choice; no recovered nativeRoleID identity claim',
             'oldOwnResource':record(ROOT/prior['file']),'sourceSha256':src['sourceSha256'],'sourceReference':record(checked(src['reference'])),
             'renderer':record(ROOT/'scripts/native-ui-storage-task-art.py'),'rendererKind':kind,'labelSelector':label,
             'directImageReferences':direct,'explicitPortraitCropJobs':[crop_jobs[s]for s in identities],
             'textFont':record(FONT),'nativeFrameWindow':{'width':f['width'],'height':f['height'],'offset':f['frameOffset'],'pixelMode':8,'declaredCanvas':metadata['declaredCanvas']},
             'portraitsOpenedBeforeUseOn':'2026-11-30','sourceCurrentAndSelectedMasterImagesActuallyOpened':True,
             'operation':'Own UI layer recomposition with explicit frozen portrait crops and complete-canvas contain; no image model call',
             'sourceAlphaTransferred':False,'oldHeroFallbackForbidden':True,'imageModelCalls':0,'nativeRuntimeVerified':False}
        j=frozen(HERE/'jobs'/f'{Path(native).stem}-derive-v1.json',job,args.check);jobs.append((native,raw,metadata,j,job))
        reference_rows.append({'output':source_ref,'purpose':'Decoded original task UI, source geometry/reference only','directImageReferences':[record(checked(src['reference']))]})
        reference_rows.append({'output':old_ref,'purpose':'Superseded own task UI, historical comparison only','directImageReferences':[record(ROOT/prior['frames'][0]['file'])]})
    contract={'schemaVersion':1,'scope':'Exact three original task UI slots only','sourceArchiveSha256':PIN['.artifacts/reference-inputs/QQTang-Local-v1.3.4.zip'],
              'sourcePackage':base['sourcePackage'],'sourceIndex':base['sourceIndex'],'priorUiContract':record(ROOT/'assets/native-client-ui/login-v1/source-contract.json'),
              'items':source_items,'originalProgramsExecuted':False,'guiUsed':False,'nativeRuntimeVerified':False}
    contract_ref=jsave(HERE/'source-contract.json',contract,args.check);items=[];derivations=[];contacts=[]
    for native,raw,metadata,j,job in jobs:
        kind,label,identities=TARGETS[native];f=metadata['frames'][0];size=(f['width'],f['height'])
        picture=layout.render(kind,label,0,size,paints,FONT,nine_slice,scaled)
        output,after,decoded=codec.replace_frames(raw,{0:picture});need(output[:68]==raw[:68]and len(output)==len(raw),'Original task header/offset/nonpixel bytes changed')
        own=put(HERE/'patch'/native,output,args.check);stem=native.replace('/','__')[:-4];frame,readback=decoded[0]
        decoded_ref=png(HERE/'decoded'/f'{stem}-00.png',readback,args.check)
        fr={**decoded_ref,'index':0,'width':readback.width,'height':readback.height,'pixelMode':8,'frameOffset':f['frameOffset'],
            'decodedRgbaSha256':sha(readback.tobytes()),'alphaExtrema':list(readback.getchannel('A').getextrema())}
        prior=before[native];item={**own,'nativePath':native,'sourceSha256':prior['sourceSha256'],'frames':[fr],
              'sourceLoose':prior['sourceLoose'],'sourcePacked':prior['sourcePacked'],'supersededFile':prior['file'],'supersededSha256':prior['sha256'],
              'authoredHeroIdentities':identities,'purpose':'task-practice-choice'if label else'task-practice-selector',
              'sourceHeaderAndOffsetsPreserved':True,'sourceAlphaReused':False,'sourceRgbReused':False,'visualAccepted':False,'nativeRuntimeVerified':False}
        items.append(item)
        fits=[{'identityId':s,**ui_fit_metadata(portraits[s],size)}for s in identities]if label else[
            {'identityId':'lin-chong','practiceExtent':[100,89],'practiceAtInSelector':[55,134],**ui_fit_metadata(portraits['lin-chong'],(100,89))},
            {'identityId':'sun-wukong','practiceExtent':[112,91],'practiceAtInSelector':[198,132],**ui_fit_metadata(portraits['sun-wukong'],(112,91))}]
        derivations.append({'nativePath':native,'job':j,'nativeWindow':job['nativeFrameWindow'],'portraitFits':fits,
                            'originalHeader68BytesPreserved':True,'outputRgbaSha256':sha(readback.tobytes()),'nativeHeaderOffsetChanged':False})
        for out,purpose,members in [(decoded_ref,'New own task UI from classic hero portraits',[]),(own,'NativeDIMG container of the exact new decoded frame',[decoded_ref])]:
            reference_rows.append({'output':out,'purpose':purpose,'directImageReferences':job['directImageReferences'],'fontReferences':[record(FONT)],'members':members,'job':j})
        cell=(size[0]+16,size[1]+52);sheet=Image.new('RGBA',(cell[0]*4,cell[1]),'#eee5cd');d=ImageDraw.Draw(sheet);font=ImageFont.truetype(str(FONT),12)
        members=[]
        for col,(title,rec,dark)in enumerate([('original source',source_images[native],False),('superseded own',old_images[native],False),('new light',decoded_ref,False),('new dark',decoded_ref,True)]):
            with Image.open(checked(rec))as im:im=im.convert('RGBA')
            bg=checker(cell,dark);bg.alpha_composite(im,(8,44));sheet.alpha_composite(bg,(col*cell[0],0));d=ImageDraw.Draw(sheet)
            fill='#f4e9c8'if dark else'#234f3e';d.text((col*cell[0]+4,4),title,font=font,fill=fill)
            d.text((col*cell[0]+4,20),f'{size[0]}x{size[1]} off{f["frameOffset"]}',font=font,fill=fill);members.append({'label':title,**rec})
        for scale in (1,2):
            cr=png(HERE/'contacts'/f'{Path(native).stem}-{scale}x.png',sheet if scale==1 else sheet.resize((sheet.width*2,sheet.height*2),Image.Resampling.NEAREST),args.check)
            contacts.append({'nativePath':native,'scale':scale,'contact':cr,'members':members})
            reference_rows.append({'output':cr,'purpose':f'Technical native windows contact at{scale}x, original/old/newlight/newdark','members':members,'directImageReferences':job['directImageReferences']})
    derivation_ref=jsave(HERE/'derivations.json',{'schemaVersion':1,'items':derivations},args.check)
    refs_ref=jsave(HERE/'reference-inputs.json',{'schemaVersion':1,'newImageModelCalls':0,'directMasterHistory':histories,'perOutputReferences':reference_rows,
                                             'sourceContactsAreNewGenerationInputs':False,'fontsDistributed':False},args.check)
    manifest={'schemaVersion':1,'scope':'Three selected task UI slots: classic Sun Wukong and Lin Chong portraits replacing own old heroes',
              'sourceContract':contract_ref,'items':items,'registeredJobs':[r[3]for r in jobs],'derivations':derivation_ref,'referenceInputs':refs_ref,'nativeContacts':contacts,
              'nativePathCount':3,'nonemptyFrameCount':3,'sourceArtworkGeneration':{'newModelCalls':0,'inheritedClassicRawMasterCount':2},
              'sourceAlphaReused':False,'sourceRgbReused':False,'actualSourceRoleIdentityClaimed':False,'builder':record(Path(__file__).resolve()),
              'originalProgramsExecuted':False,'guiUsed':False,'installedToClientByThisBuilder':False,'nativeRuntimeVerified':False,'visualAccepted':False,'fullGameArtComplete':False}
    manifest_ref=jsave(HERE/'manifest.json',manifest,args.check)
    lines=['# 三处任务人像：逐成图参考','','本批新模型调用0次。仅按自有UI布局、冻结头像裁口和完整RGBA取样重组任务图；源与旧图是结构/历史对照，不传入其人物或Alpha。','']
    for row in reference_rows:
        lines += ['## '+row['output']['absolutePath'],'','用途：'+row['purpose']+'。']
        for ref in row.get('directImageReferences',[]):lines+=['- `'+ref['absolutePath']+'` — '+('原始/旧图结构与历史对照，不作新图人物像素来源。'if row['purpose'].startswith(('Decoded original','Superseded'))else'自有经典人物母版或自有面板/按钮画稿；直接像素输入。')+' SHA256 `'+ref['sha256']+'`。']
        for ref in row.get('fontReferences',[]):lines+=['- `'+ref['absolutePath']+'` — 中文标签字体，仅字形栅格化、不分发字体文件。']
        for ref in row.get('members',[]):lines+=['- 拼图/容器所含原图 `'+ref['absolutePath']+'`，SHA256 `'+ref['sha256']+'`。']
        lines+=['']
    lines+=['## 继承人物生成参考','']
    for h in histories:
        lines+=['母版 `'+h['master']['absolutePath']+'`，生成记录 `'+h['generation']['absolutePath']+'`；头像裁口 `'+h['explicitPortraitCropJob']['absolutePath']+'`。']
        request=json.loads(checked(h['request']).read_bytes());purposes={r['sha256']:r['purpose']for r in request['references']}
        for ref in h['actualGenerationReferences']:
            p=Path(ref['file']);p=p if p.is_absolute()else ROOT/p
            lines+=['- 当时实际输入 `'+p.resolve().as_posix()+'` — '+purposes[ref['sha256']]+'。SHA256 `'+ref['sha256']+'`。']
        lines+=['']
    put(HERE/'REFERENCE_IMAGES.md',('\n'.join(lines)+'\n').encode(),args.check)
    summary={'verifiedOn':'2026-11-30','manifest':manifest_ref,'sourceContract':contract_ref,'nativePaths':3,'nonemptyFrames':3,'authoredHeroIdentities':['sun-wukong','lin-chong'],
             'sourceProgramsExecuted':False,'newImageModelCalls':0,'clientInstalledByBuilder':False,'nativeRuntimeVerified':False,'fullGameArtComplete':False}
    jsave(ROOT/'docs/NATIVE_CLASSICS_TASK_PORTRAITS_20261130.json',summary,args.check)
    text=['# 经典人物任务人像：三条原生UI候选','',
          '自由练习改用孙悟空，新手任务改用林冲；选择面板同时出现两位，均属于项目作者分配，不冒称源RoleID身份。原标签、功能与点击注册位置保留，旧头像不再作为本批人物输入。',
          '', '复用自有storage/task布局代码与自有金玉面板/按钮画稿。以已冻结92角色UI任务中的显式头像裁口从完整1254RGBA取得高分辨率肖像，完整裁口等比contain，不按Alpha包围框裁切、不擦低Alpha、不借用源Alpha。下身/兵器省略仅为明示头像用途。',
          '', '精确3条路径：`object/ui/task/btn_free.img`112×91 off[0,0]；`btn_greenHand.img`100×89 off[3,2]，声明画布112×91；`dlg_taskSelect.img`368×326 off[0,0]。均为原DIMG8单帧，原前68非像素字节与全部offset/mode保持，严格EOF。原字节仅作结构依据。',
          '', '新模型调用0次；孙悟空和林冲原始生成链/实际图像输入、面板直接输入、中文字体路径/SHA与每一成图/接触图全部原图列于[逐成图参考](../assets/native-client-ui/classics-task-portraits-v1/REFERENCE_IMAGES.md)。三国志11游戏立绘及专有造型不作参考。',
          '', '`python -B scripts/build-native-classics-task-portraits.py --check`只读逐字节复现，根线程负责精确新旧SHA采用与实际客户端安装。新批不修改原renderer、旧837清单、已完成92角色UI、原PYC/INI或程序。未执行原客户端、未GUI代审，用户画面/原生运行/整款终验未完成。', '']
    put(ROOT/'docs/NATIVE_CLASSICS_TASK_PORTRAITS_20261130.md',('\n'.join(text)+'\n').encode(),args.check)
    print(json.dumps({'manifest':manifest_ref,'sourceContract':contract_ref,'nativePaths':3,'nonemptyFrames':3,'newImageModelCalls':0,'check':args.check},ensure_ascii=False))

if __name__=='__main__':main()
