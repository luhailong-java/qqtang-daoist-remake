"""Read back installed native art batches without starting any client program."""
import argparse
from datetime import date
from functools import partial
import hashlib
import importlib.util
import json
from pathlib import Path
import runpy
import zipfile

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('installer', ROOT/'scripts/install-native-ui.py')
installer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(installer)
ROLE15 = ROOT/'assets/native-client-characters/player-pilot-v1/classics-lin-native-locomotion-v1'
JAR = ROOT/'assets/creatures/spring-native-jar-map-binding-v1'
RHINO_PORTRAIT = ROOT/'assets/native-client-ui/spring-cloudhorn-rhino-boss-portrait-v1'
RHINO_PORTRAIT_PATH = 'object/ui/room/char/icon_85.img'
PACKED_MODEL_100 = ('object/pet/pet100_stand.img', 'object/pet/pet100_walk.img')


def sha(data):
    return hashlib.sha256(data).hexdigest()


def record(path):
    return {'file':path.relative_to(ROOT).as_posix(),'sha256':sha(path.read_bytes())}


def packed_model_100(client, package, by_path, source_package, old_entries):
    original_entries = {entry['path'].replace('\\', '/').lower(): entry for entry in old_entries}
    if all(by_path.get(path) == original_entries.get(path) for path in PACKED_MODEL_100):
        return {}
    model = runpy.run_path(str(ROOT/'scripts/install-native-pet100-packed.py'))
    assets = model['artwork'](model['DEFAULT_MANIFEST'])
    loose = model['loose_guard'](client)
    results = []
    for path in PACKED_MODEL_100:
        bank, original = assets[path]
        before, _ = installer.codec.reader.unpack_resource(source_package, original_entries[path])
        actual, _ = installer.codec.reader.unpack_resource(package, by_path[path])
        if sha(before) != original['sha256'] or actual != bank:
            raise ValueError(f'Unexpected packed Model 100 art in {path}')
        results.append({'nativePath': path, 'sourceSha256': sha(before), 'installedSha256': sha(actual),
                        'looseRabbitSha256': loose[path], 'nonemptyPositions': original['frameCount']})
    return {'contract': record(model['DEFAULT_MANIFEST']), 'resources': results}


def active_portrait_refinement(package, by_path):
    manifest_path = RHINO_PORTRAIT/'manifest.json'
    if not manifest_path.is_file() or RHINO_PORTRAIT_PATH not in by_path:
        return None
    manifest = json.loads(manifest_path.read_bytes())
    entry, = manifest['items']
    if (manifest['mapId'], manifest['npcId'], manifest['imageId'], entry['nativePath']) != (1606,30014,85,RHINO_PORTRAIT_PATH):
        raise ValueError('Unexpected native boss portrait refinement')
    installed,_ = installer.codec.reader.unpack_resource(package,by_path[RHINO_PORTRAIT_PATH])
    return entry if sha(installed) == entry['sha256'] else None


def declared_replacements(refinement_paths):
    replacements = {}
    for path in refinement_paths:
        for item in json.loads(path.read_bytes())['items']:
            key = item['nativePath'].casefold()
            if (key in replacements or not item['sourcePacked'] or item['sourceLoose']
                    or not key.startswith('object/cloth/') or not key.endswith('_m.img')):
                raise ValueError(f'Unexpected native cloth refinement at {key}')
            replacements[key] = item
    return replacements


def declared_loose_replacements(manifests):
    replacements = {}
    for path, manifest in manifests.items():
        if 'replacesLoose' not in manifest:
            continue
        selected = {item['nativePath']: item for item in manifest.get('items', ())}
        for native_path, ancestor_ref in manifest['replacesLoose'].items():
            key = native_path.casefold()
            ancestor = (ROOT / ancestor_ref['file']).resolve()
            if key in replacements or ancestor == path or ancestor not in manifests or record(ancestor) != ancestor_ref:
                raise ValueError(f'Invalid loose refinement ancestor at {native_path}')
            before, = [item for item in manifests[ancestor]['items'] if item['nativePath'] == native_path]
            after = selected[native_path]
            if (not key.startswith('object/cladorn/') or not key.endswith('.img') or
                    any(item['sourcePacked'] or not item['sourceLoose'] for item in (before, after)) or
                    before['sha256'] != after['sourceSha256']):
                raise ValueError(f'Loose refinement does not match its exact installed ancestor at {native_path}')
            replacements[key] = (ancestor, path)
    return replacements


def verify(client, manifest_paths, verified_on=None, *, refinement_paths=()):
    package = installer.child(client,'data/object.pkg').read_bytes()
    index = installer.child(client,'data/object.idx').read_bytes()
    entries = installer.codec.reader.parse_index(index,len(package))['entries']
    by_path = {e['path'].replace('\\','/').lower():e for e in entries}
    portrait = active_portrait_refinement(package, by_path)
    portrait_transaction = RHINO_PORTRAIT/'rhino-portrait-live-overlay-v1/manifest.json'
    seen, batches, resources, patched = set(), [], [], set()
    role_manifest = ROLE15/'manifest.json'
    jar_manifest = JAR/'manifest.json'
    explicitly_requested = set()
    mapped_appearances = []
    superseded = set()
    replacements = declared_replacements(refinement_paths)
    paths = [path.resolve() for path in [*manifest_paths, *refinement_paths]]
    if len(paths) != len(set(paths)):
        raise ValueError('Duplicate native art manifest')
    manifests = {path: json.loads(path.read_bytes()) for path in paths}
    loose_replacements = declared_loose_replacements(manifests)
    refinement_paths = tuple(path.resolve() for path in refinement_paths)
    for path, manifest in manifests.items():
        if path.resolve() == portrait_transaction:
            if portrait is None:
                raise ValueError('Expected original boss portrait is absent')
            continue
        if path.resolve() in (role_manifest, jar_manifest):
            explicitly_requested.add(path.resolve())
            continue
        if manifest.get('nativeAdventureAppearanceVersion') == 1:
            mapped_appearances.append((path, manifest['appearances']))
            continue
        contract_path = ROOT/manifest['sourceContract']['file']
        if record(contract_path) != manifest['sourceContract']:
            raise ValueError('Source contract differs')
        contract = json.loads(contract_path.read_bytes())
        sources = {e['nativePath']:e for e in contract['items']}
        native_count, count, declared_count, nonempty_count = 0, 0, 0, 0
        for item in manifest['items']:
            key = item['nativePath'].lower()
            if key in loose_replacements:
                ancestor, replacement = loose_replacements[key]
                if path == ancestor:
                    continue
                if path != replacement:
                    raise ValueError(f'Unexpected loose art ancestor at {key}')
            if portrait is not None and key == RHINO_PORTRAIT_PATH:
                if item['sha256'] != portrait['activeBeforeSha256'] or item['sourceSha256'] != portrait['sourceSha256']:
                    raise ValueError('The prior installed boss portrait contract differs')
                item = {**item, **{name:portrait[name] for name in ('file','sha256','frames')}}
            if path not in refinement_paths and key in replacements:
                refinement = replacements[key]
                if (key in superseded or not item['sourcePacked'] or item['sourceLoose']
                        or refinement['sourceSha256'] != item['sha256']
                        or refinement['pristineStockSha256'] != item['sourceSha256']):
                    raise ValueError(f'Cloth refinement does not match its exact installed ancestor at {key}')
                superseded.add(key)
                continue
            if path in refinement_paths and key not in superseded:
                raise ValueError(f'Cloth refinement lacks its verified ancestor at {key}')
            if key in seen:
                raise ValueError('Two active batches target the same native art')
            seen.add(key)
            expected = installer.native_replacement(item,sources[item['nativePath']])
            metadata,_ = installer.inspect_replacement(item, sources[item['nativePath']], expected)
            previews = {e['index']:e for e in item['frames']}
            if len(previews) != len(item['frames']):
                raise ValueError('Duplicate native preview position')
            expected_indices = {frame['index'] for frame in metadata['frames'] if not frame['empty']}
            if {index for index, frame in previews.items() if not frame.get('empty',False)} != expected_indices:
                raise ValueError('Native previews must cover every nonempty source position')
            nonempty = 0
            for frame in metadata['frames']:
                if frame['empty']:
                    continue
                image = installer.decode_replacement_frame(expected,frame)
                preview = previews[frame['index']]
                preview_path = ROOT/preview['file']
                if record(preview_path) != {'file':preview['file'],'sha256':preview['sha256']}:
                    raise ValueError('Native preview bytes differ')
                with Image.open(preview_path) as png:
                    if (png.mode,png.size,png.tobytes()) != (image.mode,image.size,image.tobytes()):
                        raise ValueError('Native preview differs from the installed encoded pixels')
                nonempty += 1
            loose = installer.child(client,item['nativePath'])
            if item['sourceLoose']:
                if loose.read_bytes() != expected:
                    raise ValueError(f'Installed loose art differs: {item["nativePath"]}')
                if sibling := item.get('legacyPetSibling'):
                    if sha(installer.child(client,sibling['nativePath']).read_bytes()) != sibling['sha256']:
                        raise ValueError(f'Installed adult pet bank differs: {sibling["nativePath"]}')
            elif loose.exists():
                raise ValueError('An unexpected loose file may shadow packed art')
            if item['sourcePacked']:
                actual,_ = installer.codec.reader.unpack_resource(package,by_path[key])
                if actual != expected:
                    raise ValueError(f'Installed packed art differs: {item["nativePath"]}')
                patched.add(key)
            native_count += 1
            count += len(item['frames'])
            declared_count += len(metadata['frames'])
            nonempty_count += nonempty
            resources.append({'nativePath':item['nativePath'],'sourceSha256':item['sourceSha256'],
                              'installedSha256':sha(expected),'sourcePacked':item['sourcePacked'],
                              'sourceLoose':item['sourceLoose'],'sourcePositions':len(item['frames']),
                              'originalDeclaredPositions':len(metadata['frames']),
                              'nonemptyPositions':nonempty,
                              'containerNormalization':item.get('containerNormalization')})
        batches.append({'manifest':record(path),'nativeResources':native_count,'sourcePositions':count,
                        'originalDeclaredPositions':declared_count,'nonemptyPositions':nonempty_count})
    # The package baseline is inert source data; unchanged entries must remain exact.
    source_package = (ROOT/'.artifacts/reference-inputs/object.pkg').read_bytes()
    source_index = (ROOT/'.artifacts/reference-inputs/object.idx').read_bytes()
    old_entries = installer.codec.reader.parse_index(source_index,len(source_package))['entries']
    alternate = packed_model_100(client, package, by_path, source_package, old_entries)
    if alternate:
        patched.update(row['nativePath'] for row in alternate['resources'])
    added = set()
    appended = entries[len(old_entries):]
    appended_paths = {entry['path'].replace('\\','/').lower() for entry in appended}
    extra_batches = []
    role_config = installer.child(client, 'object/player/player15.cfg')
    if role_manifest in explicitly_requested or any('11501_' in path for path in appended_paths):
        if not role_config.is_file():
            raise ValueError('Indexed Role15 banks require their exact loose config')
        verify_role = runpy.run_path(str(ROLE15/'install.py'))['verify_installed']
        extra_batches.append((role_manifest, verify_role))
    jar_active = jar_manifest in explicitly_requested or any(path.startswith('object/cloth/cloth28601_') for path in appended_paths)
    all_appearances = [row for _, group in mapped_appearances for row in group]
    appearance_module = runpy.run_path(str(ROOT/'scripts/native-adventure-appearance.py')) if mapped_appearances else None
    if jar_active:
        verify_jar = runpy.run_path(str(JAR/'install.py'))['installed_images']
        if appearance_module:
            verify_jar = partial(verify_jar, expected_map_sha=appearance_module['jar_map_hash'](all_appearances))
        extra_batches.append((jar_manifest, verify_jar))
    if appearance_module:
        verify_mapped = appearance_module['verify_installed']
        def mapped_verifier(manifest_path, client, package, index, _source_package, _source_index):
            return verify_mapped(client, manifest_path, package, index, all_appearances, jar_active)
        for path, _ in mapped_appearances:
            extra_batches.append((path, partial(mapped_verifier, path)))
    for extension_manifest, verify_extension in extra_batches:
        role_rows, extension_paths = verify_extension(client, package, index, source_package, source_index)
        added.update(extension_paths)
        role_keys = {row['nativePath'] for row in role_rows}
        if role_keys & seen:
            raise ValueError('Two active batches target the same native role art')
        seen.update(role_keys)
        resources.extend(role_rows)
        patched.update(role_keys)
        batches.append({'manifest':record(extension_manifest),'nativeResources':len(role_rows),
                        'sourcePositions':sum(row['sourcePositions'] for row in role_rows),
                        'originalDeclaredPositions':sum(row['originalDeclaredPositions'] for row in role_rows),
                        'nonemptyPositions':sum(row['nonemptyPositions'] for row in role_rows)})
    if (not package.startswith(source_package) or len(entries) != len(old_entries) + len(added)
            or appended_paths != added):
        raise ValueError('Original package prefix or registered index tail changed')
    for before,after in zip(old_entries,entries[:len(old_entries)],strict=True):
        before_path = before['path'].replace('\\','/').lower()
        if before['path'] != after['path'] or (before_path not in patched and before != after):
            raise ValueError('Unrelated package entry differs')
    with zipfile.ZipFile(ROOT/'.artifacts/reference-inputs/QQTang-Local-v1.3.4.zip') as archive:
        original_exe = archive.read('QQTang-Local/runtime/client-patched/Client.exe')
    executable = installer.child(client,'Client.exe').read_bytes()
    if executable != original_exe:
        raise ValueError('Client.exe differs from the supplied baseline')
    if portrait is not None and RHINO_PORTRAIT_PATH not in seen:
        raise ValueError('Boss portrait refinement lacks its verified ancestor')
    refinements = [record(RHINO_PORTRAIT/'manifest.json')] if portrait is not None else []
    if refinement_paths:
        refinements.extend(record(path) for path in refinement_paths)
    return {'schemaVersion':1,'verifiedOn':verified_on or date.today().isoformat(),'clientRootAlias':'QQTang-Local/runtime/client-patched',
            'verification':'Static file readback, native image decode and source index comparison; no client executed',
            'batches':batches,'nativeResources':len(resources),
            'sourcePositions':sum(e['sourcePositions'] for e in resources),
            'sourcePositionsMeaning':'Records listed in manifests, which can include empty records; use nonemptyPositions for decoded image coverage.',
            'originalDeclaredPositions':sum(e['originalDeclaredPositions'] for e in resources),
            'nonemptyPositions':sum(e['nonemptyPositions'] for e in resources),
            'packedResources':len(patched),'looseResources':sum(e['sourceLoose'] for e in resources),
            'packedAlternateArt':alternate,
            'unchangedPackedResources':len(entries)-len(patched),'originalPackagePrefixPreserved':True,
            'installedPackageSha256':sha(package),'installedIndexSha256':sha(index),
            'clientExeSha256':sha(executable),'clientExeUnchanged':True,
            'nativeRuntimeVerified':False,'userVisualAccepted':False,'resources':resources,
            'activeRefinements':refinements,
            'clothRefinementManifests':[record(path) for path in refinement_paths],
            'mappedAdventureAppearances':[
                {key: row[key] for key in ('npcId', 'sourceImageId', 'privateImageId', 'maps')}
                for _, entries in mapped_appearances for row in entries]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--client-root',type=Path,required=True)
    parser.add_argument('--manifest',type=Path,action='append',required=True)
    parser.add_argument('--cloth-refinement',type=Path,action='append',default=[])
    parser.add_argument('--output',type=Path)
    parser.add_argument('--verified-on', type=date.fromisoformat, default=date.today(), help='Receipt date (YYYY-MM-DD)')
    args = parser.parse_args()
    result = verify(args.client_root.resolve(strict=True),[p.resolve(strict=True) for p in args.manifest],
                    args.verified_on.isoformat(),
                    refinement_paths=[p.resolve(strict=True) for p in args.cloth_refinement])
    if args.output:
        args.output.write_bytes((json.dumps(result,ensure_ascii=False,indent=2)+'\n').encode())
    print(json.dumps({k:v for k,v in result.items() if k not in ('resources','batches')},ensure_ascii=False))


if __name__ == '__main__':
    main()
