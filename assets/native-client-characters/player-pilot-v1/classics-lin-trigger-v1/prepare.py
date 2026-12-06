"""Build the Role15 trigger guard, lift and landing sequence from original poses."""

import argparse
from configparser import ConfigParser
from pathlib import Path
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
VICTORY = HERE.parent / "classics-lin-victory-v1/prepare.py"
TOOLS = runpy.run_path(str(VICTORY))
IO = TOOLS["IO"]
NATIVE = "object/cloth/cloth11501_trigger.img"
GRAY = "object/cloth/cloth11501_trigger_m.img"
REPEATS = [0, 0, 2, 3, 4, 4, 6, 6, 8, 9, 8, 8, 8, 13, 8, 15, 8, 9, 8, 9, 13, 21, 22, 23]
MASTER_HASHES = {
    "guard": "ee14a2f7f374b1ca70846959580ba03a2aca5aa334e7c591a52bdf1af334cb14",
    "land": "30a71a63087f48d1ae1385f7ab1e8b247499e5e6dcee26953c8d61fa1bdcbe1a",
}
# During these 44px poses the elbows open across the middle of the body.
TUCK_WIDTHS = {2: .79, 3: .95, 6: .95, 9: .77, 13: .75}


def capture():
    with ZipFile(ROOT / ".artifacts/reference-inputs/QQTang-Local-v1.3.4.zip") as archive:
        data = archive.read(TOOLS["ROLE_FILE"])
    role = ConfigParser(interpolation=None)
    role.read_string(data.decode("gb18030"))
    if IO["digest"](data) != TOOLS["ROLE_SHA"] or dict(role["trigger"]) != {"cloth": "11501"}:
        raise ValueError("Expected the exact Role15 trigger layer in the pinned archive")
    return {"roleIni": {"archiveMember": TOOLS["ROLE_FILE"], "sha256": TOOLS["ROLE_SHA"],
                       "trigger": {"cloth": "11501"}}, **IO["capture"]([NATIVE, GRAY])}


def load_poses():
    cells = []
    for atlas, expected in MASTER_HASHES.items():
        path = HERE / f"master-{atlas}.png"
        master = IO["load_image"](path)
        if master.size != (1536, 1024) or IO["digest"](path.read_bytes()) != expected:
            raise ValueError(f"Original {atlas} atlas differs")
        cells.extend((atlas, i, master.crop((x * 512, y * 512, (x + 1) * 512, (y + 1) * 512)))
                     for i, (x, y) in enumerate((x, y) for y in range(2) for x in range(3)))
    return cells


def fit_tuck(tile, size, torso_width):
    coverage = TOOLS["coverage_box"]
    bounds = coverage(tile, 8)
    if bounds is None or not (2 <= bounds[0] < bounds[2] <= 510 and 2 <= bounds[1] < bounds[3] <= 510):
        raise ValueError("Tucked pose does not fit its atlas cell")
    w, h = size
    width, height = w * 5, h * 5
    resample = Image.Resampling.LANCZOS
    raw = tile.crop(bounds).convert("RGBa").resize((width, height), resample)
    shaped = Image.new("RGBa", raw.size)
    for y in range(height):
        ratio = y / (height - 1)
        neck = min(1, max(0, (ratio - .47) / .13))
        ankle = min(1, max(0, (ratio - .82) / .15))
        factor = 1 + (torso_width - 1) * neck + min(.03, 1 - torso_width) * ankle
        span = round(width * factor)
        row = raw.crop((0, y, width, y + 1)).resize((span, 1), resample)
        shaped.paste(row, ((width - span) // 2, y))
    result = shaped.crop(coverage(shaped, 8)).resize((w, h), resample).convert("RGBA")
    result.putalpha(result.getchannel("A").point(lambda alpha: alpha if alpha >= 24 else 0))
    clean = Image.new("RGBA", result.size)
    clean.alpha_composite(result)
    return clean, bounds


def review(frames, windows):
    sheet = Image.new("RGBA", (6 * 99, 4 * 129), "#213b37")
    labels = ImageDraw.Draw(sheet)
    for i, (picture, window) in enumerate(zip(frames, windows, strict=True)):
        x, y = i % 6 * 99, i // 6 * 129
        caption = f"{i + 1:02d}" if i == REPEATS[i] else f"{i + 1:02d} = {REPEATS[i] + 1:02d}"
        labels.text((x + 5, y + 3), caption, fill="#eee0bf")
        canvas = Image.new("RGBA", (100, 100))
        canvas.alpha_composite(picture, tuple(window["offset"]))
        enlarged = canvas.crop((27, 23, 73, 82)).resize((92, 118), Image.Resampling.NEAREST)
        sheet.alpha_composite(enlarged, (x + 3, y + 11))
    return sheet


def export(check):
    source_path = HERE / "source-geometry.json"
    geometry = IO["read"](source_path)["resources"][NATIVE]
    windows = geometry["frames"]
    if (geometry["frameCount"] != 24 or geometry["directionCount"] != 1 or
            TOOLS["aliases"]([window["payloadSha256"] for window in windows]) != REPEATS):
        raise ValueError("Unexpected trigger source sequence or repeats")
    artwork, sources = {}, {}
    for i, (atlas, cell, tile) in zip(dict.fromkeys(REPEATS), load_poses(), strict=True):
        size = windows[i]["size"]
        if i in TUCK_WIDTHS:
            artwork[i], crop = fit_tuck(tile, size, TUCK_WIDTHS[i])
        else:
            artwork[i], crop = TOOLS["normalize"](tile, size)
        sources[i] = {"atlas": atlas, "cell": cell, "cellCropLTRB": crop,
                      "tuckTorsoWidth": TUCK_WIDTHS.get(i)}
    encoded, readback = IO["encode"](geometry, {i: artwork[first] for i, first in enumerate(REPEATS)})
    if TOOLS["aliases"]([IO["digest"](image.tobytes()) for image in readback]) != REPEATS:
        raise ValueError("Trigger art aliases or distinctions changed")
    frames = []
    for i, (picture, window) in enumerate(zip(readback, windows, strict=True)):
        measure = IO["measure"](picture)
        for a, now in measure.items():
            expected = window["alpha"][a]
            if (now["bounds"] is None or max(abs(l - r) for l, r in zip(now["bounds"], expected["bounds"])) > 1
                    or abs(now["visiblePixels"] - expected["visiblePixels"]) / expected["visiblePixels"] > .08):
                raise ValueError(f"Trigger pose {i} exceeded alpha{a} fit tolerance: {now}")
        frames.append({**IO["png_write"](HERE / "frames" / f"frame-{i:03d}.png", picture, check),
                       "index": i, "sourceAlias": REPEATS[i], "size": window["size"], "offset": window["offset"],
                       "actorBottomY": window["size"][1] + window["offset"][1],
                       "alpha": measure, "artwork": sources[REPEATS[i]]})
    native = IO["write"](HERE / "cloth11501_trigger.img", encoded, check)
    art = {atlas: {"master": IO["record"](HERE / f"master-{atlas}.png"),
                   "prompt": IO["record"](HERE / f"prompt-{atlas}.txt"),
                   "generation": IO["record"](HERE / f"master-{atlas}.png.generation.json")} for atlas in MASTER_HASHES}
    IO["json_write"](HERE / "manifest.json", {
        "schemaVersion": 1, "roleId": 15, "scope": "Original Lin Chong trigger guard, lift and landing",
        "characterStyleReference": IO["record"](TOOLS["ART_REF"]),
        "sourceGeometry": IO["record"](source_path), "normalizationCode": IO["record"](VICTORY), "art": art,
        "review": IO["png_write"](HERE / "native-review.png", review(readback, windows), check),
        "items": [{**native, "nativePath": NATIVE, "sourceSha256": geometry["sourceSha256"],
                   "declaredCanvas": [100, 100], "directionCount": 1, "frameCount": 24, "frames": frames}],
        "unconfirmedGrayVariantPath": GRAY, "nativeRuntimeVerified": False,
    }, check)
    print("Role15 trigger verified: 24 native windows and exact repeats across 12 original poses.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--verify-source", action="store_true")
    options = parser.parse_args()
    if options.verify_source:
        IO["json_write"](HERE / "source-geometry.json", capture(), options.check)
    export(options.check)
