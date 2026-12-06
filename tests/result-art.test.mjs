import test from 'node:test';
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFile} from 'node:fs/promises';
import {
  SPRING_RESULT_CHARACTER_MANIFEST, SPRING_RESULT_CHARACTER_TRANSITIONS, loadSpringResultCharacters,
  resultCharacterClips, resultCharacterMarkup, resultPresentation,
} from '../src/result-art.js';

const readJson=async path=>JSON.parse(await readFile(new URL('../'+path,import.meta.url),'utf8'));

test('both teams receive their own authoritative victory/defeat artwork',()=>{
  for(const winner of ['red','blue']){
    assert.equal(resultPresentation(winner,winner).id,'victory');
    assert.equal(resultPresentation(winner,winner==='red'?'blue':'red').id,'defeat');
  }
});
test('a draw uses the balanced crest for both teams',()=>{
  assert.equal(resultPresentation('draw','red'),resultPresentation('draw','blue'));
  assert.equal(resultPresentation('draw','red').label,'平局');
});
test('pending results and absent participants cannot be displayed or recorded as defeats',()=>{
  for(const winner of [null,undefined,'','pending','<img src=x>'])assert.equal(resultPresentation(winner,'red'),null);
  assert.equal(resultPresentation('red',null),null);
  assert.equal(resultPresentation('draw','spectator'),null);
});
test('the adventure monster win is a real player defeat only in adventure',()=>{
  assert.equal(resultPresentation('monsters','red','adventure').id,'defeat');
  assert.equal(resultPresentation('monsters','red','classic'),null);
});
test('outcome presentation is immutable and asset paths are fixed local PNGs',()=>{
  const states=[resultPresentation('red','red'),resultPresentation('draw','red'),resultPresentation('blue','red')];
  assert.equal(new Set(states.map(state=>state.file)).size,3);
  for(const state of states){
    assert.ok(Object.isFrozen(state));
    assert.equal(state.file,`assets/ui/spring-festival-v2/results/${state.id}.png`);
  }
});

test('the projected result character frames match every authored PNG, foot anchor, and phase',async()=>{
  const transitions=Object.fromEntries(await Promise.all(Object.entries(SPRING_RESULT_CHARACTER_TRANSITIONS)
    .map(async ([identity,path])=>[identity,await readJson(path)])));
  const source=await readJson(SPRING_RESULT_CHARACTER_MANIFEST);
  const data=resultCharacterClips(source,transitions);
  assert.deepEqual(data.groundAnchorTopLeftPx,[128,224]);
  assert.equal(data.clips.length,8);
  const frames=data.clips.flatMap(clip=>clip.frames);
  assert.equal(new Set(frames.map(frame=>frame.file)).size,24);
  const expected={
    maomao:[180,120,200],asha:[260,220,720],wukong:[190,130,320],titan:[190,130,320],
  };
  for(const clip of data.clips)assert.deepEqual(clip.frames.map(frame=>frame.durationMs),expected[clip.characterId]);
  await Promise.all(frames.map(async frame=>{
    const png=await readFile(new URL('../'+frame.file,import.meta.url));
    assert.equal(createHash('sha256').update(png).digest('hex'),frame.sha256);
    assert.deepEqual([png.readUInt32BE(16),png.readUInt32BE(20),png[25]],[256,256,6]);
  }));

  const broken=structuredClone(transitions);
  broken['lin-chong'].anchorTopLeftPx[1]++;
  assert.throws(()=>resultCharacterClips(source,broken),/Invalid Spring result character alignment/);
});

test('result character markup plays a decoded sequence or displays just the static endpoint',async t=>{
  const transitions=Object.fromEntries(await Promise.all(Object.entries(SPRING_RESULT_CHARACTER_TRANSITIONS)
    .map(async ([identity,path])=>[identity,await readJson(path)])));
  const normalized=resultCharacterClips(await readJson(SPRING_RESULT_CHARACTER_MANIFEST),transitions);
  const originalImage=globalThis.Image;
  globalThis.Image=class {
    naturalWidth=256;
    naturalHeight=256;
    async decode(){
      if(this.src.endsWith('/classics-lin-chong-result-transitions-v1/defeat-mid.png'))throw new Error('decode failed');
    }
  };
  t.after(()=>{globalThis.Image=originalImage;});
  t.mock.method(globalThis,'fetch',async path=>{
    assert.equal(path,'./'+SPRING_RESULT_CHARACTER_MANIFEST);
    return {ok:true,json:async()=>normalized};
  });
  await loadSpringResultCharacters();
  const victory=resultCharacterMarkup('maomao','victory');
  assert.match(victory,/result-hero-motion/);
  assert.match(victory,/--pose-start:180ms;--pose-mid:120ms/);
  assert.match(victory,/classics-guan-yu-result-transitions-v1\/victory-mid\.png/);
  assert.match(victory,/class="result-pose-final"[^>]+guan-yu\/victory-02\.png/);
  const defeat=resultCharacterMarkup('asha','defeat');
  assert.match(defeat,/class="result-pose-final"[^>]+lin-chong\/defeat-02\.png/);
  assert.doesNotMatch(defeat,/result-hero-motion|defeat-mid\.png/);
  assert.equal(resultCharacterMarkup('asha','draw'),'');
  assert.equal(resultCharacterMarkup('unreleased','victory'),'');
});
