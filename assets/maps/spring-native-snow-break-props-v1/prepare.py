"""Prepare and locally rehearse the three native snow ice-block replacements."""

import argparse
from collections import Counter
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
REFERENCE = FLOOR["REFERENCE"]
ARCHIVE = REFERENCE / "QQTang-Local-v1.3.4.zip"
PREFIX = "QQTang-Local/runtime/client-patched/"
ARCHIVE_SHA = "fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7"
REGISTRY = PREFIX + "object/mapElem/mapElem.py"
INSTALLER = ROOT / "scripts/install-native-ui.py"
ART = HERE.parent / "snow/pieces"
MASTER = HERE / "break-master-v1.png"
LATE = HERE / "break-late-master-v1.png"
PLACEMENTS = {2002: (21, 915), 2003: (17, 583), 2012: (18, 558)}

digest = FLOOR["digest"]
read = FLOOR["read"]
record = FLOOR["record"]
write = FLOOR["write"]
write_json = FLOOR["write_json"]
write_png = FLOOR["write_png"]
coverage = MOTION["coverage"]


def package(directory):
    data = (directory / "object.pkg").read_bytes()
    idx = (directory / "object.idx").read_bytes()
    entries = READER.parse_index(idx, len(data))["entries"]
    return data, idx, {row["path"].replace("\\", "/").lower(): row for row in entries}


def generation(master):
    receipt = master.with_suffix(".png.generation.json")
    data = read(receipt)
    if data["sha256"] != record(master)["sha256"] or data["route"] != "builtin":
        raise ValueError(f"Art differs from the recorded generation: {master.name}")
    for item in [data["prompt"], data["submission"], data["returnedMetadata"], *data["references"]]:
        if record(ROOT / item["file"]) != {"file": item["file"], "sha256": item["sha256"]}:
            raise ValueError(f"Generation provenance changed: {item['file']}")
    submission = read(ROOT / data["submission"]["file"])["arguments"]
    if (submission["referenced_image_paths"] != [ref["actualInputAbsolutePath"] for ref in data["references"]]
            or submission["transparent_background"] is not True
            or submission["prompt"] != (ROOT / data["prompt"]["file"]).read_text(encoding="utf-8").strip()):
        raise ValueError("Recorded generation and actual instructions differ")
    image = Image.open(master).convert("RGBA")
    if image.size != (data["width"], data["height"]) or data["mode"] != "RGBA":
        raise ValueError(f"Unexpected atlas format for {master.name}")
    return image, record(receipt)


def alpha_cleanup(image, threshold=64):
    opacity = image.getchannel("A").point(lambda alpha: alpha if alpha >= threshold else 0)
    box = opacity.getbbox()
    if not box:
        raise ValueError("Authored picture has no visible alpha")
    image.putalpha(opacity)
    return image.crop(box), list(box)


def grid_region(image, columns, rows, column, row):
    w, h = image.size
    return (column*w//columns, row*h//rows, (column+1)*w//columns, (row+1)*h//rows)


def place(picture, art, region):
    x, y, w, h = region
    fitted = art.convert("RGBa").resize((w, h), Image.Resampling.LANCZOS).convert("RGBA")
    picture.alpha_composite(fitted, (x,y))


def final_common(late, frame):
    """Register already-painted fragments around the larger final gap."""
    size = (frame["width"], frame["height"])
    if size != (39,40) or late.size != (1774,887):
        raise ValueError("Final common frame source dimensions differ")
    regions = [
        ((950,595,1675,805), (0,16,39,24), 255),
        ((1451,513,1540,591), (29,7,9,8), 255),
        ((1098,509,1186,582), (5,10,9,8), 255),
        ((1299,389,1347,434), (19,0,3,3), 25),
    ]
    picture = Image.new("RGBA", size)
    for src, position, max_alpha in regions:
        item, _ = alpha_cleanup(late.crop(src))
        if max_alpha < 255:
            item.putalpha(item.getchannel("A").point(lambda alpha: alpha*max_alpha//255))
        place(picture, item, position)
    return picture, {"sourceFragmentAndWindowRects":[
        {"sourceLTRB":src,"nativeXYWH":target,"maxAlpha":opacity}
        for src,target,opacity in regions
    ]}


def artwork_break(element, frame, source_alpha, atlas, late):
    frame_index = frame["index"]
    if element in (2002,2003) and frame_index == 3:
        picture, operation = final_common(late, frame)
        return picture, {
            **operation, "source":record(LATE), "generationReceipt":record(LATE.with_suffix(".png.generation.json")),
            "registration":"four painted fragment crops fitted separately",
        }
    if element in (2002,2003) and frame_index == 2:
        image, master, cell = late, LATE, grid_region(late,2,1,0,0)
    else:
        image, master, cell = atlas, MASTER, grid_region(atlas,4,2,frame_index, int(element==2012))
    original, trim = alpha_cleanup(image.crop(cell))
    left, top, right, bottom = source_alpha[0]["box"]
    bounds = (left,top,right-left,bottom-top)
    picture = Image.new("RGBA", (frame["width"],frame["height"]))
    place(picture, original, bounds)
    if element == 2012 and frame_index == 3:
        picture.putalpha(picture.getchannel("A").point(lambda a: a if a>=32 else 0))
    return picture, {"source":record(master),"generationReceipt":record(master.with_suffix(".png.generation.json")),
                    "sourceCellLTRB":cell,"sourceAlphaTrimLTRB":trim,"targetNativeXYWH":bounds}


def source_placement(registry, elements):
    blocks = re.split(rb"(?m)^class\s+(QQTMapElem\d+)\b[^\r\n]*", registry)
    classes = dict(zip(blocks[1::2], blocks[2::2], strict=True))
    matches = {i:[] for i in PLACEMENTS}
    for path in sorted(FLOOR["MAPS"].glob("*.json")):
        for layer in read(path)["layers"]:
            counts = Counter(layer["values"])
            for i in PLACEMENTS.keys() & counts.keys():
                matches[i].append({"map":path.stem+".map","layer":layer["index"],"count":counts[i],"evidence":record(path)})
    result = {}
    for i, row in elements.items():
        block = classes[f"QQTMapElem{i}".encode()]
        move = 0 if i == 2002 else 2
        special = 0 if i == 2002 else 10
        if (re.findall(rb"(?m)^\s*imageID\s*=\s*(\d+)",block) != [str(i).encode()]
                or row["family"]!="snow" or row["lifeTime"]!=1 or row["canMove"]!=move
                or re.findall(rb"(?m)^\s*canMove\s*=\s*(\d+)",block) != ([b"2"] if move else [])
                or re.findall(rb"(?m)^\s*canDoSpecial\s*=\s*(\d+)",block) != ([b"10"] if special else [])
                or row["footprintCells"] != [1,1] or row["gridAttr"] != [0]):
            raise ValueError(f"Native snow registry binding differs: {i}")
        uses = matches[i]
        actual = len({item["map"] for item in uses}), sum(item["count"] for item in uses)
        if actual!=PLACEMENTS[i] or {r["file"] for r in row["usedByMaps"]}!={r["map"] for r in uses}:
            raise ValueError(f"Native map placement records differ: {i}")
        result[i] = {"elementId":i,"imageId":i,"oneCellFootprint":row["footprintCells"],"gridAttr":row["gridAttr"],
                     "mapElementOffset":row["mapElemOffsetRaw"],"lifeTime":1,"canMove":move,"canDoSpecial":special,
                     "mapUses":uses}
    return result


def frame_headers(payload, frames):
    cursor = 0
    signatures = []
    for frame in frames:
        start = frame["pixelDataOffset"]
        signatures.append((cursor, payload[cursor:start].hex()))
        cursor = start + frame["pixelByteLength"]
    if cursor != len(payload):
        raise ValueError("Unidentified native payload suffix")
    return signatures


def compare_coverage(source, installed, label):
    for before, after in zip(source, installed, strict=True):
        if (not after["box"]
                or max(abs(a-b) for a,b in zip(before["box"],after["box"],strict=True))>1
                or abs(after["pixels"]/before["pixels"]-1)>0.12):
            raise ValueError(f"Native visible bounds or coverage differ: {label}: {source} -> {installed}")


def build(check):
    atlas, _ = generation(MASTER)
    late, _ = generation(LATE)
    original, source_index, entries = package(REFERENCE)
    with ZipFile(ARCHIVE) as archive:
        registry = archive.read(REGISTRY)
        if archive.read(PREFIX+"data/object.idx") != source_index:
            raise ValueError("Fixed source index differs from release archive")
    indexed = {row["elementId"]:row for row in read(FLOOR["PRODUCTION"])["elements"] if row["elementId"] in PLACEMENTS}
    placement = source_placement(registry, indexed)
    source_rows, items, alias_pairs, pixels = [], [], {}, []
    board = Image.new("RGBA", (700,390), "#254044")
    title = ImageDraw.Draw(board)
    for y, element in enumerate(PLACEMENTS):
        title.text((8,y*130+8), str(element), fill="#f1e1c5")
        prefix = f"object/mapelem/snow/elem{element%1000}_"
        if {path.removeprefix(prefix) for path in entries if path.startswith(prefix)} != {"stand.img","die.img"}:
            raise ValueError(f"Unexpected native snow action paths: {element}")
        for state in ("stand","die"):
            path = indexed[element]["candidatePath"].replace("\\","/").replace("_stand.img",f"_{state}.img")
            entry = entries[path.lower()]
            content, compressed = READER.unpack_resource(original, entry)
            raw_sha = digest(content)
            raw, _ = CODEC["inspect_native"](content, metadata_only=True)
            expected = 1 if state=="stand" else 4
            if (path.lower()!=f"object/mapelem/snow/elem{element%1000}_{state}.img"
                    or not raw["strictDeclaredStructureAccepted"] or raw["directions"]!=1
                    or len(raw["frames"])!=expected or any(f["empty"] or f["pixelMode"]!=3 for f in raw["frames"])
                    or (state=="stand" and raw_sha!=indexed[element]["dimgSha256"])):
                raise ValueError(f"Native map package capture differs: {path}")
            pictures, metrics = {}, {}
            for frame in raw["frames"]:
                index = frame["index"]
                old = CODEC["decode_native_frame"](content, frame)
                alpha = coverage(old.getchannel("A"))
                if state=="stand":
                    art = ART / f"{element}-snow-v1.png"
                    art_record = art.with_suffix(".png.source.json")
                    if read(art_record)["sha256"]!=record(art)["sha256"]:
                        raise ValueError(f"Standing art provenance differs: {element}")
                    with Image.open(art) as original_art:
                        picture, details = MOTION["registration"](original_art, {
                            "nativeSize":[frame["width"],frame["height"]],"sourceAlpha":alpha,"index":index,
                        })
                    lineage = {"source":record(art),"originalProvenance":record(art_record),
                        "generationReceipt":record(ART.parent/"batch-01/sheet-v1.png.generation.json"),**details}
                else:
                    picture, lineage = artwork_break(element,frame,alpha,atlas,late)
                pictures[index] = picture
                metrics[index] = (alpha,lineage,digest(old.tobytes()))
            encoded, _, decoded = CODEC["replace_frames"](content, pictures)
            if len(encoded)!=len(content) or frame_headers(encoded,raw["frames"])!=frame_headers(content,raw["frames"]):
                raise ValueError(f"Native non-pixel bytes changed at {path}")
            patched_sha = digest(encoded)
            if alias_pairs.setdefault(raw_sha,patched_sha)!=patched_sha or encoded==content:
                raise ValueError(f"Source art alias or change differs: {path}")
            directory = HERE / str(element)
            proof = write(directory / Path(path).name, encoded, check)
            frame_records = []
            for f, image in decoded:
                i=f["index"]
                before, lineage, original_pixels=metrics[i]
                fresh = coverage(image.getchannel("A"))
                compare_coverage(before,fresh,(element,state,i))
                new_pixels = digest(image.tobytes())
                pixels.append((original_pixels,new_pixels))
                png = write_png(directory/f"{state}-{i:02d}.png",image,check)
                frame_records.append({**png,"index":i,"size":[f["width"],f["height"]],"frameOffset":f["frameOffset"],
                    "pixelMode":f["pixelMode"],"sourceAlpha":before,"nativeAlpha":fresh,"derivedFrom":lineage})
                x = 102+120*(i+1 if state=="die" else 0)
                scaled = image.resize((image.width*2,image.height*2),Image.Resampling.NEAREST)
                board.alpha_composite(scaled,(x+f["frameOffset"][0]*2,y*130+12+f["frameOffset"][1]*2))
            item = {"elementId":element,"state":state,"nativePath":path,"sourceSha256":raw_sha,
                    "sourcePacked":True,"sourceLoose":False,**proof,"frames":frame_records}
            items.append(item)
            source_rows.append({k:item[k] for k in ("nativePath","sourcePacked","sourceLoose","sourceSha256")} | {
                "sourcePackageEntry":entry,"sourceCompressedSha256":compressed,"metadata":raw,
            })
    if (len(items),len(pixels),len(alias_pairs),len(set(alias_pairs.values())))!=(6,15,4,4):
        raise ValueError("Native resource alias count differs")
    if (len(set(pixels))!=len({before for before,_ in pixels})
            or len(set(pixels))!=len({after for _,after in pixels}) or any(a==b for a,b in pixels)):
        raise ValueError("Distinct native frame raster correspondence changed")
    for i in range(5):
        title.text((102+120*i,3), ("stand","crack","split","scatter","debris")[i], fill="#f1e1c5")
    contact = write_png(HERE/"native-contact.png",board.convert("RGB"),check)
    geo = write_json(HERE/"source-geometry.json", {
        "archiveIndexSha256":digest(source_index),"registry":{"archiveMember":REGISTRY,"sha256":digest(registry)},
        "elements":list(placement.values()),
    },check)
    manifest = {"schemaVersion":1,"sourceGeometry":geo,"nativeContact":contact,"items":items,
                "nativeRuntimeVerified":False,"userVisualAccepted":False}
    write_json(HERE/"manifest.json",manifest,check)
    return items, source_rows


def overlay(items, sources, base, out, check):
    data, index, entries = package(base)
    for source in sources:
        row = entries[source["nativePath"].lower()]
        raw, digest_compressed = READER.unpack_resource(data,row)
        if (row!=source["sourcePackageEntry"] or digest(raw)!=source["sourceSha256"]
                or digest_compressed!=source["sourceCompressedSha256"]):
            raise ValueError(f"Current base has another edit to {source['nativePath']}")
    contract = {"schemaVersion":1,"sourceArchiveSha256":ARCHIVE_SHA,
                "sourcePackage":{"sha256":digest(data)},"sourceIndex":{"sha256":digest(index)},"items":sources}
    proof = write_json(out/"source-contract.json",contract,check)
    path = out/"manifest.json"
    write_json(path,{"schemaVersion":1,"purpose":"Original snow ice-block standing and break art",
                     "sourceContract":proof,"items":items},check)
    return path, contract


def fixture(base, manifest, contract, check):
    scratch = (ROOT/".artifacts"/HERE.name).resolve()
    scratch.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(prefix=manifest.parent.name+"-",dir=scratch) as temporary:
        client = Path(temporary).resolve()
        if client.parent!=scratch:
            raise ValueError("Fixture outside own scratch directory")
        data = client/"data"
        data.mkdir()
        for name in ("object.pkg","object.idx"):
            shutil.copyfile(base/name,data/name)
        sentinel = client/"Client.exe"
        sentinel.write_bytes(b"Fixture marker only. Never executed.")
        def install(*flags):
            command = [sys.executable,"-B",str(INSTALLER),"--client-root",str(client),"--manifest",str(manifest),*flags]
            response = subprocess.run(command,cwd=ROOT,check=True,capture_output=True,text=True,encoding="utf-8")
            return json.loads(response.stdout.splitlines()[-1])
        before = install()
        if before["patchedPackedResources"]!=6 or before["patchedLooseResources"]!=0:
            raise ValueError("Native fixture preflight differs")
        status = install("--apply")
        try:
            if not status["applied"] or not status["originalPackagePrefixPreserved"]:
                raise ValueError("Native fixture did not retain unchanged package prefix")
            changed, updated_index, rows = package(data)
            for item in read(manifest)["items"]:
                actual, _ = READER.unpack_resource(changed,rows[item["nativePath"].lower()])
                if digest(actual)!=item["sha256"]:
                    raise ValueError("Packed output after fixture differs")
            if not install("--apply")["alreadyInstalled"]:
                raise ValueError("Native repeated apply was not idempotent")
        finally:
            restored = install("--restore")
        if (restored["restoredFiles"]!=2 or (digest((data/"object.pkg").read_bytes()),digest((data/"object.idx").read_bytes()))
                != (contract["sourcePackage"]["sha256"],contract["sourceIndex"]["sha256"])
                or sentinel.read_bytes()!=b"Fixture marker only. Never executed."):
            raise ValueError("Native fixture restore differs")
    report = {"schemaVersion":1,"manifest":record(manifest),"installer":record(INSTALLER),
              "changedPackedResources":6,"unchangedPackedResources":status["unchangedPackedResources"],
              "updatedPackageSha256":digest(changed),"updatedIndexSha256":digest(updated_index),
              "nativeFrames":15,"preflightApplyIdempotencyAndRestorationVerified":True,
              "packagePrefixPreserved":True,"clientProgramFixtureUnchanged":True,
              "nativeRuntimeVerified":False,"userVisualAccepted":False}
    write_json(manifest.parent/"fixture-receipt.json",report,check)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check",action="store_true")
    parser.add_argument("--fixture",action="store_true")
    parser.add_argument("--base-data",type=Path,default=REFERENCE)
    parser.add_argument("--overlay",choices=("snow-break-fixture-overlay-v1","snow-break-live-overlay-v1"),
                        default="snow-break-fixture-overlay-v1")
    args = parser.parse_args()
    items, sources = build(args.check)
    manifest, contract = overlay(items,sources,args.base_data,HERE/args.overlay,args.check)
    if args.fixture:
        fixture(args.base_data,manifest,contract,args.check)
    print("Snow 2002, 2003, 2012: six native DIMG paths, fifteen native frames, two source aliases.")


if __name__=="__main__":
    main()
