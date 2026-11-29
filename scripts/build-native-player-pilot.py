"""Read a fixed client's player data and source rasters without executing it.

This stage prepares evidence only. It never generates or installs character art.
"""
import argparse
import ast
from collections import defaultdict
from configparser import ConfigParser
import hashlib
from importlib import util
import io
import json
from pathlib import Path
import re
import zipfile
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'assets/native-client-characters/player-pilot-v1'
HERE = BASE
DOC = ROOT / 'docs/NATIVE_PLAYER_PILOT_20261129.json'
ARCHIVE = ROOT / '.artifacts/reference-inputs/QQTang-Local-v1.3.4.zip'
ARCHIVE_SHA = 'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7'
PREFIX = 'QQTang-Local/runtime/client-patched/'
MAPPING = ROOT / 'assets/characters/motion-generated/roster-skin-mapping-20261028.json'
ROLE = 9
IDENTITIES = {9: 'daoist-child', 15: 'paper-kite-wanderer', 16: 'cinnabar-seal-keeper'}
SPEC = util.spec_from_file_location('pilot_frozen_reader', ROOT / 'scripts/inspect-reference-dimg.py')
reader = util.module_from_spec(SPEC)
SPEC.loader.exec_module(reader)


def require(value, message):
    if not value:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def ref(path):
    path = path.resolve(strict=True)
    require(path.is_relative_to(ROOT), 'Reference escaped repository')
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': sha(path.read_bytes())}


def save(path, data, check):
    resolved = path.resolve()
    require(resolved.is_relative_to(HERE.resolve()) or resolved in (DOC.resolve(), DOC.with_suffix('.md').resolve()),
            'Player pilot output escaped isolated scope')
    for parent in (path, *path.parents):
        if parent == ROOT:
            break
        require(not parent.exists() or not (parent.is_symlink() or getattr(parent, 'is_junction', lambda: False)()),
                'Player pilot output traverses a link')
    if check:
        require(path.read_bytes() == data, 'Read-only player pilot replay differs: ' + str(path))
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)


def save_json(path, value, check):
    save(path, (json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + '\n').encode(), check)


def save_png(path, picture, check):
    stream = io.BytesIO()
    picture.save(stream, format='PNG', optimize=True)
    save(path, stream.getvalue(), check)
    with Image.open(path) as actual:
        require((actual.mode, actual.size, actual.tobytes()) == (picture.mode, picture.size, picture.tobytes()),
                'Source PNG readback differs')


def text(raw):
    require(len(raw) <= 512000 and b'\0' not in raw, 'Invalid bounded text source')
    for encoding in ('utf-8-sig', 'gb18030'):
        try:
            return raw.decode(encoding).replace('\r\n', '\n').replace('\r', '\n'), encoding
        except UnicodeDecodeError:
            pass
    raise ValueError('Source text has no supported strict encoding')


def registry_literals(value):
    tree = ast.parse(value)
    require(sum(1 for _ in ast.walk(tree)) <= 10000, 'Registry AST limit exceeded')
    names, locations = {}, {}
    def literal(node, depth=0):
        require(depth <= 16, 'Registry literal depth exceeded')
        if isinstance(node, ast.Constant) and isinstance(node.value, (str, int, float, bool, type(None))):
            return node.value
        if isinstance(node, ast.Name) and node.id in names:
            return names[node.id]
        if isinstance(node, (ast.List, ast.Tuple)):
            require(len(node.elts) <= 2000, 'Registry collection limit exceeded')
            return [literal(n, depth + 1) for n in node.elts]
        if isinstance(node, ast.Dict):
            require(len(node.keys) <= 2000, 'Registry dictionary limit exceeded')
            return {literal(k, depth + 1): literal(v, depth + 1) for k, v in zip(node.keys, node.values)}
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            return -literal(node.operand, depth + 1)
        raise ValueError('Nonliteral registry AST rejected: ' + type(node).__name__)
    for statement in tree.body:
        require(isinstance(statement, ast.Assign) and len(statement.targets) == 1
                and isinstance(statement.targets[0], ast.Name), 'Registry must contain simple assignments only')
        name = statement.targets[0].id
        names[name] = literal(statement.value)
        locations[name] = statement.lineno
    return names, locations


def contact(resource, pictures, check):
    frames = resource['metadata']['frames']
    canvas = resource['metadata']['declaredCanvas']
    left = min([0] + [f['frameOffset'][0] for f in frames if not f['empty']])
    top = min([0] + [f['frameOffset'][1] for f in frames if not f['empty']])
    right = max([canvas[0]] + [f['frameOffset'][0] + f['width'] for f in frames if not f['empty']])
    bottom = max([canvas[1]] + [f['frameOffset'][1] + f['height'] for f in frames if not f['empty']])
    require(0 < right-left <= 1024 and 0 < bottom-top <= 1024, 'Source contact coordinate range excessive')
    scale = min(2, 192 / (right-left), 196 / (bottom-top))
    outputs = []
    for start in range(0, len(frames), 24):
        subset = frames[start:start+24]
        columns = min(6, len(subset))
        sheet = Image.new('RGB', (columns*220, ((len(subset)+columns-1)//columns)*252), '#eee8dc')
        draw = ImageDraw.Draw(sheet)
        for local, frame in enumerate(subset):
            x, y = local % columns*220, local // columns*252
            view = Image.new('RGBA', (right-left, bottom-top), (0, 0, 0, 0))
            if not frame['empty']:
                view.alpha_composite(pictures[frame['index']], (frame['frameOffset'][0]-left, frame['frameOffset'][1]-top))
            view = view.resize((max(1, round(view.width*scale)), max(1, round(view.height*scale))), Image.Resampling.NEAREST)
            sheet.paste(view, (x+8, y+26), view)
            draw.text((x+5, y+4), f'{resource["id"]} f{frame["index"]}'+(' EMPTY' if frame['empty'] else ''), fill='#244c41')
            if not frame['empty']:
                draw.text((x+5, y+226), f'{frame["width"]}x{frame["height"]} off={frame["frameOffset"]}', fill='#244c41')
        path = HERE / 'source-contacts' / f'{resource["id"]}-page-{start//24+1:02}.png'
        save_png(path, sheet, check)
        members = [{'frameIndex': f['index'], 'empty': f['empty'],
                    'sourcePng': resource['decodedFrames'][f['index']].get('png'),
                    'rawOffset': f.get('frameOffset')} for f in subset]
        save_json(Path(str(path)+'.source.json'), {'schemaVersion': 1, **ref(path),
            'sourceNativePath': resource['nativePath'], 'sourceContainerSha256': resource['sourceSha256'],
            'members': members, 'displayOriginRawXY': [left, top], 'displayScaleOnly': scale,
            'operation': 'Read-only reference frames on a shared raw coordinate canvas; no per-frame bbox fit, mirroring, or native art adoption',
            'cardinalDirectionsNotInferredFromHeader': True, 'referenceOnly': True}, check)
        outputs.append(ref(path))
    return outputs


def phase_plan(source, check):
    view_path = HERE/'actual-views-20261129.json'
    if not view_path.is_file():
        return None  # Source preparation precedes actual source-image viewing.
    viewed = json.loads(view_path.read_bytes())
    require(viewed['sourceEvidence'] == ref(HERE/'source-evidence.json')
            and viewed['actualFullIdentityMaster'] == source['actualFullIdentityMaster'], 'Viewed source identity changed')
    by_id = {r['id']: r for r in source['resources']}
    require(len(viewed['sourceContactsActuallyOpened']) == len(by_id), 'Incomplete actual source-contact viewing')
    for row in viewed['sourceContactsActuallyOpened']:
        require(row['contacts'] == by_id[row['resourceId']]['sourceContacts'], 'Actually viewed contact SHA differs')
    resource_by_path = {r['nativePath'].casefold(): r for r in source['resources']}
    grouped_aliases = {}
    for index, alias in enumerate(source['exactCompleteRgbaAliases']):
        for position in alias['positions']:
            grouped_aliases[(position['nativePath'], position['frameIndex'])] = index
    compositions = []
    order_labels = ('right', 'up', 'left', 'down')
    for action in ('stand', 'walk'):
        layers = source['pilotActualIni']['sections'][action]
        bank = {layer: resource_by_path[f'object/{layer}/{layer}{identifier}_{action}.img'.casefold()]
                for layer, identifier in layers.items()}
        count = 4 if action == 'stand' else 24
        require(all(r['metadata']['frameCount'] == count and r['metadata']['directions'] == 4
                    and r['metadata']['declaredCanvas'] == [100,100] for r in bank.values()),
                'Pilot stand/walk source alignment differs')
        sheet = Image.new('RGB', (4*260, (1 if action == 'stand' else 6)*244), '#eee8dc')
        draw = ImageDraw.Draw(sheet)
        poses, signatures = [], defaultdict(list)
        for frame_index in range(count):
            group = frame_index if action == 'stand' else frame_index//6
            direction = order_labels[group]
            z = source['sourceLayerZConfiguration']['declaredValues'][action]
            order = sorted(bank, key=lambda layer: z[f'{layer}_z_{direction}'])
            canvas = Image.new('RGBA', (100,100), (0,0,0,0))
            components = []
            for layer in order:
                resource = bank[layer]
                frame = resource['metadata']['frames'][frame_index]
                decoded = resource['decodedFrames'][frame_index]
                if not frame['empty']:
                    with Image.open(ROOT/decoded['png']['file']) as picture:
                        canvas.alpha_composite(picture, tuple(frame['frameOffset']))
                components.append({'layer': layer, 'declaredZ': z[f'{layer}_z_{direction}'],
                    'nativePath': resource['nativePath'], 'sourceFrameIndex': frame_index,
                    'rawOffset': frame.get('frameOffset'), 'nativeSize': [frame.get('width'), frame.get('height')],
                    'empty': frame['empty'], 'completeRgbaSha256': decoded.get('completeRgbaSha256'),
                    'png': decoded.get('png')})
            signature = sha(json.dumps([{k:c[k] for k in ('layer','rawOffset','nativeSize','empty','completeRgbaSha256')}
                                        for c in components], sort_keys=True).encode())
            signatures[signature].append(frame_index)
            dest = HERE/'source-composites'/f'{action}-frame-{frame_index:03}.png'
            save_png(dest, canvas, check)
            pose = {'frameIndex': frame_index, 'visualDirectionGroup': group,
                'visualFacingFromActuallyViewedComposite': direction, 'phaseIndexWithinObservedGroup': 0 if action=='stand' else frame_index%6,
                'sourceComponents': components, 'sourceComponentSignature': signature, 'diagnosticComposite': ref(dest),
                'rawCanvas': [100,100], 'sourceCoordinateOrigin': [0,0], 'sourceGroundRoot': None,
                'diagnosticDrawOrder': order, 'drawOrderPolicy': 'Ascending actual player_z.ini declarations; executable comparator/runtime layering not independently verified'}
            poses.append(pose)
            x, y = group*260, (0 if action=='stand' else frame_index%6)*244
            draw.text((x+4,y+3), f'{action} f{frame_index} visual={direction}', fill='#244c41')
            large = canvas.resize((200,200), Image.Resampling.NEAREST)
            sheet.paste(large, (x+15,y+26), large)
        path = HERE/f'source-composite-{action}.png'
        save_png(path, sheet, check)
        save_json(Path(str(path)+'.source.json'), {'schemaVersion':1, **ref(path), 'members':poses,
            'sourceZConfiguration': source['sourceLayerZConfiguration'],
            'operation':'Source-only diagnostic alpha composition in raw100px coordinates, then2x NEAREST display; no per-frame bbox fit or new art',
            'runtimeScreenshot':False,'actualNativeOcclusionOrderVerified':False}, check)
        compositions.append({'action': action, 'contact': ref(path), 'poses': poses,
            'componentwiseTrueAliasGroups': [indices for indices in signatures.values() if len(indices)>1],
            'allLayerSignatureUniqueCount': len(signatures), 'frameDurationMs': None})
    planned = []
    for resource in source['resources']:
        match = re.fullmatch(r'object/([^/]+)/\1([0-9]+)_(.+)\.img', resource['nativePath'], re.I)
        require(match, 'Unexpected source family name')
        layer, identifier, suffix = match.groups()
        possible_consumers = sorted({player['roleId'] for player in source['players']
            if any(ls.get(layer) == identifier for ls in player['sections'].values())})
        shared = len(possible_consumers)>1
        observations = next(row['observation'] for row in viewed['sourceContactsActuallyOpened']
                            if row['resourceId']==resource['id'])
        references = [
            {'absolutePath': source['actualFullIdentityMaster']['absolutePath'], 'purpose': f'{source["pilotIdentity"]["displayName"]}完整身份母图：脸型/发饰/颜色/服装；只锁身份，不把单张手势或道具静态姿势复制成全部动作'},
            {'absolutePath': str((ROOT/'references/image/current-20261127/01-mail-event.png').resolve()), 'purpose': '用户指定邮件UI的玉绿、象牙白、暖金颜色与细腻材质；原F盘字节不变快照'},
            {'absolutePath': str((ROOT/'references/image/current-20261127/team-ui-v2.png').resolve()), 'purpose': '用户指定组队UI的圆润Q版造型、边缘与材质；原F盘字节不变快照'},
            {'absolutePath': str((ROOT/resource['sourceContacts'][0]['file']).resolve()), 'purpose': '本原生文件全部相位的完整形状、方向与raw offset；仅结构参考，不借源Alpha蒙皮'}]
        members = [{'absolutePath': f['absolutePath'], **f['png'], 'frameIndex': f['frameIndex']}
                   for f in resource['decodedFrames'] if not f['empty']]
        planned.append({'resourceId':resource['id'],'nativePath':resource['nativePath'],
            'sourceObservationFromActualView':observations,'exactNameIniConsumerRoleIds':resource['allExactNameConsumerRoleIds'],
            'possibleSameStemConsumerRoleIds':possible_consumers,
            'sameStemConsumersAreNotRuntimeBindingProof':True,
            'sharedGenericPartsOnly':shared,
            'identityExclusivePaintForbidden':shared,
            'generationReady':False,
            'preGenerationConstraints':[
                '共享head/body/foot只画通用无五官头/裸躯干与手/裸足，不画个人脸发、衣袍、专属道具或鞋。' if shared else '只在此专属原生层的真实矩形和原offset内规划本角色对应部件；不能暗改公共层。',
                '每相位保留完整源坐标约束，用统一比例/actor坐标注册；不得逐帧A8 bbox居中fit。',
                '_m灰片的实际区域/几何/帧数单独处理；没有加载语义证明前不猜染色mask或整身灰款。' if suffix.endswith('_m') else '保留实际source状态/帧序，不按文件名伪造未见动作。',
                '先锁定可用原生层分解、遮挡和葫芦衣摆容纳方案，再交root逐图实际打开引用后内置IG。'],
            'suggestedReferenceImages':references,'referenceCompositeOriginals':members,
            'frames':[{'index':f['index'],'empty':f['empty'],'rawOffset':f.get('frameOffset'),
                'size':[f.get('width'),f.get('height')],'pixelMode':f.get('pixelMode'),
                'sourceRgbaAliasGroup':grouped_aliases.get((resource['nativePath'],f['index'])),
                'keepEmptyNativePosition':f['empty'],'requiresOwnArtForVisiblePosition':not f['empty'],
                'sourceAliasReuseRequiresExplicitGeometryAndSharedContextCheck':not f['empty'] and (resource['nativePath'], f['index']) in grouped_aliases,
                'durationMs':None,'nativeGroundRoot':None} for f in resource['metadata']['frames']]})
    plan = {'schemaVersion':1,'id':'native-player-pilot-v1-complete-source-phase-plan',
        'sourceEvidence':ref(HERE/'source-evidence.json'),'sourceContract':ref(HERE/'source-contract.json'),
        'actualViews':ref(view_path),'processor':ref(Path(__file__).resolve()),
        'pilotRoleId':ROLE,'identityId':source['pilotIdentity']['identityId'],'resourcePlans':planned,'sourceCompositePlans':compositions,
        'sourcePositionsPlanned':source['declaredPositions'],'nonemptySourcePositionsPlanned':source['nonemptyPositions'],
        'sourceUniqueRgbaClasses':source['independentCompleteRgbaClasses'],
        'proofBoundary':'All source positions and exact-name consumers are enumerated. Same-stem action-bank binding, executable z comparator, ground/root and m semantics remain explicit gaps, not invented dispatch.',
        'remainingDecisions':[
            {'id':'native-action-resolution','detail':'Exact INI action+layer named resources are complete for selectedRole16; Role9 missing-name fallback is kept only in its preserved comparison and is not a blocker for16.' if ROLE==16 else 'See explicit unresolved exact-name bindings; no guessed fallback applied.'},
            {'id':'m-variant-semantics','detail':'Source_m is a gray partial region with its own frame count/geometry. Do not mechanically copy base frames or convert a whole actor to gray; actual intended loading/channel semantics remain unknown.'},
            {'id':'identity-layer-layout','detail':'Full master sleeves/props/hair envelope must be adapted to explicitly registered private native layer windows. Keep neutral shared layers; no personal outfit/prop painted onto shared body/head/foot.'},
            {'id':'ground-and-attachment','detail':'Preserve source offset/canvas with one common transform per proved coordinate system. Ground/head attachment semantics remain unknown; do not infer sole lock from bbox bottoms.'},
            {'id':'occlusion-runtime','detail':'player_z.ini provides numeric per-direction z declarations. Ascending-z composites are diagnostic; native compare direction/runtime overlay is unexecuted.'},
            {'id':'source-timing','detail':'Source frame order/count known. Frame durations, loop/event boundaries, and raw300 registry units remain unknown.'}],
        'imagegenSubmissionCount':0,'generationPerformed':False,'nativeCandidatesExported':0,
        'nativeRuntimeVerified':False,'visualAccepted':False,'completeCharacterNativeLoop':False}
    path = HERE/'complete-phase-plan.json'
    save_json(path, plan, check)
    return ref(path)


def initial_jobs(source, check):
    """Immutable first identity/layout and whole-actor trigger raster requests."""
    if ROLE != 16 or not (HERE/'complete-phase-plan.json').is_file():
        return None
    require(source['pilotDeclaredBindingCount'] == source['pilotExactNamedBindingCount'] == 22,
            'Role16 first jobs require all22 exact source bindings')
    plan = json.loads((HERE/'complete-phase-plan.json').read_bytes())
    stand = next(a for a in plan['sourceCompositePlans'] if a['action']=='stand')
    by_path = {r['nativePath']:r for r in source['resources']}
    # All guides keep the complete100x100 local canvas and raw source offsets.
    def guide(name, poses):
        sheet = Image.new('RGB', (1200,1200), '#eee8dc')
        draw = ImageDraw.Draw(sheet)
        originals, composites = [], []
        for cell in range(4):
            x, y = cell%2*600, cell//2*600
            for k in range(0,601,150):
                draw.line((x+k,y,x+k,y+600), fill='#cbd3c9')
                draw.line((x,y+k,x+600,y+k), fill='#cbd3c9')
            if cell >= len(poses):
                draw.text((x+8,y+8),'EMPTY CELL - no native position',fill='#244c41')
                continue
            pose = poses[cell]
            with Image.open(ROOT/pose['png']['file']) as picture:
                canvas = Image.new('RGBA',(100,100))
                if pose.get('already100pxComposite'):
                    require(picture.size==(100,100), 'Stand composite extent differs')
                    canvas.paste(picture,(0,0))
                else:
                    canvas.alpha_composite(picture,tuple(pose['rawOffset']))
                large = canvas.resize((600,600),Image.Resampling.NEAREST)
                sheet.paste(large,(x,y),large)
            draw.text((x+8,y+8),pose['label']+' | raw100x100',fill='#244c41')
            originals += pose['originalSourcePngs']
            composites.append({'cellIndex':cell,**pose})
        path=HERE/'generation-guides'/f'{name}.png'
        save_png(path,sheet,check)
        save_json(Path(str(path)+'.source.json'),{'schemaVersion':1,**ref(path),
            'grid':{'columns':2,'rows':2,'order':'row-major'},'logicalCanvasPerCell':[100,100],
            'logicalOriginPerCell':[0,0],'displayScale':6,'memberPoses':composites,
            'originalSourcePngs':originals,'referenceOnly':True,'notOwnRuntimeArt':True,
            'operation':'Source-only registration guide; full100px raw canvas, source offset unchanged,6x NEAREST, diagnostic grid/labels never adopted into own art'},check)
        return path
    stand_poses=[]
    for pose in stand['poses']:
        originals=[{'absolutePath':str((ROOT/c['png']['file']).resolve()),**c['png'],
            'nativePath':c['nativePath'],'frameIndex':c['sourceFrameIndex'],'rawOffset':c['rawOffset']}
            for c in pose['sourceComponents'] if not c['empty']]
        stand_poses.append({'nativeFrameIndex':pose['frameIndex'],'label':'stand f'+str(pose['frameIndex'])+' '+pose['visualFacingFromActuallyViewedComposite'],
            'png':pose['diagnosticComposite'],'already100pxComposite':True,'rawOffset':[0,0],
            'originalSourcePngs':originals,'visualFacing':pose['visualFacingFromActuallyViewedComposite']})
    stand_guide=guide('role16-stand-four-registered',stand_poses)
    layers=list(stand['poses'][0]['diagnosticDrawOrder'])
    parts=Image.new('RGB',(1000,250*len(layers)),'#eee8dc');draw=ImageDraw.Draw(parts);members=[]
    for row,layer in enumerate(layers):
        for col,pose in enumerate(stand['poses']):
            component=next(c for c in pose['sourceComponents'] if c['layer']==layer)
            canvas=Image.new('RGBA',(100,100))
            with Image.open(ROOT/component['png']['file'])as picture:canvas.alpha_composite(picture,tuple(component['rawOffset']))
            large=canvas.resize((250,250),Image.Resampling.NEAREST);parts.paste(large,(col*250,row*250),large)
            draw.text((col*250+3,row*250+3),f'{layer} f{col} off={component["rawOffset"]}',fill='#244c41')
            members.append({'absolutePath':str((ROOT/component['png']['file']).resolve()),**component['png'],
                'nativePath':component['nativePath'],'frameIndex':col,'rawOffset':component['rawOffset'],
                'sharedGenericPart':layer in ('head','body','foot')})
    parts_path=HERE/'generation-guides/role16-stand-eight-layers.png'
    save_png(parts_path,parts,check)
    save_json(Path(str(parts_path)+'.source.json'),{'schemaVersion':1,**ref(parts_path),'originalSourcePngs':members,
        'operation':'Each original stand layer placed at its raw100px offset,2.5x NEAREST; four sourceframes by eight source layers',
        'referenceOnly':True,'backFaceEyesAreIntentionallyHiddenBySeparateHairCap':True},check)
    trigger=by_path['object/cloth/cloth11601_trigger.img']
    groups=defaultdict(list)
    for frame in trigger['decodedFrames']:
        native=frame['metadata']
        groups[(tuple(native['frameOffset']),native['width'],native['height'],frame['completeRgbaSha256'])].append(frame['frameIndex'])
    aliases={indices[0]:indices for indices in groups.values()}
    representatives=list(aliases)
    require(len(representatives)==11 and trigger['metadata']['frameCount']==23,
            'Role16 trigger actual pose class census changed')
    descriptions={0:'正面微低头，双臂近身、眼眯笑，双足近并；不是站图复制',2:'身体明显收低，双臂弯抬近脸，双足向两侧分开，眼半闭',
        3:'收低姿态进一步抬头，发顶和脸整体上移，手部仍在面侧',4:'短促上提，身体和发顶位置显著高于0，双足回收近并',
        5:'身体再次收低，双臂近脸，双足分开；保留此帧自身offset',8:'低身/抬手相位，头身更偏右，不能复用居中2帧',
        12:'低身/抬手相位，整体偏左，保持此帧自身位置',14:'上提近并脚相位，整体偏左，不复制4帧的注册位置',
        20:'动作高峰大幅向上伸展，双臂向外上扬，双腿收束，发顶远高于0帧',
        21:'落回坐低相位，双腿向前露出黑鞋，头顶显著降低，双手上扬',
        22:'继续坐低回收相位，头身比21更低，双鞋朝前，保持该帧39x40原窗'}
    specs=[{'id':'role16-stand-layout-v1','name':'role16-stand-layout','action':'stand-layout-calibration',
        'poses':stand_poses,'guide':stand_guide,'detail':parts_path,
        'clauses':['f0朝画面右，右侧面，双臂自然近身，不照静态母图举印动作',
                   'f1完全背向，完整赤褐后卷发/发束/玉带遮住整个面层，不出现眼、眉、鼻、嘴或幽灵正脸',
                   'f2朝画面左，真实左侧面；发带方扣与发束按身份的左右关系，不把f0机械镜像',
                   'f3正面，细长铜眼带少量雀斑，双臂自然近身，米白玉绿衣和赤砂围腰清楚'],
        'nativePayloadExportableFromWholeActorSheet':False}]
    for page,start in enumerate(range(0,len(representatives),4),1):
        indices=representatives[start:start+4];poses=[]
        for index in indices:
            frame=trigger['decodedFrames'][index];native=frame['metadata'];png=frame['png']
            poses.append({'nativeFrameIndex':index,'sourceNativeAliases':aliases[index],
                'label':f'trigger f{index}', 'png':png,'rawOffset':native['frameOffset'],
                'rawFrameRectLTRB':[native['frameOffset'][0],native['frameOffset'][1],
                    native['frameOffset'][0]+native['width'],native['frameOffset'][1]+native['height']],
                'originalSourcePngs':[{'absolutePath':str((ROOT/png['file']).resolve()),**png,
                    'nativePath':trigger['nativePath'],'frameIndex':index,'rawOffset':native['frameOffset']}],
                'phaseObservation':descriptions[index]})
        path=guide(f'role16-trigger-registered-{page:02}',poses)
        specs.append({'id':f'role16-trigger-{page:02}-v1','name':f'role16-trigger-{page:02}',
            'action':'trigger','poses':poses,'guide':path,'detail':ROOT/trigger['sourceContacts'][0]['file'],
            'clauses':[f'源f{p["nativeFrameIndex"]}：{p["phaseObservation"]}；原矩形{p["rawFrameRectLTRB"]}'for p in poses],
            'nativePayloadExportableFromWholeActorSheet':True})
    records=[]
    for spec in specs:
        paths=[Path(source['actualFullIdentityMaster']['absolutePath']),
            ROOT/'references/image/current-20261127/01-mail-event.png',
            ROOT/'references/image/current-20261127/team-ui-v2.png',spec['guide'],spec['detail']]
        purposes=['赤砂完整原创身份：赤褐短卷发、玉绿编带金方扣、细长铜眼/雀斑、米白玉绿金边衣、赤砂围腰、方印与纸叠；锁身份不复制静态手势',
            '用户邮件UI的玉绿/象牙白/暖金/朱砂颜色和细腻材质；实际输入为F盘原图的字节不变项目快照',
            '用户组队UI的Q版形体、材质与清楚边缘；不复制UI文字或头像',
            '本页真实源相位在完整100x100坐标中的注册/姿势/方向，外部网格文字仅是参考，原图成员列在source sidecar',
            '真实原生分层形状和遮挡，尤其背面脸眼被独立hair/cap遮挡'if spec['action']=='stand-layout-calibration'else'该trigger文件真实23相位及顺序，仅参考动作/组件关系，不照搬旧红发或旧人物像素']
        clauses='\n'.join(f'第{i+1}格（2x2行优先）：{c}'for i,c in enumerate(spec['clauses']))
        empty=list(range(len(spec['poses']),4))
        prompt=('为原创游戏“灵葫大作战”的角色“赤砂”绘制原生Q版动作画稿。第一张是唯一身份母图；第二三张仅作道家Q版颜色、金玉木绢材质和完成度参考；第四张是本页真实源坐标/姿态导引；第五张是原生分层或完整源动作证据。'
            '输出恰好2列x2行的等大正方形注册格，行优先，每格完整逻辑画布100x100，整张正方形。每格同一原点(0,0)、同一缩放密度；每一个100px逻辑格直接对应一格画布，不裁切到人物包围盒、不逐帧居中、不把脚底强拉成同一水平线。'
            '画面无格线、无文字、无编号、无地面背景、无阴影底盘、无棋盘；人物外侧真正RGBA透明，不铺全格光雾。新画是细腻HD手绘Q版，不复制来源像素画法；按第四张保持原生的大头短身比例和每相位位置/运动幅度，切忌把较修长的身份立绘直接缩成同一站图。'
            '身份锁定赤褐短卷发、玉绿编带与金方云扣、细长琥珀铜眼与少量雀斑、象牙白内衣/玉绿金边短外衣、赤砂红围腰、白裤、玉绿金边圆靴。方印与三张云印纸在站走/动作时收束成腰部可见的小方印挂件和纸束，不举手扩出源姿态或改变手部运动；这是原生小尺寸下明确的道具收纳设计，不把身份物件画到共用裸躯干/头/足层。'
            '头脸体积、衣服、靴子和腰部道具跨格稳定；左右卷发、方扣和玉带关系按各真实视角重画，不镜像，不给背面加正面五官。cap实际是较宽外层发束/配件，hair是内层发芯；二者共同保持同一赤褐发型，背向必须完整遮挡面层的源正眼区域，后续不靠擦脸或改z补救。'
            '相位差异按源真实动作绘制，不能只平移整张站姿或换表情凑动作。遵守第四张每格的原位置与第五张姿态证据。所有角色/发束/指尖/靴尖/道具全留在该格，且不得扩出指定原生部件窗口；整个画布四周保留透明。'
            +('本页为四向站姿/身份注册校准，属于新原生身份母版，不是已拆分native层，不画任何动作尾迹。'if spec['action']=='stand-layout-calibration'else'本页为原生cloth11601_trigger完整整身相位，不是库存衣服小图。只按指定frame/相位姿态，不猜放泡玩法事件，也不猜时序或fps。')
            +'\n'+clauses+('与其余格一样保持相同注册原点。'if clauses else '')
            +('\n第4格完全实际Alpha0，空白无图案、无残影、无文字；它没有原生帧位置。'if empty else ''))
        details=[]
        for path,purpose in zip(paths,purposes,strict=True):
            details.append({**ref(path),'absolutePath':str(path.resolve()),'purpose':purpose,
                'sourceSidecar':ref(Path(str(path)+'.source.json'))if Path(str(path)+'.source.json').is_file()else None})
        job={'schemaVersion':1,'id':spec['id'],'sourceRoleId':16,'identityId':'cinnabar-seal-keeper',
            'action':spec['action'],'grid':{'columns':2,'rows':2,'order':'row-major'},
            'logicalCanvasPerCell':[100,100],'logicalOriginPerCell':[0,0],
            'registrationPolicy':'One uniform full-cell transform to100x100, then original source-coordinate rectangle only; no per-frame Alpha bbox centering/fit, no per-frame translations to floor, no sourceAlpha mask',
            'subjectCount':len(spec['poses']),'emptyCellIndices':empty,'cells':spec['poses'],
            'motherFile':(HERE/f'mother-{spec["name"]}-v1.png').relative_to(ROOT).as_posix(),
            'sourceContract':ref(HERE/'source-contract.json'),'actualSourceViews':ref(HERE/'actual-views-20261129.json'),
            'references':details,'sourceCompositeSidecars':[ref(Path(str(p)+'.source.json'))for p in paths if Path(str(p)+'.source.json').is_file()],
            'input':{'prompt':prompt,'referenced_image_paths':[str(p.resolve())for p in paths],'transparent_background':True},
            'scope': 'First registered native actor identity calibration'if spec['action']=='stand-layout-calibration'else'Whole-actor source-native trigger pose subset; complete23-position clip still requires all3 pages and exact alias/geometry reconstruction',
            'nativePayloadExportableFromWholeActorSheet':spec['nativePayloadExportableFromWholeActorSheet'],
            'sourceFrameDurationMs':None,'sourceGroundRoot':None,'headAttachment':None,
            'generationPerformed':False,'nativeRuntimeVerified':False,'visualAccepted':False,'completeCharacterNativeLoop':False}
        path=HERE/f'imagegen-job-{spec["id"]}.json'
        save_json(path,job,check or path.exists())
        records.append({**ref(path),'absolutePath':str(path.resolve()),'id':spec['id'],'action':spec['action'],
            'subjectCount':len(spec['poses']),'sourceFrameIndices':[p['nativeFrameIndex']for p in spec['poses']]})
    index={'schemaVersion':1,'sourceRoleId':16,'identityId':'cinnabar-seal-keeper','jobs':records,
        'triggerAliasMap':aliases,'triggerNativePositions':23,'triggerIndependentRegisteredPoses':11,
        'registrationFixedToSourceLogicalCanvas':True,'all22ExactNamedBindingsFound':True,
        'toolRoute':'Root builtin image_gen only; actually open all5 referenced input images before each call; do not infer generation from this plan',
        'generationPerformed':False,'nativeCandidatesExported':0,'completeCharacterNativeLoop':False}
    path=HERE/'ready-generation-jobs-v1.json';save_json(path,index,check)
    return ref(path)


def generation_reference_records(check):
    """Expand every planned output's five input images and composite originals.

    This is an input plan, not a claim that the root has submitted those images.
    The immutable job stays the authority for the actual future tool argument.
    """
    index_path = HERE/'ready-generation-jobs-v1.json'
    if ROLE != 16 or not index_path.is_file():
        return None
    index = json.loads(index_path.read_bytes())
    outputs, lines = [], ['# 赤砂首批画稿参考图', '',
        '本文件逐张列出已冻结请求中的五张输入及其拼图原图。当前仅是可提交的参考计划；实际生成调用、返回母图和实际输入记录须由主窗口另存，不能以计划冒充已经出图。',
        '项目内 mail/team 快照与所列 F 盘原图字节一致；实际请求输入采用项目快照绝对路径。所有 source PNG、注册格及动作接触表仅作结构参考，不是原创成品。', '']
    for spec in index['jobs']:
        path = ROOT/spec['file']
        require(ref(path) == {k:spec[k] for k in ('file','sha256')}, 'Frozen initial request SHA differs')
        job = json.loads(path.read_bytes())
        require(len(job['references']) == len(job['input']['referenced_image_paths']) == 5,
                'Each initial request must have exactly five image inputs')
        planned = {'job':ref(path), 'id':job['id'],
            'plannedMotherAbsolutePath':str((ROOT/job['motherFile']).resolve()),
            'generationCallObserved':False, 'inputs':[]}
        lines += [f'## {job["id"]}', '', f'计划成图：`{planned["plannedMotherAbsolutePath"]}`',
                  f'冻结请求：`{path.resolve()}`，SHA256 `{spec["sha256"]}`。', '', '参考图：', '']
        for number, image_ref in enumerate(job['references'], 1):
            image_path = Path(image_ref['absolutePath'])
            require(str(image_path) == job['input']['referenced_image_paths'][number-1]
                    and ref(image_path) == {k:image_ref[k] for k in ('file','sha256')},
                    'Initial request image argument/reference differs')
            entry = dict(image_ref)
            entry['compositeOriginals'], entry['intermediateComposites'] = [], []
            side_ref = image_ref['sourceSidecar']
            if side_ref:
                side_path = ROOT/side_ref['file']
                require(ref(side_path) == side_ref, 'Initial reference sidecar differs')
                side = json.loads(side_path.read_bytes())
                if side.get('sourceAbsolutePath'):
                    entry['byteIdenticalSnapshotOriginAbsolutePath'] = side['sourceAbsolutePath']
                originals = list(side.get('originalSourcePngs', []))
                for member in side.get('members', []):
                    member_ref = member.get('sourcePng')
                    if member_ref:
                        originals.append({**member_ref, 'absolutePath':str((ROOT/member_ref['file']).resolve()),
                            'frameIndex':member['frameIndex'], 'rawOffset':member['rawOffset'],
                            'nativePath':side['sourceNativePath']})
                for pose in side.get('memberPoses', []):
                    originals.extend(pose.get('originalSourcePngs', []))
                    if pose.get('already100pxComposite'):
                        entry['intermediateComposites'].append({**pose['png'],
                            'absolutePath':str((ROOT/pose['png']['file']).resolve()),
                            'purpose':'此格的八层原坐标合成；其全部原层 PNG 另列，不是运行截图'})
                seen = set()
                for member in originals:
                    member_path = Path(member.get('absolutePath') or str((ROOT/member['file']).resolve()))
                    digest = ref(member_path)
                    require(digest == {k:member[k] for k in ('file','sha256')}, 'Composite original source PNG differs')
                    key = (str(member_path), member.get('nativePath'), member.get('frameIndex'))
                    if key in seen:
                        continue
                    seen.add(key)
                    entry['compositeOriginals'].append({**member,'absolutePath':str(member_path),
                        'purpose':'此拼图的实际原图；提供完整形状、源相位/方向和 raw offset，不作 Alpha 蒙版或直接成品'})
            planned['inputs'].append(entry)
            lines += [f'{number}. `{image_path}` — {image_ref["purpose"]}。SHA256 `{image_ref["sha256"]}`。']
            if entry.get('byteIdenticalSnapshotOriginAbsolutePath'):
                lines += [f'   字节不变原图：`{entry["byteIdenticalSnapshotOriginAbsolutePath"]}`。']
            for composite in entry['intermediateComposites']:
                lines += [f'   中间合成：`{composite["absolutePath"]}` — {composite["purpose"]}。']
            if entry['compositeOriginals']:
                lines += ['', f'   拼图 `{image_path}` 所含原图（{len(entry["compositeOriginals"])} 张）：', '']
                for member in entry['compositeOriginals']:
                    lines += [f'   - `{member["absolutePath"]}` — `{member.get("nativePath")}` f{member.get("frameIndex")}，原 offset {member.get("rawOffset")}；{member["purpose"]}。']
                lines += ['']
        outputs.append(planned)
        lines += ['']
    target = HERE/'REFERENCE_IMAGES_INITIAL_20261129.json'
    save_json(target, {'schemaVersion':1,'scope':'Per-output immutable initial generation input plan',
        'jobsIndex':ref(index_path), 'outputs':outputs, 'generationCallsObserved':0,
        'actualMotherImagesReturned':0,'visualAccepted':False}, check)
    save(target.with_suffix('.md'), ('\n'.join(lines)+'\n').encode(), check)
    return ref(target)


def layer_registration_contract(source, check):
    """Lock visible component responsibilities before generating separate layers."""
    if ROLE != 16 or not (HERE/'complete-phase-plan.json').is_file():
        return None
    plan = json.loads((HERE/'complete-phase-plan.json').read_bytes())
    paint = {
        'head': '共享无五官肤色头壳/耳；不画赤砂眼睛、雀斑、发、带、衣服或道具。',
        'body': '共享裸躯干、裸臂和手；手势只按各源帧，不能画个人衣袖、印、纸束或其他专属标记。',
        'foot': '共享裸足，不画鞋、玉金装饰或个人裤脚；专属鞋由leg承载。',
        'face': '私有肤色头脸和铜色细长眼/少量雀斑，保留各源眨眼/表情。源背向位的此层实际是正脸数据，仍需完整绘制，再由hair+cap原叠放遮住。',
        'hair': '私有内层赤褐短卷发发芯；不画裸头脸/衣服/靴。背向发芯与cap共同完整覆盖正眼，不能靠透明擦脸。',
        'cap': '私有较宽外卷发、玉绿编带和金方云扣；此源cap并非一个空小帽。视向逐格重画，背向发束与hair遮住全部脸层。',
        'cloth': 'stand/walk为私有短外衣、赤砂围腰和收束腰印/纸束，受原局部窗口约束；源特殊动作中此层为整身时须画完整人物，不能用局部衣服或库存贴图冒充。',
        'leg': '私有白色下摆/玉绿金边圆靴，在原脚部窗口内承载鞋形；保留左右真实步态和每位原offset，不移动到统一脚底。'}
    resources = []
    shared = []
    for resource in source['resources']:
        native = resource['nativePath']
        match = re.fullmatch(r'object/([^/]+)/\1([0-9]+)_(.+)\.img',native,re.I)
        layer, identifier, suffix = match.groups()
        row = next(p for p in plan['resourcePlans'] if p['resourceId']==resource['id'])
        public = layer in ('head','body','foot')
        require(public == row['sharedGenericPartsOnly'], 'Selected Role16 shared layer classification differs')
        if public:
            shared.append({'nativePath':native,'allExactNameConsumerRoleIds':resource['allExactNameConsumerRoleIds'],
                'consumerBindings':resource['exactNameIniConsumers'],'personalIdentityPaintForbidden':True})
        frames = []
        for frame in resource['metadata']['frames']:
            index = frame['index']
            actor_direction = None
            if suffix in ('stand','stand_m'):
                actor_direction = ['right','up','left','down'][index]
            elif suffix in ('walk','walk_m'):
                actor_direction = ['right','up','left','down'][index//6]
            frames.append({'index':index,'empty':frame['empty'],
                'sourceRawOffset':frame.get('frameOffset'),
                'sourceNativeSize':[frame.get('width'),frame.get('height')],
                'sourceRectLTRB':None if frame['empty'] else [frame['frameOffset'][0],frame['frameOffset'][1],
                    frame['frameOffset'][0]+frame['width'],frame['frameOffset'][1]+frame['height']],
                'actorDirectionFromActuallyViewedSourceComposition':actor_direction,
                'facePayloadIsFrontViewHiddenByBackHair':layer=='face' and actor_direction=='up',
                'groundRoot':None,'durationMs':None})
        resources.append({'id':resource['id'],'nativePath':native,'sourceSha256':resource['sourceSha256'],
            'layer':layer,'suffix':suffix,'sourceCanvas':resource['metadata']['declaredCanvas'],
            'allExactNameConsumerRoleIds':resource['allExactNameConsumerRoleIds'],
            'allPossibleSameStemConsumerRoleIds':row['possibleSameStemConsumerRoleIds'],
            'sameStemIsNotRuntimeBindingProof':True,
            'sharedGenericLayer':public,'paintResponsibility':paint[layer],
            'actualSourceObservation':row['sourceObservationFromActualView'],
            'mVariantPartialRegion':suffix.endswith('_m'),
            'mLoadingSemanticsVerified':False if suffix.endswith('_m') else None,
            'mRule':'逐原灰色区域重新绘制自己的部分数据，不从整身转换出一张灰actor，不借用原Alpha。' if suffix.endswith('_m') else None,
            'nativeWindowFit':'Uniform full-cell100px mapping at fixed actor(0,0), then sourceRect only. Any visible Alpha>=8 outside that rect is a real-fix gate, not permission to resize/center or erase pixels.',
            'frames':frames})
    contract = {'schemaVersion':1,'sourceRoleId':16,'identityId':'cinnabar-seal-keeper',
        'sourceContract':ref(HERE/'source-contract.json'),'actualSourceViews':ref(HERE/'actual-views-20261129.json'),
        'identityMaster':source['actualFullIdentityMaster'],
        'knownCoordinateSystem':{'canvas':[100,100],'origin':[0,0],
            'fixedTransformAcrossEveryLayerAndPhase':True,'perFrameBboxFitForbidden':True,
            'perFrameSoleAlignmentForbidden':True,'groundRoot':None,'headAttachment':None,
            'scope':'Common production/reference coordinates preserving original raw offsets; not a claim that every native header declares100x100'},
        'nativeCanvasExceptions':[{'nativePath':r['nativePath'],'declaredNativeCanvas':r['metadata']['declaredCanvas'],
            'frames':[{'index':f['index'],'rawOffset':f.get('frameOffset'),'nativeSize':[f.get('width'),f.get('height')]}
                      for f in r['metadata']['frames']]}for r in source['resources']if r['metadata']['declaredCanvas']!=[100,100]],
        'nativeCanvasPolicy':'Keep every original header unchanged, including cloth11601_sit54x74 with raw offset25,20 and payload54x74. Its full rectangle25,20..79,94 is shown on the common100-coordinate reference canvas without clipping.',
        'sourceStandWalkCompositeProofs':[c['contact']for c in plan['sourceCompositePlans']],
        'directionBasis':'Actually viewed complete Role16 stand/walk source compositions; face alone is explicitly not the direction proof, since back-position face contains front eyes.',
        'sourceStandWalkDeclaredLayerOrder':['foot','leg','body','cloth','head','face','hair','cap'],
        'layerOrderBasis':'Ascending numeric source player_z.ini declarations. Original executable comparator/runtime overlay unexecuted; do not change declared z values to fix art.',
        'occlusionRequirement':'Every back phase must keep visible private face data but cover its eye/head window through separately drawn opaque hair+cap. Validate own final stacked layers before export; never erase face or alter z afterwards.',
        'sourceOcclusionProof':ref(HERE/'source-back-face-occlusion.json') if (HERE/'source-back-face-occlusion.json').exists() else None,
        'nativeIdentityAdaptation':'Native source is large head/short body. Private short robe, apron and boots retain jade/ivory/gold/cinnabar identity. The portrait seal/papers are explicitly stowed as a small visible belt seal and paper bundle, leaving native arm motion and shared bare parts neutral.',
        'sharedNativePaths':shared,'resources':resources,
        'counts':{'sourceFiles':38,'sourceNonemptyPositions':411,'sourceLayerRgbaClasses':283,
            'exactNamedIniBindings':22,'sharedNativePaths':len(shared)},
        'completedGenerationCount':0,'nativeReplacementCount':0,'frameDurationMs':None,
        'nativeRuntimeVerified':False,'visualAccepted':False,'completeCharacterNativeLoop':False}
    path = HERE/'registration-and-layer-contract-v1.json'
    save_json(path,contract,check)
    return ref(path)


def complete_generation_queue(source, check):
    """Prepare a deterministic complete411-position queue, not model calls.

    Exact source bitmap reuse is considered only inside the same part/style/
    facing context. The original offsets remain per native position, even when
    a payload is identical. No class is a painted placeholder.
    """
    if ROLE != 16 or not (HERE/'registration-and-layer-contract-v1.json').is_file():
        return None
    layer_contract=json.loads((HERE/'registration-and-layer-contract-v1.json').read_bytes())
    contracts={r['id']:r for r in layer_contract['resources']}
    stage_labels=['neutral-shared','private-stand','private-walk','whole-state','private-m-parts','whole-state-m-parts']
    ordered=[]
    for resource in source['resources']:
        layer=contracts[resource['id']]['layer'];suffix=contracts[resource['id']]['suffix']
        base=suffix.removesuffix('_m')
        if layer in ('head','body','foot'):stage=0
        elif not suffix.endswith('_m') and base=='stand':stage=1
        elif not suffix.endswith('_m') and base=='walk':stage=2
        elif not suffix.endswith('_m'):stage=3
        elif base in ('stand','walk'):stage=4
        else:stage=5
        ordered.append((stage,resource))
    ordered.sort(key=lambda pair:(pair[0],pair[1]['nativePath']))
    classes=[];by_key={};positions=[]
    for stage,resource in ordered:
        contract=contracts[resource['id']]
        layer,suffix=contract['layer'],contract['suffix'];base=suffix.removesuffix('_m')
        for frame in resource['decodedFrames']:
            native=frame['metadata'];index=frame['frameIndex']
            require(not frame['empty'],'Selected Role16 source census no longer all411 nonempty')
            geometry=contract['frames'][index]
            facing=geometry['actorDirectionFromActuallyViewedSourceComposition']
            if base=='slow':facing=['right','up','left','down'][index]
            if facing is None:facing='front-state-source-view'
            representation=('gray-partial'if suffix.endswith('_m')else
                ('neutral-bare-'+layer if contract['sharedGenericLayer']else
                 ('whole-actor-state'if layer=='cloth'and base not in ('stand','walk')else'private-'+layer)))
            # Even pixel-identical front/back boots/feet are separate repaint
            # contexts; no unreviewed cross-facing own-art alias is assumed.
            key=(layer,representation,facing,native['width'],native['height'],frame['completeRgbaSha256'])
            position={'resourceId':resource['id'],'nativePath':resource['nativePath'],'frameIndex':index,
                'pixelMode':native['pixelMode'],'rawOffset':native['frameOffset'],
                'nativeSize':[native['width'],native['height']],
                'sourcePng':frame['png'],'sourcePngAbsolutePath':frame['absolutePath'],
                'completeSourceRgbaSha256':frame['completeRgbaSha256'],
                'actorFacingContext':facing,'actualSourceObservation':contract['actualSourceObservation'],
                'sourceTimingMs':None,'sourceGroundRoot':None}
            if key not in by_key:
                cls={'id':f'pc{len(classes):03}','stage':stage_labels[stage],'layer':layer,
                    'representation':representation,'actorFacingContext':facing,
                    'sourceRgbaSha256':frame['completeRgbaSha256'],
                    'nativeSize':[native['width'],native['height']],
                    'representative':position,'positions':[],
                    'paintResponsibility':contract['paintResponsibility'],
                    'mRule':contract['mRule'],'sharedGenericLayer':contract['sharedGenericLayer'],
                    'possibleSharedConsumers':contract['allPossibleSameStemConsumerRoleIds'],
                    'sourceSignatureReuseConditions':['Full source RGBA and dimensions equal',
                        'Same native part, colour/gray representation and actor-facing context',
                        'Keep each original raw offset/metadata independently',
                        'Only reuse the subsequently generated own pixel payload after that class has passed geometry/semantic gate'],
                    'generatedOwnArt':None,'nativeExported':False}
                by_key[key]=cls;classes.append(cls)
            cls=by_key[key];cls['positions'].append(position)
            positions.append({'nativePath':resource['nativePath'],'frameIndex':index,
                'generationClassId':cls['id'],'originalRawOffset':native['frameOffset'],
                'ownArtAvailable':False,'exported':False})
    groups=defaultdict(list)
    for cls in classes:groups[(cls['stage'],cls['representative']['resourceId'])].append(cls)
    pages=[]
    for (stage,resource_id),bank in groups.items():
        resource=next(r for r in source['resources']if r['id']==resource_id)
        contract=contracts[resource_id]
        contact_path=ROOT/resource['sourceContacts'][0]['file']
        source_members=[{'absolutePath':f['absolutePath'],**f['png'],'frameIndex':f['frameIndex'],
            'rawOffset':f['metadata']['frameOffset'],'nativePath':resource['nativePath']}
            for f in resource['decodedFrames']if not f['empty']]
        for start in range(0,len(bank),4):
            subset=bank[start:start+4]
            page_id=f'role16-{stage}-{resource_id}-{start//4+1:02}'
            path=HERE/'generation-guides/complete-queue'/f'{page_id}.png'
            sheet=Image.new('RGB',(1200,1200),'#eee8dc');draw=ImageDraw.Draw(sheet)
            members=[]
            for cell in range(4):
                x,y=cell%2*600,cell//2*600
                for line in range(0,601,150):
                    draw.line((x+line,y,x+line,y+600),fill='#cbd3c9')
                    draw.line((x,y+line,x+600,y+line),fill='#cbd3c9')
                if cell>=len(subset):
                    draw.text((x+8,y+8),'EMPTY - true Alpha0 output required',fill='#244c41')
                    continue
                cls=subset[cell];pose=cls['representative']
                with Image.open(pose['sourcePngAbsolutePath'])as image:
                    canvas=Image.new('RGBA',(100,100));canvas.alpha_composite(image,tuple(pose['rawOffset']))
                    large=canvas.resize((600,600),Image.Resampling.NEAREST);sheet.paste(large,(x,y),large)
                draw.text((x+8,y+8),f'{cls["id"]} {resource_id} f{pose["frameIndex"]} {cls["actorFacingContext"]}',fill='#244c41')
                members.append({'cellIndex':cell,'generationClassId':cls['id'],**pose,
                    'rawRectLTRB':[pose['rawOffset'][0],pose['rawOffset'][1],
                        pose['rawOffset'][0]+pose['nativeSize'][0],pose['rawOffset'][1]+pose['nativeSize'][1]]})
            save_png(path,sheet,check)
            save_json(Path(str(path)+'.source.json'),{'schemaVersion':1,**ref(path),'grid':{'columns':2,'rows':2},
                'rawLogicalCanvasPerCell':[100,100],'originPerCell':[0,0],'displayScale':6,
                'members':members,'allReferenceSourceContactOriginals':source_members,
                'referenceOnly':True,'ownArt':False,
                'operation':'Place complete decoded source payload at its original raw offset on100x100, then6x NEAREST and guide lines; no bbox fit or sourceAlpha adoption'},check)
            generic=contract['sharedGenericLayer']
            refs=([{'absolutePath':str((ROOT/'references/image/current-20261127/01-mail-event.png').resolve()),'purpose':'通用道家Q版色彩/手绘材质，无个人身份'},
                   {'absolutePath':str((ROOT/'references/image/current-20261127/team-ui-v2.png').resolve()),'purpose':'清楚圆润边缘/材质，无个人身份'}]
                  if generic else [{'absolutePath':source['actualFullIdentityMaster']['absolutePath'],'purpose':'赤砂完整原创身份，按本页仅画所属专属部件/整身状态'},
                   {'absolutePath':str((ROOT/'references/image/current-20261127/01-mail-event.png').resolve()),'purpose':'用户当前玉绿象牙暖金朱砂材质'}])
            pages.append({'id':page_id,'stage':stage,'representativeNativePath':resource['nativePath'],
                'subjectCount':len(subset),'grid':{'columns':2,'rows':2,'order':'row-major'},
                'emptyCellIndices':list(range(len(subset),4)), 'generationClassIds':[c['id']for c in subset],
                'sourceGuide':{**ref(path),'absolutePath':str(path.resolve())},
                'sourceGuideSidecar':ref(Path(str(path)+'.source.json')),
                'sourceContact':{**ref(contact_path),'absolutePath':str(contact_path.resolve())},
                'sourceContactOriginals':source_members,'cells':members,
                'existingSuggestedReferenceImages':refs,
                'fifthInputPolicy':'One actually returned and actually viewed stand calibration mother, plus these2 style/identity refs, this page source guide and this original source contact: exactly5 images. Root must reopen every selected image before generation.',
                'calibrationMotherActualInput':None,'referencePlanCanBeFrozenNow':False,
                'paintResponsibility':contract['paintResponsibility'],'mRule':contract['mRule'],
                'generationPerformed':False,'nativeCandidatesExported':0})
    value={'schemaVersion':1,'sourceRoleId':16,'identityId':'cinnabar-seal-keeper',
        'sourceContract':ref(HERE/'source-contract.json'),
        'registrationAndLayerContract':ref(HERE/'registration-and-layer-contract-v1.json'),
        'counts':{'resources':len(source['resources']),'declaredPositions':len(positions),
            'nonemptyPositions':len(positions),'sourceUniqueLayerRgbaClasses':source['independentCompleteRgbaClasses'],
            'generationContexts':len(classes),'planned2x2Pages':len(pages)},
        'stageOrder':stage_labels,'generationClasses':classes,'pages':pages,'nativePositionRoutes':positions,
        'registration':'Every generated page cell maps uniformly to full100x100 coordinates. Only original source native rect is encoded. No per-frame bbox fit, floor translation, sourceAlpha mask or painted placeholder.',
        'common100IsNotEveryNativeHeader':True,
        'nativeHeaderException':'cloth11601_sit has54x74 declared canvas and54x74 frame at raw[25,20]; preserve header and frame, register full payload at25,20..79,94 on common100 production grid.',
        'aliasRule':'Source identicalRGBA is reused only within part/representation/facing context. Pixels are still generated from own references. Every native path/frame keeps its own raw offset. Context count is not an animation pose count or a successful generation count.',
        'freezeRequires':'Actual stand calibration return + actual image viewing and technical/semantic gate; then create new immutable per-page requests. Initial triggerv1 requests remain historical/unsubmitted; triggerv2 must include actual calibration.',
        'actualGenerationCalls':0,'actualMotherReturns':0,'nativeCandidatesExported':0,
        'frameDurationMs':None,'groundRoot':None,'headAttachment':None,
        'nativeRuntimeVerified':False,'visualAccepted':False,'completeCharacterNativeLoop':False}
    target=HERE/'complete-generation-queue-v1.json'
    save_json(target,value,check)
    return ref(target)


def audit_initial_mothers(check=False, job_path=None):
    """Measure complete returned grids, keeping their full RGBA cells intact.

    This stage is deliberately unable to install/export native art. Geometry
    pass is not a visual/motion or actual-tool-provenance acceptance.
    """
    require(ROLE==16, 'Initial mother audit is only defined for selectedRole16')
    index_path=HERE/'ready-generation-jobs-v1.json'
    source_path=HERE/'source-evidence.json'
    index=json.loads(index_path.read_bytes())
    source=json.loads(source_path.read_bytes())
    audit_specs=list(index['jobs'])
    if job_path is not None:
        job_path=Path(job_path).resolve(strict=True)
        require(job_path.is_relative_to(HERE.resolve())and job_path.suffix=='.json', 'Single audited request escaped pilot scope')
        request=json.loads(job_path.read_bytes())
        require(request['sourceRoleId']==16 and request['grid']=={'columns':2,'rows':2,'order':'row-major'},
                'Single audited request has unsupported role/grid')
        audit_specs=[{**ref(job_path),'id':request['id']}]
    records=[]
    alpha_threshold=8
    for spec in audit_specs:
        job_path=ROOT/spec['file']
        require(ref(job_path)=={k:spec[k]for k in ('file','sha256')},'Frozen first request changed')
        job=json.loads(job_path.read_bytes())
        require(job['sourceContract']==ref(HERE/'source-contract.json'), 'Source contract differs from first request')
        mother_path=ROOT/job['motherFile']
        if not mother_path.is_file():
            continue
        out=HERE/'initial-mother-audits'/job['id']
        failures=[]
        cells=[]
        with Image.open(mother_path)as mother:
            require(mother.mode=='RGBA','Returned mother must already have real RGBA, without format conversion')
            require(mother.width==mother.height and mother.width%2==0 and mother.width>=512,
                    'Returned 2x2 mother must have four equal square cells')
            whole_alpha=mother.getchannel('A')
            if not whole_alpha.histogram()[0]:failures.append('no-real-transparent-background')
            size=mother.width//2
            view=Image.new('RGB',(1200,1200),'#eee8dc')
            draw=ImageDraw.Draw(view)
            for number in range(4):
                x,y=number%2*size,number//2*size
                raw=mother.crop((x,y,x+size,y+size))
                raw_path=out/f'cell-{number:02}-complete-rgba.png'
                save_png(raw_path,raw,check)
                logical=raw.resize((100,100),Image.Resampling.LANCZOS)
                logical_path=out/f'cell-{number:02}-full-logical100.png'
                save_png(logical_path,logical,check)
                alpha=raw.getchannel('A')
                hist=alpha.histogram()
                logical_alpha=logical.getchannel('A')
                logical_hist=logical_alpha.histogram()
                visible=logical_alpha.point(lambda n:255 if n>=alpha_threshold else 0)
                cell_failures=[]
                empty=number in job['emptyCellIndices']
                if empty and sum(hist[1:]):cell_failures.append('planned-empty-cell-not-alpha0')
                if not empty and not sum(hist[alpha_threshold:]):cell_failures.append('required-pose-has-no-visible-pixels')
                edges=[alpha.crop(r)for r in ((0,0,size,1),(0,size-1,size,size),(0,0,1,size),(size-1,0,size,size))]
                edge_count=sum(sum(edge.histogram()[alpha_threshold:])for edge in edges)
                if edge_count:cell_failures.append('visible-pixels-touch-raw-cell-boundary')
                record={'cellIndex':number,'plannedEmpty':empty,
                    'rawCell':ref(raw_path),'rawCellRectOnMotherLTRB':[x,y,x+size,y+size],
                    'fullLogical100':ref(logical_path),'transform':'Uniform full square cell to100x100 LANCZOS, no bbox fit/centering/translation/masking',
                    'rawAlphaExtrema':list(alpha.getextrema()),'rawAlpha0Count':hist[0],
                    'rawAlpha8Count':sum(hist[8:]),'rawLowAlpha1To7Count':sum(hist[1:8]),
                    'rawVisibleBoundaryPixelCount':edge_count,
                    'logicalAlpha8BoundsLTRB':visible.getbbox(),
                    'logicalAlpha8Count':sum(logical_hist[8:]),
                    'logicalLowAlpha1To7Count':sum(logical_hist[1:8]),
                    'sourceWindowCheckApplicable':False,'technicalFailures':cell_failures}
                if not empty:
                    pose=job['cells'][number]
                    record.update({'nativeFrameIndex':pose['nativeFrameIndex'],
                        'sourceNativeAliases':pose.get('sourceNativeAliases'),
                        'phaseObservation':pose.get('phaseObservation',pose['label'])})
                    rect=pose.get('rawFrameRectLTRB')
                    if not rect and job['action']=='stand-layout-calibration':
                        bounds=[]
                        for member in pose['originalSourcePngs']:
                            resource=next(r for r in source['resources']if r['nativePath']==member['nativePath'])
                            frame=resource['metadata']['frames'][member['frameIndex']]
                            px,py=frame['frameOffset']
                            bounds.append([px,py,px+frame['width'],py+frame['height']])
                        rect=[min(r[0]for r in bounds),min(r[1]for r in bounds),
                            max(r[2]for r in bounds),max(r[3]for r in bounds)]
                        record['sourceWindowDefinition']='Union of all8 true source stand-layer native rectangles in common100px coordinates; layout calibration only, not a full-actor native export window'
                    if rect:
                        inside=logical_alpha.crop(tuple(rect)).histogram()
                        outside_visible=sum(logical_hist[8:])-sum(inside[8:])
                        outside_low=sum(logical_hist[1:8])-sum(inside[1:8])
                        if outside_visible:cell_failures.append('visible-art-outside-original-native-window-real-fix-required')
                        record.update({'sourceWindowCheckApplicable':True,'sourceNativeRectLTRB':rect,
                            'logicalAlpha8PixelsOutsideSourceWindow':outside_visible,
                            'logicalLowAlpha1To7PixelsOutsideSourceWindow':outside_low,
                            'nativeWindowCropPerformed':False,'sourceAlphaMaskUsed':False})
                record['technicalPass']=not cell_failures
                cells.append(record)
                large=logical.resize((600,600),Image.Resampling.NEAREST)
                view.paste(large,(number%2*600,number//2*600),large)
                draw.text((number%2*600+8,number//2*600+8),f'{job["id"]} cell{number}'+(' EMPTY'if empty else f' source f{pose["nativeFrameIndex"]}'),fill='#244c41')
            contact_path=out/'registered-own-contact.png'
            save_png(contact_path,view,check)
            record={'job':ref(job_path),'mother':ref(mother_path),'motherSize':list(mother.size),
                'cells':cells,'contact':ref(contact_path),'technicalFailures':failures,
                'technicalPass':not failures and all(c['technicalPass']for c in cells),
                'actualToolCallProvenanceVerified':False,
                'scope':'Pixels of a returned path only. Root must separately retain actual request/return before native export. Source-alias reuse is only planned, not exported.',
                'actualMotherViewedForSemantics':False,'visualAccepted':False,
                'motionAccepted':False,'nativeRuntimeVerified':False,'nativeCandidatesExported':0}
            save_json(out/'technical-audit.json',record,check)
            records.append(record)
    summary={'schemaVersion':1,'sourceRoleId':16,'frozenJobsIndex':ref(index_path),
        'sourceEvidence':ref(source_path),'observedMotherPaths':len(records),
        'technicalPassedMotherCount':sum(r['technicalPass']for r in records),
        'missingMotherJobIds':[r['id']for r in audit_specs if not (ROOT/json.loads((ROOT/r['file']).read_bytes())['motherFile']).is_file()],
        'records':records,'pixelThresholdForVisibleWindowGate':alpha_threshold,
        'sourceAlphaMaskUsed':False,'perFrameBboxFitUsed':False,
        'actualToolSubmissionCount':None,'actualModelGenerationCount':None,
        'nativeCandidatesExported':0,'completeCharacterNativeLoop':False}
    target=HERE/('initial-mother-technical-audit.json'if job_path is None else f'mother-technical-audit-{request["id"]}.json')
    save_json(target,summary,check)
    return {k:summary[k]for k in ('observedMotherPaths','technicalPassedMotherCount','missingMotherJobIds','nativeCandidatesExported')}


def prepare_stand_fix(check=False):
    """Freeze a real image-edit request after viewing the first failed layout."""
    require(ROLE==16,'Stand fix is scoped to selectedRole16')
    original_path=HERE/'imagegen-job-role16-stand-layout-v1.json'
    original=json.loads(original_path.read_bytes())
    mother=ROOT/original['motherFile']
    require(sha(mother.read_bytes())=='5174277b9149860c10163e94375a2381c0a5dcfc45ff006f9fcfaf5478c246d7',
            'First actual stand mother differs; create another immutable fix rather than rewriting this one')
    audit_path=HERE/'initial-mother-technical-audit.json'
    audit=json.loads(audit_path.read_bytes())
    measured=next(r for r in audit['records']if r['mother']==ref(mother))
    require(not measured['technicalPass']and len(measured['cells'])==4,'First stand repair requires measured registration failure')
    generation_path=Path(str(mother)+'.generation.json')
    generation=json.loads(generation_path.read_bytes())
    require({k:generation[k]for k in ('file','sha256')}==ref(mother)and generation['generationCount']==1,
            'First actual generation receipt differs')
    for key in ('prompt','submission','returnedMetadata'):
        require(ref(ROOT/generation[key]['file'])==generation[key], 'First actual tool evidence changed')
    submission=json.loads((ROOT/generation['submission']['file']).read_bytes())
    require(submission['input']==original['input'],'First actual submission does not match its preserved frozen request')
    refs=[{'absolutePath':str(mother.resolve()),**ref(mother),
        'purpose':'实际第一次返回的待修稿，只继承铜卷发/金玉衣饰完成度；修正已测失败的注册/过长身体/双侧同方扣，不能继承其贴边排版',
        'sourceSidecar':ref(generation_path)}]
    for old_index in (0,3,4,1):
        refs.append(original['references'][old_index])
    reference_plan=json.loads((HERE/'REFERENCE_IMAGES_INITIAL_20261129.json').read_bytes())
    expanded=next(o for o in reference_plan['outputs']if o['id']==original['id'])
    by_ref={r['absolutePath']:r for r in expanded['inputs']}
    fix_refs=[]
    for r in refs:
        entry=dict(r)
        if r['absolutePath']in by_ref:
            entry.update({k:by_ref[r['absolutePath']][k]for k in ('compositeOriginals','intermediateComposites')})
        else:
            entry['upstreamActualInputs']=expanded['inputs']
        fix_refs.append(entry)
    windows=[[24,24,69,81],[23,23,77,81],[31,24,76,81],[23,23,77,81]]
    directions=['right','up','left','down']
    prompt=('编辑第1张“赤砂四向校准失败稿”，真实重绘为游戏原生的大头短身Q版，不把原图常量缩小作为修稿。'
        '第2张是完整原创身份；第3张才是准确注册/姿势/左右视向；第4张是8层空间窗口；第5张只参考玉绿、象牙、暖金、朱砂材质。'
        '输出一张正方形透明RGBA图片，恰好2列×2行4个等大的正方形格，行优先：右侧视向、完全背面、左侧视向、完全正面。'
        '没有格线、文字、编号、底色、地面或阴影底盘。每格都保留完整100×100逻辑空间，同一密度和原点(0,0)；不是把人物填满格子。'
        '最关键：格内四边必须大量真正透明；最高发丝在y23或24%，最低靴底在y81%，上下各约23%和19%透明。每格人物总高约57–58%格高，禁止接近格顶、格底。'
        '必须重画超Q比例：含卷发的大头占约y23..64（41%格高），小短躯干仅y60..75（15%格高），小圆靴仅y74..81（7%格高）。'
        '不要复制第1张的长身体：象牙领口、玉绿金边短马甲/短外衣和朱砂围腰集中在短躯干窗口；裸臂小手自然近身。'
        '取消撑长身体的阔大长袖、长裤腿、过长衣摆；保留小白裤口，靴子画小圆短靴。衣服与腰上微小方印/纸束只占短躯干区域。'
        '头发在第3张原源窗口内重新画赤褐短卷发，玉编带、金方云扣、细长琥珀铜眼和少量雀斑保持第2张身份，不能抄来源红发/旧脸。'
        '原身份的方云扣固定在角色自己的左侧太阳穴：正面看在画面右，不能两侧各造同一方扣。'
        '右朝向f0显示角色自己的右侧，左方扣处于远侧，不画一块完整可读金方牌；左朝向f2显示自己的左侧，这一侧才有近侧可见金方扣。'
        '背面f1的左侧方扣最多只在画面左侧发缘露极窄侧影，不画正面牌纹，也完全没有眼眉鼻嘴。'
        '印在角色右腰、纸束在角色左腰：正面印画面左/纸画面右；朝右时近侧印、远侧纸，朝左时近侧纸、远侧印。'
        '左右视向必须按同一个立体人物分别绘制，绝不把f0机械翻转当f2。背面卷发/发束完整盖住面层，禁止背面正眼。'
        '全部手指、发束、流苏、衣边、靴尖都在每格指定窗口内；不能用外框遮盖、擦掉、源Alpha裁轮廓或逐格居中fit。'
        '保持第3张的非对称注册：右视向发尾向左，左视向发尾向右；躯干都近x50，不把各格发形强制中心对齐。\n'
        '第1格f0朝右：完整实体范围x24..69、y24..81；头发x24..69/y24..64，脸x34..66/y29..62，短衣x41..59/y60..74，小靴x45..56/y74..81。\n'
        '第2格f1背面：实体x23..77/y23..81；大后发x23..77/y23..64，短衣x38..62/y60..75，小靴x42..58/y76..81；没有面部。\n'
        '第3格f2朝左：实体x31..76/y24..81；头发x31..76/y24..64，脸x34..66/y29..62，短衣x41..59/y60..74，小靴x44..55/y74..81；近侧左方扣，不能复制右侧的发扣关系。\n'
        '第4格f3正面：实体x23..77/y23..81；头发x23..77/y23..63，脸x35..65/y28..62，短衣x38..62/y60..75，小靴x42..58/y76..81。'
        '上述百分比是每一格内坐标，不是整张画布坐标；在每格完整100坐标画面内留足透明空间。')
    job={'schemaVersion':1,'id':'role16-stand-layout-fix-01','sourceRoleId':16,
        'identityId':'cinnabar-seal-keeper','action':'stand-layout-calibration',
        'repairOfActualMother':ref(mother),'repairOfActualGeneration':ref(generation_path),
        'preservedOriginalRequest':ref(original_path),'measuredFailedAudit':ref(audit_path),
        'sourceContract':original['sourceContract'],'grid':original['grid'],
        'logicalCanvasPerCell':[100,100],'logicalOriginPerCell':[0,0],
        'subjectCount':4,'emptyCellIndices':[],
        'cells':[{**p,'explicitSourceActorUnionRectLTRB':windows[i],
                  'actorDirection':directions[i]}for i,p in enumerate(original['cells'])],
        'registrationPolicy':'Real redraw with heady23..64, short bodyy60..75, bootsy74..81; retain common100px origin and source-specific x bounds. No automated whole-cell shrink is called a real image edit.',
        'references':refs,'input':{'prompt':prompt,'referenced_image_paths':[r['absolutePath']for r in refs],
            'transparent_background':True},
        'motherFile':str((HERE/'mother-role16-stand-layout-fix-01.png').relative_to(ROOT)).replace(chr(92),'/'),
        'nativePayloadExportableFromWholeActorSheet':False,
        'sourceFrameDurationMs':None,'sourceGroundRoot':None,'headAttachment':None,
        'generationPerformed':False,'visualAccepted':False,'nativeRuntimeVerified':False,
        'completeCharacterNativeLoop':False}
    path=HERE/'imagegen-job-role16-stand-layout-fix-01.json'
    save_json(path,job,check or path.exists())
    side=HERE/'REFERENCE_IMAGES_STAND_FIX_01_20261129.json'
    save_json(side,{'schemaVersion':1,'plannedOutputAbsolutePath':str((ROOT/job['motherFile']).resolve()),
        'frozenJob':ref(path),'references':fix_refs,'actualFixGenerationCallsObserved':0,
        'firstLayoutActualSuccessReturnCount':1,'initialPreparationGenerationCount':0,
        'note':'First mother is a real returned image. This fix is only an immutable planned request until root actually calls imagegen and retains its return.'},check)
    lines=['# 赤砂校准真实修稿01参考图','',f'计划成图：`{(ROOT/job["motherFile"]).resolve()}`。',
        '初始源证据准备实际生成0次；首次布局已有1次真实成功返回，注册失败，原图保留。本修稿尚未调用。','',
        '每次实际生成前主窗口需重新实际打开以下5张图并作为图像输入；旧trigger v1全部未提交。','']
    for number,r in enumerate(fix_refs,1):
        lines += [f'{number}. `{r["absolutePath"]}` — {r["purpose"]}。']
        if r.get('upstreamActualInputs'):
            lines += [f'   此实际母图的上游输入/全部拼图原图：`{(HERE/"REFERENCE_IMAGES_INITIAL_20261129.md").resolve()}`（仅其stand-layout条目）。']
        if r.get('compositeOriginals'):
            lines += ['',f'   拼图 `{r["absolutePath"]}` 实际原图：','']
            for member in r['compositeOriginals']:
                lines += [f'   - `{member["absolutePath"]}` — `{member.get("nativePath")}` f{member.get("frameIndex")}，原offset {member.get("rawOffset")}；原生结构和层窗口参考。']
            lines += ['']
    save(side.with_suffix('.md'),('\n'.join(lines)+'\n').encode(),check)
    return {'fixJob':ref(path),'references':ref(side),'knownFirstSuccessReturns':1,
        'actualFixGenerationCallsObserved':0,'nativeCandidatesExported':0}


def prepare_stand_fix02(check=False):
    require(ROLE==16,'Stand fix02 is scoped toRole16')
    original=json.loads((HERE/'imagegen-job-role16-stand-layout-v1.json').read_bytes())
    previous_path=HERE/'imagegen-job-role16-stand-layout-fix-01.json'
    previous=json.loads(previous_path.read_bytes())
    mother=ROOT/previous['motherFile']
    require(sha(mother.read_bytes())=='c5719cdfaab296b8e6bc0ba55fec1bcd231f4585e1b382eaeaa096fe87771451',
            'Fix01 actual return changed; freeze a new numbered job rather than overwrite')
    generation_path=Path(str(mother)+'.generation.json')
    generation=json.loads(generation_path.read_bytes())
    require({k:generation[k]for k in ('file','sha256')}==ref(mother),'Fix01 actual receipt differs')
    audit_path=HERE/'mother-technical-audit-role16-stand-layout-fix-01.json'
    measured=json.loads(audit_path.read_bytes())
    require(measured['technicalPassedMotherCount']==0 and measured['observedMotherPaths']==1,
            'Fix02 requires the actual separately retained failed fix01 audit')
    references=[original['references'][3],
        {'absolutePath':str(mother.resolve()),**ref(mother),'purpose':'实际fix01身份/Q比例素材，注册仍失败，不能继承它的位置、大小或留白；此图是待重绘对象',
         'sourceSidecar':ref(generation_path)},
        original['references'][0],original['references'][4],original['references'][1]]
    prompt=('以第1张原生注册导引为最高优先级，按它四个原角色的原占比、原位置和大头短身体比例，'
        '将旧红发角色重新绘制成第2、3张原创“赤砂”。第2张是真实待修稿：身份左右已修好，但仍画太大；不能继承它的排版。'
        '第4张只核对各层窗口，第5张只参考材质。真正重绘，不做整张或逐人物bbox缩放。'
        '输出正方形透明RGBA，恰好2列×2行，依次朝右、全背面、朝左、正面；删去第1张所有纸底、网格和文字，人物外必须透明。'
        '每格是完整100×100空间，内容位置以第1张为准：发顶在每格y23–24%，靴底在y81%，总高只占57–58%，上下各留约23%和19%透明。'
        '右侧格实体框[24,24,69,81]；背面[23,23,77,81]；左侧[31,24,76,81]；正面[23,23,77,81]，均为格内100坐标。'
        '不要填满画布，不要把四个发型统一居中；右侧面的发尾向左，左侧面的发尾向右。'
        '含发大头y23..64，小短躯干y60..75，小圆靴y74..81；短衣、围腰和微小腰印/纸束集中在小躯干，手臂自然近身。'
        '只保留赤褐卷发、玉绿编带、铜眼/少量雀斑、象牙玉绿金边短衣和朱砂围腰这一身份。'
        '金方扣始终在角色左侧：朝右远侧不露完整金牌，朝左近侧可见，正面画面右；左右各自重画，不能镜像。'
        '背面只有完整后发，绝不出现五官。全部细发、流苏、指尖、鞋尖都留在指定原矩形内。'
        '再次强调：第1张旧角色的准确空间占比和位置优先，不能再输出占格70–90%高的人物。')
    job={'schemaVersion':1,'id':'role16-stand-layout-fix-02','sourceRoleId':16,'identityId':'cinnabar-seal-keeper',
        'action':'stand-layout-calibration','grid':original['grid'],'logicalCanvasPerCell':[100,100],
        'logicalOriginPerCell':[0,0],'subjectCount':4,'emptyCellIndices':[],
        'cells':previous['cells'],'sourceContract':original['sourceContract'],
        'repairOfActualMother':ref(mother),'repairOfActualGeneration':ref(generation_path),
        'preservedPreviousRequest':ref(previous_path),'measuredFailedAudit':ref(audit_path),
        'references':references,'input':{'prompt':prompt,'referenced_image_paths':[r['absolutePath']for r in references],
            'transparent_background':True},
        'motherFile':str((HERE/'mother-role16-stand-layout-fix-02.png').relative_to(ROOT)).replace(chr(92),'/'),
        'nativePayloadExportableFromWholeActorSheet':False,'generationPerformed':False,
        'sourceFrameDurationMs':None,'sourceGroundRoot':None,'headAttachment':None,
        'visualAccepted':False,'nativeRuntimeVerified':False,'completeCharacterNativeLoop':False}
    path=HERE/'imagegen-job-role16-stand-layout-fix-02.json'
    save_json(path,job,check or path.exists())
    initial_refs=json.loads((HERE/'REFERENCE_IMAGES_INITIAL_20261129.json').read_bytes())
    expanded=next(o for o in initial_refs['outputs']if o['id']==original['id'])
    source_by_abs={r['absolutePath']:r for r in expanded['inputs']}
    reference_rows=[{**r,**{k:source_by_abs[r['absolutePath']][k]for k in ('compositeOriginals','intermediateComposites')}}
                    if r['absolutePath']in source_by_abs else {**r,'upstreamActualGenerationReceipt':ref(generation_path)}for r in references]
    ref_path=HERE/'REFERENCE_IMAGES_STAND_FIX_02_20261129.json'
    save_json(ref_path,{'schemaVersion':1,'job':ref(path),'plannedOutputAbsolutePath':str((ROOT/job['motherFile']).resolve()),
        'references':reference_rows,'sourcePreparationActualCalls':0,
        'knownActualPilotSuccessfulReturnsBeforeThisFix':2,'thisFixActualCallsObserved':0},check)
    lines=['# 赤砂校准真实修稿02参考图','',f'计划成图：`{(ROOT/job["motherFile"]).resolve()}`。',
        '首次布局和fix01各有1次实际返回，均因注册未通过而保留；本fix02尚未调用。','', '参考图：','']
    for number,r in enumerate(reference_rows,1):
        lines += [f'{number}. `{r["absolutePath"]}` — {r["purpose"]}。']
        if r.get('compositeOriginals'):
            lines += ['',f'   拼图 `{r["absolutePath"]}` 所含实际原图：','']
            for member in r['compositeOriginals']:
                lines += [f'   - `{member["absolutePath"]}` — `{member.get("nativePath")}` f{member.get("frameIndex")}、offset {member.get("rawOffset")}；原始空间/层窗口参考。']
            lines += ['']
    save(ref_path.with_suffix('.md'),('\n'.join(lines)+'\n').encode(),check)
    return {'fixJob':ref(path),'referenceList':ref(ref_path),'knownActualSuccessfulReturns':2,'nativeCandidatesExported':0}


def prepare_neutral_tests(check=False):
    """Four genuine shared-layer trials; no calibration-pass assertion."""
    require(ROLE==16,'Neutral trials are scoped toRole16 source evidence')
    queue_path=HERE/'complete-generation-queue-v1.json'
    queue=json.loads(queue_path.read_bytes())
    source=json.loads((HERE/'source-evidence.json').read_bytes())
    source_by_id={r['id']:r for r in source['resources']}
    class_by_id={r['id']:r for r in queue['generationClasses']}
    calibration=HERE/'mother-role16-stand-layout-fix-01.png'
    require(sha(calibration.read_bytes())=='c5719cdfaab296b8e6bc0ba55fec1bcd231f4585e1b382eaeaa096fe87771451',
            'Shared trial skin-only reference changed')
    calibration_generation=Path(str(calibration)+'.generation.json')
    mail=ROOT/'references/image/current-20261127/01-mail-event.png'
    team=ROOT/'references/image/current-20261127/team-ui-v2.png'
    def image_reference(path,purpose):
        side=Path(str(path)+('.generation.json'if path==calibration else'.source.json'))
        require(side.is_file(),'Shared trial reference sidecar missing')
        return {**ref(path),'absolutePath':str(path.resolve()),'purpose':purpose,'sourceSidecar':ref(side)}
    jobs=[];reference_records=[]
    descriptions={
        'r000':('body-stand','共用裸躯干、手臂与手掌，四向站姿；只画小小裸躯干/手，不画头、脸、毛发、衣服、袖子、鞋或物件。'),
        'r034':('head-stand','共用无五官肤色头壳与耳朵，四向；正面和背面也完全没有眼眉鼻嘴，没有发、发带、金扣、首饰、衣物或任何身份特征。'),
        'r028':('foot-stand','共用裸足，四向小脚；只画肉色裸脚/小脚趾或脚跟，绝不画鞋、裤腿、衣服、手、头、金玉饰物。'),
        'r001':('body-walk','共用裸躯干与手，朝右走路原f1/f2/f4/f5的4个不同摆臂姿势；第1/2格斜摆，第3/4格横摆。按源手臂细节分别重画，不能重复同一裸身小图、平移站姿或左右翻转。')}
    for resource_id in ('r000','r034','r028','r001'):
        page=next(p for p in queue['pages']if p['id'].split('-')[-2]==resource_id)
        resource=source_by_id[resource_id]
        short,description=descriptions[resource_id]
        guide=ROOT/page['sourceGuide']['file'];contact_path=ROOT/page['sourceContact']['file']
        refs=[image_reference(guide,'最高优先：本页真实部件的完整100坐标、矩形窗口和方向/相位；去掉纸底/网格/文字后按原位置画新部件'),
              image_reference(contact_path,'本原生文件全部源相位和raw offset，确认中性裸部件是什么；不照搬旧像素或用来源Alpha'),
              image_reference(calibration,'真实道家Q版待修画稿，仅参考温暖肤色、圆润体积与手绘笔触；其注册未通过，绝不能用它的位置/大小，也不能复制任何个人脸发衣饰'),
              image_reference(mail,'用户当前玉绿象牙暖金材质/手绘完成度'),
              image_reference(team,'用户当前圆润Q版边缘/材质，保持通用部件')]
        cells=[]
        for c in page['cells']:
            cls=class_by_id[c['generationClassId']]
            aliases=[p['frameIndex']for p in cls['positions']if p['nativePath']==resource['nativePath']]
            cells.append({'nativeFrameIndex':c['frameIndex'],'sourceNativeAliases':aliases,
                'label':f'{short} f{c["frameIndex"]} {c["actorFacingContext"]}',
                'png':c['sourcePng'],'rawOffset':c['rawOffset'],'rawFrameRectLTRB':c['rawRectLTRB'],
                'actorFacingContext':c['actorFacingContext'],'generationClassId':c['generationClassId'],
                'originalSourcePngs':[{'absolutePath':c['sourcePngAbsolutePath'],**c['sourcePng'],
                    'nativePath':c['nativePath'],'frameIndex':c['frameIndex'],'rawOffset':c['rawOffset']}],
                'phaseObservation':description})
        identifier=f'role16-neutral-test-{short}-v1'
        prompt=('按第1张完整100×100注册空间重画通用游戏部件，保持每格原部件原位置和原占比，空间注册优先。'
            '第2张只核对真实原动作/方向；第3张只是手绘肤色/体积材质参考，它的位置注册失败，不能仿它的整身或人物身份；第4/5张只统一道家Q版材质。'
            '输出正方形透明RGBA，恰好2列×2行；每格完整100坐标和同一比例，绝不把小部件放大填格或移到格中心。'
            '删除第1图的纸底、网格、编号、文字，除指定裸部件外所有区域真正透明；无全身人物、背景、光圈、底盘。'
            '绘制细腻圆润HD手绘Q版通用肤色，不复制旧像素，不借源Alpha裁形。'+description+
            '这是所有消费者共用的中性原生层，绝不能画赤砂个人脸、发、雀斑、金扣、衣袍、道具或靴子。'
            '四格直接遵守第1张中的源形状/方向/手势，不镜像，不用同一静态图凑动作。'
            '每格裸部件只能位于以下原矩形，其他完整100坐标区域均透明。\n'+
            '\n'.join(f'第{i+1}格：源f{c["nativeFrameIndex"]}，{c["actorFacingContext"]}，实体只在{x};尺寸{[x[2]-x[0],x[3]-x[1]]}，保持格内原offset{c["rawOffset"]}。'
                for i,c in enumerate(cells)for x in [c['rawFrameRectLTRB']])+
            '\n这些是每格局部100坐标，不是整张图坐标；位置/留白以第1张为准，不能把微小部件画到画面正中央。')
        path=HERE/f'imagegen-job-{identifier}.json'
        job={'schemaVersion':1,'id':identifier,'sourceRoleId':16,'identityId':None,
            'action':'shared-neutral-native-layer-test','layer':queue['generationClasses'][int(cells[0]['generationClassId'][2:])]['layer'],
            'nativePath':resource['nativePath'],'sourceContract':ref(HERE/'source-contract.json'),
            'sourceResourceSha256':resource['sourceSha256'],
            'allExactNameConsumerRoleIds':resource['allExactNameConsumerRoleIds'],
            'allConsumerBindings':resource['exactNameIniConsumers'],
            'personalIdentityPaintForbidden':True,'grid':{'columns':2,'rows':2,'order':'row-major'},
            'logicalCanvasPerCell':[100,100],'logicalOriginPerCell':[0,0],
            'registrationPolicy':'One fixed full-cell100px transform then original native rect, never bbox fit/centering/sole correction/sourceAlpha mask',
            'subjectCount':4,'emptyCellIndices':[],'cells':cells,'references':refs,
            'input':{'prompt':prompt,'referenced_image_paths':[r['absolutePath']for r in refs],'transparent_background':True},
            'motherFile':str((HERE/f'mother-{identifier}.png').relative_to(ROOT)).replace(chr(92),'/'),
            'calibrationReferenceRegistrationPassed':False,'calibrationReferencePurpose':'Skin/render material only; this is deliberately an early layer test before layout passes',
            'sourceNativeFullFrameCount':resource['metadata']['frameCount'],'selectedNativePositionCount':4,
            'coversEveryFrameOfNativeFile':resource['metadata']['frameCount']==4,
            'nativeLayerPayloadExportableAfterOwnGate':True,'generationPerformed':False,'nativeCandidatesExported':0,
            'sourceFrameDurationMs':None,'sourceGroundRoot':None,'headAttachment':None,
            'nativeRuntimeVerified':False,'visualAccepted':False,'completeCharacterNativeLoop':False}
        save_json(path,job,check or path.exists())
        jobs.append({**ref(path),'absolutePath':str(path.resolve()),'id':identifier,
            'sourceFrameIndices':[c['nativeFrameIndex']for c in cells],
            'nativePath':resource['nativePath'],'allExactNameConsumerRoleIds':resource['allExactNameConsumerRoleIds']})
        originals=[{'absolutePath':f['absolutePath'],**f['png'],'nativePath':resource['nativePath'],
            'frameIndex':f['frameIndex'],'rawOffset':f['metadata']['frameOffset']}
            for f in resource['decodedFrames']if not f['empty']]
        reference_records.append({'plannedOutputAbsolutePath':str((ROOT/job['motherFile']).resolve()),
            'job':ref(path),'references':refs,'sourceGuideOriginals':[p for c in cells for p in c['originalSourcePngs']],
            'sourceContactOriginals':originals,'generationObserved':False})
    index=HERE/'ready-neutral-test-jobs-v1.json'
    save_json(index,{'schemaVersion':1,'id':'early-neutral-layer-tests','jobs':jobs,'jobCount':4,
        'calibrationRegistrationPassed':False,'actualNeutralGenerationCallsObserved':0,
        'scope':'Four real standalone shared-layer generation trials. A failed full-actor layout is only a skin/render reference, never registration proof.',
        'nativeCandidatesExported':0,'completeCharacterNativeLoop':False},check)
    ref_path=HERE/'REFERENCE_IMAGES_NEUTRAL_TESTS_20261129.json'
    save_json(ref_path,{'schemaVersion':1,'jobsIndex':ref(index),'plannedOutputs':reference_records,
        'actualNeutralGenerationCallsObserved':0,'visualAccepted':False},check)
    lines=['# 公共中性分层4页：逐成图参考','',
        '本4页是独立原生层测试计划，尚未调用。fix01实际图只作肤色/手绘材质，注册未通过；不以它作为位置证明。每次调用前主窗口必须实际打开相应5图。','']
    for record in reference_records:
        lines += [f'## {Path(record["plannedOutputAbsolutePath"]).name}','',f'计划成图：`{record["plannedOutputAbsolutePath"]}`。','', '参考图：','']
        for i,r in enumerate(record['references'],1):lines += [f'{i}. `{r["absolutePath"]}` — {r["purpose"]}。']
        for key,reference_index in [('sourceGuideOriginals',0),('sourceContactOriginals',1)]:
            lines += ['',f'拼图 `{record["references"][reference_index]["absolutePath"]}` 所含原图：','']
            for original in record[key]:
                lines += [f'- `{original["absolutePath"]}` — `{original["nativePath"]}` f{original["frameIndex"]}，offset {original["rawOffset"]}；通用部件原形/注册/动作参考。']
        lines += ['']
    save(ref_path.with_suffix('.md'),('\n'.join(lines)+'\n').encode(),check)
    return {'jobsIndex':ref(index),'references':ref(ref_path),'jobCount':4,'calibrationRegistrationPassed':False,'nativeCandidatesExported':0}


def actual_generation_reference_records(check=False):
    """Inventory real root-saved returns separately from unsubmitted plans."""
    if ROLE!=16:
        return None
    records=[]
    lines=['# 赤砂人物批次：实际返回与参考图','',
        '源证据准备和生成计划本身调用0次。以下只统计已经有完整提交、返回及母图凭据的主窗口真实成功返回；模型侧采样总数未披露，保持null。计划页数、源RGBA类数、已有身份master均不计作本批新增调用。','']
    for receipt_path in sorted(HERE.glob('mother-*.png.generation.json')):
        generation=json.loads(receipt_path.read_bytes())
        mother=ROOT/generation['file']
        require(ref(mother)=={k:generation[k]for k in ('file','sha256')},'Actual returned mother SHA differs')
        identifier=mother.stem.removeprefix('mother-')
        job_path=HERE/f'imagegen-job-{identifier}.json'
        require(job_path.is_file(),'Actual return lacks a preserved immutable request')
        job=json.loads(job_path.read_bytes())
        require(job['motherFile']==generation['file'],'Actual returned path differs from immutable request')
        for key in ('prompt','submission','returnedMetadata'):
            require(ref(ROOT/generation[key]['file'])==generation[key],'Actual submission/return evidence differs')
        submission=json.loads((ROOT/generation['submission']['file']).read_bytes())
        require(submission['input']==job['input'],'Actual image input differs from preserved request')
        require(len(generation['references'])==len(job['references'])==5,'Actual first-pilot call did not retain exactly5 image references')
        inputs=[]
        for image_ref,actual_ref in zip(job['references'],generation['references'],strict=True):
            image_path=Path(image_ref['absolutePath'])
            digest=ref(image_path)
            require(digest=={k:image_ref[k]for k in ('file','sha256')}
                    and digest=={k:actual_ref[k]for k in ('file','sha256')},'Actual image reference SHA differs')
            entry=dict(image_ref)
            entry['compositeOriginals']=[]
            side_ref=image_ref.get('sourceSidecar')
            if side_ref:
                side_path=ROOT/side_ref['file']
                require(ref(side_path)==side_ref,'Actual input image sidecar differs')
                side=json.loads(side_path.read_bytes())
                if side.get('sourceAbsolutePath'):
                    entry['byteIdenticalSnapshotOriginAbsolutePath']=side['sourceAbsolutePath']
                member_refs={}
                def collect(value):
                    if isinstance(value,dict):
                        if isinstance(value.get('file'),str)and'/source-decoded/'in value['file']and value['file'].endswith('.png'):
                            candidate=ROOT/value['file']
                            require(ref(candidate)=={k:value[k]for k in ('file','sha256')},'Actual composite original SHA differs')
                            member_refs[str(candidate.resolve())]=ref(candidate)
                        for child in value.values():collect(child)
                    elif isinstance(value,list):
                        for child in value:collect(child)
                collect(side)
                for absolute,digest in member_refs.items():
                    original_side=json.loads(Path(absolute+'.source.json').read_bytes())
                    native=original_side['sourceFrame']
                    entry['compositeOriginals'].append({'absolutePath':absolute,**digest,
                        'nativePath':original_side['sourceNativePath'],'frameIndex':native['index'],
                        'rawOffset':native['frameOffset'],'purpose':'本次实际图像输入拼图的原始成员；结构/原坐标参考，不作Alpha蒙版或直接成品'})
                if side_path.name.endswith('.generation.json'):
                    entry['upstreamActualGenerationReceipt']=ref(side_path)
            inputs.append(entry)
        with Image.open(mother)as image:
            require(image.mode=='RGBA'and list(image.size)==generation['nativeSize'],'Actual returned native mode/extent differs')
        record={'mother':ref(mother),'actualGenerationReceipt':ref(receipt_path),
            'immutableRequest':ref(job_path),'submission':generation['submission'],
            'returnedMetadata':generation['returnedMetadata'],'actualInputs':inputs,
            'successfulHostReturnCount':1,'modelSideGenerationCount':None,
            'actualModel':generation.get('actualModel'),'actualQuality':generation.get('actualQuality'),
            'nativeRuntimeVerified':False,'visualAccepted':False}
        records.append(record)
        lines += [f'## {identifier}','',f'实际成图：`{mother.resolve()}`，SHA256 `{generation["sha256"]}`。',
            f'实际调用证据：`{receipt_path.resolve()}`；1次成功返回，当前未通过整角色/运行验收。','','实际参考图：','']
        for number,r in enumerate(inputs,1):
            lines += [f'{number}. `{r["absolutePath"]}` — {r["purpose"]}。']
            if r.get('byteIdenticalSnapshotOriginAbsolutePath'):
                lines += [f'   字节不变来源：`{r["byteIdenticalSnapshotOriginAbsolutePath"]}`。']
            if r['compositeOriginals']:
                lines += ['',f'   拼图 `{r["absolutePath"]}` 所含原图：','']
                for member in r['compositeOriginals']:
                    lines += [f'   - `{member["absolutePath"]}` — `{member["nativePath"]}` f{member["frameIndex"]}，原offset {member["rawOffset"]}；{member["purpose"]}。']
                lines += ['']
    value={'schemaVersion':1,'sourcePreparationActualImagegenCalls':0,
        'knownActualSuccessfulHostReturnCount':len(records),'knownActualToolSubmissionCount':len(records),
        'recordedFailedSubmissionCount':0,'failureCountScope':'No failure record supplied to this pilot stage; only known successful submissions enumerated',
        'actualModelSideGenerationCount':None,'records':records,
        'unsubmittedInitialTriggerJobs':['role16-trigger-01-v1','role16-trigger-02-v1','role16-trigger-03-v1'],
        'plannedQueuePagesAreNotActualGenerations':True,'nativeCandidatesExported':0,
        'nativeRuntimeVerified':False,'visualAccepted':False,'completeCharacterNativeLoop':False}
    target=HERE/'ACTUAL_GENERATION_REFERENCE_RECORDS_20261129.json'
    save_json(target,value,check)
    lines += ['',f'本批已知真实工具提交/成功返回 {len(records)} 次。模型端生成总数未知；本地准备调用0次。原生候选导出0，人物闭环尚未完成。','']
    save(target.with_suffix('.md'),('\n'.join(lines)+'\n').encode(),check)
    return {'record':ref(target),'successfulHostReturnCount':len(records)}


def prepare(check=False):
    with ARCHIVE.open('rb') as stream:
        require(hashlib.file_digest(stream, 'sha256').hexdigest() == ARCHIVE_SHA, 'Pinned ZIP SHA changed')
    mapping = json.loads(MAPPING.read_bytes())
    require(len(mapping['slots']) == 20, 'Expected fixed20 project identity mappings')
    with zipfile.ZipFile(ARCHIVE) as archive:
        index, package = archive.read(PREFIX+'data/object.idx'), archive.read(PREFIX+'data/object.pkg')
        require(sha(index) == '7f26487ceef121ab4352fab8d26051ddb88c8db8fc591c4ac4f267ac5c6e355e'
                and sha(package) == '3f5a8dfe0f629bd8bbd02ea81226f69be968e1e4c5d737ac78439a7221c1188a', 'Pinned package/index changed')
        entries = reader.parse_index(index, len(package))['entries']
        packed = {e['path'].replace(chr(92), '/').casefold(): e for e in entries}
        loose = {name[len(PREFIX):].casefold(): name for name in archive.namelist() if name.startswith(PREFIX)}
        paths = set(packed) | set(loose)
        players = []
        for name in sorted(archive.namelist()):
            match = re.fullmatch(re.escape(PREFIX)+r'object/player/player([0-9]+)\.ini', name, re.I)
            if not match:
                continue
            raw = archive.read(name)
            value, encoding = text(raw)
            parser = ConfigParser(interpolation=None, strict=True)
            parser.read_string(value)
            players.append({'roleId': int(match.group(1)), 'archiveMember': name, 'sha256': sha(raw),
                            'encoding': encoding, 'sections': {s: dict(parser[s]) for s in parser.sections()}})
        players.sort(key=lambda p: p['roleId'])
        require(len(players) == len({p['roleId'] for p in players}) == 109, 'Fixed playerINI census changed')
        player_by_id = {p['roleId']: p for p in players}
        raw = archive.read(PREFIX+'object/player/player.py')
        value, encoding = text(raw)
        constants, locations = registry_literals(value)
        registry = {'archiveMember': PREFIX+'object/player/player.py', 'sha256': sha(raw), 'encoding': encoding,
                    'assignments': constants, 'normalizedSourceLines': locations,
                    'method': 'Bounded AST literal assignments only; no import, eval, exec, marshal load or inspected code execution',
                    'raw300ParameterMeaning': None, 'frameDurationMs': None, 'runtimeActionDispatchVerified': False}
        z_member = PREFIX+'object/player/player_z.ini'
        z_raw = archive.read(z_member)
        z_text, z_encoding = text(z_raw)
        z_parser = ConfigParser(interpolation=None, strict=True)
        z_parser.read_string(z_text)
        z_config = {'archiveMember': z_member, 'sha256': sha(z_raw), 'encoding': z_encoding,
            'declaredValues': {action: {key: int(value) for key, value in z_parser[action].items()}
                               for action in z_parser.sections()},
            'scope': 'Actual source z declarations by layer/action/up-down-left-right. Numeric values are data; the executable rendering comparator/dispatch is not executed or independently verified.',
            'higherZDrawnLaterRuntimeVerified': False}
        z_binary_member = PREFIX+'object/player/player_z.cfg'
        z_binary = archive.read(z_binary_member)
        z_config['binaryCompanion'] = {'archiveMember': z_binary_member, 'sha256': sha(z_binary),
            'byteLength': len(z_binary), 'containsNul': b'\0' in z_binary,
            'schemaDecoded': False, 'programExecuted': False}
        bindings, consumers = [], defaultdict(list)
        for player in players:
            for action, layers in player['sections'].items():
                for layer, identifier in layers.items():
                    path = f'object/{layer}/{layer}{identifier}_{action}.img'.casefold()
                    row = {'roleId': player['roleId'], 'actionSection': action, 'layer': layer,
                        'rawIniResourceId': identifier, 'formattedNativePath': path,
                        'pathPresent': path in paths,
                        'bindingStatus': 'exact INI field + matching named action file; native load execution not verified' if path in paths else 'unresolved exact-name candidate; no guessed fallback applied'}
                    bindings.append(row)
                    if path in paths:
                        consumers[path].append(row)
        own = next(p for p in mapping['slots'] if p['sourceRoleId'] == ROLE)
        require(own['appearance']['identityId'] == IDENTITIES[ROLE]
                and own['sourcePlayerIni']['sections'] == player_by_id[ROLE]['sections'], 'Pilot project identity/actual INI differs')
        master_path = ROOT / own['appearance']['master']
        require(sha(master_path.read_bytes()) == own['appearance']['recordedSourceSha256'], 'Pilot full identity master changed')
        role_bindings = [b for b in bindings if b['roleId'] == ROLE]
        seeds = {(layer, identifier) for action in ('stand', 'walk') for layer, identifier in player_by_id[ROLE]['sections'][action].items()}
        family = sorted(path for path in paths if any(re.fullmatch(r'object/'+re.escape(layer)+'/'+re.escape(layer+identifier)+r'_[^/]+\.img', path) for layer, identifier in seeds))
        resources, aliases = [], defaultdict(list)
        for number, key in enumerate(family):
            entry = packed.get(key)
            member = loose.get(key)
            raw, compressed_sha = reader.unpack_resource(package, entry) if entry else (archive.read(member), None)
            if entry and member:
                require(archive.read(member) == raw, 'Loose and packed source mirror differs')
            metadata, _ = reader.inspect_dimg(raw, metadata_only=True)
            require(metadata['strictDeclaredStructureAccepted'], 'Unsupported declared player DIMG framing')
            resource = {'id': f'r{number:03}', 'nativePath': entry['path'].replace(chr(92), '/') if entry else member[len(PREFIX):],
                'sourceSha256': sha(raw), 'sourcePacked': entry is not None, 'sourceLoose': member is not None,
                'sourceIndexEntry': entry, 'sourceArchiveMember': member, 'compressedSha256': compressed_sha,
                'metadata': metadata, 'exactNameIniConsumers': consumers.get(key, []),
                'allExactNameConsumerRoleIds': sorted({r['roleId'] for r in consumers.get(key, [])}),
                'directPilotBinding': [r for r in role_bindings if r['formattedNativePath'] == key and r['pathPresent']],
                'sameStemFamilyOnly': not any(r['formattedNativePath'] == key and r['pathPresent'] for r in role_bindings),
                'suffixAndLoadingMeaningVerified': False, 'sourceTimingMs': None, 'sourceActorGroundRoot': None,
                'nativeOcclusionOrder': None, 'decodedFrames': []}
            pictures = {}
            for frame in metadata['frames']:
                record = {'frameIndex': frame['index'], 'empty': frame['empty'], 'metadata': frame}
                if not frame['empty']:
                    payload = raw[frame['pixelDataOffset']:frame['pixelDataOffset']+frame['pixelByteLength']]
                    rgba = reader.decode_frame_pixels(payload, frame['pixelMode'], frame['width'], frame['height'])
                    picture = Image.frombytes('RGBA', (frame['width'], frame['height']), rgba)
                    dest = HERE / 'source-decoded' / resource['id'] / f'frame-{frame["index"]:03}.png'
                    save_png(dest, picture, check)
                    record.update({'png': ref(dest), 'absolutePath': str(dest.resolve()), 'completeRgbaSha256': sha(rgba),
                                   'alphaExtrema': list(picture.getchannel('A').getextrema())})
                    save_json(Path(str(dest)+'.source.json'), {'schemaVersion': 1, **ref(dest),
                        'sourceArchiveSha256': ARCHIVE_SHA, 'sourceNativePath': resource['nativePath'],
                        'sourceContainerSha256': sha(raw), 'sourceIndexEntry': entry, 'sourceFrame': frame,
                        'completeRgbaSha256': sha(rgba), 'operation': 'Complete native frame decode; no crop, resize, mirroring or repaint in this source PNG',
                        'referenceOnly': True, 'notRuntimeArt': True, 'originalProgramsExecuted': False}, check)
                    aliases[(picture.size, sha(rgba))].append({'nativePath': resource['nativePath'], 'frameIndex': frame['index'],
                        'rawOffset': frame['frameOffset'], 'png': ref(dest)})
                    pictures[frame['index']] = picture
                resource['decodedFrames'].append(record)
            resource['sourceContacts'] = contact(resource, pictures, check)
            resources.append(resource)
    source = {'schemaVersion': 1, 'id': 'native-player-pilot-v1', 'sourceArchive': ref(ARCHIVE),
        'sourceIndexSha256': sha(index), 'sourcePackageSha256': sha(package),
        'sourcePlayerIniCount': len(players), 'playerRegistry': registry, 'players': players,
        'sourceLayerZConfiguration': z_config,
        'all109ExactNameBindings': bindings, 'projectIdentityMapping': ref(MAPPING),
        'projectRoleMappingChecks': [{'roleId': p['sourceRoleId'], 'identityId': p['appearance']['identityId'],
            'actualIniEqualsRecordedMapping': p['sourcePlayerIni']['sections'] == player_by_id[p['sourceRoleId']]['sections']}
            for p in mapping['slots']],
        'pilotRoleId': ROLE, 'pilotIdentity': own['appearance'], 'pilotActualIni': player_by_id[ROLE],
        'pilotDeclaredBindingCount':len(role_bindings),
        'pilotExactNamedBindingCount':sum(r['pathPresent'] for r in role_bindings),
        'pilotSelection':{'sourceRoleId':ROLE,'reason':'Role16 and15 both have22 exact named bindings and full own masters.16 has411 rather than437 nonempty source-layer positions and all24 walk full-layer signatures distinct; chosen for first complete exact-binding pilot.' if ROLE==16 else 'Comparison source evidence',
            'comparison':ref(BASE/'pilot-candidate-comparison-15-16.json') if (BASE/'pilot-candidate-comparison-15-16.json').exists() else None,
            'role9EvidencePreservedAt':str((BASE/'role9-evidence-initial').resolve())},
        'actualFullIdentityMaster': {**ref(master_path), 'absolutePath': str(master_path.resolve())},
        'resources': resources, 'resourceCount': len(resources),
        'declaredPositions': sum(r['metadata']['frameCount'] for r in resources),
        'nonemptyPositions': sum(not f['empty'] for r in resources for f in r['metadata']['frames']),
        'independentCompleteRgbaClasses': len(aliases),
        'exactCompleteRgbaAliases': [{'size': list(size), 'rgbaSha256': digest, 'positions': positions}
                                   for (size, digest), positions in aliases.items() if len(positions) > 1],
        'unresolvedPilotExactNameBindings': [r for r in role_bindings if not r['pathPresent']],
        'sharedPathPolicy': 'Every exact-name consumer across109INI is listed. A shared source path may not be repainted as one named actor. Same-stem candidate consumers/variants are not promoted to proven runtime bindings.',
        'registrationPolicy': 'Preserve all source canvas/offsets and one common source coordinate transform across all layers and phases; no per-frame Alpha bbox centering/fit or guessed sole root.',
        'nativeActorGroundRoot': None, 'nativeHeadAttachment': None, 'nativeOcclusionOrder': None,
        'frameDurationMs': None, 'timingVerified': False, 'generationPerformed': False,
        'nativeCandidatesExported': 0, 'originalProgramsExecuted': False, 'providedClientMutated': False,
        'nativeRuntimeVerified': False, 'visualAccepted': False, 'completeCharacterNativeLoop': False}
    require(all(r['actualIniEqualsRecordedMapping'] for r in source['projectRoleMappingChecks']), 'A project role mapping no longer matches sourceINI')
    save_json(HERE/'source-evidence.json', source, check)
    save_json(HERE/'source-contract.json', {'schemaVersion': 1, 'id': source['id'],
        'sourceEvidence': ref(HERE/'source-evidence.json'), 'sourceArchiveSha256': ARCHIVE_SHA,
        'fixedCodec': ref(ROOT/'scripts/inspect-reference-dimg.py'), 'pilotRoleId': ROLE,
        'resources': [{'nativePath': r['nativePath'], 'sourceSha256': r['sourceSha256'], 'metadata': r['metadata'],
                       'allExactNameConsumerRoleIds': r['allExactNameConsumerRoleIds']} for r in resources],
        'originalProgramsExecuted': False, 'nativeRuntimeVerified': False}, check)
    phase_ref = phase_plan(source, check)
    jobs_ref = initial_jobs(source, check)
    references_ref = generation_reference_records(check)
    layer_contract_ref = layer_registration_contract(source, check)
    queue_ref = complete_generation_queue(source, check)
    actual_ref = actual_generation_reference_records(check)
    summary = {k: source[k] for k in ('pilotRoleId', 'sourcePlayerIniCount', 'resourceCount', 'declaredPositions',
                                      'nonemptyPositions', 'independentCompleteRgbaClasses', 'unresolvedPilotExactNameBindings')}
    save_json(DOC, {**summary, 'sourceEvidence': ref(HERE/'source-evidence.json'),
        'sourceContract': ref(HERE/'source-contract.json'), 'completePhasePlan':phase_ref,
        'initialRegisteredGenerationJobs':jobs_ref,'perOutputInitialReferenceRecords':references_ref,
        'registrationAndLayerContract':layer_contract_ref,'completeGenerationQueue':queue_ref,
        'sourcePreparationActualImagegenCalls':0,'actualReturnedGenerationRecords':actual_ref,
        'originalProgramsExecuted': False,
        'generationPerformed': bool(actual_ref and actual_ref['successfulHostReturnCount']), 'nativeCandidatesExported': 0, 'completeCharacterNativeLoop': False,
        'nativeRuntimeVerified': False, 'visualAccepted': False}, check)
    lines = ['# 首个人物原生闭环：源证据准备', '',
        f'RoleID{ROLE}对应本项目{own["appearance"]["displayName"]}，完整自有母图：`{master_path}`。映射与固定ZIP的实际player{ROLE}.ini逐字段一致。',
        f'实际解析109份playerINI与player.py有界字面量注册；本源bank共{len(resources)}文件、{source["declaredPositions"]}声明位置、{source["nonemptyPositions"]}非空位置、{len(aliases)}独立完整RGBA。',
        f'源证据准备本身调用图像工具0次；主窗口当前有{actual_ref["successfulHostReturnCount"] if actual_ref else 0}次实际成功返回（未通过人物闭环验收）。没有导出候选native、没有执行源EXE/PYC/GUI，也没有修改客户端。',
        '所选16的22条INI action+layer精确命名全部存在。Role9的6条未解名与已存在10901动作bank仅保留为历史对照，不拿猜测fallback阻塞16。' if ROLE==16 else 'INI精确格式化名称与同stem候选动作bank分开记录；不猜ID归一化或fallback。',
        '实际player_z.ini的stand/walk按up/down/left/right各方向提供层z数值，完整值和原SHA已记录；player_z.cfg二进制伴随文件仅哈希，不猜其布局或原生比较器。',
        '所有109INI的精确命名消费者列入source-evidence；共享head/body/foot不按单一身份整身重绘。_m及实际存在的特殊命名均保留，加载分支未证实。',
        '源canvas和raw offset原样保留。足根、挂点、层叠次序、原时序保持null；player.py的300参数不擅自解释为毫秒或fps。人物动作不得套用库存的逐帧A8 bbox居中fit。', '',
        '统一100×100是完整制作/参考坐标，不改原native header。37个文件原header为100×100；cloth11601_sit原header54×74，原帧54×74、offset[25,20]，完整矩形[25,20,79,94]保留在共同100参考坐标内。' if ROLE==16 else '保留各文件真实原header，不用制作画布替换原生头。', '',
        '| 源路径 | 声明/非空 | header方向数 | 精确名消费者RoleID | 状态 |', '|---|---:|---:|---|---|']
    for resource in resources:
        frames = resource['metadata']['frames']
        lines.append(f'|{resource["nativePath"]}|{len(frames)}/{sum(not f["empty"] for f in frames)}|{resource["metadata"]["directions"]}|{resource["allExactNameConsumerRoleIds"]}|'+('INI直接名' if resource['directPilotBinding'] else '同stem候选/变体，加载未证')+'|')
    lines += ['', f'完整逐帧尺寸、mode、raw offset、编码/完整RGBA哈希、源PNG、参考接触表成员与109INI消费者：`{HERE/"source-evidence.json"}`。',
              f'完整逐位置计划位于 `{HERE/"complete-phase-plan.json"}`；仅在完整母图及本轮源接触表实际查看并绑定SHA后生成此计划，准备请求不等于实际出图。',
              f'首批请求索引：`{HERE/"ready-generation-jobs-v1.json"}`；逐母图参考及拼图全部原图绝对路径：`{HERE/"REFERENCE_IMAGES_INITIAL_20261129.md"}`。' if ROLE==16 else '此角色仅保留源比较证据。',
              'Role16完整源母图/38接触表和首批5注册指南均已实际查看。首批四向布局只校准身份/遮挡，不能直接当八个原生层；trigger按原23位置的11个真实注册姿势分三页绘制。实际工具请求和返回必须另存。' if ROLE==16 else '下一阶段先实际查看完整母图和本角色源动作证据。',
              '背向face含正眼是源数据事实，必须绘为可见数据并由专属hair+cap原生叠放完整掩蔽；不以擦脸或改z补救。共享裸head/body/foot保持中性。' if ROLE==16 else '共享层保持中性；全部动作不能用重复站姿凑数。', '']
    save(DOC.with_suffix('.md'), ('\n'.join(lines)+'\n').encode(), check)
    return summary


def main():
    global ROLE, HERE
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', action='store_true', help='Prepare source-only evidence; default stage')
    parser.add_argument('--role', type=int, choices=tuple(IDENTITIES), default=16,
                        help='Role16 selected for complete exact-name action bindings; previousRole9 evidence stays intact')
    parser.add_argument('--check', action='store_true', help='Read-only byte replay of this source preparation')
    parser.add_argument('--audit-initial', action='store_true', help='Measure any returned initial2x2 mothers; preserve completeRGBA cells, no native export')
    parser.add_argument('--audit-job', help='Measure one immutable2x2 request without changing the initial audit receipt used byfix01')
    parser.add_argument('--prepare-stand-fix', action='store_true', help='Freeze realfix01 for actual first failed stand mother; no tool call')
    parser.add_argument('--prepare-stand-fix02', action='store_true', help='Freeze realfix02 with source registration guide as first image input')
    parser.add_argument('--prepare-neutral-tests', action='store_true', help='Freeze4 real shared-neutral layer test requests; failed calibration is skin reference only')
    args = parser.parse_args()
    ROLE = args.role
    HERE = BASE if ROLE==9 else BASE/f'role{ROLE}'
    action=prepare_neutral_tests if args.prepare_neutral_tests else prepare_stand_fix02 if args.prepare_stand_fix02 else prepare_stand_fix if args.prepare_stand_fix else audit_initial_mothers if args.audit_initial else prepare
    result=audit_initial_mothers(args.check,args.audit_job)if args.audit_job else action(args.check)
    print(json.dumps(result, ensure_ascii=False))


if __name__ == '__main__':
    main()
