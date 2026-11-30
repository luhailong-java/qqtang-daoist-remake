import test from 'node:test';
import assert from 'node:assert/strict';
import {copyFile, mkdir, mkdtemp, rm, writeFile} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import {createGame, movePlayer, SPRING_LANTERN_COURT, tick} from '../src/game.js';

test('the authored courtyard keeps the plaza and ring open with playable starts in each mode', () => {
  const {id:map,playableModes,width,height} = SPRING_LANTERN_COURT;
  const participants = Array.from({length:8}, (_, index) => ({
    id:String(index), character:'maomao', team:index < 4 ? 'red' : 'blue',
  }));
  const board = createGame({map, participants});
  const perimeter = [
    ...board.grid[2].slice(2, -2),
    ...board.grid[height - 3].slice(2, -2),
    ...board.grid.slice(3, -3).flatMap(row => [row[2], row[width - 3]]),
  ];
  assert.ok(perimeter.every(cell => cell === 0));
  assert.ok(board.grid.slice(4, 9).every(row => row.slice(6, 11).every(cell => cell === 0)));
  assert.ok(board.grid.every(row => row.length === width));
  assert.equal(board.grid.length, height);
  assert.deepEqual(board.grid, createGame({map, seed:88}).grid);
  assert.notDeepEqual(board.grid, createGame({map:'courtyard'}).grid);
  assert.deepEqual(board.grid, board.grid.map(row => [...row].reverse()).reverse());

  const visited = new Set(['8,6']);
  const frontier = [[8,6]];
  for (let index = 0; index < frontier.length; index++) {
    const [x,y] = frontier[index];
    for (const [nextX,nextY] of [[x-1,y],[x+1,y],[x,y-1],[x,y+1]]) {
      const key = `${nextX},${nextY}`;
      if (board.grid[nextY]?.[nextX] === 0 && !visited.has(key)) {
        visited.add(key);
        frontier.push([nextX,nextY]);
      }
    }
  }
  assert.equal(visited.size, board.grid.flat().filter(value => value === 0).length);

  for (const mode of playableModes) {
    const game = createGame({map, mode, participants, duration:1});
    assert.deepEqual(game.grid, board.grid, mode);
    assert.equal(new Set(game.players.map(player => `${player.x},${player.y}`)).size, 8, mode);
    for (const point of [...game.players, ...Object.values(game.objectives), ...game.monsters]) {
      assert.equal(game.grid[point.y][point.x], 0, mode);
    }
    for (let time = 0; time < 10; time++) tick(game, 100);
    assert.equal(game.status, 'finished', mode);
  }
  const push = createGame({map, mode:'push', participants:[participants[0], participants[4]]});
  assert.equal(movePlayer(push, '0', 1, 0), true);
  for (let time = 0; time < 3; time++) tick(push, 100);
  assert.equal(movePlayer(push, '0', 0, 1), true);
  assert.equal(push.grid[5][3], 2);
});

test('independent server starts without source data and serves only its allowlisted files and draft map', async t => {
  const root = await mkdtemp(path.join(tmpdir(), 'linghu-independent-'));
  t.after(() => rm(root, {recursive: true, force: true}));
  const modules = [
    'server/app.mjs',
    'server/independent-map-catalog.mjs',
    'src/game.js',
    'src/original-maps.js',
    'src/classic-character-identity.js',
  ];
  const fixtureFiles = {
    'index.html': '<title>春灯道场</title>',
    'package.json': '{"type":"module"}',
    'assets/published.png': 'published',
    'assets/unlisted.png': 'unlisted',
    'assets/native-client-ui/reference.png': 'native reference',
    'references/screenshot.png': 'third-party reference',
    'docs/notes.md': 'development notes',
    'art.html': 'development gallery',
  };
  const parentFolders = new Set([...modules, ...Object.keys(fixtureFiles)].map(file => path.dirname(file)));
  await Promise.all([...parentFolders].map(folder => mkdir(path.join(root, folder), {recursive: true})));
  await Promise.all([
    ...modules.map(file => copyFile(new URL('../' + file, import.meta.url), path.join(root, file))),
    ...Object.entries(fixtureFiles).map(([file, content]) => writeFile(path.join(root, file), content)),
  ]);

  const {createAppServer} = await import(pathToFileURL(path.join(root, 'server/app.mjs')).href);
  const app = createAppServer({independent:true, port:0});
  t.after(() => app.close());
  await assert.rejects(app.start(), {code:'ENOENT'});

  const manifest = {
    files: [...modules, ...Object.keys(fixtureFiles).filter(file => file !== 'assets/unlisted.png')],
  };
  await writeFile(path.join(root, 'release-file-list.json'), JSON.stringify(manifest));
  const {port} = await app.start();
  const base = `http://127.0.0.1:${port}`;
  const get = file => fetch(base + file);
  const post = (route, body, token) => fetch(base + route, {
    method: 'POST',
    headers: {'content-type':'application/json', ...(token && {authorization:`Bearer ${token}`})},
    body: JSON.stringify(body),
  });

  assert.equal(await (await get('/')).text(), fixtureFiles['index.html']);
  assert.equal(await (await get('/assets/published.png')).text(), 'published');
  for (const route of ['/assets/unlisted.png', '/assets/native-client-ui/reference.png',
    '/references/screenshot.png', '/docs/notes.md', '/art.html', '/server/app.mjs',
    '/package.json', '/release-file-list.json', '/api/maps/source-201']) {
    assert.equal((await get(route)).status, 404, route);
  }

  const directory = await (await get('/api/maps')).json();
  assert.equal(directory.independent, true);
  assert.equal(directory.defaultMap, SPRING_LANTERN_COURT.id);
  assert.deepEqual(directory.maps, []);
  assert.deepEqual(directory.draftMaps, [SPRING_LANTERN_COURT]);
  assert.equal((await get('/api/maps/courtyard')).status, 404);
  const detail = await (await get('/api/maps/' + directory.defaultMap)).json();
  assert.equal(detail.map.name, '春灯道场');
  assert.equal(Object.hasOwn(detail, 'sourceMap'), false);

  const session = await (await post('/api/session', {name:'春灯旅客'})).json();
  const rejected = await post('/api/rooms', {name:'旧地图请求',map:'source-201'}, session.token);
  assert.equal(rejected.status, 400);
  assert.equal((await rejected.json()).code, 'UNKNOWN_MAP');
  const room = await (await post('/api/rooms', {name:'独立练习房',bots:1}, session.token)).json();
  assert.equal(room.currentRoom.map, directory.defaultMap);
  assert.equal(room.mapDirectory.defaultMap, directory.defaultMap);
  assert.equal(room.mapDirectory.sourceMapCount, 0);
  assert.ok(room.rooms.every(room => room.map === directory.defaultMap));
  const roomId = room.currentRoom.id;
  const getListing = state => state.rooms.find(candidate => candidate.id === roomId);
  const availableBeforeLock = room.currentRoom.maxSeats - 2;
  assert.equal(getListing(room).availableSeats, availableBeforeLock);
  const lock = await post('/api/action', {action:'seat', seat:room.currentRoom.maxSeats - 1, locked:true}, session.token);
  assert.equal(lock.status, 200);
  assert.equal(getListing(await lock.json()).availableSeats, availableBeforeLock - 1);

  const start = await post('/api/action', {action:'start'}, session.token);
  assert.equal(start.status, 200);
  const {currentRoom:{game}} = await start.json();
  assert.equal(game.mapKind, 'draft-map');
  assert.equal(game.grid.length, detail.map.height);
  assert.equal(game.grid[0].length, detail.map.width);
  assert.deepEqual(game.grid, createGame({map:directory.defaultMap}).grid);
  assert.equal(Object.hasOwn(game, 'sourceMap'), false);
});
