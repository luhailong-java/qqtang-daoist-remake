"""Build the two opaque native competition arena paintings at their original anchors."""
import argparse
from collections import Counter
from pathlib import Path
import re
import runpy
from zipfile import ZipFile

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TOOLS = runpy.run_path(str(HERE.parent / 'spring-native-exploration-jade-tree-16110-v1/prepare.py'))
CODEC = TOOLS['CODEC']
READER = TOOLS['READER']
ORIGINAL = TOOLS['ORIGINAL']
MAPS = TOOLS['MAPS']
REGISTRY = TOOLS['REGISTRY']
read = TOOLS['read']
record = TOOLS['record']
write = TOOLS['write']
write_json = TOOLS['write_json']
write_png = TOOLS['write_png']
digest = TOOLS['digest']
package = TOOLS['package']
GRASS = HERE.parent / 'spring-native-shared-floor-completion-v1/12001/native-00.png'
TREE = HERE.parent / 'spring-native-exploration-jade-tree-16110-v1/native-00.png'

ELEMENTS = {
    11001: ((520,320), (1,1), [3855], 2, (1,4), 1854),
    11004: ((600,160), (15,4), [0]*60, 1, (0,0), 1416),
}
GRID_X = (19,173,330,485,642,799,957,1119,1277,1430,1597,1751,1903,2061)
GRID_Y = (6,169,328,487,646,811,966,1125,1273)


def source_placements():
    uses={element:[] for element in ELEMENTS}
    for source in sorted(MAPS.glob('*.json')):
        chart=read(source)
        width=chart['header']['width']
        for layer in chart['layers']:
            counts=Counter(layer['values'])
            for element,destination in uses.items():
                if not counts[element] and not counts[-element]:
                    continue
                _,_,_,expected_layer,anchor,_=ELEMENTS[element]
                indices=[position for position,value in enumerate(layer['values']) if value==element]
                if (len(indices)!=1 or layer['index']!=expected_layer
                        or divmod(indices[0],width)!=tuple(reversed(anchor))):
                    raise ValueError(f'Original layer or single anchor evidence changed in {source.name}')
                destination.append({'map':source.stem+'.map','layer':expected_layer,'anchor':anchor,
                    'negativeFootprintCells':counts[-element],'evidence':record(source)})
    for element, rows in uses.items():
        if len(rows)!=25 or sum(row['negativeFootprintCells'] for row in rows)!=ELEMENTS[element][-1]:
            raise ValueError(f'Original map extent observed for {element} differs')
    return uses


def floor(owned):
    with Image.open(owned) as art:
        if art.mode!='RGBA' or art.size!=(2080,1280):
            raise ValueError('Original floor is no longer the pinned 4x drawing')
        box=(GRID_X[0],GRID_Y[0],GRID_X[-1],GRID_Y[-1])
        art=art.crop(box)
        if art.getchannel('A').getextrema()[0]<150:
            raise ValueError('The trimmed floor contains an unsupported alpha hole')
        matte=Image.new('RGBA',art.size,'#ad916a')
        matte.alpha_composite(art)
        floor=Image.new('RGBA',(520,320))
        # The 13×8 painted cell boundaries are registered to the competition floor's native 40px grid.
        for j,(y0,y1) in enumerate(zip(GRID_Y,GRID_Y[1:])):
            for i,(x0,x1) in enumerate(zip(GRID_X,GRID_X[1:])):
                cell=matte.crop((x0-box[0],y0-box[1],x1-box[0],y1-box[1]))
                floor.paste(cell.resize((40,40),Image.Resampling.LANCZOS),(i*40,j*40))
    return floor, {'mode':'single opaque 13 by 8 prepainted floor; not a repeating session-wide texture',
                   'cropLTRB':box,'sourceGridX':GRID_X,'sourceGridY':GRID_Y,
                   'nativeGridX':list(range(0,521,40)),'nativeGridY':list(range(0,321,40))}


def gate(art):
    with Image.open(art) as image:
        if image.mode!='RGBA' or image.size!=(2400,640):
            raise ValueError('Original gate is no longer the pinned 4x drawing')
        front=image.convert('RGBa').resize((600,160),Image.Resampling.LANCZOS).convert('RGBA')
    with Image.open(GRASS) as image:
        if image.mode!='RGBA' or image.size!=(40,40) or image.getchannel('A').getextrema()!=(255,255):
            raise ValueError('Game-owned background grass no longer has the original seamless floor contract')
        grass=Image.blend(image,Image.new('RGBA',image.size,'#325031'),0.33)
    rear=Image.new('RGBA',(600,160))
    for y in range(0,160,40):
        for x in range(0,600,40):
            rear.paste(grass,(x,y))
    # The trees derive only from our own jade tree artwork. They sit behind the
    # authored gate and spectators and introduce no new map cells or collision.
    plants=((-12,4,54),(30,0,47),(72,4,49),(115,-3,54),(160,6,46),(201,-4,58),
            (251,2,46),(292,-3,61),(344,4,48),(391,-4,54),(435,3,48),(479,-4,54),
            (527,5,47),(572,-3,56))
    with Image.open(TREE) as jade:
        if jade.mode!='RGBA' or jade.size!=(52,62):
            raise ValueError('The game-owned jade tree support art changed')
        for x,y,width in plants:
            scaled=jade.convert('RGBa').resize((width,round(62*width/52)),Image.Resampling.LANCZOS).convert('RGBA')
            rear.alpha_composite(scaled,(x,y))
    rear.alpha_composite(front)
    return rear, {'mode':'single opaque full-width backdrop; no repeat seams within live maps',
                  'rearGrass':record(GRASS),'rearTrees':record(TREE),'rearPlantCoordinatesXyAndWidth':plants,
                  'nativeFrontPlacement':[0,0],'nativeFrontSize':[600,160],'sourcePixelsReused':False}


def build(check):
    data,index,entries=package(ORIGINAL)
    with ZipFile(TOOLS['ARCHIVE']) as archive:
        registry=archive.read(REGISTRY)
        if archive.read('QQTang-Local/runtime/client-patched/data/object.idx')!=index:
            raise ValueError('The fixed source index differs from the archive')
    chunks=re.split(rb'(?m)^class\s+(QQTMapElem\d+)\b[^\r\n]*',registry)
    classes=dict(zip(chunks[1::2],chunks[2::2],strict=True))
    definitions={row['elementId']:row for row in read(TOOLS['PRODUCTION'])['elements']}
    uses=source_placements()
    contracts,items,evidence=[],[],[]
    board=Image.new('RGBA',(602,480),'#75694e')
    for element,(dimensions,footprint,grid,layer,anchor,_) in ELEMENTS.items():
        prop=definitions[element]
        category=classes[f'QQTMapElem{element}'.encode()]
        if (re.findall(rb'(?m)^\s*imageID\s*=\s*(\d+)',category) != [str(element).encode()]
                or tuple(prop['footprintCells'])!=footprint or prop['gridAttr']!=grid
                or (prop['mapElemOffsetRaw'],prop['lifeTime'],prop['canMove'])!=([1,0],-1,0)):
            raise ValueError('Pinned static image binding or logical geometry changed')
        packed=entries[prop['packageEntry']['ordinal']]
        native_path=packed['path'].replace('\\','/')
        prefix=packed['path'].lower().removesuffix('_stand.img')+'_'
        raw,stream=READER.unpack_resource(data,packed)
        meta,_=CODEC['inspect_native'](raw,metadata_only=True)
        frame,=meta['frames']
        native_source=CODEC['decode_native_frame'](raw,frame)
        if (native_path!=prop['candidatePath'].replace('\\','/') or digest(raw)!=prop['dimgSha256']
                or stream!=prop['compressedStreamSha256'] or meta['trailingByteLength'] or meta['directions']!=1
                or native_source.size!=dimensions or tuple(meta['declaredCanvas'])!=dimensions
                or native_source.getchannel('A').getextrema()!=(255,255) or frame['frameOffset']!=[0,0]
                or frame['pixelMode']!=3 or not meta['strictDeclaredStructureAccepted']
                or [row['path'] for row in entries if row['path'].lower().startswith(prefix)
                    or row['packageOffset']==packed['packageOffset']]!=[packed['path']]):
            raise ValueError('Fixed source DIMG framing, opacity, static variants or source digest changed')
        art=prop['runtimeOriginalArt']
        path=ROOT/art['file']
        grain=record(path)
        lineage=record(ROOT/art['provenanceRecord'])
        if (grain['sha256'],lineage['sha256'])!=(art['sha256'],art['provenanceSha256']):
            raise ValueError('Original same-ID art or provenance changed')
        picture,topology=(floor(path) if element==11001 else gate(path))
        native,_,[(_,decoded)]=CODEC['replace_frames'](raw,{0:picture})
        before=frame['pixelDataOffset']
        if (len(native)!=len(raw) or native[:before]!=raw[:before] or native==raw
                or decoded.size!=dimensions or decoded.getchannel('A').getextrema()!=(255,255)):
            raise ValueError('The installed opaque art differs from the original file framing')
        save=HERE/str(element)
        png=write_png(save/'native-00.png',decoded,check)
        art_patch=write(save/Path(native_path).name,native,check)
        common={'nativePath':native_path,'sourceSha256':digest(raw),'sourcePacked':True,'sourceLoose':False}
        items.append({**common,**art_patch,'frames':[{'index':0,**png}]})
        contracts.append({**common,'sourcePackageEntry':packed,'sourceCompressedSha256':stream,'metadata':meta})
        evidence.append({'elementId':element,'originalArtwork':grain,'originalProvenance':lineage,
            'generationRecords':[record(ROOT/p) for p in art['generationRecords']],
            'mapUses':uses[element],'declaredCanvas':dimensions,'originalFrameOffset':[0,0],
            'mapElementOffset':[1,0],'logicalFootprint':footprint,'seamTopology':topology})
        board.alpha_composite(decoded,(anchor[0]*40+1,anchor[1]*40))
    preview=write_png(HERE/'native-contact.png',board.convert('RGB'),check)
    sources=write_json(HERE/'source-geometry.json',{'schemaVersion':1,'registry':REGISTRY,'registrySha256':digest(registry),
                     'sourcePackageSha256':digest(data),'sourceIndexSha256':digest(index),'items':evidence},check)
    art={'schemaVersion':1,'sourceGeometry':sources,'preview':preview,'items':items,
         'nativeRuntimeVerified':False,'userVisualAccepted':False}
    write_json(HERE/'manifest.json',art,check)
    return art,contracts


def overlay(artist,rows,base,output,check):
    data,index,entries=package(base)
    original={row['path'].replace('\\','/').lower():row for row in entries}
    for item in rows:
        entry=original[item['nativePath'].lower()]
        raw,stream=READER.unpack_resource(data,entry)
        if (entry,digest(raw),stream)!=(item['sourcePackageEntry'],item['sourceSha256'],item['sourceCompressedSha256']):
            raise ValueError(f'Active image slot differs: {item["nativePath"]}')
    contract={'schemaVersion':1,'sourceArchiveSha256':'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7',
              'sourcePackage':{'sha256':digest(data)},'sourceIndex':{'sha256':digest(index)},'items':rows}
    provenance=write_json(output/'source-contract.json',contract,check)
    manifest=output/'manifest.json'
    write_json(manifest,{'schemaVersion':1,'purpose':'Original opaque competition floor and gate',
                         'sourceContract':provenance,'items':artist['items']},check)
    return manifest,contract


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--check',action='store_true')
    cli.add_argument('--fixture',action='store_true')
    cli.add_argument('--base-data',type=Path,default=ORIGINAL)
    cli.add_argument('--overlay',choices=('match-ground-fixture-overlay-v1','match-ground-live-overlay-v1'),
                    default='match-ground-fixture-overlay-v1')
    args=cli.parse_args()
    art,rows=build(args.check)
    manifest,contract=overlay(art,rows,args.base_data,HERE/args.overlay,args.check)
    if args.fixture:
        TOOLS['fixture'](args.base_data,manifest,contract,args.check)
    print('Two original opaque arena paintings, original 13x8 floor seams and 50 native anchors on 25 maps.')
