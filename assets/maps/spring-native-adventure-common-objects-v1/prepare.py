"""Register the original adventure altar and repeating stone bridge."""

import argparse
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE=Path(__file__).resolve().parent
FIT=runpy.run_path(str(HERE.parent/'spring-native-standing-prop-fit-v1/prepare.py'))
M,G,CODEC=FIT['M'],FIT['G'],FIT['CODEC']
SOURCE,READER=G['SOURCE'],G['READER']
GEOMETRY=HERE/'source-geometry.json'


def capture():
    _, altar, issue=next(G['native_sources']((17061,)))
    if issue:
        raise ValueError(issue)
    catalog=G['catalog']()
    bridge=catalog[17072]
    index=(SOURCE/'object.idx').read_bytes()
    pkg=(SOURCE/'object.pkg').read_bytes()
    index_rows={G['key'](entry['path']):entry for entry in READER.parse_index(index,len(pkg))['entries']}
    entry=index_rows[G['key'](bridge['candidatePath'])]
    original,_=READER.unpack_resource(pkg,entry)
    info,_=CODEC['inspect_native'](original,metadata_only=True)
    frame,=info['frames']
    source=CODEC['decode_native_frame'](original,frame)
    if (source.size,source.getchannel('A').getextrema(),frame['frameOffset'],
            bridge['mapElemOffsetRaw'],bridge['footprintCells'])!=((52,120),(255,255),[0,0],[6,0],[1,3]):
        raise ValueError('The pinned bridge framing changed')
    if bridge['usedByMapCount']!=1 or catalog[17083]['usedByMapCount']!=0:
        raise ValueError('The independent bridge path registrations changed')
    path=G['MAPS']/'pve16_4.json'
    layout=M['load'](path)
    native='pve16_4.map'
    with ZipFile(G['SOURCE_ARCHIVE']) as archive:
        G['registry'](archive.read(M['ARCHIVE_MEMBER']),17072)
        map_sha=M['hash_bytes'](archive.read(G['MAP_PREFIX']+native))
    values,=[layer['values'] for layer in layout['layers'] if layer['index']==1]
    width=layout['header']['width']
    anchors=[(j%width,j//width) for j,value in enumerate(values) if value==17072]
    if anchors!=[(9,34),(9,37)] or values.count(-17072)!=4 or any(
            values[(y+dy)*width+x]!=-17072 for x,y in anchors for dy in (1,2)):
        raise ValueError('Native bridge placement and signed footprint no longer agree')
    if map_sha!=layout['source']['sha256'] or M['hash_bytes'](original)!=bridge['dimgSha256']:
        raise ValueError('Pinned original bridge resource or map differs')
    art=bridge['runtimeOriginalArt']
    return {'schemaVersion':1,'items':[altar,{'elementId':17072,
        'nativePath':entry['path'].replace('\\','/'),'sourceSha256':bridge['dimgSha256'],'sourceLength':len(original),
        'headerHex':original[:68].hex(),'nativeSize':[52,120],'mapUses':[{'map':native,'layer':1,'count':2,'signed':4,'sha256':map_sha}],
        'nativeOffset':[0,0],'mapElementOffset':[6,0],'anchors':[list(spot) for spot in anchors],
        'originalArtwork':{'file':art['file'],'sha256':art['sha256']},
        'originalProvenance':{'file':art['provenanceRecord'],'sha256':art['provenanceSha256']}}]}


def altar_art(art,row):
    alpha=art.getchannel('A')
    crop=alpha.point(lambda value:255 if value>=16 else 0).getbbox()
    picture=art.crop(crop).convert('RGBa').resize(tuple(row['nativeSize']),Image.Resampling.LANCZOS).convert('RGBA')
    opacity=picture.getchannel('A')
    highest_row=row['sourceAlpha'][1]['box'][3]
    shadow=opacity.crop((0,highest_row,picture.width,picture.height)).point(lambda value:min(value,24))
    opacity.paste(shadow,(0,highest_row))
    picture.putalpha(opacity)
    return picture


def bridge_art(art,row):
    width,height=row['nativeSize']
    crop=art.getchannel('A').point(lambda value:255 if value>=16 else 0).getbbox()
    paint=art.crop(crop).convert('RGBa').resize((width,height),Image.Resampling.LANCZOS).convert('RGBA')
    pixels=paint.load()
    result=Image.new('RGBA',paint.size)
    target=result.load()
    coverage={y:[x for x in range(width) if pixels[x,y][3]>=236] for y in range(height)}
    active=[y for y,row in coverage.items() if row]
    for y in range(height):
        donor_y=min(active,key=lambda row:abs(y-row))
        solid=coverage[donor_y]
        for x in range(width):
            color=pixels[x,y]
            if color[3]!=255:
                support=pixels[min(solid,key=lambda p:abs(x-p)),donor_y]
                alpha=color[3]/255
                color=tuple(round(front*alpha+back*(1-alpha)) for front,back in zip(color[:3],support[:3]))+(255,)
            target[x,y]=color
    for x in range(width):
        edge=tuple(round((a+b)/2) for a,b in zip(target[x,0],target[x,height-1]))
        for shift in range(4):
            strength=(4-shift)/4
            for y in (shift,height-1-shift):
                target[x,y]=tuple(round(a*(1-strength)+b*strength) for a,b in zip(target[x,y],edge))
    return result


def export(data,check):
    decoded_frames=[]
    items=[]
    for row, paint in zip(data['items'],(altar_art,bridge_art),strict=True):
        ident=row['elementId']
        M['checked'](row['originalProvenance'])
        with Image.open(M['checked'](row['originalArtwork'])) as source:
            picture=paint(source,row)
        hdr=bytes.fromhex(row['headerHex'])
        out, _, [(frame,decoded)]=CODEC['replace_frames'](hdr+bytes(row['sourceLength']-len(hdr)),{0:picture})
        if out[:68]!=hdr or frame['frameOffset']!=row['nativeOffset']:
            raise ValueError(f'{ident}: changed native frame geometry')
        if ident==17061:
            error,area=FIT['compare'](row['sourceAlpha'],decoded.getchannel('A'))
            if error>1 or area>.12:
                raise ValueError(f'Altar alpha mismatch: {error}px / {area:.3%}')
        elif (decoded.getchannel('A').getextrema()!=(255,255) or
              decoded.crop((0,0,52,1)).tobytes()!=decoded.crop((0,119,52,120)).tobytes()):
            raise ValueError('The two repeated native bridge sections still have a junction')
        dest=HERE/str(ident)
        items.append({'nativePath':row['nativePath'],'sourceSha256':row['sourceSha256'],'elementId':ident,
                  **M['persist'](dest/Path(row['nativePath']).name,out,check),
                  'frames':[{'index':0,**M['persist_png'](dest/'native-00.png',decoded,check)}]})
        decoded_frames.append(decoded)
    altar,bridge=decoded_frames
    contact=Image.new('RGB',(330,282),'#2a3737')
    draw=ImageDraw.Draw(contact)
    draw.text((26,10),'17061',fill='#f3e8c4')
    draw.text((220,10),'17072',fill='#f3e8c4')
    contact.paste(altar,(32,42),altar)
    contact.paste(bridge,(215,22))
    contact.paste(bridge,(215,142))
    preview=M['persist_png'](HERE/'native-contact.png',contact,check)
    M['persist_json'](HERE/'manifest.json',{'schemaVersion':1,'sourceGeometry':M['evidence'](GEOMETRY),'preview':preview,'items':items},check)
    print('Verified altar shadow and full 52-pixel stone bridge junction in original native placement.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture',action='store_true')
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--verify-source',action='store_true')
    parser.add_argument('--verify-client-maps',type=Path)
    args=parser.parse_args()
    if args.capture:
        M['persist_json'](GEOMETRY,capture(),args.check)
    data=M['load'](GEOMETRY)
    if args.verify_source and data!=capture():
        raise ValueError('Original adventure source geometry changed')
    if args.verify_client_maps:
        G['verify_live_maps'](data,args.verify_client_maps)
    export(data,args.check)
