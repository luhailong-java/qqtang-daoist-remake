import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFile} from 'node:fs/promises';
import test from 'node:test';
import {CHARACTERS} from '../src/game.js';
import {drawTrappedArt,loadTrappedArt} from '../src/trapped-art.js';

const fromRoot = file => new URL('../' + file, import.meta.url);
const manifest = JSON.parse(await readFile(fromRoot('assets/characters/trapped/v2/manifest.json'), 'utf8'));

test('archived superseded trapped-state PNGs remain recoverable and unchanged', async () => {
  assert.deepEqual(manifest.frames.map(frame => frame.characterId).sort(), CHARACTERS.map(character => character.id).sort());
  assert.equal(new Set(manifest.frames.map(frame => frame.sha256)).size, 4);
  for (const frame of manifest.frames) {
    const png = await readFile(fromRoot(frame.file));
    assert.equal(png.subarray(0, 8).toString('hex'), '89504e470d0a1a0a');
    assert.deepEqual([png.readUInt32BE(16), png.readUInt32BE(20), png[25]], [256, 256, 6]);
    assert.equal(createHash('sha256').update(png).digest('hex'), frame.sha256);
  }
});

test('draws a decoded matching identity and leaves unavailable images to the fallback', async t => {
  const current=structuredClone(manifest),aliases={maomao:'guan-yu',asha:'lin-chong',wukong:'sun-wukong',titan:'zhao-yun'};
  current.frames=current.frames.map(frame=>({...frame,appearanceIdentity:aliases[frame.characterId],file:`assets/characters/classics-trapped-v1/${aliases[frame.characterId]}.png`}));
  t.mock.method(globalThis, 'fetch', async () => ({ok: true, json: async () => current}));
  class TestImage {
    async decode() {
      if (this.src.endsWith('/zhao-yun.png')) throw new Error('Test missing image');
      this.naturalWidth = 256;
      this.naturalHeight = 256;
    }
  }
  globalThis.Image = TestImage;
  t.after(() => { delete globalThis.Image; });
  const draws = [];
  const context = {drawImage: (image, ...bounds) => draws.push([image.src, ...bounds])};
  assert.equal(drawTrappedArt(context, 'maomao', 32, 26), false);
  await loadTrappedArt();
  assert.equal(drawTrappedArt(context, 'maomao', 32, 26), true);
  assert.equal(drawTrappedArt(context, 'titan', 32, 26), false);
  assert.equal(drawTrappedArt(context, 'unknown', 32, 26), false);
  assert.deepEqual(draws, [['./assets/characters/classics-trapped-v1/guan-yu.png', -6, -12, 76, 76]]);
});

test('a stale trapped manifest cannot reintroduce the rejected original characters', async t=>{
  t.mock.method(globalThis,'fetch',async()=>({ok:true,json:async()=>manifest}));
  let decoded=0;globalThis.Image=class{async decode(){decoded++;this.naturalWidth=256;this.naturalHeight=256;}};
  t.after(()=>{delete globalThis.Image;});
  const isolated=await import('../src/trapped-art.js?classic-stale-identity-test');
  await isolated.loadTrappedArt();
  for(const id of CHARACTERS.map(entry=>entry.id))assert.equal(isolated.drawTrappedArt({drawImage(){assert.fail('Rejected original character');}},id,32,26),false);
  assert.equal(decoded,0);
});

test('independent trapped art verifies the four active identities and keeps absent art on the caller fallback', async t=>{
  const folder='assets/characters/classics-independent-trapped-v1/';
  const current=JSON.parse(await readFile(fromRoot(folder+'manifest.json'),'utf8'));
  assert.deepEqual(current.frames.map(frame=>frame.characterId).sort(),CHARACTERS.map(character=>character.id).sort());
  for(const {file,sha256} of current.frames){
    const png=await readFile(fromRoot(file));
    assert.equal(createHash('sha256').update(png).digest('hex'),sha256);
    assert.deepEqual([png.readUInt32BE(16),png.readUInt32BE(20),png[25]],[256,256,6]);
  }
  const compromised=structuredClone(current);
  compromised.frames[2].file='assets/characters/classics-trapped-v1/sun-wukong.png';
  t.mock.method(globalThis,'fetch',async url=>{
    assert.equal(url,'./'+folder+'manifest.json');
    return {ok:true,json:async()=>compromised};
  });
  globalThis.Image=class{
    async decode(){
      if(this.src.endsWith('/zhao-yun.png'))throw new Error('Test missing image');
      this.naturalWidth=this.naturalHeight=256;
    }
  };
  t.after(()=>{delete globalThis.Image;});
  const independent=await import('../src/trapped-art.js?festival-trapped-test');
  const draws=[];
  const context={drawImage:(image,...bounds)=>draws.push([image.src,...bounds])};
  await independent.loadTrappedArt({independent:true});
  for(const [id,slug] of [['maomao','guan-yu'],['asha','lin-chong']]){
    assert.equal(independent.drawTrappedArt(context,id,32,26,{independent:true}),true);
    assert.deepEqual(draws.at(-1),['./'+folder+slug+'.png',-6,-12,76,76]);
  }
  for(const id of ['wukong','titan','unknown'])assert.equal(independent.drawTrappedArt(context,id,32,26,{independent:true}),false);
  assert.equal(independent.drawTrappedArt(context,'maomao',32,26),false);
});
