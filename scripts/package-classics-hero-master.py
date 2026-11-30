"""Package a real transparent classic hero master without content-bbox fitting."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import re
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'assets/characters/classics-masters-v1'
APPROVAL=ROOT/'assets/characters/classics-preview-v1/approval-20261129.json'

def require(value,why):
    if not value:raise ValueError(why)
def sha(data):return hashlib.sha256(data).hexdigest()
def bound(path):
    lexical=Path(os.path.abspath(path))
    require(lexical.is_relative_to(ROOT),'Master path escaped repository')
    for p in (lexical,*lexical.parents):
        if p.exists():require(not p.is_symlink() and not(getattr(p.stat(),'st_file_attributes',0)&0x400),'Reparse master path')
        if p==ROOT:break
    require(lexical.resolve()==lexical,'Master path resolves differently')
    return lexical
def ref(path):
    path=bound(path);return {'file':path.relative_to(ROOT).as_posix(),'sha256':sha(path.read_bytes())}
def checked(record):
    p=bound(ROOT/record['file']);require(sha(p.read_bytes())==record['sha256'],'Master evidence SHA differs: '+record['file']);return p
def save(path,data,check):
    path=bound(path);require(path.is_relative_to(BASE),'Master output escaped own scope')
    if check:require(path.read_bytes()==data,'Master readonly replay differs: '+str(path))
    else:path.write_bytes(data)
def png(path,image,check):
    out=io.BytesIO();image.save(out,format='PNG');save(path,out.getvalue(),check);return ref(path)

def package(slug,check=False):
    require(re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*',slug) is not None,'Invalid classic hero slug')
    folder=bound(BASE/slug);raw_path=folder/'master-v1.png';generation_path=Path(str(raw_path)+'.generation.json')
    generation=json.loads(generation_path.read_bytes())
    require(generation['file']==raw_path.relative_to(ROOT).as_posix() and generation['sha256']==sha(raw_path.read_bytes()),'Raw generation image changed')
    require(generation.get('tool')=='image_gen.imagegen' and generation.get('route')=='builtin','Only actual builtin generated masters accepted')
    submission_path=checked(generation['submission']);submission=json.loads(submission_path.read_bytes());checked(generation['prompt']);checked(generation['returnedMetadata'])
    jobs=list(folder.glob('imagegen-job-*.json'))
    matches=[p for p in jobs if json.loads(p.read_bytes()).get('input')==submission['input']]
    require(len(matches)==1,'Master does not match one immutable image request')
    job_path=matches[0];job=json.loads(job_path.read_bytes());actual_refs=[]
    require(len(generation['references'])==len(submission['input']['referenced_image_paths']),'Master actual reference count differs')
    for filename,record in zip(submission['input']['referenced_image_paths'],generation['references']):
        path=bound(Path(filename));require(ref(path)=={'file':record['file'],'sha256':record['sha256']},'Actual master input path/hash differs')
        actual_refs.append({'absolutePath':str(path),**ref(path)})
    approval=json.loads(APPROVAL.read_bytes());require(approval['styleAndThreeCharacterAppearancesAccepted'],'Classic style approval missing')
    approved_path=checked(approval['approvedArtwork'])
    require(actual_refs and actual_refs[0]['sha256']==sha(approved_path.read_bytes()),'Approved board must be first master reference')
    with Image.open(raw_path) as loaded:
        loaded.load();require(loaded.mode=='RGBA' and loaded.width==loaded.height,'A genuine square RGBA master is required');raw=loaded.copy()
    alpha=raw.getchannel('A');hist=alpha.histogram();require(hist[0]>0 and sum(hist[8:])>0,'Master has no real transparency or visible hero')
    edge_boxes=[(0,0,raw.width,3),(0,raw.height-3,raw.width,raw.height),(0,0,3,raw.height),(raw.width-3,0,raw.width,raw.height)]
    edge_visible=sum(sum(alpha.crop(box).histogram()[8:]) for box in edge_boxes)
    require(edge_visible==0,'Visible master intersects outer3px; needs a real image edit')
    # A single full-canvas transformation, shared by all masters. No alpha-bbox
    # crop, recenter, part movement, source mask, chroma key or erased low alpha.
    normalized=raw.copy() if raw.size==(1254,1254) else raw.convert('RGBa').resize((1254,1254),Image.Resampling.LANCZOS).convert('RGBA')
    padded=Image.new('RGBA',(1536,1536));padded.paste(normalized,(141,141))
    require(padded.crop((141,141,1395,1395)).tobytes()==normalized.tobytes(),'Full RGBA was not preserved when padding')
    own=png(folder/'master-rgba.png',padded,check)
    diagnostics=[]
    for size in (32,48,64,128):
        scaled=padded.convert('RGBa').resize((size,size),Image.Resampling.LANCZOS).convert('RGBA')
        diagnostics.append({'size':size,**png(folder/f'diagnostic-{size}.png',scaled,check)})
    a8=alpha.point(lambda value:255 if value>=8 else 0).getbbox();margins=[a8[0]/raw.width,a8[1]/raw.height,(raw.width-a8[2])/raw.width,(raw.height-a8[3])/raw.height]
    warnings=[]
    if min(margins)<.06:warnings.append({'id':'raw_requested_margin_under6percent','actualMarginsLTRB':margins,'action':'Raw retained unchanged; every complete raw canvas placed in common1536 padding, without art cropping.'})
    meta={'schemaVersion':1,'hero':slug,'artSource':'host_image','route':'builtin','rawMaster':ref(raw_path),'generation':ref(generation_path),'request':ref(job_path),
          'approvedStyle':ref(approved_path),'approval':ref(APPROVAL),'actualReferences':actual_refs,
          'packagedMaster':own,'designCanvas':[1536,1536],'rawCanvas':list(raw.size),'normalization':{'method':'Uniform full square canvas to1254 then common141px transparent padding','rawCanvasScale':1254/raw.width,'destination':[141,141,1395,1395],'contentBboxFit':False,'sourceAlphaMaskUsed':False,'completeNormalizedRgbaEmbedded':True,'rawRgbaEmbeddedWithoutResampling':raw.size==(1254,1254)},
          'rawAlphaExtrema':list(alpha.getextrema()),'rawA8Bounds':list(a8),'outer3pxVisiblePixels':edge_visible,'diagnostics':diagnostics,'warnings':warnings,
          'builder':ref(Path(__file__).resolve()),'generationInvokedByPackager':False,'nativeGroundRoot':None,'headAttachment':None,'frameDurationMs':None,
          'nativeFramesExported':0,'independentUserAcceptanceOfThisDerivative':False,'nativeRuntimeVerified':False,'completeCharacterAnimation':False,'fullGameArtComplete':False}
    save(folder/'master.json',(json.dumps(meta,ensure_ascii=False,indent=2)+'\n').encode(),check)
    return {'hero':slug,'master':own,'rawPreserved':True,'warnings':warnings,'check':check}

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--hero',action='append',required=True);parser.add_argument('--check',action='store_true');args=parser.parse_args()
    print(json.dumps([package(slug,args.check) for slug in args.hero],ensure_ascii=False))
if __name__=='__main__':main()
