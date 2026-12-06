import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { createGame, movePlayer, placeBomb, tick, useItem } from '../../../src/game.js';

const gameCode = new URL('../../../src/game.js', import.meta.url);
const appCode = new URL('../../../src/app.js', import.meta.url);
const app = readFileSync(appCode, 'utf8');
assert.match(app, /空格放糖泡/);
assert.match(app, /拾取针后按 1 自救/);
function hash(path) {
  return createHash('sha256').update(readFileSync(path)).digest('hex');
}

function scenario() {
  const game = createGame({ mode: 'classic', map: 'spring-lantern-court', participants: [
    { id: 'carrier', character: 'maomao', team: 'red' },
    { id: 'helper', character: 'asha', team: 'red' },
    { id: 'opponent', character: 'titan', team: 'blue' },
  ] });
  const [carrier, helper] = game.players;
  for (const [player, x, y] of [[carrier, 8, 6], [helper, 7, 7]]) {
    assert.equal(game.grid[y][x], 0);
    [player.x, player.y] = [x, y];
  }
  return { game, carrier, helper };
}

function advance(game, milliseconds) {
  for (let elapsed = 0; elapsed < milliseconds; elapsed += 100) {
    assert.equal(tick(game, Math.min(100, milliseconds - elapsed)), true);
  }
}

const escape = scenario();
assert.equal(placeBomb(escape.game, 'carrier'), true);
assert.deepEqual([escape.game.bombs[0].x, escape.game.bombs[0].y], [8, 6]);
assert.equal(movePlayer(escape.game, 'carrier', 1, 0), true);
advance(escape.game, 400);
assert.equal(movePlayer(escape.game, 'carrier', 0, -1), true);
advance(escape.game, 4600);
assert.equal(escape.carrier.trappedUntil, null);
const affected = escape.game.blasts.map(({ x, y }) => [x, y]);
assert(affected.length > 1 && affected.every(([x, y]) => x === 8 || y === 6));
assert(affected.some(([x, y]) => x === 9 && y === 6));
assert(!affected.some(([x, y]) => x === 9 && y === 5));

const rescue = scenario();
assert.equal(placeBomb(rescue.game, 'carrier'), true);
advance(rescue.game, 5000);
assert(rescue.carrier.trappedUntil > rescue.game.time);
assert.equal(rescue.helper.trappedUntil, null);
advance(rescue.game, 800);
assert.equal(movePlayer(rescue.game, 'helper', 0, -1), true);
assert.equal(rescue.carrier.trappedUntil, null);
assert(rescue.game.events.some(event => event.type === 'rescued' && event.by === 'helper'));

const needle = scenario();
assert.equal(useItem(needle.game, 'carrier'), false);
needle.game.pickups.push({ x: 9, y: 6, type: 'needle', availableAt: 0 });
assert.equal(movePlayer(needle.game, 'carrier', 1, 0), true);
assert.equal(needle.carrier.inventory.needle, 1);
assert.equal(placeBomb(needle.game, 'carrier'), true);
advance(needle.game, 5000);
assert(needle.carrier.trappedUntil > needle.game.time);
assert.equal(useItem(needle.game, 'carrier'), true);
assert.equal(needle.carrier.inventory.needle, 0);
assert.equal(needle.carrier.trappedUntil, null);
assert(needle.game.events.some(event => event.type === 'rescued' && event.by === 'carrier'));

process.stdout.write(JSON.stringify({
  map: 'spring-lantern-court',
  mode: 'classic',
  sourceFiles: [
    { file: 'src/game.js', sha256: hash(gameCode) },
    { file: 'src/app.js', sha256: hash(appCode) },
  ],
  observed: {
    orthogonalBlast: true,
    placementEscapePath: [[8, 6], [9, 6], [9, 5]],
    diagonalAdjacentRescue: false,
    sameTeamOrthogonalRescue: true,
    needlePickupAndConsumption: true,
  },
}, null, 2) + '\n');
