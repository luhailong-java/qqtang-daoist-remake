"""Check original NPC art inputs and match already-exported battlefield XML."""

import argparse
from collections.abc import Iterable
import hashlib
import json
from pathlib import Path
from xml.etree import ElementTree
from zipfile import ZipFile


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CONTRACT_PATH = HERE.parent / "spring-native-npc-resource-contract-v1" / "manifest.json"
ARCHIVE_PREFIX = "QQTang-Local/runtime/client-patched/"
MAX_XML_BYTES = 100_000


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def pinned_file(record):
    path = ROOT / record["file"]
    raw = path.read_bytes()
    if sha256(raw) != record["sha256"]:
        raise ValueError(f"Original art input changed: {record['file']}")
    return raw


def prepared_inputs():
    contract_raw = CONTRACT_PATH.read_bytes()
    contract = json.loads(contract_raw)
    identities = []
    for entry in contract["artPacks"]:
        art = json.loads(pinned_file(entry["originalArt"]))
        pinned_file(art["atlas"])
        anchor = art.get("groundAnchorTopLeftPx") or art["anchorTopLeftPx"]
        pose_index = {row["state"]: row for row in entry["originalPoses"]}
        frames = []
        for frame in art["frames"]:
            recorded = pose_index.pop(frame["state"])
            for field in ("file", "sha256"):
                if frame[field] != recorded[field]:
                    raise ValueError(f"Art pack and original contract disagree for {frame['file']}")
            pinned_file(recorded)
            frames.append({
                **recorded,
                "size": frame["size"],
                "mode": frame["mode"],
                "atlasRectXYWH": frame["atlasRectXYWH"],
            })
        if pose_index:
            raise ValueError(f"Missing original frames: {list(pose_index)}")
        encoded_path = entry["nativeBattlefieldConfig"]
        identities.append({
            "gameplayEntityId": entry["gameplayEntityId"],
            "originalIdentity": entry["originalIdentity"],
            "nativeMapId": entry["nativeMapId"],
            "nativeBattlefieldConfig": encoded_path,
            "nativeBattlefieldConfigSha256": contract["nativeArchiveMembers"][ARCHIVE_PREFIX + encoded_path],
            "clientExpectedDecodedConfigBytes": entry["clientExpectedDecodedConfigBytes"],
            "sourceGroundAnchorTopLeftPx": anchor,
            "sourceAtlas": art["atlas"],
            "sourceFrames": frames,
            "nativeImageId": None,
            "nativeWorldResources": [],
            "nativeDirectionsAndTimings": None,
        })
    return {
        "schemaVersion": 1,
        "status": "original-art-inputs-verified-awaiting-native-binding",
        "nativeResourceContract": {
            "file": CONTRACT_PATH.relative_to(ROOT).as_posix(),
            "sha256": sha256(contract_raw),
        },
        "identities": identities,
    }


def checked_native_config(client_root, entry):
    path = client_root / entry["nativeBattlefieldConfig"]
    digest = sha256(path.read_bytes())
    if digest != entry["nativeBattlefieldConfigSha256"]:
        raise ValueError(f"Unexpected source configuration: {path}")
    return digest


def tag_name(name):
    return name.rpartition("}")[2]


def record_values(node, name):
    values = [value for key, value in node.attrib.items() if tag_name(key) == name]
    values.extend(child.text or "" for child in node if tag_name(child.tag) == name)
    return values


def absolute_integer(value):
    value = value.strip()
    if not value.isascii() or not value.isdecimal() or len(value) > 10:
        raise ValueError(f"Expected a decimal ID, received {value!r}")
    number = int(value)
    if not 0 < number < 2**31:
        raise ValueError(f"ID is outside the positive 32-bit range: {number}")
    return number


def npc_rows(root) -> Iterable[ElementTree.Element]:
    """Find rows within the known NPCInfo branch in document order."""
    visited = set()
    for group in root.iter():
        if tag_name(group.tag) != "NPCInfo":
            continue
        for node in group.iter():
            if node not in visited:
                visited.add(node)
                yield node


def exported_image_id(path, entry):
    if path.stat().st_size != entry["clientExpectedDecodedConfigBytes"]:
        raise ValueError(f"Unexpected byte count for exact XML export: {path}")
    with path.open("rb") as stream:
        data = stream.read(MAX_XML_BYTES + 1)
    if len(data) != entry["clientExpectedDecodedConfigBytes"] or len(data) > MAX_XML_BYTES:
        raise ValueError(f"Exported XML size changed during read: {path}")

    # The legacy tables are either UTF-8 or GBK. Converting to text locally
    # avoids requiring the XML parser to resolve non-built-in encodings.
    for encoding in ("utf-8-sig", "gbk"):
        try:
            xml = data.rstrip(b"\0").decode(encoding)
            break
        except UnicodeDecodeError:
            continue
    else:
        raise ValueError(f"Export is neither UTF-8 nor GBK: {path}")
    if "<!DOCTYPE" in xml.upper() or "<!ENTITY" in xml.upper():
        raise ValueError(f"Expected a standalone XML export: {path}")
    root = ElementTree.fromstring(xml)

    entity_id = entry["gameplayEntityId"]
    matches = []
    for node in npc_rows(root):
        npc_ids = record_values(node, "NPCID")
        if entity_id not in {absolute_integer(value) for value in npc_ids}:
            continue
        image_ids = record_values(node, "ImageID")
        if len(npc_ids) != 1 or len(image_ids) != 1:
            raise ValueError(f"Missing or ambiguous fields for NPCID {entity_id}: {path}")
        matches.append(absolute_integer(image_ids[0]))

    if not matches:
        raise ValueError(f"NPCID {entity_id} absent from NPCInfo: {path}")
    if len(set(matches)) != 1:
        raise ValueError(f"Conflicting ImageID records for NPCID {entity_id}: {path}")
    return {
        "gameplayEntityId": entity_id,
        "nativeMapId": entry["nativeMapId"],
        "nativeImageId": matches[0],
        "matchedExportRows": len(matches),
        "exportedXmlSha256": sha256(data),
        "nativeWorldResources": [],
        "nativeDirectionsAndTimings": None,
    }


def verify_sources(identities, client_root, archive):
    if client_root:
        for entry in identities:
            checked_native_config(client_root, entry)
    if archive:
        with ZipFile(archive) as release:
            for entry in identities:
                path = ARCHIVE_PREFIX + entry["nativeBattlefieldConfig"]
                if sha256(release.read(path)) != entry["nativeBattlefieldConfigSha256"]:
                    raise ValueError(f"Unexpected source configuration in archive: {path}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--client-root", type=Path, help="Verify pinned source DATs in a local client tree")
    parser.add_argument("--archive", type=Path, help="Verify pinned source DATs in the matching release archive")
    parser.add_argument("--export-dir", type=Path, help="Read owner-supplied exact XML exports named battlefield_mapNNNN.xml")
    parser.add_argument("--write-manifest", action="store_true", help="Rebuild the original-art-only manifest")
    args = parser.parse_args()
    if args.export_dir and (args.write_manifest or not (args.client_root or args.archive)):
        parser.error("Checking XML exports requires a pinned --client-root or --archive")

    result = prepared_inputs()
    entries = result["identities"]
    verify_sources(entries, args.client_root, args.archive)
    path = HERE / "art-inputs.json"
    expected = (json.dumps(result, indent=2, ensure_ascii=False) + "\n").encode()
    if args.write_manifest:
        path.write_bytes(expected)
    elif expected != path.read_bytes():
        raise ValueError("Original-art manifest does not match the checked inputs")

    result_summary = {
        "originalCreatures": len(entries),
        "originalFrames": sum(len(entry["sourceFrames"]) for entry in entries),
        "sourceDatsVerified": bool(args.client_root or args.archive),
        "sourceDatsCheckedInClient": bool(args.client_root),
        "sourceDatsCheckedInArchive": bool(args.archive),
        "nativeWorldBindingsVerified": 0,
    }
    if args.export_dir:
        result_summary["suppliedXmlResults"] = [
            exported_image_id(args.export_dir / f"battlefield_map{entry['nativeMapId']}.xml", entry)
            for entry in entries
        ]
    print(json.dumps(result_summary))


if __name__ == "__main__":
    main()
