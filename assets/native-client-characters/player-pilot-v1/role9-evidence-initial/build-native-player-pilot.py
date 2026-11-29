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
HERE = ROOT / 'assets/native-client-characters/player-pilot-v1'
DOC = ROOT / 'docs/NATIVE_PLAYER_PILOT_20261129.json'
ARCHIVE = ROOT / '.artifacts/reference-inputs/QQTang-Local-v1.3.4.zip'
ARCHIVE_SHA = 'fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7'
PREFIX = 'QQTang-Local/runtime/client-patched/'
MAPPING = ROOT / 'assets/characters/motion-generated/roster-skin-mapping-20261028.json'
ROLE = 9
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
    require(view_path.is_file(), 'Source plan requires actual full-master and source-contact views')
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
                'visualFacingFromActuallyViewedFace': direction, 'phaseIndexWithinObservedGroup': 0 if action=='stand' else frame_index%6,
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
            {'absolutePath': source['actualFullIdentityMaster']['absolutePath'], 'purpose': '道童身份/配色/头带/玉绿金边衣饰；完整母图，不把其中V手或抱葫芦静态姿势复制成全部动作'},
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
                '共享head/body/foot只画通用无五官头/裸躯干与手/裸足，不画道童脸发、衣袍、葫芦或鞋。' if shared else '只在此专属原生层的真实矩形和原offset内规划道童对应部件；不能暗改公共层。',
                '每相位保留完整源坐标约束，用统一比例/actor坐标注册；不得逐帧A8 bbox居中fit。',
                '_m灰片的实际区域/几何/帧数单独处理；没有加载语义证明前不猜染色mask或整身灰款。' if suffix.endswith('_m') else '保留实际source状态/帧序，不按文件名伪造未见动作。',
                '先锁定可用原生层分解、遮挡和葫芦衣摆容纳方案，再交root逐图实际打开引用后内置IG。'],
            'suggestedReferenceImages':references,'referenceCompositeOriginals':members,
            'frames':[{'index':f['index'],'empty':f['empty'],'rawOffset':f.get('frameOffset'),
                'size':[f.get('width'),f.get('height')],'pixelMode':f.get('pixelMode'),
                'sourceRgbaAliasGroup':grouped_aliases.get((resource['nativePath'],f['index'])),
                'keepEmptyNativePosition':f['empty'],'generateNewPoseForUniqueVisibleSourcePhase':not f['empty'],
                'durationMs':None,'nativeGroundRoot':None} for f in resource['metadata']['frames']]})
    plan = {'schemaVersion':1,'id':'native-player-pilot-v1-complete-source-phase-plan',
        'sourceEvidence':ref(HERE/'source-evidence.json'),'sourceContract':ref(HERE/'source-contract.json'),
        'actualViews':ref(view_path),'processor':ref(Path(__file__).resolve()),
        'pilotRoleId':ROLE,'identityId':'daoist-child','resourcePlans':planned,'sourceCompositePlans':compositions,
        'sourcePositionsPlanned':source['declaredPositions'],'nonemptySourcePositionsPlanned':source['nonemptyPositions'],
        'sourceUniqueRgbaClasses':source['independentCompleteRgbaClasses'],
        'proofBoundary':'All source positions and exact-name consumers are enumerated. Same-stem action-bank binding, executable z comparator, ground/root and m semantics remain explicit gaps, not invented dispatch.',
        'remainingDecisions':[
            {'id':'native-action-resolution','detail':'INI trigger/die/win/cry/lose/wait use10902/10905/10904/10906, while actual existingbank usescloth10901_ACTION. Need loader/dispatch proof; do not rewriteINI or silently alias.'},
            {'id':'m-variant-semantics','detail':'Source_m is gray partial regions with its own framing. base die10 positions versusdie_m2 disallows mechanical frame-copy/palette conversion.'},
            {'id':'identity-layer-layout','detail':'Fullmaster left-hand big gourd, sleeve/coat tails and gold ribbon exceed some original tinyprivate-layer windows. Need explicit compact native identity/layout or supported extra personal layer binding; never paint personal prop on shared body/head/foot or erase it silently.'},
            {'id':'ground-and-attachment','detail':'Use source offset/canvas with common transformation. Ground root/head prop attachment and die85x142 tostand100x100 relation are unknown; do not infer sole lock from bbox bottoms.'},
            {'id':'occlusion-runtime','detail':'player_z.ini provides numeric per-direction z declarations. Ascending-z composites are diagnostic; native compare direction/runtime overlay is unexecuted.'},
            {'id':'source-timing','detail':'Source frame order/count known. Frame durations, loop/event boundaries, and raw300 registry units remain unknown.'}],
        'imagegenSubmissionCount':0,'generationPerformed':False,'nativeCandidatesExported':0,
        'nativeRuntimeVerified':False,'visualAccepted':False,'completeCharacterNativeLoop':False}
    path = HERE/'complete-phase-plan.json'
    save_json(path, plan, check)
    return ref(path)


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
        require(own['appearance']['identityId'] == 'daoist-child'
                and own['sourcePlayerIni']['sections'] == player_by_id[ROLE]['sections'], 'Role9 project identity/actual INI differs')
        master_path = ROOT / own['appearance']['master']
        require(sha(master_path.read_bytes()) == own['appearance']['recordedSourceSha256'], 'Role9 full identity master changed')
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
                'directRole9Binding': [r for r in role_bindings if r['formattedNativePath'] == key and r['pathPresent']],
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
        'actualFullIdentityMaster': {**ref(master_path), 'absolutePath': str(master_path.resolve())},
        'resources': resources, 'resourceCount': len(resources),
        'declaredPositions': sum(r['metadata']['frameCount'] for r in resources),
        'nonemptyPositions': sum(not f['empty'] for r in resources for f in r['metadata']['frames']),
        'independentCompleteRgbaClasses': len(aliases),
        'exactCompleteRgbaAliases': [{'size': list(size), 'rgbaSha256': digest, 'positions': positions}
                                   for (size, digest), positions in aliases.items() if len(positions) > 1],
        'unresolvedRole9ExactNameBindings': [r for r in role_bindings if not r['pathPresent']],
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
    summary = {k: source[k] for k in ('pilotRoleId', 'sourcePlayerIniCount', 'resourceCount', 'declaredPositions',
                                      'nonemptyPositions', 'independentCompleteRgbaClasses', 'unresolvedRole9ExactNameBindings')}
    save_json(DOC, {**summary, 'sourceEvidence': ref(HERE/'source-evidence.json'),
        'sourceContract': ref(HERE/'source-contract.json'), 'completePhasePlan':phase_ref, 'originalProgramsExecuted': False,
        'generationPerformed': False, 'nativeCandidatesExported': 0, 'completeCharacterNativeLoop': False,
        'nativeRuntimeVerified': False, 'visualAccepted': False}, check)
    lines = ['# 首个人物原生闭环：源证据准备', '',
        f'RoleID9对应本项目道童，完整自有母图：`{master_path}`。映射与固定ZIP的实际player9.ini逐字段一致。',
        f'实际解析109份playerINI与player.py有界字面量注册；本源bank共{len(resources)}文件、{source["declaredPositions"]}声明位置、{source["nonemptyPositions"]}非空位置、{len(aliases)}独立完整RGBA。',
        '该阶段没有生成新画稿、没有导出候选native、没有执行源EXE/PYC/GUI，也没有修改客户端。',
        'INI直接格式化名称与已有同stem动作bank分别记录。10902/10904/10905/10906精确命名未找到，但cloth10901_trigger/die/win/cry/lose/wait真实bank存在；缺少原生加载规则时不猜ID归一化或fallback。',
        '实际player_z.ini的stand/walk按up/down/left/right各方向提供层z数值，完整值和原SHA已记录；player_z.cfg二进制伴随文件仅哈希，不猜其布局或原生比较器。',
        '所有109INI的精确命名消费者列入source-evidence；共享head/body/foot不按道童身份整身重绘。_m、异常空格faint名字保留，加载分支未证实。',
        '源canvas和raw offset原样保留。足根、挂点、层叠次序、原时序保持null；player.py的300参数不擅自解释为毫秒或fps。人物动作不得套用库存的逐帧A8 bbox居中fit。', '',
        '| 源路径 | 声明/非空 | header方向数 | 精确名消费者RoleID | 状态 |', '|---|---:|---:|---|---|']
    for resource in resources:
        frames = resource['metadata']['frames']
        lines.append(f'|{resource["nativePath"]}|{len(frames)}/{sum(not f["empty"] for f in frames)}|{resource["metadata"]["directions"]}|{resource["allExactNameConsumerRoleIds"]}|'+('INI直接名' if resource['directRole9Binding'] else '同stem候选/变体，加载未证')+'|')
    lines += ['', '完整逐帧尺寸、mode、raw offset、编码/完整RGBA哈希、源PNG、参考接触表成员与109INI消费者：`assets/native-client-characters/player-pilot-v1/source-evidence.json`。',
              '实际已看完完整4096母图与36页源接触表。完整350位置计划、逐文件共享约束、逐帧尺寸/offset/真RGBA别名与建议的逐图绝对参考路径：`assets/native-client-characters/player-pilot-v1/complete-phase-plan.json`。',
              '下一阶段须实际看完整母图与全部源接触表，再将可证方向/动作相位、共享层和遮挡约束写入独立制作计划；未锁定的绑定会保留具体阻塞，不用重复静态姿势凑帧数。', '']
    save(DOC.with_suffix('.md'), ('\n'.join(lines)+'\n').encode(), check)
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', action='store_true', help='Prepare source-only evidence; default stage')
    parser.add_argument('--check', action='store_true', help='Read-only byte replay of this source preparation')
    args = parser.parse_args()
    print(json.dumps(prepare(args.check), ensure_ascii=False))


if __name__ == '__main__':
    main()
