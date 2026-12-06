"""Build exclusive Role16 victory artwork from four original painted poses."""

import argparse
from configparser import ConfigParser
from pathlib import Path
import re
import runpy
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
CODEC = ROOT / "assets/maps/spring-native-tutorial-bun-completion-v1/standing/native_frame_codec.py"
IO = runpy.run_path(str(CODEC))
ART_REF = ROOT / "assets/characters/classics-masters-v1/zhang-fei/master-rgba.png"
ROLE_PLAN = HERE.parent / "classics-production-plan-20261129/production-plan-v1.json"
ROLE_PREFIX = "QQTang-Local/runtime/client-patched/object/player/"
ROLE_MEMBER = ROLE_PREFIX + "player16.ini"
ROLE_SHA = "8a848299afe79639edbaff5ff7d46db57af4a3b93fbe4f20c47df7cb175a1e2a"
MASTER_SHA = "e9e7b5839ea52c32854f8070d6c8c7db4c62ecfec11fe7389379c52afc20df96"
FRAME_CROPS = ((0, 0, 583, 640), (583, 0, 1166, 640), (0, 640, 583, 1349), (583, 640, 1166, 1349))
TORSO_WIDTHS = (.55, .55, .74, .88)
ROLE_PATH = "object/cloth/cloth11601_win.img"
GRAY_PATH = "object/cloth/cloth11601_win_m.img"


def capture(actions):
    plan, = [r for r in IO["read"](ROLE_PLAN)["roster"] if r["sourceRoleId"] == 16]
    if plan["slug"] != "zhang-fei" or not plan["newDirectionProductionAuthorized"]:
        raise ValueError("The repository's original Role16 identity assignment changed")
    inputs = ROOT / ".artifacts/reference-inputs"
    member_pattern = re.compile(re.escape(ROLE_PREFIX) + r"player(\d+)\.ini", re.I)
    consumers = {action: [] for action in actions}
    with ZipFile(inputs / "QQTang-Local-v1.3.4.zip") as archive:
        role_ini = archive.read(ROLE_MEMBER)
        if IO["digest"](role_ini) != ROLE_SHA:
            raise ValueError("Fixed original Role16 registration differs")
        for member in archive.namelist():
            match = member_pattern.fullmatch(member)
            if not match:
                continue
            config = ConfigParser(interpolation=None)
            config.read_string(archive.read(member).decode("gb18030"))
            role_id = int(match[1])
            for action in actions:
                if config.has_section(action) and config[action].get("cloth") == "11601":
                    if role_id == 16 and dict(config[action]) != {"cloth": "11601"}:
                        raise ValueError("Role16 action is no longer a standalone exclusive layer")
                    consumers[action].append(role_id)
    if any(value != [16] for value in consumers.values()):
        raise ValueError("Original 11601 action has a different exact INI consumer")
    paths = [f"object/cloth/cloth11601_{action}{suffix}.img" for action in actions for suffix in ("", "_m")]
    return {"assignment": {"slug": plan["slug"], "roleId": 16, "productionPlan": IO["record"](ROLE_PLAN)},
            "roleIni": {"member": ROLE_MEMBER, "sha256": ROLE_SHA, "exactConsumersByAction": consumers},
            **IO["capture"](paths)}


def alpha_bounds(picture):
    return picture.getchannel(picture.mode[-1]).point(lambda a: 255 if a >= 8 else 0).getbbox()


def fit_pose(master, crop, size, torso_width):
    tile = master.crop(crop)
    tight = alpha_bounds(tile)
    if tight is None or not (2 <= tight[0] < tight[2] <= tile.width - 2 and 2 <= tight[1] < tight[3] <= tile.height - 2):
        raise ValueError("A Zhang Fei pose is absent or touches the edge of its atlas cell")
    w, h = size
    width, height = w * 5, h * 5
    native_filter = Image.Resampling.LANCZOS
    raw = tile.crop(tight).convert("RGBa").resize((width, height), native_filter)
    shape = Image.new("RGBa", raw.size)
    for y in range(height):
        row_fraction = y / (height - 1)
        collar = min(1, max(0, (row_fraction - .47) / .13))
        heel = min(1, max(0, (row_fraction - .82) / .15))
        scale = 1 + (torso_width - 1) * collar + min(.03, 1 - torso_width) * heel
        span = round(width * scale)
        row = raw.crop((0, y, width, y + 1)).resize((span, 1), native_filter)
        shape.paste(row, ((width - span) // 2, y))
    fitted = shape.crop(alpha_bounds(shape)).resize((w, h), native_filter).convert("RGBA")
    fitted.putalpha(fitted.getchannel("A").point(lambda alpha: alpha if alpha >= 24 else 0))
    cleaned = Image.new("RGBA", fitted.size)
    cleaned.alpha_composite(fitted)
    return cleaned, tight


def measured_fit(picture, template):
    measurements = IO["measure"](picture)
    for cutoff, actual in measurements.items():
        pinned = template["alpha"][cutoff]
        if (actual["bounds"] is None or max(abs(x - y) for x, y in zip(actual["bounds"], pinned["bounds"])) > 1
                or abs(actual["visiblePixels"] - pinned["visiblePixels"]) / pinned["visiblePixels"] > .07):
            raise ValueError(f"Native alpha {cutoff} left its pinned window: {actual}")
    return measurements


def preview(frames, geometry, captions):
    board = Image.new("RGBA", (len(captions) * 150, 259), "#213b37")
    draw = ImageDraw.Draw(board)
    for i, (frame, window, caption) in enumerate(zip(frames[:len(captions)], geometry[:len(captions)], captions, strict=True)):
        x = 150 * i
        draw.text((x + 8, 6), caption, fill="#eee0bf")
        actor = Image.new("RGBA", (100, 100))
        actor.alpha_composite(frame, tuple(window["offset"]))
        board.alpha_composite(actor, (x + 25, 11))
        shown = actor.crop((15, 13, 85, 87)).resize((140, 148), Image.Resampling.NEAREST)
        board.alpha_composite(shown, (x + 5, 103))
    return board


def export(check):
    path = HERE / "source-geometry.json"
    template = IO["read"](path)["resources"][ROLE_PATH]
    frames = template["frames"]
    if (template["directionCount"], template["frameCount"]) != (1, 4) or len({f["payloadSha256"] for f in frames}) != 4:
        raise ValueError("Expected four independent Role16 victory frames")
    master_path = HERE / "master.png"
    master = IO["load_image"](master_path)
    if master.size != (1166, 1349) or IO["digest"](master_path.read_bytes()) != MASTER_SHA:
        raise ValueError("Expected the original Zhang Fei victory atlas")
    fitted = [fit_pose(master, crop, f["size"], torso)
              for crop, f, torso in zip(FRAME_CROPS, frames, TORSO_WIDTHS, strict=True)]
    output, decoded = IO["encode"](template, {i: pose[0] for i, pose in enumerate(fitted)})
    if len({IO["digest"](picture.tobytes()) for picture in decoded}) != 4:
        raise ValueError("All four victory poses must survive native encoding")
    assets = []
    for i, (picture, f, (_, pose_crop), cell) in enumerate(zip(decoded, frames, fitted, FRAME_CROPS, strict=True)):
        bottom = f["offset"][1] + f["size"][1]
        if bottom != (76 if i == 2 else 81):
            raise ValueError("Victory apex or ground registration differs")
        assets.append({**IO["png_write"](HERE / "frames" / f"frame-{i:03d}.png", picture, check), "index": i,
                       "offset": f["offset"], "size": f["size"], "actorBottomY": bottom,
                       "masterCell": cell, "cellCropLTRB": pose_crop, "torsoWidth": TORSO_WIDTHS[i],
                       "alpha": measured_fit(picture, f)})
    native = IO["write"](HERE / "cloth11601_win.img", output, check)
    IO["json_write"](HERE / "manifest.json", {
        "schemaVersion": 1, "roleId": 16, "scope": "Original Zhang Fei default victory action",
        "sourceGeometry": IO["record"](path), "master": IO["record"](master_path),
        "prompt": IO["record"](HERE / "prompt-v1.txt"), "generation": IO["record"](HERE / "master.png.generation.json"),
        "characterStyleReference": IO["record"](ART_REF),
        "review": IO["png_write"](HERE / "native-review.png", preview(decoded, frames, ("Ready", "Crouch", "Apex", "Land")), check),
        "items": [{**native, "nativePath": ROLE_PATH, "sourceSha256": template["sourceSha256"],
                   "directionCount": 1, "declaredCanvas": [100, 100], "frameCount": 4, "frames": assets}],
        "unconfirmedGrayVariantPath": GRAY_PATH, "nativeRuntimeVerified": False,
    }, check)
    print("Role16 victory verified: four distinct original poses, exact windows and a five-pixel apex.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--verify-source", action="store_true")
    options = parser.parse_args()
    if options.verify_source:
        IO["json_write"](HERE / "source-geometry.json", capture(("win",)), options.check)
    export(options.check)
