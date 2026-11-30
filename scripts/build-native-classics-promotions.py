"""Derive15 own classic-hero promotional/profile images on exact native framing.

Pure UI recomposition/normalization of existing owned paintings. No image model,
original executable, bytecode, configuration, client or other batch is changed.
"""
import argparse
import copy
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import zipfile

from PIL import Image,ImageDraw,ImageFont

ROOT=Path(__file__).resolve().parents[1]
HERE=ROOT/'assets/native-client-ui/classics-promotions-v1'
ARCHIVE=ROOT/'.artifacts/reference-inputs/QQTang-Local-v1.3.4.zip'
ARCHIVE_SHA='fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7'
CODEC_SHA='44c2643eb25b28daaaa4c0f914072bf249b8bf22c4161a5ee4e4c1d46d138508'
OLD=ROOT/'assets/native-client-ui/login-v1/manifest.json'
OLD_CONTRACT=ROOT/'assets/native-client-ui/login-v1/source-contract.json'
PROMO_REFERENCE=ROOT/'assets/native-client-ui/promo-reference/manifest.json'
LAYOUT_PATH=ROOT/'scripts/native-ui-promo-art.py'
FONT=Path('C:/Windows/Fonts/msyh.ttc')
PAINTS={
 'promo-world':'assets/qqtang-world-v2.png',
 'promo-brand':'assets/branding/linghu-wordmark-v1.png',
 'promo-moon':'assets/native-client-ui/social-marriage-reference/illustrations/moon-peach-garden-master.png',
 'promo-red':'assets/native-client-ui/social-marriage-reference/illustrations/red-covenant-court-master.png',
}
# Role choices below are authored promotional composition, not native RoleIDs.
SPECS=[
 ('ui/pawnshop/pawnshopad.img','promo-treasure','仙葫宝阁','guan-yu'),
 ('ui/selSect/ad2_0113_xinnian.img','promo-newyear','新岁纳福','liu-bei'),
 ('ui/selSect/ad2_0216_qingren.img','promo-bond','桃花结缘','xiao-qiao'),
 ('ui/selSect/ad2_0310_zhishu.img','promo-wood','青木生灵','song-jiang'),
 ('ui/selSect/ad2_0817_jianh.img','promo-sword','云海英姿','zhao-yun'),
 ('ui/selSect/ad2_0826_huanlegu.img','promo-adventure','灵葫奇游','sun-wukong'),
 ('ui/selSect/ad2_0831_aizxl.tga','promo-stars','星阵初成','zhuge-liang'),
 ('ui/selSect/ad2_0831_bianf.img','promo-moonwalk','踏月云游','diao-chan'),
 ('ui/selSect/ad2_0831_kaixue.img','promo-initiation','仙途启程','tang-seng'),
 ('ui/selSect/ad2_1110_boss.img','promo-mountains','山海试炼','wu-song'),
 ('ui/selSect/ad2_1216_sdj.img','promo-lanterns','冬夜灯会','sun-er-niang'),
 ('ui/selSect/ad_0910_girl.img','promo-lotus','莲灯照路','nu-er-guo-wang'),
 ('ui/selSect/ad_1007_icetea.img','promo-tea','清风竹影','lin-chong'),
 ('res/uiRes/avt_boy.gif','promo-profile-boy','','lin-chong'),
 ('res/uiRes/avt_girl.gif','promo-profile-girl','','sun-shangxiang'),
]

def need(value,message):
    if not value:raise ValueError(message)

def sha(data):return hashlib.sha256(data).hexdigest()

def record(path):
    path=Path(path).resolve(strict=True)
    return {'file':path.relative_to(ROOT).as_posix() if path.is_relative_to(ROOT) else path.as_posix(),
            'absolutePath':path.as_posix(),'sha256':sha(path.read_bytes()),'bytes':path.stat().st_size}

def checked(ref):
    path=Path(ref['file']);path=path if path.is_absolute()else ROOT/path
    need(record(path)['sha256']==ref['sha256'],'Changed evidence: '+str(path));return path

def save(path,data,check):
    path=Path(path);need(path.resolve().is_relative_to(HERE)or path.parent==ROOT/'docs','Output outside owned scope')
    if check:need(path.is_file()and path.read_bytes()==data,'Read-only replay differs: '+str(path))
    else:path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(data)
    return record(path)

def jsave(path,value,check):return save(path,(json.dumps(value,ensure_ascii=False,indent=2)+'\n').encode(),check)

def png(path,image,check):
    out=io.BytesIO();image.save(out,format='PNG',optimize=True);return save(path,out.getvalue(),check)

def own_module(name,path):
    spec=importlib.util.spec_from_file_location(name,path);mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);return mod

def premul(image,size):return image.convert('RGBa').resize(size,Image.Resampling.LANCZOS).convert('RGBA')

def contain(source,size,scaled=premul):
    """Complete source canvas; no alpha bbox, erased edge or source silhouette."""
    ratio=min(size[0]/source.width,size[1]/source.height)
    return scaled(source,(max(1,round(source.width*ratio)),max(1,round(source.height*ratio))))

def nonpixel(raw,meta):
    if meta.get('format')=='GIF':
        return {'gifProperties':meta['gifProperties'],'gifControlReservedBits':meta['gifControlReservedBits'],
                'note':'GIF palette, LZW stream, table flags and lengths can vary; exact pinned semantic fields retained.'}
    cursor=0;ranges=[]
    for f in meta['frames']:
        start=f['pixelDataOffset'];ranges.append({'offset':cursor,'bytes':start-cursor,'sha256':sha(raw[cursor:start])});cursor=start+f['pixelByteLength']
    if cursor<len(raw):ranges.append({'offset':cursor,'bytes':len(raw)-cursor,'sha256':sha(raw[cursor:])})
    return ranges

def render_profile(image,name,size):
    w,h=size;out=Image.new('RGBA',size,'#f3ead2');d=ImageDraw.Draw(out)
    d.rounded_rectangle((3,3,w-4,h-4),radius=12,fill='#f7f0df',outline='#c8ad72',width=1)
    d.text((w//2,29),name,font=ImageFont.truetype(str(FONT),20),anchor='mm',fill='#244b3e')
    figure=contain(image,(w-20,h-80));at=((w-figure.width)//2,55)
    out.alpha_composite(figure,at)
    d=ImageDraw.Draw(out);d.text((w//2,h-22),'云游同伴',font=ImageFont.truetype(str(FONT),12),anchor='mm',fill='#44614c')
    return out,{'completeHeroTargetSize':list(figure.size),'completeHeroAt':list(at),
               'profileName':name,'profileTagline':'云游同伴','profileNameFontPx':20,'profileTaglineFontPx':12}

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--check',action='store_true');args=parser.parse_args()
    need(sha((ROOT/'scripts/native-ui-format.py').read_bytes())==CODEC_SHA,'Frozen native codec changed')
    need(sha(ARCHIVE.read_bytes())==ARCHIVE_SHA,'Pinned source archive differs')
    codec=own_module('classic_promo_codec',ROOT/'scripts/native-ui-format.py')
    layout=own_module('classic_promo_legacy_layout',LAYOUT_PATH)
    # Only in-memory function replacement: the historical module file stays exact.
    layout.cutout=contain
    old=json.loads(OLD.read_bytes());original=json.loads(OLD_CONTRACT.read_bytes());promo=json.loads(PROMO_REFERENCE.read_bytes())
    old_by={r['nativePath']:r for r in old['items']};source_by={r['nativePath']:r for r in original['items']}
    reference_by={r['nativePath']:r for r in promo['resources']}
    roster_path=ROOT/'assets/characters/classics-masters-v1/roster.json';roster=json.loads(roster_path.read_bytes());heroes={r['slug']:r for r in roster['characters']}
    need(set(n for n,*_ in SPECS)==set(layout.PATHS)and len(SPECS)==15,'Exact15 promotion destination set differs')
    paints={k:Image.open(ROOT/v).convert('RGBA')for k,v in PAINTS.items()}
    reviews=json.loads((HERE/'review-inputs/opened-inputs.json').read_bytes())
    for board in reviews['composites']:
        checked(board['output'])
        for member in board['members']:checked(member)
    sources=[];items=[];derivations=[];refs=[];contacts=[];jobs=[]
    with zipfile.ZipFile(ARCHIVE)as archive:
        for index,(native,kind,label,slug)in enumerate(SPECS):
            prior=old_by[native];source=copy.deepcopy(source_by[native]);hero=heroes[slug]
            master=checked(hero['rawMaster']);image=Image.open(master).convert('RGBA');image.load()
            need(image.size==(1254,1254)and image.getchannel('A').getextrema()==(0,255),'Expected complete real classic RGBA')
            meta_path=master.with_name('master.json');master_meta=json.loads(meta_path.read_bytes());generation=checked(master_meta['generation'])
            member='QQTang-Local/runtime/client-patched/'+native;raw=archive.read(member)
            need(sha(raw)==source['sourceSha256']==reference_by[native]['sourceSha256']==prior['sourceSha256'],'Source15 path join changed')
            need(record(ROOT/prior['file'])['sha256']==prior['sha256'],'Superseded own native changed')
            metadata,_=codec.inspect_native(raw,metadata_only=True)
            need(len(metadata['frames'])==1 and not metadata['frames'][0]['empty'],'Exact one-position native promotion expected')
            frame=metadata['frames'][0];src=codec.decode_native_frame(raw,frame)
            source_png=png(HERE/'source'/f'{index:02d}.png',src,args.check)
            old_png=record(checked(prior['frames'][0]));source['sourceLoose']=True;source['sourcePacked']=False
            source.update(reference=source_png,sourceArchiveMember=member,nonPixelContract=nonpixel(raw,metadata))
            sources.append(source)
            backdrop=None if kind.startswith('promo-profile-')else layout.THEMES[kind][0]
            direct=[{'purpose':'Complete classic hero identity, face, costume, weapon and actualAlpha',**record(master)}]
            if backdrop:direct.append({'purpose':'Owned empty environment scenic panel crop',**record(ROOT/PAINTS[backdrop])})
            if kind in ('promo-treasure','promo-adventure'):direct.append({'purpose':'Owned brand wordmark whole-canvas normalization',**record(ROOT/PAINTS['promo-brand'])})
            purpose='default-profile-male'if kind=='promo-profile-boy'else'default-profile-female'if kind=='promo-profile-girl'else'promotional-theme-card'
            job={'schemaVersion':1,'immutableJobId':kind+'-classic-derive-v1','nativePath':native,'authoredHeroIdentity':slug,'displayName':hero['displayName'],
                 'purpose':purpose,'assignmentMeaning':'Project-authored promotional illustration, not recovered original RoleID binding',
                 'directImageReferences':direct,'sourceGeometry':{'nativePath':native,'sourceSha256':source['sourceSha256'],'sourcePng':source_png},
                 'supersededOwn':{'nativePath':native,**record(ROOT/prior['file'])},'layoutAncestor':record(LAYOUT_PATH),'font':record(FONT),
                 'imageOperation':'Code-native UI recomposition and deterministic complete-canvas premultiplied LANCZOS normalization; no paint retouching or image-model call',
                 'heroFullSourceBox':[0,0,1254,1254],'heroSourcePixelsDiscarded':0,'sourceAlphaMaskUsed':False,'newImageModelCalls':0,
                 'actualViewedInputReviewContacts':[r['output']for r in reviews['composites']],
                 'actualOpenedOn':'2026-11-30','specificDerivativeUserAccepted':False,'nativeRuntimeVerified':False}
            job_path=HERE/'jobs'/(kind+'-classic-derive-v1.json')
            # Requests are immutable after their first registration.
            job_ref=jsave(job_path,job,args.check or job_path.exists());jobs.append(job_ref)
            if kind.startswith('promo-profile-'):
                picture,details=render_profile(image,hero['displayName'],src.size)
            else:
                chosen={**paints,'promo-boy':image,'promo-girl':image}
                picture=layout.render(kind,label,0,src.size,chosen,FONT,None,premul)
                bound=(src.width-22,round(src.height*.43))if src.height>src.width else(round(src.width*.40),src.height-18)
                target=contain(image,bound)
                at=((src.width-target.width)//2,round(src.height*.37))if src.height>src.width else(src.width-9-target.width,src.height-9-target.height)
                details={'completeHeroTargetSize':list(target.size),'completeHeroAt':list(at),'caption':label,'sceneCoverCrop':{'targetSize':[src.width-14,round(src.height*.48)]if src.height>src.width else[src.width-10,src.height-10],'centering':[.5,.45]if src.height>src.width else[.5,.42]},
                         'sceneCropMeaning':'Scenic image may be cropped to cover its UI panel; classic hero always complete-canvas contain.'}
            need(picture.size==src.size and picture.getchannel('A').getextrema()==(255,255),'Full native canvas must remain opaque')
            design=png(HERE/'designs'/f'{index:02d}.png',picture,args.check)
            output,before,decoded=codec.replace_frames(raw,{0:picture});after,_=codec.inspect_native(output,metadata_only=True)
            need(nonpixel(raw,before)==nonpixel(output,after),'Native nonpixel/semantic contract changed')
            patch=save(HERE/'patch'/native,output,args.check);native_frame,readback=decoded[0]
            decode=png(HERE/'decoded'/f'{index:02d}.png',readback,args.check)
            fr={**decode,'index':0,'width':readback.width,'height':readback.height,'pixelMode':native_frame['pixelMode'],'frameOffset':native_frame['frameOffset'],
                'decodedRgbaSha256':sha(readback.tobytes()),'alphaExtrema':list(readback.getchannel('A').getextrema())}
            item={**patch,'nativePath':native,'sourceSha256':source['sourceSha256'],'sourceLoose':True,'sourcePacked':False,
                  'supersededFile':prior['file'],'supersededSha256':prior['sha256'],'authoredHeroIdentity':slug,'purpose':purpose,
                  'frames':[fr],'rendererKind':kind,'caption':label,'sourceHeaderAndOffsetsPreserved':True,'sourceAlphaReused':False,'sourceRgbReused':False,
                  'nonPixelContract':nonpixel(output,after),'visualAccepted':False,'nativeRuntimeVerified':False}
            items.append(item)
            derivations.append({'nativePath':native,'job':job_ref,'directMaster':record(master),'masterMetadata':record(meta_path),'generationRecord':record(generation),
                 'newImageModelCalls':0,'fullHeroSourceBox':[0,0,1254,1254],'heroSourcePixelsDiscarded':0,'heroAlphaMassDiscardedBeforeSampling':0,
                 'heroSourceRgbaModifiedBeforeSampling':False,'completeCanvasUniformScale':min(details['completeHeroTargetSize'])/1254,
                 'allHeroVisiblePartsRetained':True,'sourceNonpixelExactlyPreserved':True,'font':record(FONT),'design':design,'nativeDecoded':decode,**details})
            # Exact1x windows over both light/dark surroundings; image itself is opaque.
            w,h=src.size;cw=max(w+16,160);ch=h+42
            board=Image.new('RGBA',(cw*4,ch),'#eee8d9');d=ImageDraw.Draw(board);f=ImageFont.truetype(str(FONT),12);members=[]
            for col,(tag,ref,img)in enumerate([('source',source_png,src),('superseded-own',old_png,Image.open(ROOT/old_png['file']).convert('RGBA')),('classic-light',decode,readback),('classic-dark',decode,readback)]):
                x=col*cw;d.rectangle((x,0,x+cw-1,ch-1),fill='#19382f'if col==3 else'#eee8d9');board.alpha_composite(img,(x+(cw-w)//2,30))
                d=ImageDraw.Draw(board);d.text((x+5,6),tag,font=f,fill='#f1dfb9'if col==3 else'#244b3e');members.append({'row':tag,**ref})
            contact=png(HERE/'contacts'/f'{index:02d}-source-old-classic.png',board,args.check)
            contacts.append({'nativePath':native,'contact':contact,'members':members,'nativeWindowScale':1})
            for out,operation in [(design,'Code-native UI layout before native quantization'),(decode,'Independent-image-compatible decoded native output'),(patch,'Native format container with exact source structure')]:
                refs.append({'output':out,'nativePath':native,'purpose':operation,'directImageReferences':direct,'geometryOnlySource':[source_png,old_png],'fontReferences':[record(FONT)]})
            refs.append({'output':contact,'nativePath':native,'purpose':'1x source/old/classic contact; light/dark surrounds','members':members,'directImageReferences':direct,'fontReferences':[record(FONT)]})
    board=Image.new('RGB',(1720,1560),'#eee8d9');draw=ImageDraw.Draw(board);font=ImageFont.truetype(str(FONT),13);members=[]
    for i,item in enumerate(items):
        with Image.open(ROOT/item['frames'][0]['file'])as loaded:loaded.load();im=loaded.convert('RGBA')
        x=i%5*344;y=i//5*520;board.paste(im,(x+(344-im.width)//2,y+35),im)
        draw.text((x+5,y+7),item['nativePath'].split('/')[-1],font=font,fill='#244d3c')
        members.append({'nativePath':item['nativePath'],'row':i//5,'column':i%5,**item['frames'][0]})
    overview=png(HERE/'contacts/new-native-all15.png',board,args.check)
    jsave(HERE/'contacts/new-native-all15.members.json',{'output':overview,'members':members,'pixelScale':1},args.check)
    refs.append({'output':overview,'purpose':'All15 complete native windows at1x','members':members,'directImageReferences':[],
                 'fontReferences':[record(FONT)]})
    contract={'schemaVersion':1,'scope':'Exact13 promotional and2 default-profile native paths; source geometry only',
      'sourceArchiveSha256':ARCHIVE_SHA,'sourcePackage':original['sourcePackage'],'sourceIndex':original['sourceIndex'],
      'inheritedSourceContract':record(OLD_CONTRACT),'sourceReferenceManifest':record(PROMO_REFERENCE),'items':sources,
      'sourceProgramsExecuted':False,'nativeRuntimeVerified':False,'fullGameArtComplete':False}
    contract_ref=jsave(HERE/'source-contract.json',contract,args.check)
    derived_ref=jsave(HERE/'derivations.json',{'schemaVersion':1,'items':derivations},args.check)
    references={'schemaVersion':1,'newImageModelCalls':0,'perOutputReferences':refs,'inputReviewComposites':reviews['composites'],
                'actualOpenedOn':'2026-11-30','directMasterCount':len({r['directMaster']['file']for r in derivations}),
                'masterGenerationHistory':[{k:d[k]for k in ('directMaster','masterMetadata','generationRecord')}for d in derivations],
                'excludedGameReference':'Romance of the Three Kingdoms XI proprietary game art is not used.'}
    reference_ref=jsave(HERE/'reference-inputs.json',references,args.check)
    manifest={'schemaVersion':1,'scope':'Classic Daoist Q13 promotions and2 default profiles; no native world animation or full UI completion claim',
      'sourceContract':contract_ref,'items':items,'derivations':derived_ref,'referenceInputs':reference_ref,'registeredJobs':jobs,'nativeContacts':contacts,'nativeOverview':overview,
      'classicRoster':record(roster_path),'sourceArtworkGeneration':{'newModelCalls':0,'existingSelectedMasterCount':references['directMasterCount'],'actualModel':None,'actualQuality':None},
      'layoutAncestor':record(LAYOUT_PATH),'builder':record(Path(__file__).resolve()),'nativeResources':15,'sourcePositions':15,'nonemptyPositions':15,
      'supersedesFrozenOldItemsWithoutMutatingOldManifest':True,'sourceAlphaReused':False,'sourceRgbReused':False,
      'originalProgramExecuted':False,'nativeRuntimeVerified':False,'visualAccepted':False,'installedToClientByThisBuilder':False,'fullGameArtComplete':False}
    manifest_ref=jsave(HERE/'manifest.json',manifest,args.check)
    lines=['# 15张宣传/默认资料图：逐成图实际参考','','本批零新生图。仅对已批准方向的自有经典人物母版与自有UI布局做确定性图层重组和完整画布归一化，不重绘人物，不裁兵器或脚，不借原角色Alpha。原生源图只确定尺寸/偏移/编码合同。','']
    for out in refs:
        lines+=['## '+out['output']['absolutePath'],'','用途：'+out['purpose']+'。']
        for ref in out['directImageReferences']:lines+=['- `'+ref['absolutePath']+'` — '+ref['purpose']+'；SHA256 `'+ref['sha256']+'`。']
        for ref in out.get('geometryOnlySource',[]):lines+=['- 仅原生结构/旧图对照：`'+ref['absolutePath']+'`；未移植其人物像素。']
        for ref in out.get('members',[]):lines+=['- 拼图原图 `'+ref['absolutePath']+'`，位置 '+str(ref['row'])+'；SHA256 `'+ref['sha256']+'`。']
        lines+=['- 字体 `'+FONT.as_posix()+'` — 仅栅格化，未分发字体文件。','']
    for comp in reviews['composites']:
        lines+=['## 审阅参考拼图 '+comp['output']['absolutePath'],'']
        for member in comp['members']:lines+=['- 原图 `'+member['absolutePath']+'`；SHA256 `'+member['sha256']+'`。']
        lines+=['']
    lines+=['## 继承母版的实际生成参考','','以下是这些母版当时的真实模型图像输入；本批未重新调用模型。','']
    seen=set()
    for d in derivations:
        if d['directMaster']['file']in seen:continue
        seen.add(d['directMaster']['file']);meta=json.loads(checked(d['masterMetadata']).read_bytes());job=json.loads(checked(meta['request']).read_bytes())
        lines+=['母版 `'+d['directMaster']['absolutePath']+'`：']
        for ref in job['references']:
            p=Path(ref.get('absolutePath',ref['file']));p=p if p.is_absolute()else ROOT/p
            lines+=['- `'+p.resolve().as_posix()+'` — '+ref['purpose']+'；SHA256 `'+ref['sha256']+'`。']
        lines+=['']
    jsave(ROOT/'docs/NATIVE_CLASSICS_PROMOTIONS_20261130.json',{'schemaVersion':1,'verifiedOn':'2026-11-30','manifest':manifest_ref,'sourceContract':contract_ref,
      'nativePaths':15,'nonemptyFrames':15,'existingClassicMasters':references['directMasterCount'],'newImageModelCalls':0,'sourceProgramsExecuted':False,
      'nativeRuntimeVerified':False,'fullGameArtComplete':False},args.check)
    save(HERE/'REFERENCE_IMAGES.md',('\n'.join(lines)+'\n').encode(),args.check)
    text=['# 经典道家Q版宣传图及默认资料头像','',
      '13张宣传图及2张默认资料头像已换用经典人物母版，完整保留人物画布、兵器与脚部。旧自有布局代码只在内存中调用；历史布局文件、旧837项UI清单与已完成92条角色UI不修改。',
      '', '全部15原生路径保持原画布、帧数、偏移、像素模式和非像素合同。12个DIMG mode3、1个24-bit TGA、2个opaque GIF89a；GIF为1帧/500ms/loop0/disposal1/background0/no interlace，原GCE reserved0xc0保留。',
      '', '默认男资料图为林冲，默认女资料图为孙尚香；广告人物属于作者按主题分配，不是识别源RoleID。广告只是自有世界观主题画，不表示源历史活动、日期、奖励或链接已实现。',
      '', '本批零新模型调用，沿用14张实际透明母版及无人场景。用户确认的是三英雄预览及共同画风，各派生图尚未单独视觉验收；《三国志11》游戏专有美术不作参考。',
      '', '| 原生路径 | 新人物 |','|---|---|']
    for n,_,_,slug in SPECS:text+=['| `'+n+'` | '+heroes[slug]['displayName']+' |']
    text+=['','[逐成图绝对参考路径/用途及拼图全部原图](../assets/native-client-ui/classics-promotions-v1/REFERENCE_IMAGES.md) · [派生明细](../assets/native-client-ui/classics-promotions-v1/derivations.json)','',
      '运行`python -B scripts/build-native-classics-promotions.py --check`做字节只读重放。原客户端未执行，未用GUI代审，本builder不安装、不改Git/聚合包；root另作精确新旧SHA选择、安装fixture与实际目录回读。人物世界动作、其他界面依赖及整款美术尚未完成。','']
    save(ROOT/'docs/NATIVE_CLASSICS_PROMOTIONS_20261130.md',('\n'.join(text)+'\n').encode(),args.check)
    print(json.dumps({'manifest':manifest_ref,'nativePaths':15,'nonemptyFrames':15,'existingSelectedClassicMasters':references['directMasterCount'],'newImageModelCalls':0,'check':args.check},ensure_ascii=False))

if __name__=='__main__':main()
