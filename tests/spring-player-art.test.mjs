import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import test from 'node:test';
import {currentSpringPlayerEvents} from '../src/spring-player-art.js';

test('Spring player cue follows the most recent actual event and does not replay stale art', async t=>{
  const event=(type,time,playerId='a')=>({type,time,playerId});
  const log=[event('rescued',100),event('damage',110),event('respawn',120,'b'),event('movement',130)];
  assert.deepEqual([...currentSpringPlayerEvents(log,167)],[['a',{type:'damage',age:57}],['b',{type:'respawn',age:47}]]);
  assert.deepEqual([...currentSpringPlayerEvents(log,340)],[['b',{type:'respawn',age:220}]]);
  assert.deepEqual([...currentSpringPlayerEvents(log,660)],[]);
  const requests=[];
  t.mock.method(globalThis,'fetch',async url=>{
    requests.push(url);
    const data=JSON.parse(await readFile(new URL('../'+url.slice(2),import.meta.url),'utf8'));
    return {ok:true,json:async()=>data};
  });
  globalThis.Image=class{async decode(){this.naturalWidth=this.naturalHeight=256;}};
  t.after(()=>delete globalThis.Image);
  const art=await import('../src/spring-player-art.js?runtime-cues-test');
  await art.loadSpringPlayerArt();
  assert.equal(requests.length,2);
  const draws=[];
  const ctx={globalAlpha:.7,save(){this.last=this.globalAlpha;},restore(){this.globalAlpha=this.last;},
    drawImage(image,...bounds){draws.push([image.src,...bounds]);}};
  assert.equal(art.drawSpringPlayerCue(ctx,{type:'rescued',age:300},64,80),true);
  assert.match(draws.at(-1)[0],/\/rescued\.png$/);
  assert.equal(ctx.globalAlpha,.7);
  assert.equal(art.drawSpringPlayerCue(ctx,{type:'rescued',age:470},64,80),false);
  assert.equal(art.drawSpringHurtPose(ctx,'titan',64,112,128),true);
  assert.deepEqual(draws.at(-1),['./assets/characters/classics-independent-hurt-v1/zhao-yun.png',0,0,128,128]);
});
