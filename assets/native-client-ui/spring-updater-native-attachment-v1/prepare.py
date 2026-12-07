"""Verify and assemble the original updater artwork on a separate fixed-build fixture."""

import argparse
import hashlib
import json
from pathlib import Path
import struct
import zipfile


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ART = HERE.parent / 'spring-updater-banner-v1'
RECEIPT = HERE / 'receipt.json'
MEMBER = 'QQTang-Local/runtime/client-patched/QQTLiveUpdate.exe'
HANDLER = 0x401EF0
MESSAGE_ENTRY = 0x4167B0


def digest(data):
    return hashlib.sha256(data).hexdigest()


def record(path):
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': digest(path.read_bytes())}


def need(condition, message):
    if not condition:
        raise ValueError(message)


class FixedUpdater:
    def __init__(self, data):
        self.data = data
        pe = self.integer(0x3C)
        optional = pe + 24
        header_bytes = self.integer(pe + 20, 'H')
        need(data[:2] == b'MZ' and data[pe:pe + 4] == b'PE\0\0'
             and self.integer(pe + 4, 'H') == 332 and self.integer(optional, 'H') == 267,
             'The fixed x86 PE32 format changed')
        need(self.fields(optional + 128, 'II') == (0, 0) and self.integer(optional + 64) == 0,
             'A signed or checksummed updater is outside this bitmap contract')
        self.base = self.integer(optional + 28)
        self.import_rva = self.integer(optional + 104)
        self.resource_rva, self.resource_bytes = self.fields(optional + 112, 'II')
        self.sections = [self.fields(optional + header_bytes + offset * 40 + 12, 'III')
                         for offset in range(self.integer(pe + 6, 'H'))]
        self.resource = self.offset(self.resource_rva, self.resource_bytes)

    def fields(self, offset, structure):
        return struct.unpack_from('<' + structure, self.data, offset)

    def integer(self, offset, kind='I'):
        return self.fields(offset, kind)[0]

    def offset(self, address, size):
        options = [start + address - rva for rva, length, start in self.sections
                   if rva <= address and address + size <= rva + length]
        need(len(options) == 1 and options[0] + size <= len(self.data), 'Invalid fixed RVA range')
        return options[0]

    def instructions(self, address, size):
        offset = self.offset(address - self.base, size)
        return self.data[offset:offset + size]

    def resource_span(self, path):
        offset = self.resource
        for index, ident in enumerate(path):
            need(self.resource <= offset <= self.resource + self.resource_bytes - 16, 'Invalid resource directory')
            names, ids = self.fields(offset + 12, 'HH')
            count = names + ids
            need(offset + 16 + count * 8 <= self.resource + self.resource_bytes, 'Resource directory exceeds its section')
            possibilities = [self.fields(offset + 16 + item * 8, 'II') for item in range(count)]
            matches = [value for name, value in possibilities if name == ident]
            need(len(matches) == 1 and bool(matches[0] & 0x80000000) != (index == len(path) - 1),
                 f'Unexpected resource slot in {path}')
            offset = self.resource + (matches[0] & 0x7FFFFFFF)
        need(self.resource <= offset <= self.resource + self.resource_bytes - 16, 'Invalid resource data entry')
        rva, size = self.fields(offset, 'II')
        need(self.resource_rva <= rva and rva + size <= self.resource_rva + self.resource_bytes,
             'Resource payload exceeds its section')
        return self.offset(rva, size), size

    def import_label(self, absolute):
        directory = self.offset(self.import_rva, 20)
        for number in range(64):
            lookups, _, _, _, target = self.fields(directory + number * 20, 'IIIII')
            if not target:
                break
            delta = absolute - self.base - target
            if 0 <= delta <= 1024 and delta % 4 == 0:
                lookup = self.offset((lookups or target) + delta, 4)
                if all(self.integer(lookup - step) for step in range(0, delta + 4, 4)):
                    name = self.integer(lookup)
                    if not name & 0x80000000:
                        begin = self.offset(name + 2, 1)
                        last = self.data.index(b'\0', begin, begin + 64)
                        return self.data[begin:last].decode('ascii')
        raise ValueError(f'No named import at {absolute:#x}')

    def call_name(self, address):
        call = self.instructions(address, 6)
        need(call[:2] == b'\xff\x15', 'Expected an indirect imported call')
        return self.import_label(struct.unpack_from('<I', call, 2)[0])


def assemble(source, contract, candidate):
    need(digest(source) == contract['sourceExecutableSha256'], 'The updater does not match the pinned source executable')
    updater = FixedUpdater(source)
    bitmap = contract['bitmap']
    dialog = contract['dialog']
    offset, size = updater.resource_span(bitmap['resourcePath'])
    dialog_start, dialog_size = updater.resource_span(dialog['resourcePath'])
    original = source[offset:offset + size]
    header = bitmap['headerBytes']
    pixel_end = header + bitmap['pixelBytes']
    need(digest(original) == bitmap['sourceSha256'] and size == bitmap['resourceBytes'] and size == len(candidate)
         and candidate[:header] == original[:header] and candidate[pixel_end:] == original[pixel_end:]
         and len(candidate[pixel_end:]) == bitmap['trailingPaddingBytes'] and candidate != original,
         'Changed bitmap envelope or missing original artwork')
    need(dialog_size == dialog['sourceBytes'] and digest(source[dialog_start:dialog_start + dialog_size]) == dialog['sourceSha256'],
         'The dialog layout resource changed')

    need(updater.instructions(0x4016F1, 2) == b'\x6a\x66'
         and struct.unpack('<6I', updater.instructions(MESSAGE_ENTRY, 24)) == (0x14, 0, 0, 0, 1, HANDLER)
         and updater.instructions(0x401F42, 12) == bytes.fromhex('68820000006a026882000000')
         and updater.instructions(0x401FBC, 5) == bytes.fromhex('682000cc00')
         and updater.instructions(0x401FD1, 4) == bytes.fromhex('6a006a00'),
         'The fixed dialog resource, message entry or drawing arguments changed')
    calls = {str(hex(address)): updater.call_name(address) for address in (0x401F3C, 0x401F54, 0x401F75, 0x401FD6)}
    need(list(calls.values()) == ['GetClientRect', 'LoadBitmapA', 'CreateCompatibleDC', 'BitBlt'],
         'Native updater paint calls differ')

    pixel_start, pixel_stop = offset + header, offset + pixel_end
    result = source[:pixel_start] + candidate[header:pixel_end] + source[pixel_stop:]
    result_updater = FixedUpdater(result)
    need(len(result) == len(source) and result[:pixel_start] == source[:pixel_start]
         and result[pixel_stop:] == source[pixel_stop:]
         and result_updater.resource_span(bitmap['resourcePath']) == (offset, size)
         and result[offset:offset + size] == candidate,
         'Assembled file changed outside the intended bitmap pixel plane')
    restored = result[:pixel_start] + original[header:pixel_end] + result[pixel_stop:]
    need(restored == source, 'Fixture rollback differs from the original updater')
    return result, {
        'sourceBytes': len(source), 'sourceExecutableSha256': digest(source),
        'candidateExecutableSha256': digest(result), 'candidateResourceSha256': digest(candidate),
        'bitmap': {'resourcePath': bitmap['resourcePath'], 'offset': offset, 'bytes': size,
                   'changeRangeFileOffsets': [pixel_start, pixel_stop],
                   'width': bitmap['width'], 'height': bitmap['height']},
        'dialog': {'resourcePath': dialog['resourcePath'], 'offset': dialog_start, 'bytes': dialog_size,
                   'message': 'WM_ERASEBKGND', 'messageMapEntry': hex(MESSAGE_ENTRY),
                   'handler': hex(HANDLER), 'drawingOriginPx': [0, 0], 'rasterOperation': 'SRCCOPY',
                   'importedDrawingCalls': calls,
                   'handlerWindowSha256': digest(updater.instructions(HANDLER, 0x128))},
        'exactResourceReadback': True, 'allBytesOutsideBitmapPixelPlaneUnchanged': True,
        'rollbackByteExact': True, 'nativeRuntimeVerified': False, 'userVisualAccepted': False,
    }


def load_art():
    contract_path = ART / 'source-contract.json'
    manifest_path = ART / 'manifest.json'
    bitmap_path = ART / 'updater-background.dib'
    contract = json.loads(contract_path.read_bytes())
    manifest = json.loads(manifest_path.read_bytes())
    candidate = bitmap_path.read_bytes()
    need(manifest['sourceContract'] == record(contract_path)
         and [item['sha256'] for item in manifest['exports'] if item['file'] == bitmap_path.relative_to(ROOT).as_posix()]
         == [digest(candidate)], 'The existing original artwork contract changed')
    return contract, manifest_path, bitmap_path, candidate


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='compare against the frozen assembly receipt')
    parser.add_argument('--source-executable', type=Path, help='read a user-supplied copy of the pinned updater')
    parser.add_argument('--candidate-output', type=Path, help='optionally create one new fixture file')
    args = parser.parse_args()
    contract, manifest_path, bitmap_path, candidate = load_art()
    if args.source_executable:
        source = args.source_executable.read_bytes()
    else:
        archive = ROOT / contract['sourceArchive']['file']
        with archive.open('rb') as stream:
            need(hashlib.file_digest(stream, 'sha256').hexdigest() == contract['sourceArchive']['sha256'],
                 'The fixed source archive changed')
        with zipfile.ZipFile(archive) as stream:
            source = stream.read(MEMBER)
    result, evidence = assemble(source, contract, candidate)
    receipt = {'schemaVersion': 1, 'sourceArt': record(bitmap_path), 'artworkManifest': record(manifest_path), **evidence}
    serialized = (json.dumps(receipt, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
    if args.check:
        need(RECEIPT.read_bytes() == serialized, 'The updater assembly receipt differs')
    else:
        RECEIPT.write_bytes(serialized)
    if args.candidate_output:
        with args.candidate_output.open('xb') as stream:
            stream.write(result)
    print(f'Updater RT_BITMAP 130 / 2052: exact readback and byte-exact rollback ({evidence["bitmap"]["bytes"]:,} bytes)')


if __name__ == '__main__':
    main()
