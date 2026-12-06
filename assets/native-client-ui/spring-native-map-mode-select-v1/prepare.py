"""Prepare the two native lobby map-category icon families from original art."""

import argparse
from hashlib import file_digest, sha256
from io import BytesIO
import json
from pathlib import Path
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageDraw, ImageFont


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ARCHIVE = ROOT / ".artifacts/reference-inputs/QQTang-Local-v1.3.4.zip"
ARCHIVE_SHA = "fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7"
ARCHIVE_PREFIX = "QQTang-Local/runtime/client-patched/"
CODEC = ROOT / "scripts/native-ui-format.py"
INSTALLER = ROOT / "scripts/install-native-ui.py"
CONSTANTS = ROOT / "scripts/read-legacy-ui-constants.py"
CATALOG = ROOT / "references/qqtang-map-data/catalog.json"
BADGES = ROOT / "assets/ui/spring-mode-badges-v1"
MASTER = HERE / "category-master-v1.png"
MANIFEST = HERE / "manifest.json"
GENERATION = MASTER.with_suffix(".png.generation.json")
CELL_ORDER = (
    "treasure", "sculpture", "machine", "tank",
    "rand", "pig", "water", "field",
    "town", "desert", "mine", "snow",
    "all",
)
EXISTING = {
    "bomb": "soccer",
    "box": "push",
    "bun": "bun",
    "match": "brawl",
    "normal": "classic",
    "pve": "adventure",
}
LABELS = {
    "all": "全部地图", "bomb": "踢炸弹", "box": "推箱子", "bun": "抢包子",
    "desert": "沙漠", "field": "野外", "machine": "机械世界", "match": "比武",
    "mine": "矿洞", "normal": "普通", "pig": "功夫", "pve": "探险",
    "rand": "随机地图", "sculpture": "英雄传说", "snow": "雪地", "tank": "糖客战",
    "town": "城镇", "treasure": "夺宝", "water": "水面",
}
LOOKUPS = {
    "res/uiRes/uiSelRoom.pyc": {
        "?.updateRoom": "map/bigIcon/%s.img",
        "?.UI_children_selRoom.OnInit": "map/icon/%s.img",
        "?.UI_children_selRoom.children.mapFilterDlg.children.scroll.OnPosChange": "map/icon/%s.img",
        "?.UI_children_selRoom.children.mapFilterDlg.children.mapMode0.OnClick": "map/icon/%s.img",
    },
    "res/uiRes/uiRoom.pyc": {
        "?.UI_children_room.children.selMapDlg.children.scroll.OnPosChange": "map/icon/%s.img",
    },
    "res/uiRes/uiFunc.pyc": {"?.game_setMapID": "map/icon/%s.img"},
}
codec = runpy.run_path(str(CODEC))
constants = runpy.run_path(str(CONSTANTS))


def sha(data):
    return sha256(data).hexdigest()


def record(path):
    return {"file": path.relative_to(ROOT).as_posix(), "sha256": sha(path.read_bytes())}


def json_bytes(data):
    return (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode()


def png_bytes(image):
    stream = BytesIO()
    image.save(stream, format="PNG", optimize=True)
    return stream.getvalue()


def output(path, payload, check):
    if check:
        if path.read_bytes() != payload:
            raise ValueError(f"Build bytes differ: {path}")
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(payload)
    return record(path)


def open_archive(path):
    with path.open("rb") as stream:
        if file_digest(stream, "sha256").hexdigest() != ARCHIVE_SHA:
            raise ValueError("Native archive SHA-256 differs")
    return ZipFile(path)


def verified_generation():
    generation = json.loads(GENERATION.read_bytes())
    if generation["sha256"] != record(MASTER)["sha256"] or generation["route"] != "builtin":
        raise ValueError("Generated atlas differs from receipt")
    for item in [generation["prompt"], generation["submission"],
                 generation["returnedMetadata"], *generation["references"]]:
        if record(ROOT / item["file"])["sha256"] != item["sha256"]:
            raise ValueError(f"Generation input changed: {item['file']}")
    arguments = json.loads((ROOT / generation["submission"]["file"]).read_bytes())["arguments"]
    paths = [ref["actualInputAbsolutePath"] for ref in generation["references"]]
    if (arguments["referenced_image_paths"] != paths or arguments["transparent_background"] is not True
            or arguments["prompt"] != (ROOT / generation["prompt"]["file"]).read_text(encoding="utf-8").strip()):
        raise ValueError("Submission and provenance differ")
    return generation


def source_art():
    receipt = verified_generation()
    atlas = Image.open(MASTER)
    atlas.load()
    if atlas.mode != "RGBA" or atlas.size != (receipt["width"], receipt["height"]):
        raise ValueError("Unexpected atlas format")
    arts = {}
    width, height = atlas.size
    for index in range(16):
        column, row = index % 4, index // 4
        region = (column * width // 4, row * height // 4,
                  (column + 1) * width // 4, (row + 1) * height // 4)
        crop = atlas.crop(region)
        alpha = crop.getchannel("A")
        core = alpha.point(lambda value: 255 if value >= 192 else 0)
        if index >= len(CELL_ORDER):
            if core.getbbox():
                raise ValueError("Unexpected opaque art in an unused cell")
            continue
        bounds = core.getbbox()
        if not bounds or not all(200 <= n <= 290 for n in (bounds[2]-bounds[0], bounds[3]-bounds[1])):
            raise ValueError(f"Unusable icon silhouette in cell {index}")
        # Preserve the painted disk and its native antialiasing, removing
        # disjoint low-opacity pigment beyond its existing gold perimeter.
        left, top, right, bottom = bounds
        keep = Image.new("L", crop.size)
        ImageDraw.Draw(keep).ellipse((left-2, top-2, right+1, bottom+1), fill=255)
        matte = ImageChops.multiply(alpha.point(lambda a: a if a >= 20 else 0), keep)
        crop.putalpha(matte)
        arts[CELL_ORDER[index]] = (crop.crop(matte.getbbox()), {
            **record(MASTER),
            "generationRecord": record(GENERATION),
            "atlasCellLTRB": list(region),
            "operation": "Outline cleanup; atlas crop; proportional resampling and native encoding",
        })

    original_manifest = BADGES / "manifest.json"
    entries = {entry["modeId"]: entry for entry in json.loads(original_manifest.read_bytes())["frames"]}
    for slug, source in EXISTING.items():
        entry = entries[source]
        original = ROOT / entry["file"]
        if record(original)["sha256"] != entry["sha256"]:
            raise ValueError(f"Original mode glyph changed: {original}")
        pic = Image.open(original).convert("RGBA")
        arts[slug] = (pic.crop(pic.getchannel("A").getbbox()), {
            **record(original),
            "originalArtManifest": record(original_manifest),
            "generationRecord": record(BADGES / "master-v1.png.generation.json"),
            "operation": "Original mode illustration; trim review gutter; proportional resampling and native encoding",
        })
    return arts


def selector_evidence(archive):
    sources = []
    for relative, lookups in LOOKUPS.items():
        member = ARCHIVE_PREFIX + relative
        data = archive.read(member)
        parsed, _ = constants["decode"](data)
        scopes = {row["scope"]: row for row in constants["collect"](parsed)}
        selected = []
        for scope, formatter in lookups.items():
            row = scopes[scope]
            if formatter not in {value.get("text") for value in row["constants"]}:
                raise ValueError(f"Native formatter disappeared from {scope}")
            if "Win_SetImg" not in row["names"]:
                raise ValueError(f"Native image setter is absent from {scope}")
            selected.append({"scope": scope, "firstLine": row["firstLine"], "formatter": formatter})
        if relative.endswith("uiSelRoom.pyc"):
            module_strings = {value.get("text") for value in scopes["?"]["constants"]}
            if not {"normal", "all", "普通", "全部地图"} <= module_strings:
                raise ValueError("Generic mode labels differ from the original UI")
        sources.append({"nativePath": relative, "sourceSha256": sha(data), "lookups": selected})
    catalog = json.loads(CATALOG.read_bytes())
    map_source = catalog["source"]
    if sha(archive.read(map_source["archiveEntry"])) != map_source["sha256"]:
        raise ValueError("Native map type catalog differs from the selected snapshot")
    counts = {}
    for item in catalog["entries"]:
        if item["selectableFlag"] == 1:
            counts[item["family"]] = counts.get(item["family"], 0) + 1
    if not set(LABELS) - {"all", "normal"} <= counts.keys():
        raise ValueError("One map type has no lockable selector source")
    return sources, counts


def native_picture(art, frame, compact):
    size = (frame["width"], frame["height"])
    fit = tuple(dimension if compact else dimension - 2 for dimension in size)
    ratio = min(width / source for width, source in zip(fit, art.size, strict=True))
    shape = tuple(max(1, round(dimension * ratio)) for dimension in art.size)
    glyph = art.resize(shape, Image.Resampling.LANCZOS)
    picture = Image.new("RGBA", size)
    picture.alpha_composite(glyph, ((size[0] - shape[0]) // 2, (size[1] - shape[1]) // 2))
    return picture


def preview_rows(previews):
    items = sorted(previews)
    board = Image.new("RGB", (660, 117*((len(items)+4)//5)), "#ece3ce")
    label = ImageDraw.Draw(board)
    font = ImageFont.load_default(size=13)
    for i, name in enumerate(items):
        x, y = i % 5 * 132 + 8, i // 5 * 117 + 5
        label.text((x, y), name, fill="#10382b", font=font)
        compact, large = previews[name].get("icon"), previews[name].get("bigIcon")
        for index, bg in enumerate(("#eee4cd", "#25493d")):
            left = x + index * 61
            label.rounded_rectangle((left, y+17, left+58, y+107), radius=4, fill=bg)
            if large:
                board.paste(large, (left+(58-large.width)//2, y+18), large)
            if compact:
                board.paste(compact, (left+(58-compact.width)//2, y+80), compact)
    return board


def build(archive_path, check, client):
    arts = source_art()
    contracts, resources, previews = [], [], {}
    with open_archive(archive_path) as archive:
        selectors, counts = selector_evidence(archive)
        packed = codec["reader"].parse_index(archive.read(ARCHIVE_PREFIX + "data/object.idx"),
                                             archive.getinfo(ARCHIVE_PREFIX + "data/object.pkg").file_size)
        identifiers = {row["path"].replace("\\", "/").lower() for row in packed["entries"]}
        for family, absent in (("bigIcon", {"all","normal"}), ("icon", {"pve"})):
            for slug in sorted(LABELS.keys() - absent):
                path = f"map/{family}/{slug}.img"
                if path.lower() in identifiers:
                    raise ValueError(f"Expected wholly loose resource: {path}")
                source = archive.read(ARCHIVE_PREFIX + path)
                if client is not None and (client/path).read_bytes() != source:
                    raise ValueError(f"Live resource no longer matches original: {path}")
                metadata, _ = codec["inspect_native"](source, metadata_only=True)
                (frame,) = metadata["frames"]
                offset = frame["pixelDataOffset"]
                if offset != 68 or frame["empty"] or metadata["directions"] != 1:
                    raise ValueError(f"Unexpected native frame window: {path}")
                art, art_proof = arts[slug]
                picture = native_picture(art, frame, compact=(family == "icon"))
                encoded, _, [(after, decoded)] = codec["replace_frames"](source, {0:picture})
                maximum = [upper for _, upper in ImageChops.difference(picture, decoded).getextrema()]
                if encoded[:offset] != source[:offset] or len(encoded) != len(source) or max(maximum)>8:
                    raise ValueError(f"Image envelope or quantization differs: {path}")
                alpha = decoded.getchannel("A")
                if alpha.getextrema() != (0,255) or any(alpha.getpixel(point) for point in (
                        (0,0),(0,decoded.height-1),(decoded.width-1,0),(decoded.width-1,decoded.height-1))):
                    raise ValueError(f"Transparent silhouette is compromised: {path}")
                if source == encoded:
                    raise ValueError(f"Art did not change: {path}")
                patch = output(HERE/"patch"/path, encoded, check)
                review = output(HERE/"decoded"/family/f"{slug}.png", png_bytes(decoded), check)
                origin = sha(source)
                resources.append({
                    **patch, "nativePath":path, "sourceSha256":origin, "sourceLoose":True, "sourcePacked":False,
                    "category":slug, "purpose":LABELS[slug], "derivedFrom":art_proof,
                    "frames":[{**review, "index":0, "width":decoded.width, "height":decoded.height,
                              "frameOffset":after["frameOffset"], "pixelMode":after["pixelMode"],
                              "decodedRgbaSha256":sha(decoded.tobytes()), "maxRgbaQuantizationError":maximum}],
                })
                contracts.append({"nativePath":path,"sourceArchiveMember":ARCHIVE_PREFIX+path,
                    "sourceSha256":origin,"sourceLoose":True,"sourcePacked":False,
                    "pixelDataOffset":offset,"nonPixelPrefixSha256":sha(source[:offset]),
                    "metadata":metadata,"selectableMapRows":counts.get(slug),
                })
                previews.setdefault(slug,{})[family] = decoded
    if len(resources) != 35 or len(previews) != 19:
        raise ValueError("Native map-icon portfolio count differs")
    if len({item["frames"][0]["decodedRgbaSha256"] for item in resources}) != len(resources):
        raise ValueError("Duplicate decoded category frame")
    contract = output(HERE/"source-contract.json",json_bytes({
        "schemaVersion":1,"sourceArchiveSha256":ARCHIVE_SHA,"sourceSelectorLookup":selectors,
        "inertSelectorReader":record(CONSTANTS),"mapTypeCatalog":record(CATALOG),
        "items":contracts,
    }),check)
    contact = output(HERE/"contact.png", png_bytes(preview_rows(previews)), check)
    result = {"schemaVersion":1,"id":HERE.name,"scope":"All archived loose native map category icons",
        "sourceContract":contract,"generatedMaster":record(MASTER),"generationReceipt":record(GENERATION),
        "contactSheet":contact,"items":resources,"nativeRuntimeVerified":False,"userVisualAccepted":False,
    }
    output(MANIFEST,json_bytes(result),check)
    return result


def fixture(result, archive_path):
    scratch = (ROOT/".artifacts"/HERE.name).resolve()
    scratch.mkdir(exist_ok=True,parents=True)
    with TemporaryDirectory(prefix="native-mode-fixture-",dir=scratch) as temporary:
        client = Path(temporary).resolve()
        if client.parent != scratch:
            raise ValueError("Fixture path outside own scratch")
        with ZipFile(archive_path) as archive:
            for rel in [item["nativePath"] for item in result["items"]] + [
                    "map/mapDesc.py","map/bomb04_8.map","res/uiRes/uiSelRoom.pyc"]:
                fake = client/rel
                fake.parent.mkdir(parents=True,exist_ok=True)
                fake.write_bytes(archive.read(ARCHIVE_PREFIX+rel))
        (client/"Client.exe").write_bytes(b"Isolated fixture marker, not an executable")
        def snapshot():
            return {path.relative_to(client).as_posix():sha(path.read_bytes())
                    for path in sorted(client.rglob("*")) if path.is_file()}
        def install(*flags):
            process = subprocess.run([sys.executable,"-B",str(INSTALLER),"--client-root",str(client),
                "--manifest",str(MANIFEST),*flags],check=True,capture_output=True,text=True,encoding="utf-8")
            return json.loads(process.stdout.splitlines()[-1])
        before = snapshot()
        expected = {**before, **{item["nativePath"]:item["sha256"] for item in result["items"]}}
        if install()["verifiedFileCount"] != len(result["items"]):
            raise ValueError("Installer did not preflight every loose path")
        installed = install("--apply")
        try:
            if not installed.get("applied") or installed["patchedPackedResources"] != 0 or snapshot() != expected:
                raise ValueError("Fixture install did not match")
            if not install("--apply").get("alreadyInstalled") or snapshot() != expected:
                raise ValueError("Fixture reapply differed")
        finally:
            restoration = install("--restore")
        if restoration["restoredFiles"] != len(result["items"]) or snapshot() != before:
            raise ValueError("Fixture restore differed")
    return {"schemaVersion":1,"verifiedOn":"2026-12-06","manifest":record(MANIFEST),
        "sourceArchiveSha256":ARCHIVE_SHA,"nativeResources":len(result["items"]),
        "isolatedPreflightApplyReapplyRestore":True,"unrelatedFixtureFilesUnchanged":True,
        "nativeClientExecuted":False,"liveClientInstalled":False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive",type=Path,default=ARCHIVE)
    parser.add_argument("--check",action="store_true")
    parser.add_argument("--fixture",action="store_true")
    parser.add_argument("--verify-original-client",type=Path)
    args = parser.parse_args()
    result = build(args.archive,args.check,args.verify_original_client)
    if args.fixture:
        receipt = fixture(result,args.archive)
        output(HERE/"fixture-receipt.json",json_bytes(receipt),args.check)
    print(json.dumps({"nativeResources":len(result["items"]),"fixturePassed":args.fixture,
                      "liveOriginalsVerified":bool(args.verify_original_client)}))


if __name__ == "__main__":
    main()
