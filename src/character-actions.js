import {motionDirection} from './character-motion.js';
import {CLASSIC_CHARACTER_APPEARANCES} from './classic-character-identity.js';

const actions = {
  carry:{defaultRole:'maomao',folder:'carry-bun',phases:['carry'],anchor:[128,224]},
  push:{defaultRole:'asha',folder:'box-push',phases:['push'],anchor:[128,224]},
  kick:{defaultRole:'wukong',folder:'soccer-kick',phases:['kick'],anchor:[128,224]},
  needle:{defaultRole:'titan',folder:'needle-escape',phases:['ready','pin'],anchor:[128,119]},
};
const poseKey = (action, role) => actions[action].defaultRole === role ? action : action+'-'+role;
const specs = Object.fromEntries(Object.entries(actions).flatMap(([action, traits]) =>
  Object.entries(CLASSIC_CHARACTER_APPEARANCES).map(([role, {slug}]) => [
    poseKey(action, role), {...traits, action, identity: slug, folder: slug+'-'+traits.folder},
  ])
));
const directions = ['E','N','W','S'];
const folderFor = key => `assets/characters/classics-${specs[key].folder}-v1/`;
export const INDEPENDENT_GAMEPLAY_POSE_MANIFESTS = Object.freeze(Object.fromEntries(
  Object.keys(specs).map(key=>[key,folderFor(key)+'manifest.json']),
));
export const gameplayPoseKind = pose => specs[pose?.action]?.action;

function matchesPair(values,x,y) {
  return Array.isArray(values)&&values.length===2&&values[0]===x&&values[1]===y;
}

export function independentGameplayPoseClip(key,source) {
  const spec=specs[key];
  if(!spec||source?.schemaVersion!==1||source.identity!==spec.identity||!Array.isArray(source.frames)){
    throw new Error('Invalid independent gameplay pose family: '+key);
  }
  const projected=Object.hasOwn(source,'durationsMs');
  const anchor=projected?source.anchor:spec.action==='needle'?source.artPlacementCenterTopLeftPx:source.anchorTopLeftPx;
  if(!matchesPair(anchor,...spec.anchor)
    ||(!projected&&spec.action==='needle'&&!matchesPair(source.groundAnchorTopLeftPx,128,224))){
    throw new Error('Unexpected independent gameplay pose anchor: '+key);
  }
  const authoredDurations={
    carry:[],
    push:[source.previewTimesMs?.[1]],
    kick:[source.previewTimesMs?.[1]],
    needle:source.previewFrameTimesMs,
  };
  const durationsMs=projected?source.durationsMs:authoredDurations[spec.action];
  if(!Array.isArray(durationsMs)||durationsMs.length!==(spec.action==='carry'?0:spec.phases.length)
    ||durationsMs.some(ms=>!Number.isInteger(ms)||ms<1||ms>500)){
    throw new Error('Invalid independent gameplay pose timing: '+key);
  }
  const frames=spec.phases.flatMap(phase=>directions.map(direction=>{
    const matches=source.frames.filter(frame=>frame.direction===direction&&(frame.phase??spec.action)===phase);
    const [frame]=matches;
    const file=folderFor(key)+phase+'-'+direction.toLowerCase()+'.png';
    if(matches.length!==1||frame.file!==file||!/^[a-f0-9]{64}$/.test(frame.sha256)
      ||(!projected&&(!matchesPair(frame.size,256,256)||frame.mode!=='RGBA'))){
      throw new Error('Invalid independent gameplay pose frame: '+file);
    }
    return {file,sha256:frame.sha256,direction,phase};
  }));
  if(frames.length!==source.frames.length)throw new Error('Unexpected independent gameplay pose slots: '+key);
  return {schemaVersion:1,identity:spec.identity,anchor:[...spec.anchor],durationsMs:[...durationsMs],frames};
}

export function currentGameplayPoseEvents(events) {
  const active=new Map();
  for(const event of events){
    if(!event.playerId||!Number.isFinite(event.time))continue;
    if(event.type==='box-pushed'||event.type==='box-shot'||event.type==='bubble-kicked'||(event.type==='rescued'&&event.by===event.playerId)){
      active.set(event.playerId,event);
    }else if(['trapped','respawn','eliminated'].includes(event.type)){
      active.delete(event.playerId);
    }
  }
  return active;
}

function eventAtPlayer(event,player) {
  return event.x==null&&event.y==null||event.x===player.x&&event.y===player.y;
}
function cardinalDelta({dx,dy}) {
  return Number.isInteger(dx)&&Number.isInteger(dy)&&Math.abs(dx)+Math.abs(dy)===1
    ?motionDirection({dx,dy}):null;
}

export function selectGameplayPose(mode,player,event,gameTime) {
  const role=player.character;
  if(!player.alive||player.trappedUntil!=null||!Object.hasOwn(CLASSIC_CHARACTER_APPEARANCES,role))return null;
  if(mode==='bun'&&player.carrying){
    return {action:poseKey('carry',role),direction:motionDirection(player.facing)||'S',age:0};
  }
  if(!event||event.playerId!==player.id||!Number.isFinite(gameTime-event.time)||gameTime<event.time)return null;
  const age=gameTime-event.time;
  if(mode==='push'&&(event.type==='box-pushed'||event.type==='box-shot')){
    const {from,to,type}=event;
    let direction=null;
    if(type==='box-pushed'&&from?.x===player.x&&from?.y===player.y&&to){
      direction=cardinalDelta({dx:to.x-from.x,dy:to.y-from.y});
    }else if(type==='box-shot'&&eventAtPlayer(event,player)){
      direction=cardinalDelta(event);
    }
    return direction?{action:poseKey('push',role),direction,age}:null;
  }
  if(mode==='soccer'&&event.type==='bubble-kicked'&&eventAtPlayer(event,player)){
    const direction=cardinalDelta(event);
    return direction?{action:poseKey('kick',role),direction,age}:null;
  }
  if(event.type==='rescued'&&event.playerId===event.by&&eventAtPlayer(event,player)){
    const direction=cardinalDelta(event)||motionDirection(player.facing);
    return direction?{action:poseKey('needle',role),direction,age}:null;
  }
  return null;
}

export function createIndependentGameplayPoses({fetchImpl=globalThis.fetch,createImage=()=>new globalThis.Image()}={}) {
  const clips=new Map(),images=new Map();
  let pending;
  async function loadClip(key,path) {
    const response=await fetchImpl('./'+path);
    if(!response.ok)return;
    const clip=independentGameplayPoseClip(key,await response.json());
    clips.set(key,clip);
    await Promise.allSettled(clip.frames.map(async ({file})=>{
      const image=createImage();
      image.decoding='async';
      image.src='./'+file;
      await image.decode();
      if(image.naturalWidth===256&&image.naturalHeight===256)images.set(file,image);
    }));
  }
  function load() {
    pending??=Promise.allSettled(Object.entries(INDEPENDENT_GAMEPLAY_POSE_MANIFESTS).map(([key,path])=>loadClip(key,path)));
    return pending;
  }
  function draw(ctx,pose,x,y,size,reducedMotion=false) {
    const clip=clips.get(pose?.action);
    if(!clip||!Number.isFinite(pose.age)||pose.age<0||!(size>0))return false;
    let elapsed=pose.age;
    let index=clip.durationsMs.findIndex(ms=>{
      if(elapsed<ms)return true;
      elapsed-=ms;
      return false;
    });
    if(index===-1&&clip.durationsMs.length)return false;
    if(index===-1)index=0;
    const spec=specs[pose.action];
    if(reducedMotion&&spec.action==='needle')index=spec.phases.length-1;
    const phase=spec.phases[index];
    const frame=clip.frames.find(frame=>frame.phase===phase&&frame.direction===pose.direction);
    const image=images.get(frame?.file);
    if(!image)return false;
    const scale=size/256;
    ctx.drawImage(image,x-clip.anchor[0]*scale,y-clip.anchor[1]*scale,size,size);
    return true;
  }
  return {load,draw};
}
