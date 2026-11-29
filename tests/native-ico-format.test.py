import hashlib
import importlib.util
import io
from pathlib import Path
import unittest
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('own_exact_ico',ROOT/'scripts/native-ico-format.py')
ico=importlib.util.module_from_spec(spec);spec.loader.exec_module(ico)

class ExactIcoTest(unittest.TestCase):
    def example(self):
        image=Image.new('RGBA',(64,64),(7,19,31,0))
        for x,alpha in enumerate((0,1,7,8,17,128,254,255)):
            image.putpixel((x,2),(x*29,91,203,alpha))
            image.putpixel((63-x,63),(203,77,x*31,alpha))
        return image

    def test_roundtrip_rgba_and_pillow_agree(self):
        image=self.example();raw,metadata=ico.encode_ico(image)
        self.assertEqual(metadata['format'],'ICO')
        self.assertEqual(ico.decode_ico(raw).tobytes(),image.tobytes())
        self.assertEqual(Image.open(io.BytesIO(raw)).convert('RGBA').tobytes(),image.tobytes())
        self.assertEqual(raw[:62],ico.PREFIX)

    def test_truncated_or_trailing_bytes_fail(self):
        raw,_=ico.encode_ico(self.example())
        for cut in (0,1,5,6,21,22,61,62,ico.MASK_OFFSET-1,ico.MASK_OFFSET,len(raw)-1):
            with self.subTest(cut=cut),self.assertRaises(ValueError):ico.inspect_ico(raw[:cut])
        with self.assertRaises(ValueError):ico.inspect_ico(raw+b'\0')

    def test_other_counts_sizes_bit_depths_offsets_and_dib_headers_fail(self):
        raw,_=ico.encode_ico(self.example())
        for offset in (2,4,6,7,8,10,12,14,18,22,26,30,34,36,38,42,46,50,54,58):
            edited=bytearray(raw);edited[offset]^=1
            with self.subTest(offset=offset),self.assertRaises(ValueError):ico.inspect_ico(bytes(edited))

    def test_and_mask_cannot_disagree_with_alpha(self):
        raw,_=ico.encode_ico(self.example())
        edited=bytearray(raw);edited[ico.MASK_OFFSET]^=128
        with self.assertRaises(ValueError):ico.inspect_ico(bytes(edited))

    def test_export_does_not_silently_resize_or_drop_alpha(self):
        for image in (Image.new('RGB',(64,64)),Image.new('RGBA',(32,32))):
            with self.assertRaises(ValueError):ico.encode_ico(image)

    def test_frame_descriptor_is_bound_to_exact_payload(self):
        raw,metadata=ico.encode_ico(self.example())
        frame={**metadata['frames'][0],'frameOffset':[1,0]}
        with self.assertRaises(ValueError):ico.decode_ico(raw,frame)

    def test_real_private_source_roundtrips_without_changes(self):
        path=ROOT/'.artifacts/reference-inputs/launcher-jade-source.ico'
        if not path.exists():self.skipTest('Private source is not part of the public checkout')
        raw=path.read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(),'1e1e145591bef479002988d349457c1cd7150d4ecfa7e90f29d133cf8e25857a')
        self.assertEqual(ico.encode_ico(ico.decode_ico(raw))[0],raw)

    def test_installer_limits_ico_to_exact_path_and_source_identity(self):
        spec=importlib.util.spec_from_file_location('ico_installer_scope',ROOT/'scripts/install-native-ui.py')
        installer=importlib.util.module_from_spec(spec);spec.loader.exec_module(installer)
        raw,original=ico.encode_ico(self.example())
        source_sha='1e1e145591bef479002988d349457c1cd7150d4ecfa7e90f29d133cf8e25857a'
        original={**original,'sha256':source_sha}
        source={'nativePath':'icon/jade.ico','sourceSha256':source_sha,'metadata':original}
        item={'nativePath':'icon/jade.ico','sourceSha256':source_sha}
        self.assertEqual(installer.inspect_replacement(item,source,raw)[0]['format'],'ICO')
        with self.assertRaises(ValueError):installer.inspect_replacement({**item,'nativePath':'icon/other.ico'},source,raw)
        for entry in ({**item,'sourceSha256':'0'*64},{**item,'containerNormalization':{'targetVersion':0}}):
            with self.assertRaises(ValueError):installer.inspect_replacement(entry,source,raw)
        for field,value in (('sha256','0'*64),('nonPixelPrefixSha256','0'*64),('byteLength',1),('format','QQF/DIMG'),('declaredCanvas',[32,32])):
            with self.subTest(field=field),self.assertRaises(ValueError):
                installer.inspect_replacement(item,{**source,'metadata':{**original,field:value}},raw)

if __name__=='__main__':unittest.main()
