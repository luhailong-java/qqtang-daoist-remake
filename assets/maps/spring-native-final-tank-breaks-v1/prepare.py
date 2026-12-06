"""Prepare the last three verified native tank-map destruction clips."""

import argparse
import importlib.util
from pathlib import Path

from PIL import Image, ImageFilter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SHARED = HERE.with_name('spring-native-tank-and-ornament-breaks-v1') / 'prepare.py'
IDS = (19034,19041,19042)
STANDING_PROOF = ROOT / 'assets/native-client-bundle/review-v1/manifest.json'
TRACKS = {ident: ('tank-final',(None, 2*slot, 2*slot+1)) for slot,ident in enumerate(IDS)}


def pipeline():
    spec=importlib.util.spec_from_file_location('native_tank_break_pipeline',SHARED)
    tool=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tool)
    tool.HERE=HERE
    tool.TANK_IDS=IDS
    tool.ATLASES={'tank-final':(2,3)}
    tool.TRACKS=TRACKS
    tool.REVISED={}
    tool.SOFT_EDGES={(19041,2):('bottom',4),(19042,2):('bottom',4)}
    tool.FINE_MATTE_RADII={(19034,1):(14,),(19041,1):(14,),(19042,1):(14,)}
    tool.fragment_window=lambda source, baseline, edge, soft_rows: separate_stone_fragments(tool,source,baseline)
    return tool


def ranked_matte(picture, allowed, count, include=()):
    """Select supported painted pixels while retaining the native enclosing rectangle."""
    x0,y0,x1,y1=allowed
    opacity=picture.getchannel('A')
    spread=opacity.filter(ImageFilter.GaussianBlur(1.2))
    def strength(point):
        return opacity.getpixel(point)*(512+spread.getpixel(point))
    edges=([(x,y0) for x in range(x0,x1)],[(x,y1-1) for x in range(x0,x1)],
           [(x0,y) for y in range(y0,y1)],[(x1-1,y) for y in range(y0,y1)])
    preserved=list(dict.fromkeys([*include,*[max(side,key=strength) for side in edges]]))
    eligible={(x,y) for y in range(y0,y1) for x in range(x0,x1)}
    if not set(preserved)<=eligible or len(preserved)>count or count>len(eligible):
        raise ValueError('The near-opaque stone silhouette cannot fit its native bounding box')
    interior=sorted(eligible-set(preserved),key=lambda point:(-strength(point),point))
    return set(preserved+interior[:count-len(preserved)])


def separate_stone_fragments(tool, source, baseline):
    """Preserve the dusty last pixels while registering the clear painted fragments."""
    path,region=source
    with Image.open(path) as atlas:
        piece=atlas.crop(region)
    alpha=piece.getchannel('A')
    artwork_box=alpha.point(lambda opacity:255 if opacity>=64 else 0).getbbox()
    if not artwork_box:
        raise ValueError('The terminal fragments must have painted pixels')
    target8,target32=tool.coverage(baseline.getchannel('A'))
    left,top,right,bottom=target8['box']
    picture=Image.new('RGBA',baseline.size)
    drawn=piece.crop(artwork_box).convert('RGBa').resize((right-left,bottom-top),Image.Resampling.LANCZOS).convert('RGBA')
    picture.alpha_composite(drawn,(left,top))
    solid=ranked_matte(picture,target32['box'],target32['pixels'])
    visible=ranked_matte(picture,target8['box'],target8['pixels'],sorted(solid))
    result=Image.new('RGBA',baseline.size)
    for point in visible:
        paint=picture.getpixel(point)
        opacity=(max(96,paint[3]) if point in solid else 20)
        result.putpixel(point,(*paint[:3],opacity))
    return result,{'source':tool.record(path),'sourceRegion':region,'cropInRegion':artwork_box,
                   'nativeAreaTargets':[target8,target32],
                   'registration':'Separate model-painted fragments by ranked local alpha with a retained faint outer edge'}


def standing(tool, client):
    entries={tool.key(item['nativePath']):item for item in tool.UTIL['read'](STANDING_PROOF)['items']}
    live=None
    if client:
        data, _, rows=tool.package(client/'data')
        indexed={tool.key(row['path']):row for row in rows}
        live=data,indexed
    sources={}
    for ident in IDS:
        path=f'object/mapelem/tank/elem{ident%100}_stand.img'
        item=entries[path]
        frame,=[candidate for candidate in item['frames'] if candidate['index']==0]
        png=ROOT/frame['file']
        if tool.record(png)['sha256']!=frame['sha256'] or item['sourceSha256']==item['sha256']:
            raise ValueError('Installed original stand provenance differs: '+path)
        if live:
            data, indexed=live
            raw,_=tool.READER.unpack_resource(data,indexed[path])
            if (client/path).exists() or tool.digest(raw)!=item['sha256']:
                raise ValueError('Expected packed original standing resource differs: '+path)
            metadata,_=tool.CODEC['inspect_native'](raw,metadata_only=True)
            actual=tool.CODEC['decode_native_frame'](raw,metadata['frames'][0])
            with Image.open(png) as expected:
                if (actual.mode,actual.size,actual.tobytes())!=(expected.mode,expected.size,expected.tobytes()):
                    raise ValueError('Standing opener art differs from the installed frame: '+path)
        sources[ident]={'manifest':tool.record(STANDING_PROOF),'standingFrame':{'file':frame['file'],'sha256':frame['sha256']},
                        'nativePath':item['nativePath'],'installedStandingSha256':item['sha256']}
    return sources


def register_openers(tool, sources):
    tool.OPENING_IMAGES={ident: ROOT / row['standingFrame']['file'] for ident,row in sources.items()}
    original=tool.stand_opening
    def opening(ident, pack, entry, baseline):
        image,evidence=original(ident,pack,entry,baseline)
        evidence['standingProof']=sources[ident]
        if ident==19034:
            # No alpha above A32 may spill two pixels past the stock right border.
            # Keep the last column as the same painted color and limit only its alpha.
            right=tool.coverage(baseline.getchannel('A'))[1]['box'][2]
            edge=(right+1,0,image.width,image.height)
            alpha=image.getchannel('A')
            alpha.paste(alpha.crop(edge).point(lambda opacity:min(opacity,24)),edge[:2])
            image.putalpha(alpha)
            evidence.update({'reusedExactStandingPixels':False,'outerEdgeAlphaCap':{'region':edge,'maximum':24}})
        return image,evidence
    tool.stand_opening=opening


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--fixture',action='store_true')
    parser.add_argument('--verify-client-maps',type=Path)
    parser.add_argument('--base-data',type=Path)
    parser.add_argument('--overlay',choices=('final-tank-fixture-v1','final-tank-live-v1'),default='final-tank-fixture-v1')
    args=parser.parse_args()
    tool=pipeline()
    sources=standing(tool,args.verify_client_maps)
    register_openers(tool,sources)
    items,contracts=tool.build(args.check,args.verify_client_maps)
    geometry=tool.UTIL['read'](HERE/'art-evidence.json')
    if (sum(len(row['frames']) for row in items)!=9
            or sum(use['count'] for uses in geometry['placementById'].values() for use in uses)!=46):
        raise ValueError('The final three authored tank clips no longer match verified scope')
    base=args.base_data or tool.ORIGINAL
    package,index,entries=tool.package(base)
    by_key={tool.key(row['path']):row for row in entries}
    for source in contracts:
        entry=by_key[tool.key(source['nativePath'])]
        data,stream=tool.READER.unpack_resource(package,entry)
        if (entry,tool.digest(data),stream)!=(source['sourcePackageEntry'],source['sourceSha256'],source['sourceCompressedSha256']):
            raise ValueError('The specified base already changes '+source['nativePath'])
    directory=HERE/args.overlay
    contract={'schemaVersion':1,'sourceArchiveSha256':'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7',
              'sourcePackage':{'sha256':tool.digest(package)},'sourceIndex':{'sha256':tool.digest(index)},'items':contracts}
    proof=tool.write_json(directory/'source-contract.json',contract,args.check)
    manifest=directory/'manifest.json'
    tool.write_json(manifest,{'schemaVersion':1,'sourceContract':proof,'purpose':'Final three original tank break clips',
                              'items':items},args.check)
    if args.fixture:
        tool.UTIL['fixture'](base,manifest,contract,args.check)
    print('Verified three active tank destruction resources, nine original visible exports, and three empty terminators.')


if __name__=='__main__':
    main()
