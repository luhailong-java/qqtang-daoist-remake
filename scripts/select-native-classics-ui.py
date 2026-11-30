"""Record exact old/new own-UI destinations selected for classic hero adoption."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
OLD=ROOT/'assets/native-client-ui/login-v1/manifest.json'
NEW=ROOT/'assets/native-client-ui/classics-character-portraits-v1/manifest.json'
ROSTER=ROOT/'assets/characters/classics-masters-v1/roster.json'
OUT=ROOT/'assets/native-client-bundle/review-v1/classics-ui-selection-20261129.json'

def require(value,why):
    if not value:raise ValueError(why)

def ref(path):
    require(path.resolve().is_relative_to(ROOT),'Selection path escapes repository')
    return {'file':path.relative_to(ROOT).as_posix(),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--check',action='store_true');args=parser.parse_args()
    old=json.loads(OLD.read_bytes());new=json.loads(NEW.read_bytes());roster=json.loads(ROSTER.read_bytes())
    roles={r['plannedNativeRoleId']:r for r in roster['characters']}
    before={r['nativePath'].casefold():r for r in old['items']};seen=set();rows=[]
    for item in new['items']:
        key=item['nativePath'].casefold();require(key in before and key not in seen,'Unknown or repeated UI override destination');seen.add(key)
        previous=before[key];role=roles[item['sourceRoleId']]
        require(item['identityId']==role['slug'] and item['displayName']==role['displayName'],'Classic portrait differs from artist-authored roster')
        require(item['sourceSha256']==previous['sourceSha256'],'Native UI baseline differs')
        require(item['supersededSha256']==previous['sha256'] and item['supersededFile']==previous['file'],'Claimed old own UI differs')
        require(item['file'].startswith('assets/native-client-ui/classics-character-portraits-v1/patch/'),'Classic replacement escaped its own patch scope')
        require(ref(ROOT/item['file'])['sha256']==item['sha256'],'Replacement bytes changed')
        require(ref(ROOT/previous['file'])['sha256']==previous['sha256'],'Previous own UI changed')
        rows.append({'nativePath':item['nativePath'],'sourceSha256':item['sourceSha256'],
                     'previousOwnerGroup':'ui','previousFile':previous['file'],'previousSha256':previous['sha256'],
                     'replacementFile':item['file'],'replacementSha256':item['sha256'],
                     'sourceRoleId':item['sourceRoleId'],'identityId':item['identityId']})
    require(rows,'Empty classic UI selection')
    contract_path=ROOT/new['sourceContract']['file'];require(ref(contract_path)['sha256']==new['sourceContract']['sha256'],'Classic source contract changed')
    result={'schemaVersion':1,'selectionPurpose':'Explicit replacement of previous own UI with artist-authored classic heroes',
            'previousManifest':ref(OLD),'replacementManifest':ref(NEW),'replacementSourceContract':ref(contract_path),
            'classicRoster':ref(ROSTER),'items':sorted(rows,key=lambda r:r['nativePath'].casefold()),
            'resources':len(rows),'builder':ref(Path(__file__).resolve()),'nativeRoleIdentityRecoveredFromSource':False,
            'nativeRuntimeVerified':False,'fullGameArtComplete':False}
    encoded=(json.dumps(result,ensure_ascii=False,indent=2)+'\n').encode()
    if args.check:require(OUT.read_bytes()==encoded,'Classic selection readonly replay differs')
    else:OUT.write_bytes(encoded)
    print(json.dumps({'selectedOverrides':len(rows),'selection':ref(OUT),'check':args.check},ensure_ascii=False))

if __name__=='__main__':main()
