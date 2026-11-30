"""Adopt four classic stills in the local browser presentation without changing rules."""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import re
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
HERE=ROOT/'assets/runtime/classics-character-visuals-20261129'
SLOTS=[('maomao','guan-yu','关羽'),('asha','lin-chong','林冲'),('wukong','sun-wukong','孙悟空'),('titan','zhao-yun','赵云')]
def require(ok,why):
    if not ok:raise ValueError(why)
def sha(data):return hashlib.sha256(data).hexdigest()
def ref(path):return {'file':path.relative_to(ROOT).as_posix(),'sha256':sha(path.read_bytes())}
def put(path,data,check):
    require(path.resolve().is_relative_to(ROOT),'Browser art output escaped repository')
    if check:require(path.read_bytes()==data,'Browser art readonly replay differs: '+str(path))
    else:path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(data)
def put_json(path,data,check):put(path,(json.dumps(data,ensure_ascii=False,indent=2)+'\n').encode(),check)

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--check',action='store_true');args=parser.parse_args()
    art_path=ROOT/'assets/art.json';fallback=ROOT/'src/battle-art-fallback-data.js';baseline=HERE/'before-art-table.json'
    if not baseline.exists():
        require(not args.check,'Browser art baseline not captured')
        original=json.loads(art_path.read_bytes())
        require(original['runtimeBindingRevision']=='original-static-candidates-20261112','Unexpected existing browser art revision')
        put_json(baseline,original,False)
    before=json.loads(baseline.read_bytes());data=copy.deepcopy(before);previous=before['characters']['assets'][:4]
    provenance=[]
    for index,(local_id,slug,name) in enumerate(SLOTS):
        folder=ROOT/'assets/characters/classics-masters-v1'/slug
        meta_path=folder/'master.json';meta=json.loads(meta_path.read_bytes());entry=meta['packagedMaster']
        image_path=ROOT/entry['file'];require(sha(image_path.read_bytes())==entry['sha256'],'Classic master changed')
        with Image.open(image_path) as loaded:
            loaded.load();require(loaded.mode=='RGBA' and loaded.size==(1536,1536),'Classic canvas differs');box=loaded.getchannel('A').getbbox()
        require(box is not None,'Empty classic master')
        # A still-image viewport contains ALL nonzero alpha, including faint tails.
        # No pixels are rewritten and this is not an animation registration root.
        rect=[box[0],box[1],box[2]-box[0],box[3]-box[1]]
        record_path=HERE/(slug+'.json')
        record={'schemaVersion':1,'localProtocolId':local_id,'displayName':name,'appearanceIdentity':slug,'spriteSlot':index,
                'sourceMaster':ref(image_path),'masterMetadata':ref(meta_path),'rawGeneration':meta['generation'],
                'approvedStyle':meta['approvedStyle'],'styleApproval':meta['approval'],
                'viewport':rect,'viewportMeaning':'Complete nonzero-alpha still bounds; not a foot/head/root measurement',
                'pixelsEdited':False,'nativeNumericRoleIdBridgeEstablished':False,'gameplayStatisticsChanged':False,
                'animationsAvailable':False,'nativeRuntimeVerified':False,'userVisualAcceptedForThisDerivative':False}
        put_json(record_path,record,args.check);provenance.append(ref(record_path))
        data['characters']['assets'][index]={'file':'./'+entry['file'],'width':1536,'height':1536,'rect':rect,'sha256':entry['sha256'],
            'appearanceIdentity':slug,'displayName':name,'provenanceRecord':record_path.relative_to(ROOT).as_posix(),
            'representation':'classic-static-hero-still','styleUserAccepted':True,'visualAccepted':False,'nativeRuntimeVerified':False}
    data['runtimeBindingRevision']='classics-static-heroes-20261129'
    data['characters']['note']='Slots0-3 use classic hero stills; existing local IDs/statistics/world display bounds remain. Old identity motion/trapped assets are ineligible. Other temporary creature/prop slots are unchanged. No native numeric RoleID bridge asserted.'
    current=json.loads(art_path.read_bytes())
    require(current==before or current==data,'Unrelated browser art table edits must be reconciled')
    prior_js=fallback.read_text(encoding='utf-8')
    tail=re.search(r'export const PICKUP_FALLBACK_SLOTS = Object\.freeze\((\{[^\n]+\})\);',prior_js)
    require(tail is not None,'Pickup slot table changed')
    put_json(art_path,data,args.check)
    js='// Authoritative default table. assets/art.json is its checked mirror; old identities are not runtime fallbacks.\nexport const ART_RUNTIME_FALLBACK = '+json.dumps(data,ensure_ascii=False,indent=2)+';\nexport const PICKUP_FALLBACK_SLOTS = Object.freeze('+tail.group(1)+');\n'
    put(fallback,js.encode(),args.check)
    manifest={'schemaVersion':1,'scope':'Four browser presentation slots only; native client/UI art installation is tracked separately',
        'baseline':ref(baseline),'previousCharacters':previous,'characters':[{'localId':i,'hero':s,'name':n} for i,s,n in SLOTS],
        'adoptionRecords':provenance,'artTable':ref(art_path),'fallbackModule':ref(fallback),'builder':ref(Path(__file__).resolve()),
        'currentCharacterMotionAndTrappedFramesAvailable':False,'oldCharacterIdentitiesSuperseded':True,'protocolIdsChanged':False,
        'nativeNumericRoleIdBridgeEstablished':False,'gameplayStatisticsChanged':False,'sourceProgramsExecuted':False,
        'guiUsed':False,'nativeRuntimeVerified':False,'fullGameArtComplete':False}
    put_json(HERE/'manifest.json',manifest,args.check)
    print(json.dumps({'characters':[x[2] for x in SLOTS],'adoptedStillCount':4,'check':args.check,'gameplayChanged':False},ensure_ascii=False))
if __name__=='__main__':main()
