import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import test from 'node:test';
import {
  INDEPENDENT_BATTLE_TIMELINE_MANIFEST,
  drawIndependentTimelinePose,
  independentBattleTimelines,
  loadIndependentBattleTimelines,
} from '../src/character-motion.js';

const source = JSON.parse(await readFile(new URL('../' + INDEPENDENT_BATTLE_TIMELINE_MANIFEST, import.meta.url), 'utf8'));

test('independent character manifest selects every starter direction and rejects broken timings', () => {
  const projected = independentBattleTimelines(source);
  assert.deepEqual(projected.groundAnchorTopLeftPx, [128, 224]);
  assert.equal(projected.clips.length, 32);
  assert.equal(projected.clips.flatMap(clip => clip.frames).length, 112);
  assert.equal(new Set(projected.clips.flatMap(clip => clip.frames.map(frame => frame.file))).size, 96);
  assert.deepEqual(new Set(projected.clips.map(clip => clip.identity)), new Set(['guan-yu', 'lin-chong', 'sun-wukong', 'zhao-yun']));
  assert.deepEqual(independentBattleTimelines(projected), projected);

  const broken = structuredClone(projected);
  broken.clips[0].frames[1].startMs++;
  assert.throws(() => independentBattleTimelines(broken), /Invalid independent character timeline frame/);
});

test('character renderer uses authored ground anchor and precise timing for running and placing a bubble', async t => {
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
  const draw = (action, at) => drawIndependentTimelinePose(canvas, 'maomao', {dx:1,dy:0}, 300, 400, 128, action, at);
  function assertStep(action, at, expectedIndex) {
    assert.equal(draw(action, at), true);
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
  assert.equal(drawIndependentTimelinePose(canvas, 'zhuge-liang', 'E', 300, 400, 128, 'run', 120), false);
  assert.equal(calls.length, 0);
});
