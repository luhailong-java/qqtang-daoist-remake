"""Explicitly select fifteen classic-hero promotional/default-profile replacements."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
OLD=ROOT/'assets/native-client-ui/login-v1/manifest.json'
NEW=ROOT/'assets/native-client-ui/classics-promotions-v1/manifest.json'
ROSTER=ROOT/'assets/characters/classics-masters-v1/roster.json'
OUT=ROOT/'assets/native-client-bundle/review-v1/classics-promotions-selection-20261130.json'
TARGETS=frozenset('''ui/pawnshop/pawnshopad.img
ui/selSect/ad2_0113_xinnian.img
ui/selSect/ad2_0216_qingren.img
ui/selSect/ad2_0310_zhishu.img
ui/selSect/ad2_0817_jianh.img
ui/selSect/ad2_0826_huanlegu.img
ui/selSect/ad2_0831_aizxl.tga
ui/selSect/ad2_0831_bianf.img
ui/selSect/ad2_0831_kaixue.img
ui/selSect/ad2_1110_boss.img
ui/selSect/ad2_1216_sdj.img
ui/selSect/ad_0910_girl.img
ui/selSect/ad_1007_icetea.img
res/uiRes/avt_boy.gif
res/uiRes/avt_girl.gif'''.splitlines())

def require(value,why):
    if not value:raise ValueError(why)

def ref(path):
    require(path.resolve().is_relative_to(ROOT),'Promotion selection path escapes repository')
    return {'file':path.relative_to(ROOT).as_posix(),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--check',action='store_true');args=parser.parse_args()
    old=json.loads(OLD.read_bytes());new=json.loads(NEW.read_bytes());roster=json.loads(ROSTER.read_bytes())
    identities={r['slug']for r in roster['characters']};before={r['nativePath'].casefold():r for r in old['items']}
    require(len(new['items'])==15 and {r['nativePath']for r in new['items']}==TARGETS,'Only exact thirteen promotional and two default-profile paths may be replaced')
    rows=[]
    for item in new['items']:
        previous=before[item['nativePath'].casefold()]
        require('sourceRoleId' not in item,'Promotional art choices must not pretend to be recovered source RoleID bindings')
        require(item['authoredHeroIdentity']in identities and isinstance(item['purpose'],str),'Unknown authored classic hero choice')
        require(item['sourceSha256']==previous['sourceSha256'],'Promotion source baseline differs')
        require(item['supersededSha256']==previous['sha256'] and item['supersededFile']==previous['file'],'Old own promotion claim differs')
        require(item['file'].startswith('assets/native-client-ui/classics-promotions-v1/patch/'),'Promotion replacement escaped its own patch scope')
        require(ref(ROOT/item['file'])['sha256']==item['sha256'],'New promotion bytes changed')
        require(ref(ROOT/previous['file'])['sha256']==previous['sha256'],'Previous promotion bytes changed')
        rows.append({'nativePath':item['nativePath'],'sourceSha256':item['sourceSha256'],
                     'previousOwnerGroup':'ui','previousFile':previous['file'],'previousSha256':previous['sha256'],
                     'replacementFile':item['file'],'replacementSha256':item['sha256'],
                     'authoredHeroIdentity':item['authoredHeroIdentity'],'purpose':item['purpose']})
    contract=ROOT/new['sourceContract']['file'];require(ref(contract)['sha256']==new['sourceContract']['sha256'],'Promotion source contract changed')
    result={'schemaVersion':1,'selectionPurpose':'Exact replacement of own old-character promotions; hero choices are authored, not source RoleID bindings',
            'previousManifest':ref(OLD),'replacementManifest':ref(NEW),'replacementSourceContract':ref(contract),'classicRoster':ref(ROSTER),
            'items':sorted(rows,key=lambda r:r['nativePath'].casefold()),'resources':15,'builder':ref(Path(__file__).resolve()),
            'nativeRoleIdentityRecoveredFromSource':False,'nativeRuntimeVerified':False,'fullGameArtComplete':False}
    encoded=(json.dumps(result,ensure_ascii=False,indent=2)+'\n').encode()
    if args.check:require(OUT.read_bytes()==encoded,'Promotion selection readonly replay differs')
    else:OUT.write_bytes(encoded)
    print(json.dumps({'selectedOverrides':15,'selection':ref(OUT),'check':args.check},ensure_ascii=False))

if __name__=='__main__':main()
