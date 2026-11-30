"""Join the frozen legacy-hero UI audit to exact new artwork and installed hashes."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
AUDIT=ROOT/'docs/CLASSICS_REMAINING_UI_DEPENDENCIES_20261130.json'
BUNDLE=ROOT/'assets/native-client-bundle/review-v1/manifest.json'
RECEIPT=ROOT/'docs/native-client-installation-20261130-classic18.json'
OUTPUT=ROOT/'docs/CLASSICS_UI_LEGACY_RESOLUTION_20261130.json'
MARKDOWN=OUTPUT.with_suffix('.md')
COMPONENTS=[ROOT/'assets/native-client-ui'/name/'manifest.json' for name in
            ('classics-character-portraits-v1','classics-promotions-v1','classics-task-portraits-v1')]

def require(value,why):
    if not value:raise ValueError(why)

def ref(path):
    require(path.resolve().is_relative_to(ROOT),'Resolution input escaped project')
    return {'file':path.relative_to(ROOT).as_posix(),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--check',action='store_true');args=parser.parse_args()
    old=json.loads(AUDIT.read_bytes());selected=json.loads(BUNDLE.read_bytes());installed=json.loads(RECEIPT.read_bytes())
    require(installed['batches']==[{'manifest':ref(BUNDLE),'nativeResources':4604,'sourcePositions':6968,
        'originalDeclaredPositions':6969,'nonemptyPositions':6965}],'Installed receipt is not the exact selected snapshot')
    require(installed['clientExeUnchanged'] and installed['originalPackagePrefixPreserved'],'Native executable/package preservation proof missing')
    selected_by={i['nativePath'].casefold():i for i in selected['items']}
    installed_by={i['nativePath'].casefold():i for i in installed['resources']}
    explicit={i['nativePath'].casefold():i for i in selected['explicitOwnUiReplacements']['items']}
    components=[json.loads(p.read_bytes()) for p in COMPONENTS]
    classic_items=[i for m in components for i in m['items']]
    require(len(classic_items)==len({i['nativePath'].casefold() for i in classic_items})==len(explicit)==110,'Expected exactly92+15+3 distinct classic UI paths')
    require(sum(len(i['frames'])for i in classic_items)==128,'Classic UI frame census changed')
    for i in classic_items:
        key=i['nativePath'].casefold();now=selected_by[key];actual=installed_by[key]
        require(now['file']==i['file'] and now['sha256']==i['sha256']==ref(ROOT/i['file'])['sha256'],'Component/selection/artifact bytes differ')
        require(actual['installedSha256']==i['sha256'] and actual['sourceSha256']==i['sourceSha256'],'Installed classic UI digest differs')
    rows=[]
    require(len(old['knownDirectLegacyHeroDependencies'])==18,'Frozen bounded legacy audit changed')
    for before in old['knownDirectLegacyHeroDependencies']:
        key=before['nativePath'].casefold();now=selected_by[key];pair=explicit[key]
        require(pair['previousFile']==before['selectedFile']['file'] and pair['previousSha256']==before['selectedFile']['sha256'],'Resolution is not the audited old artwork')
        require(pair['replacementFile']==now['file'] and pair['replacementSha256']==now['sha256'] and now['sha256']!=before['selectedFile']['sha256'],'Legacy artwork was not replaced by this exact pair')
        require('sourceRoleId'not in now,'Nonrole illustration pretends to be a recovered RoleID')
        rows.append({'nativePath':now['nativePath'],'auditedOldArtwork':before['selectedFile'],
                     'newArtwork':{'file':now['file'],'sha256':now['sha256']},
                     'sourceSha256':now['sourceSha256'],
                     'authoredHeroIdentities':now.get('authoredHeroIdentities',[now.get('authoredHeroIdentity')]),
                     'installedSha256':installed_by[key]['installedSha256'],'status':'resolved-by-exact-installed-artwork'})
    result={'schemaVersion':1,'verifiedOn':'2026-11-30','frozenBeforeAudit':ref(AUDIT),'selectedManifest':ref(BUNDLE),
            'installationReceipt':ref(RECEIPT),'componentManifests':[ref(p)for p in COMPONENTS],
            'resolvedDirectOldHeroDependencies':len(rows),'unresolvedWithinTheAudited18Paths':0,
            'classicRelatedNativePaths':110,'classicRelatedNonemptyFrames':128,'resources':rows,
            'scope':'Only the bounded837-base-UI direct-old-playable-master graph and exact selected/installed hashes; not every dynamic UI branch',
            'independentNpcScopesRemainSeparate':True,'allWorldCharactersReplaced':False,'nativeRuntimeVerified':False,
            'guiUsed':False,'sourceProgramsExecuted':False,'userVisualAccepted':False,'fullUiComplete':False,'fullGameArtComplete':False,
            'verifier':ref(Path(__file__).resolve())}
    md=['# 旧人物UI依赖：18条实际替换闭环','',
        '本记录接续冻结的[替换前只读审计](CLASSICS_REMAINING_UI_DEPENDENCIES_20261130.md)，不改写其历史pending字段。原图精确SHA、替换选择、当前原生文件和实际安装回执逐条相符，18条均已替换：13宣传图、2默认资料GIF、3任务人像。',
        '', '连同先前92条角色展示/头像/姓名，共110条经典人物相关UI路径、128帧已经进入指定下载目录。原生总路径仍为4604，因为替换的是现有目标；总非空帧仍6965。Client.exe不变，源package完整前缀保持。',
        '', '[实际目录回读](native-client-installation-20261130-classic18.json) · [隔离安装/重复/双回读/恢复](native-ui-install-fixture-20261130-classic18.json) · [精确机器闭环](CLASSICS_UI_LEGACY_RESOLUTION_20261130.json)',
        '', '参考图逐成图记录：[20角色UI](../assets/native-client-ui/classics-character-portraits-v1/REFERENCE_IMAGES.md)、[15宣传/默认头像](../assets/native-client-ui/classics-promotions-v1/REFERENCE_IMAGES.md)、[3任务UI](../assets/native-client-ui/classics-task-portraits-v1/REFERENCE_IMAGES.md)，均含实际绝对输入路径、用途及拼图全部原图。后两批仅复用已有经典母版做确定性UI归一化，新图像模型调用0次。',
        '', '837基础UI直接旧playable母版依赖图没有再发现其他明确复用；结论仅限冻结审计范围。独立仪式NPC、17个extra NPC图标、动态页面和世界人物动作另列，不能称所有NPC已文学化、所有UI运行已验收或整款美术完成。未执行原客户端，未使用GUI代审。','']
    payloads=[(OUTPUT,(json.dumps(result,ensure_ascii=False,indent=2)+'\n').encode()),(MARKDOWN,'\n'.join(md).encode())]
    for path,encoded in payloads:
        if args.check:require(path.read_bytes()==encoded,'Legacy UI resolution readonly replay differs: '+path.name)
        else:
            require(not path.exists(),'Keep this resolution capture immutable; use --check for replay')
            path.write_bytes(encoded)
    print(json.dumps({'resolvedPaths':18,'classicUiPaths':110,'classicUiFrames':128,'report':ref(OUTPUT),'check':args.check},ensure_ascii=False))

if __name__=='__main__':main()
