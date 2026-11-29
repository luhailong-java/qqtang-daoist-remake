"""Read/write the exact single64 RGBA/DIB ICO envelope used by icon/jade.ico.

No source program or native image loader is executed. Other ICO layouts remain
unsupported. The original62-byte header is fixed; XOR RGBA and the AND mask are
both pixel data. Zero-alpha pixels must have their AND-mask bit set.
"""
import hashlib
import struct
from PIL import Image

WIDTH=HEIGHT=64
PIXEL_OFFSET=62
PIXEL_BYTES=64*64*4
MASK_OFFSET=PIXEL_OFFSET+PIXEL_BYTES
MASK_BYTES=64*8
TOTAL_BYTES=MASK_OFFSET+MASK_BYTES
PREFIX=(struct.pack('<HHH',0,1,1)+
        struct.pack('<BBBBHHII',64,64,0,0,1,32,16936,22)+
        struct.pack('<IiiHHIIiiII',40,64,128,1,32,0,16896,0,0,0,0))
PREFIX_SHA256='114d992a597643d78d0026d47fb379d106cc833ccfab69d3a68d6c538e7dbdab'
assert len(PREFIX)==PIXEL_OFFSET and hashlib.sha256(PREFIX).hexdigest()==PREFIX_SHA256

def inspect_ico(data, metadata_only=True):
    if len(data)!=TOTAL_BYTES or data[:PIXEL_OFFSET]!=PREFIX:
        raise ValueError('Unsupported ICO envelope; require the exact original single64 RGBA/DIB header and length')
    # ICO bitmap rows and AND-mask rows both run bottom to top. This check also
    # prevents an invisible alpha layer from hiding an opaque fallback icon.
    for row in range(64):
        for x in range(64):
            alpha=data[PIXEL_OFFSET+row*256+x*4+3]
            masked=(data[MASK_OFFSET+row*8+x//8]>>(7-x%8))&1
            if bool(masked)!=(alpha==0):
                raise ValueError('ICO AND mask disagrees with zero-alpha pixels')
    frame={'index':0,'width':64,'height':64,'frameOffset':[0,0],'pixelMode':8,
           'empty':False,'rawMarker':None,'unknownImageHeaderWord':None,
           'pixelDataOffset':PIXEL_OFFSET,'pixelByteLength':PIXEL_BYTES,
           'andMaskOffset':MASK_OFFSET,'andMaskByteLength':MASK_BYTES,
           'rowOrder':'bottom-up','storageChannels':'BGRA'}
    metadata={'format':'ICO','sha256':hashlib.sha256(data).hexdigest(),'byteLength':len(data),
              'parsedByteLength':len(data),'trailingByteLength':0,'declaredCanvas':[64,64],
              'frameCount':1,'directions':1,'frames':[frame],
              'nonPixelPrefixHex':PREFIX.hex(),'nonPixelPrefixSha256':PREFIX_SHA256,
              'icoProperties':{'type':1,'imageCount':1,'directorySize':[64,64],
                               'planes':1,'bitCount':32,'imagePayloadOffset':22,
                               'dibWidth':64,'dibDoubledHeight':128,'compression':0,
                               'xorBytes':PIXEL_BYTES,'andMaskBytes':MASK_BYTES},
              'strictDeclaredStructureAccepted':True,'strictCompleteContainerAccepted':True,
              'runtimeUsable':False,'inspectionScope':'Static exact single64 ICO framing and pixels; no native runtime tested'}
    return metadata,None if metadata_only else decode_ico(data,frame)

def decode_ico(data, frame=None):
    metadata,_=inspect_ico(data,metadata_only=True)
    if frame is not None and frame!=metadata['frames'][0]:
        raise ValueError('ICO frame descriptor changed')
    rgba=bytearray(PIXEL_BYTES)
    for y in range(64):
        for x in range(64):
            source=PIXEL_OFFSET+(63-y)*256+x*4
            target=y*256+x*4
            blue,green,red,alpha=data[source:source+4]
            rgba[target:target+4]=bytes((red,green,blue,alpha))
    return Image.frombytes('RGBA',(64,64),bytes(rgba))

def encode_ico(image):
    if image.mode!='RGBA' or image.size!=(64,64):
        raise ValueError('ICO encoding requires an exact64x64 RGBA image; resizing belongs to the recorded art export')
    rgba=image.tobytes();pixels=bytearray(PIXEL_BYTES);mask=bytearray(MASK_BYTES)
    for y in range(64):
        for x in range(64):
            source=y*256+x*4
            target=(63-y)*256+x*4
            red,green,blue,alpha=rgba[source:source+4]
            pixels[target:target+4]=bytes((blue,green,red,alpha))
            if alpha==0:mask[(63-y)*8+x//8]|=1<<(7-x%8)
    output=PREFIX+pixels+mask
    metadata,_=inspect_ico(output)
    if decode_ico(output).tobytes()!=rgba:raise ValueError('ICO RGBA roundtrip differs')
    return output,metadata
