"""Build the original Lin Chong inspection and jade talisman idle animation."""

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
ROLE_PATH = "object/cloth/cloth11501_wait.img"
GRAY_PATH = "object/cloth/cloth11501_wait_m.img"
SHAS = {
    "poses": "477a25ae4d8883f0c0a5d821632f08a1aac0e827630d865a0108686bdbf588bf",
    "talisman": "f0a9e3177aeb315a66ec7cbe3a66118a4e11411c75cb368a105f7f6ace21d128",
}
SIZES = {"poses": (1536, 1024), "talisman": (2172, 724)}
BODY_PHASES = (0, 0, 1, 2, 2, 2, 2, 2, 2, 2, 3, 4, 4, 4, 5, 5, 5, 0)
REPEATS = [0, 1, 2, 3, 4, 4, 6, 7, 8, 9, 10, 11, 12, 12, 14, 15, 16, 17]
# The first image is vertical, the second tilted, the third is a low flash.
# Held or falling registrations are relative to the pinned 44px frame window.
HELD = {
    4: (0, 14, 25), 5: (0, 14, 25), 6: (0, 14, 24), 7: (0, 14, 23),
    8: (0, 13, 24), 9: (0, 14, 22), 10: (1, 12, 31), 11: (1, 8, 48),
}
# Crash and fade in the last six pixels below the y81 character baseline.
GROUND = {
    11: (6, 10, 5, 150), 12: (6, 14, 6, 255), 13: (6, 14, 6, 255),
    14: (5, 15, 5, 220), 15: (5, 13, 5, 200), 16: (7, 11, 4, 174), 17: (8, 8, 4, 145),
}


def capture():
    with ZipFile(ROOT / ".artifacts/reference-inputs/QQTang-Local-v1.3.4.zip") as archive:
        data = archive.read(TOOLS["ROLE_FILE"])
    role = ConfigParser(interpolation=None)
    role.read_string(data.decode("gb18030"))
    if IO["digest"](data) != TOOLS["ROLE_SHA"] or dict(role["wait"]) != {"cloth": "11501"}:
        raise ValueError("Expected the exact Role15 idle layer in the pinned archive")
    return {"roleIni": {"archiveMember": TOOLS["ROLE_FILE"], "sha256": TOOLS["ROLE_SHA"], "wait": {"cloth": "11501"}},
            **IO["capture"]([ROLE_PATH, GRAY_PATH])}


def load_cells(identifier, columns, rows):
    master_file = HERE / f"master-{identifier}.png"
    master = IO["load_image"](master_file)
    record = IO["record"](master_file)
    if master.size != SIZES[identifier] or record["sha256"] != SHAS[identifier]:
        raise ValueError(f"The authored {identifier} master differs")
    width, height = master.width // columns, master.height // rows
    return [master.crop((x * width, y * height, (x + 1) * width, (y + 1) * height))
            for y in range(rows) for x in range(columns)]


def size_prop(piece, size, opacity=255):
    picture = piece.convert("RGBa").resize(size, Image.Resampling.LANCZOS).convert("RGBA")
    scaled = picture.getchannel("A").point(lambda alpha: round(alpha * opacity / 255))
    picture.putalpha(scaled.point(lambda alpha: alpha if alpha >= 20 else 0))
    return picture


def make_frames(shapes):
    poses = load_cells("poses", 3, 2)
    prop_cells = load_cells("talisman", 3, 1)
    pieces = [cell.crop(TOOLS["coverage_box"](cell, 20 if i < 2 else 12)) for i, cell in enumerate(prop_cells)]
    fitted = {(i, height): TOOLS["normalize"](pose, (44, height))[0]
              for i, pose in enumerate(poses) for height in (56, 57)}
    images = {}
    for i, shape in enumerate(shapes):
        width, height = shape["size"]
        sole = 81 - shape["offset"][1]
        if width != 44 or sole not in (56, 57) or height - sole not in (0, 6):
            raise ValueError("A pinned idle frame changed its body or effects window")
        stage = Image.new("RGBA", (width, height))
        pose = fitted[(BODY_PHASES[i], sole)]
        if i == 1:
            pose = pose.copy()
            eye_band = (9, 16, 34, 24)
            eyes = Image.blend(pose.crop(eye_band), fitted[(1, sole)].crop(eye_band), .67)
            pose.paste(eyes, eye_band[:2])
        stage.alpha_composite(pose)
        if i in HELD:
            prop, x, y = HELD[i]
            stage.alpha_composite(size_prop(pieces[prop], (7, 8)), (x, y))
        if i in GROUND:
            x, w, h, opacity = GROUND[i]
            stage.alpha_composite(size_prop(pieces[2], (w, h), opacity), (x, height - h))
        images[i] = stage
    return images


def review(frames, shapes):
    sheet = Image.new("RGBA", (6 * 101, 3 * 154), "#213b37")
    draw = ImageDraw.Draw(sheet)
    for i, (frame, shape) in enumerate(zip(frames, shapes, strict=True)):
        x, y = i % 6 * 101, i // 6 * 154
        draw.text((x + 6, y + 5), f"{i + 1:02d}", fill="#eee0bf")
        actor = Image.new("RGBA", (100, 100))
        actor.alpha_composite(frame, tuple(shape["offset"]))
        frame = actor.crop((25, 21, 75, 90)).resize((100, 138), Image.Resampling.NEAREST)
        sheet.alpha_composite(frame, (x, y + 14))
    return sheet


def export(check):
    source_path = HERE / "source-geometry.json"
    source = IO["read"](source_path)["resources"][ROLE_PATH]
    shapes = source["frames"]
    if source["frameCount"] != 18 or source["directionCount"] != 1:
        raise ValueError("Expected 18 positions in a single native idle direction")
    if TOOLS["aliases"]([f["payloadSha256"] for f in shapes]) != REPEATS:
        raise ValueError("Idle source raster repeats changed")
    encoded, decoded = IO["encode"](source, make_frames(shapes))
    if TOOLS["aliases"]([IO["digest"](picture.tobytes()) for picture in decoded]) != REPEATS:
        raise ValueError("Idle artwork frame aliases do not match the pinned sequence")
    frames = []
    for i, (picture, shape) in enumerate(zip(decoded, shapes, strict=True)):
        measured = IO["measure"](picture)
        for threshold, actual in measured.items():
            expected = shape["alpha"][threshold]
            if (actual["bounds"] is None or max(abs(a - b) for a, b in zip(expected["bounds"], actual["bounds"])) > 1
                    or abs(actual["visiblePixels"] - expected["visiblePixels"]) / expected["visiblePixels"] > .08):
                raise ValueError(f"Idle pose {i} exceeded alpha{threshold} window tolerance: {actual}")
        frames.append({**IO["png_write"](HERE / "frames" / f"frame-{i:03d}.png", picture, check),
                       "index": i, "sourceAlias": REPEATS[i], "size": shape["size"], "offset": shape["offset"],
                       "bodyAtlasCell": BODY_PHASES[i], "talisman": HELD.get(i), "floorFlash": GROUND.get(i),
                       "alpha": measured})
    native = IO["write"](HERE / "cloth11501_wait.img", encoded, check)
    art = {kind: {"master": IO["record"](HERE / f"master-{kind}.png"),
                  "prompt": IO["record"](HERE / f"prompt-{kind}.txt"),
                  "generation": IO["record"](HERE / f"master-{kind}.png.generation.json")} for kind in SHAS}
    IO["json_write"](HERE / "manifest.json", {
        "schemaVersion": 1, "roleId": 15, "scope": "Original default Lin Chong idle, talisman inspection and floor flash",
        "art": art, "characterStyleReference": IO["record"](TOOLS["ART_REF"]),
        "sourceGeometry": IO["record"](source_path), "normalizationCode": IO["record"](VICTORY),
        "review": IO["png_write"](HERE / "native-review.png", review(decoded, shapes), check),
        "items": [{**native, "nativePath": ROLE_PATH, "sourceSha256": source["sourceSha256"],
                   "declaredCanvas": [100, 100], "directionCount": 1, "frameCount": len(frames), "frames": frames}],
        "unconfirmedGrayVariantPath": GRAY_PATH, "nativeRuntimeVerified": False,
    }, check)
    print("Role15 idle verified: 18 native positions, 16 distinct rasters, a fixed sole and the original talisman art.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--verify-source", action="store_true")
    options = parser.parse_args()
    if options.verify_source:
        IO["json_write"](HERE / "source-geometry.json", capture(), options.check)
    export(options.check)
