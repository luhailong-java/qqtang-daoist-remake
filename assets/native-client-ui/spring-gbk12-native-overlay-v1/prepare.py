"""Verify the original GBK12 art overlay and replay the pinned native fixture."""

import argparse
from hashlib import file_digest, sha256
import json
from pathlib import Path
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PLAN_FILE = HERE / 'install-plan.json'
RECEIPT_FILE = HERE / 'fixture-receipt.json'
TARGET = 'res/GBK12.bmp'
WIDTH, HEIGHT, HEADER = 2304, 1548, 62
STRIDE = WIDTH // 8
CELL = 12


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(data):
    return sha256(data).hexdigest()


def read_pinned(path, expected):
    data = path.read_bytes()
    require(digest(data) == expected, f'Unexpected SHA-256 for {path.name}')
    return data


def plan_inputs():
    plan = json.loads(PLAN_FILE.read_bytes())
    require(plan['schemaVersion'] == 1 and plan['target'] == TARGET
            and plan['id'] == 'spring-gbk12-native-overlay-v1'
            and set(plan['verifiedClientComponents']) == {'Client.exe', 'GFX.dll', 'GFXOld.dll'}
            and plan['candidateDirectory'] == 'assets/native-client-ui/spring-gbk12-font-v1',
            'Unexpected install plan scope')
    directory = ROOT / plan['candidateDirectory']
    manifest = json.loads(read_pinned(directory / 'manifest.json', plan['candidateManifestSha256']))
    layout = json.loads(read_pinned(directory / 'source-layout.json', plan['layoutSha256']))
    require(plan['after'] == manifest['bitmap'] and manifest['nativeTarget'] == TARGET
            and layout['source']['nativePath'] == TARGET
            and layout['source']['sha256'] == plan['before']['sha256']
            and layout['source']['bytes'] == plan['before']['bytes']
            and layout['staticNativeCodeEvidence']['sha256'] == plan['verifiedClientComponents']['GFX.dll']
            and not layout['sourceMaskPixelsIncluded'] and manifest['sourceGlyphMaskPixelCount'] == 0,
            'Candidate, source layout and install plan disagree')
    license_info = manifest['baseFont']
    require(license_info['license'] == 'OFL-1.1' and not license_info['otfRedistributed']
            and license_info['licenseSha256'] == plan['licenseSha256']
            and license_info['licenseFile'] == 'OFL-Noto-Sans-CJK.txt'
            and plan['after']['file'] == 'GBK12.bmp', 'Unexpected font or license provenance')
    read_pinned(directory / 'OFL-Noto-Sans-CJK.txt', plan['licenseSha256'])
    bitmap = read_pinned(directory / 'GBK12.bmp', plan['after']['sha256'])
    require(len(bitmap) == plan['after']['bytes'], 'Candidate BMP byte length changed')
    return plan, manifest, layout, bitmap


def glyph_mask(bitmap, row, column):
    x, y = column * CELL, row * CELL
    output = bytearray()
    for line in range(y, y + CELL):
        first = HEADER + (HEIGHT - 1 - line) * STRIDE
        # Read packed, most-significant-bit-first samples into a 12-bit row.
        packed = bitmap[first + x // 8:min(first + x // 8 + 3, first + STRIDE)]
        samples = (int.from_bytes(packed.ljust(3, b'\0'), 'big') >> (12 - x % 8)) & 0xfff
        output.extend(struct.pack('>H', samples << 4))
    return bytes(output)


def check_bitmap(data, manifest):
    require(len(data) == HEADER + HEIGHT * STRIDE
            and struct.unpack_from('<2sIHHI', data) == (b'BM', len(data), 0, 0, HEADER)
            and struct.unpack_from('<IiiHHIIiiII', data, 14)
            == (40, WIDTH, HEIGHT, 1, 1, 0, HEIGHT * STRIDE, 3780, 3780, 0, 0)
            and data[54:HEADER] == bytes.fromhex('00000000ffffff00'),
            'Expected the exact 1-bit black/white bottom-up BMP envelope')
    for sample in manifest['previewSamples']:
        row, column = sample['cellRowColumn']
        require(digest(glyph_mask(data, row, column)) == sample['maskSha256'],
                'Wrong ink polarity, packing or glyph registration for ' + sample['encodingHex'])
    empty = bytes(CELL * 2)
    require(all(glyph_mask(data, row, 191) == empty for row in range(129))
            and all(glyph_mask(data, 2, col) == empty for col in range(192))
            and glyph_mask(data, 0, 0x20) == empty
            and glyph_mask(data, 0xa1 - 0x7e, 0xa1 - 0x40) == empty,
            'A source guard, reserved row or semantic space contains ink')
    question = glyph_mask(data, 0, 0x3f)
    fallback = glyph_mask(data, 1, 0)
    require(question != empty and fallback != empty and fallback != question
            and all(glyph_mask(data, row, 63) == question for row in range(3, 129))
            and all(glyph_mask(data, int(code[:2], 16) - 0x7e, int(code[2:], 16) - 0x40) == fallback
                    for code in manifest['unmappedPrivateUseSlots']),
            'A sentinel or unresolved private-use slot differs from the candidate fallback')


def fixture_test(archive_path, plan, layout):
    from install import operate

    with archive_path.open('rb') as stream:
        require(file_digest(stream, 'sha256').hexdigest() == plan['referenceArchive']['sha256'],
                'Pinned fixture archive differs')
    members = [*plan['verifiedClientComponents'], TARGET]
    with ZipFile(archive_path) as archive:
        snapshots = {name: archive.read(plan['referenceArchive']['memberPrefix'] + name)
                     for name in members}

    require(digest(snapshots[TARGET]) == plan['before']['sha256'], 'Unexpected original font fixture')
    for name, expected in plan['verifiedClientComponents'].items():
        require(digest(snapshots[name]) == expected, f'Unexpected fixture {name}')
    require(snapshots[TARGET][:HEADER] == (ROOT / plan['candidateDirectory'] / 'GBK12.bmp').read_bytes()[:HEADER],
            'Candidate and original font BMP headers differ')
    evidence = layout['staticNativeCodeEvidence']
    gfx = snapshots[evidence['fileName']]
    for window in evidence['evidenceWindows'].values():
        first, last = int(window['rva'], 16), int(window['endRvaExclusive'], 16)
        require(digest(gfx[first:last]) == window['sha256'], 'Static GFX font evidence differs')
    for renderer in ('GFX.dll', 'GFXOld.dll'):
        require(b'res\\GBK12.bmp\0' in snapshots[renderer], f'{renderer} lacks the pinned font path')

    expected = [('verify', 'original', False), ('apply', 'installed', True),
                ('verify', 'installed', False), ('apply', 'installed', False),
                ('restore', 'original', True), ('restore', 'original', False)]
    with TemporaryDirectory(prefix='linghu-gbk12-overlay-') as directory:
        fixture = Path(directory)
        client, backups = fixture / 'client', fixture / 'backups'
        for name, raw in snapshots.items():
            path = client / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(raw)
        reports = []
        for action, state, changed in expected:
            result = operate(client, action, backups)
            intended = plan['before' if state == 'original' else 'after']['sha256']
            require((result['action'], result['state'], result['changed'], result['actualSha256'])
                    == (action, state, changed, intended), f'Unexpected fixture result for {action}')
            require(digest((client / TARGET).read_bytes()) == intended, 'Fixture font readback differs')
            require(all((client / path).read_bytes() == snapshots[path]
                        for path in plan['verifiedClientComponents']), 'Fixture client program was modified')
            if len(reports) == 0:
                require(not backups.exists(), 'Read-only verify created backups')
            reports.append({k: result[k] for k in ('action', 'state', 'changed', 'actualSha256', 'backupVerified')})

        altered = {TARGET: b'unknown fixture font', 'GFX.dll': b'wrong fixture renderer'}
        for path, foreign in altered.items():
            changed_path = client / path
            changed_path.write_bytes(foreign)
            try:
                operate(client, 'apply', backups)
            except ValueError:
                require(changed_path.read_bytes() == foreign, f'Rejection changed {path}')
            else:
                raise ValueError(f'An incompatible fixture file was accepted: {path}')
            changed_path.write_bytes(snapshots[path])
        installed = (ROOT / plan['candidateDirectory'] / 'GBK12.bmp').read_bytes()
        (client / TARGET).write_bytes(installed)
        try:
            operate(client, 'restore', fixture / 'missing-backup')
        except ValueError as error:
            require('hash-matched original backup' in str(error) and (client / TARGET).read_bytes() == installed,
                    'Missing backup was rejected for the wrong reason or changed the installed font')
        else:
            raise ValueError('Restore accepted a replacement with no original backup')
        operate(client, 'restore', backups)
        require(all((client / name).read_bytes() == raw for name, raw in snapshots.items()),
                'Fixture was not fully restored')
    return {
        'schemaVersion': 1, 'scope': 'Isolated fixture using four hash-pinned reference ZIP members',
        'planSha256': digest(PLAN_FILE.read_bytes()), 'referenceArchiveSha256': plan['referenceArchive']['sha256'],
        'verifiedGfxEvidenceWindows': len(evidence['evidenceWindows']),
        'fontPathLiteralPresentInBothRenderers': True, 'steps': reports,
        'unknownTargetRejected': True, 'wrongRendererRejected': True, 'restoreWithoutBackupRejected': True,
        'allFourMembersRestoredByteForByte': True, 'sourceProgramsExecuted': False,
        'liveClientModified': False, 'nativeRuntimeVerified': False, 'userVisualAccepted': False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='compare the optional fixture proof byte for byte')
    parser.add_argument('--fixture', action='store_true', help='run the pinned archive install and restore fixture')
    parser.add_argument('--archive', type=Path)
    parser.add_argument('--font', type=Path, help='optionally rebuild the candidate with pinned Pillow and Noto OTF')
    options = parser.parse_args()
    plan, manifest, layout, bitmap = plan_inputs()
    check_bitmap(bitmap, manifest)
    print('Pinned BMP, OFL, mask packing, guard cells, spaces and fallback glyphs verified.')
    if options.font:
        subprocess.run([sys.executable, '-B', str(ROOT / plan['candidateDirectory'] / 'prepare.py'),
                        '--font', str(options.font), '--check'], check=True)
    if options.fixture:
        report = fixture_test(options.archive or ROOT / plan['referenceArchive']['file'], plan, layout)
        encoded = (json.dumps(report, ensure_ascii=False, indent=2) + '\n').encode()
        if options.check:
            require(RECEIPT_FILE.read_bytes() == encoded, 'Isolated installation receipt differs')
        else:
            RECEIPT_FILE.write_bytes(encoded)
        print('Verify, install, readback, repeated install, exact restore and rejection tests passed in isolation.')


if __name__ == '__main__':
    main()
