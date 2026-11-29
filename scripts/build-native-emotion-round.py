"""Prepare and export original white-jade cloud-face UI emotes and member icons.

All original containers are read as image data only. Real image-generation jobs
are handed to the root agent; this converter never invokes a model or old code.
"""
import argparse
import hashlib
from importlib import util
import io
import json
from pathlib import Path
import zlib
import zipfile

from PIL import Image, ImageDraw, __version__ as PILLOW_VERSION

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / 'assets/native-client-ui/emotion-round-v1'
PLAN = ROOT / 'docs/NATIVE_EMOTION_PLAN_20261114.json'
PLAN_SHA = '41801873f00ee4169779d68f8f4211ffa478e46d36252b5752edd0b9b22cf88a'
ARCHIVE = ROOT / '.artifacts/reference-inputs/QQTang-Local-v1.3.4.zip'
ARCHIVE_SHA = 'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7'
PREFIX = 'QQTang-Local/runtime/client-patched/'
IDS = tuple(f'{index:03}' for index in range(24))
SOURCE_KEYS = tuple(f'normal/{symbol}' for symbol in IDS) + tuple(f'member/{symbol}' for symbol in IDS)
IDENTITY = ('白玉团团灵：原创象牙白圆润云团脸，左右各一枚小玉绿云卷耳；'
            '额心固定一枚小暖金葫芦，深棕眼口，桃粉小颊。耳朵是玉绿云卷，不是原角色圆鼠耳。'
            '沿用本项目邮件和组队画面的温润玉色、象牙白、细暖金、圆润手绘质感。')
PHASE_DESCRIPTIONS = {
    '000': {0: '平静正面，双眼微睁成短竖形，小圆O嘴，颊色淡；不是咧嘴大笑。',
            1: '同一平静脸，双眼闭成短横，小O嘴稍扁，轻眨眼。'},
    '001': {0: '双眼睁开，较小的露齿咧笑，尚无红心。',
            1: '双眼仍睁，笑嘴明显张大，下方露粉色舌片，尚无红心。',
            2: '右眼眨成侧向挤眼、左眼睁开，露齿笑，右额靠玉耳处出现一小红心。',
            3: '保持右侧眨眼和露齿笑，小红心移到右玉耳上缘附近，位置比上一格更高。',
            4: '同一眨眼笑脸，一颗完整较大红心浮到右玉耳上方，红心与脸分离。',
            5: '同一眨眼笑脸，右玉耳上方完整心已散成几粒小红点，不能仍画完整大红心。'},
    '002': {0: '眉眼紧闭呈不安短横，嘴角微歪；右额三条很短的蓝色竖汗线。',
            1: '同一窘迫闭眼歪嘴，右额三条蓝色竖汗线拉长到脸侧，眼旁腮光为较浅变体。',
            2: '同一窘迫闭眼歪嘴，右额三条汗线为中等长度，比长汗格短，眼旁腮光为微深变体。',
            4: '与长汗格相同眼口和三条长蓝汗；仅眼旁肤色高光极轻微变体，不添加新姿态或新道具。',
            5: '与中汗格相同眼口和三条中长蓝汗；仅眼旁肤色高光极轻微变体，不添加新姿态或新道具。'},
    '003': {0: '惊讶，双眼初睁较小圆形，下眼有淡灰蓝阴影，嘴前小粉舌刚露出。',
            1: '双眼大幅瞪圆、细小瞳点，淡灰蓝下眼阴影，小嘴张开并伸出一条细长粉舌。',
            2: '保持瞪圆和长舌，双眼更夸张外张，瞳点及下眼阴影位置略变，舌根嘴口稍宽。',
            5: '同一惊讶长舌脸，瞳点轻微回转、两眼上睑及下眼阴影再变化；不是复制前一格。'},
    '004': {0: '双眼为清楚的X叉眼，嘴是很小竖点/短缝，脸旁小桃粉颊；无额外道具。'},
    '005': {0: '双眼压成闭眼短横，嘴大张，一股卡通绿色液流垂到下巴下，液流中有浅绿条纹与小泡。',
            1: '同一闭眼大口，绿色垂流外轮廓和内部浅绿条纹/泡点改变，流末段稍不同；脸和耳大小固定。'},
    '006': {0: '戴一副完整深棕近黑墨镜，镜片各有一点冷玉色反光，嘴为小平直淡笑；无其他物。'},
    '007': {0: '眉眼娇羞向内挤，嘴小小噘起，双颊是较小桃粉红点。',
            1: '同一娇羞噘嘴和眼口，桃粉颊向左右扩成稍宽的短条。',
            2: '同一噘嘴脸，桃粉颊更饱满更宽，仍是两侧独立颊红。',
            4: '同一噘嘴脸，颊红范围继续向外及下缘多扩一点，脸部眼口保持同姿；不可与前格完全同图。'},
    '008': {0: '两眼向内挤成小斜线，嘴闭成一条平短线，双颊粉。',
            1: '同一挤眼粉颊脸，嘴张开并伸出小三角粉舌，和闭口格明确区别。'},
    '009': {0: '惊惧瞪圆眼、竖向张嘴，额心及眉上覆盖较宽较深的冷青蓝阴影帽；玉耳和金葫芦仍保留。',
            1: '同一瞪眼竖向张嘴，额部冷青蓝阴影收窄变浅，仅留眉上较小一片。'},
    '010': {0: '双眼闭成平横，嘴小且平；右玉耳旁一滴较小、位置较高的青蓝汗。',
            1: '同一闭眼小嘴，右额单滴蓝汗变长且下滑到额角中部。',
            3: '同一闭眼小嘴，单滴汗进一步变大变低，贴到右额脸侧；仍只有一滴。'},
    '011': {0: '半闭眼/平横眼，嘴中央一小片倒三角粉舌，粉颊点点，懒散吐舌。'},
    '012': {0: '眼角笑弯并有短蓝泪，张开较大的露齿笑嘴，白牙清楚、嘴内粉红。',
            1: '同一泪笑眼，露齿笑嘴收矮，白牙带较平，下唇更靠上。',
            3: '同一短蓝泪笑脸，笑嘴再次变窄，眉角和嘴角稍压低，白牙仍在。',
            5: '笑脸略上提，短蓝泪在眼角位置稍高，露齿嘴较浅、眉眼更舒展；不是复制前面较矮嘴。'},
    '013': {0: '双眼压闭，左右两条亮蓝泪沿脸边斜流；中间小皱嘴较靠上，泪线为较短段。',
            1: '同一双侧哭泪，蓝泪延长到更低脸边，小皱嘴移到中下部。',
            2: '双侧蓝泪与短泪首格相近，但小皱嘴位置明显下移、嘴角形状改变。',
            3: '双侧较长蓝泪整体下移，末端更低，小皱嘴仍在中下部；两泪不合成遮脸水幕。',
            4: '短段双侧蓝泪，小皱嘴变成稍偏斜、更窄的另一形态。',
            5: '较长双侧蓝泪，小皱嘴再偏斜一格、口角更窄，须有独立口形。'},
    '014': {0: '脸中央覆薄冷青绿阴影，双眼是小方卷螺旋的第一卷线形态，嘴小张并有三颗小齿。',
            1: '同一青绿眩晕脸，双眼螺旋卷线转到第二形态，卷头和内角相对第一格明显改变，小齿嘴保持。',
            2: '同一青绿脸，双眼螺旋继续转到第三形态，内卷线位置再变，不用普通圆眼代替。',
            3: '同一青绿脸，双眼螺旋是第四不同卷线形态、内卷方向和末端改变，小齿嘴保持。'},
    '015': {0: '两只清楚的红心形眼为较小舒张态，嘴是一小噘口，额金葫芦不能变红心。',
            1: '同一噘嘴脸，两只红心眼同时膨胀更大，保持两个独立心眼，不在脸外增加心。'},
    '016': {0: '闭成平横的眼，嘴小且靠左下，低头轻叹；尚无可见白气团。',
            1: '同一闭眼叹息脸，嘴左下有一团小而贴近下巴的象牙白气泡。',
            3: '同一闭眼叹息，白气团明显变大并向左下漂出，附属气团完整不跨格。',
            4: '与大白气格相同姿态和同一大气团，仅右玉耳边缘反光略深的独立材质变体；不编造额外动作。'},
    '017': {0: '双眉向内强压，双眼窄且怒视，可在眼下用淡朱红怒色，小皱嘴紧闭；没有白怒气团。',
            1: '同一怒眉窄眼，小皱嘴更收拢成尖角，下唇略动；无白怒气团。',
            2: '怒眉窄眼，脸微上提，嘴口比上一格略开而仍小尖；无白怒气团。',
            3: '同一怒眉脸，右玉耳上方冒出一团完整白色怒气泡，小皱嘴尖角收拢。',
            4: '回到无白气的怒眉脸，嘴收成较平短线，怒色仍在。',
            5: '右玉耳上方再次出现白怒气泡，保持较平短嘴形，与上一白气尖角嘴格区别。'},
    '018': {0: '双眉内侧抬高而外角垂下，双眼湿润向下看，小小上拱愁嘴，粉颊淡；不加眼泪。'},
    '019': {0: '白玉团团身份不变，脸中央暂覆靛紫暗影，双眼像深棕暗眼窝带小白瞳光，小平闭嘴；不是换成旧骷髅头像。',
            1: '同一靛紫暗影眼窝脸，嘴展开成一排小白齿的顽皮暗笑，无外飘紫气。',
            2: '同一白齿暗笑脸，左下脸边出现一小团淡紫气泡/紫雾，完整保留。',
            3: '同一白齿暗笑，左下紫气团更大并向外漂，同时右下有另一小团紫气；不是只有单团。'},
    '020': {0: '脸稍低头，双眼向下垂看、两侧眼形仍较竖，小愁嘴靠下，未出现明显泪团。',
            1: '低头闭眼，眼角弯下，左右脸颊下缘各有一小粉泪团，嘴仍低。',
            3: '低头垂眼，双侧粉泪团下移、嘴和下巴更收紧，泪团较上一格更低。',
            4: '低头垂眼，左右粉泪团变大更饱满，贴近脸底；不把粉泪画成外浮红心。'},
    '021': {0: '双眼闭成平横，小粉色倒三角嘴，两道蓝色直泪从眼外角垂下，中等长度。',
            1: '同一平横眼小三角嘴，双蓝泪变长，起点稍高、末端更低。',
            2: '整组眉眼口移到脸的较下部，眼闭成横，小嘴较扁，双蓝泪只在下脸边留较短下段。',
            3: '眼口回到较上位置，双直泪变为稍短中段，嘴形窄；与首格的泪端高度不同。'},
    '022': {0: '双眼睁开呈长竖形，细眉轻抬，眼光略偏侧，小平嘴；是观察侧目而非惊讶大口。',
            1: '同一侧目小嘴，眼瞳和上睑向另一侧轻移，眉形略变，仍双眼睁开。',
            2: '同一侧目脸，双眼上睑稍压低，眼角更斜，嘴线稍收短。',
            3: '双眉更向内压，双眼仍睁但眼角明显斜，带一点认真怀疑，小平嘴。',
            5: '双眼闭成两条短横，眉仍略向内斜，小平嘴，作为这一组的闭眼位。'},
    '023': {0: '困倦闭眼短横，鼻口中心小点，尚无蓝色鼻水线。',
            1: '同一困脸，鼻口中心向下垂一条短蓝鼻水线，直细且仅一条。',
            2: '同一困脸，蓝鼻水线明显拉长到下脸，仍细直，不画双泪。',
            4: '鼻水线缩回为较短一段且起点更高，眼眉略挤成弯形，像轻轻吸鼻。',
            5: '蓝鼻水已消失，双眼紧挤，鼻上方有几道小皱线，嘴仍很小。'},
}
MEMBER_PHASE = {'000': 0, '001': 2, '002': 2, '003': 2, '004': 0, '005': 0,
                '006': 0, '007': 2, '008': 1, '009': 0, '010': 1, '011': 0,
                '012': 0, '013': 1, '014': 0, '015': 1, '016': 1, '017': 0,
                '018': 0, '019': 1, '020': 4, '021': 1, '022': 1, '023': 2}
spec = util.spec_from_file_location('native_round_emotion_base', ROOT / 'scripts/build-native-emotion-symbols.py')
base = util.module_from_spec(spec)
spec.loader.exec_module(base)
codec = base.codec
motion_spec = util.spec_from_file_location('round_common_phase_registration', ROOT / 'scripts/build-native-emotion-props-motion.py')
motion = util.module_from_spec(motion_spec)
motion_spec.loader.exec_module(motion)
static_spec = util.spec_from_file_location('round_member_visible_fit', ROOT / 'scripts/build-native-emotion-static.py')
static = util.module_from_spec(static_spec)
static_spec.loader.exec_module(static)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def ref(path, expected=None):
    return base.ref(path, expected)


def save(path, data, check):
    destination = path.resolve()
    allowed = (HERE.resolve(), (ROOT / 'docs').resolve())
    if not any(destination.is_relative_to(folder) for folder in allowed):
        raise ValueError('Output escapes this batch or its own documentation')
    if destination.is_relative_to(allowed[1]) and destination.name not in {
            'NATIVE_EMOTION_ROUND_20261116.md', 'NATIVE_EMOTION_ROUND_20261116.json'}:
        raise ValueError('Unrelated documentation destination')
    for parent in (path, *path.parents):
        if parent == ROOT:
            break
        if parent.exists() and (parent.is_symlink() or getattr(parent, 'is_junction', lambda: False)()):
            raise ValueError('Output traverses a link or junction')
    if check:
        if path.read_bytes() != data:
            raise ValueError(f'Byte replay differs: {path}')
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)


def save_json(path, data, check):
    save(path, (json.dumps(data, ensure_ascii=False, indent=2) + '\n').encode('utf-8'), check)


def save_png(path, image, check):
    stream = io.BytesIO()
    image.save(stream, format='PNG', optimize=True)
    save(path, stream.getvalue(), check)
    with Image.open(path) as actual:
        if (actual.mode, actual.size, actual.tobytes()) != (image.mode, image.size, image.tobytes()):
            raise ValueError('PNG pixel replay differs')


def prepare_sources(check):
    ref(PLAN, PLAN_SHA)
    plan = json.loads(PLAN.read_bytes())
    planned = {}
    for record in plan['resources']:
        key = record['sourceId'] if record['sourceId'].startswith('member/') else 'normal/' + record['sourceId']
        if key in SOURCE_KEYS:
            planned[key] = record
    if set(planned) != set(SOURCE_KEYS) or plan['sourceArchive']['sha256'] != ARCHIVE_SHA:
        raise ValueError('Pinned source scope changed')
    with ARCHIVE.open('rb') as stream:
        if hashlib.file_digest(stream, 'sha256').hexdigest() != ARCHIVE_SHA:
            raise ValueError('Pinned original source archive changed')
    sources, originals, rasters = [], {}, {}
    with zipfile.ZipFile(ARCHIVE) as archive:
        for key in SOURCE_KEYS:
            record = planned[key]
            member = key.startswith('member/')
            expected_count = 1 if member else 6
            original = archive.read(PREFIX + record['nativePath'])
            if sha(original) != record['sourceSha256'] or record['sourcePositions'] != expected_count:
                raise ValueError('Source image identity or complete position count changed')
            metadata, _ = codec.reader.inspect_dimg(original, metadata_only=True)
            if (not metadata['strictDeclaredStructureAccepted'] or metadata['trailingByteLength']
                    or metadata['frameCount'] != expected_count or len(metadata['frames']) != expected_count
                    or metadata['declaredCanvas'] != record['declaredCanvas']):
                raise ValueError('Strict source container declaration changed')
            frames, seen, states = [], {}, set()
            for native, planned_frame in zip(metadata['frames'], record['frames'], strict=True):
                if (native['index'], native['width'], native['height'], native['frameOffset'], native['pixelMode'], native['empty']) != (
                        planned_frame['index'], planned_frame['width'], planned_frame['height'], planned_frame['frameOffset'], 3, False):
                    raise ValueError('Original frame index, dimensions, offset, mode or empty state changed')
                index = native['index']
                start = native['pixelDataOffset']
                rgba = codec.reader.decode_frame_pixels(original[start:start + native['pixelByteLength']],
                                                        3, native['width'], native['height'])
                if sha(rgba) != planned_frame['rgbaSha256']:
                    raise ValueError('Original frame pixels differ from pinned planning evidence')
                picture = Image.frombytes('RGBA', (native['width'], native['height']), rgba)
                path = HERE / 'references/source-frames' / key / f'{index:02}.png'
                save_png(path, picture, check)
                rasters[(key, index)] = picture
                identity = (native['width'], native['height'], sha(rgba))
                repeat = seen.setdefault(identity, index)
                states.add((*identity, tuple(native['frameOffset'])))
                frames.append({**ref(path), 'index': index, 'sourceFrameIndex': index,
                               'width': native['width'], 'height': native['height'],
                               'pixelMode': 3, 'frameOffset': native['frameOffset'],
                               'decodedRgbaSha256': sha(rgba),
                               'sameSourceRasterAsFrame': repeat if repeat != index else None,
                               'sourceFrameDurationMs': None})
            sources.append({'sourceKey': key, 'sourceId': key.split('/')[1],
                            'kind': 'member' if member else 'normal', 'nativePath': record['nativePath'],
                            'sourceSha256': sha(original), 'sourceArchiveMember': PREFIX + record['nativePath'],
                            'sourceLoose': True, 'sourcePacked': False, 'metadata': metadata,
                            'frames': frames, 'sourcePlanningRecord': record,
                            'sourcePositions': expected_count, 'uniqueSourceRasters': len(seen),
                            'uniqueSourceOffsetStates': len(states),
                            'normalIsSourceAlias': False if member else None,
                            'sourceTimingVerified': False, 'nativeRuntimeVerified': False,
                            'visualAccepted': False})
            originals[key] = original
    normal = [record for record in sources if record['kind'] == 'normal']
    member = [record for record in sources if record['kind'] == 'member']
    if (len(normal), len(member), sum(record['sourcePositions'] for record in normal),
            sum(record['sourcePositions'] for record in member), sum(record['uniqueSourceRasters'] for record in normal),
            sum(record['uniqueSourceOffsetStates'] for record in normal)) != (24, 24, 144, 24, 82, 111):
        raise ValueError('Expected24 normal144 positions82 rasters111 states plus24 independent member icons')
    if len({record['sourceSha256'] for record in sources}) != 48:
        raise ValueError('Source identities are not all independent resources')
    return sources, rasters, originals


def source_contacts(sources, rasters, check):
    by_key = {record['sourceKey']: record for record in sources}
    outputs = []
    for group in range(4):
        symbols = IDS[group * 6:(group + 1) * 6]
        cell, rows = 250, 6
        sheet = Image.new('RGB', (cell * 6, cell * rows), '#eee6d4')
        draw = ImageDraw.Draw(sheet)
        for row, symbol in enumerate(symbols):
            key = 'normal/' + symbol
            for frame in by_key[key]['frames']:
                index = frame['index']
                x, y = index * cell, row * cell
                draw.rectangle((x, y, x + cell - 1, y + cell - 1), outline='#9aafa0')
                draw.text((x + 6, y + 6), f'{symbol} / original phase {index}', fill='#244e40')
                draw.text((x + 6, y + 22), f"{frame['width']}x{frame['height']} offset={frame['frameOffset']}", fill='#244e40')
                if frame['sameSourceRasterAsFrame'] is not None:
                    draw.text((x + 6, y + 38), f"same raster as {frame['sameSourceRasterAsFrame']} / keep bob", fill='#9b4934')
                canvas = Image.new('RGBA', (44, 44))
                canvas.alpha_composite(rasters[(key, index)], tuple(frame['frameOffset']))
                enlarged = canvas.resize((176, 176), Image.Resampling.NEAREST)
                sheet.paste(enlarged, (x + 37, y + 60), enlarged)
        path = HERE / 'references' / f'normal-source-all-phases-{group + 1:02}.png'
        save_png(path, sheet, check)
        outputs.append(ref(path))
        save_json(Path(str(path) + '.source.json'), {
            'schemaVersion': 1, **ref(path), 'referenceOnly': True, 'notRuntimeArt': True,
            'sourceArchiveSha256': ARCHIVE_SHA, 'sourcePlan': ref(PLAN),
            'operation': 'Original decoded frames on common inspection-only44x44 offset coordinates, nearest4',
            'runtimeClippingWindowAssumed': False, 'sourceKeys': ['normal/' + symbol for symbol in symbols],
            'frames': [frame for symbol in symbols for frame in by_key['normal/' + symbol]['frames']]}, check)
    sheet = Image.new('RGB', (1500, 1000), '#eee6d4')
    draw = ImageDraw.Draw(sheet)
    for index, symbol in enumerate(IDS):
        key = 'member/' + symbol
        frame = by_key[key]['frames'][0]
        x, y = (index % 6) * 250, (index // 6) * 250
        draw.rectangle((x, y, x + 249, y + 249), outline='#9aafa0')
        draw.text((x + 6, y + 6), f'member/{symbol} / independent source', fill='#244e40')
        draw.text((x + 6, y + 22), f"{frame['width']}x{frame['height']} offset={frame['frameOffset']}", fill='#244e40')
        canvas = Image.new('RGBA', (32, 28))
        canvas.alpha_composite(rasters[(key, 0)], tuple(frame['frameOffset']))
        enlarged = canvas.resize((192, 168), Image.Resampling.NEAREST)
        sheet.paste(enlarged, (x + 29, y + 65), enlarged)
    path = HERE / 'references/member-source-contact.png'
    save_png(path, sheet, check)
    outputs.append(ref(path))
    save_json(Path(str(path) + '.source.json'), {
        'schemaVersion': 1, **ref(path), 'referenceOnly': True, 'notRuntimeArt': True,
        'sourceArchiveSha256': ARCHIVE_SHA, 'sourcePlan': ref(PLAN),
        'operation': 'Original24 independent member frames on inspection-only32x28 raw-offset coordinates, nearest6',
        'normalIsSourceAlias': False, 'frames': [by_key['member/' + symbol]['frames'][0] for symbol in IDS]}, check)
    contract_path = HERE / 'source-contract.json'
    save_json(contract_path, {'schemaVersion': 1, 'scope': '24 normal and24 independent member source emotes /168 original stored positions',
                             'sourceArchiveSha256': ARCHIVE_SHA, 'sourceArchive': ref(ARCHIVE),
                             'sourcePlan': ref(PLAN), 'items': sources, 'sourceContacts': outputs,
                             'normalSourcePositions': 144, 'normalUniqueSourceRasters': 82,
                             'normalUniqueSourceOffsetStates': 111, 'memberSourcePositions': 24,
                             'normalIsMemberSourceAlias': False, 'sourceArchiveExecuted': False,
                             'providedClientMutated': False, 'sourceTimingVerified': False,
                             'nativeRuntimeVerified': False, 'visualAccepted': False}, check)
    return ref(contract_path), outputs


def prepare_jobs(sources, rasters, contract, contacts, check, publish_docs=True):
    normal = [source for source in sources if source['kind'] == 'normal']
    unique = []
    for source in normal:
        symbol = source['sourceId']
        frames = [frame for frame in source['frames'] if frame['sameSourceRasterAsFrame'] is None]
        if set(PHASE_DESCRIPTIONS[symbol]) != {frame['index'] for frame in frames}:
            raise ValueError('Actual observed descriptions do not cover exactly the independent source phases')
        for frame in frames:
            unique.append({'sourceKey': source['sourceKey'], 'sourceId': symbol,
                           'sourceFrameIndex': frame['index'], 'sourceFrame': frame,
                           'observedVisibleRequirement': PHASE_DESCRIPTIONS[symbol][frame['index']]})
    if len(unique) != 82:
        raise ValueError('Expected82 independent source phases without cross-expression reuse')
    identity_path = ROOT / 'assets/native-client-ui/emotion-face-reference/round-identity.png'
    identity = ref(identity_path, 'bb95bacaab65c926ca2a634e8bb206ec83197a7714cf12861e2b0a173c1b9cb7')
    identity_provenance_path = Path(str(identity_path) + '.provenance.json')
    identity_provenance = ref(identity_provenance_path)
    verified_identity = base.evidence({'identity': identity, 'provenance': identity_provenance})
    common_prompt = (
        '为原创《灵葫大作战》制作真正透明RGBA的道家Q版聊天表情相位图集。'
        '第一张参考是唯一固定角色身份：' + IDENTITY +
        '脸体外轮廓、双玉耳、额金葫芦、厚度、正面视角、光线和每格脸体尺寸一致；'
        '只改变每格明确要求的眼、眉、嘴、颊色及汗泪/心/气等附属动作。'
        '第二和第三张只负责本项目邮件/组队手绘风格，不能画UI面板。'
        '第四张是逐格对应的旧图动作结构参考，标签及旧图像素都不要画入输出：'
        '不能复制旧粉色鼠耳脸、旧轮廓、旧Alpha或旧配色；所有表情必须仍是第一张白玉团团灵。'
        '原图只告诉本格眼口和附属物有什么以及如何变化，不是旧角色换色。'
        '每格一个完整白玉脸及本格全部附属汗滴/泪线/浮心/白气，整体四周至少18%真实透明留白；'
        '脸体约占每格宽60%、同家族脸底基准相同，漂浮心/气需要额外留白但不能把脸缩小。'
        '无背景、底色、米色或棕色雾、卡片、光晕、地面投影、边框、网格线、文字、数字、水印。'
        '不要把透明画成棋盘；背景和格间沟槽必须Alpha0。保留清楚完整玉耳、金葫芦和原生小尺寸可读眼口。'
        '每个格子均是独立相位，不能将同一张静态笑脸复制填满；有些格子是同姿态的轻微颊光/耳光材质变体，'
        '这些格仍单独画，不能擅自增加新道具或新动作。'
    )
    specifications = ((0, 24, 6, 4), (24, 48, 6, 4), (48, 72, 6, 4), (72, 82, 5, 2))
    jobs = []
    for number, (start, end, columns, rows) in enumerate(specifications, 1):
        selected = unique[start:end]
        if len(selected) != columns * rows:
            raise ValueError('Every planned model grid cell must have a real independent source phase')
        cell = 256
        board = Image.new('RGB', (columns * cell, rows * cell), '#eee6d4')
        draw = ImageDraw.Draw(board)
        slots = []
        for index, phase in enumerate(selected):
            x, y = (index % columns) * cell, (index // columns) * cell
            draw.rectangle((x, y, x + cell - 1, y + cell - 1), outline='#9aafa0')
            draw.text((x + 6, y + 6), f"slot {index + 1:02} / {phase['sourceId']}/{phase['sourceFrameIndex']}", fill='#244e40')
            frame = phase['sourceFrame']
            draw.text((x + 6, y + 24), f"{frame['width']}x{frame['height']} offset={frame['frameOffset']}", fill='#244e40')
            canvas = Image.new('RGBA', (44, 44))
            canvas.alpha_composite(rasters[(phase['sourceKey'], phase['sourceFrameIndex'])], tuple(frame['frameOffset']))
            enlarged = canvas.resize((176, 176), Image.Resampling.NEAREST)
            board.paste(enlarged, (x + 40, y + 56), enlarged)
            slots.append({'slotIndex': index, 'slotRow': index // columns, 'slotColumn': index % columns,
                          'globalIndependentPhaseIndex': start + index, **phase})
        contact_path = HERE / 'references' / f'round-source-unique-job-{number:02}.png'
        save_png(contact_path, board, check)
        save_json(Path(str(contact_path) + '.source.json'), {
            'schemaVersion': 1, **ref(contact_path), 'referenceOnly': True, 'notRuntimeArt': True,
            'sourceArchiveSha256': ARCHIVE_SHA, 'sourcePlan': ref(PLAN),
            'operation': 'Independent source phases in exact model job cell order, original RGBA on44x44 inspection offset coordinates, nearest4',
            'runtimeClippingWindowAssumed': False, 'grid': [columns, rows], 'slots': slots}, check)
        prompt = common_prompt + f'\n本张精确{columns}列×{rows}行，共{len(slots)}格，按行优先，不多格、不少格、不空格。逐格如下：\n'
        prompt += '\n'.join(f"第{slot['slotIndex'] + 1}格（只作定位说明，不画编号）：{slot['observedVisibleRequirement']}"
                            for slot in slots)
        prompt_path = HERE / f'prompt-round-{number:02}-v1.txt'
        save(prompt_path, (prompt + '\n').encode('utf-8'), check)
        reference_paths = [identity_path, ROOT / 'references/image/01-mail-event.png',
                           ROOT / 'references/image/team-ui-v2.png', contact_path]
        jobs.append({'id': f'round-{number:02}', 'tool': 'image_gen.imagegen',
                     'plannedOutput': f'assets/native-client-ui/emotion-round-v1/mother-round-{number:02}-v1.png',
                     'grid': [columns, rows], 'independentPaintedSlots': len(slots), 'slots': slots,
                     'promptFile': ref(prompt_path), 'references': [ref(path) for path in reference_paths],
                     'input': {'prompt': prompt, 'referenced_image_paths': [str(path.resolve()) for path in reference_paths],
                               'transparent_background': True},
                     'modelSelectionEvidence': 'Builtin exposes no model or quality selector; actual model/quality must remain null unless tool return discloses them.',
                     'actualModel': None, 'actualQuality': None, 'actualReturnedDimensions': None,
                     'nativeTimingVerified': False, 'visualAccepted': False})
    members = []
    by_key = {source['sourceKey']: source for source in sources}
    for symbol in IDS:
        phase = MEMBER_PHASE[symbol]
        if phase not in PHASE_DESCRIPTIONS[symbol]:
            raise ValueError('Member derivation must select a real observed unique normal phase of the same ID')
        source = by_key['member/' + symbol]
        members.append({'sourceKey': source['sourceKey'], 'sourceId': symbol,
                        'memberSourceSha256': source['sourceSha256'], 'memberSourceFrame': source['frames'][0],
                        'deriveArtworkFromOwnNormalSourceKey': 'normal/' + symbol,
                        'deriveArtworkFromOwnNormalFrame': phase,
                        'selectedVisibleRequirement': PHASE_DESCRIPTIONS[symbol][phase],
                        'sameSourceAlias': False,
                        'reason': 'Independent source member icon inspected for the same expression meaning; derive from this ID own painted phase, then independently fit to the exact member frame.',
                        'memberFrameNotReplacedByNormalContainer': True,
                        'memberVisualAccepted': False})
    material_variants = [
        {'sourceId': '002', 'firstFrame': 1, 'secondFrame': 4,
         'actualDifferencePixelCount': 1, 'rawCoordinates': [[15, 12]],
         'rgbaFirst': [[255, 238, 238, 255]], 'rgbaSecond': [[255, 234, 238, 255]],
         'interpretation': 'Same long sweat and same pose; a one-pixel face shade variation, not a new eye action.'},
        {'sourceId': '002', 'firstFrame': 2, 'secondFrame': 5,
         'actualDifferencePixelCount': 1, 'rawCoordinates': [[15, 12]],
         'rgbaFirst': [[255, 234, 238, 255]], 'rgbaSecond': [[255, 238, 238, 255]],
         'interpretation': 'Same medium sweat and same pose; a one-pixel face shade variation, still independently exported.'},
        {'sourceId': '016', 'firstFrame': 3, 'secondFrame': 4,
         'actualDifferencePixelCount': 2, 'rawCoordinates': [[28, 7], [29, 8]],
         'rgbaFirst': [[255, 117, 148, 255], [255, 117, 148, 255]],
         'rgbaSecond': [[246, 93, 123, 255], [246, 93, 123, 255]],
         'interpretation': 'Same large sigh cloud and pose; right ear shade differs in two source pixels. Do not invent another cloud action.'},
    ]
    for record in material_variants:
        first = rasters[('normal/' + record['sourceId'], record['firstFrame'])]
        second = rasters[('normal/' + record['sourceId'], record['secondFrame'])]
        differences = [(x, y) for y in range(first.height) for x in range(first.width)
                       if first.getpixel((x, y)) != second.getpixel((x, y))]
        if differences != [tuple(point) for point in record['rawCoordinates']]:
            raise ValueError('Observed material-only phase difference evidence changed')
    payload = {'schemaVersion': 1, 'capturedOn': '2026-11-16',
               'scope': '82 observed unique normal phase jobs plus24 independent source member derivations',
               'sourceContract': contract, 'sourceContacts': contacts, 'identity': identity,
               'identityProvenance': identity_provenance, 'verifiedIdentityEvidenceFiles': verified_identity,
               'identityDescription': IDENTITY, 'normalResourceCount': 24, 'normalSourcePositions': 144,
               'normalIndependentSourceRasters': 82, 'normalIndependentOffsetStates': 111,
               'memberResourceCount': 24, 'memberSourcePositions': 24,
               'allSourceResources': 48, 'allSourcePositions': 168,
               'jobs': jobs, 'memberArtworkDerivations': members,
               'observedMaterialOnlyPhaseDifferences': material_variants,
               'allStoredPhasesActuallyViewed': True,
               'observationBoundary': 'Stored decoded image phases inspected statically, including the member contact; no source code or runtime name/timing inferred.',
               'plannedOwnPaintedPhaseCells': 82, 'generationCallsByThisConverter': 0,
               'normalIsMemberSourceAlias': False, 'nativeCandidatesExported': 0,
               'sourceFrameDurationMs': None, 'sourceTimingVerified': False,
               'nativeRuntimeVerified': False, 'visualAccepted': False,
               'allEmotionArtComplete': False, 'allUiArtComplete': False, 'fullGameArtComplete': False}
    save_json(HERE / 'imagegen-jobs.json', payload, check)
    if not publish_docs:
        return payload
    save_json(ROOT / 'docs/NATIVE_EMOTION_ROUND_20261116.json', payload, check)
    lines = ['# 白玉团团灵圆耳与member表情制作计划', '',
             '48件来源、168个原位全部从固定ZIP静态解码；normal24件144位共有82独立RGBA和111种含offset状态，'
             'member24件各一位，有独立原文件和几何，不是normal的source别名。', '',
             '已实际逐帧查看4张normal全相位板和24件member板，再将82个首见相位按原ID/原帧顺序压紧为4项实际工具任务：'
             '24＋24＋24＋10格。每格描述依据原眼口/附属物观察；不从phaseindex编动作或帧率。', '',
             IDENTITY, '',
             '任务输入第一张固定为实际生成的round-identity.png，第二/第三张为邮件/组队风格，第四张为该job逐格结构参考。'
             '旧脸和原Alpha不能复用。所有原位保留，精确相同源RGBA才复用同件自有像素；原offset摆动不抵消。', '',
             '有3组细微材质区别需要明确：002位1/4和2/5各只差1个原RGBA像素的脸部绿通道；016位3/4只差右耳2像素颜色。'
             '这些仍占独立生成格和独立导出，但不伪称眼口/白气出现了新的动作。', '',
             '| Job | 网格 | 独立槽数 | 首槽→末槽 |', '| --- | --- | ---: | --- |']
    for job in jobs:
        first, last = job['slots'][0], job['slots'][-1]
        lines.append(f"| {job['id']} | {job['grid'][0]}×{job['grid'][1]} | {len(job['slots'])} | {first['sourceId']}/{first['sourceFrameIndex']} → {last['sourceId']}/{last['sourceFrameIndex']} |")
    lines.extend(['', '| Member编号 | 选用同号自有normal相位 | 语义 |', '| --- | ---: | --- |'])
    lines.extend(f"| {item['sourceId']} | {item['deriveArtworkFromOwnNormalFrame']} | {item['selectedVisibleRequirement']} |" for item in members)
    lines.extend(['', '[精确工具jobs及逐格prompt](../assets/native-client-ui/emotion-round-v1/imagegen-jobs.json)', '',
                  '本计划尚无新相位母图或原生替换候选；生成、Alpha沟槽、注册、原生像素和member单独缩放均须继续完成。'
                  '原时长/fps/循环/运行分支与用户视觉确认仍未知，完整UI及整款美术未完成。'])
    save(ROOT / 'docs/NATIVE_EMOTION_ROUND_20261116.md', ('\n'.join(lines) + '\n').encode('utf-8'), check)
    return payload


def load_painted_cells(jobs, check):
    selection_path = HERE / 'master-selection.json'
    selected = json.loads(selection_path.read_bytes())['selection'] if selection_path.is_file() else {}
    if selected and set(selected) != {job['id'] for job in jobs['jobs']}:
        raise ValueError('Explicit master selection must cover exactly the four phase jobs')
    cells, origins, audits, pending_cells = {}, {}, [], []
    for job in jobs['jobs']:
        choice = selected.get(job['id'])
        path = ROOT / (choice['file'] if choice else job['plannedOutput'])
        if not path.resolve(strict=True).is_relative_to(HERE.resolve()) or path.suffix != '.png':
            raise ValueError('Selected round master escapes batch')
        generation_path = Path(str(path) + '.generation.json')
        generation = json.loads(generation_path.read_bytes())
        if generation['file'] != path.relative_to(ROOT).as_posix():
            raise ValueError('Generation record points to another master')
        master = ref(path, generation['sha256'])
        if choice and choice['sha256'] != master['sha256']:
            raise ValueError('Explicit phase master identity changed')
        generated = ref(generation_path)
        verified = base.evidence({'generationRecord': generated, 'actualPrompt': generation.get('prompt')})
        with Image.open(path) as image:
            if image.mode != 'RGBA' or image.getchannel('A').getextrema()[0] != 0:
                raise ValueError('Round master must contain genuine actual RGBA transparency')
            if generation.get('nativeSize', list(image.size)) != list(image.size):
                raise ValueError('Returned master dimensions differ from generation record')
            columns, rows = job['grid']
            xs = [image.width * index // columns for index in range(columns + 1)]
            ys = [image.height * index // rows for index in range(rows + 1)]
            alpha = image.getchannel('A')
            gutters = []
            for axis, cuts in (('x', xs), ('y', ys)):
                extent = image.width if axis == 'x' else image.height
                for cut in cuts:
                    low, high = max(0, cut - 1), min(extent, cut + 2)
                    rect = (low, 0, high, image.height) if axis == 'x' else (0, low, image.width, high)
                    band = alpha.crop(rect)
                    histogram = band.histogram()
                    row = {'axis': axis, 'boundary': cut, 'rectLTRB': list(rect),
                           'maximumAlpha': band.getextrema()[1], 'visibleThreshold': 8,
                           'visiblePixelCount': sum(histogram[8:])}
                    gutters.append(row)
                    if row['visiblePixelCount']:
                        raise ValueError(f"{job['id']}: actual visible alpha crosses grid gutter: {row}")
            for slot in job['slots']:
                index, column, row = slot['slotIndex'], slot['slotColumn'], slot['slotRow']
                rect = (xs[column], ys[row], xs[column + 1], ys[row + 1])
                cell = image.crop(rect)
                extrema = cell.getchannel('A').getextrema()
                if extrema[0] != 0 or extrema[1] < 128:
                    raise ValueError('A required independent phase cell has no transparent complete visible subject')
                key = (slot['sourceId'], slot['sourceFrameIndex'])
                if key in cells:
                    raise ValueError('Duplicate independent painted phase mapping')
                cells[key] = cell.copy()
                pending_cells.append((key, cell.copy(), slot, job['id'], master, generated, rect))
            audits.append({'schemaVersion': 1, 'job': job['id'], 'master': master,
                           'generationRecord': generated, 'actualReturnedDimensions': list(image.size),
                           'grid': job['grid'], 'ownershipCutsX': xs, 'ownershipCutsY': ys,
                           'gutterChecks': gutters, 'allVisibleGridGuttersPassed': True,
                           'independentPhaseCells': len(job['slots']), 'actualSlots': job['slots'],
                           'verifiedGenerationEvidenceFiles': verified,
                           'reportedGenerationCount': generation.get('generationCount'),
                           'rawMasterEditedByConverter': False, 'largestComponentSelection': False,
                           'visualAccepted': False, 'nativeRuntimeVerified': False})
    if len(cells) != 82:
        raise ValueError('Exactly82 separate painted phase cells are required')
    for (symbol, phase), cell, slot, job_id, master, generated, rect in pending_cells:
        path = HERE / 'painted-cells' / symbol / f'{phase:02}.png'
        save_png(path, cell, check)
        sidecar = Path(str(path) + '.provenance.json')
        operation = {'type': 'complete explicit source-phase cell from actual own cloud-face master',
                     'job': job_id, 'slotIndex': slot['slotIndex'], 'sourceRectLTRB': list(rect),
                     'observedVisibleRequirement': slot['observedVisibleRequirement'],
                     'largestComponentSelection': False, 'allComponentsRetained': True,
                     'rawCellPixelsEdited': False, 'resampled': False, 'newModelGeneration': False}
        save_json(sidecar, {'schemaVersion': 1, **ref(path), 'sourceId': symbol,
                           'sourceFrameIndex': phase, 'derivedFrom': master,
                           'generationRecord': generated, 'operation': operation,
                           'identityReference': jobs['identity'],
                           'visualAccepted': False, 'nativeRuntimeVerified': False}, check)
        origins[(symbol, phase)] = {**ref(path), 'provenance': ref(sidecar),
                                    'master': master, 'generationRecord': generated, 'operation': operation}
    for audit in audits:
        save_json(HERE / 'grid-audits' / f"{audit['job']}.json", audit, check)
    return cells, origins, audits


def normal_registration(source, cells):
    canonical = source['frames'][0]
    base_size = (canonical['width'], canonical['height'])
    base_offset = canonical['frameOffset']
    adapted_frames = []
    for frame in source['frames']:
        same_extent = (frame['width'], frame['height']) == base_size
        crop_offset = [0, 0] if same_extent else [frame['frameOffset'][axis] - base_offset[axis] for axis in (0, 1)]
        adapted_frames.append({**frame, 'frameOffset': crop_offset})
    adapted = {**source, 'frames': adapted_frames}
    pictures, operations, registration = motion.shared_registration(adapted, cells)
    mode = 'one common family registration in base raw-frame coordinates; geometry-expanded frames extend using actual raw-offset difference'
    for frame in source['frames']:
        index = frame['index']
        operations[index]['registrationMode'] = mode
        operations[index]['originalRawFrameOffsetRetained'] = frame['frameOffset']
        operations[index]['baseFrameGeometry'] = {'size': list(base_size), 'rawOffset': base_offset}
        operations[index]['ordinarySameExtentOffsetBobCancelled'] = False
    registration.update({'registrationMode': mode, 'sourceKey': source['sourceKey'],
                         'baseRawFrameSize': list(base_size), 'baseRawFrameOffset': base_offset,
                         'ordinarySameExtentOffsetBobCancelled': False})
    return pictures, operations, registration


def native_contacts(items, check):
    by_key = {item['sourceKey']: item for item in items}
    outputs = []
    for group in range(4):
        symbols = IDS[group * 6:(group + 1) * 6]
        cell_width, row_height = 250, 400
        sheet = Image.new('RGB', (cell_width * 6, row_height * 6), '#eee6d4')
        draw = ImageDraw.Draw(sheet)
        for row, symbol in enumerate(symbols):
            for frame in by_key['normal/' + symbol]['frames']:
                index = frame['index']
                x, y = index * cell_width, row * row_height
                draw.rectangle((x, y + 200, x + 249, y + 399), fill='#173e36')
                with Image.open(ROOT / frame['file']) as image:
                    canvas = Image.new('RGBA', (44, 44))
                    canvas.alpha_composite(image.convert('RGBA'), tuple(frame['frameOffset']))
                for top, color in ((y, '#244e40'), (y + 200, '#fff4df')):
                    draw.text((x + 6, top + 5), f'{symbol}/{index} native1x +3x / pending', fill=color)
                    sheet.paste(canvas, (x + 6, top + 65), canvas)
                    enlarged = canvas.resize((132, 132), Image.Resampling.NEAREST)
                    sheet.paste(enlarged, (x + 72, top + 26), enlarged)
                    draw.text((x + 6, top + 178), f"{frame['width']}x{frame['height']} off={frame['frameOffset']}", fill=color)
        path = HERE / f'contact-native-normal-{group + 1:02}.png'
        save_png(path, sheet, check)
        outputs.append({**ref(path), 'sourceKeys': ['normal/' + symbol for symbol in symbols],
                        'rawOffsetsApplied': True, 'inspectionCanvasIsRuntimeClippingWindow': False})
    sheet = Image.new('RGB', (1500, 1200), '#eee6d4')
    draw = ImageDraw.Draw(sheet)
    for index, symbol in enumerate(IDS):
        frame = by_key['member/' + symbol]['frames'][0]
        x, y = (index % 6) * 250, (index // 6) * 300
        draw.rectangle((x, y + 150, x + 249, y + 299), fill='#173e36')
        with Image.open(ROOT / frame['file']) as image:
            canvas = Image.new('RGBA', (32, 28))
            canvas.alpha_composite(image.convert('RGBA'), tuple(frame['frameOffset']))
        for top, color in ((y, '#244e40'), (y + 150, '#fff4df')):
            draw.text((x + 6, top + 6), f'member/{symbol} native1x +4x', fill=color)
            sheet.paste(canvas, (x + 8, top + 45), canvas)
            enlarged = canvas.resize((128, 112), Image.Resampling.NEAREST)
            sheet.paste(enlarged, (x + 70, top + 24), enlarged)
    path = HERE / 'contact-native-member.png'
    save_png(path, sheet, check)
    outputs.append({**ref(path), 'sourceKeys': ['member/' + symbol for symbol in IDS],
                    'normalIsSourceAlias': False, 'inspectionCanvasIsRuntimeClippingWindow': False})
    return outputs


def verify_semantic_repair_source(audits):
    path = HERE / 'semantic-repair-source-audit.json'
    if not path.is_file():
        raise ValueError('Source007 blush-only phase semantic evidence must be retained before export')
    audit = json.loads(path.read_bytes())
    ref(ROOT / audit['sourceContract']['file'], audit['sourceContract']['sha256'])
    baseline = Image.open(HERE / 'references/source-frames/normal/007/00.png').convert('RGBA')
    for record in audit['sourceEvidence']:
        frame = record['sourceFrame']
        ref(ROOT / frame['file'], frame['sha256'])
        image = Image.open(ROOT / frame['file']).convert('RGBA')
        bounds = record['blushRegionLTRB']
        differences = [(x, y) for y in range(image.height) for x in range(image.width)
                       if baseline.getpixel((x, y)) != image.getpixel((x, y))]
        if len(differences) != record['differentRawPixelCountComparedToFrame0'] or any(
                not (bounds[0] <= x < bounds[2] and bounds[1] <= y < bounds[3]) for x, y in differences):
            raise ValueError('Source007 same-eye/mouth blush-only evidence differs')
    original = audit['originalGeneratedMismatch']
    for entry in (original['master'], original['generationRecord'], audit['ownSameFamilyReference'], audit['referenceProvenance']):
        ref(ROOT / entry['file'], entry['sha256'])
    selected = next(record for record in audits if record['job'] == 'round-02')
    if selected['master']['sha256'] == original['master']['sha256']:
        raise ValueError('Known raw-v1 semantic drift007/4 requires actual image edit: keep same closed eyes/kiss mouth, vary blush only')
    return ref(path)


def export(sources, originals, contract, contacts, jobs, check):
    cells, origins, audits = load_painted_cells(jobs, check)
    semantic_source_audit = verify_semantic_repair_source(audits)
    prepared = []
    for source in sources:
        symbol, key = source['sourceId'], source['sourceKey']
        if source['kind'] == 'normal':
            replacements, operations, registration = normal_registration(source, cells)
        else:
            selected = MEMBER_PHASE[symbol]
            frame = source['frames'][0]
            replacement, operation = static.visible_fit_full_cell(cells[(symbol, selected)], (frame['width'], frame['height']))
            operation.update({'memberArtworkDerivedFromOwnNormalFrame': selected,
                              'normalIsSourceAlias': False, 'originalMemberSourceSha256': source['sourceSha256']})
            replacements, operations = {0: replacement}, {0: operation}
            registration = {'sourceKey': key, 'derivedFromOwnNormalPhase': selected,
                            'normalIsSourceAlias': False, 'originalMemberContainerPreserved': True,
                            'visualAccepted': False, 'nativeRuntimeVerified': False}
        output, _, decoded = codec.replace_frames(originals[key], replacements)
        cursor = 0
        for native in source['metadata']['frames']:
            start = native['pixelDataOffset']
            if originals[key][cursor:start] != output[cursor:start]:
                raise ValueError('Original nonpixel container bytes changed')
            cursor = start + native['pixelByteLength']
        if (len(output) != len(originals[key]) or originals[key][cursor:] != output[cursor:]
                or sha(output) == source['sourceSha256'] or zlib.decompress(zlib.compress(output)) != output):
            raise ValueError('Container extent, suffix, replacement identity or compression replay failed')
        metadata, _ = codec.reader.inspect_dimg(output, metadata_only=True)
        if (not metadata['strictDeclaredStructureAccepted'] or metadata['trailingByteLength']
                or (metadata['version'], metadata['directions'], metadata['frameCount'], metadata['declaredCanvas']) !=
                   (source['metadata']['version'], source['metadata']['directions'], source['metadata']['frameCount'],
                    source['metadata']['declaredCanvas']) or len(decoded) != source['sourcePositions']):
            raise ValueError('Original complete frame declaration changed')
        source_keys, own_keys = {}, {}
        for native, picture in decoded:
            index = native['index']
            frame = source['frames'][index]
            if (picture.size, native['pixelMode'], native['frameOffset']) != (
                    (frame['width'], frame['height']), 3, frame['frameOffset']):
                raise ValueError('Encoded phase dimensions, mode or original raw offset changed')
            if picture.getchannel('A').getextrema()[0] != 0 or picture.getchannel('A').getextrema()[1] < 128:
                raise ValueError('Native phase lost genuine transparent visible art')
            source_keys[index] = (frame['width'], frame['height'], frame['decodedRgbaSha256'])
            own_keys[index] = (picture.size, sha(picture.tobytes()))
        for first in source_keys:
            for second in source_keys:
                if (source_keys[first] == source_keys[second]) != (own_keys[first] == own_keys[second]):
                    raise ValueError(f'{key}: source repeat classes changed or distinct source phases collapsed')
        prepared.append((source, output, decoded, operations, registration))
    evidence_by_generation = {audit['generationRecord']['file']: audit['verifiedGenerationEvidenceFiles'] for audit in audits}
    items, registrations = [], []
    for source, output, decoded, operations, registration in prepared:
        symbol, key = source['sourceId'], source['sourceKey']
        patch = HERE / 'patch' / source['nativePath']
        save(patch, output, check)
        frames, verified = [], {}
        for native, picture in decoded:
            index = native['index']
            source_frame = source['frames'][index]
            if source['kind'] == 'member':
                original_phase = MEMBER_PHASE[symbol]
            else:
                original_phase = source_frame['sameSourceRasterAsFrame']
                if original_phase is None:
                    original_phase = index
            origin = origins[(symbol, original_phase)]
            for entry in evidence_by_generation[origin['generationRecord']['file']]:
                verified[entry['file']] = entry
            for entry in base.evidence({'provenance': origin['provenance']}):
                previous = verified.setdefault(entry['file'], entry)
                if previous != entry:
                    raise ValueError('Conflicting round-phase provenance identity')
            path = HERE / 'decoded' / key / f'{index:02}.png'
            save_png(path, picture, check)
            bounds = picture.getchannel('A').point(lambda value: 255 if value >= 8 else 0).getbbox()
            frames.append({**ref(path), 'index': index, 'sourceFrameIndex': index, 'empty': False,
                           'width': native['width'], 'height': native['height'], 'pixelMode': 3,
                           'frameOffset': native['frameOffset'], 'decodedRgbaSha256': sha(picture.tobytes()),
                           'decodedAlpha8BBox': list(bounds), 'alphaExtrema': list(picture.getchannel('A').getextrema()),
                           'derivedFrom': origin, 'operation': operations[index],
                           'sourceOriginalFrame': source_frame,
                           'sameOwnRasterAsFrame': source_frame['sameSourceRasterAsFrame'],
                           'sourceFrameDurationMs': None})
        items.append({**ref(patch), 'sourceKey': key, 'sourceId': symbol, 'kind': source['kind'],
                      'nativePath': source['nativePath'], 'sourceSha256': source['sourceSha256'],
                      'sourcePacked': False, 'sourceLoose': True, 'frames': frames,
                      'sourceDeclaredCanvas': source['metadata']['declaredCanvas'],
                      'verifiedPaintEvidenceFiles': [verified[name] for name in sorted(verified)],
                      'registration': registration, 'sourceRepeatClassesPreserved': True,
                      'sourceFrameOrderPreserved': True, 'nonpixelSourceBytesPreserved': True,
                      'technicalFormatVerified': True, 'sourceAlphaReused': False, 'sourcePixelsReused': False,
                      'normalIsMemberSourceAlias': False, 'sourceFrameDurationMs': None,
                      'nativeTimingVerified': False, 'nativeRuntimeVerified': False,
                      'visualAccepted': False, 'accepted': False})
        registrations.append(registration)
    if len(items) != 48 or sum(len(item['frames']) for item in items) != 168:
        raise ValueError('Complete48-resource168-position scope changed')
    save_json(HERE / 'registration-audit.json', {
        'schemaVersion': 1, 'items': registrations, 'oneScalePerNormalExpressionFamily': True,
        'sameSourceRgbaOnlyForWithinResourceReuse': True, 'normalIndependentPaintedCells': 82,
        'memberIndependentNativeContainers': 24, 'normalIsMemberSourceAlias': False,
        'visibleAlpha8PixelsClipped': 0,
        'lowAlpha1To7PixelsClipped': sum(operation.get('lowAlpha1To7PixelsClipped', 0)
            for _, _, _, operations, _ in prepared for operation in operations.values()),
        'sourceTimingVerified': False, 'nativeRuntimeVerified': False, 'visualAccepted': False}, check)
    previews = native_contacts(items, check)
    generation_records = {}
    for item in items:
        for entry in item['verifiedPaintEvidenceFiles']:
            path = ROOT / entry['file']
            if path.parent == HERE and path.name.startswith('mother-') and path.name.endswith('.png.generation.json'):
                generation_records[entry['file']] = json.loads(path.read_bytes()).get('generationCount')
    manifest = {'schemaVersion': 1, 'scope': 'Original white-jade cloud-face normal24 plus independent member24 native emotes',
                'sourceContract': contract, 'sourceContacts': contacts, 'items': items,
                'convertedNativeResourceCount': 48, 'sourcePositions': 168,
                'normalSourceResources': 24, 'normalSourcePositions': 144,
                'independentPaintedPhaseCells': 82, 'confirmedWithinNormalReusedPositions': 62,
                'independentMemberResources': 24, 'normalIsMemberSourceAlias': False,
                'imagegenJobs': ref(HERE / 'imagegen-jobs.json'), 'identity': jobs['identity'],
                'masterGridAudits': [ref(HERE / 'grid-audits' / f"{audit['job']}.json") for audit in audits],
                'explicitMasterSelection': ref(HERE / 'master-selection.json') if (HERE / 'master-selection.json').is_file() else None,
                'semanticRepairSourceAudit': semantic_source_audit,
                'registrationAudit': ref(HERE / 'registration-audit.json'), 'previews': previews,
                'converterSources': [ref(Path(__file__).resolve()), ref(ROOT / 'scripts/build-native-emotion-props-motion.py'),
                                     ref(ROOT / 'scripts/build-native-emotion-static.py'), ref(ROOT / 'scripts/build-native-emotion-symbols.py'),
                                     ref(ROOT / 'scripts/native-ui-format.py'), ref(ROOT / 'scripts/inspect-reference-dimg.py')],
                'pillowVersion': PILLOW_VERSION, 'art_source': 'host_image', 'newModelGeneration': False,
                'nativeBuildInvokesImageModel': False, 'selectedMasterAtlasCount': len(audits),
                'recordedBatchGenerationCountsByFile': generation_records,
                'recordedBatchImageModelCalls': sum(generation_records.values()) if all(isinstance(value, int) for value in generation_records.values()) else None,
                'sourceFrameStructurePreserved': True, 'nonpixelSourceBytesPreserved': True,
                'sourceAlphaReused': False, 'sourcePixelsReused': False,
                'sourceRepeatClassesPreserved': True, 'sourceTimingVerified': False,
                'sourceFrameDurationMs': None, 'nativeRuntimeVerified': False, 'visualAccepted': False,
                'accepted': False, 'installedToClient': False, 'providedClientMutated': False,
                'allEmotionArtComplete': False, 'allUiArtComplete': False, 'fullGameArtComplete': False}
    save_json(HERE / 'manifest.json', manifest, check)
    delivery = {**jobs, 'scope': manifest['scope'], 'manifest': ref(HERE / 'manifest.json'),
                'nativeCandidatesExported': 48, 'nativeCandidatePositionsExported': 168,
                'independentOwnPaintedPhaseCells': 82, 'memberIndependentNativeCandidates': 24,
                'masterGridAudits': manifest['masterGridAudits'], 'registrationAudit': manifest['registrationAudit'],
                'previews': previews, 'recordedBatchGenerationCountsByFile': generation_records,
                'semanticRepairSourceAudit': semantic_source_audit,
                'recordedBatchImageModelCalls': manifest['recordedBatchImageModelCalls']}
    save_json(ROOT / 'docs/NATIVE_EMOTION_ROUND_20261116.json', delivery, check)
    lines = ['# 白玉团团灵圆耳与member原生候选', '',
             '48件资源、168个原位全部具原生候选；normal24件144位由82个独立绘画相位和62个确证重复原位组成。'
             'member24件从同号适当自有高分辨率相位单独缩放，仍分别保留独立源容器和原几何/偏移；不是normal的source别名。', '',
             '原帧尺寸、offset、模式、位置顺序和所有非像素字节保留。普通同尺寸相位在原frame局部坐标统一注册，'
             '浮心/怒气扩大帧按真实原几何扩展；同源重复像素直接复用对应自有最终像素，原offset摆动不抵消。', '',
             '源002的两对单像素脸色差、016的大叹气两像素耳色差据实作为独立材质变体，仍占82个独立绘画格；'
             '没有把色差假称新眼口动作。原时长、fps、循环、运行分支和用户视觉仍待验。', '',
             '初始round-02/v1的007/4出现睁开湿润眼，和同组其余三格闭眼噘嘴不同；'
             '来源像素比较证明007四状态仅颊红变化、眼口相同。已通过内置图像工具实际编辑并选择修复母图，'
             '保留原始输出和semantic-repair-source-audit.json，不以错误的新眼动作冒充原颊红相位。', '',
             '所有实际Alpha≥8沟槽通过，完整母图和RGBA格保留，不做最大连通域删除；任何Alpha≥8裁切拒绝导出。', '',
             '| 原生浅深底预览 |', '| --- |']
    lines.extend(f"| [{Path(preview['file']).name}](../{preview['file']}) |" for preview in previews)
    lines.extend(['', '实际安装以交付回执为准。完整UI、全部表情、整款美术与手游仍未因此验收。', '',
                  '重放：`scripts/build-native-emotion-round.py --check`，不写文件。'])
    save(ROOT / 'docs/NATIVE_EMOTION_ROUND_20261116.md', ('\n'.join(lines) + '\n').encode('utf-8'), check)
    save(HERE / 'README.md', ('# 白玉团团灵原生表情候选\n\n'
         '24个普通表情/144原位与24个独立member原位，82独立绘画相位。'
         '保持源几何/偏移/模式/顺序/非像素字节及确证重复关系。源时序、运行与用户视觉仍待验。\n\n'
         '[交付说明](../../../docs/NATIVE_EMOTION_ROUND_20261116.md)\n').encode('utf-8'), check)
    print(json.dumps({'nativeResources': 48, 'sourcePositions': 168, 'independentPaintedPhaseCells': 82,
                      'memberIndependentSourceContainers': 24, 'sourceRepeatClassesPreserved': True,
                      'visibleAlpha8PixelsClipped': 0, 'replay': check, 'installed': False}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prepare-sources', action='store_true')
    parser.add_argument('--prepare', action='store_true')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    sources, rasters, originals = prepare_sources(args.check)
    contract, contacts = source_contacts(sources, rasters, args.check)
    if args.prepare_sources:
        print(json.dumps({'sourceResources': len(sources), 'sourcePositions': 168,
                          'normalIndependentRasters': 82, 'sourceContract': contract,
                          'sourceContacts': contacts, 'replay': args.check}))
        return
    if args.prepare:
        jobs = prepare_jobs(sources, rasters, contract, contacts, args.check)
        print(json.dumps({'jobs': len(jobs['jobs']), 'independentPaintedCells': 82,
                          'sourceResources': 48, 'sourcePositions': 168,
                          'jobFile': ref(HERE / 'imagegen-jobs.json'), 'replay': args.check}))
        return
    jobs = prepare_jobs(sources, rasters, contract, contacts, args.check, publish_docs=False)
    export(sources, originals, contract, contacts, jobs, args.check)


if __name__ == '__main__':
    main()
