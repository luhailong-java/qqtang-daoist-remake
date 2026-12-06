import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import test from 'node:test';
import {createGame, SPRING_LANTERN_COURT, tick} from '../src/game.js';
import {
  SPRING_BATTLE_EFFECT_MANIFESTS, battleEffectClips, createSpringBattleEffects,
} from '../src/spring-battle-effects.js';

const source = path => readFile(new URL('../' + path, import.meta.url));
const manifests = new Map(await Promise.all(Object.entries(SPRING_BATTLE_EFFECT_MANIFESTS)
  .map(async ([group, path]) => {
    const manifest = JSON.parse(await source(path));
    return [path, {schemaVersion: 1, clips: battleEffectClips(group, manifest)}];
  })));
const frames = new Map([...manifests.values()].flatMap(manifest =>
  manifest.clips.flatMap(({frames}) => frames.map(frame => [frame.file, frame]))));
const release = JSON.parse(await source('release-file-list.json')).files;

async function runtime() {
  const art = createSpringBattleEffects({
    fetchImpl: async path => ({ok: true, json: async () => manifests.get(path.slice(2))}),
    createImage: () => ({
      async decode() {
        const file = this.src.slice(2);
        const bytes = await source(file);
        [this.naturalWidth, this.naturalHeight] = [bytes.readUInt32BE(16), bytes.readUInt32BE(20)];
        assert.deepEqual([this.naturalWidth, this.naturalHeight], frames.get(file).size);
      },
    }),
  });
  const results = await art.load();
  assert.deepEqual(results.filter(result => result.status === 'rejected'), []);
  return art;
}

function recorder() {
  const draws = [];
  const ctx = {
    globalAlpha: 1, save() {}, restore() {},
    drawImage(image, ...bounds) { draws.push({file: image.src.slice(2), bounds}); },
  };
  return {draws, ctx};
}

test('the exact battle art used by the timelines is included in the independent release', () => {
  for (const file of [...manifests.keys(), ...frames.keys()]) assert.ok(release.includes(file), file);
});

test('hazards follow the game clock and remain visible across their full active lifetime', async () => {
  const art = await runtime();
  const {ctx, draws} = recorder();
  const court = {events: [], time: 0};
  const fire = {x: 3, y: 4, type: 'fire', expiresAt: 850};
  const blast = {x: 4, y: 4, expiresAt: 700};
  assert.ok(art.forBoard(court).hazard(ctx, fire));
  assert.ok(art.forBoard({...court, time: 110}).hazard(ctx, fire));
  assert.ok(art.forBoard({...court, time: 849}).hazard(ctx, fire));
  assert.ok(!art.forBoard({...court, time: 850}).hazard(ctx, fire));
  assert.ok(art.forBoard({...court, time: 579}).hazard(ctx, blast));
  assert.ok(art.forBoard({...court, time: 699}).hazard(ctx, blast));
  assert.ok(!art.forBoard({...court, time: 700}).hazard(ctx, blast));
  assert.ok(art.forBoard(court, true).hazard(ctx, fire));
  assert.deepEqual(draws.map(({file}) => file.split('/').at(-1)),
    ['01-lit.png','02-rise.png','04-cooling.png','03-disperse.png','04-embers.png','03-active.png']);
  assert.deepEqual(draws[0].bounds, [192, 256, 64, 64]);
});

test('kick follows a rolling bubble while crate trails leave the destination clear', async () => {
  const art = await runtime();
  const {ctx, draws} = recorder();
  const board = art.forBoard({time: 500, events: [
    {type: 'box-shot', time: 350, from: {x: 2, y: 2}, to: {x: 4, y: 2}},
    {type: 'box-shot', time: 350, from: {x: 5, y: 2}, to: {x: 5, y: 2}},
    {type: 'bubble-kicked', time: 470, bombId: 'bubble-1', dx: 0, dy: -1},
  ]});
  board.ground(ctx);
  board.behindBubble(ctx, {id: 'bubble-1', x: 7, y: 4, dx: 0, dy: 0});
  board.behindBubble(ctx, {id: 'bubble-1', x: 7, y: 3, dx: 0, dy: -1});
  assert.deepEqual(draws.map(({file}) => file.split('/').at(-1)), ['trail-east.png','trail-east.png','kick-n.png']);
  assert.deepEqual(draws.map(({bounds}) => bounds), [[128,128,64,64],[192,128,64,64],[432,176,96,96]]);
});

test('the live rules emit shield feedback only when an active shield absorbs a hit', async () => {
  const game = createGame({mode: 'push', map: SPRING_LANTERN_COURT.id, seed: 7, participants: [
    {id: 'a', character: 'daoist-child', team: 'red'},
    {id: 'b', character: 'lotus-healer', team: 'blue'},
  ]});
  const [player] = game.players;
  const health = player.hp;
  player.shield = true;
  game.blasts.push({x: player.x, y: player.y, expiresAt: 700});
  tick(game, 50);
  const art = await runtime();
  const {ctx, draws} = recorder();
  assert.equal(player.hp, health);
  assert.equal(player.shield, false);
  assert.deepEqual(game.events.filter(({type}) => type === 'shield-broken').map(({playerId}) => playerId), [player.id]);
  assert.ok(art.forBoard(game).shield(ctx, player, 32, 64));
  tick(game, 50);
  assert.equal(game.events.filter(({type}) => type === 'shield-broken').length, 1);
  assert.ok(draws[0].file.endsWith('/spring-jade-shield-break-v1/01-impact.png'));
});
