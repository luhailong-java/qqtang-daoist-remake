"""Prepare/read back exact classic identity turnaround references; never native art."""
import argparse
import configparser
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import zipfile

from PIL import Image,ImageDraw,ImageFont

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'assets/characters/classics-turnarounds-v1'
PLAN=ROOT/'assets/native-client-characters/player-pilot-v1/classics-production-plan-20261129/production-plan-v1.json'
EVIDENCE=ROOT/'assets/native-client-characters/player-pilot-v1/role16/source-evidence.json'
LIN=ROOT/'assets/native-client-characters/player-pilot-v1/classics-production-plan-20261129/future-mothers/lin-chong-four-views-v1.png'
PREVIEW=ROOT/'assets/characters/classics-preview-v1/preview-three-heroes-v1.png'
ARCHIVE=ROOT/'.artifacts/reference-inputs/QQTang-Local-v1.3.4.zip'
FONT=Path('C:/Windows/Fonts/msyh.ttc')
ROLES={'guan-yu':1,'sun-wukong':3}
ORDER=['right','back','left','front']
IDENTITIES={
 'guan-yu':'关羽，忠实保留第1/2张已批人物的具体外观：绿色头巾、玉绿额扣、红润圆脸、卧蚕浓眉与含笑丹凤眼、完整长黑须、玉绿暖金云边短战袍、暖金肩甲、朱砂腰结、玉葫芦与短圆黑金靴。一柄完整青龙偃月刀，龙纹弯刀头、刀柄全长和下端金属尾都必须完整。长须在侧向贴合颌下，不变成短胡子；背向不画前脸或胸前长须。',
 'sun-wukong':'孙悟空，忠实保留第1/2张已批人物的具体外观：金橙蓬松猴毛、金箍、棕亮圆眼、桃形浅色猴脸、大圆猴耳、活泼含笑神态、朱砂短围巾、象牙玉绿金边短衣、虎纹短裙、玉葫芦腰饰、短圆黑金靴与一条有卷尖的完整猴尾。一根完整如意金箍棒，两端金套和整根棒身都完整；没有人类长须，没有额外猴尾或多根金箍棒。',
}

def need(value,why):
    if not value:raise ValueError(why)

def sha(data):return hashlib.sha256(data).hexdigest()

def ref(path):
    path=Path(path).resolve(strict=True)
    return {'file':path.relative_to(ROOT).as_posix(),'absolutePath':path.as_posix(),'sha256':sha(path.read_bytes()),'bytes':path.stat().st_size}

def save(path,data,check=False,frozen=False):
    need(path.resolve().is_relative_to(BASE),'Turnaround output escaped its own scope')
    if check or frozen and path.exists():need(path.read_bytes()==data,'Readonly/frozen turnaround differs: '+str(path))
    else:path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(data)
    return ref(path)

def jsave(path,value,check=False,frozen=False):return save(path,(json.dumps(value,ensure_ascii=False,indent=2)+'\n').encode(),check,frozen)

def png(path,image,check=False):
    out=io.BytesIO();image.save(out,format='PNG',optimize=True);return save(path,out.getvalue(),check)

def prepare(slug,check=False):
    need(slug in ROLES,'Unknown turnaround identity');role=ROLES[slug];folder=BASE/slug
    need(sha((ROOT/'scripts/native-ui-format.py').read_bytes())=='44c2643eb25b28daaaa4c0f914072bf249b8bf22c4161a5ee4e4c1d46d138508','Frozen codec changed')
    spec=importlib.util.spec_from_file_location('turn_source_codec',ROOT/'scripts/native-ui-format.py');codec=importlib.util.module_from_spec(spec);spec.loader.exec_module(codec)
    package_path=ROOT/'.artifacts/reference-inputs/object.pkg';index_path=ROOT/'.artifacts/reference-inputs/object.idx'
    package=package_path.read_bytes();index_raw=index_path.read_bytes()
    need(sha(package)=='3f5a8dfe0f629bd8bbd02ea81226f69be968e1e4c5d737ac78439a7221c1188a'and sha(index_raw)=='7f26487ceef121ab4352fab8d26051ddb88c8db8fc591c4ac4f267ac5c6e355e','Source native package/index changed')
    index=codec.reader.parse_index(index_raw,len(package));entries={r['path'].replace('\\','/').casefold():r for r in index['entries']}
    plan=json.loads(PLAN.read_bytes());planned=next(r for r in plan['roster']if r['sourceRoleId']==role)
    evidence=json.loads(EVIDENCE.read_bytes());z=evidence['sourceLayerZConfiguration']['declaredValues']['stand']
    with zipfile.ZipFile(ARCHIVE)as archive:
        by_name={n.casefold():n for n in archive.namelist()};ini_member=by_name[planned['originalIni']['archiveMember'].casefold()]
        raw_ini=archive.read(ini_member);need(sha(raw_ini)==planned['originalIni']['sha256'],'Exact source INI differs')
        ini=configparser.ConfigParser(interpolation=None);ini.read_string(raw_ini.decode('utf-8-sig'))
        need(dict(ini['stand'])==planned['originalIni']['sections']['stand'],'Source stand binding differs from independent plan')
        z_raw=archive.read(by_name[evidence['sourceLayerZConfiguration']['archiveMember'].casefold()]);need(sha(z_raw)==evidence['sourceLayerZConfiguration']['sha256'],'Exact layerZ source differs')
    layers={};source_refs=[]
    for layer,identifier in planned['originalIni']['sections']['stand'].items():
        native=f'object/{layer}/{layer}{identifier}_stand.img';raw,_=codec.reader.unpack_resource(package,entries[native.casefold()]);meta,_=codec.inspect_native(raw,metadata_only=True)
        need(meta['declaredCanvas']==[100,100]and meta['directions']==4 and meta['frameCount']in(4,24),'Unexpected complete stand layer framing')
        frames=[]
        for f in meta['frames']:
            need(not f['empty'],'Empty source stand layer requires separate evidence')
            im=codec.decode_native_frame(raw,f);offset=f['frameOffset']
            need(0<=offset[0]and 0<=offset[1]and offset[0]+im.width<=100 and offset[1]+im.height<=100,'Source layer would be cropped by logical100 reference')
            pr=png(folder/'source'/f'{layer}-{f["index"]:02d}.png',im,check)
            frames.append({'index':f['index'],'png':pr,'rawOffset':offset,'rawSize':list(im.size),'completeRgbaSha256':sha(im.tobytes()),'picture':im})
            source_refs.append({'nativePath':native,'frameIndex':f['index'],**pr,'rawOffset':offset,'rawSize':list(im.size)})
        layers[layer]={'nativePath':native,'sourceSha256':sha(raw),'frameCount':meta['frameCount'],'directions':4,'frames':frames}
    board=Image.new('RGB',(800,800),'#eee8dc');draw=ImageDraw.Draw(board);font=ImageFont.truetype(str(FONT),16);poses=[];all_members=[]
    for d,direction in enumerate(ORDER):
        suffix={'right':'right','back':'up','left':'left','front':'down'}[direction]
        order=sorted(layers,key=lambda layer:z[layer+'_z_'+suffix]);actor=Image.new('RGBA',(100,100));members=[]
        for layer in order:
            resource=layers[layer];i=d if resource['frameCount']==4 else d*6
            f=resource['frames'][i];actor.alpha_composite(f['picture'],tuple(f['rawOffset']))
            member={'layer':layer,'nativePath':resource['nativePath'],'sourceSha256':resource['sourceSha256'],'frameIndex':i,'rawOffset':f['rawOffset'],'sourcePng':f['png'],
                    'selectionMeaning':'Exact four-frame layer index'if resource['frameCount']==4 else'First representative of each contiguous six-frame header direction block; native stand phase relation remains unverified'}
            members.append(member);all_members.append(member)
        actor_ref=png(folder/'source'/f'actor-{d:02d}.png',actor,check)
        x=d%2*400;y=d//2*400;large=actor.resize((400,400),Image.Resampling.NEAREST);board.paste(large,(x,y),large)
        draw.text((x+8,y+8),f'Role{role} stand {direction} / source100',font=font,fill='#244c41')
        poses.append({'logicalCanvas':[100,100],'logicalOrigin':[0,0],'displayScale':4,'ordinal':d,'directionExpectedFromSourceGenericFourViewEvidence':direction,'drawOrderFromSourceZ':order,'composite':actor_ref,'members':members})
    guide=png(folder/'references'/f'role-{role:02d}-source-four-views.png',board,check)
    source_proof={'schemaVersion':1,'sourceRoleId':role,'sourceOnlyReference':True,'originalProgramsExecuted':False,
        'sourcePackage':ref(package_path),'sourceIndex':ref(index_path),'sourceIni':{'archiveMember':ini_member,'sha256':sha(raw_ini),'stand':planned['originalIni']['sections']['stand']},
        'layerZEvidence':evidence['sourceLayerZConfiguration'],'plan':ref(PLAN),'sourceEvidence':ref(EVIDENCE),'guide':guide,'poses':poses,'allOriginalSourcePngs':source_refs,
        'originalLayerCompleteRgbaAndRawOffsetsPreserved':True,'sourcePixelsClipped':0,'npack24PhaseAlignmentVerified':False,
        'npack24GroupingEvidence':[{'layer':layer,'frameCount':r['frameCount'],'headerDirections':4,'completeSignatures':[{'index':f['index'],'offset':f['rawOffset'],'rgbaSha256':f['completeRgbaSha256']}for f in r['frames']]}for layer,r in layers.items()if r['frameCount']==24],
        'directionObservationPendingActualView':True,'nativeRenderOrderAndRuntimeLoadingVerified':False,'nativeRootAndTimingVerified':False}
    proof=jsave(folder/'references/source-four-views-proof.json',source_proof,check)
    master=ROOT/'assets/characters/classics-masters-v1'/slug/'master-v1.png'
    references=[{'purpose':'已批经典人物独立透明母版：锁具体脸、服饰、比例、兵器和所有可见部位',**ref(master)},
      {'purpose':'用户批准的关羽/林冲/悟空三人板：同一人物身份与共同道家Q版画法',**ref(PREVIEW)},
      {'purpose':'同项目真实林冲四向图：只参考2×2完整四视向构图，不复制林冲的脸、衣袍、枪或胡子身份',**ref(LIN)},
      {'purpose':'对应原Role完整100画布源组件参照：确认右/后/左/前观察顺序，不复制旧造型、不继承源头身比；npack仅选每方向块首代表，运行相位未证',**guide,'sourceCompositeProof':proof}]
    prompt='绘制同一位已获批准角色的高清道家Q版四向身份板，不是动作动画或原生分层图。第1张是唯一人物身份，第2张为已批准三人板，第3张只提供同类四向构图，第4张只供源方向次序观察，不复制第3/4张的人物。'+IDENTITIES[slug]+'\n正方形透明RGBA画布，严格2列2行的四个等大正方形格，无可见格线。按行依次：左上朝画面右的清楚侧面、右上完全背向、左下朝画面左的清楚侧面、右下正面。每格恰好一位完整全身的同一人物和一件完整兵器，四格共4人4件兵器；左右各自重画，不能用机械镜像。背面必须是真正后脑/头巾/后衣/后靴，不出现前脸眼眉鼻嘴；猴王背面也不可有前脸。\n忠实保留已批母版的大头短身、圆润可爱、细腻手绘和玉绿/象牙/暖金/朱砂云纹材质。不能换脸、换色、换衣、换武器，不能把人物拉成长腿写实或变为旧原创角色，不使用三国志11或其他商业游戏专有角色设计。兵器的形制与全部细节跟随第1张人物；尾巴/长须按身份自然转向，不加额外道具或肢体。站姿自然近身，双足完整，四向同一套衣靴。\n重要留白：每格的角色+帽发+长须或尾巴+兵器全部可见内容高度只占该格约72%，宽度不超过该格72%，四边至少保留8%真正透明余量；宁可把全身和整件兵器整体画小，绝不切刀头、棒端、杆尾或足部，也不要让物品跨到相邻格。每个角色之间和整画布周围保持宽阔真正透明沟槽。必须真正RGBA透明，不要纸白底、灰底、棋盘底、云纹底、地面、投影底盘、光圈、UI框、姓名、文字、数字、箭头或水印。此板没有native100坐标目标，不得把完整人物反切充原生8个层。'
    job={'schemaVersion':1,'id':f'classic-{slug}-four-views-01','kind':'four-view-identity-reference-not-native-registration','hero':slug,'sourceRoleIdForReferenceOnly':role,
        'references':references,'input':{'prompt':prompt,'referenced_image_paths':[r['absolutePath']for r in references],'transparent_background':True},
        'motherFile':(folder/'turnaround-v1.png').relative_to(ROOT).as_posix(),'grid':{'rows':2,'columns':2,'order':'row-major'},'facingOrder':ORDER,
        'requiredMarginFractionEachCell':.08,'targetHeroHeightFractionEachCell':.72,'nativeFramesExportableFromWholeActorSheet':False,
        'groundRoot':None,'headAttachment':None,'durationMs':None,'nativeRegistrationVerified':False,'completeAnimation':False,'nativeRuntimeVerified':False,'fullGameArtComplete':False}
    job_ref=jsave(folder/'imagegen-job-four-views-01.json',job,check,True)
    return {'hero':slug,'sourceProof':proof,'sourceGuide':guide,'job':job_ref,'input':job['input']}

def audit(slug,version=1,check=False):
    need(slug in ROLES,'Unknown turnaround identity');folder=BASE/slug;raw_path=folder/f'turnaround-v{version}.png'
    job_path=folder/f'imagegen-job-four-views-{version:02d}.json';job=json.loads(job_path.read_bytes())
    generation_path=Path(str(raw_path)+'.generation.json');generation=json.loads(generation_path.read_bytes())
    need(generation['sha256']==sha(raw_path.read_bytes())and generation['tool']=='image_gen.imagegen'and generation['route']=='builtin','Actual builtin turnaround return missing or changed')
    submission=ROOT/generation['submission']['file'];need(sha(submission.read_bytes())==generation['submission']['sha256'],'Actual turnaround submission changed')
    actual=json.loads(submission.read_bytes())['input'];need(actual==job['input'],'Turnaround request/submission differs')
    prompt=ROOT/generation['prompt']['file'];need(prompt.read_text(encoding='utf-8')==actual['prompt']and sha(prompt.read_bytes())==generation['prompt']['sha256'],'Actual turnaround prompt changed')
    returned=ROOT/generation['returnedMetadata']['file'];need(sha(returned.read_bytes())==generation['returnedMetadata']['sha256'],'Actual turnaround returned metadata changed')
    need(generation['actualModel']is None and generation['actualQuality']is None and actual['transparent_background']is True,'Undisclosed model/quality or transparency metadata differs')
    refs=[]
    for source,declared,adopted in zip(actual['referenced_image_paths'],job['references'],generation['references'],strict=True):
        p=Path(source);need(ref(p)['sha256']==declared['sha256']==adopted['sha256']and p.resolve().as_posix()==declared['absolutePath'],'Turnaround actual image reference differs');refs.append(declared)
    with Image.open(raw_path)as loaded:loaded.load();raw=loaded.copy()
    need(raw.mode=='RGBA'and raw.width==raw.height and raw.width%2==0,'Turnaround must have genuine squareRGBA equal pixel quadrants')
    alpha=raw.getchannel('A');a8=alpha.point(lambda a:255 if a>=8 else 0);cw,ch=raw.width//2,raw.height//2
    output=folder/f'audit-v{version}';parts=[];failures=[];warnings=[];reconstructed=Image.new('RGBA',raw.size)
    if alpha.getextrema()!=(0,255):failures.append({'id':'actual_alpha_extrema','value':list(alpha.getextrema()),'expected':[0,255]})
    for i in range(4):
        x=i%2*cw;y=i//2*ch;box=(x,y,x+cw,y+ch);cell=raw.crop(box);ca=cell.getchannel('A');visible=ca.point(lambda a:255 if a>=8 else 0);bounds=visible.getbbox()
        need(bounds is not None,'Turnaround contains an empty directional cell')
        margins=[bounds[0]/cw,bounds[1]/ch,(cw-bounds[2])/cw,(ch-bounds[3])/ch]
        edge_boxes=[(0,0,cw,3),(0,ch-3,cw,ch),(0,0,3,ch),(cw-3,0,cw,ch)]
        edge_visible=sum(sum(ca.crop(b).histogram()[8:])for b in edge_boxes)
        low_edge=sum(sum(ca.crop(b).histogram()[1:8])for b in edge_boxes)
        if min(margins)<job['requiredMarginFractionEachCell']:failures.append({'id':'required_cell_margin','cellIndex':i,'valueLTRB':margins,'thresholdMinimum':job['requiredMarginFractionEachCell']})
        if edge_visible:failures.append({'id':'cell_outer3px_visible','cellIndex':i,'value':edge_visible,'thresholdMaximum':0})
        if low_edge:warnings.append({'id':'cell_outer3px_low_alpha1to7','cellIndex':i,'value':low_edge,'thresholdIdeal':0,'action':'OriginalRGBA retained unchanged'})
        record=png(output/f'cell-{i:02d}-complete-rgba.png',cell,check);reconstructed.paste(cell,(x,y))
        parts.append({'index':i,'facingExpected':ORDER[i],'completeRawOwnershipRect':list(box),'fullCell':record,'cellRgbaSha256':sha(cell.tobytes()),'alpha8Bounds':list(bounds),'marginFractionsLTRB':margins,'sourcePixelsDiscarded':0})
    need(reconstructed.tobytes()==raw.tobytes(),'Complete four-cell reconstruction differs from originalRGBA')
    contacts=[]
    for label,color in [('light','#f5eedc'),('dark','#19382f')]:
        bg=Image.new('RGBA',raw.size,color);bg.alpha_composite(raw)
        contacts.append(png(output/f'contact-{label}.png',bg.convert('RGB'),check))
    value={'schemaVersion':1,'hero':slug,'version':version,'rawMaster':ref(raw_path),'generation':ref(generation_path),'request':ref(job_path),'actualReferences':refs,
        'nativeSize':list(raw.size),'mode':raw.mode,'alphaExtrema':list(alpha.getextrema()),'grid':job['grid'],'directionOrderExpected':ORDER,'cells':parts,
        'fullRawRgbaReconstructedExactly':True,'allRawPixelsRetained':True,'contentBboxFit':False,'registrationOrFeetAligned':False,'contacts':contacts,
        'technicalGatePass':not failures,'failures':failures,'warnings':warnings,'directionSemanticNeedsActualView':True,'nativeFramesExported':0,
        'nativeRegistrationVerified':False,'groundRoot':None,'headAttachment':None,'durationMs':None,'completeCharacterAnimation':False,'nativeRuntimeVerified':False,'fullGameArtComplete':False}
    result=jsave(output/'technical-readback.json',value,check)
    return {'hero':slug,'version':version,'report':result,'technicalGatePass':not failures,'failures':failures,'warnings':warnings}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--hero',action='append',required=True);p.add_argument('--check',action='store_true');p.add_argument('--audit',action='store_true');p.add_argument('--version',type=int,default=1);args=p.parse_args()
    print(json.dumps([audit(slug,args.version,args.check)if args.audit else prepare(slug,args.check)for slug in args.hero],ensure_ascii=False))

if __name__=='__main__':main()
