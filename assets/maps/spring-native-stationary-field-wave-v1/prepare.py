"""Fit original, single-state scenic artwork to twelve native map resources."""

import argparse
import ast
from collections import Counter, defaultdict
import json
from pathlib import Path
import re
import runpy
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FLOOR = runpy.run_path(str(HERE.parent / "spring-native-shared-floor-completion-v1/prepare.py"))
MOTION = runpy.run_path(str(HERE.parent / "spring-native-production-motion-v1/prepare.py"))
CODEC = FLOOR["CODEC"]
READER = CODEC["reader"]
ORIGINAL = FLOOR["REFERENCE"]
ARCHIVE = ORIGINAL / "QQTang-Local-v1.3.4.zip"
ARCHIVE_SHA = "fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7"
PREFIX = "QQTang-Local/runtime/client-patched/"
REGISTRY = PREFIX + "object/mapElem/mapElem.py"
INSTALLER = ROOT / "scripts/install-native-ui.py"
SELECTION = {
    2007: (21, 424),
    4005: (21, 322),
    3010: (25, 247),
    6007: (14, 189),
    6010: (27, 169),
    2006: (19, 78),
    2040: (3, 58),
    9009: (16, 50),
    17051: (7, 50),
    17074: (3, 49),
    5012: (11, 46),
    13071: (3, 44),
}

digest = FLOOR["digest"]
record = FLOOR["record"]
read = FLOOR["read"]
write = FLOOR["write"]
write_json = FLOOR["write_json"]
write_png = FLOOR["write_png"]
coverage = MOTION["coverage"]


def package(root):
    data = (root / "object.pkg").read_bytes()
    index = (root / "object.idx").read_bytes()
    rows = READER.parse_index(index, len(data))["entries"]
    by_name = {row["path"].replace("\\", "/").lower():row for row in rows}
    return data, index, by_name


def assignments(raw):
    text = raw.decode("utf-8")
    rows = {}
    keys = ("LifeTime", "canMove", "canDoSpecial", "offset", "size", "GridAttr", "imageID")
    for key, expression in re.findall(r"(?m)^\s+(\w+)\s*=\s*([^\r\n#]+)",text):
        if key in keys:
            if key in rows:
                raise ValueError(f"Repeated native field: {key}")
            rows[key] = ast.literal_eval(expression.strip())
    return rows


def registry_fields(raw):
    split = re.split(rb"(?m)^class\s+(QQTMapElem\d*)\b([^\r\n]*)", raw)
    classes = {name: (header, content) for name,header,content in
               zip(split[1::3],split[2::3],split[3::3],strict=True)}
    inherited = assignments(classes[b"QQTMapElem"][1])
    if [inherited[name] for name in ("LifeTime","canMove","canDoSpecial")] != [-1,0,0]:
        raise ValueError("Native default lifecycle fields differ")
    rows = {}
    for element in SELECTION:
        head, body = classes[f"QQTMapElem{element}".encode()]
        if head.strip() != b"(QQTMapElem):":
            raise ValueError(f"Unexpected native map-element inheritance: {element}")
        fields = inherited | assignments(body)
        if [fields[name] for name in ("imageID","LifeTime","canMove","canDoSpecial","size","GridAttr")] != [
                element,-1,0,0,(1,1),(0,)]:
            raise ValueError(f"Native lifecycle or bindings differ: {element}")
        rows[element] = fields
    return rows


def fixed_map_usage(archive):
    results = defaultdict(list)
    paths = FLOOR["MAPS"]
    for path in sorted(paths.glob("*.json")):
        parsed = read(path)
        for layer in parsed["layers"]:
            counts = Counter(layer["values"])
            if any(counts[-element] for element in SELECTION):
                raise ValueError(f"Unexpected negative reference in source map: {path.name}")
            for element in counts.keys() & SELECTION.keys():
                if layer["index"] != 1:
                    raise ValueError(f"Layer outside the declared scenic object group: {path.name}")
                native_path = "map/" + path.stem + ".map"
                sha = digest(archive.read(PREFIX+native_path))
                if parsed["source"]["sha256"] != sha:
                    raise ValueError(f"Derived native map snapshot differs: {path.name}")
                results[element].append({
                    "nativePath":native_path, "sha256":sha, "evidence":record(path),
                    "layer":layer["index"], "placements":counts[element],
                })
    for element, placements in results.items():
        if (len(placements),sum(row["placements"] for row in placements)) != SELECTION[element]:
            raise ValueError(f"Native source placement count differs: {element}")
    if results.keys() != SELECTION.keys():
        raise ValueError("Native placement inventory is incomplete")
    return results


def accept_alpha(source, final, element):
    worst_box, worst_area = 0, 0
    for before, after in zip(source,final,strict=True):
        if len(before["box"]) != 4 or len(after["box"]) != 4:
            raise ValueError(f"Invisible art after native decoding: {element}")
        worst_box = max(worst_box, *(abs(a-b) for a,b in zip(before["box"],after["box"],strict=True)))
        worst_area = max(worst_area,abs(after["pixels"]/before["pixels"]-1))
    if worst_box>1 or worst_area>0.12:
        raise ValueError(f"Native alpha bounds changed at {element}: {(worst_box,worst_area)}")
    return {"maximumBoundsDeltaPx":worst_box,"maximumRelativeAreaDelta":round(worst_area,6)}


def source_art(row):
    own = row["runtimeOriginalArt"]
    path = ROOT/own["file"]
    art = record(path)
    provenance = record(ROOT/own["provenanceRecord"])
    if (art["sha256"],provenance["sha256"]) != (own["sha256"],own["provenanceSha256"]):
        raise ValueError(f"Original project art provenance differs: {path.name}")
    records = [record(ROOT/path) for path in own["generationRecords"]]
    if not records:
        raise ValueError(f"Original project art has no production record: {path.name}")
    return path, {"originalArt":art,"originalProvenance":provenance,"generationRecords":records}


def comparison(previews):
    board = Image.new("RGBA", (720, 357), "#1e403a")
    labels = ImageDraw.Draw(board)
    for index, (element, image) in enumerate(previews.items()):
        x, y = 10+index%4*178, 10+index//4*116
        labels.text((x,y), str(element), fill="#f5dfb6")
        for j, color in enumerate(("#ece3d2","#2c4842")):
            left = x+j*80
            labels.rectangle((left,y+20,left+74,y+101), fill=color)
            scaled=image.resize((image.width*2,image.height*2),Image.Resampling.NEAREST)
            if scaled.width>72 or scaled.height>78:
                scaled=image.copy()
            board.alpha_composite(scaled,(left+(75-scaled.width)//2,y+94-scaled.height))
    return board.convert("RGB")


def build(check, verify_client_maps):
    original, index, all_original = package(ORIGINAL)
    elements = {item["elementId"]:item for item in read(FLOOR["PRODUCTION"])["elements"]
                if item["elementId"] in SELECTION}
    with ZipFile(ARCHIVE) as archive:
        if archive.read(PREFIX+"data/object.idx") != index:
            raise ValueError("Pinned native source index differs")
        registry = archive.read(REGISTRY)
        fields = registry_fields(registry)
        usages = fixed_map_usage(archive)

    map_list = {r["nativePath"]:r["sha256"] for maps in usages.values() for r in maps}
    if verify_client_maps is not None:
        for path, sha in map_list.items():
            if digest((verify_client_maps/path).read_bytes()) != sha:
                raise ValueError(f"Selected client map differs from the pinned version: {path}")

    source_rows, items, geometry, previews = [], [], [], {}
    for element, usage in usages.items():
        if len(usage)!=len({value["nativePath"] for value in usage}):
            raise ValueError(f"Duplicate layer placement evidence: {element}")
    for element in SELECTION:
        row = elements[element]
        defs = fields[element]
        if (row["usedByMapCount"] != SELECTION[element][0] or row["mapElemOffsetRaw"] != list(defs["offset"])
                or {value["file"] for value in row["usedByMaps"]} !=
                    {value["nativePath"].removeprefix("map/") for value in usages[element]}):
            raise ValueError(f"Linked map metadata differs: {element}")
        path = row["candidatePath"].replace("\\","/")
        key = path.lower()
        prefix = key.removesuffix("_stand.img")+"_"
        if (not key.endswith("_stand.img") or
                [name for name in all_original if name.startswith(prefix)] != [key]):
            raise ValueError(f"Selected one-state prop has independent clips: {path}")
        entry = all_original[key]
        if [name for name,r in all_original.items() if r["packageOffset"]==entry["packageOffset"]] != [key]:
            raise ValueError(f"Selected one-state prop has an unverified pointer alias: {path}")
        data, compressed = READER.unpack_resource(original,entry)
        sha = digest(data)
        native, _ = CODEC["inspect_native"](data,metadata_only=True)
        frame, = native["frames"]
        if (native["version"]!=65536 or not native["strictDeclaredStructureAccepted"]
                or native["directions"]!=1 or frame["empty"] or frame["pixelMode"]!=3
                or frame["pixelDataOffset"]!=68 or sha!=row["dimgSha256"]
                or compressed!=row["compressedStreamSha256"] or native["trailingByteLength"]):
            raise ValueError(f"Pinned DIMG source framing differs: {path}")
        legacy = CODEC["decode_native_frame"](data,frame)
        before = coverage(legacy.getchannel("A"))
        picture, origin = source_art(row)
        with Image.open(picture) as own:
            candidate, transform = MOTION["registration"](own,{"index":0,"nativeSize":list(legacy.size),"sourceAlpha":before})
        payload, _, [(stored, decoded)] = CODEC["replace_frames"](data,{0:candidate})
        accepted = coverage(decoded.getchannel("A"))
        deviation = accept_alpha(before,accepted,element)
        if (payload[:68]!=data[:68] or len(payload)!=len(data) or payload==data
                or stored["frameOffset"]!=frame["frameOffset"]):
            raise ValueError(f"Changed DIMG envelope or no replacement: {path}")
        patch=write(HERE/str(element)/Path(path).name,payload,check)
        preview=write_png(HERE/str(element)/"native-00.png",decoded,check)
        shared = {"nativePath":path,"sourceSha256":sha,"sourcePacked":True,"sourceLoose":False}
        items.append({**shared,**patch,"elementId":element,"frames":[{"index":0,**preview}]})
        source_rows.append({**shared,"sourcePackageEntry":entry,"sourceCompressedSha256":compressed,"metadata":native})
        geometry.append({"elementId":element,"family":row["family"],"nativePath":path,"registryFields":defs,
            "nativeSize":list(decoded.size),"nativeFrameOffset":frame["frameOffset"],"nativeHeaderSha256":digest(data[:68]),
            "sourceAlpha":before,"decodedAlpha":accepted,"deviation":deviation,"nativeRegistration":transform,
            "lineage":origin,"mapUses":usages[element]})
        previews[element] = decoded
    contact=write_png(HERE/"native-contact.png",comparison(previews),check)
    source=write_json(HERE/"source-geometry.json",{
        "schemaVersion":1,"registry":{"archiveMember":REGISTRY,"sha256":digest(registry)},
        "sourceMapCount":len(map_list),"sourcePlacements":sum(n for _,n in SELECTION.values()),
        "sourceMapLayer":1,"items":geometry,
    },check)
    result={"schemaVersion":1,"sourceGeometry":source,"nativePreview":contact,
            "items":items,"nativeRuntimeVerified":False,"userVisualAccepted":False}
    write_json(HERE/"manifest.json",result,check)
    return items,source_rows,len(map_list)


def overlay(items,original,base,folder,check):
    data,index,rows=package(base)
    for source in original:
        row=rows[source["nativePath"].lower()]
        raw, compressed=READER.unpack_resource(data,row)
        if (row!=source["sourcePackageEntry"] or digest(raw)!=source["sourceSha256"]
                or compressed!=source["sourceCompressedSha256"]):
            raise ValueError(f"The selected package base changed at {source['nativePath']}")
    contract={"schemaVersion":1,"sourceArchiveSha256":ARCHIVE_SHA,
        "sourcePackage":{"sha256":digest(data)},"sourceIndex":{"sha256":digest(index)},"items":original}
    proof=write_json(folder/"source-contract.json",contract,check)
    manifest=folder/"manifest.json"
    write_json(manifest,{"schemaVersion":1,"purpose":"Own stationary map props","sourceContract":proof,"items":items},check)
    return manifest,contract


def fixture(base,manifest,contract,check):
    scratch=(ROOT/".artifacts"/HERE.name).resolve()
    scratch.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(prefix=manifest.parent.name+"-",dir=scratch) as tmp:
        client=Path(tmp).resolve()
        if client.parent!=scratch:
            raise ValueError("Fixture path escaped project scratch")
        target=client/"data"
        target.mkdir()
        for name in ("object.pkg","object.idx"):
            shutil.copyfile(base/name,target/name)
        sentinel=client/"Client.exe"
        marker=b"Fixture marker only. Not a native executable."
        sentinel.write_bytes(marker)
        def install(*flags):
            result=subprocess.run([sys.executable,"-B",str(INSTALLER),"--client-root",str(client),
                "--manifest",str(manifest),*flags],cwd=ROOT,check=True,capture_output=True,text=True,encoding="utf-8")
            return json.loads(result.stdout.splitlines()[-1])
        preflight=install()
        status=install("--apply")
        try:
            if (preflight["patchedPackedResources"]!=len(SELECTION) or status["patchedLooseResources"]!=0
                    or not status["applied"] or not status["originalPackagePrefixPreserved"]):
                raise ValueError("Packed fixture patch scope differs")
            patched,index,rows=package(target)
            for row in read(manifest)["items"]:
                final,_=READER.unpack_resource(patched,rows[row["nativePath"].lower()])
                if digest(final)!=row["sha256"]:
                    raise ValueError("Packed fixture readback differs")
            if not install("--apply")["alreadyInstalled"]:
                raise ValueError("Packed fixture reapply differed")
        finally:
            restored=install("--restore")
        if (restored["restoredFiles"]!=2 or sentinel.read_bytes()!=marker
                or [digest((target/name).read_bytes()) for name in ("object.pkg","object.idx")]!=
                    [contract[key]["sha256"] for key in ("sourcePackage","sourceIndex")]):
            raise ValueError("Packed fixture restoration differed")
    return write_json(manifest.parent/"fixture-receipt.json",{
        "schemaVersion":1,"manifest":record(manifest),"installer":record(INSTALLER),
        "changedPackedResources":len(SELECTION),"unchangedPackedResources":status["unchangedPackedResources"],
        "updatedPackageSha256":digest(patched),"updatedIndexSha256":digest(index),
        "allNativeFramesDecoded":True,"originalPrefixPreserved":True,
        "preflightApplyIdempotencyAndRestorationVerified":True,"clientProgramFixtureUnchanged":True,
        "nativeRuntimeVerified":False,"userVisualAccepted":False,
    },check)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check",action="store_true")
    parser.add_argument("--fixture",action="store_true")
    parser.add_argument("--base-data",type=Path,default=ORIGINAL)
    parser.add_argument("--verify-client-maps",type=Path)
    parser.add_argument("--overlay",choices=("stationary-field-fixture-overlay-v1","stationary-field-live-overlay-v1"),
                        default="stationary-field-fixture-overlay-v1")
    args=parser.parse_args()
    items, original, maps=build(args.check,args.verify_client_maps)
    manifest,contract=overlay(items,original,args.base_data,HERE/args.overlay,args.check)
    if args.fixture:
        fixture(args.base_data,manifest,contract,args.check)
    print(f"{len(items)} original stationary native props, {maps} unique maps, {sum(n for _,n in SELECTION.values())} placements")


if __name__=="__main__":
    main()
