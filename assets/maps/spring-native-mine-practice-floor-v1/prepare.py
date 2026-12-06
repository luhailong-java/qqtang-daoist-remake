"""Prepare the observed mine wall and practice floor seams from existing original art."""

import argparse
from collections import Counter, defaultdict
from pathlib import Path
import re
import runpy
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageDraw


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
UTILITY = runpy.run_path(str(HERE.parent / "spring-native-exploration-jade-tree-16110-v1/prepare.py"))
FLOOR = UTILITY["FLOOR"]
CODEC = UTILITY["CODEC"]
READER = UTILITY["READER"]
REGISTRY = UTILITY["REGISTRY"]
ARCHIVE = UTILITY["ARCHIVE"]
ORIGINAL = UTILITY["ORIGINAL"]
PREFIX = "QQTang-Local/runtime/client-patched/"
ARCHIVE_SHA = "fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7"
SIZE = (40,40)
TILES = {
    4041: (1,6,459,4041,5),
    4042: (1,6,459,4042,5),
    15001: (2,4,393,5001,0),
    15019: (2,4,387,5019,0),
    15023: (2,2,390,5023,7),
}
EXPECTED_SEAMS = {
    ("down",4041,4041):412,
    ("down",4042,4042):412,
    ("right",4042,4041):445,
    ("right",4041,4042):1,
    ("right",15001,15001):2,
    ("down",15001,15001):2,
    ("right",15001,15019):363,
    ("right",15019,15001):363,
    ("down",15001,15019):359,
    ("down",15019,15001):359,
    ("right",15023,15023):364,
    ("down",15023,15023):360,
}

digest = UTILITY["digest"]
read = UTILITY["read"]
record = UTILITY["record"]
write = UTILITY["write"]
write_json = UTILITY["write_json"]
write_png = UTILITY["write_png"]
package = UTILITY["package"]


def use_evidence(archive, verify_client):
    uses = defaultdict(list)
    seams = Counter()
    adjacent = defaultdict(Counter)
    original_maps = set()
    for file in sorted(UTILITY["MAPS"].glob("*.json")):
        document = read(file)
        width,height = document["header"]["width"], document["header"]["height"]
        for layer in document["layers"]:
            cells=layer["values"]
            counts=Counter(cells)
            active=counts.keys() & TILES.keys()
            if any(counts[-element] for element in TILES):
                raise ValueError(f"Unexpected signed placement of target tile in {file.name}")
            if not active:
                continue
            if len(cells)!=width*height:
                raise ValueError(f"Tile coordinates unavailable in {file.name}")
            source_name=f"map/{file.stem}.map"
            raw_map=archive.read(PREFIX+source_name)
            sha=digest(raw_map)
            if (document["source"]["sha256"]!=sha
                    or (verify_client is not None and digest((verify_client/source_name).read_bytes())!=sha)):
                raise ValueError(f"Source map bytes changed: {source_name}")
            original_maps.add(source_name)
            for element in active:
                if layer["index"]!=TILES[element][0]:
                    raise ValueError(f"Unexpected map layer for {element} at {file.name}")
                uses[element].append({"nativePath":source_name,"sha256":sha,"layer":layer["index"],
                                      "placements":counts[element],"evidence":record(file)})
            for index,element in enumerate(cells):
                if element not in active:
                    continue
                x,y=index%width,index//width
                offsets={"left":-1 if x else None,"right":1 if x+1<width else None,
                         "up":-width if y else None,"down":width if y+1<height else None}
                for direction,step in offsets.items():
                    other=cells[index+step] if step is not None else "edge"
                    adjacent[element][(direction,other)]+=1
                    if direction in ("right","down") and other in TILES:
                        seams[direction,element,other]+=1
    if seams!=EXPECTED_SEAMS:
        raise ValueError(f"Actual neighbor topology changed: {dict(seams)}")
    if original_maps and len(original_maps)!=12:
        raise ValueError("Unexpected number of original maps")
    for element, use in uses.items():
        if (len(use),sum(row["placements"] for row in use))!=TILES[element][1:3]:
            raise ValueError(f"Original usage changed for tile {element}")
    return uses,seams,adjacent,original_maps


def opaque_art(row, margin):
    own=row["runtimeOriginalArt"]
    path=ROOT/own["file"]
    provenance=record(ROOT/own["provenanceRecord"])
    if (record(path)["sha256"],provenance["sha256"])!=(own["sha256"],own["provenanceSha256"]):
        raise ValueError(f"Original art provenance differs for {path.name}")
    crop=(margin,margin,160-margin,160-margin)
    with Image.open(path) as art:
        safe=art.crop(crop)
        if art.mode!="RGBA" or art.size!=(160,160) or safe.getchannel("A").getextrema()[0]<247:
            raise ValueError(f"Original 4x crop is not opaque: {path.name}")
        core=safe.convert("RGB").resize(SIZE,Image.Resampling.LANCZOS)
    return core,{"sourceArt":record(path),"sourceProvenance":provenance,"ownCropLTRB":crop,
                 "generationRecords":[record(ROOT/name) for name in own["generationRecords"]]}


def edge_location(edge, position, inset):
    if edge=="left":
        return inset,position
    if edge=="right":
        return 39-inset,position
    if edge=="top":
        return position,inset
    if edge=="bottom":
        return position,39-inset
    raise ValueError(f"Invalid seam edge {edge}")


def match_edges(images, edges):
    """Match a proven group of native boundary pixels, fading only inside the edge."""
    for inset in (0,1):
        for position in range(40):
            slots=[(images[element], edge_location(edge,position,inset)) for element,edge in edges]
            pixels=[image.getpixel(xy) for image,xy in slots]
            common=tuple((sum(values)+len(values)//2)//len(values) for values in zip(*pixels,strict=True))
            for (image,xy),previous in zip(slots,pixels,strict=True):
                adjusted=common if not inset else tuple((3*a+b+2)//4 for a,b in zip(previous,common,strict=True))
                image.putpixel(xy,adjusted)


def registered_tiles(cores):
    desc={element:tile.copy() for element,tile in cores.items()}
    for element in (4041,4042):
        match_edges(desc,[(element,"top"),(element,"bottom")])
    match_edges(desc,[(4042,"right"),(4041,"left")])
    match_edges(desc,[(4041,"right"),(4042,"left")])
    for pair in (("top","bottom"),("left","right")):
        match_edges(desc,[(element,edge) for element in (15001,15019) for edge in pair])
    desc[15023]=FLOOR["SEAMLESS"](cores[15023])
    for element,original in cores.items():
        if ImageChops.difference(desc[element].crop((2,2,38,38)),original.crop((2,2,38,38))).getbbox():
            raise ValueError(f"The seam pass changed original central art: {element}")
    return desc


def compare_seams(decoded,seams):
    checks=[]
    for (direction,element,other),count in sorted(seams.items()):
        edges=("right","left") if direction=="right" else ("bottom","top")
        changed=sum(decoded[element].getpixel(edge_location(edges[0],pos,0))!=
                    decoded[other].getpixel(edge_location(edges[1],pos,0)) for pos in range(40))
        if changed:
            raise ValueError(f"Decoded native seam pixels differ: {direction}/{element}/{other}")
        checks.append({"direction":direction,"from":element,"to":other,"observedContacts":count,
                       "all40EdgePixelsMatch":True})
    return checks


def contacts(textures):
    canvas=Image.new("RGB",(597,188),"#24453f")
    label=ImageDraw.Draw(canvas)
    groupings=[
        ("Mine carved boundary",[[4042,4041]]*3),
        ("Practice alternating water",[[15001,15019,15001],[15019,15001,15019],[15001,15019,15001]]),
        ("Practice green floor",[[15023,15023,15023]]*3),
    ]
    for index,(name,grid) in enumerate(groupings):
        x=12+index*195
        label.text((x,9),name,fill="#f5e3c8")
        for row, tiles in enumerate(grid):
            for col, element in enumerate(tiles):
                canvas.paste(textures[element].convert("RGB"),(x+40*col,29+40*row))
        label.text((x,158),("4042 | 4041","15001 | 15019","15023")[index],fill="#f5e3c8")
    return canvas


def build(check, verify_client):
    data,idx,entries=package(ORIGINAL)
    catalog={r["elementId"]:r for r in read(UTILITY["PRODUCTION"])["elements"]}
    with ZipFile(ARCHIVE) as archive:
        if archive.read(PREFIX+"data/object.idx")!=idx:
            raise ValueError("Fixed source index differs from release")
        registry=archive.read(REGISTRY)
        uses,seams,neighbors,files=use_evidence(archive,verify_client)
    blocks=re.split(rb"(?m)^class\s+(QQTMapElem\d+)\b[^\r\n]*",registry)
    classes=dict(zip(blocks[1::2],blocks[2::2],strict=True))
    by_path={row["path"].replace("\\","/").lower():row for row in entries}
    cores,lineage={},{}
    for element,(layer,_,_,art_id,margin) in TILES.items():
        row=catalog[element]
        if (row["footprintCells"],row["mapElemOffsetRaw"],row["lifeTime"],row["canMove"],row["gridAttr"]) != (
                [1,1],[0,0],-1,0,[3855] if layer==2 else [0]):
            raise ValueError(f"Pinned static tile geometry changed: {element}")
        image_id=re.findall(rb"(?m)^\s*imageID\s*=\s*(\d+)",classes[f"QQTMapElem{element}".encode()])
        if image_id!=[str(element).encode()] or row["usedByMapCount"]!=TILES[element][1]:
            raise ValueError(f"Pinned map image identity changed: {element}")
        other=catalog[art_id]
        if element!=art_id and (not row["samePictureAlias"]
                or any(row[key]!=other[key] for key in ("visibleContentSha256","dimgSha256","selectedFrameSize"))):
            raise ValueError(f"Practice source no longer has the exact visible alias to {art_id}")
        cores[element], lineage[element]=opaque_art(other,margin)

    composite=registered_tiles(cores)
    installed,specs,source,resolved={},{},[],[]
    for element in TILES:
        row=catalog[element]
        path=row["candidatePath"].replace("\\","/")
        key=path.lower()
        entry=by_path[key]
        prefix=key.removesuffix("_stand.img")+"_"
        peers=[name for name in by_path if name.startswith(prefix)]
        pointers=[r for r in entries if r["packageOffset"]==entry["packageOffset"]]
        if not key.endswith("_stand.img") or peers!=[key] or pointers!=[entry]:
            raise ValueError(f"Unexpected source variants or shared package pointer: {element}")
        original,compressed=READER.unpack_resource(data,entry)
        meta,_=CODEC["inspect_native"](original,metadata_only=True)
        frame,=meta["frames"]
        legacy=CODEC["decode_native_frame"](original,frame)
        if (digest(original)!=row["dimgSha256"] or compressed!=row["compressedStreamSha256"]
                or meta["version"]!=65536 or not meta["strictDeclaredStructureAccepted"] or meta["directions"]!=1
                or frame["frameOffset"]!=[0,0] or frame["pixelDataOffset"]!=68 or frame["pixelMode"]!=3
                or legacy.size!=SIZE or legacy.getchannel("A").getextrema()!=(255,255)):
            raise ValueError(f"Pinned native one-cell envelope changed: {element}")
        encoded,_,[(stored,image)]=CODEC["replace_frames"](original,{0:composite[element].convert("RGBA")})
        if (len(original)!=len(encoded) or encoded[:68]!=original[:68] or original==encoded
                or stored["frameOffset"]!=frame["frameOffset"] or image.getchannel("A").getextrema()!=(255,255)):
            raise ValueError(f"Encoded frame did not preserve native envelope and opacity: {element}")
        patch=write(HERE/str(element)/Path(path).name,encoded,check)
        png=write_png(HERE/str(element)/"native-00.png",image,check)
        keys={"nativePath":path,"sourceSha256":digest(original),"sourcePacked":True,"sourceLoose":False}
        source.append({**keys,"metadata":meta,"sourcePackageEntry":entry,"sourceCompressedSha256":compressed})
        resolved.append({**keys,**patch,"elementId":element,"frames":[{"index":0,**png}]})
        installed[element]=image
        specs[element]={"elementId":element,"sourceArtId":TILES[element][3],"nativePath":path,
                        **lineage[element],"sourceVisibleContentSha256":row["visibleContentSha256"],
                        "mapElementOffset":row["mapElemOffsetRaw"],"gridAttr":row["gridAttr"],
                        "mapUses":uses[element],"originalOutsideNeighbors":[
                            {"direction":direction,"other":neighbor,"count":count}
                            for (direction,neighbor),count in sorted(neighbors[element].items(),key=lambda x: str(x[0]))
                            if neighbor not in TILES],
                        "nativeSize":SIZE,"nativeFrameOffset":frame["frameOffset"],"opaqueNativePixels":1600}
    seam_results=compare_seams(installed,seams)
    proof=write_json(HERE/"source-geometry.json",{
        "schemaVersion":1,"nativeRegistry":{"archiveMember":REGISTRY,"sha256":digest(registry)},
        "uniqueMaps":len(files),"totalPlacements":sum(row[2] for row in TILES.values()),
        "verifiedSameGroupSeamContacts":sum(row["observedContacts"] for row in seam_results),
        "decodedSeamChecks":seam_results,"items":list(specs.values()),
    },check)
    preview=write_png(HERE/"repeat-preview.png",contacts(installed),check)
    result={"schemaVersion":1,"sourceGeometry":proof,"repeatPreview":preview,"items":resolved,
            "nativeRuntimeVerified":False,"userVisualAccepted":False}
    write_json(HERE/"manifest.json",result,check)
    return result,source


def overlay(result,sources,base,out,check):
    pack,index,entries=package(base)
    paths={row["path"].replace("\\","/").lower():row for row in entries}
    for item in sources:
        entry=paths[item["nativePath"].lower()]
        raw,compressed=READER.unpack_resource(pack,entry)
        if (entry!=item["sourcePackageEntry"] or digest(raw)!=item["sourceSha256"]
                or compressed!=item["sourceCompressedSha256"]):
            raise ValueError(f"Package base already changed selected source: {item['nativePath']}")
    contract={"schemaVersion":1,"sourceArchiveSha256":ARCHIVE_SHA,
              "sourcePackage":{"sha256":digest(pack)},"sourceIndex":{"sha256":digest(index)},"items":sources}
    proof=write_json(out/"source-contract.json",contract,check)
    manifest=out/"manifest.json"
    write_json(manifest,{"schemaVersion":1,"purpose":"Original mine edges and practice floor seams",
                         "sourceContract":proof,"items":result["items"]},check)
    return manifest,contract


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check",action="store_true")
    parser.add_argument("--fixture",action="store_true")
    parser.add_argument("--base-data",type=Path,default=ORIGINAL)
    parser.add_argument("--verify-client-maps",type=Path)
    parser.add_argument("--overlay",choices=("mine-practice-fixture-overlay-v1","mine-practice-live-overlay-v1"),
                        default="mine-practice-fixture-overlay-v1")
    args=parser.parse_args()
    result,sources=build(args.check,args.verify_client_maps)
    manifest,contract=overlay(result,sources,args.base_data,HERE/args.overlay,args.check)
    if args.fixture:
        UTILITY["fixture"](args.base_data,manifest,contract,args.check)
    print("Five original native 40x40 tiles, 12 maps, 2088 placements, 3442 verified adjacency seams.")


if __name__=="__main__":
    main()
