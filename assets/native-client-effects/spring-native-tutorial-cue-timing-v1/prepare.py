"""Verify visual cue timing and blast footprints in the three fixed tutorial replays."""

import argparse
from collections import Counter, defaultdict, deque
from hashlib import file_digest, sha256
from io import BytesIO
import json
from pathlib import Path
import runpy
from statistics import median
from struct import unpack, unpack_from
from zipfile import ZipFile

from PIL import Image, ImageDraw


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOURCE = 'https://github.com/kuuhaku1314/qqtang/blob/4b3a245fd985cabd4abd68ade6c282cc163d9edb/'
SUMMARY = HERE / 'timeline.json'
BOARD = HERE / 'tutorial-cue-review.png'
VISUAL_EVENTS = {
    0x0FA3: 'placed', 0x0FA4: 'burstEvents', 0x0FA5: 'actorHit', 0x0FA9: 'actorDefeated',
    0x0FAB: 'rescued', 0x0FB0: 'itemUsed', 0x0FB7: 'bunPickedUp', 0x0FB9: 'bunPutDown',
    0x0FBA: 'actorRevived', 0x10E0: 'avatarRecovered', 0x10E1: 'dispatchBomb', 0x139C: 'bombMove',
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def blast_rows(body, width, height):
    player, _, count = unpack_from('>HIB', body)
    require(player > 0 and 0 < count <= 64, 'Invalid burst header')
    cursor, bombs = 7, []
    for _ in range(count):
        owner, _, style, row, col, top, bottom, left, right = unpack_from('>HIBBBBBBB', body, cursor)
        cursor += 13
        require(owner and style and 0 <= top <= row <= bottom < height and 0 <= left <= col <= right < width,
                'A recorded blast cross exceeds the map bounds')
        bombs.append((owner, style, row, col, top, bottom, left, right))
    destroyed = []
    for id_format in ('H', 'I'):
        require(cursor < len(body) and body[cursor] <= 32, 'Missing or invalid destruction count')
        count = body[cursor]
        cursor += 1
        records = []
        for _ in range(count):
            identity, row, col = unpack_from(f'>{id_format}BB', body, cursor)
            require(identity and row < height and col < width, 'A destroyed object exceeds the map bounds')
            records.append([row, col])
            cursor += 4 if id_format == 'H' else 6
        destroyed.append(records)
    require(cursor == len(body), 'A burst has unclaimed wire bytes')
    return bombs, *destroyed


def collect(plain, replay, width, height):
    start = replay['sceneRecordsOffset']
    events = Counter()
    queued = defaultdict(deque)
    by_style = Counter()
    matched, no_place, bursts, map_destroyed, item_destroyed = [], 0, 0, 0, 0
    representative = None
    for event_index in range(replay['sceneRecordCount']):
        time, kind, length = unpack_from('<IHH', plain, start)
        body = plain[start+8:start+8+length]
        start += 20 + length
        if kind in VISUAL_EVENTS:
            events[VISUAL_EVENTS[kind]] += 1
        if kind == 0x0FA3:
            owner, _, style, row, col, _, _ = unpack('>HIIBBHB', body)
            require(owner > 0 and 0 < style <= 255 and row < height and col < width, 'Invalid placement location or style')
            queued[(owner, style, row, col)].append(time)
        if kind != 0x0FA4:
            continue
        bombs, map_cells, item_cells = blast_rows(body, width, height)
        map_destroyed += len(map_cells)
        item_destroyed += len(item_cells)
        bursts += len(bombs)
        ages = []
        for owner, style, row, col, *_ in bombs:
            by_style[style] += 1
            queue = queued.get((owner, style, row, col))
            if queue:
                age = time - queue.popleft()
                matched.append(age)
                ages.append(age)
            else:
                no_place += 1
                ages.append(None)
        if (representative is None or min(len(bombs), 5) + len(map_cells) > representative['samplingScore']):
            representative = {'eventIndex': event_index, 'clockMs': time,
                              'samplingScore': min(len(bombs), 5) + len(map_cells),
                              'mapDestructionCells': map_cells, 'itemDestructionCells': item_cells,
                              'bursts': [{'style': bomb[1], 'center': list(bomb[2:4]), 'extents': list(bomb[4:]),
                                          'elapsedSinceMatchedPlacementMs': age}
                                         for bomb, age in zip(bombs, ages, strict=True)]}
    require(start == len(plain) and representative and len(matched) + no_place == bursts,
            'Footprint validation did not account for the complete replay')
    return {'visualEventCounts': dict(events), 'explodedStyleCounts': {str(style): qty for style, qty in sorted(by_style.items())},
            'blastCenters': bursts, 'recordedDestroyedMapElements': map_destroyed, 'recordedDestroyedItems': item_destroyed,
            'matchedPlacementCount': len(matched), 'withoutMatchingPlacement': no_place,
            'placementsWithoutMatchingBurst': sum(map(len, queued.values())),
            'elapsedReplayMs': {'min': min(matched), 'median': median(matched), 'max': max(matched)} if matched else None,
            'sample': representative}


def source_export(client):
    script = ROOT / 'scripts/inspect-tutorial-qbv.py'
    qbv = runpy.run_path(str(script))
    mappings = qbv['inspect'](client)
    rows = []
    with ZipFile(qbv['ARCHIVE']) as archive:
        for mapping in mappings['rows']:
            name, binding = mapping['nativePath'], mapping['mapBinding']
            packed = archive.read(mapping['archiveMember'])
            source_map = json.loads((ROOT / binding['projectEvidence']).read_bytes())
            size = [source_map['header']['width'], source_map['header']['height']]
            plain = qbv['unpack'](packed, mapping['sourceSha256'])
            rows.append({'replay': name, 'sha256': mapping['sourceSha256'], 'nativeMap': binding['nativePath'],
                         'grid': size, 'durationMs': mapping['lastEventTimeMs'], **collect(plain, mapping, *size)})
    return {'schemaVersion': 1, 'fixedArchiveSha256': qbv['ARCHIVE_HASH'],
            'sources': [SOURCE + 'internal/game/qbv/format.go', SOURCE + 'internal/protocol/game/bomb_event.go',
                        SOURCE + 'internal/protocol/game/game_event.go'], 'rows': rows,
            'nativeRuntimeVerified': False, 'userVisualAccepted': False}


def preview(timeline):
    background, ink, grid = '#f0e6cd', '#243f34', '#d2bfa0'
    board = Image.new('RGB', (800, 766), background)
    draw = ImageDraw.Draw(board)
    draw.text((20, 15), 'LINGHU / NATIVE TUTORIAL EVENT REVIEW', fill=ink)
    draw.text((20, 33), 'Recorded blast footprints and cue timings', fill=ink)
    for index, row in enumerate(timeline['rows']):
        sample = row['sample']
        width, height = row['grid']
        step, x, y = 15, 21, 65 + index * 228
        draw.rectangle((x, y, x + width * step, y + height * step), fill='#e9d8b5')
        for col in range(width+1):
            draw.line((x + col*step, y, x + col*step, y + height*step), fill=grid)
        for line in range(height+1):
            draw.line((x, y + line*step, x + width*step, y + line*step), fill=grid)
        for blast in sample['bursts']:
            r, c = blast['center']
            top, bottom, left, right = blast['extents']
            x0, y0 = x + c*step + step//2, y + r*step + step//2
            color = {1: '#cf643e', 2: '#56858d', 24: '#70724e'}.get(blast['style'], ink)
            draw.line((x+left*step+7, y0, x+right*step+7, y0), fill=color, width=3)
            draw.line((x0, y+top*step+7, x0, y+bottom*step+7), fill=color, width=3)
            draw.ellipse((x0-4, y0-4, x0+4, y0+4), fill=color, outline=ink)
        for r, c in sample['mapDestructionCells']:
            bx, by = x + c*step + 2, y + r*step + 2
            draw.rectangle((bx, by, bx+4, by+4), fill='#815137')
        text_x = 276
        lines = (f"{row['replay']}    {row['nativeMap']}", f"Recorded sample at {sample['clockMs']} ms",
                 f"Burst centers {row['blastCenters']}    Map elements removed {row['recordedDestroyedMapElements']}",
                 f"Equal owner, style and cell placements {row['matchedPlacementCount']}",
                 f"Burst centers without matching placement {row['withoutMatchingPlacement']}")
        for i, line in enumerate(lines):
            draw.text((text_x, y + i*23 + 5), line, fill=ink)
        ages = row['elapsedReplayMs']
        if ages:
            draw.text((text_x, y+124), f"Matched replay deltas {ages['min']} / {ages['median']} / {ages['max']} ms", fill=ink)
        draw.text((text_x, y+147), 'Color indicates style. Squares mark destroyed map elements.', fill='#6f5941')
    buffer = BytesIO()
    board.save(buffer, 'PNG', optimize=True)
    return buffer.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--verify-source', action='store_true')
    parser.add_argument('--verify-client', type=Path)
    args = parser.parse_args()
    source = source_export(args.verify_client) if not args.check or args.verify_source or args.verify_client else None
    if args.check:
        frozen = json.loads(SUMMARY.read_bytes())
        require(source is None or frozen == source, 'Pinned replay result differs from the frozen timeline')
    else:
        SUMMARY.write_bytes((json.dumps(source, indent=2) + '\n').encode('utf-8'))
        frozen = json.loads(SUMMARY.read_bytes())
    picture = preview(frozen)
    if args.check:
        require(picture == BOARD.read_bytes(), 'Tutorial cue graphic differs from the frozen evidence')
    else:
        BOARD.write_bytes(picture)
    print(f"{len(frozen['rows'])} pinned tutorials, {sum(r['blastCenters'] for r in frozen['rows'])} blast footprints, {sha256(picture).hexdigest()[:12]}")


if __name__ == '__main__':
    main()
