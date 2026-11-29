"""The one preserved opaque suffix never becomes a general parser bypass."""
import copy
import importlib.util
import json
from pathlib import Path
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('suffix_installer', ROOT/'scripts/install-native-ui.py')
installer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(installer)
NATIVE = 'res/uiRes/icon/cladorn/cladorn568.img'
SOURCE_SHA = 'c6d8fa2b43e379c48888a01d2005bf6a725580563e752fb5eb24e90d529256d3'
TAIL_SHA = '6ded93a41d14a55d88af0af9b2d3d4324b397927bd9421c1877f8c1c134274e5'


def contract():
    return {'nativePath': NATIVE, 'sourceSha256': SOURCE_SHA,
            'metadata': {'sha256': SOURCE_SHA, 'byteLength': 5228, 'parsedByteLength': 4712,
                         'trailingByteLength': 516, 'trailingBytesSha256': TAIL_SHA}}


class PreservedSuffixTests(unittest.TestCase):
    def test_unlisted_path_uses_the_strict_parser(self):
        with self.assertRaises(ValueError):
            installer.inspect_replacement({'nativePath': 'res/uiRes/icon/cladorn/cladorn569.img'},
                                          contract(), b'QQF\x1aDIMG'+b'\0'*5220)

    def test_source_identity_cannot_be_substituted(self):
        for field in ('sourceSha256', 'nativePath'):
            source = contract()
            source[field] = 'changed'
            with self.subTest(field=field), self.assertRaises(ValueError):
                installer.inspect_replacement({'nativePath': NATIVE, 'sourceSha256': SOURCE_SHA},
                                              source, b'\0'*5228)

    def test_declared_suffix_contract_cannot_be_changed(self):
        for field in ('sha256', 'byteLength', 'parsedByteLength', 'trailingByteLength', 'trailingBytesSha256'):
            source = contract()
            source['metadata'][field] = None
            with self.subTest(field=field), self.assertRaises(ValueError):
                installer.inspect_replacement({'nativePath': NATIVE, 'sourceSha256': SOURCE_SHA},
                                              source, b'\0'*5228)

    def test_normalization_and_zero_filled_envelope_are_rejected(self):
        for extra in ({'containerNormalization': {'targetVersion': 65536}}, {}):
            with self.subTest(extra=extra), self.assertRaises(ValueError):
                installer.inspect_replacement({'nativePath': NATIVE, 'sourceSha256': SOURCE_SHA, **extra},
                                              contract(), b'\0'*5228)

    def test_exact_local_sample_allows_only_declared_pixel_changes(self):
        archive = ROOT/'.artifacts/reference-inputs/QQTang-Local-v1.3.4.zip'
        if not archive.is_file():
            self.skipTest('Private, inert source ZIP is not distributed with the public repository')
        with zipfile.ZipFile(archive) as source_zip:
            original = source_zip.read('QQTang-Local/runtime/client-patched/'+NATIVE)
        self.assertEqual(installer.digest(original), SOURCE_SHA)
        item = {'nativePath': NATIVE, 'sourceSha256': SOURCE_SHA}
        changed = bytearray(original)
        changed[68:72] = bytes([13, 37, 91, 255])
        metadata, _ = installer.inspect_replacement(item, contract(), bytes(changed))
        self.assertFalse(metadata['strictCompleteContainerAccepted'])
        self.assertFalse(metadata['runtimeUsable'])
        self.assertEqual(metadata['byteLength'], 5228)
        self.assertEqual(installer.codec.decode_native_frame(bytes(changed), metadata['frames'][0]).size, (43, 27))
        for offset in (8, 40, 52, 4712, 5227):
            broken = bytearray(changed)
            broken[offset] ^= 1
            with self.subTest(offset=offset), self.assertRaises(ValueError):
                installer.inspect_replacement(item, contract(), bytes(broken))
        for altered in (bytes(changed[:-1]), bytes(changed)+b'\0'):
            with self.assertRaises(ValueError):
                installer.inspect_replacement(item, contract(), altered)


if __name__ == '__main__':
    unittest.main()
