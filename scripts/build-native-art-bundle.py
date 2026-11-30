"""Compose selected native art manifests into one reversible package/loose-file batch."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT/'assets/native-client-bundle/review-v1'
CLASSIC_GROUP = 'classics-ui'
CLASSIC_MANIFEST = 'assets/native-client-ui/classics-character-portraits-v1/manifest.json'
CLASSIC_SELECTION = HERE/'classics-ui-selection-20261129.json'
JADE_SKIN = 'assets/ui/jade-parchment-v1/manifest.json'
SPRING_SKIN = 'assets/ui/spring-festival-v1/manifest.json'
OWN_UI_OVERRIDES = {
    CLASSIC_GROUP: {'manifest':CLASSIC_MANIFEST,'selection':CLASSIC_SELECTION,'sourceRows':'resources','resources':92},
    'classics-promotions': {'manifest':'assets/native-client-ui/classics-promotions-v1/manifest.json',
        'selection':HERE/'classics-promotions-selection-20261130.json','sourceRows':'items','resources':15},
    'classics-task': {'manifest':'assets/native-client-ui/classics-task-portraits-v1/manifest.json',
        'selection':HERE/'classics-task-selection-20261130.json','sourceRows':'items','resources':3},
    'spring-entry': {'manifest':'assets/native-client-ui/spring-festival-entry-v1/manifest.json',
        'selection':HERE/'spring-entry-selection-20261130.json','sourceRows':'items',
        'resources':1,'skinManifest':SPRING_SKIN},
    'spring-server-picker': {'manifest':'assets/native-client-ui/spring-festival-server-picker-v1/manifest.json',
        'selection':HERE/'spring-server-picker-selection-20261130.json','sourceRows':'items',
        'resources':1,'skinManifest':SPRING_SKIN},
    'spring-room-shop': {'manifest':'assets/native-client-ui/spring-festival-room-shop-v1/manifest.json',
        'selection':HERE/'spring-room-shop-selection-20261130.json','sourceRows':'items','resources':2,
        'previousGroup':'jade-core','skinManifest':'assets/native-client-ui/spring-festival-room-shop-v1/reference-inputs.json'},
    'spring-dialog': {'manifest':'assets/native-client-ui/spring-festival-dialog-v1/manifest.json',
        'selection':HERE/'spring-dialog-selection-20261130.json','sourceRows':'items','resources':1,
        'skinManifest':'assets/ui/spring-festival-v3/forms/manifest.json'},
}


def jade_ui_policy(part, resources):
    return {'manifest':f'assets/native-client-ui/jade-parchment-{part}-v1/manifest.json',
            'selection':HERE/f'jade-{part}-selection-20261130.json',
            'sourceRows':'items','resources':resources,'skinManifest':JADE_SKIN}


for jade_part, jade_count in (('login', 4), ('core', 2), ('lobby', 2)):
    OWN_UI_OVERRIDES[f'jade-{jade_part}'] = jade_ui_policy(jade_part, jade_count)


INPUTS = (
    ('ui','assets/native-client-ui/login-v1/manifest.json'),
    (CLASSIC_GROUP,CLASSIC_MANIFEST),
    ('classics-promotions','assets/native-client-ui/classics-promotions-v1/manifest.json'),
    ('classics-task','assets/native-client-ui/classics-task-portraits-v1/manifest.json'),
    ('jade-login', OWN_UI_OVERRIDES['jade-login']['manifest']),
    ('jade-core', OWN_UI_OVERRIDES['jade-core']['manifest']),
    ('jade-lobby', OWN_UI_OVERRIDES['jade-lobby']['manifest']),
    ('spring-entry', OWN_UI_OVERRIDES['spring-entry']['manifest']),
    ('spring-server-picker', OWN_UI_OVERRIDES['spring-server-picker']['manifest']),
    ('spring-room-shop', OWN_UI_OVERRIDES['spring-room-shop']['manifest']),
    ('spring-dialog', OWN_UI_OVERRIDES['spring-dialog']['manifest']),
    ('inventory','assets/native-client-ui/inventory-v1/manifest.json'),
    ('inventory-phases','assets/native-client-ui/inventory-phases-v1/manifest.json'),
    ('extra-icons','assets/native-client-ui/extra-icons-v1/manifest.json'),
    ('mouth-extra','assets/native-client-ui/mouth-extra-v1/manifest.json'),
    ('npack-extra','assets/native-client-ui/npack-extra-v1/manifest.json'),
    ('fpack-extra','assets/native-client-ui/fpack-extra-v1/manifest.json'),
    ('cap-extra','assets/native-client-ui/cap-extra-v1/manifest.json'),
    ('frame-extra','assets/native-client-ui/frame-extra-v1/manifest.json'),
    ('bg-extra','assets/native-client-ui/bg-extra-v1/manifest.json'),
    ('cladorn-extra','assets/native-client-ui/cladorn-extra-v1/manifest.json'),
    ('bomb-extra','assets/native-client-ui/bomb-extra-v1/manifest.json'),
    ('item-extra','assets/native-client-ui/item-extra-v1/manifest.json'),
    ('entrance-trail-extra','assets/native-client-ui/entrance-trail-extra-v1/manifest.json'),
    ('profile-extra','assets/native-client-ui/profile-extra-v1/manifest.json'),
    ('launcher-icon','assets/native-client-ui/launcher-icon-v1/manifest.json'),
    ('emotion-symbols','assets/native-client-ui/emotion-symbols-v1/manifest.json'),
    ('emotion-static','assets/native-client-ui/emotion-static-v1/manifest.json'),
    ('emotion-props-motion','assets/native-client-ui/emotion-props-motion-v1/manifest.json'),
    ('emotion-actors','assets/native-client-ui/emotion-actors-v1/manifest.json'),
    ('emotion-round','assets/native-client-ui/emotion-round-v1/manifest.json'),
    ('emotion-pink','assets/native-client-ui/emotion-pink-v1/manifest.json'),
    ('emotion-gold','assets/native-client-ui/emotion-gold-v1/manifest.json'),
    ('head-world','assets/native-client-heads/world-v1/manifest.json'),
    ('head-world-extra','assets/native-client-heads/world-extra-v1/manifest.json'),
    ('effects-world','assets/native-client-effects/world-v1/manifest.json'),
    ('flames-own','assets/native-client-effects/flames-own-v1/manifest.json'),
    ('world-ready','assets/native-client-world/ready-v1/manifest.json'),
)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def path_for(filename):
    path = (ROOT/filename).resolve(strict=True)
    if not path.is_relative_to(ROOT):
        raise ValueError('Bundle input escapes project')
    return path


def record(path):
    return {'file':path.relative_to(ROOT).as_posix(),'sha256':sha(path.read_bytes())}


def checked(entry):
    path = path_for(entry['file'])
    if sha(path.read_bytes()) != entry['sha256']:
        raise ValueError(f'Bundle input changed: {path}')
    return path


def write_json(path,data,check):
    if check:
        if json.loads(path.read_bytes()) != data:
            raise ValueError(f'Bundle replay differs: {path}')
    else:
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_bytes((json.dumps(data,ensure_ascii=False,indent=2)+'\n').encode())


def validate_classic_override(selection, previous, replacement, previous_group):
    """Only a reviewed exact old/new own-art pair may replace an occupied path."""
    expected = {'nativePath':replacement['nativePath'],'sourceSha256':replacement['sourceSha256'],
                'previousOwnerGroup':'ui','previousFile':previous['file'],'previousSha256':previous['sha256'],
                'replacementFile':replacement['file'],'replacementSha256':replacement['sha256'],
                'sourceRoleId':replacement['sourceRoleId'],'identityId':replacement['identityId']}
    if (selection != expected or previous_group != 'ui'
            or previous['sourceSha256'] != replacement['sourceSha256']
            or replacement.get('supersededFile') != previous['file']
            or replacement.get('supersededSha256') != previous['sha256']
            or not replacement['file'].startswith('assets/native-client-ui/classics-character-portraits-v1/patch/')):
        raise ValueError('Classic UI replacement was not selected as this exact old/new pair')


def validate_authored_ui_override(kind, selection, previous, replacement, previous_group):
    if kind == CLASSIC_GROUP:
        return validate_classic_override(selection,previous,replacement,previous_group)
    metadata = {'classics-promotions':('authoredHeroIdentity','purpose'),
                'classics-task':('authoredHeroIdentities','purpose')}
    policy = OWN_UI_OVERRIDES.get(kind)
    if policy and policy.get('skinManifest'):
        metadata[kind] = ('purpose',)
    if kind not in metadata or 'sourceRoleId' in replacement:
        raise ValueError('Unknown authored UI replacement kind or false source RoleID binding')
    previous_owner = policy.get('previousGroup','ui')
    expected = {'nativePath':replacement['nativePath'],'sourceSha256':replacement['sourceSha256'],
                'previousOwnerGroup':previous_owner,'previousFile':previous['file'],'previousSha256':previous['sha256'],
                'replacementFile':replacement['file'],'replacementSha256':replacement['sha256'],
                **{key:replacement[key]for key in metadata[kind]}}
    prefix = str(Path(OWN_UI_OVERRIDES[kind]['manifest']).parent.as_posix())+'/patch/'
    if (selection != expected or previous_group != previous_owner
            or previous['sourceSha256'] != replacement['sourceSha256']
            or replacement.get('supersededFile') != previous['file']
            or replacement.get('supersededSha256') != previous['sha256']
            or not replacement['file'].startswith(prefix)):
        raise ValueError('Authored UI replacement is not the exact selected old/new pair')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--maps-manifest',type=Path,
                        default=Path('assets/native-client-maps/selected-v1/manifest.json'),
                        help='Map candidates; include only their defaultInstallNativePaths subset')
    parser.add_argument('--check',action='store_true')
    args = parser.parse_args()
    inputs = list(INPUTS)
    if args.maps_manifest:
        inputs.append(('maps',args.maps_manifest.as_posix()))
    items, sources, manifests, contracts, groups, owners = {}, {}, [], [], [], {}
    override_records = []
    override_selections = []
    baseline = None
    source_archive = None
    for group,filename in inputs:
        manifest_path = path_for(filename)
        manifest = json.loads(manifest_path.read_bytes())
        contract_path = checked(manifest['sourceContract'])
        contract = json.loads(contract_path.read_bytes())
        if group == 'ui':
            baseline = {key:contract[key] for key in ('sourcePackage','sourceIndex')}
            for entry in baseline.values():
                checked(entry)
            source_archive = contract['sourceArchiveSha256']
        if contract.get('sourceArchiveSha256') != source_archive:
            raise ValueError('Native inputs use different source archives')
        for key in ('sourcePackage','sourceIndex'):
            if key in contract and contract[key]['sha256'] != baseline[key]['sha256']:
                raise ValueError('Native package baselines disagree')
        policy = OWN_UI_OVERRIDES.get(group)
        original_rows = contract[policy['sourceRows']] if policy else contract['items']
        originals = {e['nativePath'].casefold():e for e in original_rows}
        overrides = None
        if policy:
            explicit = json.loads(policy['selection'].read_bytes())
            previous_group = policy.get('previousGroup','ui')
            previous_manifest = next((entry['manifest'] for entry in groups if entry['group']==previous_group), None)
            if (filename != policy['manifest'] or explicit['previousManifest'] != previous_manifest
                    or explicit['replacementManifest'] != record(manifest_path)
                    or explicit['replacementSourceContract'] != record(contract_path)):
                raise ValueError('Authored UI selection is bound to another input snapshot')
            if policy.get('skinManifest'):
                skin = checked(explicit['ownSkin'])
                if skin != ROOT/policy['skinManifest']:
                    raise ValueError('Authored UI selection is not bound to its original skin')
            else:
                checked(explicit['classicRoster'])
            overrides = {e['nativePath'].casefold():e for e in explicit['items']}
            if (len(overrides) != len(explicit['items']) or explicit['resources'] != len(overrides)
                    or len(overrides) != policy['resources']
                    or set(overrides) != {e['nativePath'].casefold() for e in manifest['items']}):
                raise ValueError('Authored UI selection differs from exact replacement paths')
            override_selections.append({'group':group,'selection':record(policy['selection'])})
        selection = None
        if group == 'maps':
            selection = {name.casefold() for name in manifest['defaultInstallNativePaths']}
            if not selection or len(selection) != len(manifest['defaultInstallNativePaths']):
                raise ValueError('Empty or duplicate default map selection')
        selected = []
        for item in manifest['items']:
            key = item['nativePath'].casefold()
            if selection is not None and key not in selection:
                continue
            if item['sourceSha256'] != originals[key]['sourceSha256']:
                raise ValueError('Native item source differs from its contract')
            checked(item)
            for frame in item['frames']:
                if not frame.get('empty',False):
                    checked(frame)
            previous = items.get(key)
            if previous:
                if overrides is not None:
                    validate_authored_ui_override(group,overrides[key],previous,item,owners[key])
                    items[key] = item
                    owners[key] = group
                    selected.append(key)
                    override_records.append(overrides[key])
                    continue
                if (previous['sha256'],previous['sourceSha256']) != (item['sha256'],item['sourceSha256']):
                    raise ValueError('Conflicting native destinations on Windows')
                continue
            if overrides is not None:
                raise ValueError('Authored UI overrides require an existing old own UI destination')
            items[key] = item
            sources[key] = originals[key]
            owners[key] = group
            selected.append(key)
        if selection is not None and set(selected) != selection:
            raise ValueError('Default map selection has missing or overlapping resources')
        groups.append({'group':group,'manifest':record(manifest_path),'nativeResources':len(selected),
                       'sourcePositions':sum(len(items[key]['frames']) for key in selected),
                       'nonemptyPositions':sum(not frame.get('empty',False) for key in selected for frame in items[key]['frames']),
                       'selection':'defaultInstallNativePaths' if selection is not None else 'all prepared items'})
        manifests.append(record(manifest_path))
        contracts.append(record(contract_path))
    # Ownership counts describe the selected result. Superseded UI paths must not
    # remain counted in the original group as if both versions were installed.
    for entry in groups:
        keys = [key for key in items if owners[key] == entry['group']]
        entry.update(nativeResources=len(keys),sourcePositions=sum(len(items[key]['frames']) for key in keys),
                     nonemptyPositions=sum(not f.get('empty',False) for key in keys for f in items[key]['frames']))
        if entry['group'] == 'ui':
            entry['supersededOwnResources'] = sum(row['previousOwnerGroup']=='ui' for row in override_records)
            entry['selection'] = 'Remaining base UI items after exact own-art replacement selection'
    contract_output = {'schemaVersion':1,'sourceArchiveSha256':source_archive,**baseline,
                       'inputSourceContracts':contracts,'items':[sources[key] for key in sorted(sources)]}
    write_json(HERE/'source-contract.json',contract_output,args.check)
    result = {'schemaVersion':1,'scope':'Selected Daoist native graphics installation bundle',
              'sourceContract':record(HERE/'source-contract.json'),'inputManifests':manifests,'groups':groups,
              'explicitOwnUiReplacements':{'selections':override_selections,'items':override_records},
              'items':[items[key] for key in sorted(items)],'nativeResources':len(items),
              'sourcePositions':sum(len(item['frames']) for item in items.values()),
              'nonemptyPositions':sum(not frame.get('empty',False) for item in items.values() for frame in item['frames']),
              'sourcePositionsMeaning':'Declared frame records; nonemptyPositions excludes original structural empty records.',
              'builder':record(Path(__file__).resolve()),'newModelGeneration':False,'nativeBuildInvokesImageModel':False,
              'upstreamArtwork':'Input manifests carry the artwork and generation records; this composer does not generate images.',
              'fullGameArtComplete':False,'visualAccepted':False,'nativeRuntimeVerified':False}
    write_json(HERE/'manifest.json',result,args.check)
    print(json.dumps({'nativeResources':result['nativeResources'],'sourcePositions':result['sourcePositions'],
                      'nonemptyPositions':result['nonemptyPositions'],
                      'groups':[{key:entry[key] for key in ('group','nativeResources','sourcePositions','nonemptyPositions')}
                                for entry in groups],'replay':args.check},ensure_ascii=False))


if __name__ == '__main__':
    main()
