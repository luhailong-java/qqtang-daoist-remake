"""Assemble and replay the eight original Role15 layers."""

import argparse
import json

from install import EXPECTED, HERE, ROOT, asset, digest, load_plan, metadata


def record(path):
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': digest(path.read_bytes())}


def evidence(folder):
    path = HERE.parent / folder / 'manifest.json'
    return json.loads(path.read_bytes()), record(path)


def bank(row, source, art):
    return {'nativePath': row['nativePath'], 'sourcePath': source,
            'sourceSha256': row['sourceSha256'], 'file': art['file'], 'sha256': art['sha256']}


def build():
    body, body_ref = evidence('classics-lin-private-body-motion-v1')
    registration = json.loads(asset(body['source']))
    rows = []
    for resource in body['resources']:
        path, template = resource['candidateNativePath'], resource['frameTemplateOnly']
        rows.append(bank({'nativePath': path, 'sourceSha256': registration['resources'][template]['sourceSha256']},
                         template, resource['candidate']))
    candidates = [body_ref]
    for folder in ('classics-lin-private-crown-motion-v1', 'classics-lin-private-face-matte-v1',
                   'classics-lin-private-face-motion-v1', 'classics-lin-private-costume-motion-v1'):
        source, reference = evidence(folder)
        candidates.append(reference)
        rows.extend(bank(row, row['nativePath'], row) for row in source['items'])
    collar, collar_ref = evidence('classics-lin-neck-collar-v3')
    boots, boots_ref = evidence('classics-lin-private-boots-v1')
    candidates.extend((collar_ref, boots_ref))
    robe = next(row for row in collar['items'] if row['nativePath'] == 'object/cloth/cloth11501_stand.img')
    rows.extend((bank(robe, robe['nativePath'], robe), bank(boots, boots['nativePath'], boots['container'])))
    return {
        'schemaVersion': 1, 'roleId': 15, 'scope': 'Normal four-direction standing and walking layers',
        'clientComponents': {
            'Client.exe': registration['sourceClientSha256'],
            'object/player/player15.ini': registration['roleIniSha256'],
            'object/player/player_z.cfg': 'de5faf2143bd9b2657985872c3f91313368932aef6798868a9ad90e099a5bcb8',
        },
        'configuration': {**body['config'], 'registration': body['source']},
        'authoredArtManifests': candidates,
        'items': sorted(rows, key=lambda row: row['nativePath']),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    path = HERE / 'manifest.json'
    raw = (json.dumps(build(), indent=2) + '\n').encode('utf-8')
    if args.check:
        if path.read_bytes() != raw:
            raise ValueError('The combined Role15 manifest has drifted')
    else:
        path.write_bytes(raw)
    _, _, replacements, cfg = load_plan()
    for path, payload in replacements.items():
        envelope, frames = metadata(payload)
        if len(frames) != EXPECTED[path] or envelope[3:5] != (4, [100, 100]):
            raise ValueError(f'Native position count differs: {path}')
    print(f'{len(replacements)} original banks, {sum(EXPECTED.values())} native slots, {len(cfg)} config bytes')


if __name__ == '__main__':
    main()
