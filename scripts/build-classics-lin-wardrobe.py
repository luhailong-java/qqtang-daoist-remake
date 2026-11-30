"""Prepare and audit Lin stand clothing/hair/short-neck parts at fixed coordinates."""
import argparse
import hashlib
import io
import json
import math
from pathlib import Path
from PIL import Image,ImageDraw

ROOT=Path(__file__).resolve().parents[1]
HERE=ROOT/'assets/native-client-characters/player-pilot-v1/classics-lin-wardrobe-v1'
PRIOR=ROOT/'assets/native-client-characters/player-pilot-v1/classics-production-plan-20261129'
REGISTER=PRIOR/'source-role15/source-role15-registration-reference.json'
MASTER=ROOT/'assets/characters/classics-masters-v1/lin-chong/master-v1.png'
FOUR=PRIOR/'future-mothers/lin-chong-four-views-v1.png'
STACK=PRIOR/'local-stack-diagnostics/contact-source-new3-mixed-v1.png'
FACE=PRIOR/'future-mothers/face-stand-local-fix-01.png'
CONFIG={'cloth':([37,59],[26,18]),'hair':([26,22],[48,40]),'face-neck':([32,27],[36,36])}

def need(value,why):
    if not value:raise ValueError(why)
def sha(data):return hashlib.sha256(data).hexdigest()
def ref(path):
    p=Path(path).resolve(strict=True);need(p.is_relative_to(ROOT),'Reference escaped project');return {'file':p.relative_to(ROOT).as_posix(),'sha256':sha(p.read_bytes())}
def checked(r):
    p=Path(r.get('absolutePath',r['file']));p=p if p.is_absolute()else ROOT/p
    need(ref(p)=={k:r[k]for k in ('file','sha256')},'Changed recorded input');return p
def put(path,raw,check=False):
    need(path.resolve().is_relative_to(HERE)or path.parent==ROOT/'docs','Output escaped assigned wardrobe scope')
    if check:need(path.is_file()and path.read_bytes()==raw,'Readonly replay differs: '+str(path))
    else:path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw)
    return ref(path)
def jsave(path,data,check=False):return put(path,(json.dumps(data,ensure_ascii=False,indent=2)+'\n').encode(),check)
def frozen(path,data,check=False):return jsave(path,data,check or path.exists())
def png(path,image,check=False):
    b=io.BytesIO();image.save(b,format='PNG',optimize=True);return put(path,b.getvalue(),check)

def prepare(check=False):
    registration=json.loads(REGISTER.read_bytes());jobs=[]
    for layer,(origin,size)in CONFIG.items():
        source_layer='face'if layer=='face-neck'else layer
        resource=next(r for r in registration['standWalkResourcesDecoded']if r['nativePath']==f'object/{source_layer}/{source_layer}{11501}_stand.img')
        need(resource['nativeFrameCount']==4,'Expected exact4 source positions')
        folder=HERE/layer;cells=[];proof=[];scale=24
        sheet=Image.new('RGB',(size[0]*scale*2,size[1]*scale*2),'#eee8dc');d=ImageDraw.Draw(sheet)
        for i,s in enumerate(resource['sourceFrames']):
            p=checked(s)
            with Image.open(p)as native:
                native.load();need(native.mode=='RGBA'and list(native.size)==s['nativeSize'],'Complete source frame changed')
                need(sha(native.tobytes())==s['completeRgbaSha256'],'Complete source RGBA digest changed')
                dx,dy=s['rawOffset'][0]-origin[0],s['rawOffset'][1]-origin[1]
                need(dx>=0 and dy>=0 and dx+native.width<=size[0]and dy+native.height<=size[1],'Predeclared viewport clips sourceRGBA')
                local=Image.new('RGBA',tuple(size));local.paste(native,(dx,dy));back=local.crop((dx,dy,dx+native.width,dy+native.height))
                need(back.tobytes()==native.tobytes(),'Source fullRGBA roundtrip changed')
                local_ref=png(folder/'source-viewports'/f'frame-{i:03}.png',local,check)
                c={**s,'localRectLTRB':[dx,dy,dx+native.width,dy+native.height],'sourceFullRgbaRetained':True,'localViewportPng':local_ref};cells.append(c)
                proof.append({'frameIndex':s['frameIndex'],'originalPng':ref(p),'sourceRgbaSha256':sha(native.tobytes()),'recoveredRgbaSha256':sha(back.tobytes()),'completeSourceRgbaBytesEqual':True,'completeSourcePixels':native.width*native.height,'viewportOriginXY':origin,'viewportSize':size,'nativeRectActorLTRB':s['rawRectLTRB']})
                x,y=i%2*size[0]*scale,i//2*size[1]*scale;large=local.resize((size[0]*scale,size[1]*scale),Image.Resampling.NEAREST);sheet.paste(large,(x,y),large)
                d.rectangle((x+dx*scale,y+dy*scale,x+(dx+native.width)*scale-1,y+(dy+native.height)*scale-1),outline='#30946f',width=2)
                d.text((x+4,y+3),f'f{i} {['right','back','left','front'][i]}',fill='#234e3e')
        proof_ref=frozen(folder/'source-full-rgba-containment-proof.json',{'schemaVersion':1,'layer':layer,'sourceRegistration':ref(REGISTER),'sourceNativePath':resource['nativePath'],'predeclaredSharedViewportOrigin':origin,'predeclaredSharedViewportSize':size,'sameForAllFourDirections':True,'records':proof,'sourceAlphaMaskUsed':False,'sourceProgramsExecuted':False},check)
        guide=folder/'source-common-viewport-guide.png';guide_ref=png(guide,sheet,check)
        side=frozen(Path(str(guide)+'.source.json'),{'schemaVersion':1,'image':guide_ref,'grid':[2,2],'displayScale':scale,'members':cells,'sourceContainmentProof':proof_ref,'greenNativeRectIsReferenceOnly':True,'notOwnArt':True},check)
        refs=[{'absolutePath':str(guide),**guide_ref,'purpose':'源完整四向部件的共同local viewport和原生允许窗，只作定位/层分工，不借用旧人物形状颜色或Alpha蒙皮','sourceSidecar':side},
              {'absolutePath':str(MASTER),**ref(MASTER),'purpose':'已批新林冲独立raw母版，继承黑武冠/黑发、短黑髯与青灰金玉衣袍身份'},
              {'absolutePath':str(FOUR),**ref(FOUR),'purpose':'已真实出图的林冲右/背/左/前四向样貌、衣饰与黑冠参考，不冒充原生注册'},
              {'absolutePath':str(STACK),**ref(STACK),'purpose':'当前固定100坐标三层和缺口诊断，只看新3层与衣领/发/短颈待补关系；源/旧5层混合行不作身份目标'}]
        if layer=='face-neck':refs.append({'absolutePath':str(FACE),**ref(FACE),'purpose':'本次唯一编辑对象：已通过原生窗的四向林冲肤色脸/短髯；保留眉眼嘴髯，只在下颌后补短颈至原face允许y61','sourceSidecar':ref(Path(str(FACE)+'.generation.json'))})
        if layer=='cloth':
            detail=('只绘制林冲的青灰/深蓝极短衣袍部件：象牙金边交领、简化云纹肩缘、朱砂窄腰结，短圆袖自然贴身。源侧向18×16，背/前24×15逻辑窗，只画衣、不画头脸/头发/手掌/腿/兵器/帽。衣领须达到本格原窗最高允许y60或y61，下摆到y75，不能在原窗上方偷偷画长脖子。前背宽与侧面窄按第1张，袖口轮廓不得宽过本格绿框。后背有象牙金边云纹短肩覆，前襟交领、朱砂窄腰带；简化成小尺寸清楚色块，不画大袍摆扩出框。')
        elif layer=='hair':
            detail=('只绘制林冲的整套黑发与紧凑乌色武冠：黑褐发束、乌冠象牙金边和小玉饰，后脑青灰束带压短，前额梳开的发线和鬓角。此默认角色没有独立cap槽，乌冠必须全部和黑发一起落在本格原hair窗内。原发窗约38–44×35–36逻辑像素，不能把冠往上画出框。前/侧脸孔区域真实透明，须露出新底层眼眉脸；背向只有黑后发与短束带。只画发冠，不画肤色头壳、耳、五官、胡须、衣服、眼镜或枪。发下缘只在允许位置沿后颈收束，不在正面y59之后画越界束带。')
        else:
            detail=('真实编辑第5张四向脸母图。只修它原source face窗内下方的短颈连接：保持既有脸、眼眉嘴、短黑髯、暖肤色、尺寸、位置和右/背/左/前关系完全一致；在现下颌y58附近自然连出2–3逻辑像素高的短肤色颈，向下到原face允许的y61，尤其正面补y59–60空行。侧面颈在下颌后方收窄，前/背颈居中宽约6–8逻辑像素，不能变长脖子或挪动头。只在当前头脸下缘补这小段真实绘画，不能整体放大/移动既有脸、不能代码填色或增加衣领。四格颈均必须在原face绿窗内到y61为止。仍不画头发、帽、眼镜、衣服或兵器；背向无五官。')
        ratio=f'{size[0]}:{size[1]}'
        prompt=(f'制作原客户端林冲stand四向的独立{layer}图层，严格固定注册的高分辨率透明RGBA部件图。第1张为事先固定的共同局部视窗，每格{size[0]}×{size[1]}逻辑像素，对应演员100坐标原点{origin}。输出整张长宽比严格{ratio}，恰好2列2行等格；四格按右、背、左、前，不是动作序列。每格与第1张同一取景和相对位置，不按主体包围盒自动缩放或居中。保持宽阔透明外侧，所有可见艺术都在本格绿框内，绿框/字/纸底一律不输出。第2张和第3张只定新林冲身份与材质，第4张只看新3层及断层，不能沿用旧红发/眼镜身份。\n'+detail+'\n'+'\n'.join(f'格{i+1}方向{["right","back","left","front"][i]}，允许局部rect{c["localRectLTRB"]}，原actor rect{c["rawRectLTRB"]}。'for i,c in enumerate(cells))+'\n原生窗外必须真正透明，不留发丝、光雾、阴影或飘带。不要画完整人物、网格、文字、水印、灰白棋盘底，不参考三国志11游戏造型。保持本项目道家Q版温润精细手绘，真正透明背景。')
        ident='classic-lin-stand-'+layer+'-01';mother=folder/'mother-01.png'
        job={'schemaVersion':1,'id':ident,'kind':'native-layer-part','layer':layer,'nativePath':resource['nativePath'],'sourceCells':cells,
             'sourceContainmentProof':proof_ref,'productionViewport':{'actorOriginXY':origin,'logicalSize':size,'sameForEveryCell':True,'inverse':'One complete whole-page uniform inverse to2x2 logical grid; equal cells copied at fixed actororigin before original native-window gate'},
             'references':refs,'input':{'prompt':prompt,'referenced_image_paths':[r['absolutePath']for r in refs],'transparent_background':True},
             'requestedEditSource':str(FACE)if layer=='face-neck'else None,'motherFile':mother.relative_to(ROOT).as_posix(),'nativeRegistrationVerified':False,'nativeRuntimeVerified':False,'fullCharacterComplete':False}
        job_path=folder/('imagegen-job-'+ident+'.json');job_ref=frozen(job_path,job,check);jobs.append({'layer':layer,'job':job_ref,'absolutePath':str(job_path),'motherFile':job['motherFile']})
    index=frozen(HERE/'image-jobs.json',{'schemaVersion':1,'jobs':jobs,'frozenPreparationDate':'2026-11-30','preparedRequests':3,'initialCalls':0},check)
    return {'index':index,'jobs':jobs}

def audit(check=False):
    index=json.loads((HERE/'image-jobs.json').read_bytes());reports=[]
    for row in index['jobs']:
        job_path=checked(row['job']);job=json.loads(job_path.read_bytes());mother=ROOT/job['motherFile']
        if not mother.exists():continue
        generation_path=Path(str(mother)+'.generation.json');generation=json.loads(generation_path.read_bytes());need({k:generation[k]for k in ('file','sha256')}==ref(mother),'Raw mother SHA differs')
        submission=json.loads(checked(generation['submission']).read_bytes());need(submission['input']==job['input'],'Actual input differs');checked(generation['prompt']);checked(generation['returnedMetadata'])
        for r,a in zip(job['references'],generation['references'],strict=True):need(ref(checked(r))=={k:a[k]for k in ('file','sha256')},'Actual reference differs')
        origin=job['productionViewport']['actorOriginXY'];size=job['productionViewport']['logicalSize'];folder=HERE/job['layer']/'audit';fail=[];cells=[]
        with Image.open(mother)as im:
            im.load();need(im.mode=='RGBA','Mother must be genuineRGBA');alpha=im.getchannel('A');aspect=im.width*size[1]==im.height*size[0]
            if not aspect:fail.append('actual-aspect-differs-from-predeclared-common-viewport')
            if alpha.getextrema()[0]!=0:fail.append('no-real-transparent-background')
            if aspect:
                logical_grid=im.convert('RGBa').resize((size[0]*2,size[1]*2),Image.Resampling.LANCZOS).convert('RGBA');grid_ref=png(folder/'whole-mother-uniform-logical-grid.png',logical_grid,check)
                for i,s in enumerate(job['sourceCells']):
                    cw,ch=im.width/2,im.height/2;x,y=i%2*cw,i//2*ch;rectangle=(math.floor(x),math.floor(y),math.ceil(x+cw),math.ceil(y+ch));raw=im.crop(rectangle);raw_ref=png(folder/f'cell-{i:03}-complete-raw-envelope.png',raw,check)
                    a=raw.getchannel('A');w,h=raw.size;edge=sum(sum(a.crop(r).histogram()[8:])for r in[(0,0,w,1),(0,h-1,w,h),(0,0,1,h),(w-1,0,w,h)])
                    gx,gy=i%2*size[0],i//2*size[1];local=logical_grid.crop((gx,gy,gx+size[0],gy+size[1]));actor=Image.new('RGBA',(100,100));actor.paste(local,tuple(origin));actor_ref=png(folder/f'cell-{i:03}-complete-logical100.png',actor,check)
                    aa=actor.getchannel('A');hist=aa.histogram();inside=aa.crop(tuple(s['rawRectLTRB'])).histogram();outside=sum(hist[8:])-sum(inside[8:]);low=sum(hist[1:8])-sum(inside[1:8]);problems=[]
                    if edge:problems.append('raw-cell-A8-boundary-contact')
                    if outside:problems.append('A8-outside-original-native-window')
                    if not sum(hist[8:]):problems.append('empty-required-layer')
                    cells.append({'frameIndex':i,'direction':['right','back','left','front'][i],'completeRawEnvelope':raw_ref,'completeLogical100':actor_ref,'rawAlpha8BoundaryPixels':edge,'sourceNativeRectLTRB':s['rawRectLTRB'],'logicalAlpha8PixelsOutsideNativeWindow':outside,'logicalLowAlpha1to7PixelsOutsideNativeWindow':low,'logicalAlpha8Bounds':aa.point(lambda n:255 if n>=8 else 0).getbbox(),'failures':problems,'technicalPass':not problems})
            report={'schemaVersion':1,'job':ref(job_path),'mother':ref(mother),'generation':ref(generation_path),'motherSize':list(im.size),'alphaExtrema':list(alpha.getextrema()),'aspectExact':aspect,'viewport':job['productionViewport'],'wholeMotherUniformGrid':grid_ref if aspect else None,'wholePageUniformInverse':True,'noBboxOrPerFrameFit':True,'cells':cells,'failures':fail,'nativeWindowGatePass':not fail and len(cells)==4 and all(c['technicalPass']for c in cells),'semanticGateNotInferredFromWindowGate':True,'nativeExports':0,'nativeRuntimeVerified':False,'fullCharacterComplete':False}
        rr=jsave(folder/'technical-audit.json',report,check);reports.append(rr)
    jsave(HERE/'audit-index.json',{'schemaVersion':1,'reports':reports,'returnedMothers':len(reports),'nativeExports':0,'nativeRuntimeVerified':False},check)
    return {'returnedMothers':len(reports),'reports':reports}

def normalize_cloth(check=False):
    """Exact single-column full-page padding, separately from the frozen raw FAIL."""
    folder=HERE/'cloth/padded-normalization-v1';mother=HERE/'cloth/mother-01.png';job_path=HERE/'cloth/imagegen-job-classic-lin-stand-cloth-01.json';job=json.loads(job_path.read_bytes())
    need(sha(mother.read_bytes())=='abca7474995fb6f72a9686f710bd6bbd3b4dfef2bad844155ea9a0a238a4b922','Single-column padding is only authorized for this exact actual cloth return')
    old_fail=HERE/'cloth/audit/technical-audit.json';need(not json.loads(old_fail.read_bytes())['aspectExact'],'Preserve original strict aspect failure')
    with Image.open(mother)as raw:
        raw.load();need(raw.mode=='RGBA'and raw.size==(1507,1044),'Exact raw size differs');padded=Image.new('RGBA',(1508,1044));padded.paste(raw,(0,0));recovered=padded.crop((0,0,1507,1044))
        need(recovered.tobytes()==raw.tobytes(),'Raw fullRGBA changed while padding');need(padded.crop((1507,0,1508,1044)).getchannel('A').getextrema()==(0,0),'Added column is not entirely transparent')
        a=raw.getchannel('A');outer=sum(sum(a.crop(r).histogram()[8:])for r in[(0,0,1507,1),(0,1043,1507,1044),(0,0,1,1044),(1506,0,1507,1044)])
        middle=sum(sum(a.crop(r).histogram()[8:])for r in[(753,0,755,1044),(0,521,1507,523)])
        policy={'schemaVersion':1,'authorization':'Root explicitly authorized exact complete-canvas right1px transparent padding for this actual raw return on2026-11-30',
                'rawMaster':ref(mother),'rawSize':[1507,1044],'paddedSize':[1508,1044],'rawPlacement':[0,0],'addedTransparentColumnsLTRB':[0,0,1,0],
                'completeOriginalRgbaBytesEqual':True,'rawRgbaSha256':sha(raw.tobytes()),'recoveredRgbaSha256':sha(recovered.tobytes()),'newColumnAlphaExtrema':[0,0],
                'rawRequestedAspectStillWarn':True,'originalStrictFailure':ref(old_fail),'rawOuterBoundaryAlpha8Pixels':outer,'rawMiddleBoundaryEnvelopeAlpha8Pixels':middle,
                'uniformLogicalGrid':[52,36],'commonRawPixelsPerLogicalPixel':29,'allFourCellsSameUniformInverse':True,'subjectBboxFitUsed':False,'artPixelsErased':False,'sourceAlphaMaskUsed':False}
        policy_ref=frozen(folder/'normalization-policy.json',policy,check);padded_ref=png(folder/'complete-padded-mother.png',padded,check)
        logical=padded.convert('RGBa').resize((52,36),Image.Resampling.LANCZOS).convert('RGBA');grid_ref=png(folder/'complete-uniform-logical-grid.png',logical,check);rows=[]
        for i,s in enumerate(job['sourceCells']):
            x,y=i%2*26,i//2*18;local=logical.crop((x,y,x+26,y+18));actor=Image.new('RGBA',(100,100));actor.paste(local,(37,59));r=png(folder/f'cell-{i:03}-complete-logical100.png',actor,check)
            alpha=actor.getchannel('A');hist=alpha.histogram();inside=alpha.crop(tuple(s['rawRectLTRB'])).histogram();outside=sum(hist[8:])-sum(inside[8:]);low=sum(hist[1:8])-sum(inside[1:8])
            rows.append({'frameIndex':i,'completeLogical100':r,'sourceNativeRectLTRB':s['rawRectLTRB'],'logicalAlpha8PixelsOutsideNativeWindow':outside,'logicalLowAlpha1to7PixelsOutsideNativeWindow':low,'logicalAlpha8Bounds':alpha.point(lambda n:255 if n>=8 else 0).getbbox(),'technicalPass':outside==0})
        report={'schemaVersion':1,'rawMother':ref(mother),'paddedMother':padded_ref,'normalizationPolicy':policy_ref,'uniformLogicalGrid':grid_ref,'originalRawAspectFailureRetained':True,'cells':rows,'nativeWindowGatePass':outer==middle==0 and all(r['technicalPass']for r in rows),'semanticPassNotImplied':True,'nativeExports':0}
    return jsave(folder/'technical-audit.json',report,check)

def stack(check=False):
    """Diagnostic only: retain all new art, including hair that failed its window."""
    old=json.loads((PRIOR/'local-stack-diagnostics/diagnostic-provenance.json').read_bytes());hair=json.loads((HERE/'hair/audit/technical-audit.json').read_bytes());face=json.loads((HERE/'face-neck/audit/technical-audit.json').read_bytes());cloth=json.loads((HERE/'cloth/padded-normalization-v1/technical-audit.json').read_bytes())
    contact=Image.new('RGB',(1600,840),'#eee8dc');d=ImageDraw.Draw(contact);d.text((6,3),'New3 before / New5 diagnostic only: HAIR WINDOW FAIL, no legs/feet/default-accessory handling',fill='#244e3e');members=[]
    for i,prior in enumerate(old['members']):
        baseline=Image.open(checked(prior['newThreePartsOnly'])).convert('RGBA');parts={r['layer']:r for r in prior['ownLogicalParts']};parts['face']=face['cells'][i]['completeLogical100'];parts['cloth']=cloth['cells'][i]['completeLogical100'];parts['hair']=hair['cells'][i]['completeLogical100']
        actor=Image.new('RGBA',(100,100));layer_rows=[];top=Image.new('RGBA',(100,100));bottom=Image.new('RGBA',(100,100))
        for layer in ['body','cloth','head','face','hair']:
            p=checked(parts[layer]);im=Image.open(p).convert('RGBA');actor.alpha_composite(im);(top if layer in ('head','face','hair')else bottom).alpha_composite(im);layer_rows.append({'layer':layer,**ref(p),'absolutePath':str(p)})
        bounds=lambda im:im.getchannel('A').point(lambda n:255 if n>=8 else 0).getbbox()
        tb,bb=bounds(top),bounds(bottom);gap=max(0,bb[1]-tb[3])
        for row,im in enumerate([baseline,actor]):
            big=im.resize((400,400),Image.Resampling.NEAREST);contact.paste(big,(i*400,row*420+24),big)
        actor_ref=png(HERE/'stack-diagnostics'/f'new-five-parts-{i:03}.png',actor,check)
        members.append({'frameIndex':i,'direction':['right','back','left','front'][i],'priorThree':prior['newThreePartsOnly'],'newFiveDiagnostic':actor_ref,'layers':layer_rows,'upperHeadFaceHairAlpha8Bounds':tb,'lowerBodyClothAlpha8Bounds':bb,'remainingFullEmptyRowsBetweenHeadAndClothes':gap,'hairWindowPass':hair['cells'][i]['technicalPass'],'newFaceNeckWindowPass':face['cells'][i]['technicalPass']})
    contact_ref=png(HERE/'stack-diagnostics/contact-before3-new5.png',contact,check)
    report={'schemaVersion':1,'contact':contact_ref,'members':members,'completeNewLayersOnly':True,'oldHeroLayersMixed':False,'mouthLayerIncluded':False,'legFootLayersIncluded':False,
            'allPartsAtUnchanged100ActorCoordinates':True,'noGeneratedPartClippedToHideFailure':True,'hairNativeWindowGatePass':hair['nativeWindowGatePass'],'clothAfterPaddingNativeWindowGatePass':cloth['nativeWindowGatePass'],'faceShortNeckNativeWindowGatePass':face['nativeWindowGatePass'],
            'wholeClassicStandSemanticPass':False,'reason':'Hair still exceeds original windows; cloth is low/small and neck must be assessed for the actual remaining gap; legs/feet and default glasses decision are absent. This is not a complete registered stand actor.','nativeExports':0,'nativeRuntimeVerified':False,'fullCharacterComplete':False}
    return jsave(HERE/'stack-diagnostics/semantic-provenance.json',report,check)

def catalogue(check=False):
    """Per-output actual image inputs and source-contact complete membership."""
    index=json.loads((HERE/'image-jobs.json').read_bytes());outputs=[];actual=[]
    for row in index['jobs']:
        job_path=checked(row['job']);job=json.loads(job_path.read_bytes());layer=job['layer'];folder=HERE/layer;mother=ROOT/job['motherFile']
        generation=Path(str(mother)+'.generation.json');need(generation.exists(),'All three actual returns required for catalogue')
        actual.append({'layer':layer,'job':ref(job_path),'mother':ref(mother),'generation':ref(generation),'actualReferences':job['references']})
        for p in sorted(folder.rglob('*.png')):
            members=[]
            if p.parent.name=='source-viewports':
                frame=int(p.stem.split('-')[-1]);s=job['sourceCells'][frame];references=[{**ref(checked(s)),'absolutePath':str(checked(s)),'purpose':'Complete sourceRGBA technical containment only; original pixels are not transferred into own art'}]
                method='Copy complete originalRGBA at predeclared localoffset, no Alpha mask'
            elif p.name=='source-common-viewport-guide.png':
                references=[{**ref(checked(s)),'absolutePath':str(checked(s)),'purpose':'Complete original source component, exact frame coordinates/layer responsibility only'}for s in job['sourceCells']]
                members=[{'originalSource':{**ref(checked(s)),'absolutePath':str(checked(s))},'localViewportPng':s['localViewportPng'],'frameIndex':s['frameIndex'],'localRectLTRB':s['localRectLTRB']}for s in job['sourceCells']]
                method='Technical2x2 source reference composite, NEAREST24x with green rectangle/labels; not own art'
            else:
                references=job['references'];method='Actual builtin returned originalPNG'if p==mother else'Complete generatedRGBA technical derivative at one shared coordinate transform; no new image-model call'
                if p!=mother:members=[{'actualRawMother':{**ref(mother),'absolutePath':str(mother)}}]
            outputs.append({'output':{**ref(p),'absolutePath':str(p)},'method':method,'actualImageReferences':references,'compositeMembers':members,'rawGeneration':ref(generation)if p.name!='source-common-viewport-guide.png'and p.parent.name!='source-viewports'else None})
    semantic=json.loads((HERE/'stack-diagnostics/semantic-provenance.json').read_bytes())
    for p in sorted((HERE/'stack-diagnostics').glob('*.png')):
        if p.name=='contact-before3-new5.png':members=[r['newFiveDiagnostic']for r in semantic['members']]+[r['priorThree']for r in semantic['members']]
        else:members=semantic['members'][int(p.stem.split('-')[-1])]['layers']
        refs=[]
        for r in members:
            path=checked(r);refs.append({**ref(path),'absolutePath':str(path),'purpose':'Complete new-only logical100 layer/actor at original coordinates; failed hair clipping remains visible, not adopted'})
        outputs.append({'output':{**ref(p),'absolutePath':str(p)},'method':'New-only technical composite at unchanged100 coordinates; no source/old character layers','actualImageReferences':refs,'compositeMembers':members})
    rr=jsave(HERE/'reference-inputs.json',{'schemaVersion':1,'selectedActualImagegenReturns':actual,'actualBuiltinCalls':3,'rawModelAndQualityUndisclosed':True,'perOutputReferences':outputs,'unselectedOldLayerPixelsTransferred':False},check)
    lines=['# 林冲衣发与短颈：逐成图参考','','本批实际builtin调用3次；三次生成前均实际打开并附加所列4/4/5张图。source guide只定坐标/层职责，未作sourceAlpha蒙皮；原模型/质量未披露，null。所有原raw与失败报告保留。','']
    for row in outputs:
        lines+=['## '+row['output']['absolutePath'],'','处理：'+row['method']+'。']
        for r in row['actualImageReferences']:lines+=['- `'+r['absolutePath']+'` — '+r['purpose']+'。SHA256 `'+r['sha256']+'`。']
        for m in row['compositeMembers']:
            for key in ('originalSource','localViewportPng','actualRawMother'):
                if key in m:
                    path=checked(m[key]);lines+=['- 拼图/派生所含原图 `'+str(path)+'`（'+key+'），SHA256 `'+ref(path)['sha256']+'`。']
            if 'file'in m:
                path=checked(m);lines+=['- 拼图所含完整原图 `'+str(path)+'`，SHA256 `'+ref(path)['sha256']+'`。']
        lines+=['']
    mr=put(HERE/'REFERENCE_IMAGES.md',('\n'.join(lines)+'\n').encode(),check)
    cloth=json.loads((HERE/'cloth/padded-normalization-v1/technical-audit.json').read_bytes());hair=json.loads((HERE/'hair/audit/technical-audit.json').read_bytes());face=json.loads((HERE/'face-neck/audit/technical-audit.json').read_bytes())
    summary={'schemaVersion':1,'verifiedOn':'2026-11-30','actualBuiltinCalls':3,'actualRawReturns':[r['mother']for r in actual],'references':rr,'referenceMarkdown':mr,
             'predeclaredLocalViewports':CONFIG,'sourceCompleteRgbaRoundtripsPassed':12,'originalClothAspectFailureRetained':True,'clothRight1TransparentColumnFullRgbaPreserved':True,
             'clothAfterWholePageNormalizationWindowPass':cloth['nativeWindowGatePass'],'hairWindowPass':hair['nativeWindowGatePass'],'hairOutsideAlpha8Pixels':[r['logicalAlpha8PixelsOutsideNativeWindow']for r in hair['cells']],
             'faceNeckWindowPass':face['nativeWindowGatePass'],'faceNeckActualAlpha8Bounds':[r['logicalAlpha8Bounds']for r in face['cells']],
             'newOnlyStack':ref(HERE/'stack-diagnostics/semantic-provenance.json'),'actualStackContactOpened':ref(HERE/'stack-diagnostics/contact-before3-new5.png'),
             'semanticObservation':'Hair and collar match Lin identity as isolated parts, but the fixed new-only stack still visibly separates head and coat. Actual new face A8 ends at59 rather than required62. Hair3 directions exceed original windows. No leg/foot/default-glasses resolution included.',
             'wholeStandSemanticPass':False,'nativeExports':0,'originalProgramsExecuted':False,'guiUsed':False,'nativeRuntimeVerified':False,'fullCharacterComplete':False,'builder':ref(Path(__file__).resolve())}
    jsave(ROOT/'docs/CLASSICS_LIN_WARDROBE_20261130.json',summary,check)
    text=['# 林冲stand衣发与短颈：真实试制与接续','',
          '本批实际builtin生成3张：青灰金玉短袍、黑发乌冠、既有私有脸的短颈真实编辑。每次实际重新打开4/4/5张匹配图并附加；全部源RGBA、不可变请求、prompt/submission/result/raw及sidecar保留。模型和质量未知，不作猜测。[逐成图参考绝对路径、用途与拼图全部原图](../assets/native-client-characters/player-pilot-v1/classics-lin-wardrobe-v1/REFERENCE_IMAGES.md)。',
          '', '共同local viewport在生成前固定：cloth26×18原点[37,59]；hair48×40原点[26,22]；face36×36原点[32,27]。12个完整源PNG逐字节RGBA往返证明通过，分别1296、5788、4356源像素。未用生成bboxfit、逐帧移动或源Alpha蒙皮。默认stand没有独立cap槽，黑武冠随私有hair绘制。',
          '', 'cloth实际1507×1044，比请求13:9少1列，原strict aspect失败保留。获root明确技术许可后仅在整页右侧新增1列真正透明，得到1508×1044；完整1507RGBA逐字节不变，原raw外缘和中线包络A≥8均0，全4格统一29倍逆变换。归一化后cloth4向窗外A≥8为0，但衣领实际偏低/小，不能以尺寸门禁替代整人语义。',
          '', 'hair实际1374×1145，精确6:5；四向A≥8越窗为13/20/12/0，前三向仍失败，完整失败像素保留，没有裁掉再报通过。face短颈实际1254方图，4向窗外A≥8均0，原眉眼/短髯仍可辨；实际A8下边界仍是59，没有达到原face允许y61的连接目标。',
          '', '实际打开new-only5层叠图，头和衣仍明显分离，hair前三向有越窗，腿足和黑眼镜处理未包含。完整stand语义失败，原生导出0；不以旧层混合当新林冲、不改offset/窗口。接续须真实上提/扩充衣领到其原允许y60/61、真实补私有短颈到y61，并真实修hair前三向；原失败记录和本批3返回保留，不超本轮3次调用。',
          '', '`python -B scripts/build-classics-lin-wardrobe.py --prepare --check`、`--audit --check`、`--normalize-cloth --check`、`--stack --check`、`--catalogue --check`只读重放各阶段。原脚本/旧7返回未改；未操作Git/客户端/聚合包/配置，未GUI、未原程序。', '']
    put(ROOT/'docs/CLASSICS_LIN_WARDROBE_20261130.md',('\n'.join(text)+'\n').encode(),check)
    return{'actualBuiltinCalls':3,'referenceOutputs':len(outputs),'nativeExports':0,'wholeStandSemanticPass':False}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--prepare',action='store_true');p.add_argument('--audit',action='store_true');p.add_argument('--normalize-cloth',action='store_true');p.add_argument('--stack',action='store_true');p.add_argument('--catalogue',action='store_true');p.add_argument('--check',action='store_true');a=p.parse_args();need(a.prepare or a.audit or a.normalize_cloth or a.stack or a.catalogue,'Choose an operation')
    operation=prepare if a.prepare else normalize_cloth if a.normalize_cloth else stack if a.stack else catalogue if a.catalogue else audit
    print(json.dumps(operation(a.check),ensure_ascii=False))

if __name__=='__main__':main()
