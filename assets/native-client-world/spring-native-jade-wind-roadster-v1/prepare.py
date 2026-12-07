"""Build the registered Jade Wind Roadster cosmetic on its original native phases."""
import argparse
from configparser import ConfigParser
import json
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
parent = runpy.run_path(str(HERE.parent / "spring-native-cloud-saucer-v1/prepare.py"))
root, reader, source, archive_prefix = (parent[key] for key in ("root", "reader", "source", "archive_prefix"))
motion, codec, catalog_file = (parent[key] for key in ("motion", "codec", "catalog_file"))
digest, evidence, load, save_json, save_png, coverage = (
    parent[key] for key in ("digest", "evidence", "load", "save_json", "save_png", "coverage")
)
layer, axes = parent["layer"], parent["axes"]
geometry, master = HERE / "source-geometry.json", HERE / "master-v1.png"
overlay = HERE / "roadster-motion-overlay-v1"
paths = [f"object/ear/ear9_{state}.img" for state in ("stand", "walk")]
names = ("e", "n", "w", "s")
representatives = [i//6*6+i%2 for i in range(24)]
source_cells = (0, 1, 0, 2)


def assert_loose(index, package):
    packed = {entry["path"].replace("\\", "/").casefold()
              for entry in reader.parse_index(index.read_bytes(), package.stat().st_size)["entries"]}
    if packed & set(paths):
        raise ValueError("A packed resource could shadow the loose roadster assets")


def register(archive):
    catalog = load(catalog_file)
    raw = archive.read(catalog["sourceMember"])
    if digest(raw) != catalog["sourceMemberSha256"]:
        raise ValueError("Fixed native item catalog changed")
    costume = next(row for row in json.loads(raw)["items"] if row["item_id"] == 1478)
    if ((costume["category"], costume["resource_id"], costume["commodity_ids"]) != ("ear", 9, [1478])
            or not set(paths) <= set(costume["installed_files"])):
        raise ValueError("Native item 1478 no longer resolves to both ear9 state paths")
    client = archive.read(archive_prefix + "Client.exe")
    consumer = b"object/ear/ear\0"
    ini = archive.read(archive_prefix + layer)
    cfg = ConfigParser(strict=False)
    cfg.read_string(ini.decode("gb18030"))
    z_orders = {state: [cfg.getint(state, f"ear_z_{d}") for d in axes] for state in ("stand", "walk")}
    if any(order != [85, 95, 90, 90] for order in z_orders.values()):
        raise ValueError("Four-direction wear layer order changed")
    return {
        "nativeItem": {"itemId": 1478, "resourceId": 9, "commodityIds": costume["commodity_ids"],
                       "nativePaths": paths, "archiveMember": catalog["sourceMember"], "sha256": digest(raw)},
        "nativeConsumer": {"archiveMember": archive_prefix+"Client.exe", "sha256": digest(client),
                           "literal": consumer[:-1].decode(), "fileOffset": client.index(consumer)},
        "layerOrder": {"nativePath": layer,"sha256": digest(ini),"axes": list(axes),"actions": z_orders},
        "nativeFrameMs": None,
    }


def color_mean(image):
    pixels = [pixel[:3] for pixel in image.get_flattened_data() if pixel[3]>=32]
    return [round(sum(values)/len(values),3) for values in zip(*pixels)]


def capture():
    with ZipFile(source) as archive:
        registration = register(archive)
        raw, walk = (archive.read(archive_prefix + path) for path in paths)
        if raw != walk:
            raise ValueError("Stand and walk no longer share the same native frame sequence")
    header, _ = codec["inspect_native"](raw, metadata_only=True)
    if (header["version"] != 65536 or not header["strictDeclaredStructureAccepted"]
            or header["trailingByteLength"] or header["directions"]!=4 or header["frameCount"]!=24
            or header["declaredCanvas"] != [100,100]):
        raise ValueError("Unexpected native 24-position roadster container")
    frames, spans, seen, pictures = [], [], {}, {}
    cursor = 0
    for row in header["frames"]:
        i = row["index"]
        if row["empty"] or row["pixelMode"]!=3:
            raise ValueError("100x100 roadster layer needs RGB565 and alpha for each visible position")
        start = row["pixelDataOffset"]
        spans.append({"offset":cursor,"hex":raw[cursor:start].hex()})
        cursor = start + row["pixelByteLength"]
        image = pictures[i] = codec["decode_native_frame"](raw,row)
        frame = {"index":i, "representative":seen.setdefault(digest(image.tobytes()),i),
                 "size":list(image.size),"offset":row["frameOffset"],"alpha":coverage(image.getchannel("A")),
                 "opaqueRgbMean":color_mean(image)}
        frames.append(frame)
    stock_mirror = [[0,12],[1,13]]
    if (cursor != len(raw) or [row["representative"] for row in frames]!=representatives
            or any(pictures[a].transpose(Image.Transpose.FLIP_LEFT_RIGHT).tobytes()!=pictures[b].tobytes()
                   for a,b in stock_mirror)):
        raise ValueError("The original A/B alias or mirror relationship no longer matches")
    base = source.parent
    package,index = base / "object.pkg", base / "object.idx"
    assert_loose(index,package)
    return {
        "schemaVersion": 1, **registration, "sourceArchiveSha256":load(catalog_file)["sourceArchiveSha256"],
        "sourceIndex":evidence(index), "sourcePackage":evidence(package), "sourceLength":len(raw),
        "sourceSha256":digest(raw), "metadata":header,"nativeHeaderSpans":spans,"frames":frames,
        "directions":[name.upper() for name in names],"basisForDirection":"nose/tail observation and exact source side mirrors",
        "mirrorUniquePairs":stock_mirror,"phasePattern":["A","B","A","B","A","B"],
    }


def art_cells():
    note = load(master.with_suffix(".png.generation.json"))
    for record in (note, note["prompt"], *note["references"]):
        motion["checked"](record)
    cells = []
    with Image.open(master) as sheet:
        if sheet.mode !="RGBA" or sheet.getchannel("A").getextrema()[1] <240:
            raise ValueError("Master needs the original transparent body paint")
        for i in range(3):
            left,right = i*sheet.width//3,(i+1)*sheet.width//3
            cell = sheet.crop((left,0,right,sheet.height))
            mask = cell.getchannel("A")
            bounds = mask.point(lambda a:255 if a>=72 else 0).getbbox()
            if not bounds or min(bounds[0],bounds[1],cell.width-bounds[2],cell.height-bounds[3])<10:
                raise ValueError(f"Clipped or joined roadster cell {i}")
            paint = cell.crop(bounds)
            paint.putalpha(mask.crop(bounds).point(lambda a:round(max(0,a-56)*255/199)))
            cells.append((paint,[left+bounds[0],bounds[1],left+bounds[2],bounds[3]]))
    return cells


def fit(paint, frame):
    width,height = frame["size"]
    large = paint.convert("RGBa").resize((4*width,4*height),Image.Resampling.LANCZOS).convert("RGBA")
    initial = large.getchannel("A")
    ideal = frame["alpha"]
    best = None
    for radius in (0,1,-1,2,-2,3,-3,4,-4,6,-6,8,-8,10,-10):
        filter_ = ImageFilter.MaxFilter if radius>0 else ImageFilter.MinFilter
        mask = initial.filter(filter_(2*abs(radius)+1)) if radius else initial
        mask = mask.resize((width,height),Image.Resampling.LANCZOS)
        for floor in (12,20,28,40,50,64,80,96,120,144,168):
            alpha = mask.point(lambda a:max(a,40) if a>=floor else 0)
            if not alpha.getbbox():
                continue
            edge,overlap = parent["compare"](alpha,ideal)
            score = (edge>1,overlap>.12,abs(radius),overlap,edge,abs(floor-64))
            if best is None or score < best[0]:
                best = score,radius,floor,alpha
    if best is None or any(best[0][:2]):
        raise ValueError(f"Painted outline does not match native impact window {frame['index']}: {best[0] if best else None}")
    _,radius,floor,alpha = best
    base = large.convert("RGBa").resize((width,height),Image.Resampling.LANCZOS).convert("RGBA")
    if radius>0:
        colors = base.convert("RGB")
        extended = colors.filter(ImageFilter.MaxFilter(2*((radius+3)//4)+1))
        base = Image.composite(colors,extended,base.getchannel("A").point(lambda a:255 if a>=16 else 0)).convert("RGBA")
    base.putalpha(alpha)
    return base, {"matteThreshold":floor,"edgeSpreadQuarterPx":radius}


def phase_b(image, original_a, original_b):
    delta = round(sum(b-a for a,b in zip(original_a["opaqueRgbMean"],original_b["opaqueRgbMean"],strict=True))/3)
    if not delta:
        raise ValueError("The source A/B brightness direction became indistinguishable")
    red, green, blue, alpha = image.split()
    rgb = [x.point(lambda v:max(0,min(255,v+delta))) for x in (red,green,blue)]
    return Image.merge("RGBA",(*rgb,alpha)),delta


def hero_placement():
    result = []
    for name in names:
        path = root / f"assets/characters/classics-independent-battle-v1/guan-yu/{name}.png"
        with Image.open(path) as actor:
            cut = actor.crop(actor.getchannel("A").point(lambda a:255 if a>=24 else 0).getbbox())
            result.append((cut.resize((round(cut.width*64/cut.height),64),Image.Resampling.LANCZOS),evidence(path)))
    return result


def export(spec, check):
    cells = art_cells()
    provenance, pictures = {},{}
    mirror = {b:a for a,b in spec["mirrorUniquePairs"]}
    for row in spec["frames"]:
        i, first = row["index"],row["representative"]
        if i!=first:
            pictures[i] = pictures[first]
            continue
        group, phase = divmod(i,6)
        if i in mirror:
            seed = mirror[i]
            pictures[i] = pictures[seed].transpose(Image.Transpose.FLIP_LEFT_RIGHT)
            provenance[i] = {**provenance[seed],"mirroredFrom":seed}
            continue
        cell = source_cells[group]
        picture, note = fit(cells[cell][0],row)
        delta = 0
        if phase==1:
            picture,delta = phase_b(picture,spec["frames"][i-1],row)
        pictures[i] = picture
        provenance[i] = {"sourceCell":cell,"sourceCropLTRB":cells[cell][1],"sourceBrightnessDelta":delta,**note}
    blank = bytearray(spec["sourceLength"])
    for header in spec["nativeHeaderSpans"]:
        start,raw = header["offset"],bytes.fromhex(header["hex"])
        blank[start:start+len(raw)] = raw
    encoded,_,decoded = codec["replace_frames"](bytes(blank),pictures)
    for header in spec["nativeHeaderSpans"]:
        start,raw = header["offset"],bytes.fromhex(header["hex"])
        if encoded[start:start+len(raw)]!=raw:
            raise ValueError("Non-pixel native header changed")
    actors = hero_placement()
    canvas = Image.new("RGBA",(672,448),"#28473e"); labels = ImageDraw.Draw(canvas)
    seen, pngs, metrics, actual_images = {},[],[],{}
    for slot,image in decoded:
        i=slot["index"]
        group,phase = divmod(i,6)
        frame=spec["frames"][i]
        edge,area=parent["compare"](image.getchannel("A"),frame["alpha"])
        if (seen.setdefault(digest(image.tobytes()),i)!=frame["representative"]
                or list(image.size)!=frame["size"] or slot["frameOffset"]!=frame["offset"] or edge>1 or area>.12):
            raise ValueError(f"Decoded geometry, opacity or alias differs in frame {i}")
        actual_images[i]=image
        pngs.append({"index":i,**save_png(HERE/f"native-{i:02}.png",image,check)})
        metrics.append({"index":i,"direction":names[group].upper(),"phase":"AB"[phase%2],
                        "offset":slot["frameOffset"],"decodedAlphaBoundError":edge,"decodedAlphaAreaError":area,
                        **provenance[frame["representative"]]})
        x,y = phase*112,group*112
        hero = actors[group][0]
        if phase<4:
            canvas.alpha_composite(hero,(x+54-hero.width//2,y+26))
        ox,oy=slot["frameOffset"]
        canvas.alpha_composite(image,(x+4+ox,y+4+oy))
        labels.text((x+5,y+2),f"{i:02} {names[group].upper()} {'AB'[phase%2]}",fill="#f8ebc9")
    for a,b in spec["mirrorUniquePairs"]:
        if actual_images[a].transpose(Image.Transpose.FLIP_LEFT_RIGHT).tobytes()!=actual_images[b].tobytes():
            raise ValueError("Roadster readback lost mirror relationship")
    for a,b in ((0,1),(6,7),(12,13),(18,19)):
        gains=zip(color_mean(actual_images[a]),color_mean(actual_images[b]),strict=True)
        delta=provenance[b]["sourceBrightnessDelta"]
        if delta*sum(end-start for start,end in gains)<=0:
            raise ValueError(f"Two native light phases changed direction in {a}/{b}")
    preview=save_png(HERE/"native-contact.png",canvas.convert("RGB"),check)
    binary=motion["persist"](HERE/"ear9.img",encoded,check)
    save_json(HERE/"render-evidence.json",{
        "schemaVersion":1,"nativeContact":preview,"sourceGeometry":evidence(geometry),"artMaster":evidence(master),
        "illustrativeActorSources":[actor[1] for actor in actors],"frames":metrics,
        "nativeRuntimeVerified":False,"userVisualAccepted":False},check)
    items=[{"nativePath":path,"sourceSha256":spec["sourceSha256"],"sourceLoose":True,"sourcePacked":False} for path in paths]
    contract={key:spec[key] for key in ("sourceArchiveSha256","sourceIndex","sourcePackage")}
    contract.update(schemaVersion=1,sourceGeometry=evidence(geometry),
                    items=[{**row,"metadata":spec["metadata"]} for row in items])
    anchor=save_json(overlay/"source-contract.json",contract,check)
    save_json(overlay/"manifest.json",{
        "schemaVersion":1,"purpose":"Original cosmetic Jade Wind Roadster on the verified loose ear9 paths",
        "sourceContract":anchor,"items":[{**row,**binary,"frames":pngs} for row in items],
        "nativeRuntimeVerified":False,"userVisualAccepted":False},check)
    print("2 loose native roadster paths, 48 visible frame positions, 8 raster groups and original A/B phases.")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--capture",action="store_true")
    parser.add_argument("--check",action="store_true")
    parser.add_argument("--verify-source",action="store_true")
    flags=parser.parse_args()
    if flags.capture:
        save_json(geometry,capture(),flags.check)
        if not master.exists():
            return
    spec=load(geometry)
    if flags.verify_source and capture()!=spec:
        raise ValueError("Fixed original roadster geometry differs")
    export(spec,flags.check)


if __name__=="__main__":
    main()
