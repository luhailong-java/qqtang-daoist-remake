"""Versioned genuine fixes, retaining the initial three returns and audits."""
import argparse
import importlib.util
import json
from pathlib import Path
from PIL import Image,ImageDraw

ROOT=next(p for p in Path(__file__).resolve().parents if(p/'scripts/native-ui-format.py').is_file())
INITIAL=ROOT/'assets/native-client-characters/player-pilot-v1/classics-lin-wardrobe-v1'
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('lin_wardrobe_fixed_algorithm',ROOT/'scripts/build-classics-lin-wardrobe.py')
b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b);b.HERE=HERE

def prepare(check=False):
    jobs=[]
    old_face_path=INITIAL/'face-neck/imagegen-job-classic-lin-stand-face-neck-01.json';old_face=json.loads(old_face_path.read_bytes())
    face_report=json.loads((INITIAL/'face-neck/audit/technical-audit.json').read_bytes());origin=[32,27];size=[36,36];scale=24
    guide=Image.new('RGB',(1728,1728),'#eee8dc');d=ImageDraw.Draw(guide);members=[]
    for i,cell in enumerate(face_report['cells']):
        path=b.checked(cell['completeLogical100']);im=Image.open(path).convert('RGBA');local=im.crop((32,27,68,63));large=local.resize((864,864),Image.Resampling.NEAREST)
        x,y=i%2*864,i//2*864;guide.paste(large,(x,y),large);s=old_face['sourceCells'][i];r=s['localRectLTRB']
        d.rectangle((x+r[0]*scale,y+r[1]*scale,x+r[2]*scale-1,y+r[3]*scale-1),outline='#218d63',width=3)
        for row in [59,60,61]:
            yy=y+(row-27)*scale;d.line((x+4,yy,x+859,yy),fill='#ce9b2d',width=2);d.text((x+5,yy-12),f'actor y{row}',fill='#9b312a')
        target=[47,58,54,62];local_target=[target[0]-32,target[1]-27,target[2]-32,target[3]-27]
        d.rectangle((x+local_target[0]*scale,y+local_target[1]*scale,x+local_target[2]*scale-1,y+local_target[3]*scale-1),outline='#c92f35',width=4)
        d.text((x+4,y+4),f'f{i} target short-neck red rect; green original native window',fill='#264d3e')
        members.append({'frameIndex':i,'currentCompleteLogical100':b.ref(path),'sourceNativeWindowActorLTRB':s['rawRectLTRB'],'targetShortNeckActorLTRB':target,'currentFaceAlpha8Bounds':cell['logicalAlpha8Bounds']})
    guide_path=HERE/'face-neck/current-gap-target-guide.png';guide_ref=b.png(guide_path,guide,check)
    side=b.frozen(Path(str(guide_path)+'.source.json'),{'schemaVersion':1,'image':guide_ref,'grid':[2,2],'localViewportOrigin':[32,27],'localViewportSize':[36,36],'displayScale':24,'members':members,'annotationOnlyNotOwnArt':True,'linesAndRedRectMustNeverAppearInOutput':True},check)
    for layer in ['hair','face-neck']:
        old_path=INITIAL/layer/f'imagegen-job-classic-lin-stand-{layer}-01.json';old=json.loads(old_path.read_bytes());actual=INITIAL/layer/'mother-01.png';source_guide=INITIAL/layer/'source-common-viewport-guide.png'
        refs=[{'absolutePath':str(actual),**b.ref(actual),'purpose':'唯一真实编辑对象：首轮已真实返回的完整四向部件，不覆盖原图','sourceSidecar':b.ref(Path(str(actual)+'.generation.json'))}]
        if layer=='face-neck':
            refs += [{'absolutePath':str(guide_path),**guide_ref,'purpose':'纯诊断注释guide：绿框原face窗、actor59/60/61横线、红框短颈目标；只是定位图，不将标记像素带进成品','sourceSidecar':side},
                     {'absolutePath':str(b.MASTER),**b.ref(b.MASTER),'purpose':'已批林冲raw母版的肤色/神态/短髯身份；不按整人构图重排部件'},
                     {'absolutePath':str(source_guide),**b.ref(source_guide),'purpose':'完整source face共同viewport，四向同原点[32,27]、同36方；原RGBA已完整往返证明','sourceSidecar':b.ref(Path(str(source_guide)+'.source.json'))}]
            prompt=('真实编辑第1张四向脸图，保留所有原头脸、眉眼鼻嘴、短黑髯、方向、大小和位置。第2张只作定位说明：绿框=原face允许窗，金线=actor y59/60/61，红框=当前缺失的窄短颈目标区域。你上一版虽然画了颈，但它仍在原下颌/短髯的高度内，没有往下到真实目标；这次必须在现下巴以下新增一小段温暖肤色颈柱，延续至actor y61。绝不通过整体移动、缩小或放大现头脸来修复。\n'
                    '输出仍为1254×1254透明RGBA、严格2列2行等格，依次右/背/左/前，每格对应36×36逻辑viewport、actor原点[32,27]。保留第1张的当前头脸绘画；新增短颈必须实际覆盖红框内actor y59、60并达到61的皮肤像素，不只在胡须旁画一条小边。红框actor x47..53、y58..61只说明合理居中的短颈大致区域；侧面按下颌后方自然连接，前背居中，不能画长脖子、肩/衣/头发/帽或眼镜。原face窗下界是62(不含)，所以actor y61合法。\n'
                    '注册部件不套整人6%/8%留白。不要为了外圈留白而把新颈收回y58；只有本格绿框与透明ownership是边界。短颈下边靠近本格底部约2个逻辑像素合法，必须满足连接位置。第3张只看已批身份和肤色；第4张只看源坐标。保持原四向五官/短髯；背向无五官。最终不输出红框、金线、绿框、文字、指示箭头、纸底、棋盘或阴影。真正透明，其余区域不加新物件，不参考三国志11。')
        else:
            refs += [{'absolutePath':str(source_guide),**b.ref(source_guide),'purpose':'完整source hair共同48×40 viewport/原点[26,22]和每格原生窗；只锁注册与层职责','sourceSidecar':b.ref(Path(str(source_guide)+'.source.json'))},
                     {'absolutePath':str(b.MASTER),**b.ref(b.MASTER),'purpose':'已批林冲黑发/紧凑乌冠/青灰短束带身份，不能改成另一角色'},
                     {'absolutePath':str(INITIAL/'stack-diagnostics/contact-before3-new5.png'),**b.ref(INITIAL/'stack-diagnostics/contact-before3-new5.png'),'purpose':'当前完整new-only叠层只说明发冠与头脸位置；勿继承失败窗外像素，不按主体bbox重排'}]
            prompt=('真实编辑第1张四向黑发乌冠图，只修前三格原生窗越界：第2张给出每格真实坐标，2列2行依次右/背/左/前，每格48×40逻辑viewport、actor原点[26,22]。输出整页严格6:5长宽比、透明RGBA；所有格共用同一缩放和原点，不移图层offset、不重新居中或放大头发。第3张只锁已批林冲身份，第4张仅说明当前叠层关系。\n'
                    '第一格当前冠顶过高、右发缘过宽：只真实收短冠顶并收紧右鬓边，所有A8实体需位于actor x30..67/y25..60，宜最顶y26、最右67；脸孔透明洞的位置保留。第二格冠顶过高：真实压低冠顶轮廓到actor y27或以后，仍在原x29..70/y26..61内，后脑发和短束带位置不变。第三格冠顶过高且右缘触界：真实把冠顶收在actor y26或以后、最右actor69，原x32..69/y25..60窗内；脸孔开口不改。第四格正面已通过，完整保留第1张该格原样，尤其前发开口、发缕、乌冠和透明背景，不为修前三格重排它。\n'
                    '这不是整图缩小的请求。只在指定前三格真实重画过高/过宽的外缘轮廓，保持黑发、紧凑乌冠金玉细节、青灰束带和同一林冲。注册部件只服从原生窗与透明ownership，不套整人6%/8%留白，也不为了留白改变已正确的头脸镂空。只画发和冠，不画脸、耳、肤色、眼镜、胡须、衣服或兵器；不输出绿框、文字、纸底、棋盘、光雾或地盘，不参考三国志11。')
        ident=f'classic-lin-stand-{layer}-fix-v2';job={**old,'id':ident,'scope':'Genuine numbered real edit; complete initial raw and initial failure records retained',
            'repairOfActualMother':b.ref(actual),'repairOfActualGeneration':b.ref(Path(str(actual)+'.generation.json')),
            'originalFailedOrSemanticallyIncompleteAudit':b.ref(INITIAL/layer/'audit/technical-audit.json'),
            'references':refs,'input':{'prompt':prompt,'referenced_image_paths':[r['absolutePath']for r in refs],'transparent_background':True},
            'requestedEditSource':str(actual),'motherFile':(HERE/layer/'mother-v2.png').relative_to(ROOT).as_posix()}
        p=HERE/layer/('imagegen-job-'+ident+'.json');jr=b.frozen(p,job,check);jobs.append({'layer':layer,'job':jr,'absolutePath':str(p),'motherFile':job['motherFile']})
    return b.frozen(HERE/'image-jobs.json',{'schemaVersion':1,'jobs':jobs,'preparedRequests':2,'initialImagegenCallsForThisVersion':0,'preparedOn':'2026-11-30'},check)

def stack(check=False):
    prior=json.loads((INITIAL/'stack-diagnostics/semantic-provenance.json').read_bytes());hair=json.loads((HERE/'hair/audit/technical-audit.json').read_bytes());face=json.loads((HERE/'face-neck/audit/technical-audit.json').read_bytes())
    sheet=Image.new('RGB',(1600,840),'#eee8dc');d=ImageDraw.Draw(sheet);d.text((4,4),'Initial new5 / v2 new5 diagnostic only: left-hair native window FAIL, short-neck still misses y61, no legs/feet',fill='#244e3d');members=[]
    for i,row in enumerate(prior['members']):
        old=Image.open(b.checked(row['newFiveDiagnostic'])).convert('RGBA');parts={r['layer']:r for r in row['layers']};parts['hair']=hair['cells'][i]['completeLogical100'];parts['face']=face['cells'][i]['completeLogical100'];new=Image.new('RGBA',(100,100));actual=[]
        for layer in ['body','cloth','head','face','hair']:
            path=b.checked(parts[layer]);im=Image.open(path).convert('RGBA');new.alpha_composite(im);actual.append({'layer':layer,**b.ref(path),'absolutePath':str(path)})
        for r,im in enumerate([old,new]):
            big=im.resize((400,400),Image.Resampling.NEAREST);sheet.paste(big,(i*400,r*420+24),big)
        nr=b.png(HERE/'stack-diagnostics'/f'new-five-parts-v2-{i:03}.png',new,check);members.append({'frameIndex':i,'initialNewFive':row['newFiveDiagnostic'],'newFiveV2':nr,'layers':actual})
    contact=b.png(HERE/'stack-diagnostics/contact-initial-v2-new5.png',sheet,check)
    result={'schemaVersion':1,'contact':contact,'members':members,'hairWindowPass':hair['nativeWindowGatePass'],'hairAlpha8Outside':[r['logicalAlpha8PixelsOutsideNativeWindow']for r in hair['cells']],
            'faceWindowPass':face['nativeWindowGatePass'],'faceActualAlpha8Bounds':[r['logicalAlpha8Bounds']for r in face['cells']],
            'sourceAndOldHeroArtMixed':False,'generatedPixelsClippedToHideFailure':False,'allPartsKeepOriginal100ActorCoordinates':True,
            'fullStandSemanticPass':False,'reason':'Left-facing hair still has9 visible pixels outside source window; short neck stays short of actor61; clothing stays low; legs/feet/default glasses handling are absent. Technical face-window pass is not finished-character or style acceptance.',
            'nativeExports':0,'sourceProgramsExecuted':False,'guiUsed':False,'nativeRuntimeVerified':False}
    return b.jsave(HERE/'stack-diagnostics/semantic-readback-v2.json',result,check)

def catalogue(check=False):
    index=json.loads((HERE/'image-jobs.json').read_bytes());outputs=[];returns=[]
    for item in index['jobs']:
        job_path=b.checked(item['job']);job=json.loads(job_path.read_bytes());mother=ROOT/job['motherFile'];gen=Path(str(mother)+'.generation.json')
        returns.append({'layer':job['layer'],'mother':b.ref(mother),'generation':b.ref(gen),'job':b.ref(job_path),'actualReferences':job['references']})
        for p in sorted((HERE/job['layer']).rglob('*.png')):
            if p.name=='current-gap-target-guide.png':
                side=json.loads(Path(str(p)+'.source.json').read_bytes());refs=[]
                for m in side['members']:
                    source=b.checked(m['currentCompleteLogical100']);refs.append({**b.ref(source),'absolutePath':str(source),'purpose':'Complete currently generated face100 image used only to locate diagnostic target; gold/red/green markup is reference-only'})
                members=[m['currentCompleteLogical100']for m in side['members']];method='Pure diagnostic annotation composite, not illustration generation or output art'
            else:refs=job['references'];members=[b.ref(mother)]if p!=mother else[];method='Actual builtin genuine edit'if p==mother else'Whole-page uniform inverse and completeRGBA diagnostic derivative, zero new model calls'
            outputs.append({'output':{**b.ref(p),'absolutePath':str(p)},'method':method,'actualReferences':refs,'members':members})
    sem=json.loads((HERE/'stack-diagnostics/semantic-readback-v2.json').read_bytes())
    for p in sorted((HERE/'stack-diagnostics').glob('*.png')):
        members=[r['initialNewFive']for r in sem['members']]+[r['newFiveV2']for r in sem['members']]if p.name.startswith('contact-')else sem['members'][int(p.stem.split('-')[-1])]['layers']
        refs=[{**b.ref(b.checked(r)),'absolutePath':str(b.checked(r)),'purpose':'Complete new-only generated layer/actor at unchanged100 coordinates, not clipped for adoption'}for r in members]
        outputs.append({'output':{**b.ref(p),'absolutePath':str(p)},'method':'New-only technical composite, no old hero layers','actualReferences':refs,'members':members})
    ref_json=b.jsave(HERE/'reference-inputs-v2.json',{'schemaVersion':1,'actualNewImagegenCalls':2,'cumulativeThisWardrobeFamilyCalls':5,'returns':returns,'perOutputReferences':outputs},check)
    text=['# 林冲衣发/短颈v2：逐成图实际参考','','本v2新增2次builtin真实编辑，连首轮3次共5次。每次重新实际打开4张匹配输入再调用；未使用CLI/API，没有改旧母图或擦除失败像素。','']
    for row in outputs:
        text+=['## '+row['output']['absolutePath'],'','处理：'+row['method']+'。']
        for r in row['actualReferences']:text+=['- `'+r['absolutePath']+'` — '+r['purpose']+'。SHA256 `'+r['sha256']+'`。']
        for m in row['members']:
            path=b.checked(m);text+=['- 拼图/派生所含完整原图 `'+str(path)+'`，SHA256 `'+b.ref(path)['sha256']+'`。']
        text+=['']
    md=b.put(HERE/'REFERENCE_IMAGES_V2.md',('\n'.join(text)+'\n').encode(),check)
    summary={'schemaVersion':1,'verifiedOn':'2026-11-30','newBuiltinCalls':2,'cumulativeWardrobeBuiltinCalls':5,'returns':returns,'references':ref_json,'referenceMarkdown':md,
             'semanticReadback':b.ref(HERE/'stack-diagnostics/semantic-readback-v2.json'),'actualContactOpened':b.ref(HERE/'stack-diagnostics/contact-initial-v2-new5.png'),
             'hairWindowPass':False,'hairOutsideAlpha8Pixels':[0,0,9,0],'faceWindowPass':True,'faceAlpha8BoundsLTRB':sem['faceActualAlpha8Bounds'],
             'wholeStandSemanticPass':False,'nativeExports':0,'noNewGenerationAfterThisV2':True,'sourceProgramsExecuted':False,'guiUsed':False,'nativeRuntimeVerified':False,'fullGameArtComplete':False}
    b.jsave(ROOT/'docs/CLASSICS_LIN_WARDROBE_20261130.V2.json',summary,check)
    doc=['# 林冲衣发/短颈v2接续冻结','',
         '此v2新增2次真实builtin编辑，连[首轮3返回](CLASSICS_LIN_WARDROBE_20261130.md)累计5次。实际输入分别为failed raw、匹配source局部、批准Linraw和当前叠层；face另用精确actor59/60/61与短颈目标注释图取代普通叠层。每次4输入均在调用前实际打开并附加。原请求、返回、sidecar、初始strictFAIL和所有失败像素保留。[逐成图参考与拼图全部原图](../assets/native-client-characters/player-pilot-v1/classics-lin-wardrobe-v1/fixes-v2/REFERENCE_IMAGES_V2.md)。',
         '', '去除了通用“宽阔透明外侧”以及整人6%/8%留白约束，注册部件只服从原source窗与透明ownership。hair真实v2四向窗外A8为0/0/9/0，前两向修好，左向仍有9像素越窗，正面通过。face真实v2四向原窗通过，但A8下边界59/60/59/60仍未达到actor61目标。没有靠移动图层、扩native窗或裁/擦像素假称修好。',
         '', '实际打开完整new-only5层v2叠图：头衣仍断开、衣领偏低，腿足和默认黑眼镜处理未包含，完整stand语义FAIL、原生导出0。原face头脸和短髯保留，只是短颈连接仍不足；技术窗口通过不能当成角色成品或用户画风验收。根线程按用户新反馈优先处理UI风格一致性，此scope停止继续生图。',
         '', '`fixes-v2/pipeline.py --prepare/--audit/--stack/--catalogue --check`可逐阶段只读复现。未操作Git、原客户端、聚合包、配置、原PYC/INI；全部画面仍待用户验收。', '']
    b.put(ROOT/'docs/CLASSICS_LIN_WARDROBE_20261130.V2.md',('\n'.join(doc)+'\n').encode(),check)
    return{'actualNewBuiltinCalls':2,'cumulativeCalls':5,'referenceOutputs':len(outputs),'nativeExports':0}

def main():
    p=argparse.ArgumentParser();p.add_argument('--prepare',action='store_true');p.add_argument('--audit',action='store_true');p.add_argument('--stack',action='store_true');p.add_argument('--catalogue',action='store_true');p.add_argument('--check',action='store_true');a=p.parse_args();b.need(a.prepare or a.audit or a.stack or a.catalogue,'Choose an operation')
    operation=prepare if a.prepare else stack if a.stack else catalogue if a.catalogue else b.audit
    print(json.dumps(operation(a.check),ensure_ascii=False))

if __name__=='__main__':main()
