"""Encode copper wheel golem 30037 in its fixed role-101 native actor layers."""

import argparse
from collections import Counter
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BELL = runpy.run_path(str(HERE.parent / "spring-native-bell-child-role103-v1/prepare.py"))
PACKAGE, ART, IO, CODEC = (BELL[key] for key in ("PACKAGE", "ART", "IO", "CODEC"))
STOCK, PREFIX = BELL["STOCK"], BELL["PREFIX"]
AUDIT_PATH = HERE.parent / "spring-native-adventure-npc-placement-audit-v1/evidence.json"
AUDIT = runpy.run_path(str(AUDIT_PATH.with_name("audit.py")))
ROLE = "object/player/player101.ini"
TARGETS = [f"object/cloth/cloth18502_{action}.img" for action in ("stand", "walk")]
DIRECTIONS = ("e", "n", "w", "s")
MIRRORS = [(i, i+12) for i in range(6)]


def route():
    audit = IO["load"](AUDIT_PATH)
    placed = [dict(zip(audit["placementColumns"], row, strict=True)) for row in audit["placements"]]
    owners = [r for r in placed if r["npcId"]==30037 or r["imageId"]==101]
    expected = {"mapId":1612,"npcId":30037,"imageId":101,"placements":8,"bossPlacements":0}
    if owners != [expected]:
        raise ValueError("The fixed placement census no longer gives one independent copper-wheel actor")
    map_record = next(r for r in audit["maps"] if r["mapId"]==1612)
    native_map = "config/battlefield_map1612.dat"
    with ZipFile(PACKAGE["ARCHIVE"]) as archive:
        members = {name.removeprefix(PREFIX).casefold():name
                   for name in archive.namelist() if name.startswith(PREFIX)}
        raw_role = archive.read(members[ROLE])
        configs = [name for name in members if name.startswith("object/player/player") and name.endswith(".ini")]
        role_users = [path for path in configs if b"cloth=18502" in archive.read(members[path])]
        if role_users != [ROLE] or raw_role.count(b"cloth=18502")!=8 or ROLE[:-3]+"cfg" in members:
            raise ValueError("The original resource ownership changed in the all-role census")
        raw_map = archive.read(members[native_map])
        if IO["hash_bytes"](raw_map)!=map_record["sourceSha256"]:
            raise ValueError("Fixed map bytes differ from the trusted release audit")
        rows = Counter(AUDIT["map_records"](raw_map,map_record["declaredBytes"]))
        if rows[(30037,101,False)]!=8 or any(r[:2]!=(30037,101) for r in rows if r[0]==30037 or r[1]==101):
            raise ValueError("Copper wheel golem placement does not independently match the game configuration")
    return {**expected,"sourceMap":native_map,"sourceMapSha256":IO["hash_bytes"](raw_map),
            "roleFile":ROLE,"roleFileSha256":IO["hash_bytes"](raw_role),"clothId":18502,
            "placementAudit":IO["evidence"](AUDIT_PATH),"fixedTimingMs":None}


def source_pair(base_data):
    fixed,_,stock_rows = PACKAGE["package"](STOCK)
    package,index,rows = PACKAGE["package"](base_data)
    def indexed(entries):
        return {row["path"].replace(chr(92),"/").casefold():row for row in entries}
    originals,active = indexed(stock_rows),indexed(rows)
    items = []
    for path in TARGETS:
        row = originals[path]
        raw,compressed = IO["READER"].unpack_resource(fixed,row)
        if active[path]!=row or IO["READER"].unpack_resource(package,row)!=(raw,compressed):
            raise ValueError(f"Source actor resource already differs from fixed bytes: {path}")
        meta,_ = CODEC["inspect_native"](raw,metadata_only=True)
        items.append((path,meta,raw,row,compressed))
    if items[0][2]!=items[1][2]:
        raise ValueError("The original separate standing and walking paths do not share a byte-identical stream")
    return items,package,index


def receive(direction):
    master = HERE / f"{direction}-master.png"
    receipt = IO["load"](master.with_suffix(".png.generation.json"))
    for entry in [receipt,receipt["prompt"],*receipt["references"]]:
        IO["checked"](entry)
    result = []
    with Image.open(master) as image:
        if image.mode!="RGBA" or not 1.35 < image.width/image.height < 2.2:
            raise ValueError(f"Expected one transparent six-pose atlas per direction: {direction}")
        for i in range(6):
            x,y = i%3,i//3
            cell = image.crop((x*image.width//3,y*image.height//2,(x+1)*image.width//3,(y+1)*image.height//2))
            alpha = cell.getchannel("A")
            box = alpha.point(lambda a:255 if a>=56 else 0).getbbox()
            if not box or min(box[0],box[1],cell.width-box[2],cell.height-box[3])<6:
                raise ValueError(f"Paint or residue touches a neighboring cel in direction {direction} {i}")
            pose = cell.crop(box)
            pose.putalpha(alpha.crop(box).point(lambda a:a if a>=20 else 0))
            result.append((pose,[box[0]+x*image.width//3,box[1]+y*image.height//2,
                                 box[2]+x*image.width//3,box[3]+y*image.height//2]))
    return result


def measured(before, after):
    if any(not extent["box"] for extent in after):
        return 999,999
    return (
        max(abs(a-b) for start,end in zip(before,after,strict=True)
            for a,b in zip(start["box"],end["box"],strict=True)),
        max(abs(end["pixels"]/start["pixels"]-1) for start,end in zip(before,after,strict=True)),
    )


def fit(picture,spec):
    try:
        candidate,details=ART["fit"](picture,spec,1)
        quantized=IO["coverage"](candidate.getchannel("A").point(IO["ALPHA_LUT"]))
        if quantized[1]["box"][3]!=spec["alpha"][1]["box"][3]:
            raise ValueError("The new alpha coverage must keep the registered foot row")
        return candidate,details
    except ValueError:
        # Some cels have a thicker hand-painted outline. Adjust only the new
        # paint mask and keep the native floor and two measured alpha levels.
        w,h = spec["size"]
        large = picture.convert("RGBa").resize((4*w,4*h),Image.Resampling.LANCZOS).convert("RGBA")
        original = large.getchannel("A")
        native = large.convert("RGBa").resize((w,h),Image.Resampling.LANCZOS).convert("RGBA")
        best = None
        for radius in (0,1,-1,2,-2,3,-3,4,-4,5,-5,6,-6,8,-8,10,-10,12,-12):
            filter_ = ImageFilter.MaxFilter if radius>0 else ImageFilter.MinFilter
            alpha = original.filter(filter_(2*abs(radius)+1)) if radius else original
            alpha = alpha.resize((w,h), Image.Resampling.LANCZOS)
            for floor in (12,24,32,48,64,80,96,112,128,144,160,176,192,208,224,240):
                placed = alpha.point(lambda a:max(96,a) if a>=floor else 0)
                compare = IO["coverage"](placed.point(IO["ALPHA_LUT"]))
                edge,area = measured(spec["alpha"],compare)
                # Preserve traced ground contact within the original bottom row,
                # even if another equally close fit shrinks the pose elsewhere.
                old_floor = spec["alpha"][1]["box"][3]
                good_floor = bool(compare[1]["box"]) and compare[1]["box"][3] == old_floor
                score = (not good_floor,edge>1,area>.12,abs(radius),area,edge,abs(96-floor))
                if best is None or score < best[0]:
                    best = score,radius,floor,placed
        if best is None or any(best[0][:3]):
            raise ValueError(f"Original artwork cannot meet the native coverage window at {spec['index']}: {best[0] if best else None}")
        _,radius,floor,placed = best
        if radius>0:
            rgb=native.convert("RGB")
            spread=rgb.filter(ImageFilter.MaxFilter((radius+3)//4*2+1))
            native=Image.composite(rgb,spread,native.getchannel("A").point(lambda a:255 if a>=20 else 0)).convert("RGBA")
        native.putalpha(placed)
        return native,{"edgeSpreadQuarterPx":radius,"matteThreshold":floor}


def encode(records,check):
    _,meta,raw,_,_ = records[0]
    frames = meta["frames"]
    if (len(frames)!=24 or meta["directions"]!=4 or meta["declaredCanvas"]!=[100,100]
            or meta["trailingByteLength"] or not meta["strictDeclaredStructureAccepted"]):
        raise ValueError("Copper-wheel native 100×100, four-direction container changed")
    stock = [CODEC["decode_native_frame"](raw,frame) for frame in frames]
    if (any(fr["empty"] or fr["pixelMode"]!=3 for fr in frames)
            or len({IO["hash_bytes"](im.tobytes()) for im in stock})!=24):
        raise ValueError("Expected 24 distinct RGB565 with alpha regions")
    for a,b in MIRRORS:
        if stock[a].transpose(Image.Transpose.FLIP_LEFT_RIGHT).tobytes()!=stock[b].tobytes():
            raise ValueError("Original side-direction mirror pairs differ")
    cells = {index:receive(DIRECTIONS[index]) for index in (0,1,3)}
    pictures,origin = {},{}
    for i,(old,slot) in enumerate(zip(stock,frames,strict=True)):
        group,phase=divmod(i,6)
        if group==2:
            pictures[i]=pictures[i-12].transpose(Image.Transpose.FLIP_LEFT_RIGHT)
            origin[i]={**origin[i-12],"mirroredFrom":i-12}
        else:
            cel,box = cells[group][phase]
            spec={"index":i,"size":list(old.size),"alpha":IO["coverage"](old.getchannel("A"))}
            pictures[i],details = fit(cel,spec)
            origin[i]={"master":f"{DIRECTIONS[group]}-master.png","sourceCropLTRB":box,
                       "groundFootWindowBottomY":slot["frameOffset"][1]+spec["alpha"][1]["box"][3],**details}
    data,_,decoded=CODEC["replace_frames"](raw,pictures)
    contact=Image.new("RGBA",(642,432),"#27443b")
    draw=ImageDraw.Draw(contact)
    cursor=0
    native,pngs,readback,seen=[],[],{},set()
    for slot,image in decoded:
        i=slot["index"]
        begin=slot["pixelDataOffset"]
        before=IO["coverage"](stock[i].getchannel("A"))
        after=IO["coverage"](image.getchannel("A"))
        edge,area=measured(before,after)
        tag=IO["hash_bytes"](image.tobytes())
        if data[cursor:begin]!=raw[cursor:begin] or list(image.size)!=list(stock[i].size):
            raise ValueError("Encoded header/registration changed")
        if (tag in seen or edge>1 or area>.12 or before[1]["box"][3]!=after[1]["box"][3]):
            raise ValueError(f"Decoded original alpha, contact row or unique cel contract differs at {i}")
        seen.add(tag)
        readback[i]=image
        cursor=begin+slot["pixelByteLength"]
        native.append({"index":i,"direction":DIRECTIONS[i//6].upper(),"offset":slot["frameOffset"],
                       "size":image.size,"alpha":after,"maxAlphaBoundError":edge,"maxAlphaAreaDifference":area,**origin[i]})
        pngs.append({"index":i,**IO["persist_png"](HERE/"frames"/f"{i:02}.png",image,check)})
        x,y=i%6*107,i//6*108
        dx,dy=slot["frameOffset"]
        contact.alpha_composite(image,(x+3+dx,y+3+dy))
        draw.text((x+5,y+3),f"{i:02} {DIRECTIONS[i//6].upper()}",fill="#f5e3bd")
    if any(readback[a].transpose(Image.Transpose.FLIP_LEFT_RIGHT).tobytes()!=readback[b].tobytes() for a,b in MIRRORS):
        raise ValueError("Encoded left side does not exactly match the native reflection of the right side")
    if cursor!=len(raw) or len(raw)!=len(data):
        raise ValueError("Encoded container geometry differs at EOF")
    return IO["persist"](HERE/"copper-wheel-golem.img",data,check),pngs,{"frames":native,
           "contact":IO["persist_png"](HERE/"native-contact.png",contact.convert("RGB"),check)}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-data",type=Path,default=STOCK)
    parser.add_argument("--overlay",choices=("copper-wheel-fixture-v1","copper-wheel-live-v1"),
                        default="copper-wheel-fixture-v1")
    parser.add_argument("--fixture",action="store_true")
    parser.add_argument("--check",action="store_true")
    parser.add_argument("--verify-route",action="store_true")
    args=parser.parse_args()
    binding=route()
    records,package,index=source_pair(args.base_data)
    if args.verify_route:
        print(binding)
        return
    binary,pngs,evidence=encode(records,args.check)
    originals=[IO["evidence"](HERE/f"{direction}-master.png") for direction in ("e","n","s")]
    IO["persist_json"](HERE/"art-evidence.json",{"schemaVersion":1,"binding":binding,
        "masters":originals,"mirroredPairs":MIRRORS,**evidence},args.check)
    items,sources=[],[]
    for path,meta,raw,row,compressed in records:
        original={"nativePath":path,"sourcePacked":True,"sourceLoose":False,"sourceSha256":IO["hash_bytes"](raw)}
        items.append({**original,**binary,"frames":pngs})
        sources.append({**original,"sourcePackageEntry":row,"sourceCompressedSha256":compressed,"metadata":meta})
    directory=HERE/args.overlay
    data={"schemaVersion":1,"sourceArchiveSha256":AUDIT["ARCHIVE_SHA256"],
          "sourcePackage":{"sha256":IO["hash_bytes"](package)},"sourceIndex":{"sha256":IO["hash_bytes"](index)},
          "items":sources}
    proof=IO["persist_json"](directory/"source-contract.json",data,args.check)
    manifest=directory/"manifest.json"
    IO["persist_json"](manifest,{"schemaVersion":1,"purpose":"Original copper-wheel golem role 101 standing and walking",
        "sourceContract":proof,"items":items,"nativeRuntimeVerified":False,"userVisualAccepted":False},args.check)
    if args.fixture:
        PACKAGE["UTIL"]["fixture"](args.base_data,manifest,data,args.check)
    print("Copper wheel golem: two native paths, 48 declared positions, 24 independent images, six mirror pairs.")


if __name__=="__main__":
    main()
