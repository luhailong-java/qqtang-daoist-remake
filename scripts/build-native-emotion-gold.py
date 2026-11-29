"""Plan and export the gold talisman UI face family from pinned source evidence.

Source-only planning decodes reference pixels for inspection and structural
measurements. No original RGB/alpha is exported as own artwork, no image model
is invoked, and no original program or provided client is executed or changed.
"""
import argparse
from collections import Counter, defaultdict
import hashlib
from importlib import util
import io
import json
from pathlib import Path
import zipfile

from PIL import Image, ImageDraw, __version__ as PILLOW_VERSION

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / 'assets/native-client-ui/emotion-gold-v1'
PLAN = ROOT / 'docs/native-emotion-gold-plan-20261116.json'
SOURCE_PLAN = ROOT / 'docs/NATIVE_EMOTION_PLAN_20261114.json'
ARCHIVE = ROOT / '.artifacts/reference-inputs/QQTang-Local-v1.3.4.zip'
ARCHIVE_SHA = 'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7'
PREFIX = 'QQTang-Local/runtime/client-patched/'
SOURCE_IDS = [f'{n:03}' for n in range(48, 84)] + ['086', '087']
IDENTITY = ROOT / 'assets/native-client-ui/emotion-face-reference/gold-identity.png'
PHASE_DESCRIPTIONS = {
    '048': ['湿润大眼向上看，嘴下方细长白色小O形，眉上扬', '双眼闭成向下弧，嘴仍细长白色O形',
            '重新睁开湿润眼，白色O嘴略收窄', '睁眼上望，竖小嘴更低更短', '睁眼上望，嘴缩成细小斜点', '保持湿润睁眼，嘴为另一种更靠左的小斜口'],
    '049': ['圆眼正看，两侧上挑眉，抿着露出小齿的波折笑嘴', '同一波折露齿笑，眉和瞳孔略向另一侧偏', '眼神回正，波折嘴中间略收窄'],
    '050': ['两只较小红心眼，宽白齿笑嘴', '两只红心眼膨大，白齿大笑嘴向下开得更深', '红心眼缩小，白齿笑嘴一侧向下延伸', '红心眼再次膨大，深开的白齿笑嘴'],
    '051': ['两只白色圆眼、细小深棕瞳孔，闭合短横嘴', '圆眼瞳孔向旁侧轻移，短横嘴', '圆眼瞳孔轻移，嘴中央伸出短白色竖线', '圆眼游移，中央白色竖口更长', '圆眼正看，嘴变小深棕O形'],
    '052': ['戴黑墨镜，嘴是小斜口，尚无白手遮嘴', '黑墨镜，露出张开的圆深口与白齿',
            '黑墨镜，嘴前出现横向白色手指，中央留小深色方口', '白色手指横到嘴前更高，露齿嘴被部分遮挡',
            '手指保持横向，指端向画面右侧伸长', '白手在嘴前横移，指端形状收短',
            '白手再次向画面右侧伸，嘴中央留孔', '白手在嘴前更靠下，齿口重新露出', '白手收回，回到墨镜与张开露齿嘴'],
    '053': ['眉向上拧，白眼很窄，竖向白色O嘴', '白眼睁大些，竖白O嘴大张', '两侧白眼向下拉长，O嘴较小', '白眼向下垂得更低，大竖O嘴'],
    '054': ['长睫毛大眼睁开，嘴小而微抿', '双眼半闭成下垂睫毛，嘴微抿', '重新睁开睫毛大眼，眉略改变',
            '半闭眼，左侧眼睑略低，嘴微抿', '睁眼，面颊开始有淡淡暖粉', '双眼半闭，脸颊粉红略深',
            '半闭眼，脸颊粉红继续增强', '半闭眼，粉红从颊边向里扩', '半闭眼，左右两团明显红晕', '半闭眼，双颊红晕更浓，保持小抿嘴'],
    '055': ['湿润大眼向上看，嘴是小深棕方形开口', '眼睛缩小、眼睑半垂，嘴拉成扁横开口', '双眼闭成短横线，嘴张成倾斜大口',
            '湿润大眼重新睁开，嘴缩成短浅笑口', '半垂眼，扁横口', '睁开大眼，倾斜大口',
            '半垂眼，扁嘴开口上下更厚', '闭眼，倾斜大嘴', '双眼向上拉长成竖眼，嘴斜裂并露出白齿'],
    '056': ['双眼闭合，嘴细小噘起，右上方短棕色动势线', '闭眼噘嘴，右上动势线略上移', '闭眼，噘嘴更窄，头顶短线改变倾斜',
            '闭眼小噘嘴，右上短线更靠右', '闭眼噘嘴，右上短线消失或收回，不增加额外道具'],
    '057': ['眉抬高，眼角白泪向下，红色张大哭嘴', '双泪更长，红色大哭嘴略开宽', '泪滴落到脸外下方，哭嘴保持大张',
            '两侧泪滴到更低处，嘴略收', '泪重新回到眼角，红哭嘴横向变扁', '两侧泪再伸长，大哭嘴恢复'],
    '058': ['脸染暖橙红，双眼紧闭，怒眉与下弯嘴', '橙红怒脸半睁眼，小下弯嘴', '橙红脸睁眼，眼神正看，保持不悦嘴',
            '眼睛睁大，右上出现小白汗珠', '白汗珠沿画面右侧额头下滑', '白汗珠在右太阳穴侧边变宽',
            '右侧白汗珠继续下落到眼边', '右侧汗珠拉长至面颊', '长汗滴降到右下颊侧，保留橙红脸'],
    '059': ['暖橙红怒脸，眉向内压，圆眼看前，紧闭下弯嘴，无手', '同怒脸，瞳孔轻移、嘴角略偏，无手',
            '同怒脸，嘴下方露出一点暖金手指', '暖金手从画面下方升到嘴前，指尖朝上', '一只暖金手斜竖在鼻嘴前，手指张开',
            '暖金手竖起靠近脸中线，手指更集中', '手在嘴前降低，指尖仍朝上', '手收得更低，嘴边露小金指节',
            '手消失，回到紧闭下弯嘴的红怒脸', '金手重新斜移到鼻嘴前，指端向画面左侧展开',
            '金手转到嘴正前，指尖向上靠右', '金手呈斜V状下移，嘴边仍可见手指', '手收回的另一种红怒脸，嘴角更小',
            '画面右侧出现白色手/指状物，斜向左下穿过嘴前，保留右侧棕色短端',
            '白色手/指状物向左伸得更长，靠近下唇，右侧短端升高；不要删掉白手'],
    '060': ['大眼睁开、温和弯嘴微笑', '闭眼成两条短横，仍弯嘴微笑', '重新睁眼微笑，瞳孔位置轻移',
            '再次闭眼、笑口较低', '睁眼，嘴拉成浅笑', '张开大红舌嘴，红舌垂到下方', '眨一只眼，仍张开大红舌嘴'],
    '061': ['双眼向上收紧，夸张宽大白牙板，竖向牙缝清楚；只绘这一独立图，原两位置将精确复用'],
    '062': ['湿润圆眼睁开，宽浅笑嘴', '双眼闭成弯弧，仍宽笑嘴', '睁开眼，笑嘴中央更圆', '双眼闭成另一种更低的弯弧，浅笑'],
    '063': ['湿润大眼向上看，眉端抬高，嘴角下垂忧愁', '闭眼，保持明显下垂的忧愁嘴'],
    '064': ['斜压怒眉，眼部为深色扁斜形，小抿口', '怒眉更向中心收拢，眼更窄，小抿口位置略变'],
    '065': ['睁开细长大眼，下半脸戴完整白色医用口罩，口罩挂带可见', '双眼压成窄缝，白口罩不变，不可露出嘴'],
    '066': ['紧闭怒皱眼，白色泪区在眼下，哭嘴扁开露出棕红内口', '闭眼哭，嘴略加高、泪区略加宽',
            '两眼下白泪更大，横向哭嘴张得最宽', '闭眼大哭，嘴维持大开、白泪边缘改变',
            '闭眼哭，白泪向两侧扩，内口略收', '闭眼大哭，嘴略收短，白泪仍完整保留'],
    '067': ['细长眼睁开、嘴缩成小点，白色喷出物尚未出现', '眼神轻移、嘴缩成小双瓣形',
            '脸颊鼓成两团暖红，嘴开始鼓起', '脸颊更鼓，嘴压成小棕十字口', '双眼闭紧，嘴张成占大半脸的深棕大圆口',
            '大圆口中出现白色一团，四周仍有深口边', '白色团块从大嘴向下喷，带灰色小点，超过下颊',
            '白色喷出团块下缘分叉，两侧灰点位置变化', '白色团块向下伸出两条小瓣，灰点另移',
            '白色团块下方小瓣再改变，保持喷出连着嘴', '白色喷出物向中间收拢，灰点略下移',
            '白色喷出物又扩为另一种下垂轮廓，保留独立白色物体，不画成牙齿'],
    '068': ['半闭笑眼，一只暖金手斜掩嘴，手指从左下到右上', '掩嘴手指更靠近鼻下，眼弧略改变'],
    '069': ['闭眼浅笑，两团大暖红脸颊，嘴较小', '闭眼弯笑，红颊收小、笑嘴更宽',
            '闭眼微笑，红颊偏画面左侧更亮', '闭眼宽笑，双侧红颊重新饱满'],
    '070': ['大白眼朝上，深棕小瞳孔靠上缘，嘴为小O', '眼睑半降、瞳孔仍朝上，小O嘴',
            '重新睁大上望眼，眉位置略变', '大眼继续朝上，双瞳向旁侧轻移', '上望眼更圆，口形小而稍偏'],
    '071': ['翻眼向上，嘴向画面左侧撇成斜线', '闭眼成短线，保持斜撇嘴', '上望睁眼，撇嘴角更向左下',
            '闭眼，撇嘴更短更低', '上望睁眼，嘴恢复较平的小偏口'],
    '072': ['两眼睁圆，嘴是宽扁下弯口', '宽扁嘴右侧伸出小红舌', '红舌沿嘴中段轻移，仍是歪嘴',
            '红舌在嘴中间上翘，嘴角拉宽', '红舌移到画面左半边，嘴呈反方向斜扁',
            '红舌收回，扁嘴向一侧压平', '嘴重新变为宽扁下弯口，眼神轻移',
            '嘴张成向左下倾斜的深棕大口，露红舌', '大口收为宽扁斜嘴', '再次张成斜大口，红舌位置偏另一侧', '嘴又收为另一种扁斜口'],
    '073': ['困倦半垂眼，眼白下方露细线，嘴半开', '两眼更低更窄，困嘴略收', '双眼完全闭成大片暖金眼睑，嘴小开',
            '眼闭紧成小弧，嘴斜张露一小白角', '重新半睁困眼，嘴为小O', '两眼再闭合为大块眼睑，嘴仍小O',
            '半睁困眼，双眼睑高低微差', '闭合双眼，嘴下缘另一种小开口'],
    '074': ['暖橙红脸仰望，双眼挤成向上眼睑，宽白齿紧张笑，汗未下落',
            '橙红脸双大白眼向上翻，宽白齿嘴，额心汗线开始', '双大白眼抬得更高、头顶汗线更长',
            '双大白眼回落少许，画面右侧一颗小白汗珠', '右侧汗珠变大并稍下落，眼和露齿嘴保持'],
    '075': ['暖橙脸紧闭斜眉眼，小横嘴，右上出现小白汗珠', '白汗珠滑到右侧眼旁，形状拉长',
            '白汗珠降到右下颊边，眼仍闭紧', '汗珠滑到脸外更低处，超过下颊', '汗珠消失，闭眼小抿嘴的暖橙脸'],
    '076': ['大眼上望，宽白牙大笑，嘴内深色边清楚', '眼睁得更高，宽白牙笑嘴略收窄'],
    '077': ['戴墨绿圆盔、盔左上白反光、黑墨镜，金脸侧向右，下颊有灰褐短条',
            '同盔同墨镜，脸向画面右侧再轻转，盔反光位置变小', '向右侧看的另一细小转角，墨镜下缘和灰短条略移动',
            '头稍回转，墨镜露出的金脸更少，灰短条位置上移', '头再侧转，盔左上反光延伸，灰短条略下移',
            '头回到偏右侧，右下灰短条末端出现橙色小点', '同盔墨镜，右下短条末端变为小红点；不要删盔、镜或短条，也不把它命名为已证实道具'],
    '078': ['额头戴白头带，头带中央改原创细小青玉云纹，不照搬旧黑字；眼被头带遮住，嘴向一侧撇',
            '同白头带和原创云纹，嘴改向另一侧斜撇，眉眼仍在头带下'],
    '079': ['怒眉挤眼，嘴斜向画面左下张成深棕大口', '怒眉挤眼，嘴收成扁斜口',
            '怒眉挤眼，嘴竖张成歪O，露白色牙角', '怒眉挤眼，嘴再收成另一种小扁口'],
    '080': ['圆眼上望、短偏嘴，画面右上有完整红问号', '眼神旁移、短偏嘴，右上问号稍抬高',
            '睁圆眼，右上红问号略下移、点清楚', '闭眼，右上问号仍保留', '重新睁眼，问号位置回复，嘴更短'],
    '081': ['圆眼向上，半开小横嘴，未抬手', '眼神向中间轻移，小横嘴', '双眼再旁移，小横嘴略窄',
            '眼神回正、嘴短开，手尚未到鼻前', '两眼看向中间，一根暖金手指从下方竖到鼻嘴前，手掌完整保留'],
    '082': ['戴小暖棕帽，压眉闭眼，扁横嘴，帽角朝画面左', '同帽，双眉立起成短竖弯，眼更紧，嘴微撇',
            '同帽，双眉向另一侧斜挑，扁嘴更短'],
    '083': ['暖金脸紧皱眉，斜张大嘴并露出不齐白齿，嘴向画面右侧偏', '皱眉歪笑口向另一侧偏，白齿仍露',
            '皱眉大嘴再次右偏，牙齿位置改变', '歪笑嘴左偏，内口更深', '歪笑嘴回右偏，口缘较高',
            '皱眉左偏歪笑，齿列更靠中间', '歪笑嘴右偏、牙齿另一种排列', '歪笑嘴左偏、白齿角更低',
            '嘴忽然张得更宽更高，脸仍暖金', '张口扩成深棕大方口，白齿在下缘',
            '脸转暖橙，皱眉大开口与下缘白齿', '脸变更深橙红，保持同一头大小与大开口',
            '脸更红，口形横向略收', '整脸鲜红，皱眉大口，白齿下沉', '最红怒笑脸，口部再收扁，作为爆裂前一瞬',
            '同脸已经爆开，红橙外轮廓分成上下与两侧碎片，中间透明，嘴/齿亦破碎；禁止完整脸',
            '爆散碎片进一步向上和两侧分开，只有碎弧和短棕口残片，禁止完整圆脸',
            '只剩共同逻辑画布y5..14中间的一条红橙碎片带，稀疏小片与棕色残片，整体高约9/20；禁止完整脸或上弧',
            '最终只有共同画布y8..13的一条更低更薄红橙小碎片带，高约5/20，几乎无棕口残片；不能放大碎片填格'],
    '086': ['共同20×19逻辑画布最下方只露半脸：头顶与眼睛位于y10..19，下半脸/嘴/下巴被下缘裁掉；上方空，不能画完整脸缩小代替',
            '同一半露脸只在共同画布下部y12..19可见，画面右上有落下的灰色木槌头与棕色斜柄，眼睛睁开，嘴下巴仍在裁窗外',
            '灰色木槌头已落到半脸头顶上方，柄伸向画面右侧；下缘半脸挤眼皱眉，不能露完整圆脸'],
    '087': ['圆眼看向旁侧，一只暖金手在画面左边竖指靠近嘴唇，含笑嘴', '同手指移得更靠脸中央，笑嘴角及眼神轻改，完整手不能丢'],
}
spec = util.spec_from_file_location('gold_emotion_codec', ROOT / 'scripts/native-ui-format.py')
codec = util.module_from_spec(spec)
spec.loader.exec_module(codec)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def ref(path, expected=None):
    resolved = path.resolve(strict=True)
    if not resolved.is_relative_to(ROOT):
        raise ValueError('Input escapes project')
    record = {'file': resolved.relative_to(ROOT).as_posix(), 'sha256': sha(resolved.read_bytes())}
    if expected is not None and record['sha256'] != expected:
        raise ValueError('Input identity changed')
    return record


def save(path, data, check=False):
    resolved = path.resolve()
    if resolved != PLAN.resolve() and not resolved.is_relative_to(HERE.resolve()):
        raise ValueError('Output escapes isolated gold batch')
    for parent in (path, *path.parents):
        if parent == ROOT:
            break
        if parent.exists() and (parent.is_symlink() or parent.is_junction()):
            raise ValueError('Output traverses link')
    if check:
        if path.read_bytes() != data:
            raise ValueError(f'Gold batch replay differs: {path}')
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)


def save_json(path, value, check=False):
    save(path, (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode('utf-8'), check)


def save_png(path, image, check=False):
    stream = io.BytesIO()
    image.save(stream, format='PNG', optimize=True)
    save(path, stream.getvalue(), check)


def source_data():
    original_plan = json.loads(SOURCE_PLAN.read_bytes())
    records = {r['sourceId']: r for r in original_plan['resources'] if r['sourceId'] in SOURCE_IDS}
    if sorted(records) != SOURCE_IDS or original_plan['sourceArchive']['sha256'] != ARCHIVE_SHA:
        raise ValueError('Gold source planning scope differs')
    with ARCHIVE.open('rb') as stream:
        if hashlib.file_digest(stream, 'sha256').hexdigest() != ARCHIVE_SHA:
            raise ValueError('Pinned ZIP changed')
    sources, unique, by_pixels = [], [], {}
    with zipfile.ZipFile(ARCHIVE) as archive:
        for source_id in SOURCE_IDS:
            record = records[source_id]
            member = PREFIX + record['nativePath']
            raw = archive.read(member)
            if sha(raw) != record['sourceSha256']:
                raise ValueError('Gold original IMG hash differs')
            metadata, _ = codec.reader.inspect_dimg(raw, metadata_only=True)
            if (not metadata['strictDeclaredStructureAccepted'] or metadata['trailingByteLength']
                    or metadata['frameCount'] != record['sourcePositions']
                    or metadata['declaredCanvas'] != record['declaredCanvas']):
                raise ValueError('Gold original declaration differs')
            frames = []
            for frame, expected in zip(metadata['frames'], record['frames'], strict=True):
                if (frame['empty'] or frame['pixelMode'] != 3 or
                        (frame['index'], frame['width'], frame['height'], frame['frameOffset']) !=
                        (expected['index'], expected['width'], expected['height'], expected['frameOffset'])):
                    raise ValueError('Gold native frame structure differs')
                image = codec.decode_native_frame(raw, frame)
                if sha(image.tobytes()) != expected['rgbaSha256']:
                    raise ValueError('Gold native decoded RGBA differs')
                key = (image.size, image.tobytes())
                if key not in by_pixels:
                    unique_id = f'gold-{len(unique):03}'
                    by_pixels[key] = unique_id
                    unique.append({'uniqueId': unique_id, 'sourceId': source_id,
                                   'representativeSourceFrameIndex': frame['index'],
                                   'sourceSize': list(image.size), 'sourceFrameOffset': frame['frameOffset'],
                                   'sourceDecodedRgbaSha256': sha(image.tobytes()), 'sourceImage': image,
                                   'sourceFramePositions': []})
                unique_id = by_pixels[key]
                binding = {'sourceId': source_id, 'sourceFrameIndex': frame['index'],
                           'sourceFrameOffset': frame['frameOffset'], 'sourceSize': list(image.size)}
                next(u for u in unique if u['uniqueId'] == unique_id)['sourceFramePositions'].append(binding)
                frames.append({**binding, 'uniqueId': unique_id, 'sourceDecodedRgbaSha256': sha(image.tobytes())})
            sources.append({'sourceId': source_id, 'nativePath': record['nativePath'],
                            'sourceSha256': sha(raw), 'sourceArchiveMember': member,
                            'metadata': metadata, 'sourcePlanningRecord': record, 'frames': frames})
    if len(unique) != 218 or sum(len(s['frames']) for s in sources) != 252:
        raise ValueError(f'Expected 218 independent paintings / 252 positions, got {len(unique)}')
    return sources, unique


def contact(unique, columns=8, background='#eee6d4', foreground='#173e36'):
    cell_w, cell_h = 160, 160
    rows = (len(unique) + columns - 1) // columns
    sheet = Image.new('RGB', (columns * cell_w, rows * cell_h), background)
    draw = ImageDraw.Draw(sheet)
    for index, record in enumerate(unique):
        image = record['sourceImage']
        x, y = index % columns * cell_w, index // columns * cell_h
        large = image.resize((image.width * 5, image.height * 5), Image.Resampling.NEAREST)
        sheet.paste(large, (x + (cell_w - large.width) // 2, y + 32), large)
        draw.text((x + 5, y + 5), f'{record["uniqueId"]} {record["sourceId"]} f{record["representativeSourceFrameIndex"]}', fill=foreground)
        draw.text((x + 5, y + 135), f'{image.width}x{image.height} off{record["sourceFrameOffset"]}', fill=foreground)
    return sheet


def generation_jobs(unique, check):
    identity_ref = ref(IDENTITY)
    style_refs = [ref(ROOT / 'references/image/01-mail-event.png'), ref(ROOT / 'references/image/team-ui-v2.png')]
    phase_indices = defaultdict(int)
    for item in unique:
        source_id = item['sourceId']
        index = phase_indices[source_id]
        descriptions = PHASE_DESCRIPTIONS[source_id]
        if index >= len(descriptions):
            raise ValueError(f'Missing individually inspected description: {source_id}')
        item['staticVisualDescription'] = descriptions[index]
        item['descriptionEvidence'] = 'All source positions decoded from pinned ZIP and inspected in the actual source-contact image; shape description, not a proven runtime name or timing'
        phase_indices[source_id] += 1
    if any(phase_indices[source_id] != len(PHASE_DESCRIPTIONS[source_id]) for source_id in SOURCE_IDS):
        raise ValueError('Description count differs from source unique frame count')
    jobs = []
    for batch in range(10):
        group = unique[batch * 24:(batch + 1) * 24]
        columns, rows = (6, 4) if len(group) == 24 else (2, 1)
        source_contact = ref(HERE / 'job-source-contacts' / f'job-{batch + 1:02}.png')
        cells = [{key: value for key, value in item.items() if key != 'sourceImage'}
                 | {'cellIndex': slot, 'gridColumn': slot % columns, 'gridRow': slot // columns,
                    'nativeTimingMs': None, 'sourcePixelsOrAlphaArePaintInput': False}
                 for slot, item in enumerate(group)]
        lines = [f'第{slot + 1}格（参考图对应{item["uniqueId"]}，{item["sourceId"]}源位{item["representativeSourceFrameIndex"]}）：{item["staticVisualDescription"]}。'
                 for slot, item in enumerate(group)]
        prompt = (
            f'为原创《灵葫大作战》制作道家Q版UI表情贴纸原画图集，精确{columns}列×{rows}行，共{len(group)}格，按行优先。'
            '第一张附件是统一原创“暖金小符灵”身份母图：暖杏金圆团脸，额心一枚小朱砂菱形符点，'
            '象牙米白浅云纹、深棕眼口、柔和精细手绘，真正圆润而不塑料。无耳、无身体、无放射太阳光芒、'
            '不是金币也不是太阳，不要添加手臂或道具，只有下面明确需要的手/汗/帽/喷出物等才画。'
            '身份图的普通笑脸只负责外形与材质；每格眼口必须按该格要求改变，不能固定身份图的默认笑脸。'
            '第二、三张附件只负责已经确认的道家Q版画法：玉绿、象牙白、暖金、细腻温润手绘。'
            '第四张旧图是本批相位对应图，只参考各格的动作结构、眼口开闭、瞳孔方向、配件位置和碎片演进，'
            '不复制旧画风、旧RGB或旧Alpha，不画标签、编号、字、水印或背景。\n\n'
            '真正RGBA全透明背景。各格等大，每格全部可见部件明确归属自己的格，不跨格，四周至少20%透明留白。'
            '全部普通圆脸同一机位、相同头大小、相同中心和光线；眼口动作发生在同一脸上，不可把脸整体缩放冒充动作。'
            '头上符点在普通脸保持；如果帽/盔/头带本来遮住额头，允许真实遮住，不能把符点乱移。'
            '每个源位代表不同的眼口、手或效果几何，都需独立按图画，不能复制一张静图凑格。'
            '原图只有细微变化的格，也必须保留眼睑、嘴角、指尖、汗滴或短条末端的对应差别。'
            '整体在20像素左右仍需清晰可辨；不用密集纹理代替动作。\n\n'
            + '\n'.join(lines)
            + '\n\n爆散或半脸是明确例外：只画该相位可见的碎片/半脸部分，不补成完整圆脸；'
            '碎片状态保持共同未爆脸的比例，不把小残片放大填格。086的半脸和槌头按给定共同逻辑坐标'
            '布置，仅露下缘裁窗中的头顶与眼睛，嘴/下巴在画幅之外；不能把完整脸缩进半脸窗。'
            '这批是UI表情相位，不是worldRoleId角色动作；不臆造帧率、循环、口头语义或游戏状态。\n')
        prompt_path = HERE / 'prompts' / f'job-{batch + 1:02}.txt'
        save(prompt_path, prompt.encode('utf-8'), check)
        jobs.append({'jobId': f'gold-{batch + 1:02}', 'motherOutput': f'assets/native-client-ui/emotion-gold-v1/mother-gold-{batch + 1:02}.png',
                     'generationRecordOutput': f'assets/native-client-ui/emotion-gold-v1/mother-gold-{batch + 1:02}.png.generation.json',
                     'grid': {'columns': columns, 'rows': rows, 'cellCount': len(group), 'order': 'row-major'},
                     'prompt': ref(prompt_path), 'referencesInActualAttachmentOrder': [identity_ref, *style_refs, source_contact],
                     'cells': cells, 'transparent_background': True, 'generationInvokedByThisScript': False,
                     'requiresActualBuiltinGeneration': True, 'actualModel': None, 'actualQuality': None,
                     'nativeTimingMs': None, 'visualAccepted': False, 'nativeRuntimeVerified': False})
    result = {'schemaVersion': 1, 'scope': 'Ten exact independent builtin image jobs for 218 inspected gold UI face rasters',
              'sourcePlan': ref(SOURCE_PLAN), 'sourceBindings': ref(HERE / 'source-bindings.json'),
              'identity': identity_ref, 'identityProvenance': ref(Path(str(IDENTITY) + '.provenance.json')),
              'sourceResources': 38, 'sourcePositions': 252, 'independentPaintingsRequired': 218,
              'jobCount': 10, 'jobCells': [24] * 9 + [2], 'jobs': jobs,
              'sourceExactPixelAliasesWillReuseOwnRasterWithoutRemovingPositions': True,
              'noGenericFaceOrStaticPlaceholderAllowed': True, 'sourceTimingVerified': False,
              'nativeRuntimeVerified': False, 'visualAccepted': False, 'allEmotionArtComplete': False}
    save_json(HERE / 'generation-jobs.json', result, check)
    return result


def empty_corridor_cut(length, nominal, radius, is_empty):
    """Move a grid ownership boundary only through a measured empty corridor."""
    low, high = max(1, nominal - radius), min(length - 1, nominal + radius)
    empty = [position for position in range(low, high + 1) if is_empty(position)]
    runs = []
    for position in empty:
        if runs and position == runs[-1][-1] + 1:
            runs[-1].append(position)
        else:
            runs.append([position])
    permitted = [run for run in runs if len(run) >= 5]
    if not permitted:
        raise ValueError(f'No five-pixel alpha>=8 empty ownership corridor near {nominal}')
    # Use the nominal grid when it has two empty pixels on both sides.
    for run in permitted:
        if run[0] + 2 <= nominal <= run[-1] - 2:
            return nominal, [run[0], run[-1] + 1]
    run = min(permitted, key=lambda value: min(abs(nominal - value[0]), abs(nominal - value[-1])))
    return (run[0] + run[-1]) // 2, [run[0], run[-1] + 1]


def inspect_mother(job):
    path = ROOT / job['motherOutput']
    generation_path = ROOT / job['generationRecordOutput']
    original_mother, original_generation = path, generation_path
    selection_path = HERE / 'selected-mothers.json'
    selection = None
    if selection_path.is_file():
        selection = json.loads(selection_path.read_bytes()).get('overrides', {}).get(job['jobId'])
        if selection:
            path = ROOT / selection['mother']['file']
            generation_path = ROOT / selection['generationRecord']['file']
            ref(path, selection['mother']['sha256'])
            ref(generation_path, selection['generationRecord']['sha256'])
    generation = json.loads(generation_path.read_bytes())
    mother_ref, generation_ref = ref(path), ref(generation_path)
    if (generation['file'], generation['sha256']) != (mother_ref['file'], mother_ref['sha256']):
        raise ValueError('Gold mother differs from actual generation record')
    columns, rows = job['grid']['columns'], job['grid']['rows']
    cells, cut_proofs = [], []
    with Image.open(path) as mother:
        alpha_extrema = mother.getchannel('A').getextrema() if mother.mode == 'RGBA' else None
        if (mother.mode != 'RGBA' or alpha_extrema[0] != 0 or alpha_extrema[1] < 200
                or [mother.width, mother.height] != generation['nativeSize']):
            raise ValueError('Gold mother needs real RGBA alpha and recorded native dimensions')
        visible = mother.getchannel('A').point(lambda alpha: 255 if alpha >= 8 else 0)
        ycuts = [0]
        for row in range(1, rows):
            nominal = round(row * mother.height / rows)
            cut, corridor = empty_corridor_cut(mother.height, nominal, max(4, round(mother.height / rows * .2)),
                         lambda y: visible.crop((0, y, mother.width, y + 1)).getbbox() is None)
            ycuts.append(cut)
            cut_proofs.append({'axis': 'y', 'nominal': nominal, 'actual': cut, 'emptyCorridor': corridor})
        ycuts.append(mother.height)
        if ycuts != sorted(set(ycuts)):
            raise ValueError('Gold row ownership boundaries overlap')
        for row in range(rows):
            xcuts = [0]
            for column in range(1, columns):
                nominal = round(column * mother.width / columns)
                cut, corridor = empty_corridor_cut(mother.width, nominal, max(4, round(mother.width / columns * .2)),
                           lambda x: visible.crop((x, ycuts[row], x + 1, ycuts[row + 1])).getbbox() is None)
                xcuts.append(cut)
                cut_proofs.append({'axis': 'x', 'row': row, 'nominal': nominal, 'actual': cut, 'emptyCorridor': corridor})
            xcuts.append(mother.width)
            if xcuts != sorted(set(xcuts)):
                raise ValueError('Gold column ownership boundaries overlap')
            for column in range(columns):
                slot = row * columns + column
                expected = job['cells'][slot]
                rect = [xcuts[column], ycuts[row], xcuts[column + 1], ycuts[row + 1]]
                nominal = [round(column * mother.width / columns), round(row * mother.height / rows),
                           round((column + 1) * mother.width / columns), round((row + 1) * mother.height / rows)]
                cell = mother.crop(tuple(rect))
                bbox = cell.getchannel('A').point(lambda a: 255 if a >= 8 else 0).getbbox()
                if bbox is None or min(bbox[0], bbox[1], cell.width - bbox[2], cell.height - bbox[3]) < 2:
                    raise ValueError(f'Gold slot {slot} has no complete subject or visible edge spill')
                content = cell.crop(bbox)
                old_histogram, new_histogram = cell.getchannel('A').histogram(), content.getchannel('A').histogram()
                if sum(old_histogram[8:]) != sum(new_histogram[8:]):
                    raise ValueError('Gold content crop discards alpha>=8 pixels')
                cells.append({'uniqueId': expected['uniqueId'], 'jobId': job['jobId'], 'cellIndex': slot,
                              'mother': mother_ref, 'generationRecord': generation_ref,
                              'nominalCellRectLTRB': nominal, 'ownershipCellRectLTRB': rect,
                              'contentRectWithinOwnershipCellLTRB': list(bbox), 'image': content,
                              'wholeOwnershipCell': cell,
                              'visibleAlphaAtLeast8DiscardedPixels': 0,
                              'below8AlphaPixelCountOutsideContent': sum(old_histogram[1:8]) - sum(new_histogram[1:8]),
                              'nominalCellUniformUnitPx': min(nominal[2] - nominal[0], nominal[3] - nominal[1]),
                              'alphaBoundThreshold': 8, 'visibleComponentFilterApplied': False})
    if len(cells) != job['grid']['cellCount']:
        raise ValueError('Gold exact painted slot count differs')
    return cells, {'jobId': job['jobId'], 'mother': mother_ref, 'generationRecord': generation_ref,
                   'originalJobMother': ref(original_mother), 'originalJobGenerationRecord': ref(original_generation),
                   'selectedRepairOverride': selection,
                   'originalFailedMotherWasNotRetrospectivelyPassed': selection is not None,
                   'visibleAlphaThreshold': 8, 'ownershipCutProofs': cut_proofs,
                   'nativeSize': generation['nativeSize'], 'cellCount': len(cells),
                   'allVisibleComponentsPreserved': True, 'visualAccepted': False}


def audit_mothers(jobs):
    result = []
    for job in jobs['jobs']:
        if not (ROOT / job['motherOutput']).is_file() or not (ROOT / job['generationRecordOutput']).is_file():
            result.append({'jobId': job['jobId'], 'status': 'waiting-for-actual-mother-and-generation-record'})
            continue
        try:
            cells, proof = inspect_mother(job)
            result.append({'jobId': job['jobId'], 'status': 'gutter-gate-passed', 'cellCount': len(cells),
                           'adjustedCutCount': sum(cut['nominal'] != cut['actual'] for cut in proof['ownershipCutProofs'])})
        except (ValueError, KeyError, OSError) as error:
            result.append({'jobId': job['jobId'], 'status': 'requires-repair-or-explicit-ownership-evidence', 'error': str(error)})
    return result


def export_native(sources, unique, jobs, check):
    helper_spec = util.spec_from_file_location('gold_paint_evidence', ROOT / 'scripts/build-native-emotion-symbols.py')
    helper = util.module_from_spec(helper_spec)
    helper_spec.loader.exec_module(helper)
    cells, mother_proofs, verified = {}, [], {}
    for job in jobs['jobs']:
        extracted, proof = inspect_mother(job)
        mother_proofs.append(proof)
        for entry in extracted:
            path = HERE / 'painted-cells' / f'{entry["uniqueId"]}.png'
            save_png(path, entry['image'], check)
            entry['artwork'] = ref(path)
            cells[entry['uniqueId']] = entry
        for evidence in helper.evidence({'generationRecord': proof['generationRecord'],
                                         'sourceRecord': proof['originalJobGenerationRecord']}):
            verified[evidence['file']] = evidence
    if set(cells) != {u['uniqueId'] for u in unique}:
        raise ValueError('Every independent source raster needs exactly one own painting')
    save_json(HERE / 'mother-gutter-audit.json', {'schemaVersion': 1, 'items': mother_proofs,
                    'visibleAlphaThreshold': 8, 'imageModelInvoked': False, 'visualAccepted': False}, check)
    cutout_records = []
    for entry in cells.values():
        record = {key: value for key, value in entry.items() if key not in {'image', 'wholeOwnershipCell'}}
        cutout_records.append(record)
        save_json(HERE / 'painted-cells' / f'{entry["uniqueId"]}.png.provenance.json', record, check)
    save_json(HERE / 'painted-cells.json', {'schemaVersion': 1, 'items': cutout_records,
                    'sourceRgbOrAlphaCopied': False, 'newModelGeneration': False}, check)
    indexed_unique = {u['uniqueId']: u for u in unique}
    source_items, items, unique_native = [], [], {}
    registration_proofs = []
    with zipfile.ZipFile(ARCHIVE) as archive:
        for source in sources:
            source_id = source['sourceId']
            source_unique = [u for u in unique if u['sourceId'] == source_id]
            frame_by_index = {frame['index']: frame for frame in source['metadata']['frames']}
            min_x = min(f['frameOffset'][0] for f in source['metadata']['frames'])
            min_y = min(f['frameOffset'][1] for f in source['metadata']['frames'])
            max_x = max(f['frameOffset'][0] + f['width'] for f in source['metadata']['frames'])
            max_y = max(f['frameOffset'][1] + f['height'] for f in source['metadata']['frames'])
            root = [(min_x + max_x) / 2, (min_y + max_y) / 2]
            scales = []
            for u in source_unique:
                entry = cells[u['uniqueId']]
                frame = frame_by_index[u['representativeSourceFrameIndex']]
                # Sparse burst residues and the half-face crop are registered as
                # fragments below. They cannot determine the full-face scale.
                if source_id == '083' and frame['index'] in (17, 18):
                    continue
                if source_id == '086' and frame['index'] == 0:
                    continue
                rect, bbox, nominal = (entry[k] for k in ('ownershipCellRectLTRB', 'contentRectWithinOwnershipCellLTRB', 'nominalCellRectLTRB'))
                unit = entry['nominalCellUniformUnitPx']
                center = [(nominal[0] + nominal[2]) / 2, (nominal[1] + nominal[3]) / 2]
                bounds = [(rect[0] + bbox[0] - center[0]) / unit,
                          (rect[1] + bbox[1] - center[1]) / unit,
                          (rect[0] + bbox[2] - center[0]) / unit,
                          (rect[1] + bbox[3] - center[1]) / unit]
                window = [*frame['frameOffset'], frame['frameOffset'][0] + frame['width'], frame['frameOffset'][1] + frame['height']]
                if bounds[0] >= 0 or bounds[1] >= 0 or bounds[2] <= 0 or bounds[3] <= 0:
                    raise ValueError(f'{source_id}: face/effect composition is not around the common cell registration')
                scales.extend([(root[0] - window[0]) / -bounds[0], (root[1] - window[1]) / -bounds[1],
                               (window[2] - root[0]) / bounds[2], (window[3] - root[1]) / bounds[3]])
            if not scales or min(scales) <= 0:
                raise ValueError('No positive shared registered scale')
            shared_scale = min(scales) * .96
            pictures, operations = {}, {}
            for u in source_unique:
                entry = cells[u['uniqueId']]
                frame = frame_by_index[u['representativeSourceFrameIndex']]
                content, unit = entry['image'], entry['nominalCellUniformUnitPx']
                rect, bbox, nominal = (entry[k] for k in ('ownershipCellRectLTRB', 'contentRectWithinOwnershipCellLTRB', 'nominalCellRectLTRB'))
                window = [*frame['frameOffset'], frame['frameOffset'][0] + frame['width'], frame['frameOffset'][1] + frame['height']]
                scale = shared_scale / unit
                fragment = source_id == '083' and frame['index'] in (17, 18)
                half_face = source_id == '086' and frame['index'] == 0
                if fragment or half_face:
                    ratio = content.height / content.width
                    limit = .65 if half_face else (.6 if frame['index'] == 17 else .4)
                    if ratio > limit:
                        raise ValueError(f'{source_id} f{frame["index"]}: partial/burst artwork resembles a full face; ratio {ratio} > {limit}')
                    scale = min(scale, frame['width'] / content.width, frame['height'] / content.height)
                extent = (max(1, round(content.width * scale)), max(1, round(content.height * scale)))
                painted = content.convert('RGBa').resize(extent, Image.Resampling.LANCZOS).convert('RGBA')
                if fragment or half_face:
                    position = [round((window[0] + window[2] - extent[0]) / 2),
                                round((window[1] + window[3] - extent[1]) / 2)]
                else:
                    cell_center = [(nominal[0] + nominal[2]) / 2, (nominal[1] + nominal[3]) / 2]
                    position = [round(root[0] + (rect[0] + bbox[0] - cell_center[0]) * scale),
                                round(root[1] + (rect[1] + bbox[1] - cell_center[1]) * scale)]
                # Render to one source-registered coordinate space, then take the
                # original raw frame's window. Padding makes alpha-loss checks
                # observe any out-of-window pixels rather than hiding them.
                pad = 8
                canvas = Image.new('RGBA', (max_x - min_x + 2 * pad, max_y - min_y + 2 * pad))
                canvas.alpha_composite(painted, (position[0] - min_x + pad, position[1] - min_y + pad))
                crop = [window[0] - min_x + pad, window[1] - min_y + pad,
                        window[2] - min_x + pad, window[3] - min_y + pad]
                native_picture = canvas.crop(tuple(crop))
                visible_before = sum(painted.getchannel('A').histogram()[8:])
                visible_after = sum(native_picture.getchannel('A').histogram()[8:])
                if visible_before != visible_after:
                    raise ValueError(f'{source_id} f{frame["index"]}: original registered window clips visible own components')
                unique_native[u['uniqueId']] = native_picture
                operations[u['uniqueId']] = {'paintedCell': entry['artwork'], 'mother': entry['mother'],
                      'generationRecord': entry['generationRecord'], 'sharedNormalizedScalePerResource': shared_scale,
                      'nominalCellUniformUnitPx': unit, 'actualUniformScaleFromPaintedPixels': scale,
                      'commonSourceRawExtentLTRB': [min_x, min_y, max_x, max_y], 'commonRegistrationOrigin': root,
                      'registeredOwnContentPlacementPx': position, 'scaledSize': list(extent),
                      'sourceRawWindowLTRB': window, 'sourceFrameOffsetPreserved': frame['frameOffset'],
                      'sourceSizePreserved': [frame['width'], frame['height']],
                      'resampler': 'premultiplied-alpha LANCZOS', 'visibleAlphaAtLeast8ClippedPixels': visible_before - visible_after,
                      'sparseResidueNeverEnlargedBeyondFullFaceScale': fragment,
                      'halfFaceArtworkOnlyAndCommonCanvasCrop': half_face,
                      'sourceRgbReused': False, 'sourceAlphaReused': False,
                      'registrationIsKnownRuntimeAnchor': False, 'newModelGeneration': False}
            for binding in source['frames']:
                # Exact source-pixel aliases reuse an identical own raster even
                # when their raw offsets differ (061). Never collapse positions.
                pictures[binding['sourceFrameIndex']] = unique_native[binding['uniqueId']]
            original = archive.read(source['sourceArchiveMember'])
            if sha(original) != source['sourceSha256']:
                raise ValueError('Gold source changed before encoding')
            output, _, decoded = codec.replace_frames(original, pictures)
            cursor = 0
            for frame in source['metadata']['frames']:
                start = frame['pixelDataOffset']
                if original[cursor:start] != output[cursor:start]:
                    raise ValueError('Gold DIMG nonpixel source bytes changed')
                cursor = start + frame['pixelByteLength']
            if len(output) != len(original) or original[cursor:] != output[cursor:] or output == original:
                raise ValueError('Gold native extent/suffix changed or original pixels reused')
            patch = HERE / 'patch' / source['nativePath']
            save(patch, output, check)
            bindings = {f['sourceFrameIndex']: f for f in source['frames']}
            frames, own_by_unique, decoded_unique = [], {}, {}
            for native, image in decoded:
                index = native['index']
                unique_id = bindings[index]['uniqueId']
                if unique_id in own_by_unique and own_by_unique[unique_id] != image.tobytes():
                    raise ValueError('Exact source raster alias lost in own native output')
                own_by_unique[unique_id] = image.tobytes()
                decoded_unique[unique_id] = sha(image.tobytes())
                path = HERE / 'decoded' / source_id / f'frame-{index:03}.png'
                save_png(path, image, check)
                unique_native[unique_id] = image
                representative_index = indexed_unique[unique_id]['representativeSourceFrameIndex']
                operation = {**operations[unique_id], 'representativeSourceFrameIndex': representative_index,
                             'targetSourceFrameIndex': index,
                             'exactSourceRasterAliasReused': index != representative_index,
                             'targetSourceFrameOffsetPreserved': native['frameOffset']}
                if index != representative_index:
                    operation['representativeSourceRawWindowLTRB'] = operation.pop('sourceRawWindowLTRB')
                    operation['representativeSourceFrameOffset'] = operation.pop('sourceFrameOffsetPreserved')
                    operation['targetSourceRawWindowLTRB'] = [*native['frameOffset'],
                            native['frameOffset'][0] + native['width'], native['frameOffset'][1] + native['height']]
                    operation['sourceExactPixelAliasReusedWithoutRepositioningRaster'] = True
                frames.append({**ref(path), 'index': index, 'sourceFrameIndex': index, 'empty': False,
                               'width': native['width'], 'height': native['height'], 'pixelMode': native['pixelMode'],
                               'frameOffset': native['frameOffset'], 'uniquePaintedRasterId': unique_id,
                               'decodedRgbaSha256': sha(image.tobytes()), 'alphaExtrema': list(image.getchannel('A').getextrema()),
                               'derivedFrom': operation, 'sourceFrameDurationMs': None})
            if len(set(decoded_unique.values())) != len(source_unique):
                raise ValueError(f'{source_id}: distinct source states collapse after native encoding; repair actual painting')
            registration_proofs.append({'sourceId': source_id, 'sharedNormalizedScale': shared_scale,
                                        'sourcePositionsRetained': len(frames), 'ownIndependentNativeRasters': len(decoded_unique),
                                        'sourceExactRgbaAliasesPreserved': True, 'runtimeAnchorKnown': False})
            source_items.append({key: value for key, value in source.items() if key != 'frames'})
            items.append({**ref(patch), 'nativePath': source['nativePath'], 'sourceId': source_id,
                          'sourceSha256': source['sourceSha256'], 'sourceLoose': True, 'sourcePacked': False,
                          'sourceDeclaredCanvas': source['metadata']['declaredCanvas'], 'frames': frames,
                          'verifiedPaintEvidenceFiles': [verified[key] for key in sorted(verified)],
                          'sourceAlphaReused': False, 'sourcePixelsReused': False, 'technicalFormatVerified': True,
                          'nonpixelSourceBytesPreserved': True, 'sourceFrameOrderPreserved': True,
                          'sourceFrameDurationMs': None, 'nativeTimingVerified': False,
                          'nativeRuntimeVerified': False, 'visualAccepted': False, 'accepted': False})
    global_unique_rasters = len({(image.size, image.tobytes()) for image in unique_native.values()})
    if global_unique_rasters != 218:
        raise ValueError(f'Independent source raster states collapsed across resources: {global_unique_rasters}/218 own native rasters')
    contract_path = HERE / 'source-contract.json'
    save_json(contract_path, {'schemaVersion': 1, 'sourceArchiveSha256': ARCHIVE_SHA, 'sourceArchive': ref(ARCHIVE),
                    'sourcePlan': ref(SOURCE_PLAN), 'sourceBindings': ref(HERE / 'source-bindings.json'),
                    'items': source_items, 'sourceArchiveExecuted': False, 'providedClientMutated': False,
                    'nativeRuntimeVerified': False, 'visualAccepted': False}, check)
    previews = []
    for job in jobs['jobs']:
        painted = [{**indexed_unique[cell['uniqueId']], 'sourceImage': unique_native[cell['uniqueId']]} for cell in job['cells']]
        path = HERE / 'native-contacts' / f'{job["jobId"]}.png'
        light = contact(painted, columns=job['grid']['columns'])
        dark = contact(painted, columns=job['grid']['columns'], background='#173e36', foreground='#fff4df')
        combined = Image.new('RGB', (light.width, light.height + dark.height))
        combined.paste(light, (0, 0))
        combined.paste(dark, (0, light.height))
        save_png(path, combined, check)
        previews.append(ref(path))
    manifest = {'schemaVersion': 1, 'scope': 'Thirty-eight original gold talisman chat faces / 252 source positions',
                'sourceContract': ref(contract_path), 'items': items, 'sourceIds': SOURCE_IDS,
                'convertedNativeResourceCount': 38, 'sourcePositions': 252, 'independentOwnPaintings': 218,
                'independentOwnNativeRastersVerified': global_unique_rasters,
                'sourceExactPixelAliasesPreservedWithoutRemovingPositions': True,
                'generationJobs': ref(HERE / 'generation-jobs.json'), 'sourceArtworkGeneration': [p['generationRecord'] for p in mother_proofs],
                'selectedMotherRegistry': ref(HERE / 'selected-mothers.json') if (HERE / 'selected-mothers.json').is_file() else None,
                'motherGutterAudit': ref(HERE / 'mother-gutter-audit.json'), 'paintedCellRegistry': ref(HERE / 'painted-cells.json'),
                'registrationProofs': registration_proofs, 'nativePreviews': previews,
                'nativeBuildInvokesImageModel': False, 'art_source': 'host_image', 'exportDensity': 1,
                'pillowVersion': PILLOW_VERSION, 'sourceAlphaReused': False, 'sourcePixelsReused': False,
                'nativeFrameStructurePreserved': True, 'nonpixelSourceBytesPreserved': True,
                'converterSources': [ref(Path(__file__).resolve()), ref(ROOT / 'scripts/native-ui-format.py'),
                                     ref(ROOT / 'scripts/inspect-reference-dimg.py'), ref(ROOT / 'scripts/build-native-emotion-symbols.py')],
                'sourceTimingVerified': False, 'sourceFrameDurationMs': None, 'nativeRuntimeVerified': False,
                'visualAccepted': False, 'accepted': False, 'installedToClient': False, 'providedClientMutated': False,
                'allEmotionArtComplete': False, 'allUiArtComplete': False, 'fullGameArtComplete': False}
    save_json(HERE / 'manifest.json', manifest, check)
    save(HERE / 'README.md', (
        '# 暖金小符灵原生聊天表情候选\n\n'
        'normal048–083与086/087共38个原生IMG、252个原始位置，按精确RGBA及尺寸压紧为218张独立新绘画。'
        '9张6×4母图与1张2×1母图均通过内置生图生成；本脚本只做核验、切片、注册和原生编码，不调用模型。'
        '统一身份来自emotion-face-reference/gold-identity.png：暖杏金团脸、朱砂菱形符点、云纹、深棕眼口，'
        '这是UI表情，不绑定worldRoleId。实际模型/质量以各真实generation记录为准，未披露仍为空。\n\n'
        '每个不同源像素状态都有独立母图槽，218种在原生量化后也各不相同。34个重复位置仍按原索引保留，'
        '只对原本精确相同的RGBA复用自有像素：包括061两位同图但原raw offset不同，'
        '074的17位/5图、077的17位/7图、059的24位/15图。不同offset绝不删除或合并。\n\n'
        '每resource普通相位使用同一资源缩放与共同坐标，原生窗口按原raw offset裁取，'
        '原DIMG声明、帧数、帧尺寸、顺序、模式和全部非像素字节保留。自有图保持真实Alpha，'
        '不复制源RGB或源Alpha。Alpha≥8沟槽检查、明确格所有权、可见像素零裁损记录在mother-gutter-audit.json。'
        '低于8的原画尾部透明噪点丢弃数量逐片保留；raw母图完整保留，不进行最大连通分量筛删。\n\n'
        '083的17/18位只使用稀疏碎片绘画，在共同坐标注册后裁原20×9与19×5窗口；'
        '碎片不放大超过同资源完整脸的缩放。086的0位只采用半脸绘画，先在共同坐标放置，再裁18×9、offset[0,10]，'
        '没有将完整圆脸缩进半脸窗口。手、汗、头盔、墨镜、问号、口罩、白色喷出物和爆散相位均保留独立绘画槽。\n\n'
        '原mother-gold-04.png失败：整图Alpha59..253，没有真透明像素；第12/13格把白手势画成了带柄白棒。'
        '原图及其真实生成记录保留且未追认通过。selected-mothers.json明确选择mother-gold-04-fixed.png，'
        '修复图恢复Alpha0..254及白色手套掌指形，其他9张仍选原v1。修复与原job来源均纳入递归SHA核验。\n\n'
        'native-contacts提供每job原生解码5倍最近邻的浅/深背景静态预览；它不是原速回放或GUI验收。'
        '视觉、原始时序、循环、挂点和客户端实际显示均待验，表情全集、全部UI、整款美术尚未因此完成。'
        '批内installed=false仅表示独立候选导出；实际安装看统一交付回执。\n\n'
        '重放：使用带Pillow的Python运行 `scripts/build-native-emotion-gold.py --check`。'
        '只读检查已存在母图沟槽可用 `--audit-mothers`；源计划/10份exact jobs重放用 `--source-only --check`。'
        '这些check模式不写文件，不运行原程序，也不修改提供的客户端。\n'
    ).encode('utf-8'), check)
    print(json.dumps({'nativeResources': 38, 'sourcePositions': 252, 'independentNativeRasters': 218,
                      'replay': check, 'installed': False}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-only', action='store_true')
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--audit-mothers', action='store_true', help='Read-only gutter checks on available actual mother images')
    args = parser.parse_args()
    if args.audit_mothers:
        jobs = json.loads((HERE / 'generation-jobs.json').read_bytes())
        print(json.dumps({'mothers': audit_mothers(jobs), 'writesPerformed': False}))
        return
    sources, unique = source_data()
    for source in sources:
        batch = [u for u in unique if any(p['sourceId'] == source['sourceId'] for p in u['sourceFramePositions'])]
        save_png(HERE / 'source-contacts' / f'{source["sourceId"]}.png', contact(batch), args.check)
    for batch in range(10):
        group = unique[batch * 24:(batch + 1) * 24]
        save_png(HERE / 'job-source-contacts' / f'job-{batch + 1:02}.png',
                 contact(group, columns=6 if len(group) == 24 else 2), args.check)
    source_binding_record = {'schemaVersion': 1, 'sourcePlan': ref(SOURCE_PLAN),
              'sourceArchive': ref(ARCHIVE, ARCHIVE_SHA), 'sourceResources': 38, 'sourcePositions': 252,
              'uniquePaintingsRequired': 218, 'sources': sources,
              'unique': [{k: v for k, v in u.items() if k != 'sourceImage'} for u in unique],
              'sourceTimingVerified': False, 'nativeRuntimeVerified': False,
              'sourcePixelsAreReferenceOnly': True, 'newArtworkGenerated': False}
    save_json(HERE / 'source-bindings.json', source_binding_record, args.check)
    jobs = generation_jobs(unique, args.check)
    save_json(PLAN, {'schemaVersion': 1, 'capturedOn': '2026-11-16', 'scope': jobs['scope'],
                    'sourceBindings': ref(HERE / 'source-bindings.json'), 'generationJobs': ref(HERE / 'generation-jobs.json'),
                    'sourceArchiveSha256': ARCHIVE_SHA, 'sourceResourceCount': 38, 'sourceFramePositions': 252,
                    'independentOwnPaintingsRequired': 218, 'jobsRequired': 10,
                    'uniqueBySource': dict(sorted(Counter(u['sourceId'] for u in unique).items())),
                    'generationAlreadyPerformedByThisScript': False, 'sourceProgramsExecuted': False,
                    'providedClientMutated': False, 'nativeFilesWritten': False,
                    'sourceTimingKnown': None, 'nativeRuntimeVerified': False, 'visualAccepted': False,
                    'allEmotionArtComplete': False, 'allUiArtComplete': False, 'fullGameArtComplete': False}, args.check)
    if not args.source_only:
        export_native(sources, unique, jobs, args.check)
        return
    print(json.dumps({'sourceResources': 38, 'sourcePositions': 252, 'independentPaintingsRequired': 218,
                      'sourceOnly': True, 'sourceArchiveExecuted': False}))


if __name__ == '__main__':
    main()
