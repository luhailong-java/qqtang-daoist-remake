"""Select exactly three old-hero task UI replacements with authored identities."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
OLD=ROOT/'assets/native-client-ui/login-v1/manifest.json'
NEW=ROOT/'assets/native-client-ui/classics-task-portraits-v1/manifest.json'
ROSTER=ROOT/'assets/characters/classics-masters-v1/roster.json'
OUT=ROOT/'assets/native-client-bundle/review-v1/classics-task-selection-20261130.json'
TARGETS=frozenset(('object/ui/task/btn_free.img','object/ui/task/btn_greenHand.img','object/ui/task/dlg_taskSelect.img'))

def require(value,why):
    if not value:raise ValueError(why)

def ref(path):
    require(path.resolve().is_relative_to(ROOT),'Task UI selection escapes repository')
    return {'file':path.relative_to(ROOT).as_posix(),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--check',action='store_true');args=parser.parse_args()
    old=json.loads(OLD.read_bytes());new=json.loads(NEW.read_bytes());roster=json.loads(ROSTER.read_bytes())
    identities={r['slug']for r in roster['characters']};before={r['nativePath'].casefold():r for r in old['items']}
    require(len(new['items'])==3 and {r['nativePath']for r in new['items']}==TARGETS,'Only the exact three old-hero task UI destinations are selected')
    rows=[]
    for item in new['items']:
        previous=before[item['nativePath'].casefold()];chosen=item['authoredHeroIdentities']
        require('sourceRoleId'not in item,'Task illustration choice is not a recovered source RoleID')
        require(isinstance(chosen,list)and chosen and len(set(chosen))==len(chosen)and all(i in identities for i in chosen),'Invalid task hero allocation')
        require(item['sourceSha256']==previous['sourceSha256'],'Task source baseline differs')
        require(item['supersededSha256']==previous['sha256']and item['supersededFile']==previous['file'],'Old own task UI differs')
        require(item['file'].startswith('assets/native-client-ui/classics-task-portraits-v1/patch/'),'Task replacement escaped its own patch scope')
        require(ref(ROOT/item['file'])['sha256']==item['sha256'],'New task UI bytes changed')
        require(ref(ROOT/previous['file'])['sha256']==previous['sha256'],'Previous task UI changed')
        rows.append({'nativePath':item['nativePath'],'sourceSha256':item['sourceSha256'],
                     'previousOwnerGroup':'ui','previousFile':previous['file'],'previousSha256':previous['sha256'],
                     'replacementFile':item['file'],'replacementSha256':item['sha256'],
                     'authoredHeroIdentities':chosen,'purpose':item['purpose']})
    contract=ROOT/new['sourceContract']['file'];require(ref(contract)['sha256']==new['sourceContract']['sha256'],'Task source contract changed')
    result={'schemaVersion':1,'selectionPurpose':'Exact old-hero task illustration replacement; identities are authored, not recovered source RoleID bindings',
            'previousManifest':ref(OLD),'replacementManifest':ref(NEW),'replacementSourceContract':ref(contract),'classicRoster':ref(ROSTER),
            'items':sorted(rows,key=lambda r:r['nativePath'].casefold()),'resources':3,'builder':ref(Path(__file__).resolve()),
            'nativeRoleIdentityRecoveredFromSource':False,'nativeRuntimeVerified':False,'fullGameArtComplete':False}
    encoded=(json.dumps(result,ensure_ascii=False,indent=2)+'\n').encode()
    if args.check:require(OUT.read_bytes()==encoded,'Task selection readonly replay differs')
    else:OUT.write_bytes(encoded)
    print(json.dumps({'selectedOverrides':3,'selection':ref(OUT),'check':args.check},ensure_ascii=False))

if __name__=='__main__':main()
