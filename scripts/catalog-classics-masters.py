"""Catalogue real classic hero masters and render deterministic review contacts."""
import argparse
from collections import Counter
import hashlib
import io
import json
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont

ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'assets/characters/classics-masters-v1'
HEROES=[('guan-yu','关羽','三国',1),('zhang-fei','张飞','三国',16),('zhao-yun','赵云','三国',4),('liu-bei','刘备','三国',13),('zhuge-liang','诸葛亮','三国',20),('diao-chan','貂蝉','三国',2),('xiao-qiao','小乔','三国',5),('sun-shangxiang','孙尚香','三国',8),('song-jiang','宋江','水浒',9),('lin-chong','林冲','水浒',15),('wu-song','武松','水浒',7),('lu-zhishen','鲁智深','水浒',11),('hu-sanniang','扈三娘','水浒',18),('sun-er-niang','孙二娘','水浒',14),('sun-wukong','孙悟空','西游',3),('tang-seng','唐僧','西游',6),('zhu-bajie','猪八戒','西游',10),('sha-seng','沙僧','西游',21),('nu-er-guo-wang','女儿国王','西游',19),('tie-shan-gong-zhu','铁扇公主','西游',22)]
def require(value,why):
    if not value:raise ValueError(why)
def sha(data):return hashlib.sha256(data).hexdigest()
def ref(p):return {'file':p.relative_to(ROOT).as_posix(),'sha256':sha(p.read_bytes())}
def checked(r):
    p=ROOT/r['file'];require(p.resolve().is_relative_to(ROOT) and sha(p.read_bytes())==r['sha256'],'Changed classic evidence: '+r['file']);return p
def put(p,data,check):
    require(p.resolve().is_relative_to(BASE),'Classic catalogue output escaped scope')
    if check:require(p.read_bytes()==data,'Classic catalogue readonly replay differs: '+str(p))
    else:p.write_bytes(data)
def jsave(p,data,check):put(p,(json.dumps(data,ensure_ascii=False,indent=2)+'\n').encode(),check)

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--check',action='store_true');args=parser.parse_args()
    rows=[];provenance=[];lines=['# 20位经典人物：逐成图实际参考','','前三位由获批三人板忠实整理；其余17位按获批画风新作。所有实际输入在调用前打开，未附加的上游/公共参考不算本次附件。原始返回、包装图和诊断图分开列出。','']
    for slug,name,work,role in HEROES:
        folder=BASE/slug;meta_path=folder/'master.json';meta=json.loads(meta_path.read_bytes());raw_path=checked(meta['rawMaster']);pack_path=checked(meta['packagedMaster']);generation_path=checked(meta['generation']);job_path=checked(meta['request'])
        gen=json.loads(generation_path.read_bytes());job=json.loads(job_path.read_bytes());actual=json.loads(checked(gen['submission']).read_bytes())['input']
        require(actual==job['input'],'Classic actual submission differs')
        expected_refs=[]
        for r in job['references']:
            p=Path(r.get('absolutePath',r['file']));require(p.is_absolute() and p.resolve().is_relative_to(ROOT),'Classic image ref scope')
            require(sha(p.read_bytes())==r['sha256'],'Classic actual ref changed');expected_refs.append({'absolutePath':str(p),'sha256':r['sha256'],'purpose':r['purpose']})
        require([r['sha256'] for r in expected_refs]==[r['sha256'] for r in gen['references']],'Actual image ref order/SHA differs')
        require([Path(r['absolutePath']).resolve() for r in expected_refs]==[Path(p).resolve() for p in actual['referenced_image_paths']],'Actual submitted ref paths differ')
        with Image.open(raw_path) as r,Image.open(pack_path) as p:
            r.load();p.load();require(r.mode==p.mode=='RGBA' and p.size==(1536,1536),'Classic RGBA packaging differs')
            exact=(r.size==(1254,1254) and p.crop((141,141,1395,1395)).tobytes()==r.tobytes())
            require(exact,'This catalogue requires complete unresampled1254 RGBA embedding')
        outputs=[raw_path,pack_path]+[checked(r) for r in meta['diagnostics']]
        for output in outputs:
            lines+=['## '+str(output),'']+[ '- `'+r['absolutePath']+'` — '+r['purpose']+'。' for r in expected_refs]+['']
            provenance.append({'output':ref(output),'outputAbsolutePath':str(output),'actualGenerationReferences':expected_refs,'rawGeneration':ref(generation_path),'technicalTransformation':meta['normalization'] if output!=raw_path else None})
        rows.append({'slug':slug,'displayName':name,'classicWork':work,'plannedNativeRoleId':role,'roleAllocationMeaning':'Project authored new appearance allocation, not recovered original identity',
            'rawMaster':ref(raw_path),'packagedMaster':ref(pack_path),'masterMetadata':ref(meta_path),'generation':ref(generation_path),'request':ref(job_path),
            'actualReferences':expected_refs,'completeRawRgbaPreserved':exact,'warnings':meta['warnings'],'styleApproved':True,
            'specificAppearanceApprovedOnThreeHeroBoard':slug in {'guan-yu','lin-chong','sun-wukong'},'nativeFramesExported':0,'nativeRuntimeVerified':False})
    font_path=Path('C:/Windows/Fonts/msyh.ttc');require(font_path.exists(),'Recorded review label font missing')
    font=ImageFont.truetype(str(font_path),26);small=ImageFont.truetype(str(font_path),17);title=ImageFont.truetype(str(font_path),30)
    contacts=[]
    for theme,bg,fg in [('light',(246,239,224),(32,67,56)),('dark',(25,52,48),(245,231,194))]:
        sheet=Image.new('RGB',(1500,1450),bg);draw=ImageDraw.Draw(sheet);draw.text((750,27),'三国 · 水浒 · 西游  /  道家Q版人物母版',font=title,fill=fg,anchor='mm')
        members=[]
        for i,row in enumerate(rows):
            x=(i%5)*300;y=65+(i//5)*345
            with Image.open(checked(row['packagedMaster'])) as im:scaled=im.convert('RGBa').resize((300,300),Image.Resampling.LANCZOS).convert('RGBA')
            sheet.paste(scaled,(x,y),scaled);draw.text((x+150,y+306),row['displayName'],font=font,fill=fg,anchor='mm');draw.text((x+150,y+332),row['classicWork'],font=small,fill=fg,anchor='mm')
            members.append({'absolutePath':str(ROOT/row['packagedMaster']['file']),**row['packagedMaster'],'placement':[x,y,300,300]})
        out=BASE/f'contact-20-{theme}.png';buffer=io.BytesIO();sheet.save(buffer,format='PNG');put(out,buffer.getvalue(),args.check);contacts.append(ref(out))
        lines+=['## '+str(out),'','技术拼图，由以下20张自有透明母版整画布缩放排列，未生成新人物；标签字体`'+str(font_path)+'`，仅记录路径与SHA、不分发字体文件。','']
        for member in members:lines+=['- 拼图原图 `'+member['absolutePath']+'`。']
        lines+=['']
        provenance.append({'output':ref(out),'outputAbsolutePath':str(out),'referenceCompositeMembers':members,'actualGenerationReferencesMeaning':'Each member has its exact actual generation inputs listed separately above; this technical contact did not invoke imagegen'})
    jsave(BASE/'reference-inputs-all-20261129.json',{'schemaVersion':1,'outputs':provenance,'referenceCompositeFont':{'absolutePath':str(font_path),'sha256':sha(font_path.read_bytes())}},args.check)
    put(BASE/'REFERENCE_IMAGES_ALL_20261129.md',('\n'.join(lines)+'\n').encode(),args.check)
    catalog={'schemaVersion':1,'characters':rows,'characterCount':20,'classicWorkCounts':dict(Counter(r['classicWork'] for r in rows)),
        'successfulBuiltinImageReturnsForTheseSelectedRawMasters':20,'toolCallsForPreviewOrNativeLayerTrialsNotIncluded':True,'actualModelAndQualityVerified':False,
        'uniqueRawMasterHashes':len({r['rawMaster']['sha256'] for r in rows}),'completeRawRgbaPreservedCount':sum(r['completeRawRgbaPreserved'] for r in rows),
        'contacts':contacts,'referenceInputs':ref(BASE/'reference-inputs-all-20261129.json'),'referenceMarkdown':ref(BASE/'REFERENCE_IMAGES_ALL_20261129.md'),
        'rawMarginWarnings':sum(len(r['warnings']) for r in rows),'builder':ref(Path(__file__).resolve()),'sourceProgramsExecuted':False,'guiUsed':False,
        'completeCharacterAnimations':False,'allNativeCharactersReplaced':False,'fullGameArtComplete':False}
    jsave(BASE/'roster.json',catalog,args.check)
    print(json.dumps({k:v for k,v in catalog.items() if k not in ['characters']},ensure_ascii=False))
if __name__=='__main__':main()
