import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFile} from 'node:fs/promises';
import test from 'node:test';
import {createGame,movePlayer,placeBomb,tick,useItem} from '../src/game.js';
import {
  INDEPENDENT_GAMEPLAY_POSE_MANIFESTS,createIndependentGameplayPoses,currentGameplayPoseEvents,
  independentGameplayPoseClip,selectGameplayPose,gameplayPoseKind,
} from '../src/character-actions.js';

const rootFile=file=>new URL('../'+file,import.meta.url);
const clips=new Map(await Promise.all(Object.entries(INDEPENDENT_GAMEPLAY_POSE_MANIFESTS).map(async ([action,file])=>
  ['./'+file,independentGameplayPoseClip(action,JSON.parse(await readFile(rootFile(file),'utf8')))],
)));

test('each of the four roles has all four directional gameplay pose families',async()=>{
  const frames=[...clips.values()].flatMap(clip=>clip.frames);
  assert.equal(clips.size,16);
  assert.equal(frames.length,80);
  assert.equal(new Set(frames.map(frame=>frame.file)).size,80);
  await Promise.all(frames.map(async frame=>{
    const bytes=await readFile(rootFile(frame.file));
    assert.equal(createHash('sha256').update(bytes).digest('hex'),frame.sha256);
    assert.deepEqual([bytes.readUInt32BE(16),bytes.readUInt32BE(20),bytes[25]],[256,256,6]);
  }));
  const durations = {carry:[],push:[170],kick:[130],needle:[110,120]};
  for (const [action,file] of Object.entries(INDEPENDENT_GAMEPLAY_POSE_MANIFESTS)) {
    const kind = action.split('-')[0], clip = clips.get('./'+file);
    assert.deepEqual(clip.anchor,[128,kind==='needle'?119:224]);
    assert.deepEqual(clip.durationsMs,durations[kind]);
  }
});

test('the actual game rules select each pose only for its matching original role and accepted state',()=>{
  const gameFor=(mode,character)=>createGame({mode,map:'spring-lantern-court',participants:[
    {id:'p',name:'P',character,team:'red'},
  ]});
  const poseFor=(game,p=game.players[0])=>selectGameplayPose(game.mode,p,currentGameplayPoseEvents(game.events).get(p.id),game.time);

  const bun=gameFor('bun','maomao'),carrier=bun.players[0];
  Object.assign(carrier,{x:bun.objectives.blue.x,y:bun.objectives.blue.y,facing:{dx:-1,dy:0}});
  tick(bun,50);
  assert.deepEqual(poseFor(bun),{action:'carry',direction:'W',age:0});
  assert.deepEqual(poseFor(bun,{...carrier,character:'asha'}),{action:'carry-asha',direction:'W',age:0});
  assert.deepEqual(poseFor(bun,{...carrier,character:'wukong'}),{action:'carry-wukong',direction:'W',age:0});
  assert.deepEqual(poseFor(bun,{...carrier,character:'titan'}),{action:'carry-titan',direction:'W',age:0});
  Object.assign(carrier,{x:bun.objectives.red.x,y:bun.objectives.red.y});
  tick(bun,50);
  assert.equal(poseFor(bun),null);

  const push=gameFor('push','asha'),pusher=push.players[0];
  Object.assign(pusher,{x:4,y:4});
  push.grid[4][5]=2;
  push.grid[4][6]=0;
  assert.ok(movePlayer(push,pusher.id,1,0));
  assert.deepEqual(poseFor(push),{action:'push',direction:'E',age:0});
  assert.equal(poseFor(push,{...pusher,x:6}),null);
  for (const character of ['maomao','wukong','titan']) {
    assert.deepEqual(poseFor(push,{...pusher,character}),{action:'push-'+character,direction:'E',age:0});
  }
  push.grid[4][7]=2;
  assert.ok(placeBomb(push,pusher.id));
  const shot=push.events.at(-1);
  assert.equal(shot.type,'box-shot');
  assert.deepEqual(shot.from,shot.to);
  assert.deepEqual(poseFor(push,{...pusher,facing:{dx:0,dy:-1}}),{action:'push',direction:'E',age:0});
  assert.equal(poseFor(push,{...pusher,y:3}),null);

  const soccer=gameFor('soccer','wukong'),kicker=soccer.players[0];
  Object.assign(kicker,{x:4,y:4,facing:{dx:0,dy:-1}});
  assert.equal(placeBomb(soccer,kicker.id),false);
  assert.equal(poseFor(soccer),null);
  soccer.bombs.push({id:'bubble-1',x:4,y:3});
  assert.ok(placeBomb(soccer,kicker.id));
  assert.deepEqual(poseFor(soccer),{action:'kick',direction:'N',age:0});
  for (const character of ['maomao','asha','titan']) {
    assert.deepEqual(poseFor(soccer,{...kicker,character}),{action:'kick-'+character,direction:'N',age:0});
  }

  const classic=gameFor('classic','titan'),needleUser=classic.players[0];
  assert.equal(useItem(classic,needleUser.id),false);
  needleUser.facing={dx:0,dy:1};
  needleUser.trappedUntil=1000;
  needleUser.inventory.needle=1;
  assert.ok(useItem(classic,needleUser.id));
  assert.deepEqual(poseFor(classic),{action:'needle',direction:'S',age:0});
  const substitute={...classic.events.at(-1),by:'teammate'};
  assert.equal(selectGameplayPose('classic',needleUser,substitute,classic.time),null);
  for (const character of ['maomao','asha','wukong']) {
    const pose = poseFor(classic,{...needleUser,character});
    assert.deepEqual(pose,{action:'needle-'+character,direction:'S',age:0});
    assert.equal(gameplayPoseKind(pose),'needle');
  }
  assert.equal(poseFor(classic,{...needleUser,character:'invalid'}),null);
});

test('rendering uses contact windows, separate needle center, and reduced-motion frame',async()=>{
  const runtime=createIndependentGameplayPoses({
    fetchImpl:async path=>({ok:clips.has(path),json:async()=>structuredClone(clips.get(path))}),
    createImage:()=>({naturalWidth:256,naturalHeight:256,async decode(){}}),
  });
  await runtime.load();
  const calls=[],ctx={drawImage:(image,...geometry)=>calls.push([image.src,...geometry])};
  const draw=(action,age,reduced=false)=>runtime.draw(ctx,{action,direction:'E',age},100,100,128,reduced);
  assert.ok(draw('carry',5000));
  assert.deepEqual(calls.pop(),['./assets/characters/classics-guan-yu-carry-bun-v1/carry-e.png',36,-12,128,128]);
  assert.ok(draw('push',169));
  assert.match(calls.pop()[0],/push-e\.png$/);
  assert.equal(draw('push',170),false);
  assert.ok(draw('kick',129));
  assert.match(calls.pop()[0],/kick-e\.png$/);
  assert.equal(draw('kick',130),false);
  assert.ok(draw('needle',109));
  assert.deepEqual(calls.pop(),['./assets/characters/classics-zhao-yun-needle-escape-v1/ready-e.png',36,40.5,128,128]);
  assert.ok(draw('needle',110));
  assert.match(calls.pop()[0],/pin-e\.png$/);
  assert.ok(draw('needle',0,true));
  assert.match(calls.pop()[0],/pin-e\.png$/);
  assert.ok(draw('needle-wukong',0,true));
  assert.match(calls.pop()[0],/classics-sun-wukong-needle-escape-v1\/pin-e\.png$/);
  assert.equal(draw('needle',230),false);
  assert.equal(calls.length,0);
});
