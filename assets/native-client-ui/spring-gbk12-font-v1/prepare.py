"""Build the Spring GBK12 bitmap candidate from the pinned OFL Noto font.

The builder reads the published layout evidence, the licensed OTF and its
licence. It never opens the original client asset or executable.
"""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import json
import struct

from PIL import Image, ImageDraw, ImageFont, __version__, features


HOME = Path(__file__).resolve().parent
FONT_SHA = '2c76254f6fc379fddfce0a7e84fb5385bb135d3e399294f6eeb6680d0365b74b'
OFL_SHA = '6a73f9541c2de74158c0e7cf6b0a58ef774f5a780bf191f2d7ec9cc53efe2bf2'
FONT_SOURCE = 'https://raw.githubusercontent.com/notofonts/noto-cjk/Sans2.004/Sans/OTF/SimplifiedChinese/NotoSansCJKsc-Regular.otf'
LICENSE_SOURCE = 'https://raw.githubusercontent.com/notofonts/noto-cjk/Sans2.004/LICENSE'
FONT_INFO = 'https://github.com/notofonts/noto-cjk/releases/tag/Sans2.004'
ATLAS_W, ATLAS_H = 2304, 1548
CELL = 12
TILE_COLS, TILE_ROWS, LOGICAL_COLS = 192, 129, 191
OVERSAMPLE = 4
BASELINE = 10
THRESHOLD = 113
SYNTHETIC_EQUALS = 0xa850
WHITE = 255
SPACE_CODES = (0x20,0xa1a1)
SAMPLES = ('灵葫大作战', '春灯道场', '房主 红队 蓝队', '已准备 未准备', '正在连接 地图加载', '胜利 平局 再接再厉', 'ABC xyz 0123456789 !? ≒')
NOTO_COPYRIGHT = '© 2014-2021 Adobe (http://www.adobe.com/).'


def digest(data):
    return sha256(data).hexdigest()


def slot(code):
    if code <= 0xff:
        return divmod(code, LOGICAL_COLS)
    lead, trail = divmod(code, 256)
    return lead - 0x7e, trail - 0x40


def tile(atlas, row, col):
    x, y = col*CELL, row*CELL
    return atlas.crop((x,y,x+CELL,y+CELL))


def paste(atlas, code, glyph):
    row,col = slot(code)
    atlas.paste(glyph,(col*CELL,row*CELL))


def fallback():
    glyph = Image.new('1',(CELL,CELL))
    draw = ImageDraw.Draw(glyph)
    draw.line([(3,1),(8,1),(10,3),(10,8),(8,10),(3,10),(1,8),(1,3),(3,1)],fill=WHITE)
    return glyph


def approximate_equals():
    glyph = Image.new('1',(CELL,CELL))
    draw = ImageDraw.Draw(glyph)
    draw.line((2,4,9,4),fill=WHITE)
    draw.line((2,7,9,7),fill=WHITE)
    draw.point([(2,2),(9,9)],fill=WHITE)
    return glyph


def make_glyph(font, ch, width):
    origin = (14,60)
    canvas = Image.new('L',(92,92))
    ImageDraw.Draw(canvas).text(origin,ch,font=font,fill=WHITE,anchor='ls')
    bounds = canvas.getbbox()
    if not bounds or min(bounds[0],bounds[1],canvas.width-bounds[2],canvas.height-bounds[3])==0:
        raise ValueError(f'Missing or clipped source glyph U+{ord(ch):04X}')
    x0,y0,x1,y1 = bounds
    half = 0.65 if width==6 else 1
    target_w = max(1,min(width,round((x1-x0)*half/OVERSAMPLE)))
    target_h = max(1,min(CELL,round((y1-y0)/OVERSAMPLE)))
    x = max(0,min(width-target_w,round((x0-origin[0])*half/OVERSAMPLE)))
    y = max(0,min(CELL-target_h,round(BASELINE+(y0-origin[1])/OVERSAMPLE)))
    measured = canvas.crop(bounds).resize((target_w,target_h),Image.Resampling.LANCZOS)
    ink_threshold = min(THRESHOLD,measured.getextrema()[1])
    small = measured.point(lambda level: WHITE if level>=ink_threshold else 0,mode='1')
    output = Image.new('1',(CELL,CELL))
    output.paste(small,(x,y))
    if not output.getbbox() or output.getbbox()[2]>width:
        raise ValueError(f'Glyph U+{ord(ch):04X} has no ink or exceeds its native width')
    return output


def initial_grid(box, question):
    atlas = Image.new('1',(ATLAS_W,ATLAS_H))
    # The original format exposes all byte pairs of a rectangular grid. Fill
    # reserved and unsupported byte pairs with a newly drawn fallback sign.
    for lead in range(0x81,0xff):
        for trail in range(0x40,0xff):
            paste(atlas,(lead<<8)|trail,question if trail==0x7f else box)
    for code in range(256):
        if code not in (0x20,0x7f) and not (32<=code<127):
            paste(atlas,code,box)
    return atlas


def glyph_map(contract):
    for code in range(32,127):
        yield code,chr(code),6,'printableAscii'
    yield 0x80,'€',6,'singleByteEuro'
    for lead in range(0x81,0xff):
        for trail in range(0x40,0xff):
            if trail==0x7f:
                continue
            raw = bytes((lead,trail))
            code = int.from_bytes(raw,'big')
            try:
                ch = raw.decode('gbk')
            except UnicodeDecodeError:
                extension = contract['extensionCodepoints'].get(f'{code:04X}')
                if extension:
                    yield code,chr(int(extension[2:],16)),12,'nonGbkStandardExtension'
                continue
            yield code,ch,12,'gbk'


def encode_bmp(atlas):
    stride = ATLAS_W//8
    pixel_bytes = stride*ATLAS_H
    raw = atlas.tobytes()
    header = (struct.pack('<2sIHHI',b'BM',62+pixel_bytes,0,0,62)
              + struct.pack('<IiiHHIIiiII',40,ATLAS_W,ATLAS_H,1,1,0,pixel_bytes,3780,3780,0,0)
              + bytes.fromhex('00000000ffffff00'))
    return header + b''.join(raw[start:start+stride] for start in range(pixel_bytes-stride,-1,-stride))


def image_bytes(image):
    sink = BytesIO()
    image.save(sink,'PNG',optimize=True)
    return sink.getvalue()


def preview(atlas):
    paper, jade = (242, 228, 192), (28, 67, 55)
    board = Image.new('RGB', (840, 342), paper)
    draw = ImageDraw.Draw(board)
    draw.rectangle((335, 0, board.width - 1, board.height - 1), fill=jade)
    draw.text((16, 12), 'Native 12 px / paper', fill=jade)
    draw.text((350, 12), 'Enlarged 3x / jade', fill=paper)
    for idx, line in enumerate(SAMPLES):
        glyphs = Image.new('1', (12 * len(line), 12))
        width = 0
        for ch in line:
            code = 0x80 if ch == '€' else int.from_bytes(ch.encode('gbk'), 'big')
            bits = tile(atlas, *slot(code))
            advance = 6 if code <= 0xff else 12
            glyphs.paste(bits.crop((0, 0, advance, 12)), (width, 0))
            width += advance
        mask = glyphs.crop((0, 0, width, 12))
        top = 38 + idx * 42
        board.paste(jade, (16, top + 12), mask)
        high = mask.resize((width * 3, 36), Image.Resampling.NEAREST)
        board.paste(paper, (350, top), high)
    return board


def write_or_check(name, data, check):
    path = HOME/name
    if check:
        if path.read_bytes()!=data:
            raise ValueError(f'Generated output differs: {name}')
    else:
        path.write_bytes(data)
    return {'file':name,'bytes':len(data),'sha256':digest(data)}


def verify_layout(atlas, fallback_bit, question_bit, records, contract):
    blank = bytes(CELL*2)
    for row in range(TILE_ROWS):
        if tile(atlas,row,191).tobytes()!=blank:
            raise ValueError(f'Physical guard column is not blank: {row}')
    for col in range(TILE_COLS):
        if tile(atlas,2,col).tobytes()!=blank:
            raise ValueError('Reserved row 2 must be blank')
        expected = fallback_bit if col<65 else blank
        if tile(atlas,1,col).tobytes()!=expected:
            raise ValueError(f'Unexpected high-byte control-row content: {col}')
    for row in range(3,TILE_ROWS):
        if tile(atlas,row,63).tobytes()!=question_bit:
            raise ValueError('Native 0x7F sentinel must contain the candidate question-mark glyph')
    for code in contract['privateUseInkCodepointsUnverified']:
        if tile(atlas,*slot(int(code,16))).tobytes()!=fallback_bit:
            raise ValueError(f'Unmapped private-use glyph has some original-semantic ink: {code}')
    for code, width in records.items():
        box = tile(atlas,*slot(code)).getbbox()
        if code in SPACE_CODES:
            if box:
                raise ValueError(f'Space {code:04X} accidentally displays ink')
        elif not box or box[2]>width:
            raise ValueError(f'Known glyph is blank or has wrong advance confinement: {code:04X}')


def build(font_path, check):
    raw_font = font_path.read_bytes()
    license_bytes = (HOME/'OFL-Noto-Sans-CJK.txt').read_bytes()
    if digest(raw_font)!=FONT_SHA or digest(license_bytes)!=OFL_SHA:
        raise ValueError('The installed input font or OFL notice differs from the official release pin')
    layout_path = HOME/'source-layout.json'
    contract = json.loads(layout_path.read_bytes())
    if contract['sourceMaskPixelsIncluded'] or contract['pixelContract']['physicalSize']!=[ATLAS_W,ATLAS_H]:
        raise ValueError('This candidate requires the original physical layout metadata without source pixels')
    if len(contract['extensionCodepoints'])!=80 or len(contract['privateUseInkCodepointsUnverified'])!=20:
        raise ValueError('The documented extension subset has changed')
    font = ImageFont.truetype(BytesIO(raw_font),CELL*OVERSAMPLE)
    box,question = fallback(),make_glyph(font,'?',6)
    atlas = initial_grid(box,question)
    counts = Counter()
    records = {}
    for code, ch, width, kind in glyph_map(contract):
        if code in SPACE_CODES:
            glyph = Image.new('1',(CELL,CELL))
            counts['semanticSpace']+=1
        elif code==SYNTHETIC_EQUALS:
            glyph = approximate_equals()
            counts['originalUnicodeSymbol']+=1
        else:
            glyph = make_glyph(font,ch,width)
            counts[kind]+=1
        paste(atlas,code,glyph)
        records[code] = width
    verify_layout(atlas,box.tobytes(),question.tobytes(),records,contract)
    bits = encode_bmp(atlas)
    with Image.open(BytesIO(bits)) as decoded:
        if (decoded.size!=atlas.size or decoded.mode!='1' or decoded.tobytes()!=atlas.tobytes()):
            raise ValueError('Candidate BMP does not round-trip its full intended atlas')
    samples = []
    for ch in dict.fromkeys(''.join(SAMPLES)):
        code = int.from_bytes(ch.encode('gbk'),'big')
        row,col = slot(code)
        glyph = tile(atlas,row,col)
        samples.append({'glyph':ch,'encodingHex':f'{code:02X}','cellRowColumn':[row,col],
                        'inkBoundsLTRB':glyph.getbbox(),'maskSha256':digest(glyph.tobytes())})
    artwork = write_or_check('GBK12.bmp',bits,check)
    comparative = write_or_check('review.png',image_bytes(preview(atlas)),check)
    report = {
        'schemaVersion':1,
        'candidate':'灵葫春灯 12 像素字库',
        'nativeTarget':'res/GBK12.bmp',
        'baseFont':{'project':'Noto Sans CJK SC Regular','release':'Sans2.004','sha256':FONT_SHA,
                    'source':FONT_SOURCE,'releasePage':FONT_INFO,'license':'OFL-1.1',
                    'licenseSource':LICENSE_SOURCE,'licenseFile':'OFL-Noto-Sans-CJK.txt','licenseSha256':OFL_SHA,
                    'copyright':NOTO_COPYRIGHT,'otfRedistributed':False},
        'layoutEvidence':{'file':layout_path.name,'sha256':digest(layout_path.read_bytes())},
        'encoding':{'physicalPx':[ATLAS_W,ATLAS_H],'oneBitBottomUpMSB':True,'advancePx':[6,12],
                    'pixelOffset':62,'physicalSlotCount':TILE_COLS*TILE_ROWS},
        'rasterization':{'pillowVersion':__version__,'freeTypeVersion':features.version_module('freetype2'),
                         'oversampling':OVERSAMPLE,'threshold':THRESHOLD,
                         'baselinePx':BASELINE,'fontFamilyAsRead':font.getname()},
        'sourceGlyphMaskPixelCount':0,
        'glyphCounts':dict(counts),
        'unmappedPrivateUseSlots':contract['privateUseInkCodepointsUnverified'],
        'originalControlPixelsPreserved':False,
        'twoByteTrail7fFallbackUsesNewQuestionMark':True,
        'newMissingBoxesForUnknownOrUnassignedTwoByteSlots':2069,
        'previewSamples':samples,
        'bitmap':artwork,'preview':comparative,
        'runtimeInstalled':False,'nativeRuntimeVerified':False,'userVisualAccepted':False,
    }
    data = (json.dumps(report,ensure_ascii=False,indent=2)+'\n').encode()
    write_or_check('manifest.json',data,check)
    print(f'{len(records)} mapped slots; {sum(counts.values())-counts["semanticSpace"]} inked standard glyphs; 24768-cell 1bpp BMP exact round-trip')


if __name__=='__main__':
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('--font',type=Path,required=True,help='Official NotoSansCJKsc-Regular.otf from Sans2.004')
    cli.add_argument('--check',action='store_true')
    args=cli.parse_args()
    build(args.font,args.check)
