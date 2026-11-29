"""Reversibly replace only the exact pinned Loading.swf with own passive artwork."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import struct
import subprocess
import uuid
import zlib

ROOT=Path(__file__).resolve().parents[1]
MANIFEST=ROOT/'assets/native-client-ui/loading-movie-v1/movie-manifest.json'
SOURCE_SHA='c1042c8dd4fbd31d29f65c6a3cc3edfed6b4d520ece1813938456044d44af0ea'
CLIENT_SHA='670af4f24b3db6bac030a61d628cedc8e4522468f4ef4cb88a2239ad6b946f74'
FIXTURE=ROOT/'.artifacts/native-loading-install-smoke/runtime/client-patched'
STUB=b'fixture marker only; never executed'

def require(ok,why):
    if not ok:raise ValueError(why)

def sha(data):return hashlib.sha256(data).hexdigest()

def bounded(path,base):
    path=Path(os.path.abspath(path));base=Path(os.path.abspath(base))
    require(path.is_relative_to(base),'Loading path escaped allowed directory')
    for p in (path,*path.parents):
        if p.exists():require(not p.is_symlink() and not(getattr(p.stat(),'st_file_attributes',0)&0x400),'Reparse component in loading path')
    require(path.resolve()==path,'Loading path resolves differently')
    return path

def atomic(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    temporary=path.with_name(path.name+'.'+uuid.uuid4().hex+'.tmp')
    try:
        temporary.write_bytes(data);require(temporary.read_bytes()==data,'Loading staged bytes differ')
        os.replace(temporary,path)
    finally:temporary.unlink(missing_ok=True)

def checked(record):
    p=bounded(ROOT/record['file'],ROOT)
    require(sha(p.read_bytes())==record['sha256'],'Loading input SHA differs: '+record['file'])
    return p

def inspect(data,own):
    require(data[:4]==b'CWS\x06','Loading must remain CWS6')
    size=struct.unpack_from('<I',data,4)[0]
    require(20<=size<=16*1024*1024,'Loading decompression extent outside bound')
    decoder=zlib.decompressobj();body=decoder.decompress(data[8:],size+1)
    require(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail and len(body)+8==size,'Loading stream extent differs')
    require(body[:12]==bytes.fromhex('70000fa00000dac0')+struct.pack('<HH',1536,15),'Loading original stage/rate/count changed')
    pos=12;counts={};ended=False
    allowed={9,32,36,26,1,0} if own else {9,22,26,2,32,1,0}
    while pos<len(body):
        require(pos+2<=len(body),'Truncated loading tag')
        word=struct.unpack_from('<H',body,pos)[0];pos+=2
        kind,length=word>>6,word&63
        if length==63:
            require(pos+4<=len(body),'Truncated long loading tag')
            length=struct.unpack_from('<I',body,pos)[0];pos+=4
        require(kind in allowed and pos+length<=len(body),'Unexpected/truncated loading tag')
        payload=body[pos:pos+length];pos+=length;counts[kind]=counts.get(kind,0)+1
        if kind==26:require(length>=3 and not(payload[0]&0xf0),'Loading name/ratio/mask/ClipActions unsupported')
        if kind==1:require(length==0,'ShowFrame payload unexpected')
        if kind==0:
            require(length==0 and pos==len(body),'Loading End/trailing bytes differ');ended=True;break
    require(ended and counts.get(1)==15,'Loading full fifteen-phase envelope missing')
    return {'version':6,'stagePixels':[400,350],'fpsRaw8_8':1536,'frameCount':15,'tagCounts':counts,'uncompressedBytes':size,'passiveTagAllowlistPassed':True}

def candidate():
    manifest=json.loads(MANIFEST.read_bytes())
    require(len(manifest['items'])==1,'Loading media scope widened')
    item=manifest['items'][0]
    require(item['nativePath']=='Loading.swf' and item['sourceSha256']==SOURCE_SHA,'Loading source/path scope changed')
    contract=json.loads(checked(manifest['sourceContract']).read_bytes())
    require(contract['nativePath']=='Loading.swf' and contract['sourceSha256']==SOURCE_SHA
            and contract['sourceArchiveSha256']=='fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7'
            and contract['originalRectBytesHex']=='70000fa00000dac0' and contract['frameRateRaw8_8']==1536
            and contract['frameCount']==15 and contract['stagePixels']==[400,350], 'Loading exact source contract differs')
    checked(manifest['entrypoint']);checked(manifest['sourceInspector']);checked(manifest['referenceInputs'])
    data=checked(item).read_bytes();require(sha(data)!=SOURCE_SHA,'Original loading artwork reused')
    metadata=inspect(data,True)
    require(metadata['tagCounts']=={int(k):v for k,v in item['ownTagCounts'].items()},'Loading manifest tags differ')
    require(item['AS1AS2AS3ClipActionsImportsSoundVideoPresent'] is False,'Loading action/media claim changed')
    return data,metadata

def run(client,mode):
    client=bounded(client,Path(client).absolute().anchor)
    executable=bounded(client/'Client.exe',client).read_bytes()
    require((client==FIXTURE and executable==STUB) or sha(executable)==CLIENT_SHA,'Loading client identity differs')
    if os.name=='nt':
        result=subprocess.run(['tasklist','/FI','IMAGENAME eq Client.exe','/FO','CSV','/NH'],capture_output=True,check=True)
        require(b'"client.exe"' not in result.stdout.lower(),'Close Client.exe before replacing Loading.swf')
    target=bounded(client/'Loading.swf',client)
    own,metadata=candidate()
    folder=bounded(ROOT/'.artifacts/native-client-startup-backup/loading-v1'/sha(str(client).encode())[:16],ROOT)
    backup=folder/'Loading.swf';receipt_path=folder/'receipt.json'
    actual=target.read_bytes();state='after' if actual==own else 'before' if sha(actual)==SOURCE_SHA else 'unknown'
    require(state!='unknown','Unrecognized Loading.swf; refusing overwrite')
    changed=False
    if mode=='apply':
        if state=='before':
            inspect(actual,False)
            if backup.exists():require(backup.read_bytes()==actual,'Loading backup differs')
            else:atomic(backup,actual)
            require(sha(backup.read_bytes())==SOURCE_SHA,'Loading original backup verification failed')
            receipt={'sourceSha256':SOURCE_SHA,'afterSha256':sha(own),'manifestSha256':sha(MANIFEST.read_bytes()),'clientRoot':str(client),'restored':False}
            atomic(receipt_path,(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n').encode())
            try:atomic(target,own);require(target.read_bytes()==own,'Installed loading bytes differ')
            except BaseException:atomic(target,backup.read_bytes());raise
            changed=True;state='after'
        else:
            require(backup.exists() and sha(backup.read_bytes())==SOURCE_SHA and receipt_path.exists(),'Installed loading original backup missing')
            receipt=json.loads(receipt_path.read_bytes())
            require(receipt['clientRoot']==str(client) and receipt['afterSha256']==sha(own),'Loading receipt mismatch')
    elif mode=='restore':
        require(backup.exists() and sha(backup.read_bytes())==SOURCE_SHA and receipt_path.exists(),'Original loading backup missing')
        receipt=json.loads(receipt_path.read_bytes())
        require(receipt['clientRoot']==str(client) and receipt['afterSha256']==sha(own),'Loading restore receipt mismatch')
        if state=='after':atomic(target,backup.read_bytes());changed=True
        require(sha(target.read_bytes())==SOURCE_SHA,'Restored loading bytes differ')
        receipt['restored']=True;atomic(receipt_path,(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n').encode());state='before'
    actual_metadata=inspect(target.read_bytes(),state=='after')
    return {'verifiedOn':'2026-11-29','scope':'Only exact Loading.swf passive artwork; no source program executed',
            'action':mode,'state':state,'changed':changed,'manifestSha256':sha(MANIFEST.read_bytes()),'sourceSha256':SOURCE_SHA,
            'actualSha256':sha(target.read_bytes()),'ownSha256':sha(own),'metadata':actual_metadata,'ownCandidateMetadata':metadata,
            'backupVerified':backup.exists() and sha(backup.read_bytes())==SOURCE_SHA,
            'clientExeUnchanged':bounded(client/'Client.exe',client).read_bytes()==executable,
            'sourceProgramsExecuted':False,'nativeRuntimeVerified':False,'userVisualAccepted':False,'fullGameArtComplete':False}

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--client-root',type=Path,required=True)
    modes=parser.add_mutually_exclusive_group();modes.add_argument('--apply',action='store_true');modes.add_argument('--restore',action='store_true')
    parser.add_argument('--output',type=Path)
    args=parser.parse_args();report=run(args.client_root,'apply' if args.apply else 'restore' if args.restore else 'verify')
    if args.output:
        output=bounded(ROOT/args.output,ROOT/'docs')
        require(not output.exists(),'Keep prior loading receipt immutable')
        atomic(output,(json.dumps(report,ensure_ascii=False,indent=2)+'\n').encode())
    print(json.dumps(report,ensure_ascii=False))

if __name__=='__main__':main()
