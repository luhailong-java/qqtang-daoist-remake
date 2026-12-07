"""Register the original jade-axis automaton in its fixed role 105 layers."""

import argparse
from collections import Counter
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
SHARED = runpy.run_path(str(HERE.parent / "spring-native-copper-wheel-golem-role101-v1/prepare.py"))
PACKAGE, IO, CODEC, STOCK, PREFIX, AUDIT, AUDIT_PATH = (
    SHARED[key] for key in ("PACKAGE", "IO", "CODEC", "STOCK", "PREFIX", "AUDIT", "AUDIT_PATH")
)
ROLE = "object/player/player105.ini"
NATIVE_MAP = "config/battlefield_map1613.dat"
PATHS = [f"object/cloth/cloth18506_{action}.img" for action in ("stand", "walk")]
DIRECTIONS = ("e", "n", "w", "s")
MIRRORS = [(i, i+12) for i in range(6)]


def binding():
    source = IO["load"](AUDIT_PATH)
    rows = [dict(zip(source["placementColumns"], row, strict=True)) for row in source["placements"]]
    expected = {"mapId":1613,"npcId":30039,"imageId":105,"placements":6,"bossPlacements":0}
    if [row for row in rows if row["npcId"]==30039 or row["imageId"]==105] != [expected]:
        raise ValueError("The adventure census no longer gives an exclusive role 105 placement")
    map_row = next(row for row in source["maps"] if row["mapId"]==1613)
    with ZipFile(PACKAGE["ARCHIVE"]) as archive:
        members = {name.removeprefix(PREFIX).casefold():name for name in archive.namelist() if name.startswith(PREFIX)}
        raw_ini = archive.read(members[ROLE])
        used = [name for name in members if name.startswith("object/player/player") and name.endswith(".ini")
                and b"cloth=18506" in archive.read(members[name])]
        if used != [ROLE] or raw_ini.count(b"cloth=18506")!=8 or ROLE[:-3]+"cfg" in members:
            raise ValueError("The cloth18506 INI ownership, or the fallback path, differs")
        raw_map = archive.read(members[NATIVE_MAP])
        map_sha = IO["hash_bytes"](raw_map)
        if map_sha != map_row["sourceSha256"]:
            raise ValueError("The actual map differs from the fixed adventure census")
        count = Counter(AUDIT["map_records"](raw_map,map_row["declaredBytes"]))
        if count[(30039,105,False)]!=6 or any(row[:2]!=(30039,105)
                                              for row in count if row[0]==30039 or row[1]==105):
            raise ValueError("Map does not independently decode six ordinary automata")
    return {**expected,"clothId":18506,"sourceMap":NATIVE_MAP,"sourceMapSha256":map_sha,
            "roleFile":ROLE,"roleFileSha256":IO["hash_bytes"](raw_ini),"placementAudit":IO["evidence"](AUDIT_PATH),
            "fixedTimingMs":None}


def source_pair(base):
    stock,_,stock_items = PACKAGE["package"](STOCK)
    package,index,items = PACKAGE["package"](base)

    def lookup(rows):
        return {item["path"].replace(chr(92),"/").casefold():item for item in rows}

    original,active = lookup(stock_items),lookup(items)
    result = []
    for name in PATHS:
        entry = original[name]
        actual = IO["READER"].unpack_resource(stock,entry)
        if active[name]!=entry or IO["READER"].unpack_resource(package,entry)!=actual:
            raise ValueError("Current target is no longer the fixed source: "+name)
        raw,compressed = actual
        slots,_ = CODEC["inspect_native"](raw,metadata_only=True)
        result.append((name,raw,compressed,entry,slots))
    if result[0][1]!=result[1][1]:
        raise ValueError("Fixed standing and walking resources do not share the same source pixels")
    return result,package,index


def art_cells(master, columns, rows):
    rec = IO["load"](master.with_suffix(".png.generation.json"))
    for note in (rec,rec["prompt"],*rec["references"]):
        IO["checked"](note)
    with Image.open(master) as img:
        if img.mode!="RGBA" or not 1.34<img.width/img.height<2.4:
            raise ValueError(f"Expected an isolated RGBA cel atlas: {master.name}")
        for i in range(columns*rows):
            col,row=i%columns,i//columns
            x,y=col*img.width//columns,row*img.height//rows
            section=img.crop((x,y,(col+1)*img.width//columns,(row+1)*img.height//rows))
            alpha=section.getchannel("A")
            box=alpha.point(lambda a:255 if a>=56 else 0).getbbox()
            if not box or min(box[0],box[1],section.width-box[2],section.height-box[3])<5:
                raise ValueError(f"Original pose exceeds the transparent atlas gutter: {master.name}/{i}")
            cropped=section.crop(box)
            cropped.putalpha(alpha.crop(box).point(lambda a:a if a>=20 else 0))
            yield cropped, [x+box[0],y+box[1],x+box[2],y+box[3]], master.name


def direction_art(direction):
    original = list(art_cells(HERE / f"{direction}-master.png", 3, 2))
    if direction == "e":
        correction = list(art_cells(HERE / "e-repair-master.png", 2, 1))
        return original[:4] + correction
    return original


def export(raw, meta, check):
    if (meta["version"]!=65536 or meta["declaredCanvas"]!=[100,100] or meta["directions"]!=4
            or len(meta["frames"])!=24 or not meta["strictDeclaredStructureAccepted"] or meta["trailingByteLength"]):
        raise ValueError("Expected stable native 24-position automaton container")
    frames=meta["frames"]
    if any(frame["empty"] or frame["pixelMode"]!=3 for frame in frames):
        raise ValueError("Role 105 source requires nonempty RGB565 and alpha in every slot")
    originals=[CODEC["decode_native_frame"](raw,frame) for frame in frames]
    if (len({IO["hash_bytes"](image.tobytes()) for image in originals})!=24
            or any(originals[i].transpose(Image.Transpose.FLIP_LEFT_RIGHT).tobytes()!=originals[j].tobytes()
                   for i,j in MIRRORS)):
        raise ValueError("Source two side views or independent cel count differ")
    painted={}
    cues={}
    for group in (0,1,3):
        direction=DIRECTIONS[group]
        for phase,(picture,box,art_source) in enumerate(direction_art(direction)):
            i=group*6+phase
            stock=originals[i]
            stock_alpha=IO["coverage"](stock.getchannel("A"))
            goal={"index":i,"size":list(stock.size),"alpha":stock_alpha}
            painted[i],fit=SHARED["fit"](picture,goal)
            known_bottom=frames[i]["frameOffset"][1]+stock_alpha[1]["box"][3]
            cues[i]={"sourceMaster":art_source,"sourceCropLTRB":box,
                     "worldFootBoxBottomExclusive":known_bottom,**fit}
    for original, mirrored in MIRRORS:
        painted[mirrored]=painted[original].transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        cues[mirrored]={**cues[original],"mirroredFrom":original}
    encoded,_,decoded=CODEC["replace_frames"](raw,painted)
    canvas=Image.new("RGBA",(642,432),"#284438")
    label=ImageDraw.Draw(canvas)
    seen,photos,measurements,readback=set(),[],[],{}
    cursor=0
    for slot,image in decoded:
        i=slot["index"]
        start=slot["pixelDataOffset"]
        before=IO["coverage"](originals[i].getchannel("A"))
        after=IO["coverage"](image.getchannel("A"))
        sha=IO["hash_bytes"](image.tobytes())
        edge,area=SHARED["measured"](before,after)
        if (raw[cursor:start]!=encoded[cursor:start] or list(image.size)!=list(originals[i].size)
                or sha in seen or edge>1 or area>.12 or before[1]["box"][3]!=after[1]["box"][3]):
            raise ValueError(f"Native cel {i} differs in registration, ground, opacity or uniqueness")
        cursor=start+slot["pixelByteLength"]
        seen.add(sha)
        readback[i]=image
        photos.append({"index":i,**IO["persist_png"](HERE/"frames"/f"{i:02}.png",image,check)})
        measurements.append({"index":i,"direction":DIRECTIONS[i//6].upper(),"size":image.size,
                             "offset":slot["frameOffset"],"alpha":after,"maximumAlphaBoundError":edge,
                             "maximumAlphaAreaDifference":area,**cues[i]})
        dx,dy=slot["frameOffset"]
        x,y=(i%6)*107,(i//6)*108
        canvas.alpha_composite(image,(x+3+dx,y+3+dy))
        label.text((x+4,y+3),f"{i:02} {DIRECTIONS[i//6].upper()}",fill="#f8eace")
    if (len(encoded)!=len(raw) or cursor!=len(raw)
            or any(readback[i].transpose(Image.Transpose.FLIP_LEFT_RIGHT).tobytes()!=readback[j].tobytes()
                   for i,j in MIRRORS)):
        raise ValueError("Decoded mirrors or complete native container extent changed")
    image=IO["persist"](HERE/"jade-axis-automaton.img",encoded,check)
    review=IO["persist_png"](HERE/"native-contact.png",canvas.convert("RGB"),check)
    return image,photos,{"nativeContact":review,"nativeFrames":measurements}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-data",type=Path,default=STOCK)
    parser.add_argument("--overlay",choices=("jade-axis-fixture-v1","jade-axis-live-v1"),default="jade-axis-fixture-v1")
    parser.add_argument("--fixture",action="store_true")
    parser.add_argument("--check",action="store_true")
    parser.add_argument("--verify-route",action="store_true")
    options=parser.parse_args()
    route=binding()
    records,package,index=source_pair(options.base_data)
    if options.verify_route:
        print(route)
        return
    result,frames,data=export(records[0][1],records[0][4],options.check)
    IO["persist_json"](HERE/"art-evidence.json",{"schemaVersion":1,"binding":route,
        "masters":[IO["evidence"](HERE/f"{d}-master.png") for d in ("e","n","s","e-repair")],
        "mirrorPairs":MIRRORS,**data},options.check)
    outputs,sources=[],[]
    for name,raw,compressed,entry,slots in records:
        selected={"nativePath":name,"sourceSha256":IO["hash_bytes"](raw),"sourcePacked":True,"sourceLoose":False}
        outputs.append({**selected,**result,"frames":frames})
        sources.append({**selected,"sourcePackageEntry":entry,"sourceCompressedSha256":compressed,"metadata":slots})
    folder=HERE/options.overlay
    contract={"schemaVersion":1,"sourceArchiveSha256":AUDIT["ARCHIVE_SHA256"],
              "sourcePackage":{"sha256":IO["hash_bytes"](package)},"sourceIndex":{"sha256":IO["hash_bytes"](index)},
              "items":sources}
    contract_ref=IO["persist_json"](folder/"source-contract.json",contract,options.check)
    manifest=folder/"manifest.json"
    IO["persist_json"](manifest,{"schemaVersion":1,
        "purpose":"Original jade-axis automaton role 105 standing and walking",
        "sourceContract":contract_ref,"items":outputs,"nativeRuntimeVerified":False,"userVisualAccepted":False},
        options.check)
    if options.fixture:
        PACKAGE["UTIL"]["fixture"](options.base_data,manifest,contract,options.check)
    print("Jade-axis automaton: 2 fixed packed paths, 48 nonempty draw positions, 24 independent images and six exact mirrors.")


if __name__=="__main__":
    main()
