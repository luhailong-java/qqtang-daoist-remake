"""Rebuild the three standing assets used by the native Bun tutorial replay."""

import argparse
from pathlib import Path

from PIL import Image

from native_frame_codec import ROOT, alpha, capture, encode, json_write, load_image, measure, png_write, read, record, write


HERE = Path(__file__).resolve().parent
SOURCE = HERE / "source-framing.json"
ART = {
    8002: "8002-green-block-leaf.png",
    8009: "8009-bun-shop-red.png",
    8010: "8010-bun-shop-jade.png",
}
PATHS = {element: f"object/mapElem/bun/elem{element - 8000}_stand.img" for element in ART}
PIECES = ROOT / "assets/maps/bun/pieces"
MATRIX = ROOT / "assets/native-client-ui/spring-native-tutorial-map-art-v1/map-prerequisites.json"


def export(check):
    source = read(SOURCE)["resources"]
    matrix = read(MATRIX)["rows"]
    rows = next(group["rows"] for group in matrix if group["map"] == "map/bun06_8.map")
    by_id = {row["id"]: row for row in rows}
    items = []
    for element, name in ART.items():
        target = PATHS[element]
        contract = source[target]
        frame, = contract["frames"]
        row = by_id[element]
        art_path = PIECES / name
        art_provenance = read(art_path.with_suffix(".png.provenance.json"))
        art_record = record(art_path)
        if (frame["pixelMode"] != 3 or frame["index"] != 0 or row["standingPath"] != target
                or row["id"] != row["classImageId"] or row["actualSha256"] != contract["sourceSha256"]
                or art_provenance["sha256"] != art_record["sha256"]
                or art_provenance["sourceFootprintCells"] != row["size"]
                or art_provenance["sourceMapElemOffset"] != row["mapOffset"]):
            raise ValueError(f"Standing placement or artwork provenance differs for {element}")
        art = load_image(art_path)
        size = tuple(frame["size"])
        if art.size != tuple(side * 4 for side in size):
            raise ValueError(f"Unexpected 4× original window for {element}")
        crop = alpha(art, 32)["bounds"]
        patch = art.crop(crop)
        aspect_delta = abs((patch.width / patch.height) / (size[0] / size[1]) - 1)
        if aspect_delta > 0.06:
            raise ValueError(f"Registration would distort the shape of {element}")
        fitted = patch.resize(size, Image.Resampling.LANCZOS)
        native, [decoded] = encode(contract, {0: fitted})
        alpha_after = measure(decoded)
        for threshold, observed in alpha_after.items():
            expected = frame["alpha"][threshold]
            if (observed["bounds"] != expected["bounds"]
                    or abs(observed["visiblePixels"] - expected["visiblePixels"]) * 20 > expected["visiblePixels"]):
                raise ValueError(f"Standing silhouette changed for {element} at alpha {threshold}")
        if decoded.getchannel("A").getextrema() != (0, 255):
            raise ValueError(f"Native transparency or opaque body lost for {element}")
        out = HERE / str(element)
        items.append({
            "nativePath": target, "sourceSha256": contract["sourceSha256"],
            **write(out / Path(target).name, native, check),
            "frames": [{"index": 0, **png_write(out / "native-00.png", decoded, check)}],
            "sourceFrame": {"size": frame["size"], "offset": frame["offset"], "alpha": frame["alpha"]},
            "art": art_record, "ownVisibleCrop4x": crop, "aspectAdjustment": round(aspect_delta, 6),
            "decodedAlpha": alpha_after, "tutorialMapPositions": row["layerPositions"],
        })
    json_write(HERE / "manifest.json", {
        "schemaVersion": 1, "tutorialMap": "map/bun06_8.map",
        "sourceFraming": record(SOURCE), "mapPrerequisites": record(MATRIX), "items": items,
        "nativeRuntimeVerified": False, "userVisualAccepted": False,
    }, check)
    print(f"{len(items)} bun tutorial standing resources keep their exact DIMG geometry and alpha bounds.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--capture-source", action="store_true")
    args = parser.parse_args()
    if args.capture_source:
        json_write(SOURCE, capture(PATHS.values()), args.check)
    export(args.check)
