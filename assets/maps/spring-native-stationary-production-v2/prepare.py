"""Fit reviewed original artwork to the remaining freestanding native map props."""

import argparse
from collections import Counter, defaultdict
from pathlib import Path
import re
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REG = runpy.run_path(str(HERE.parent/"spring-native-stationary-field-wave-v1/prepare.py"))
FIXTURE = runpy.run_path(str(HERE.parent/"spring-native-exploration-jade-tree-16110-v1/prepare.py"))
FLOOR = REG["FLOOR"]
CODEC = REG["CODEC"]
READER = REG["READER"]
ORIGINAL = REG["ORIGINAL"]
ARCHIVE = REG["ARCHIVE"]
ARCHIVE_SHA = REG["ARCHIVE_SHA"]
PREFIX = REG["PREFIX"]
REGISTRY = REG["REGISTRY"]
SELECTION = HERE/"selection.json"

package = REG["package"]
digest = REG["digest"]
record = REG["record"]
read = REG["read"]
write = REG["write"]
write_json = REG["write_json"]
write_png = REG["write_png"]


def source_registry(raw, elements):
    split = re.split(rb"(?m)^class\s+(QQTMapElem\d*)\b([^\r\n]*)", raw)
    declarations = {name: (header,content) for name,header,content in
                    zip(split[1::3],split[2::3],split[3::3],strict=True)}
    inherited = REG["assignments"](declarations[b"QQTMapElem"][1])
    fields = {}
    for element,row in elements.items():
        head,body = declarations[f"QQTMapElem{element}".encode()]
        if head.strip()!=b"(QQTMapElem):":
            raise ValueError(f"Map element does not directly inherit verified defaults: {element}")
        value = inherited | REG["assignments"](body)
        expected = {"imageID":element,"LifeTime":-1,"canMove":0,"canDoSpecial":0,
                    "size":tuple(row["footprintCells"]),"GridAttr":tuple(row["gridAttr"]),
                    "offset":tuple(row["mapElemOffsetRaw"])}
        if any(value.get(key)!=data for key,data in expected.items()):
            raise ValueError(f"Static registry no longer declares the same object: {element}")
        fields[element] = expected
    return fields


def source_maps(archive, ids, verify_client):
    usage = defaultdict(list)
    signed = Counter()
    files = {}
    for path in sorted(FLOOR["MAPS"].glob("*.json")):
        data = read(path)
        for layer in data["layers"]:
            counts = Counter(layer["values"])
            for element in ids:
                signed[element] += counts[-element]
            active = counts.keys() & ids
            if not active:
                continue
            if layer["index"] != 1:
                raise ValueError(f"One selected scenic object is on a non-scenic layer: {path.name}")
            relative = f"map/{path.stem}.map"
            if relative not in files:
                sha = data["source"]["sha256"]
                if (digest(archive.read(PREFIX+relative))!=sha or
                        (verify_client and digest((verify_client/relative).read_bytes())!=sha)):
                    raise ValueError(f"Native map differs from pinned bytes: {relative}")
                files[relative] = sha
            for element in active:
                usage[element].append({"nativePath":relative,"layer":1,"placements":counts[element],
                    "sha256":files[relative],"evidence":record(path),
                    "signedUseMarkers":counts[-element]})
    if usage.keys()!=ids:
        raise ValueError("One selected scenic object was absent from the native coverage")
    return usage,files,signed


def render_review(previews):
    columns = 6
    row_height = 128
    width = columns*144
    board = Image.new("RGBA", (width, row_height*((len(previews)+columns-1)//columns)), "#27423c")
    label = ImageDraw.Draw(board)
    for position,(element,image) in enumerate(previews.items()):
        left,top = position%columns*144,position//columns*row_height
        label.text((left+4,top+5),str(element),fill="#f6e3c2")
        preview=image.copy()
        preview.thumbnail((132,102),Image.Resampling.LANCZOS)
        board.alpha_composite(preview,(left+(144-preview.width)//2,top+120-preview.height))
    return board.convert("RGB")


def frame_output(element, row, paint, path, original, compressed, target, check):
    metadata, _ = CODEC["inspect_native"](original,metadata_only=True)
    frame, = metadata["frames"]
    sha = digest(original)
    if (metadata["version"]!=65536 or not metadata["strictDeclaredStructureAccepted"]
            or metadata["directions"]!=1 or frame["empty"] or frame["pixelMode"]!=3
            or frame["pixelDataOffset"]!=68 or sha!=row["dimgSha256"]
            or compressed!=row["compressedStreamSha256"] or metadata["trailingByteLength"]):
        raise ValueError(f"Unexpected native frame envelope: {path}")
    source=CODEC["decode_native_frame"](original,frame)
    opacity=source.getchannel("A")
    if opacity.getextrema()!=(0,255):
        raise ValueError(f"Selected shape is not a transparent standalone prop: {element}")
    before=REG["coverage"](opacity)
    with Image.open(paint) as own:
        registered, transform = REG["MOTION"]["registration"](own,{"index":0,"nativeSize":list(source.size),"sourceAlpha":before})
    native, _, [(stored,image)]=CODEC["replace_frames"](original,{0:registered})
    after=REG["coverage"](image.getchannel("A"))
    deviation=REG["accept_alpha"](before,after,element)
    if (len(native)!=len(original) or native[:68]!=original[:68] or stored["frameOffset"]!=frame["frameOffset"]
            or native==original or image.getchannel("A").getextrema()!=(0,255)):
        raise ValueError(f"Native encoded result does not preserve the source envelope: {element}")
    patch=write(target/str(element)/Path(path).name,native,check)
    preview=write_png(target/str(element)/"native-00.png",image,check)
    geometry={"nativeFrameSize":list(image.size),"nativeFrameOffset":stored["frameOffset"],
              "nativeHeaderSha256":digest(original[:68]),"sourceAlpha":before,"decodedAlpha":after,
              "deviation":deviation,"registration":transform}
    return patch,preview,image,geometry,metadata


def build(plan, target, check, verify_client):
    data, index, records = package(ORIGINAL)
    catalog = {row["elementId"]:row for row in read(FLOOR["PRODUCTION"])["elements"]}
    elements = {row["elementId"]:catalog[row["elementId"]] for row in plan}
    with ZipFile(ARCHIVE) as archive:
        if archive.read(PREFIX+"data/object.idx")!=index:
            raise ValueError("Fixed native object index differs")
        raw_registry=archive.read(REGISTRY)
        registry=source_registry(raw_registry,elements)
        usages, maps, signed=source_maps(archive,set(elements),verify_client)
    items,sources,evidence,previews=[],[],[],{}
    aliases={}
    for item in plan:
        element=item["elementId"]
        row=elements[element]
        path=row["candidatePath"].replace("\\","/")
        key=path.lower()
        usage=usages[element]
        info=(
            key, row["runtimeOriginalArt"]["file"],len(usage),
            sum(r["placements"] for r in usage),signed[element],
        )
        if info!=tuple(item[n] for n in ("path","art","maps","placements","signedMarkers")):
            raise ValueError(f"Scenic selection evidence changed: {element}")
        if {r["nativePath"].removeprefix("map/") for r in usage}!={r["file"] for r in row["usedByMaps"]}:
            raise ValueError(f"Original map catalog is inconsistent for {element}")
        record_source=records[key]
        prefix=key.removesuffix("_stand.img")+"_"
        if (not key.endswith("_stand.img")
                or [path for path in records if path.startswith(prefix)]!=[key]
                or sum(r["packageOffset"]==record_source["packageOffset"] for r in records.values())!=1):
            raise ValueError(f"A selected path has another action or a shared pointer: {path}")
        original,compressed=READER.unpack_resource(data,record_source)
        paint,lineage=REG["source_art"](row)
        patch,png,preview,framing,metadata=frame_output(element,row,paint,path,original,compressed,target,check)
        sha=digest(original)
        if aliases.setdefault(sha,patch["sha256"])!=patch["sha256"]:
            raise ValueError(f"Source DIMG alias diverged inside the batch: {element}")
        keys={"nativePath":path,"sourceSha256":sha,"sourcePacked":True,"sourceLoose":False}
        items.append({**keys,**patch,"elementId":element,"frames":[{"index":0,**png}]})
        sources.append({**keys,"sourcePackageEntry":record_source,"sourceCompressedSha256":compressed,
                        "metadata":metadata})
        evidence.append({"elementId":element,"nativePath":path,"sceneFamily":row["family"],
                         "registryFields":registry[element],"mapUses":usage,"signedUseMarkers":signed[element],
                         **framing,**lineage})
        previews[element]=preview
    gallery=write_png(target/"native-contact.png",render_review(previews),check)
    geometry=write_json(target/"source-geometry.json",{"schemaVersion":1,"selection":record(SELECTION),
                    "nativeRegistry":{"archiveMember":REGISTRY,"sha256":digest(raw_registry)},
                    "nativeMapCount":len(maps),"placements":sum(row["placements"] for row in plan),
                    "sourceLayer":1,"items":evidence},check)
    write_json(target/"manifest.json",{"schemaVersion":1,"staticNativePreview":gallery,"sourceGeometry":geometry,
                "items":items,"nativeRuntimeVerified":False,"userVisualAccepted":False},check)
    return items,sources,len(maps)


def overlay(items,sources,base,target,check):
    pack,index,entries=package(base)
    for item in sources:
        row=entries[item["nativePath"].lower()]
        raw,compressed=READER.unpack_resource(pack,row)
        if (row!=item["sourcePackageEntry"] or digest(raw)!=item["sourceSha256"]
                or compressed!=item["sourceCompressedSha256"]):
            raise ValueError(f"An earlier batch already changed selected source: {item['nativePath']}")
    source={"schemaVersion":1,"sourceArchiveSha256":ARCHIVE_SHA,"sourcePackage":{"sha256":digest(pack)},
            "sourceIndex":{"sha256":digest(index)},"items":sources}
    proof=write_json(target/"source-contract.json",source,check)
    manifest=target/"manifest.json"
    write_json(manifest,{"schemaVersion":1,"sourceContract":proof,"purpose":"Original freestanding scenic props","items":items},check)
    return manifest,source


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("batch",choices=("primary","detail"))
    parser.add_argument("--check",action="store_true")
    parser.add_argument("--fixture",action="store_true")
    parser.add_argument("--base-data",type=Path,default=ORIGINAL)
    parser.add_argument("--verify-client-maps",type=Path)
    parser.add_argument("--overlay",choices=("fixture","live"),default="fixture")
    args=parser.parse_args()
    plan=read(SELECTION)["batches"][args.batch]
    out=HERE/args.batch
    items,sources,maps=build(plan,out,args.check,args.verify_client_maps)
    manifest,contract=overlay(items,sources,args.base_data,
                              out/f"stationary-production-{args.batch}-{args.overlay}-v2",args.check)
    if args.fixture:
        FIXTURE["fixture"](args.base_data,manifest,contract,args.check)
    print(f"{args.batch}: {len(items)} native props, {maps} native maps, {sum(p['placements'] for p in plan)} placements")


if __name__=="__main__":
    main()
