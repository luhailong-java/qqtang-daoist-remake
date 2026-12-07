"""Install authored NPC appearances without changing the other consumers of a native role."""

import argparse
from collections import Counter, defaultdict
from contextlib import nullcontext
import json
from pathlib import Path
import re
import runpy
import struct
from zipfile import ZipFile
import zlib


ROOT = Path(__file__).resolve().parents[1]
CREATURES = ROOT / 'assets/creatures'
DONOR = CREATURES / 'spring-native-jar-map-binding-v1'
BINDING = runpy.run_path(str(DONOR / 'binding.py'))
SUPPORT = runpy.run_path(str(DONOR / 'install.py'))
AUDIT = runpy.run_path(str(CREATURES / 'spring-native-adventure-npc-placement-audit-v1/audit.py'))
PKG, IDX = SUPPORT['PKG'], SUPPORT['IDX']
digest, require = BINDING['digest'], BINDING['require']
read, snapshot, hashes = (SUPPORT[key] for key in ('read', 'snapshot', 'keys_to_sha'))
bounded, atomic, write_exact = (SUPPORT[key] for key in ('bounded', 'atomic', 'write_exact'))
metadata, index_entries = (SUPPORT[key] for key in ('metadata', 'index_entries'))
IO, EXE_SHA = SUPPORT['IO'], SUPPORT['EXE_SHA']
STOCK_ARCHIVE, PREFIX = BINDING['ARCHIVE'], BINDING['PREFIX']
CATALOG = CREATURES / 'spring-native-adventure-npc-placement-audit-v1/evidence.json'
JAR_MANIFEST = (DONOR / 'manifest.json').relative_to(ROOT).as_posix()
BACKUPS = ROOT / '.artifacts/native-client-ui-backup/adventure-appearances'
ROLE_PATTERN = re.compile(r'cloth(\d+)')
MAP_TAG = re.compile(rb'<NPCInfo\s+[^<>]+>')
MAP_NPC = re.compile(rb'\bNPCID="(\d+)"')
MAP_IMAGE = re.compile(rb'\bImageID="(\d+)"')


def role_path(role):
    return f'object/player/player{role}.ini'


def map_path(map_id):
    return f'config/battlefield_map{map_id}.dat'


def appearance_file(path, wanted):
    raw = bounded(ROOT / path, ROOT).read_bytes()
    require(digest(raw) == wanted, f'Reviewed appearance input changed: {path}')
    return raw


def change_map(payload, size, edits):
    """Change equal-length ImageID tokens, preserving every other XML byte."""
    xml = BINDING['decode'](payload, size)
    before = list(AUDIT['map_records'](payload, size))
    by_key = {(row['npcId'], row['sourceImageId']): row for row in edits}
    require(len(by_key) == len(edits), 'Overlapping NPC edits in a battlefield')
    changed, offsets, seen = bytearray(xml), [], Counter()
    for tag in MAP_TAG.finditer(xml):
        npc = MAP_NPC.search(tag.group())
        image = MAP_IMAGE.search(tag.group())
        if not (npc and image):
            continue
        key = (int(npc[1]), int(image[1]))
        row = by_key.get(key)
        if row is None:
            continue
        span = slice(tag.start() + image.start(1), tag.start() + image.end(1))
        target = str(row['privateImageId']).encode('ascii')
        require(span.stop - span.start == len(target) and image[1] != target,
                'NPC appearance does not fit its native field')
        changed[span] = target
        offsets.append((span, image[1]))
        seen[key] += 1
    require(seen == {key: row['count'] for key, row in by_key.items()}, 'NPC edit count differs from the fixed catalog')
    packed = BINDING['encode'](bytes(changed))
    expected = [(npc, by_key[(npc, role)]['privateImageId'] if (npc, role) in by_key else role, boss)
                for npc, role, boss in before]
    require(list(AUDIT['map_records'](packed, size)) == expected, 'Battlefield ordering or unrelated NPC values changed')
    for span, original in offsets:
        changed[span] = original
    require(changed == xml, 'Unrelated battlefield XML bytes changed')
    return packed


def map_edits(appearances):
    edits = defaultdict(list)
    for row in appearances:
        for map_id, count in row['maps'].items():
            edits[map_path(int(map_id))].append({key: row[key] for key in ('npcId', 'sourceImageId', 'privateImageId')}
                                                | {'count': count})
    return edits


def compose_maps(original, edits):
    pins = json.loads(CATALOG.read_bytes())['maps']
    sizes = {map_path(row['mapId']): row['declaredBytes'] for row in pins}
    return {name: change_map(payload, sizes[name], edits[name]) if edits.get(name) else payload
            for name, payload in original.items()}


def with_jar_binding(original, jar_active):
    path = BINDING['MAP']
    if not jar_active or path not in original:
        return original
    replacement, _ = BINDING['map_patch'](original[path])
    jar = json.loads((DONOR / 'binding.json').read_bytes())
    require(digest(replacement) == jar['authoredBindingSha256'], 'Existing Terracotta Jar binding differs')
    return {**original, path: replacement}


def jar_map_hash(complete_appearances):
    path = BINDING['MAP']
    edits = map_edits(complete_appearances)
    if path not in edits:
        return None
    with ZipFile(STOCK_ARCHIVE) as archive:
        original = {path: archive.read(PREFIX + path)}
    base = with_jar_binding(original, True)
    return digest(compose_maps(base, edits)[path])


def donor_configuration(source, source_cloth, private_cloth):
    original = AUDIT['read_ini'](source)
    recipes = list(AUDIT['role_recipes'](original))
    pattern = re.compile(rb'(?im)(^cloth[ \t]*=[ \t]*)' + str(source_cloth).encode('ascii') + rb'(?=[ \t]*\r?$)')
    patched, edits = pattern.subn(lambda match: match[1] + str(private_cloth).encode('ascii'), source)
    require(recipes and edits == len(recipes) and all(f'/cloth{source_cloth}_' in path for _, path in recipes),
            'A split NPC requires a single cloth bank in all its native recipes')
    new_recipes = list(AUDIT['role_recipes'](AUDIT['read_ini'](patched)))
    require(new_recipes == [(action, path.replace(f'/cloth{source_cloth}_', f'/cloth{private_cloth}_'))
                            for action, path in recipes], 'Unrelated role configuration changed')
    return patched, dict(recipes), dict(new_recipes)


def load(appearance_manifest):
    plan = json.loads(appearance_manifest.read_bytes())
    require(plan['nativeAdventureAppearanceVersion'] == 1, 'Unsupported map appearance manifest')
    pins = json.loads(CATALOG.read_bytes())
    resource_pins = {row['nativePath']: row['sha256'] for row in pins['resources']}
    role_pins = {row['imageId']: row for row in pins['imageRoles']}
    map_pins = {row['mapId']: row for row in pins['maps']}
    placements = {(map_id, npc, role): count for map_id, npc, role, count, _ in pins['placements']}
    stock_pkg = (ROOT / '.artifacts/reference-inputs/object.pkg').read_bytes()
    stock_idx = (ROOT / '.artifacts/reference-inputs/object.idx').read_bytes()
    _, stock_rows = index_entries(stock_idx, stock_pkg)
    banks, roles, conversions, asset_rows = {}, {}, defaultdict(list), []
    private_ids, private_cloth_ids = set(), set()
    with ZipFile(STOCK_ARCHIVE) as archive:
        loose = {name[len(PREFIX):].lower(): name for name in archive.namelist() if name.startswith(PREFIX)}
        occupied = set(loose) | stock_rows.keys()
        for appearance in plan['appearances']:
            npc = appearance['npcId']
            donor = appearance['sourceImageId']
            private = appearance['privateImageId']
            cloth = appearance['privateCloth']
            require(0 < private < 256 and len(str(private)) == len(str(donor)) and private != 86 and
                    private not in private_ids and private not in role_pins and cloth not in private_cloth_ids,
                    'Private NPC role or cloth identifier is not unique and available')
            private_ids.add(private)
            private_cloth_ids.add(cloth)
            private_role = role_path(private)
            require(private_role not in occupied and private_role.replace('.ini', '.cfg') not in occupied,
                    f'Private NPC role already exists: {private}')
            old_path = role_path(donor)
            require(old_path in loose and old_path not in stock_rows, f'Original NPC has an ambiguous role: {donor}')
            original = archive.read(loose[old_path])
            require(digest(original) == role_pins[donor]['iniSha256'], 'Original role differs from the fixed catalog')
            source_banks = role_pins[donor]['presentRecipeResources']
            match = ROLE_PATTERN.search(source_banks[0])
            require(match is not None, 'Expected existing NPC cloth donor')
            role, original_recipes, new_recipes = donor_configuration(original, int(match[1]), cloth)
            roles[private_role] = role
            require(all(path not in occupied and path not in banks for path in new_recipes.values()),
                    'Private NPC cloth paths collide with a registered object')
            require({original_recipes[action] for action in appearance['frames']} == set(source_banks),
                    'Private NPC does not include all existing donor actions')
            for action, entry in appearance['frames'].items():
                source = original_recipes[action]
                destination = new_recipes[action]
                art = appearance_file(entry['file'], entry['sha256'])
                old = IO['codec'].reader.unpack_resource(stock_pkg, stock_rows[source])[0]
                before_meta, before_frames = metadata(old)
                require(digest(old) == resource_pins[source] and old != art and (before_meta, before_frames) == metadata(art),
                        f'NPC artwork does not preserve its native frame container: {destination}')
                entries = entry['frames']
                parsed, _ = IO['codec'].inspect_native(art, metadata_only=True)
                active = {frame['index']: frame for frame in parsed['frames'] if not frame['empty']}
                require(len(entries) == len(active) and {record['index'] for record in entries} == active.keys(),
                        f'NPC artwork previews omit a live draw position: {destination}')
                for record in entries:
                    match_preview(art, active[record['index']], record)
                banks[destination] = art
                asset_rows.append({'nativePath': destination, 'sourceNativePath': source, 'sourceSha256': digest(old),
                                   'installedSha256': digest(art), 'sourcePacked': True, 'sourceLoose': False,
                                   'sourcePositions': len(entries), 'originalDeclaredPositions': len(before_frames),
                                   'nonemptyPositions': len(active), 'containerNormalization': None})
            current = {int(map_id): count for map_id, count in appearance['maps'].items()}
            require(current == {map_id: count for (map_id, entity, role), count in placements.items()
                                if (entity, role) == (npc, donor)}, 'Appearance map coverage differs from original bindings')
            for map_id, count in current.items():
                conversions[map_id].append({'npcId': npc, 'sourceImageId': donor, 'privateImageId': private, 'count': count})
        maps = {}
        base_maps = {}
        for map_id, edits in conversions.items():
            name = map_path(map_id)
            require(name in loose and name not in stock_rows, f'Battlefield {map_id} is not a unique loose file')
            base_maps[name] = archive.read(loose[name])
            pin = map_pins[map_id]
            require(digest(base_maps[name]) == pin['sourceSha256'], f'Original battlefield file differs: {name}')
            maps[name] = change_map(base_maps[name], pin['declaredBytes'], edits)
    require(banks and maps and roles, 'There is no native NPC appearance to install')
    return banks, roles, base_maps, maps, asset_rows


def match_preview(art, slot, record):
    from io import BytesIO
    from PIL import Image

    decoded = IO['decode_replacement_frame'](art, slot)
    with Image.open(BytesIO(appearance_file(record['file'], record['sha256']))) as image:
        require((image.mode, image.size, image.tobytes()) == (decoded.mode, decoded.size, decoded.tobytes()),
                f'Native NPC preview does not match the encoded pixels: {record["file"]}')


def append_banks(package, index, banks):
    entries, known = index_entries(index, package)
    require(not banks.keys() & known.keys(), 'A private NPC bank is already registered')
    data, table = bytearray(package), bytearray(index)
    for name, image in banks.items():
        encoded = name.replace('/', '\\').encode('ascii')
        compressed = zlib.compress(image, level=9)
        table.extend(struct.pack('<H', len(encoded)) + encoded +
                     struct.pack('<4I', 0, len(data), len(image), len(compressed)))
        data.extend(compressed)
    struct.pack_into('<I', table, 4, len(entries) + len(banks))
    struct.pack_into('<I', table, 12, len(table) - 16)
    updated, updated_paths = index_entries(table, data)
    require(updated[:len(entries)] == entries and data.startswith(package) and
            updated_paths.keys() - known.keys() == banks.keys(), 'Unrelated native object index entries changed')
    return bytes(data), bytes(table)


def verify_installed(client, appearance_manifest, package, index, complete_appearances=None, jar_active=False):
    banks, roles, originals, maps, rows = load(appearance_manifest)
    if complete_appearances is not None:
        maps = compose_maps(with_jar_binding(originals, jar_active), map_edits(complete_appearances))
    _, packed = index_entries(index, package)
    require(not (roles.keys() | maps.keys() | {name.replace('.ini', '.cfg') for name in roles}) & packed.keys(),
            'A packed entry shadows a private NPC role or battlefield')
    require(all(read(IO['child'](client, name)) == image for name, image in (roles | maps).items()),
            'Readback differs for a private NPC role or battlefield')
    require(not any(IO['child'](client, name.replace('.ini', '.cfg')).exists() for name in roles),
            'A CFG file shadows a private NPC role')
    for name, image in banks.items():
        require(name in packed and not IO['child'](client, name).exists() and
                IO['codec'].reader.unpack_resource(package, packed[name])[0] == image,
                f'Native NPC image readback differs: {name}')
    return rows, set(banks)


def operate(client, appearance_manifest, action, baseline=None, backups=BACKUPS):
    client = bounded(client, client.absolute().anchor)
    banks, roles, base_maps, _, _ = load(appearance_manifest)
    supplied_appearances = json.loads(appearance_manifest.read_bytes())['appearances']
    prior_appearances = baseline.get('mappedAdventureAppearances', []) if baseline else None
    jar_active = any(row['manifest']['file'] == JAR_MANIFEST for row in baseline.get('batches', [])) if baseline else None
    require(digest(IO['child'](client, 'Client.exe').read_bytes()) == EXE_SHA, 'Native client is not the pinned release')
    targets = (PKG, IDX, *roles, *base_maps)
    paths = {name: IO['child'](client, name) for name in targets}
    plan_id = digest(appearance_manifest.read_bytes())[:16]
    backup = bounded(backups / digest(str(client).casefold().encode())[:16] / plan_id, backups.absolute().anchor)
    journal = bounded(backup / 'journal.json', backup)
    lock = SUPPORT['operation_lock'](backup) if action != 'verify' else nullcontext()
    with lock:
        current = {name: read(path) for name, path in paths.items()}
        current_sha = hashes(current)
        receipt = json.loads(journal.read_bytes()) if journal.exists() else None
        if receipt is not None:
            recorded = receipt.get('priorAppearances', [])
            require(prior_appearances is None or prior_appearances == recorded, 'A different set of prior NPC appearances was supplied')
            prior_appearances = recorded
            recorded_jar = receipt.get('jarActive', False)
            if BINDING['MAP'] in base_maps:
                require(jar_active is None or jar_active == recorded_jar, 'Existing Terracotta Jar binding flags differ')
            jar_active = recorded_jar
        complete_appearances = [*(prior_appearances or []), *supplied_appearances]
        base_maps = with_jar_binding(base_maps, jar_active)
        expected_before = compose_maps(base_maps, map_edits(prior_appearances or []))
        maps = compose_maps(base_maps, map_edits(complete_appearances))
        if action == 'verify' or (action == 'apply' and journal.exists()):
            if action == 'verify' or current_sha == receipt['after']:
                rows, _ = verify_installed(client, appearance_manifest, current[PKG], current[IDX], complete_appearances, jar_active)
                return result(rows, False)
        if action == 'restore' or journal.exists():
            original = {name: None if name in roles else (backup / name).read_bytes() for name in targets}
            require(hashes(original) == receipt['before'], 'NPC appearance restore inputs differ')
            if action == 'restore':
                require(current_sha in (receipt['before'], receipt['after']), 'A newer native appearance prevents restoration')
                write_exact(paths, current_sha, original, tuple(reversed(targets)))
                return result([], current_sha != receipt['before'])
            require(current_sha == receipt['before'], 'A different native appearance revision is installed')
        else:
            original = current
            require(baseline and baseline['clientExeSha256'] == EXE_SHA and
                    current_sha[PKG] == baseline['installedPackageSha256'] and current_sha[IDX] == baseline['installedIndexSha256'],
                    'The first install needs a verified baseline for the native package and index')
        require(all(original[name] == payload for name, payload in expected_before.items()) and
                all(original[name] is None and not IO['child'](client, name.replace('.ini', '.cfg')).exists() for name in roles) and
                not any(IO['child'](client, name).exists() for name in banks), 'An unexpected file shadows the authored NPC scope')
        packed, indexed = append_banks(original[PKG], original[IDX], banks)
        desired = {PKG: packed, IDX: indexed, **roles, **maps}
        before, after = hashes(original), hashes(desired)
        if not journal.exists():
            for name in targets:
                if original[name] is not None:
                    atomic(bounded(backup / name, backup), original[name])
            atomic(journal, (json.dumps({'before': before, 'after': after, 'priorAppearances': prior_appearances or [],
                                        'jarActive': bool(jar_active)},
                                        indent=2) + '\n').encode())
        else:
            require(receipt['after'] == after, 'NPC appearance plan differs from the restore journal')
        try:
            require(write_exact(paths, current_sha, desired, targets) == after, 'NPC appearance installation readback differs')
            rows, _ = verify_installed(client, appearance_manifest, packed, indexed, complete_appearances, jar_active)
        except (OSError, ValueError):
            partial = snapshot(paths)
            if all(partial[name] in (before[name], after[name]) for name in targets):
                write_exact(paths, partial, original, tuple(reversed(targets)))
            raise
        return result(rows, True)


def result(rows, changed):
    return {'nativeResources': len(rows), 'nonemptyPositions': sum(row['nonemptyPositions'] for row in rows),
            'changed': changed, 'nativeRuntimeVerified': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--client-root', type=Path, required=True)
    parser.add_argument('--manifest', type=Path, required=True)
    parser.add_argument('--baseline', type=Path)
    parser.add_argument('--backup-directory', type=Path, default=BACKUPS)
    commands = parser.add_mutually_exclusive_group()
    commands.add_argument('--apply', action='store_true')
    commands.add_argument('--restore', action='store_true')
    args = parser.parse_args()
    action = 'apply' if args.apply else 'restore' if args.restore else 'verify'
    baseline = json.loads(args.baseline.read_bytes()) if args.baseline else None
    print(json.dumps(operate(args.client_root, args.manifest, action, baseline, args.backup_directory), indent=2))


if __name__ == '__main__':
    main()
