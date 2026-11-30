"""Audit actual classic Lin layer grids at fixed source coordinates.

No original programs are executed. This stage cannot install client resources.
An identity quad is explicitly not treated as registered native component art.
"""
import argparse
import hashlib
import io
import json
import math
from pathlib import Path
from PIL import Image,ImageDraw

ROOT=Path(__file__).resolve().parents[1]
HERE=ROOT/'assets/native-client-characters/player-pilot-v1/classics-production-plan-20261129'
INDEX=HERE/'first-batch-request-index-v1.json'

def need(value,message):
    if not value:raise ValueError(message)

def sha(data):return hashlib.sha256(data).hexdigest()

def ref(path):
    path=path.resolve(strict=True)
    need(path.is_relative_to(ROOT),'Reference escaped repository')
    return {'file':path.relative_to(ROOT).as_posix(),'sha256':sha(path.read_bytes())}

def save(path,data,check=False):
    need(path.resolve().is_relative_to(HERE.resolve()),'Audit output escaped new classics pilot scope')
    if check:need(path.read_bytes()==data,'Read-only audit replay differs: '+str(path))
    else:path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(data)

def save_json(path,value,check=False):
    save(path,(json.dumps(value,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode(),check)

def save_frozen_json(path,value):
    save_json(path,value,path.exists())

def save_png(path,image,check=False):
    stream=io.BytesIO();image.save(stream,format='PNG',optimize=True);save(path,stream.getvalue(),check)
    with Image.open(path)as actual:
        need((actual.mode,actual.size,actual.tobytes())==(image.mode,image.size,image.tobytes()),'CompleteRGBA cell readback differs')

def prepare_fixes():
    """Predeclare shared local viewports; genuine imagegen edits happen later."""
    index=json.loads(INDEX.read_bytes());prepared=[]
    for entry in index['requests'][1:]:
        original_path=ROOT/entry['job']['file'];old=json.loads(original_path.read_bytes())
        need(old['layer']in ('face','head','body'),'Unexpected first part')
        layer=old['layer'];origin=[32,27]if layer!='body'else[36,60]
        size=[36,36]if layer!='body'else[28,16]
        failed=ROOT/old['motherFile'];failed_audit=HERE/'actual-audits'/old['id']/'technical-audit.json'
        need(not json.loads(failed_audit.read_bytes())['nativeSourceWindowGatePass'],'A passed part does not need thisfix')
        folder=HERE/'first-batch-fixes'/('local-'+layer+'-fix-01')
        originals=[];proof=[];local_cells=[]
        scale=24 if layer!='body' else 32
        sheet=Image.new('RGB',(size[0]*scale*2,size[1]*scale*2),'#eee8dc');draw=ImageDraw.Draw(sheet)
        for i,source in enumerate(old['sourceCells']):
            p=Path(source['absolutePath']);need(ref(p)=={k:source[k]for k in ('file','sha256')},'Complete sourcePNG changed')
            with Image.open(p)as native:
                need(native.mode=='RGBA'and list(native.size)==source['nativeSize'],'SourceRGBA framing changed')
                dx,dy=source['rawOffset'][0]-origin[0],source['rawOffset'][1]-origin[1]
                need(dx>=0 and dy>=0 and dx+native.width<=size[0]and dy+native.height<=size[1],
                     'The common viewport loses original sourceRGBA')
                local=Image.new('RGBA',tuple(size),(0,0,0,0))
                local.paste(native,(dx,dy))  # No alpha mask: preserve even hiddenRGB.
                roundtrip=local.crop((dx,dy,dx+native.width,dy+native.height))
                need(roundtrip.tobytes()==native.tobytes(),'Source fullRGBA roundtrip differs')
                local_path=folder/'source-viewports'/f'frame-{i:03}.png';save_png(local_path,local,local_path.exists())
                member={**source,'sourceFullRgbaRoundtripEqual':True,'localViewportPng':ref(local_path),
                    'localRectLTRB':[dx,dy,dx+native.width,dy+native.height]}
                originals.append(member);local_cells.append(member)
                hidden=sum(1 for r,g,b,a in native.getdata()if a==0 and(r or g or b))
                proof.append({'nativeFrameIndex':source['frameIndex'],'sourcePng':ref(p),
                    'sourceRectActorLTRB':source['rawRectLTRB'],'viewportActorOrigin':origin,'viewportSize':size,
                    'allSourceFramePixelsRetained':True,'allCompleteRgbaBytesRoundtripEqual':True,
                    'retainedSourcePixelCount':native.width*native.height,'retainedHiddenRgbAtAlpha0PixelCount':hidden,
                    'sourceRgbaSha256':sha(native.tobytes()),'roundtripRgbaSha256':sha(roundtrip.tobytes())})
                x,y=i%2*size[0]*scale,i//2*size[1]*scale
                large=local.resize((size[0]*scale,size[1]*scale),Image.Resampling.NEAREST)
                sheet.paste(large,(x,y),large)
                draw.rectangle((x+dx*scale,y+dy*scale,x+(dx+native.width)*scale-1,y+(dy+native.height)*scale-1),outline='#30946f',width=2)
                draw.text((x+5,y+4),f'f{source["frameIndex"]} local{[dx,dy]}',fill='#244c41')
        proof_path=folder/'source-full-rgba-containment-proof.json'
        save_frozen_json(proof_path,{'schemaVersion':1,'layer':layer,'originalRequest':ref(original_path),
            'commonViewportActorOrigin':origin,'commonViewportLogicalSize':size,'sameViewportForAll4Frames':True,
            'method':'Copy complete sourceRGBA without alpha mask into one fixed local viewport and recover every native frame rectangle byte-for-byte',
            'records':proof,'sourceProgramsExecuted':False,'sourceOriginalsChanged':False})
        guide=folder/'source-common-viewport-guide.png';save_png(guide,sheet,guide.exists())
        guide_side=Path(str(guide)+'.source.json')
        save_frozen_json(guide_side,{'schemaVersion':1,**ref(guide),'commonViewportActorOrigin':origin,
            'commonViewportLogicalSize':size,'displayScale':scale,'grid':[2,2],'members':originals,
            'greenRectIsReferenceOnly':True,'sourceContainmentProof':ref(proof_path),
            'referenceOnly':True,'notOwnArt':True})
        failed_receipt=Path(str(failed)+'.generation.json')
        refs=[{'absolutePath':str(guide),**ref(guide),'purpose':'最高优先：固定共同局部viewport内的原4向部件和绿线原生窗；只复制位置/姿态，源PNG完整RGBA已逐像素证明全容纳','sourceSidecar':ref(guide_side)},
            {'absolutePath':str(failed),**ref(failed),'purpose':'实际待修稿，第2张是编辑对象：改正被自动放大的部件/偏移和姿态，不继承错误注册','sourceSidecar':ref(failed_receipt)}]
        refs+=old['references'][1:]
        need(len(refs)==5,'Local fix must attach exactly5 actual references')
        if layer=='face':
            detail=('仅画批准林冲的肤色头脸、整齐浓眉、明亮棕眼和短黑髯；不画发/武冠/衣/眼镜/枪。'
                '侧面各只有近侧一只眼，后脑无五官。正面f3的外耳由公共head补，只画30px脸窗内的脸，不能把大耳画出窗；短髯尖也在窗内，不向下伸长。')
        elif layer=='head':
            detail=('仅画通用暖肤色圆头壳和耳，不画眼眉鼻嘴、胡须、头发、冠巾、衣服或任何个人特征。'
                '侧面为源近侧耳轮与头壳，背面/正面为无五官皮肤面，四向分别按源原形。')
        else:
            detail=('仅画源图的极短小裸躯干和自然近身小手，不画完整肩胸半身像、脖子长段、健美胸肌、腹肌、头、腿或衣物。'
                'f0朝右与f2朝左只画侧向的小短肚/近身手，侧向宽只有18px；f1背面/f3正面宽26px，双手贴身自然下垂。'
                '绝不抬拳、打拳、展开胳膊或画大胸；第2张的这些姿态是错误，必须重画。')
        aspect='正方形'if layer!='body'else'横向7:4'
        prompt=(f'真实编辑第2张失败稿。第1张是已在调用前固定的共同局部取景窗，四格均为{size[0]}×{size[1]}逻辑像素，'
            f'对应演员100坐标中的固定原点{origin}；四向同倍率、同一逆变换，不看任何生成包围盒。'
            f'输出{aspect}透明RGBA、恰好2列2行，每格是等大的{size[0]}:{size[1]}矩形。'
            '四格依次右、背、左、前。严格在第1张绿色矩形内画本格的新部件，去掉纸底/绿线/文字；不要在外面补画任何实体。'
            +detail+'材质和手绘完成度参照第3张新林冲和第4张已批准板；源只定坐标/姿态，不照抄旧像素方块高光。'
            '第5张仅看原8层分工。保持第2张已正确的温润肤色/林冲身份要素，修正尺寸和注册；不把它整图缩小当成修稿。\n'+
            '\n'.join(f'格{i+1}源f{m["frameIndex"]}，此格局部允许rect{m["localRectLTRB"]}，对应actor原rect{m["rawRectLTRB"]}。'for i,m in enumerate(local_cells))+
            '\n只画部件，不画全身人物、额外肢体、UI、底盘、光雾、网格或字；图像外侧真正Alpha0。原生窗之外留白，不能先扩画后裁掉。')
        ident=old['id'].removesuffix('-01')+'-local-fix-01'
        job={**old,'id':ident,'scope':'Real numbered repair using a predeclared shared localviewport; original failedPNG/request remain unchanged',
            'repairOfActualMother':ref(failed),'repairOfActualGeneration':ref(failed_receipt),
            'failedTechnicalAudit':ref(failed_audit),'preservedOriginalRequest':ref(original_path),
            'productionViewport':{'actorOriginXY':origin,'logicalSize':size,'sameForEveryCell':True,
                'inverse':'Whole equal cell maps uniformly to localviewport then is copied at the same actororigin into100x100; source native rect cropped only after gate'},
            'sourceContainmentProof':ref(proof_path),'references':refs,
            'input':{'prompt':prompt,'referenced_image_paths':[r['absolutePath']for r in refs],'transparent_background':True},
            'requestedEditSource':str(failed),'motherFile':(HERE/'future-mothers'/(layer+'-stand-local-fix-01.png')).relative_to(ROOT).as_posix(),
            'imagegenCalledByThisPlan':False,'nativeRegistrationVerified':False}
        job_path=folder/('imagegen-job-'+ident+'.json');save_frozen_json(job_path,job)
        prepared.append({'id':ident,'request':ref(job_path),'absolutePath':str(job_path),
            'sourceContainmentProof':ref(proof_path),'productionViewport':job['productionViewport'],
            'motherFile':job['motherFile'],'references':refs})
    target=HERE/'local-viewport-fix-request-index-v1.json';save_frozen_json(target,{'schemaVersion':1,'jobs':prepared,'actualFixCalls':0})
    return{'fixIndex':ref(target),'jobs':[{'id':r['id'],'request':r['request'],'viewport':r['productionViewport']}for r in prepared]}

def audit(job_path,check=False):
    job=json.loads(job_path.read_bytes());mother=ROOT/job['motherFile']
    if not mother.is_file():return None
    generation_path=Path(str(mother)+'.generation.json')
    generation=json.loads(generation_path.read_bytes())
    need({k:generation[k]for k in ('file','sha256')}==ref(mother),'Actual returned mother SHA differs')
    for key in ('submission','prompt','returnedMetadata'):
        need(ref(ROOT/generation[key]['file'])==generation[key],'Actual generation evidence changed')
    submission=json.loads((ROOT/generation['submission']['file']).read_bytes())
    need(submission['input']==job['input'],'Actual submitted input differs from frozen request')
    for r,actual in zip(job['references'],generation['references'],strict=True):
        need(ref(Path(r['absolutePath']))=={k:r[k]for k in ('file','sha256')}
            and{k:actual[k]for k in ('file','sha256')}=={k:r[k]for k in ('file','sha256')},'Actual image reference differs')
    identity=job['kind']=='four-view-identity-not-native-calibration'
    folder=HERE/'actual-audits'/job['id'];failures=[];rows=[]
    with Image.open(mother)as image:
        need(image.mode=='RGBA','Actual2x2 mother is notRGBA')
        need(min(image.size)>=512,'Actual mother unexpectedly small')
        viewport=job.get('productionViewport');local_size=viewport['logicalSize']if viewport else[100,100]
        origin=viewport['actorOriginXY']if viewport else[0,0]
        equal_integer_cells=image.width%2==0 and image.height%2==0
        need(viewport or equal_integer_cells,'Initial wholeactor request is not evenly divisibleRGBA')
        cell_width,cell_height=image.width/2,image.height/2
        aspect_ok=image.width*local_size[1]==image.height*local_size[0]
        if not aspect_ok:failures.append('raw-cell-aspect-does-not-match-predeclared-viewport-no-anisotropic-fit-allowed')
        alpha=image.getchannel('A');whole_grid=None;whole_mapping=None
        if viewport and not equal_integer_cells and aspect_ok:
            # Fractional raw midlines must never acquire independent integer
            # widths. One uniform whole-page inverse samples all four cells.
            grid_size=(local_size[0]*2,local_size[1]*2)
            whole_grid=image.resize(grid_size,Image.Resampling.LANCZOS)
            grid_path=folder/'complete-mother-uniform-logical-grid.png';save_png(grid_path,whole_grid,check)
            mid_rects=((math.floor(cell_width),0,math.ceil(cell_width),image.height),
                       (0,math.floor(cell_height),image.width,math.ceil(cell_height)))
            midline_count=sum(sum(alpha.crop(r).histogram()[8:])for r in mid_rects)
            if midline_count:failures.append('visible-art-on-fractional-raw-grid-midline')
            whole_mapping={'originalCompleteMother':ref(mother),'originalSize':list(image.size),
                'uniformLogicalGrid':ref(grid_path),'uniformLogicalGridSize':list(grid_size),
                'rawPixelsPerLogicalPixel':image.width/grid_size[0],
                'sameScaleInBothAxes':image.width*grid_size[1]==image.height*grid_size[0],
                'resampling':'Pillow RGBA LANCZOS whole-page resize; premultiplied alpha internal resize',
                'fractionalRawCellSize':[cell_width,cell_height],
                'fractionalRawGridMidlineAlpha8Pixels':midline_count,
                'originalPngNotModified':True,'originalCompleteRgbaRetainedInMother':True,
                'separateCellIntegerWidthOrBboxFitUsed':False}
        if alpha.histogram()[0]==0:failures.append('no-real-transparent-background')
        for i in range(4):
            x,y=i%2*cell_width,i//2*cell_height
            raw_rectangle=(x,y,x+cell_width,y+cell_height)
            rectangle=(math.floor(x),math.floor(y),math.ceil(x+cell_width),math.ceil(y+cell_height))
            cell=image.crop(rectangle)
            raw_path=folder/f'cell-{i:02}-complete-raw-rgba.png';save_png(raw_path,cell,check)
            if viewport:
                if aspect_ok:
                    if whole_grid is not None:
                        gx,gy=i%2*local_size[0],i//2*local_size[1]
                        local=whole_grid.crop((gx,gy,gx+local_size[0],gy+local_size[1]))
                    else:local=cell.resize(tuple(local_size),Image.Resampling.LANCZOS)
                    local_path=folder/f'cell-{i:02}-complete-local-viewport.png';save_png(local_path,local,check)
                    logical=Image.new('RGBA',(100,100),(0,0,0,0));logical.paste(local,tuple(origin))
                else:
                    # Do not produce a distorted candidate when the returned
                    # aspect conflicts with its predeclared source viewport.
                    continue
            else:logical=cell.resize((100,100),Image.Resampling.LANCZOS)
            logical_path=folder/f'cell-{i:02}-complete-logical100.png';save_png(logical_path,logical,check)
            a=logical.getchannel('A');hist=a.histogram();visible=a.point(lambda n:255 if n>=8 else 0)
            raw_a=cell.getchannel('A');raw_hist=raw_a.histogram()
            cw,ch=cell.size
            edges=[raw_a.crop(r)for r in ((0,0,cw,1),(0,ch-1,cw,ch),(0,0,1,ch),(cw-1,0,cw,ch))]
            edge_count=sum(sum(edge.histogram()[8:])for edge in edges)
            cell_failures=[]
            if not sum(raw_hist[8:]):cell_failures.append('required-cell-has-no-visible-figure')
            if edge_count:cell_failures.append('visible-art-touches-raw-cell-boundary')
            row={'cellIndex':i,'motherRectLTRB':list(rectangle),'completeRawRgba':ref(raw_path),
                'completeLogical100Rgba':ref(logical_path),
                'operation':('Exact equal-grid crop, uniform whole-cell to predeclared localviewport, then fixed common actororigin paste; no bboxfit/per-frame adjustment/sourceAlpha mask'if viewport else'Exact equal-grid crop, then uniform whole-cell100x100 LANCZOS; no bboxfit/translation/sourceAlpha mask'),
                'logicalAlpha8BoundsLTRB':visible.getbbox(),'logicalAlpha8Count':sum(hist[8:]),
                'logicalLowAlpha1To7Count':sum(hist[1:8]),'rawVisibleBoundaryPixels':edge_count,
                'sourceNativeWindowApplicable':not identity,'failures':cell_failures}
            if not identity:
                source=job['sourceCells'][i];rect=source['rawRectLTRB'];inside=a.crop(tuple(rect)).histogram()
                outside=sum(hist[8:])-sum(inside[8:]);low=sum(hist[1:8])-sum(inside[1:8])
                if outside:cell_failures.append('visible-art-outside-original-native-window-real-fix-required')
                row.update({'nativeFrameIndex':source['frameIndex'],'sourceNativeRectLTRB':rect,
                    'sourceRawOffset':source['rawOffset'],'sourceNativeSize':source['nativeSize'],
                    'logicalAlpha8PixelsOutsideSourceWindow':outside,
                    'logicalLowAlpha1To7PixelsOutsideSourceWindow':low,
                    'sourceAlphaCopiedOrMasked':False,'nativeWindowCropPerformed':False})
            row['technicalPass']=not cell_failures;rows.append(row)
            if viewport:row['predeclaredProductionViewport']=viewport
            if whole_mapping:
                row['fractionalOriginalMotherRectLTRB']=list(raw_rectangle)
                row['completeRawRgbaMeaning']='Integer pixel envelope for evidence only; production inverse uses the complete whole-page uniform grid, not this overlapping fractional-midline envelope'
                row['operation']='One uniform complete mother -> predeclared56x32 logical grid -> four exact28x16 cells -> common actororigin; no independent cell rounding/bboxfit/sourceAlpha mask'
        report={'schemaVersion':1,'request':ref(job_path),'actualMother':ref(mother),'actualGeneration':ref(generation_path),
            'motherSize':list(image.size),'mode':image.mode,'alphaExtrema':list(alpha.getextrema()),
            'kind':job['kind'],'nativePath':job.get('nativePath'),'cellReports':rows,'failures':failures,
            'rawGridAndTransparencyPass':not failures and all(r['rawVisibleBoundaryPixels']==0 for r in rows),
            'technicalPassForDeclaredUse':not failures and all(r['technicalPass']for r in rows),
            'nativeSourceWindowGatePass':None if identity else not failures and all(r['technicalPass']for r in rows),
            'identityQuadIsNotNativeRegistration':identity,
            'manualSemanticViewRequired':True,'semanticGateRecordedSeparately':True,
            'sourceTimingMs':None,'groundRoot':None,'headAttachment':None,
            'nativeExported':False,'nativeRuntimeVerified':False,'userVisualAccepted':False}
        if whole_mapping:report['wholeMotherUniformInverse']=whole_mapping
    save_json(folder/'technical-audit.json',report,check)
    return report

def local_stack_diagnostics(check=False):
    """Compare fixed-coordinate parts without adopting a mixed old/new actor."""
    index=json.loads((HERE/'local-viewport-fix-request-index-v1.json').read_bytes());layers={};reports=[]
    for item in index['jobs']:
        job_path=ROOT/item['request']['file'];job=json.loads(job_path.read_bytes())
        report=audit(job_path,check);need(report and report['nativeSourceWindowGatePass'],'Local layer failed its native window')
        layers[job['layer']]=report;reports.append(ref(HERE/'actual-audits'/job['id']/'technical-audit.json'))
    need(set(layers)=={'head','face','body'},'Three exact local layers required')
    source_side=HERE/'source-role15/guides/role15-full-stand-registered.png.source.json'
    source=json.loads(source_side.read_bytes());members=[];contact=Image.new('RGB',(1200,960),'#eee8dc');draw=ImageDraw.Draw(contact)
    labels=['Original source reference only','New head+face+body only: unfinished','Mixed diagnostic old5+new3: NOT final art']
    for row,label in enumerate(labels):draw.text((8,row*320+5),label,fill='#244c41')
    for frame_index,original in enumerate(source['members']):
        p=ROOT/original['file'];need(ref(p)=={k:original[k]for k in ('file','sha256')},'Source composite changed')
        with Image.open(p)as im:original_pixels=im.copy()
        need(original_pixels.size==(100,100),'Source diagnostic registration changed')
        new=Image.new('RGBA',(100,100),(0,0,0,0));mixed=Image.new('RGBA',(100,100),(0,0,0,0));own=[]
        for layer in ['body','head','face']:
            current=layers[layer]['cellReports'][frame_index]['completeLogical100Rgba'];p=ROOT/current['file'];need(ref(p)==current,'Own logical part changed')
            with Image.open(p)as im:new.alpha_composite(im)
            own.append({'layer':layer,**current,'absolutePath':str(p)})
        for component in original['sourceComponents']:
            layer=component['layer']
            if layer in layers:
                p=ROOT/layers[layer]['cellReports'][frame_index]['completeLogical100Rgba']['file']
                with Image.open(p)as im:mixed.alpha_composite(im)
            else:
                p=ROOT/component['file'];need(ref(p)=={k:component[k]for k in ('file','sha256')},'Source part changed')
                with Image.open(p)as im:mixed.alpha_composite(im,tuple(component['rawOffset']))
        own_path=HERE/'local-stack-diagnostics'/f'new-three-parts-{frame_index:03}.png';save_png(own_path,new,check)
        mixed_path=HERE/'local-stack-diagnostics'/f'reference-only-mixed-{frame_index:03}.png';save_png(mixed_path,mixed,check)
        for row,im in enumerate([original_pixels,new,mixed]):
            large=im.resize((300,300),Image.Resampling.NEAREST);contact.paste(large,(frame_index*300,row*320+20),large)
        members.append({'frameIndex':frame_index,'direction':['right','back','left','front'][frame_index],
            'sourceComposite':ref(ROOT/original['file']),'completeSourceComponents':original['sourceComponents'],
            'ownLogicalParts':own,'newThreePartsOnly':ref(own_path),'referenceOnlyMixed':ref(mixed_path),
            'diagnosticLayerOrder':original['diagnosticOrder'],'originalRuntimeOrderVerified':False})
    contact_path=HERE/'local-stack-diagnostics/contact-source-new3-mixed-v1.png';save_png(contact_path,contact,check)
    report={'schemaVersion':1,'layerTechnicalAudits':reports,'sourceCompositeRecord':ref(source_side),
        'members':members,'contact':ref(contact_path),
        'operation':'Unchanged complete parts at fixed100 actor coordinates, alpha-composite in declared diagnostic order;3xNEAREST display; no per-frame fit or adjustment',
        'displayScale':3,'nativeExports':0,'mixedImagesAreReferenceOnly':True,'mixedOldPartsAdopted':False,
        'threeLayerWindowGatePass':True,'wholeClassicActorSemanticPass':False,
        'reason':'Hair,cloth,leg,foot and default-glasses handling remain unresolved; a three-part test does not represent a complete classic appearance',
        'sourceProgramsExecuted':False,'guiUsed':False,'nativeRuntimeVerified':False,'fullCharacterArtComplete':False}
    save_json(HERE/'local-stack-diagnostics/diagnostic-provenance.json',report,check)
    return {'contact':ref(contact_path),'provenance':ref(HERE/'local-stack-diagnostics/diagnostic-provenance.json'),'nativeExports':0}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--job',action='append',default=[],help='Extra immutable fix request in classics pilot scope')
    parser.add_argument('--check',action='store_true',help='Read-only exact replay of derived audit artifacts')
    parser.add_argument('--prepare-fixes',action='store_true',help='Freeze three genuine localviewport repair requests and exact sourceRGBA containment proofs')
    parser.add_argument('--stack-local-fixes',action='store_true',help='Render reference-only fixed-coordinate three-layer diagnostics; never export mixed art')
    args=parser.parse_args()
    if args.prepare_fixes:
        print(json.dumps(prepare_fixes(),ensure_ascii=False));return
    if args.stack_local_fixes:
        print(json.dumps(local_stack_diagnostics(args.check),ensure_ascii=False));return
    index=json.loads(INDEX.read_bytes());paths=[]
    for record in index['requests']:
        path=ROOT/record['job']['file'];need(ref(path)==record['job'],'Frozen initial request changed');paths.append(path)
    for value in args.job:
        path=(ROOT/value).resolve(strict=True);need(path.is_relative_to(HERE.resolve()),'Extra request escaped scope')
        if path not in paths:paths.append(path)
    reports=[r for p in paths if(r:=audit(p,args.check))is not None]
    summary={'schemaVersion':1,'initialIndex':ref(INDEX),'actualSuccessfulReturnedMotherCount':len(reports),
        'knownActualToolSubmissionCount':len(reports),'modelSideGenerationCount':None,
        'audits':[{'request':r['request'],'actualMother':r['actualMother'],'kind':r['kind'],
            'technicalPassForDeclaredUse':r['technicalPassForDeclaredUse'],
            'nativeSourceWindowGatePass':r['nativeSourceWindowGatePass'],
            'report':ref(HERE/'actual-audits'/json.loads((ROOT/r['request']['file']).read_bytes())['id']/'technical-audit.json')}
            for r in reports],
        'visibleAlphaThreshold':8,'lowAlpha1To7KeptAndReported':True,'wholeEqualCellMappingOnly':True,
        'nativeExports':0,'sourceProgramsExecuted':False,'nativeRuntimeVerified':False,'fullCharacterArtComplete':False}
    name='actual-first-batch-audit.json'if not args.job else'actual-first-batch-with-fixes-audit.json'
    save_json(HERE/name,summary,args.check)
    print(json.dumps({'actualReturned':len(reports),'nativeSourceWindowPasses':sum(r['nativeSourceWindowGatePass']is True for r in reports),
        'audit':ref(HERE/name),'nativeExports':0},ensure_ascii=False))

if __name__=='__main__':main()
