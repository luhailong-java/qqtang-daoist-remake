"""Keep the exact packaged DIMG framing while rebuilding the painted pixel planes."""

from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import runpy

from PIL import Image


ROOT = Path(__file__).resolve().parents[4]
NATIVE = runpy.run_path(str(ROOT / "scripts/native-ui-format.py"))
SIZES = (8, 32)


def digest(data):
    return sha256(data).hexdigest()


def record(path, data=None):
    return {"file": path.relative_to(ROOT).as_posix(), "sha256": digest(path.read_bytes() if data is None else data)}


def read(path):
    return json.loads(path.read_bytes())


def write(path, data, check):
    if check:
        if path.read_bytes() != data:
            raise ValueError(f"Rebuild differs: {path}")
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    return record(path, data)


def json_write(path, value, check):
    return write(path, (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode(), check)


def png_write(path, image, check):
    buffer = BytesIO()
    image.save(buffer, "PNG", optimize=True)
    return write(path, buffer.getvalue(), check)


def alpha(image, threshold):
    layer = image.getchannel("A").point(lambda value: 255 if value >= threshold else 0)
    bounds = layer.getbbox()
    return {"bounds": list(bounds) if bounds else None, "visiblePixels": layer.histogram()[255]}


def measure(image):
    return {str(threshold): alpha(image, threshold) for threshold in SIZES}


def frame_data(metadata):
    return [frame for frame in metadata["frames"] if not frame["empty"]]


def framing(raw, frames):
    chunks, cursor = [], 0
    for frame in frames:
        offset = frame["pixelDataOffset"]
        chunks.append({"offset": cursor, "hex": raw[cursor:offset].hex()})
        cursor = offset + frame["pixelByteLength"]
    chunks.append({"offset": cursor, "hex": raw[cursor:].hex()})
    return chunks


def capture(paths):
    inputs = ROOT / ".artifacts/reference-inputs"
    package = (inputs / "object.pkg").read_bytes()
    index = (inputs / "object.idx").read_bytes()
    reader = NATIVE["reader"]
    entries = {
        entry["path"].replace("\\", "/").casefold(): entry
        for entry in reader.parse_index(index, len(package))["entries"]
    }
    resources = {}
    for path in paths:
        entry = entries[path.casefold()]
        raw, compressed_hash = reader.unpack_resource(package, entry)
        metadata, _ = NATIVE["inspect_native"](raw, metadata_only=True)
        frames = frame_data(metadata)
        resources[path] = {
            "sourceSha256": digest(raw), "sourceCompressedSha256": compressed_hash,
            "byteLength": len(raw), "directionCount": metadata["directions"],
            "frameCount": metadata["frameCount"], "framing": framing(raw, frames),
            "frames": [
                {"index": frame["index"], "size": [frame["width"], frame["height"]],
                 "offset": frame["frameOffset"], "pixelMode": frame["pixelMode"],
                 "payloadSha256": frame["encodedPixelSha256"],
                 "alpha": measure(NATIVE["decode_native_frame"](raw, frame))}
                for frame in frames
            ],
        }
    return {"sourcePackageSha256": digest(package), "sourceIndexSha256": digest(index), "resources": resources}


def encode(contract, images):
    template = bytearray(contract["byteLength"])
    for region in contract["framing"]:
        offset = region["offset"]
        raw = bytes.fromhex(region["hex"])
        template[offset:offset + len(raw)] = raw
    native, metadata, decoded = NATIVE["replace_frames"](bytes(template), images)
    if (framing(native, frame_data(metadata)) != contract["framing"]
            or len(native) != contract["byteLength"]
            or metadata["directions"] != contract["directionCount"]
            or metadata["frameCount"] != contract["frameCount"]):
        raise ValueError("Native DIMG shape or unused bytes changed")
    for (actual, _), expected in zip(decoded, contract["frames"], strict=True):
        observed = (actual["index"], [actual["width"], actual["height"]], actual["frameOffset"], actual["pixelMode"])
        if observed != (expected["index"], expected["size"], expected["offset"], expected["pixelMode"]):
            raise ValueError("Native pixel mode, frame window or signed offset changed")
    return native, [image for _, image in decoded]


def load_image(path):
    with Image.open(path) as source:
        if source.mode != "RGBA":
            raise ValueError(f"No true transparent RGBA: {path}")
        return source.copy()
