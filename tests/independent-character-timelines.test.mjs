import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import test from 'node:test';
import {
  INDEPENDENT_BATTLE_TIMELINE_MANIFEST,
  drawIndependentTimelinePose,
  independentActorTimelineEvents,
  independentBattleTimelines,
  independentEliminationDelay,
  loadIndependentBattleTimelines,
} from '../src/character-motion.js';

const source = JSON.parse(await readFile(new URL('../' + INDEPENDENT_BATTLE_TIMELINE_MANIFEST, import.meta.url), 'utf8'));

test('independent character manifest selects every starter direction and rejects broken timings', () => {
  const projected = independentBattleTimelines(source);
  assert.deepEqual(projected.groundAnchorTopLeftPx, [128, 224]);
  assert.equal(projected.clips.length, 64);
  assert.equal(projected.clips.flatMap(clip => clip.frames).length, 208);
  assert.equal(new Set(projected.clips.flatMap(clip => clip.frames.map(frame => frame.file))).size, 160);
  assert.deepEqual(new Set(projected.clips.map(clip => clip.identity)), new Set(['guan-yu', 'lin-chong', 'sun-wukong', 'zhao-yun']));
  assert.deepEqual(independentBattleTimelines(projected), projected);

  const broken = structuredClone(projected);
  broken.clips[0].frames[1].startMs++;
  assert.throws(() => independentBattleTimelines(broken), /Invalid independent character timeline frame/);
});

test('character renderer follows authored run, placement, recovery, and elimination timing', async t => {
  const originalImage = globalThis.Image;
  globalThis.Image = class {
    naturalWidth = 256;
    decode() { return Promise.resolve(); }
  };
  t.after(() => { globalThis.Image = originalImage; });
  t.mock.method(globalThis, 'fetch', async path => {
    assert.equal(path, './' + INDEPENDENT_BATTLE_TIMELINE_MANIFEST);
    return {ok: true, json: async () => source};
  });

  await loadIndependentBattleTimelines();
  const calls = [];
  const canvas = {drawImage:(image, ...rect) => calls.push([image.src, rect])};
  const clipFor = action => source.clips.find(clip => clip.identity === 'guan-yu' && clip.direction === 'E' && clip.action === action);
  const draw = (action, at, options) => drawIndependentTimelinePose(canvas, 'maomao', {dx:1,dy:0}, 300, 400, 128, action, at, options);
  function assertStep(action, at, expectedIndex, options) {
    assert.equal(draw(action, at, options), true);
    assert.deepEqual(calls.pop(), [clipFor(action).frames[expectedIndex].file, [236, 288, 128, 128]]);
  }
  for(const [time,index] of [[0,0],[119,0],[120,1],[200,2],[320,3],[399,3],[400,0]]) {
    assertStep('run',time,index);
  }
  for(const [time,index] of [[0,0],[99,0],[100,1],[259,1],[260,2],[419,2]]) {
    assertStep('bubble-place',time,index);
  }
  assert.equal(draw('bubble-place',420), false);
  assert.equal(draw('bubble-place',-1), false);
  for(const [time,index] of [[0,0],[139,0],[140,1],[259,1],[260,2],[519,2]]) {
    assertStep('hurt-recovery',time,index);
  }
  assertStep('hurt-recovery',260,0,{still:0});
  assert.equal(draw('hurt-recovery',520), false);
  for(const [time,index] of [[0,0],[249,0],[250,1],[409,1],[410,2],[729,2]]) {
    assertStep('elimination',time,index);
  }
  assertStep('elimination',0,2,{still:2});
  assert.equal(draw('elimination',730,{still:2}), false);
  assert.equal(drawIndependentTimelinePose(canvas, 'zhuge-liang', 'E', 300, 400, 128, 'run', 120), false);
  assert.equal(calls.length, 0);

  const eliminated={type:'eliminated',playerId:'p',time:1000,dx:1,dy:0};
  const game={time:1120,players:[{id:'p',alive:false,character:'maomao',facing:'N'}],events:[eliminated]};
  assert.equal(independentEliminationDelay(game),610);
  assert.equal(independentEliminationDelay({...game,time:1730}),0);
  assert.equal(independentEliminationDelay({...game,players:[{...game.players[0],alive:true}]}),0);
});

test('directional events use accepted life changes and clear when a player respawns', () => {
  const damage={type:'damage',playerId:'p',time:1000,hp:1,x:2,y:5,dx:0,dy:-1};
  const lethal={...damage,time:1100,hp:0};
  const eliminated={type:'eliminated',playerId:'p',time:1100,x:2,y:5,dx:1,dy:0};
  const respawn={type:'respawn',playerId:'p',time:2000};
  assert.equal(independentActorTimelineEvents([damage]).get('p'),damage);
  assert.equal(independentActorTimelineEvents([lethal]).has('p'),false);
  assert.equal(independentActorTimelineEvents([damage,lethal,eliminated]).get('p'),eliminated);
  assert.equal(independentActorTimelineEvents([damage,eliminated,respawn]).has('p'),false);
});
