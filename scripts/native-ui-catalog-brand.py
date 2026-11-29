"""Prove, verify and reversibly replace catalog display strings as inert data.

No original PYC is imported, executed or recompiled. Original/patched PYC and
transaction backups stay in ignored .artifacts; public output is JSON/Markdown.
"""
import argparse
from collections import Counter, defaultdict
import copy
from functools import lru_cache
import json
import io as string_io
from pathlib import Path
import re
import struct
import tempfile
import tokenize
from types import SimpleNamespace
from unittest.mock import patch
import zipfile

ROOT = Path(__file__).resolve().parents[1]


def own_module(name, relative):
    from importlib import util
    spec = util.spec_from_file_location(name, ROOT / relative)
    result = util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


BRAND = own_module('catalog_existing_brand', 'scripts/native-ui-brand-data.py')
BASE = BRAND.PLAN
PARSER = BASE.PARSER
io = BRAND.io
digest, require = BASE.digest, BASE.require
child, checked_absolute, resolve_client = BRAND.child, BRAND.checked_absolute, BRAND.resolve_client
ARCHIVE = BASE.ARCHIVE
ARCHIVE_SHA = BASE.ARCHIVE_SHA
PREFIX = BASE.PREFIX
HERE = ROOT / 'assets/native-client-ui/catalog-brand-v1'
PRIVATE = ROOT / '.artifacts/native-client-catalog-brand-v1'
BACKUP_ROOT = ROOT / '.artifacts/native-client-ui-backup/catalog-brand-v1'
MANIFEST = HERE / 'plan.json'
PROOF = HERE / 'proof.json'
ID = 'native-ui-catalog-brand-v1'
MODULES = {
    'itemCFG': {'sha256': '5929a11cf7a5e5b81d1b144573e52ca761ca90c50dbbcd3550d6bb89b92826de',
                'bytes': 98289, 'table': 'itemList', 'width': 6, 'rows': 967, 'markers': 135, 'edits': 128},
    'commodityCFG': {'sha256': '054783c33a40a563df5790d280ae3c20c7cd30396f37042e8d6cb9375ceb333d',
                     'bytes': 91822, 'table': 'commodityList', 'width': 4, 'rows': 966, 'markers': 134, 'edits': 127},
}
SOURCE_MODULES = {
    'itemCFG': {'sha256': '7ed2f6e1a325aa1a147ed32e19fd7e7ea04d4cc835866024f2ba5aa9947cbcf0', 'bytes': 318135},
    'commodityCFG': {'sha256': 'a52135fb928c4015f118cd2928e9843108b817e2063b62f244617fd00ac6774b', 'bytes': 306359},
}
MARKERS = ('QQ堂', 'qq堂', '酷比', '腾讯', 'QQTang')
REPLACEMENTS = (('酷比宝石', '灵玉'), ('QQ堂', '灵葫大作战'), ('qq堂', '灵葫大作战'), ('酷比', '灵伴'))
URLS = ('http://', 'https://', 'http%3a', 'https%3a', 'www.')


def json_bytes(value):
    return (json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + '\n').encode('utf-8')


def record(path):
    return {'file': path.relative_to(ROOT).as_posix(), 'sha256': digest(path.read_bytes())}


def text(value):
    if type(value) is str:
        return value, 'UTF-8 Unicode payload'
    require(type(value) is bytes, 'Not a serialized display string')
    # Catalog byte strings use GBK; enforce exact round trip, without guessing.
    decoded = value.decode('gbk')
    require(decoded.encode('gbk') == value, 'Noncanonical GBK display bytes')
    return decoded, 'GBK byte-string payload'


def field_bytes(value):
    require(type(value) in (str, bytes), 'Only string fields can be serialized')
    payload = value.encode('utf-8') if type(value) is str else value
    return (b'u' if type(value) is str else b's') + struct.pack('<i', len(payload)) + payload


class SpanReader(PARSER.Reader):
    """Original strict bounded grammar with exact s AND u serialized spans."""
    def __init__(self, data):
        super().__init__(data)
        self.fields = {}

    def object(self, depth=0):
        start = self.offset
        tag = self.data[start:start + 1]
        value = super().object(depth)
        if tag in (b's', b'u'):
            self.fields[id(value)] = {'start': start + 8, 'end': self.offset + 8,
                                      'value': value, 'tag': tag.decode('ascii')}
        return value


def parse(raw):
    require(type(raw) is bytes and len(raw) <= 1024 * 1024 and raw[:4] == bytes.fromhex('3bf20d0a'),
            'Expected bounded pinned-format PYC data')
    reader = SpanReader(raw[8:])
    tree = reader.object()
    require(reader.offset == len(reader.data) and isinstance(tree, dict) and tree.get('inertCodeNode'),
            'Complete inert module parse failed')
    return tree, reader


def instructions(node):
    data, offset, extended = node['bytecode'], 0, 0
    while offset < len(data):
        start, opcode = offset, data[offset]
        offset += 1
        argument = None
        if opcode >= 90:
            require(offset + 2 <= len(data), 'Truncated static instruction')
            argument = int.from_bytes(data[offset:offset + 2], 'little') + extended
            offset += 2
            extended = 0
        if opcode == 143:
            extended = argument << 16
        yield start, opcode, argument
    require(not extended, 'Dangling extended argument')


def wrap(value, path):
    if type(value) in (tuple, list):
        return {'kind': 'tuple' if type(value) is tuple else 'list',
                'children': [wrap(v, path + [i]) for i, v in enumerate(value)]}
    require(type(value) in (str, bytes, int, float, bool, type(None)), 'Nonliteral catalog constant')
    return {'kind': 'leaf', 'value': value, 'constantIndexPath': path}


def literal_tables(tree):
    """Recognize ONLY a finite literal-construction grammar, never run code.

    Each stack item is an own symbolic reference. Calls, jumps, imports, attribute
    access, comparisons and every unlisted opcode fail closed. No CodeType or
    host bytecode machinery is used. Dictionary entries remain ordered pairs.
    """
    stack, stores, counts = [], [], Counter()
    for offset, opcode, argument in instructions(tree):
        counts[str(opcode)] += 1
        if opcode == 100:  # literal reference
            require(argument < len(tree['consts']), 'Literal index outside consts')
            stack.append(wrap(tree['consts'][argument], [argument]))
        elif opcode in (102, 103):  # literal tuple/list shape
            require(argument <= len(stack), 'Literal tuple stack underflow')
            values = stack[-argument:] if argument else []
            if argument:
                del stack[-argument:]
            stack.append({'kind': 'tuple' if opcode == 102 else 'list', 'children': values})
        elif opcode == 104:
            require(argument == 0, 'Only BUILD_MAP 0 catalog grammar accepted')
            stack.append({'kind': 'map', 'pairs': []})
        elif opcode == 4:
            require(stack, 'Literal DUP_TOP underflow')
            stack.append(stack[-1])
        elif opcode == 3:
            require(len(stack) >= 3, 'Literal ROT_THREE underflow')
            stack[-3:] = [stack[-1], stack[-3], stack[-2]]
        elif opcode == 60:
            require(len(stack) >= 3, 'Literal STORE_SUBSCR underflow')
            key, container, value = stack.pop(), stack.pop(), stack.pop()
            require(container['kind'] == 'map' and key['kind'] == 'leaf' and type(key['value']) in (int, bytes),
                    'Only literal integer/byte-string catalog keys accepted')
            container['pairs'].append((key, value))
        elif opcode == 90:
            require(len(stack) == 1 and argument < len(tree['names']), 'Literal store shape differs')
            stores.append({'name': tree['names'][argument].decode('ascii'), 'offset': offset, 'node': stack.pop()})
        elif opcode == 83:
            require(len(stack) == 1 and stack[0]['kind'] == 'leaf' and stack[0]['value'] is None,
                    'Only terminal literal None return accepted')
            stack.pop()
            require(offset == len(tree['bytecode']) - 1, 'Data after terminal catalog return')
        else:
            raise ValueError(f'Nonliteral catalog opcode {opcode} at {offset}; no client execution')
    require(not stack, 'Unconsumed literal catalog stack')
    return stores, dict(sorted(counts.items(), key=lambda v: int(v[0])))


def leaf_uses(node, location):
    if node['kind'] == 'leaf':
        yield node['constantIndexPath'], location
    elif node['kind'] in ('tuple', 'list'):
        for i, value in enumerate(node['children']):
            yield from leaf_uses(value, location + [i])
    elif node['kind'] == 'map':
        for key, value in node['pairs']:
            label = key['value'].decode('ascii') if type(key['value']) is bytes else key['value']
            yield from leaf_uses(key, location + ['key', label])
            yield from leaf_uses(value, location + ['value', label])
    else:
        raise ValueError('Unknown own symbolic literal node')


def get_path(tree, path):
    value = tree['consts']
    for index in path:
        value = value[index]
    return value


def put_path(tree, path, replacement):
    def changed(value, remaining):
        if not remaining:
            return replacement
        index = remaining[0]
        result = list(value)
        result[index] = changed(value[index], remaining[1:])
        return tuple(result) if type(value) is tuple else result
    tree['consts'] = changed(tree['consts'], path)


def constant_leaves(tree):
    def visit(value, path):
        if type(value) in (tuple, list):
            for index, child_value in enumerate(value):
                yield from visit(child_value, path + [index])
        else:
            yield path, value
    for index, value in enumerate(tree['consts']):
        yield from visit(value, [index])


def source_analysis(name, raw):
    expected = MODULES[name]
    require(len(raw) == expected['bytes'] and digest(raw) == expected['sha256'], 'Pinned catalog source differs')
    tree, reader = parse(raw)
    require(len(BASE.node_map(tree)) == 1, 'Catalog must have exactly one literal module scope')
    stores, counts = literal_tables(tree)
    expected_names = ['version', 'itemType', 'itemList'] if name == 'itemCFG' else ['version', 'commodityList', 'commendCommodityList']
    require([s['name'] for s in stores] == expected_names, 'Catalog literal store names/order differ')
    require(stores[0]['node']['value'] == 163, 'Pinned PYC catalog version differs')
    table = next(s['node'] for s in stores if s['name'] == expected['table'])
    require(table['kind'] == 'map' and len(table['pairs']) == expected['rows'], 'Catalog table row count differs')
    keys = [key['value'] for key, _ in table['pairs']]
    require(all(type(key) is int for key in keys) and len(set(keys)) == len(keys),
            'Noninteger or duplicate catalog dictionary key requires explicit review')
    for _, row in table['pairs']:
        require(row['kind'] == 'tuple' and len(row['children']) == expected['width'], 'Catalog row tuple width differs')
        require(all(v['kind'] == 'leaf' for v in row['children']), 'Nonleaf catalog field requires review')
    uses = defaultdict(list)
    for store in stores:
        for path, location in leaf_uses(store['node'], [store['name']]):
            uses[tuple(path)].append(location)
    edits, skipped, brands = [], [], []
    for path, value in constant_leaves(tree):
        if type(value) not in (str, bytes):
            continue
        try:
            old_text, encoding = text(value)
        except UnicodeDecodeError:
            continue
        markers = [marker for marker in MARKERS if marker in old_text]
        if not markers:
            continue
        locations = uses[tuple(path)]
        display_only = bool(locations) and all(len(loc) == 4 and loc[0] == expected['table'] and
                                               loc[1] == 'value' and loc[3] in (2, 3) for loc in locations)
        roles = [{'table': loc[0], 'rowId': loc[2], 'fieldIndex': loc[3],
                  'fieldRole': 'name' if loc[3] == 2 else 'description'} for loc in locations] if display_only else []
        new_text = old_text
        for before, after in REPLACEMENTS:
            new_text = new_text.replace(before, after)
        item = {'constantIndexPath': path, 'marshalTag': 'u' if type(value) is str else 's',
                'encoding': encoding, 'beforeText': old_text, 'markers': markers,
                'sourcePayloadSha256': digest(field_bytes(value)[5:]), 'allLiteralUses': locations,
                'displayRoles': roles, 'allUsesProvenNameOrDescription': display_only}
        brands.append(item)
        if not display_only:
            item['reason'] = 'Not exclusively proven name/description uses'
            skipped.append(item)
        elif any(token in old_text.lower() for token in URLS):
            item['reason'] = 'Whole URL-bearing literal is frozen; no URL or embedded prose modification'
            skipped.append(item)
        elif '腾讯' in old_text or new_text == old_text:
            item['reason'] = 'No approved display-only substitution proven'
            skipped.append(item)
        else:
            item['afterText'] = new_text
            edits.append(item)
    require(len(brands) == expected['markers'] and len(edits) == expected['edits'] and len(skipped) == 7,
            f'Proven catalog brand scope/count differs: {name} markers={len(brands)} edits={len(edits)} '
            f'skipped={len(skipped)} reasons={dict(Counter(i["reason"] for i in skipped))}')
    return tree, reader, {'module': name, 'nativePath': f'object/{name}.pyc',
                         'sourceArchiveMember': PREFIX + f'object/{name}.pyc',
                         'sourceSha256': digest(raw), 'sourceBytes': len(raw), 'pycLiteralVersion': 163,
                         'table': expected['table'], 'tableRowCount': len(keys), 'tupleWidth': expected['width'],
                         'allDictionaryKeysUnique': True, 'scopeCount': 1, 'parsedObjects': reader.objects,
                         'literalGrammarOpcodeCounts': counts, 'markerConstantCount': len(brands),
                         'markerMarshalTagCounts': dict(Counter(i['marshalTag'] for i in brands)),
                         'selectedDisplayConstantCount': len(edits),
                         'selectedDisplayFieldUseCount': sum(len(i['displayRoles']) for i in edits),
                         'edits': edits, 'unmodifiedPending': skipped}


def field(raw, reader, value):
    result = reader.fields.get(id(value))
    require(result is not None and result['value'] is value and
            raw[result['start']:result['end']] == field_bytes(value), 'Exact s/u field span missing')
    return result


def values(edit):
    if edit['marshalTag'] == 'u':
        return edit['beforeText'], edit['afterText']
    require(edit['marshalTag'] == 's', 'Unknown target string tag')
    return edit['beforeText'].encode('gbk'), edit['afterText'].encode('gbk')


def transform(raw, edits, reverse=False):
    tree, reader = parse(raw)
    changes = []
    for edit in edits:
        old, new = values(edit)
        expected, desired = (new, old) if reverse else (old, new)
        value = get_path(tree, edit['constantIndexPath'])
        require(type(value) is type(expected) and value == expected, 'Exact pinned display string differs')
        span = field(raw, reader, value)
        changes.append((span['start'], span['end'], field_bytes(desired)))
    return BASE.replace_fields(raw, changes)


def url_literals(tree):
    result = []
    for path, value in constant_leaves(tree):
        if type(value) in (str, bytes):
            try:
                wording, _ = text(value)
            except UnicodeDecodeError:
                continue
            if any(token in wording.lower() for token in URLS):
                result.append({'constantIndexPath': path, 'serializedFieldSha256': digest(field_bytes(value)),
                               'serializedFieldBytes': len(field_bytes(value))})
    return result


def prove_pair(name, before, after, item):
    left, lr = parse(before)
    right, rr = parse(after)
    require(digest(before) == MODULES[name]['sha256'], 'Before source SHA differs')
    require(before[:8] == after[:8] and lr.objects == rr.objects, 'PYC header/object shape changed')
    normalized, ranges = copy.deepcopy(right), []
    for edit in item['edits']:
        path, (old, new) = edit['constantIndexPath'], values(edit)
        require(get_path(left, path) == old and get_path(right, path) == new and type(old) is type(new),
                'Unauthorized display field or type change')
        a, b = field(before, lr, get_path(left, path)), field(after, rr, get_path(right, path))
        put_path(normalized, path, old)
        ranges.append({'constantIndexPath': path, 'marshalTag': edit['marshalTag'],
                       'beforeStart': a['start'], 'beforeEnd': a['end'], 'afterStart': b['start'], 'afterEnd': b['end'],
                       'beforeSerializedFieldSha256': digest(field_bytes(old)),
                       'afterSerializedFieldSha256': digest(field_bytes(new))})
    require(normalized == left, 'Nonselected inert tree field changed')
    require(list(BASE.node_map(left)) == list(BASE.node_map(right)), 'Scope order differs')
    for scope, node in BASE.node_map(left).items():
        require(node['bytecode'] == BASE.node_map(right)[scope]['bytecode'], 'co_code changed')
    outside = BASE.without_fields(before, ranges, 'before')
    require(outside == BASE.without_fields(after, ranges, 'after'), 'Bytes outside selected serialized s/u fields changed')
    require(url_literals(left) == url_literals(right), 'Whole URL-bearing literal changed')
    require(transform(after, item['edits'], True) == before, 'Exact variable-length range reversal failed')
    literal_tables(right)  # Same strict no-calls/no-jumps data-only grammar.
    return {'module': name, 'beforeSha256': digest(before), 'afterSha256': digest(after),
            'beforeBytes': len(before), 'afterBytes': len(after), 'headerHex': before[:8].hex(),
            'parsedObjects': lr.objects, 'scopeCount': 1, 'displayConstantCount': len(ranges),
            'allCoCodeUnchanged': True, 'coCodeSha256': digest(left['bytecode']),
            'allNonselectedFieldsKeysIdsResourcesSoundAttributesRecommendationsUnchanged': True,
            'afterTreeWithOnlySelectedTextRestoredEqualsBeforeTree': True,
            'outsideSelectedSerializedFieldsSha256': digest(outside),
            'serializedBytesOutsideSelectedFieldsIdentical': True, 'allUrlsAndWholeUrlLiteralsUnchanged': True,
            'wholeUrlLiteralCount': len(url_literals(left)), 'wholeUrlLiterals': url_literals(left),
            'stringTypesPreserved': True, 'exactBeforeBytesRecoveredByLocalRangeReversal': True,
            'ranges': sorted(ranges, key=lambda r: r['beforeStart']),
            'clientCodeExecuted': False, 'nativeRuntimeVerified': False, 'visualAccepted': False}


def readable_window(node, start, end):
    result = []
    for offset, opcode, argument in instructions(node):
        if not start <= offset <= end:
            continue
        value = None
        if opcode == 100:
            value = node['consts'][argument]
        elif opcode in (90, 95, 101, 105, 106, 108, 116):
            value = node['names'][argument]
        elif opcode in (124, 125):
            value = node['varnames'][argument]
        if type(value) is bytes:
            value = PARSER.text_value(value)[0]
        require(value is None or type(value) in (str, int), 'Unsupported proof-window value')
        result.append({'offset': offset, 'opcode': opcode, 'argument': argument, 'literalOrName': value})
    return result


def display_evidence(archive):
    wanted = [
        ('uiShop', '?.UI_children_shop.children.breakEggDlg.children.hammer1.OnMouseMoveIn', 103, 120,
         'itemList[id][3] is passed directly to Win_SetText'),
        ('uiShop', '?.UI_children_shop.children.refineDlg.children.AvatarForgeDlg.children.forgeItem0.OnRClick', 61, 86,
         'itemList[id][2] is stored as name and [3] as statement for the description dialog'),
        ('uiShop', '?.WareList.__get', 270, 287,
         'commodityList[id][3] is assigned to info.description; icon construction separately uses [0]/[1]'),
        ('uiShop', '?.Recycler.__get', 129, 143,
         'itemList[id][2] is assigned to info.name'),
        ('uiSelRoom', '?.UI_children_selRoom.children.petPan.children.foodDlg.children.petItem0.OnMouseMoveIn', 105, 132,
         'itemList[id][2] + separator + itemList[id][3] produces description text'),
    ]
    result = []
    for module_name, scope, start, end, interpretation in wanted:
        member = PREFIX + f'res/uiRes/{module_name}.pyc'
        raw = archive.read(member)
        tree, _ = PARSER.decode(raw)
        mapping = BASE.node_map(tree)
        require(scope in mapping, 'Pinned display consumer missing')
        node = mapping[scope]
        result.append({'sourceArchiveMember': member, 'sourceSha256': digest(raw), 'scope': scope,
                       'coCodeSha256': digest(node['bytecode']), 'instructionWindow': readable_window(node, start, end),
                       'staticInterpretation': interpretation, 'runtimeBehaviorVerified': False})
    schemas = []
    for name in MODULES:
        member = PREFIX + f'object/{name}.py'
        raw = archive.read(member)
        decoded = raw.decode('gbk')
        lines = decoded.splitlines()
        declarations = [line for line in lines if line.strip().startswith(('version', '#itemList', '#commodityList', '#ItemList', '#CommodityList'))][:10]
        schemas.append({'sourceArchiveMember': member, 'sha256': digest(raw), 'schemaCommentLines': declarations,
                        'sourceIsNotCompiledPycVersion': True,
                        'limitation': 'Plain source version848 differs from pinned PYC163; schema comment is corroboration only, never a recompile baseline'})
    return {'consumers': result, 'separateSourceSchemaCorroboration': schemas,
            'nativeDllAndActualLoaderPreferenceUnverified': True}


class LiteralSourceReader:
    """Tokenize text, then recognize only assignments of literal data.

    No ast/compile/eval/exec/import of client text. Ordinary Python2 byte-string
    escapes are decoded by this own finite string grammar; token byte spans
    retain the original GBK source, quote style and every nonselected byte.
    """
    def __init__(self, raw):
        self.raw = raw
        self.decoded = raw.decode('gbk')
        require(self.decoded.encode('gbk') == raw, 'Source GBK round trip differs')
        self.lines = self.decoded.splitlines(keepends=True)
        self.starts = [0]
        for line in self.lines:
            self.starts.append(self.starts[-1] + len(line.encode('gbk')))
        skip = (tokenize.NL, tokenize.NEWLINE, tokenize.COMMENT, tokenize.ENDMARKER)
        self.tokens = [t for t in tokenize.generate_tokens(string_io.StringIO(self.decoded).readline) if t.type not in skip]
        require(len(self.tokens) < 100000, 'Source token limit')
        self.cursor, self.objects = 0, 0

    def offset(self, position):
        line, column = position
        return self.starts[line - 1] + len(self.lines[line - 1][:column].encode('gbk'))

    def pop(self, exact=None):
        require(self.cursor < len(self.tokens), 'Truncated source literal grammar')
        token = self.tokens[self.cursor]
        self.cursor += 1
        require(exact is None or token.string == exact, 'Unexpected source literal delimiter')
        return token

    def peek(self, exact):
        return self.cursor < len(self.tokens) and self.tokens[self.cursor].string == exact

    def string(self, token):
        spelling = token.string
        require(len(spelling) >= 2 and spelling[0] in "'\"" and spelling[-1] == spelling[0] and
                not spelling.startswith(("'''", '"""')), 'Only ordinary single-token quoted byte strings accepted')
        body, output, index = spelling[1:-1], bytearray(), 0
        escapes = {'a': 7, 'b': 8, 'f': 12, 'n': 10, 'r': 13, 't': 9, 'v': 11,
                   '\\': 92, "'": 39, '"': 34}
        while index < len(body):
            char = body[index]
            index += 1
            if char != '\\':
                output.extend(char.encode('gbk'))
                continue
            require(index < len(body), 'Truncated source string escape')
            escaped = body[index]
            index += 1
            if escaped in escapes:
                output.append(escapes[escaped])
            elif escaped == 'x':
                digits = body[index:index + 2]
                require(len(digits) == 2 and re.fullmatch('[0-9a-fA-F]{2}', digits), 'Invalid hex string escape')
                output.append(int(digits, 16))
                index += 2
            elif escaped in '01234567':
                digits = escaped
                while index < len(body) and len(digits) < 3 and body[index] in '01234567':
                    digits += body[index]
                    index += 1
                require(int(digits, 8) <= 255, 'Oversize source octal escape')
                output.append(int(digits, 8))
            else:
                # Python2 non-Unicode strings retain unknown escape backslash.
                output.extend(('\\' + escaped).encode('gbk'))
        start, end = self.offset(token.start), self.offset(token.end)
        require(self.raw[start:end] == spelling.encode('gbk'), 'Source token byte span differs')
        return {'kind': 'leaf', 'value': bytes(output), 'sourceStart': start, 'sourceEnd': end,
                'quote': spelling[0], 'sourceLine': token.start[0]}

    def value(self, depth=0):
        self.objects += 1
        require(depth <= 32 and self.objects < 100000, 'Source literal depth/object limit')
        token = self.pop()
        if token.type == tokenize.NUMBER:
            require(re.fullmatch('0|[1-9][0-9]*', token.string), 'Only decimal source integers accepted')
            return {'kind': 'leaf', 'value': int(token.string)}
        if token.type == tokenize.STRING:
            return self.string(token)
        if token.string in ('(', '['):
            closing = ')' if token.string == '(' else ']'
            values = []
            while not self.peek(closing):
                values.append(self.value(depth + 1))
                if not self.peek(','):
                    break
                self.pop(',')
            self.pop(closing)
            return {'kind': 'tuple' if token.string == '(' else 'list', 'children': values}
        if token.string == '{':
            pairs = []
            while not self.peek('}'):
                key = self.value(depth + 1)
                require(key['kind'] == 'leaf' and type(key['value']) in (int, bytes), 'Nonliteral source key')
                self.pop(':')
                pairs.append((key, self.value(depth + 1)))
                if not self.peek(','):
                    break
                self.pop(',')
            self.pop('}')
            return {'kind': 'map', 'pairs': pairs}
        raise ValueError('Nonliteral source token rejected: ' + tokenize.tok_name[token.type] + ' ' + token.string[:30])

    def read(self):
        stores = []
        while self.cursor < len(self.tokens):
            name = self.pop()
            require(name.type == tokenize.NAME, 'Only top-level literal assignments accepted')
            self.pop('=')
            stores.append({'name': name.string, 'node': self.value()})
        return stores


def source_semantic(node):
    if node['kind'] == 'leaf':
        return node['value']
    if node['kind'] in ('tuple', 'list'):
        return (node['kind'], [source_semantic(v) for v in node['children']])
    return ('ordered-map-pairs', [(source_semantic(k), source_semantic(v)) for k, v in node['pairs']])


def source_quote(edit, desired):
    # Replace approved literal spellings inside the *original token*, retaining
    # its original escapes, quote and all unrelated text bytes exactly.
    token = bytes.fromhex(edit['beforeTokenHex'])
    if desired == 'before':
        return token
    for before, after in REPLACEMENTS:
        token = token.replace(before.encode('gbk'), after.encode('gbk'))
    return token


def analyze_source(name, raw):
    expected, schema = SOURCE_MODULES[name], MODULES[name]
    require(digest(raw) == expected['sha256'] and len(raw) == expected['bytes'], 'Pinned .py source differs')
    reader = LiteralSourceReader(raw)
    stores = reader.read()
    require([row['name'] for row in stores] == (['version', 'itemType', 'itemList'] if name == 'itemCFG' else ['version', 'commodityList']),
            'Source literal assignment names/order differ')
    require(stores[0]['node']['value'] == 848, 'Source literal version differs')
    table = next(row['node'] for row in stores if row['name'] == schema['table'])
    require(table['kind'] == 'map', 'Source catalog is not a literal dictionary')
    edits, pending, protected_urls = [], [], []
    keys = []
    for row_index, (key, row) in enumerate(table['pairs']):
        require(key['kind'] == 'leaf' and type(key['value']) is int and row['kind'] == 'tuple' and
                len(row['children']) == schema['width'], 'Source catalog row schema differs')
        keys.append(key['value'])
        for field_index, value in enumerate(row['children']):
            require(value['kind'] == 'leaf', 'Source nonleaf catalog field requires review')
            if type(value['value']) is not bytes:
                continue
            wording = value['value'].decode('gbk')
            has_url = any(token in wording.lower() for token in URLS)
            has_marker = any(marker in wording for marker in MARKERS)
            common = {'table': schema['table'], 'rowId': key['value'], 'rowIndex': row_index,
                      'fieldIndex': field_index, 'fieldRole': 'name' if field_index == 2 else 'description' if field_index == 3 else 'protected',
                      'sourceLine': value['sourceLine'], 'sourceStart': value['sourceStart'], 'sourceEnd': value['sourceEnd'],
                      'beforeText': wording, 'sourceTokenSha256': digest(raw[value['sourceStart']:value['sourceEnd']])}
            if has_url:
                protected_urls.append(common)
            if not has_marker:
                continue
            after = wording
            for before, replacement in REPLACEMENTS:
                after = after.replace(before, replacement)
            if field_index not in (2, 3):
                common['reason'] = 'Not a proven name/description field'
                pending.append(common)
            elif has_url:
                common['reason'] = 'Whole URL-bearing source literal frozen'
                pending.append(common)
            elif '腾讯' in wording or after == wording:
                common['reason'] = 'Institution/other display wording requires separate proof'
                pending.append(common)
            else:
                common['afterText'] = after
                common['beforeTokenHex'] = raw[value['sourceStart']:value['sourceEnd']].hex()
                edits.append(common)
    duplicates = []
    for key, count in Counter(keys).items():
        if count < 2:
            continue
        occurrences = [index for index, candidate in enumerate(keys) if candidate == key]
        values_for_key = [source_semantic(table['pairs'][index][1]) for index in occurrences]
        require(all(value == values_for_key[0] for value in values_for_key),
                'Conflicting duplicate source dictionary keys require explicit review')
        duplicates.append({'rowId': key, 'occurrenceRowIndices': occurrences, 'allOriginalLiteralValuesEqual': True,
                           'originalOrderAndEveryOccurrenceRetained': True})
    # Also reject a brand marker outside row name/description rather than
    # silently allowing an unreviewed identifier/category to be transformed.
    return stores, {'module': name, 'format': 'source-literal-tokens', 'nativePath': f'object/{name}.py',
                    'sourceArchiveMember': PREFIX + f'object/{name}.py', 'sourceSha256': digest(raw), 'sourceBytes': len(raw),
                    'sourceLiteralVersion': 848, 'table': schema['table'], 'tableRowCount': len(keys), 'tupleWidth': schema['width'],
                    'allDictionaryKeysUnique': len(set(keys)) == len(keys), 'duplicateSourceKeysPreserved': duplicates,
                    'sourceLiteralTokenCount': len(reader.tokens),
                    'selectedDisplayTokenCount': len(edits), 'edits': edits, 'unmodifiedPending': pending,
                    'wholeUrlLiterals': protected_urls, 'sourceParsedAsLiteralDataOnly': True,
                    'compiledOrExecuted': False}


def transform_source(raw, edits, reverse=False):
    if not reverse:
        changes = [(e['sourceStart'], e['sourceEnd'], source_quote(e, 'after')) for e in edits]
        for e in edits:
            require(raw[e['sourceStart']:e['sourceEnd']] == source_quote(e, 'before'), 'Source token preimage differs')
        return BASE.replace_fields(raw, changes)
    changes, delta = [], 0
    for e in sorted(edits, key=lambda v: v['sourceStart']):
        old, new = source_quote(e, 'before'), source_quote(e, 'after')
        start = e['sourceStart'] + delta
        require(raw[start:start + len(new)] == new, 'Source after token preimage differs')
        changes.append((start, start + len(new), old))
        delta += len(new) - len(old)
    return BASE.replace_fields(raw, changes)


def prove_source(name, before, after, item):
    left = LiteralSourceReader(before).read()
    right = LiteralSourceReader(after).read()
    require(digest(before) == SOURCE_MODULES[name]['sha256'], 'Source before SHA differs')
    require([s['name'] for s in left] == [s['name'] for s in right], 'Source store names changed')
    table = next(s['node'] for s in right if s['name'] == item['table'])
    normalized = copy.deepcopy(table)
    ranges, delta = [], 0
    for e in sorted(item['edits'], key=lambda v: v['sourceStart']):
        node = table['pairs'][e['rowIndex']][1]['children'][e['fieldIndex']]
        require(node['value'] == e['afterText'].encode('gbk'), 'Unexpected changed source value')
        normalized['pairs'][e['rowIndex']][1]['children'][e['fieldIndex']]['value'] = e['beforeText'].encode('gbk')
        old, new = source_quote(e, 'before'), source_quote(e, 'after')
        ranges.append({'rowIndex': e['rowIndex'], 'rowId': e['rowId'], 'fieldIndex': e['fieldIndex'],
                       'beforeStart': e['sourceStart'], 'beforeEnd': e['sourceEnd'],
                       'afterStart': e['sourceStart'] + delta, 'afterEnd': e['sourceStart'] + delta + len(new),
                       'beforeTokenSha256': digest(old), 'afterTokenSha256': digest(new)})
        delta += len(new) - len(old)
    for lstore, rstore in zip(left, right, strict=True):
        right_node = normalized if rstore['name'] == item['table'] else rstore['node']
        require(source_semantic(lstore['node']) == source_semantic(right_node), 'Nonselected source literal tree changed')
    outside = BASE.without_fields(before, ranges, 'before')
    require(outside == BASE.without_fields(after, ranges, 'after'), 'Source bytes outside selected display tokens changed')
    require(transform_source(after, item['edits'], True) == before, 'Source byte reversal differs')
    return {'module': name, 'format': 'source-literal-tokens', 'beforeSha256': digest(before), 'afterSha256': digest(after),
            'beforeBytes': len(before), 'afterBytes': len(after), 'sourceLiteralVersion': 848,
            'displayTokenCount': len(ranges), 'scopeCount': 0, 'allNonselectedSourceLiteralFieldsUnchanged': True,
            'allBytesOutsideSelectedDisplayTokensIdentical': True, 'outsideSelectedTokensSha256': digest(outside),
            'wholeUrlLiteralCount': len(item['wholeUrlLiterals']), 'allWholeUrlLiteralsUnchanged': True,
            'sourceKeysIdsCategoriesResourcesSoundAttributesUnchanged': True, 'sourceCompiledOrExecuted': False,
            'exactBeforeBytesRecoveredByLocalRangeReversal': True, 'ranges': ranges,
            'nativeRuntimeVerified': False, 'visualAccepted': False}


@lru_cache(maxsize=1)
def text_source_pairs():
    BASE.verify_archive()
    result = {}
    with zipfile.ZipFile(ARCHIVE) as archive:
        for name in MODULES:
            before = archive.read(PREFIX + f'object/{name}.py')
            _, item = analyze_source(name, before)
            after = transform_source(before, item['edits'])
            result[name] = (before, after, item, prove_source(name, before, after, item))
    return result


def cross_module_literals(archive, items):
    """Find exact selected texts reused by other serialized PYC constants.

    This is an additional literal collision census, not a native DLL/runtime
    proof. Exact external matches must be already proved display fields in the
    existing brand plan and yield the same own text; all other matches stop.
    """
    target = {edit['beforeText'] for item in items for edit in item['edits']}
    matches, failures, inspected = [], [], 0
    exclude = {PREFIX + f'object/{name}.pyc' for name in MODULES}
    byte_markers = [m.encode('gbk') for m in ('QQ堂', 'qq堂', '酷比', '腾讯')] + [m.encode('utf-8') for m in ('QQ堂', 'qq堂', '酷比', '腾讯')]
    for entry in archive.infolist():
        if not entry.filename.startswith(PREFIX) or not entry.filename.endswith('.pyc') or entry.filename in exclude:
            continue
        raw = archive.read(entry)
        if not any(marker in raw for marker in byte_markers):
            continue
        inspected += 1
        try:
            tree, _ = PARSER.decode(raw)
            for scope, node in BASE.nodes(tree):
                for path, value in constant_leaves(node):
                    if type(value) not in (str, bytes):
                        continue
                    try:
                        wording, _ = text(value)
                    except UnicodeDecodeError:
                        continue
                    if wording in target:
                        authorized = [r for r in BASE.EDITS if entry.filename == PREFIX + f'res/uiRes/{r[0]}.pyc'
                                      and scope == r[1] and path == [r[2]] and wording == r[3]]
                        own_after = wording
                        for before, after in REPLACEMENTS:
                            own_after = own_after.replace(before, after)
                        require(len(authorized) == 1 and own_after == authorized[0][4],
                                'Unreviewed external catalog literal collision: ' + scope + ' ' + wording)
                        matches.append({'sourceArchiveMember': entry.filename, 'scope': scope,
                                        'constantIndexPath': path, 'text': wording,
                                        'coCodeSha256': digest(node['bytecode']),
                                        'alreadyProvenDisplayInExistingBrandPlan': True,
                                        'existingBrandAfterText': authorized[0][4], 'catalogAfterTextConsistent': True})
        except ValueError as error:
            failures.append({'sourceArchiveMember': entry.filename, 'reason': str(error)})
    require(not failures, 'Unparsed marker-bearing module requires review')
    return {'markerBearingOtherPycModulesInspected': inspected, 'unparsedModules': failures,
            'exactSelectedTextExternalConstantMatches': matches, 'unreviewedExactMatchesAbsent': True,
            'scope': 'Fixed ZIP Python constant data only; native DLLs and runtime consumers not executed'}


def dependencies():
    return {key: record(ROOT / relative) for key, relative in (
        ('builder', 'scripts/native-ui-catalog-brand.py'),
        ('inertParser', 'scripts/read-legacy-ui-constants.py'),
        ('existingBrandInstaller', 'scripts/native-ui-brand-data.py'),
        ('existingBrandPlanBuilder', 'assets/native-client-ui/brand-text-v1/build-plan.py'),
        ('existingBrandPlan', 'assets/native-client-ui/brand-text-v1/manifest.json'),
        ('existingColorInstaller', 'scripts/native-ui-color-data.py'),
        ('existingColorPlan', 'assets/native-client-ui/text-color-v1/manifest.json'))}


def save(path, data, check=False):
    if check:
        require(path.read_bytes() == data, f'Read-only catalog replay differs: {path.name}')
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)


@lru_cache(maxsize=1)
def source_pairs():
    BASE.verify_archive()
    result = {}
    with zipfile.ZipFile(ARCHIVE) as archive:
        for name in MODULES:
            raw = archive.read(PREFIX + f'object/{name}.pyc')
            _, _, item = source_analysis(name, raw)
            after = transform(raw, item['edits'])
            proof = prove_pair(name, raw, after, item)
            result[name] = (raw, after, item, proof)
    return result


def build(check=False):
    pairs = [(name, pair) for name, pair in source_pairs().items()] + [(name, pair) for name, pair in text_source_pairs().items()]
    items, proofs = [], []
    for name, (before, after, item, proof) in pairs:
        item = copy.deepcopy(item)
        item['afterSha256'] = digest(after)
        for state, data in (('before', before), ('after', after)):
            path = PRIVATE / state / item['nativePath']
            save(path, data, check)
        item['privateBefore'] = record(PRIVATE / 'before' / item['nativePath'])
        item['privateAfter'] = record(PRIVATE / 'after' / item['nativePath'])
        items.append(item)
        proofs.append(proof)
    with zipfile.ZipFile(ARCHIVE) as archive:
        evidence = display_evidence(archive)
        collisions = cross_module_literals(archive, items)
    upstream = BRAND.manifest_data()
    baseline = [{'nativePath': item['nativePath'], 'sha256': item['afterSha256']} for item in upstream['items']]
    plan = {'schemaVersion': 1, 'id': ID, 'sourceArchive': {'file': ARCHIVE.relative_to(ROOT).as_posix(), 'sha256': ARCHIVE_SHA},
            'scope': 'Only proven name/description catalog string fields; exact byte/Unicode type preserved',
            'dependencies': dependencies(), 'requiredCompositeBaseline': baseline,
            'protectedUiMainBrandAndColorSha256': BASE.COLOR.BRAND_TEXT_SHA,
            'replacementPolicy': [{'from': a, 'to': b} for a, b in REPLACEMENTS],
            'moduleCount': 2, 'fileCount': 4, 'displayConstantCount': 255, 'unchangedUrlBearingConstants': 14,
            'sourceDisplayTokenCount': sum(item.get('selectedDisplayTokenCount', 0) for item in items),
            'displayFieldUseCount': sum(item.get('selectedDisplayFieldUseCount', item.get('selectedDisplayTokenCount', 0)) for item in items),
            'items': items, 'displayConsumerEvidence': evidence, 'externalLiteralCollisionCensus': collisions,
            'privatePycOnly': True, 'originalOrPatchedPycPublished': False,
            'nativeRuntimeVerified': False, 'actualLoaderVersionVerified': False,
            'visualAccepted': False, 'textWidthVerified': False, 'fullUiComplete': False,
            'limits': ['Both pinned PYC163 and source.py848 display fields are themed independently; actual loader preference remains unknown',
                       '14 whole URL-bearing descriptions are deliberately unchanged',
                       'No Tencent occurrence exists in these pinned catalogs',
                       'Catalog/server data may supply other display names; no runtime or native DLL logic verified',
                       'Names length/GBK font coverage and actual client layout remain unverified']}
    proof_document = {'schemaVersion': 1, 'id': ID, 'proofs': proofs,
                      'allCoCodeAndNonselectedTreeFieldsUnchanged': True,
                      'allUrlsAndWholeUrlBearingConstantsUnchanged': True,
                      'totalUnchangedCodeScopes': 2, 'totalSelectedDisplayConstants': 255,
                      'totalSelectedSourceTokens': sum(item.get('selectedDisplayTokenCount', 0) for item in items),
                      'upstreamBrandAndColorFilesNeverTargets': True, 'thirdPartyCodeExecuted': False}
    save(MANIFEST, json_bytes(plan), check)
    save(PROOF, json_bytes(proof_document), check)
    save(HERE / 'README.md', readme().encode('utf-8'), check)
    save(ROOT / 'docs/NATIVE_UI_CATALOG_BRAND_20261116.md', readme().encode('utf-8'), check)
    save(ROOT / 'docs/NATIVE_UI_CATALOG_BRAND_20261116.json', json_bytes({
        'id': ID, 'plan': record(MANIFEST), 'proof': record(PROOF), 'privatePycOnly': True,
        'selectedDisplayConstants': 255, 'unchangedUrlBearingConstants': 14,
        'selectedSourceDisplayTokens': plan['sourceDisplayTokenCount'], 'fileCount': 4,
        'clientCodeExecuted': False, 'nativeRuntimeVerified': False, 'fullUiComplete': False}), check)
    return {'id': ID, 'readOnlyReplay': check, 'modules': 2, 'files': 4, 'displayConstants': 255,
            'sourceDisplayTokens': plan['sourceDisplayTokenCount'],
            'urlLiteralsFrozen': 14, 'allOtherTreeFieldsUnchanged': True, 'clientMutated': False,
            'planSha256': digest(MANIFEST.read_bytes()), 'proofSha256': digest(PROOF.read_bytes())}


def readme():
    return '''# 原生商品展示文字主题 v1

仅固定 ZIP 内 object/itemCFG.pyc、object/commodityCFG.pyc 及各自同名 .py 的 name/description 字符串：QQ堂/qq堂→灵葫大作战，酷比→灵伴。PYC135/134 条旧标记中分别改 128/127 条，共 255 个序列化常量；每 PYC 7 条含礼品邮寄 URL 的描述整条保留（共 14 条）。两个源码独立识别 2947/3002 个原始行，分别修改 231/238 个 name/description token，共 469 个；源码不含 URL，每份各 1 条腾讯游戏/游戏人生资格描述保留待证，未强改机构/外部服务文案。

所有命中常量的惰性引用都位于对应 catalog tuple[2]/[3]；严格识别有限字面量构造语法，拒绝调用、跳转、比较或未知操作码。UI 消费证据见 plan.json：item[2] 名称、item[3] 提示文字、commodity[3] description。每 PYC 包含 15 条小写 qq堂 拼写，统一为灵葫大作战；源常量均为 GBK bytes，序列化 s 类型不变，解析器同样严格支持 u 类型但未虚构 Unicode 命中。源码里的酷比宝石按既有货币主题改灵玉；其他酷比改灵伴。其他固定 ZIP PYC 仅有两个已在 brand-text-v1 证明的酷比宝石显示常量碰撞，映射均一致为灵玉，未知碰撞会阻止构建。

proof.json 对两份完整惰性树复核：仅还原选中文字后与原树完全一致，co_code、字典键、功能 ID、类别、资源编号/路径、声音、属性、推荐列表、文件头、URL 以及所有未选字段均未改变；选中序列化范围外字节完全一致，按本地范围反向替换恢复精确原 SHA。原 PYC 与候选 PYC 仅在 ignored .artifacts，公开目录只含 JSON/Markdown。

同名 .py 只用标准库 tokenizer 划定原始 token，再由自有严格字面量语法读取赋值、整数、字符串、tuple/list 和有序字典对；未 ast/compile/eval/exec/import 原源码。原 GBK、引号/转义、注释、换行及所有未选字节逐字保留，完整源字面量树仅选中文字改变，可精确反向恢复。commodity 源原有 24 个重复键、每个出现 2 次且原值相同；不折叠字典，逐出现顺序完整保留，按 rowIndex 逐字段定位。

组合前置条件是 brand-text-v1 五文件均处于已主题化 after，包含 uiMain 的颜色+文字 SHA 132ffe6179118c04c74a78c128acad027853eb4c65704e8b3ce20b09faf66d38。默认 --client-root 只读校验；--apply/--restore 对本批 4 文件使用独立私有备份、绑定路径/计划的回执、独占操作锁、全量前检、每写前/后哈希、全量后检及可回滚写入。此前置五文件和 Client.exe 在事务中逐次复核，从不由本工具写入。发生竞争改动时停止，回滚仅覆盖当前仍等于本事务目标字节的本批文件，不覆盖外部新字节；这不能承诺排除不遵守锁的外部写入者在 OS 替换前极短窗口内竞争。

用带 Pillow 的自有 Python 或普通 Python 以 -B 调用 scripts/native-ui-catalog-brand.py：--build 生成候选和证明，--check 只读重放；--self-test 仅操作 .artifacts 内自有标记客户端与固定源数据副本。安装命令：--client-root <副本根目录>；添加 --apply 安装，--restore 恢复原 catalog，旧文字/颜色层保持要求。实际客户端由 root 操作，本次生成不安装。

边界：PYC 的 version 为 163，同目录源 .py 为 848；两种版本分别按各自原始数据改展示字段，未重编译、同步或删改目录内容。实际客户端优先加载何者、服务端名称覆盖、原生 DLL 逻辑、中文字体/长文布局、实际画面与用户验收均待验，因此本批不能证明整款 UI 完成。不是 269 条无条件全字符串替换。原程序、PYC、GUI 均未运行。
'''


def manifest_data():
    value = json.loads(MANIFEST.read_bytes())
    require(value['id'] == ID and value['dependencies'] == dependencies() and value['moduleCount'] == 2 and
            value['fileCount'] == 4 and value['displayConstantCount'] == 255 and value['sourceDisplayTokenCount'] == 469 and
            value['unchangedUrlBearingConstants'] == 14,
            'Public catalog dependency/scope contract differs')
    require([item['nativePath'] for item in value['items']] ==
            [f'object/{name}.{extension}' for extension in ('pyc', 'py') for name in MODULES], 'Unexpected catalog file list')
    return value


def prepare(name, raw, item, expected_proof):
    require(name in MODULES, 'Unexpected catalog module')
    if item.get('format') == 'source-literal-tokens':
        if digest(raw) == SOURCE_MODULES[name]['sha256']:
            before, after = raw, transform_source(raw, item['edits'])
        elif digest(raw) == item['afterSha256']:
            before, after = transform_source(raw, item['edits'], True), raw
        else:
            raise ValueError('Catalog source input differs from exact pinned before and planned after')
        _, rebuilt = analyze_source(name, before)
        require(all(rebuilt[key] == item[key] for key in rebuilt), 'Public source literal display eligibility differs')
        proof = prove_source(name, before, after, item)
        require(proof == expected_proof and digest(after) == item['afterSha256'], 'Public source proof differs')
        return before, after, proof
    if digest(raw) == MODULES[name]['sha256']:
        before, after = raw, transform(raw, item['edits'])
    elif digest(raw) == item['afterSha256']:
        before, after = transform(raw, item['edits'], True), raw
    else:
        raise ValueError('Catalog input differs from exact pinned before and planned after')
    # Reconstruct eligibility from exact original data, not trust public targets.
    _, _, rebuilt = source_analysis(name, before)
    require(rebuilt['edits'] == item['edits'] and rebuilt['unmodifiedPending'] == item['unmodifiedPending'],
            'Public catalog display eligibility differs')
    proof = prove_pair(name, before, after, item)
    require(proof == expected_proof and digest(after) == item['afterSha256'], 'Public catalog full-tree proof differs')
    return before, after, proof


def preflight(client, manifest):
    proofs = json.loads(PROOF.read_bytes())
    require(proofs['id'] == ID and len(proofs['proofs']) == 4, 'Public proof scope differs')
    rows = []
    for item, expected_proof in zip(manifest['items'], proofs['proofs'], strict=True):
        name = item['module']
        relative = f'object/{name}.py' if item.get('format') == 'source-literal-tokens' else f'object/{name}.pyc'
        require(item['nativePath'] == relative, 'Unexpected catalog destination')
        raw = child(client, relative).read_bytes()
        before, after, proof = prepare(name, raw, item, expected_proof)
        rows.append({'module': name, 'nativePath': relative, 'raw': raw, 'before': before, 'after': after,
                     'proof': proof, 'state': 'after' if raw == after else 'before'})
    return rows


def baseline(client, manifest):
    upstream = BRAND.manifest_data()
    required = [{'nativePath': item['nativePath'], 'sha256': item['afterSha256']} for item in upstream['items']]
    require(manifest['requiredCompositeBaseline'] == required, 'Composite baseline contract differs')
    for row in BRAND.preflight(client, upstream):
        require(row['state'] == 'after', 'Existing v1 brand/color layer must be installed before catalog changes')
    require(digest(child(client, 'res/uiRes/uiMain.pyc').read_bytes()) == BASE.COLOR.BRAND_TEXT_SHA,
            'Required uiMain color+brand combination differs')
    return required


def guard(client, expected):
    for relative, sha in expected.items():
        require(digest(child(client, relative).read_bytes()) == sha, 'Protected composite baseline changed: ' + relative)


def report(client, manifest, rows, action, changed=0, backed_up=False):
    states = {row['state'] for row in rows}
    return {'schemaVersion': 1, 'id': ID, 'clientRootAlias': BRAND.client_alias(client), 'action': action,
            'state': next(iter(states)) if len(states) == 1 else 'mixed', 'changedFileCount': changed,
            'backupVerified': backed_up, 'manifestSha256': digest(MANIFEST.read_bytes()),
            'proofSha256': digest(PROOF.read_bytes()), 'verifiedFileCount': 4, 'displayConstantCount': 255,
            'sourceDisplayTokenCount': 469,
            'verifiedUnchangedWholeUrlLiteralCount': 14, 'upstreamBrandAndColorPreserved': True,
            'files': [{'nativePath': row['nativePath'], 'state': row['state'], 'actualSha256': digest(row['raw'])} for row in rows],
            'allCoCodeAndNonselectedFieldsUnchanged': True, 'nativeRuntimeVerified': False,
            'actualLoaderVersionVerified': False, 'textWidthVerified': False, 'visualAccepted': False,
            'clientCodeExecuted': False, 'fullUiComplete': False}


def secure_folder(client):
    base = checked_absolute(BACKUP_ROOT)
    base.mkdir(parents=True, exist_ok=True)
    folder = child(base, BRAND.client_alias(client))
    folder.mkdir(exist_ok=True)
    child(folder, 'operation.lock')
    return folder.resolve(strict=True)


def backups_verified(folder, rows):
    return all(child(folder, 'before/' + row['nativePath']).is_file() and
               child(folder, 'before/' + row['nativePath']).read_bytes() == row['before'] for row in rows)


def operate(client_root, action='verify'):
    require(action in ('verify', 'apply', 'restore'), 'Unknown catalog action')
    client = resolve_client(client_root)
    manifest = manifest_data()
    baseline(client, manifest)
    rows = preflight(client, manifest)
    if action == 'verify':
        return report(client, manifest, rows, action)
    io.check_stopped()
    folder = secure_folder(client)
    with BASE.COLOR.operation_lock(folder):
        baseline(client, manifest)
        rows = preflight(client, manifest)
        protected = {item['nativePath']: item['sha256'] for item in manifest['requiredCompositeBaseline']}
        protected['Client.exe'] = digest(child(client, 'Client.exe').read_bytes())
        # Freeze public contracts too: edits cannot be redefined during apply.
        public = {MANIFEST: MANIFEST.read_bytes(), PROOF: PROOF.read_bytes()}
        def unchanged():
            guard(client, protected)
            require(all(path.read_bytes() == raw for path, raw in public.items()), 'Public plan changed during transaction')
        unchanged()
        receipt_path = child(folder, 'receipt.json')
        if receipt_path.exists():
            previous = json.loads(receipt_path.read_bytes())
            require(previous['clientRoot'] == str(client) and previous['clientRootAlias'] == BRAND.client_alias(client) and
                    previous['manifestSha256'] == digest(public[MANIFEST]) and previous['proofSha256'] == digest(public[PROOF]),
                    'Private receipt belongs to another client/plan')
        backed = backups_verified(folder, rows)
        for row in rows:
            backup = child(folder, 'before/' + row['nativePath'])
            if backup.exists():
                require(backup.read_bytes() == row['before'], 'Private catalog backup differs')
        if action == 'apply' and all(row['state'] == 'after' for row in rows) and not backed:
            unchanged()
            return report(client, manifest, rows, action)
        if action == 'restore':
            require(receipt_path.is_file() and backed, 'Verified private backup and receipt required for restore')
        for row in rows:
            require(child(folder, 'before/' + row['nativePath']).exists() or action == 'apply' and row['raw'] == row['before'],
                    'Patched catalog without backup prevents transaction')
        for row in rows:
            backup = child(folder, 'before/' + row['nativePath'])
            if not backup.exists():
                unchanged()
                require(child(client, row['nativePath']).read_bytes() == row['raw'], 'Catalog changed before backup')
                backup.parent.mkdir(parents=True, exist_ok=True)
                io.atomic_write(backup, row['raw'])
                require(backup.read_bytes() == row['before'], 'Catalog backup readback differs')
        require(backups_verified(folder, rows), 'Catalog backups incomplete')
        desired = 'after' if action == 'apply' else 'before'
        pending = [row for row in rows if row['raw'] != row[desired]]
        if not pending:
            unchanged()
            return report(client, manifest, rows, action, backed_up=True)
        receipt = {'schemaVersion': 1, 'id': ID, 'clientRoot': str(client), 'clientRootAlias': BRAND.client_alias(client),
                   'manifestSha256': digest(public[MANIFEST]), 'proofSha256': digest(public[PROOF]),
                   'action': action, 'status': 'prepared', 'protectedBaseline': protected,
                   'files': [{'nativePath': row['nativePath'], 'beforeSha256': digest(row['before']),
                              'afterSha256': digest(row['after']), 'transactionPreimageSha256': digest(row['raw'])} for row in rows]}
        io.write_json(receipt_path, receipt)
        attempts = []
        try:
            for row in pending:
                io.check_stopped()
                unchanged()
                # Check every catalog: a concurrent edit to the later target is
                # detected before another own write, not merely at the very end.
                for peer in rows:
                    expected = peer[desired] if peer in attempts else peer['raw']
                    require(child(client, peer['nativePath']).read_bytes() == expected,
                            'Catalog preimage changed before atomic replacement')
                target = child(client, row['nativePath'])
                attempts.append(row)  # helper may raise after successful replace
                io.atomic_write(target, row[desired])
                require(target.read_bytes() == row[desired], 'Catalog atomic write readback differs')
                unchanged()
            final = preflight(client, manifest)
            require(all(row['raw'] == row[desired] for row in final), 'Catalog final readback differs')
            unchanged()
            receipt['status'] = 'applied' if action == 'apply' else 'restored'
            io.write_json(receipt_path, receipt)
        except BaseException:
            errors = []
            for row in reversed(attempts):
                try:
                    target = child(client, row['nativePath'])
                    if target.read_bytes() == row[desired]:
                        io.atomic_write(target, row['raw'])
                        require(target.read_bytes() == row['raw'], 'Catalog rollback readback differs')
                except (OSError, ValueError) as error:
                    errors.append(str(error))
            if errors:
                raise RuntimeError('Catalog transaction rollback requires inspection: ' + ';'.join(errors))
            raise
        return report(client, manifest, final, action, len(pending), True)


def self_test():
    """Exact-source private fixtures; original programs never run."""
    # Build canonical pairs before denying all archive access in runtime tests.
    pairs = source_pairs()
    source_text = text_source_pairs()
    upstream = {name: BASE.pinned_pair(name)[1] for name in BASE.MODULES}
    parent = PRIVATE / 'fixtures'
    parent.mkdir(parents=True, exist_ok=True)
    passed = []
    with tempfile.TemporaryDirectory(dir=parent) as temp:
        folder = Path(temp).resolve()
        require(folder.is_relative_to((ROOT / '.artifacts').resolve()), 'Fixture outside ignored private root')
        def fixture(label, state='before'):
            client = folder / label
            client.mkdir()
            (client / 'Client.exe').write_bytes(b'Own inert fixture marker. Never executable; never executed.')
            for name, raw in upstream.items():
                path = client / f'res/uiRes/{name}.pyc'
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(raw)
            for name, pair in pairs.items():
                path = client / f'object/{name}.pyc'
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(pair[0 if state == 'before' else 1])
            for name, pair in source_text.items():
                path = client / f'object/{name}.py'
                path.write_bytes(pair[0 if state == 'before' else 1])
            return client
        def assert_state(client, state):
            for name, pair in pairs.items():
                require((client / f'object/{name}.pyc').read_bytes() == pair[0 if state == 'before' else 1], 'Fixture state differs')
            for name, pair in source_text.items():
                require((client / f'object/{name}.py').read_bytes() == pair[0 if state == 'before' else 1], 'Fixture source state differs')
            for name, raw in upstream.items():
                require((client / f'res/uiRes/{name}.pyc').read_bytes() == raw, 'Fixture upstream changed')
        def raises(call, token=None):
            try:
                call()
            except (ValueError, OSError) as error:
                require(token is None or token.lower() in str(error).lower(), 'Unexpected rejection: ' + str(error))
            else:
                raise ValueError('Expected fixture rejection absent')
        with patch.dict(globals(), {'BACKUP_ROOT': folder / 'backup'}), patch.object(io, 'check_stopped'), \
             patch('zipfile.ZipFile', side_effect=AssertionError('Runtime must not read source archive')):
            client = fixture('roundtrip')
            before_files = {p: p.read_bytes() for p in client.rglob('*') if p.is_file()}
            require(operate(client)['state'] == 'before' and not BACKUP_ROOT.exists(), 'Default verify wrote backup')
            require(all(p.read_bytes() == raw for p, raw in before_files.items()), 'Default verify wrote client')
            for action, state, count in [('apply', 'after', 4), ('apply', 'after', 0), ('restore', 'before', 4), ('restore', 'before', 0)]:
                result = operate(client, action)
                require(result['state'] == state and result['changedFileCount'] == count and result['backupVerified'], 'Roundtrip receipt differs')
                assert_state(client, state)
            passed += ['default-verify-readonly', 'exact-source-apply-repeat-restore-repeat', 'runtime-no-archive-access', 'upstream-brand-color-preserved']
            # Unknown last source must stop before creating its backup directory.
            client = fixture('unknown')
            target = client / 'object/commodityCFG.pyc'
            target.write_bytes(b'Own competing unknown bytes')
            raises(lambda: operate(client, 'apply'), 'differs')
            require(not (BACKUP_ROOT / BRAND.client_alias(client)).exists(), 'Unknown source created backups')
            passed.append('unknown-source-rejected-before-backup')
            client = fixture('unknown-last-source')
            (client / 'object/commodityCFG.py').write_bytes(b'Own unknown source text')
            raises(lambda: operate(client, 'apply'), 'differs')
            require(not (BACKUP_ROOT / BRAND.client_alias(client)).exists(), 'Unknown fourth source created backups')
            passed.append('unknown-fourth-source-rejected-before-any-backup')
            client = fixture('unbacked', 'after')
            result = operate(client, 'apply')
            require(not result['backupVerified'] and result['changedFileCount'] == 0, 'Fake backup claimed')
            raises(lambda: operate(client, 'restore'), 'backup')
            assert_state(client, 'after')
            passed.append('known-after-without-backup-never-fabricated')
            client = fixture('mixed')
            (client / 'object/commodityCFG.pyc').write_bytes(pairs['commodityCFG'][1])
            raises(lambda: operate(client, 'apply'), 'without backup')
            require(not (BACKUP_ROOT / BRAND.client_alias(client) / 'before').exists(), 'Mixed state created partial backup')
            passed.append('mixed-unbacked-after-rejected')
            client = fixture('missing-baseline')
            (client / 'res/uiRes/uiMain.pyc').write_bytes(b'Own wrong baseline')
            raises(lambda: operate(client, 'apply'))
            require(not (BACKUP_ROOT / BRAND.client_alias(client)).exists(), 'Wrong upstream created backup')
            passed.append('wrong-composite-baseline-rejected')
            for mode in ('late-write-fail', 'fourth-write-fail', 'competing-later-target', 'external-attempted-target',
                         'protected-upstream-change', 'protected-executable-change', 'final-receipt-fail'):
                client = fixture(mode)
                first, second = client / 'object/itemCFG.pyc', client / 'object/commodityCFG.pyc'
                atomic, write_json = io.atomic_write, io.write_json
                external = b'Own external edit: preserve, never rollback over it'
                def intercepted(path, data):
                    atomic(path, data)
                    if mode == 'late-write-fail' and path == second and data == pairs['commodityCFG'][1]:
                        raise OSError('Injected late replacement failure')
                    if mode == 'fourth-write-fail' and path == client / 'object/commodityCFG.py' and data == source_text['commodityCFG'][1]:
                        raise OSError('Injected fourth replacement failure')
                    if path == first and data == pairs['itemCFG'][1]:
                        if mode == 'competing-later-target':
                            second.write_bytes(external)
                        elif mode == 'external-attempted-target':
                            first.write_bytes(external)
                            raise OSError('Injected competing writer after replace')
                        elif mode == 'protected-upstream-change':
                            (client / 'res/uiRes/uiMain.pyc').write_bytes(external)
                        elif mode == 'protected-executable-change':
                            (client / 'Client.exe').write_bytes(external)
                def receipt_failure(path, value):
                    if mode == 'final-receipt-fail' and value.get('status') == 'applied':
                        raise OSError('Injected final receipt failure')
                    write_json(path, value)
                with patch.object(io, 'atomic_write', side_effect=intercepted), patch.object(io, 'write_json', side_effect=receipt_failure):
                    raises(lambda: operate(client, 'apply'))
                require(first.read_bytes() == (external if mode == 'external-attempted-target' else pairs['itemCFG'][0]), 'First rollback overwrote competing bytes')
                require(second.read_bytes() == (external if mode == 'competing-later-target' else pairs['commodityCFG'][0]), 'Second rollback overwrote competing bytes')
                for source_name, pair in source_text.items():
                    require((client / f'object/{source_name}.py').read_bytes() == pair[0], 'Source rollback did not restore exact preimage')
                if mode == 'protected-upstream-change':
                    require((client / 'res/uiRes/uiMain.pyc').read_bytes() == external, 'Upstream external edit overwritten')
                if mode == 'protected-executable-change':
                    require((client / 'Client.exe').read_bytes() == external, 'External executable bytes overwritten')
                passed.append(mode)
            client = fixture('restore-failure')
            operate(client, 'apply')
            atomic = io.atomic_write
            def fail_restore(path, data):
                atomic(path, data)
                if path == client / 'object/commodityCFG.pyc' and data == pairs['commodityCFG'][0]:
                    raise OSError('Injected restore failure after replace')
            with patch.object(io, 'atomic_write', side_effect=fail_restore):
                raises(lambda: operate(client, 'restore'))
            assert_state(client, 'after')
            passed.append('restore-failure-rolls-back-to-transaction-after')
            client = fixture('lock')
            with BASE.COLOR.operation_lock(secure_folder(client)):
                raises(lambda: operate(client, 'apply'))
            assert_state(client, 'before')
            passed.append('operation-lock-rejects-concurrent-operation')
            for relative in ('../outside', '/outside', 'C:/outside', 'res\\bad', 'res//bad', './bad'):
                raises(lambda: child(client, relative))
            passed.append('path-traversal-rejected')
            original_lstat = Path.lstat
            def reparse_fixture(path, *args, **kwargs):
                info = original_lstat(path, *args, **kwargs)
                return SimpleNamespace(st_mode=info.st_mode, st_file_attributes=0x400) if path == client else info
            with patch.object(Path, 'lstat', reparse_fixture):
                raises(lambda: operate(client), 'Reparse')
            passed.append('reparse-selected-root-rejected')
            for fake_source in (b'import os\n', b'version = dangerous()\n', b'version = 848\nitemList = {1: function()}\n'):
                raises(lambda: LiteralSourceReader(fake_source).read())
            passed.append('nonliteral-source-calls-and-imports-rejected')
            client = fixture('backup-receipt')
            operate(client, 'apply')
            backup = BACKUP_ROOT / BRAND.client_alias(client) / 'before/object/itemCFG.pyc'
            backup.write_bytes(b'Own bad backup')
            raises(lambda: operate(client, 'restore'), 'backup')
            assert_state(client, 'after')
            passed.append('tampered-backup-rejected')
            backup.write_bytes(pairs['itemCFG'][0])
            receipt_path = BACKUP_ROOT / BRAND.client_alias(client) / 'receipt.json'
            value = json.loads(receipt_path.read_bytes())
            value['clientRoot'] = 'Own different fixture root'
            receipt_path.write_bytes(json_bytes(value))
            raises(lambda: operate(client, 'restore'), 'another client/plan')
            assert_state(client, 'after')
            passed.append('wrong-client-receipt-rejected')
    result = {'schemaVersion': 1, 'id': ID, 'fixtureScope': 'Private exact-source data copies with own nonexecuted Client.exe marker',
              'checksPassed': passed, 'checkCount': len(passed), 'actualClientReadOrMutated': False,
              'originalProgramExecuted': False, 'originalPycImportedOrExecuted': False,
              'onlyMockedRuntimeBoundary': 'Own stopped-process check; data parsing/proofs and transaction filesystem I/O are real',
              'planSha256': digest(MANIFEST.read_bytes()), 'proofSha256': digest(PROOF.read_bytes())}
    save(HERE / 'fixture-proof.json', json_bytes(result))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument('--build', action='store_true')
    modes.add_argument('--check', action='store_true')
    modes.add_argument('--self-test', action='store_true')
    parser.add_argument('--client-root', type=Path)
    action = parser.add_mutually_exclusive_group()
    action.add_argument('--apply', action='store_true')
    action.add_argument('--restore', action='store_true')
    args = parser.parse_args()
    if args.build or args.check:
        require(args.client_root is None and not args.apply and not args.restore, 'Build/check must not have client arguments')
        result = build(args.check)
    elif args.self_test:
        require(args.client_root is None and not args.apply and not args.restore, 'Self-test never accepts a real client')
        result = self_test()
    else:
        require(args.client_root is not None, 'Use --build/--check/--self-test or --client-root')
        result = operate(args.client_root, 'apply' if args.apply else 'restore' if args.restore else 'verify')
    print(json.dumps(result, ensure_ascii=False))


if __name__ == '__main__':
    main()
