import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFile} from 'node:fs/promises';
import {setImmediate} from 'node:timers/promises';
import test from 'node:test';
import {drawCharacterIdle,loadCharacterIdle} from '../src/character-motion.js';
import {CHARACTERS} from '../src/game.js';

const fromRoot = file => new URL('../' + file, import.meta.url);
const manifest = JSON.parse(await readFile(fromRoot('assets/characters/idle/v1/manifest.json'), 'utf8'));

test('archived superseded cardinal stills retain their original RGBA files and recorded root', async () => {
  const expected = CHARACTERS.flatMap(character => ['N', 'E', 'S', 'W'].map(direction => `${character.id}/${direction}`));
  assert.deepEqual(manifest.frames.map(frame => `${frame.characterId}/${frame.direction}`).sort(), expected.sort());
  assert.equal(new Set(manifest.frames.map(frame => frame.sha256)).size, 16);
  for (const frame of manifest.frames) {
    const png = await readFile(fromRoot(frame.file));
    assert.deepEqual([png.readUInt32BE(16), png.readUInt32BE(20), png[25]], [256, 256, 6]);
    assert.deepEqual(frame.anchor, [128, 232]);
    assert.equal(createHash('sha256').update(png).digest('hex'), frame.sha256);
  }
});

test('matching classic directional stills remain lazy and use their explicit root without mirroring', async t => {
  const current = structuredClone(manifest);
  const aliases = {maomao:'guan-yu',asha:'lin-chong',wukong:'sun-wukong',titan:'zhao-yun'};
  current.frames = current.frames.map(frame => ({...frame,appearanceIdentity:aliases[frame.characterId],file:`assets/characters/classics-motion-v1/${aliases[frame.characterId]}/idle-${frame.direction}.png`}));
  t.mock.method(globalThis, 'fetch', async () => ({ok: true, json: async () => current}));
  globalThis.Image = class { async decode() { this.naturalWidth = 256; } };
  t.after(() => { delete globalThis.Image; });
  const draws = [];
  const ctx = {drawImage: (image, ...bounds) => draws.push([image.src, ...bounds])};
  await loadCharacterIdle();
  assert.equal(drawCharacterIdle(ctx, 'maomao', {dx:1,dy:0}, 55, 100, 110), false);
  await setImmediate();
  assert.equal(drawCharacterIdle(ctx, 'maomao', {dx:1,dy:0}, 55, 100, 110), true);
  assert.equal(drawCharacterIdle(ctx, 'maomao', {dx:-1,dy:0}, 55, 100, 110), false);
  await setImmediate();
  assert.equal(drawCharacterIdle(ctx, 'maomao', {dx:-1,dy:0}, 55, 100, 110), true);
  assert.equal(drawCharacterIdle(ctx, 'unknown', 'E', 55, 100, 110), false);
  assert.deepEqual(draws, [
    ['assets/characters/classics-motion-v1/guan-yu/idle-E.png', 0, 0.3125, 110, 110],
    ['assets/characters/classics-motion-v1/guan-yu/idle-W.png', 0, 0.3125, 110, 110],
  ]);
});

test('a stale idle or run manifest cannot restore rejected character identities', async t => {
  const oldRun = JSON.parse(await readFile(fromRoot('assets/characters/motion/manifest.json'), 'utf8'));
  t.mock.method(globalThis, 'fetch', async url => ({ok:true,json:async()=>String(url).includes('/idle/')?manifest:oldRun}));
  let decoded=0;
  globalThis.Image=class {async decode(){decoded++;this.naturalWidth=256;}};
  t.after(()=>{delete globalThis.Image;});
  const isolated=await import('../src/character-motion.js?classic-stale-identity-test');
  await isolated.loadCharacterIdle();await isolated.loadCharacterMotion();
  const ctx={drawImage(){assert.fail('Old identity must not be drawn');}};
  for(const id of [...CHARACTERS.map(entry=>entry.id),'daoist-child','moon-shadow','mountain-guardian','lotus-healer']) {
    assert.equal(isolated.drawCharacterIdle(ctx,id,'E',55,100,110),false);
    assert.equal(isolated.drawCharacterMotion(ctx,id,55,100,110,{direction:'E',allowCandidate:true}),false);
  }
  await setImmediate();assert.equal(decoded,0);
});

test('independent preview draws the approved character identity with each exact four-way sprite and common foot anchor', async t => {
  const file = 'assets/characters/classics-independent-battle-v1/manifest.json';
  const data = JSON.parse(await readFile(fromRoot(file), 'utf8'));
  const present = new Set(data.frames.map(frame => frame.characterId));
  for (const id of ['maomao', 'asha', 'wukong']) assert.ok(present.has(id));
  const expected = CHARACTERS.filter(character => present.has(character.id))
    .flatMap(character => ['N', 'E', 'S', 'W'].map(direction => `${character.id}/${direction}`));
  assert.deepEqual(data.frames.map(frame => `${frame.characterId}/${frame.direction}`).sort(), expected.sort());
  for (const frame of data.frames) {
    const png = await readFile(fromRoot(frame.file));
    assert.deepEqual([png.readUInt32BE(16), png.readUInt32BE(20), png[25]], [256, 256, 6]);
    assert.equal(createHash('sha256').update(png).digest('hex'), frame.sha256);
  }
  const paths = [];
  t.mock.method(globalThis, 'fetch', async url => {
    paths.push(url);
    assert.equal(url, './' + file);
    return {ok: true, json: async () => data};
  });
  globalThis.Image = class { async decode() { this.naturalWidth = 256; } };
  t.after(() => { delete globalThis.Image; });
  const isolated = await import('../src/character-motion.js?independent-four-way-test');
  await isolated.loadCharacterIdle({independent: true});
  const painted = [];
  const ctx = {drawImage: (image, ...bounds) => painted.push([image.src, ...bounds])};
  for (const frame of data.frames) {
    assert.equal(isolated.drawCharacterIdle(ctx, frame.characterId, frame.direction, 64, 112, 128), true);
    assert.deepEqual(painted.at(-1), [frame.file, 0, 0, 128, 128]);
  }
  for (const character of CHARACTERS.filter(character => !present.has(character.id))) {
    assert.equal(isolated.drawCharacterIdle(ctx, character.id, 'E', 64, 112, 128), false);
  }
  assert.equal(paths.length, 1);
});

test('independent run poses select the alternate stride at the same anchor and expire to standing', async t => {
  const filename = 'assets/characters/classics-independent-run-v1/manifest.json';
  const alternate = 'assets/characters/classics-independent-run-v2/manifest.json';
  const first = JSON.parse(await readFile(fromRoot(filename), 'utf8'));
  const second = JSON.parse(await readFile(fromRoot(alternate), 'utf8'));
  const slot = frame => `${frame.characterId}/${frame.direction}`;
  const expected = CHARACTERS.flatMap(character => ['N', 'E', 'S', 'W'].map(direction => `${character.id}/${direction}`));
  const alternateBySlot = new Map(second.frames.map(frame => [slot(frame), frame]));
  assert.deepEqual(first.frames.map(slot).sort(), expected.sort());
  assert.deepEqual(second.frames.map(slot).sort(), expected);
  t.mock.method(globalThis, 'fetch', async url => {
    assert.ok([filename, alternate].some(file => url === './' + file));
    return {ok: true, json: async () => url === './' + filename ? first : second};
  });
  globalThis.Image = class { async decode() { this.naturalWidth = 256; } };
  t.after(() => { delete globalThis.Image; });
  const isolated = await import('../src/character-motion.js?independent-run-timing-test');
  await isolated.loadIndependentRunPoses();
  const painted = [];
  const ctx = {drawImage: (image, ...bounds) => painted.push([image.src, ...bounds])};
  const vectors = {N:{dx:0,dy:-1}, E:{dx:1,dy:0}, S:{dx:0,dy:1}, W:{dx:-1,dy:0}};
  for (const frame of [...first.frames, ...second.frames]) {
    const png = await readFile(fromRoot(frame.file));
    assert.equal(createHash('sha256').update(png).digest('hex'), frame.sha256);
    assert.deepEqual([png.readUInt32BE(16), png.readUInt32BE(20), png[25]], [256, 256, 6]);
  }
  for (const frame of first.frames) {
    const counterpart = alternateBySlot.get(slot(frame));
    assert.notEqual(counterpart.sha256, frame.sha256);
    const draw = (facing, time, phase) => isolated.drawIndependentRunPose(ctx, frame.characterId, facing, 64, 112, 128, time, phase);
    assert.equal(draw(vectors[frame.direction], 80), true);
    assert.deepEqual(painted.at(-1), [frame.file, 0, 0, 128, 128]);
    assert.equal(draw(vectors[frame.direction], 80, 1), true);
    assert.deepEqual(painted.at(-1), [counterpart.file, 0, 0, 128, 128]);
    assert.equal(draw(vectors[frame.direction], 150, 1), false);
    assert.equal(draw(vectors[frame.direction], -1), false);
    assert.equal(draw(null, 80), false);
  }
});
