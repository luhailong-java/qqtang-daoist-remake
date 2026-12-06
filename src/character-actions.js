import {motionDirection} from './character-motion.js';

const specs = {
  carry:{character:'maomao',identity:'guan-yu',folder:'guan-yu-carry-bun',phases:['carry'],anchor:[128,224]},
  push:{character:'asha',identity:'lin-chong',folder:'lin-chong-box-push',phases:['push'],anchor:[128,224]},
  kick:{character:'wukong',identity:'sun-wukong',folder:'sun-wukong-soccer-kick',phases:['kick'],anchor:[128,224]},
  needle:{character:'titan',identity:'zhao-yun',folder:'zhao-yun-needle-escape',phases:['ready','pin'],anchor:[128,119]},
};
const directions = ['E','N','W','S'];
const folderFor = key => `assets/characters/classics-${specs[key].folder}-v1/`;
export const INDEPENDENT_GAMEPLAY_POSE_MANIFESTS = Object.freeze(Object.fromEntries(
  Object.keys(specs).map(key=>[key,folderFor(key)+'manifest.json']),
));

function matchesPair(values,x,y) {
  return Array.isArray(values)&&values.length===2&&values[0]===x&&values[1]===y;
}

export function independentGameplayPoseClip(key,source) {
  const spec=specs[key];
  if(!spec||source?.schemaVersion!==1||source.identity!==spec.identity||!Array.isArray(source.frames)){
    throw new Error('Invalid independent gameplay pose family: '+key);
  }
  const projected=Object.hasOwn(source,'durationsMs');
  const anchor=projected?source.anchor:key==='needle'?source.artPlacementCenterTopLeftPx:source.anchorTopLeftPx;
  if(!matchesPair(anchor,...spec.anchor)
    ||(!projected&&key==='needle'&&!matchesPair(source.groundAnchorTopLeftPx,128,224))){
    throw new Error('Unexpected independent gameplay pose anchor: '+key);
  }
  const authoredDurations={
    carry:[],
    push:[source.previewTimesMs?.[1]],
    kick:[source.previewTimesMs?.[1]],
    needle:source.previewFrameTimesMs,
  };
  const durationsMs=projected?source.durationsMs:authoredDurations[key];
  if(!Array.isArray(durationsMs)||durationsMs.length!==(key==='carry'?0:spec.phases.length)
    ||durationsMs.some(ms=>!Number.isInteger(ms)||ms<1||ms>500)){
    throw new Error('Invalid independent gameplay pose timing: '+key);
  }
  const frames=spec.phases.flatMap(phase=>directions.map(direction=>{
    const matches=source.frames.filter(frame=>frame.direction===direction&&(frame.phase??key)===phase);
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
  if(!player.alive||player.trappedUntil!=null)return null;
  if(mode==='bun'&&player.character===specs.carry.character&&player.carrying){
    return {action:'carry',direction:motionDirection(player.facing)||'S',age:0};
  }
  if(!event||event.playerId!==player.id||!Number.isFinite(gameTime-event.time)||gameTime<event.time)return null;
  const age=gameTime-event.time;
  if(mode==='push'&&player.character===specs.push.character){
    const {from,to,type}=event;
    let direction=null;
    if(type==='box-pushed'&&from?.x===player.x&&from?.y===player.y&&to){
      direction=cardinalDelta({dx:to.x-from.x,dy:to.y-from.y});
    }else if(type==='box-shot'&&eventAtPlayer(event,player)){
      direction=cardinalDelta(event);
    }
    return direction?{action:'push',direction,age}:null;
  }
  if(mode==='soccer'&&player.character===specs.kick.character&&event.type==='bubble-kicked'&&eventAtPlayer(event,player)){
    const direction=cardinalDelta(event);
    return direction?{action:'kick',direction,age}:null;
  }
  if(player.character===specs.needle.character&&event.type==='rescued'&&event.playerId===event.by&&eventAtPlayer(event,player)){
    const direction=cardinalDelta(event)||motionDirection(player.facing);
    return direction?{action:'needle',direction,age}:null;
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
    if(reducedMotion&&pose.action==='needle')index=specs.needle.phases.length-1;
    const phase=specs[pose.action].phases[index];
    const frame=clip.frames.find(frame=>frame.phase===phase&&frame.direction===pose.direction);
    const image=images.get(frame?.file);
    if(!image)return false;
    const scale=size/256;
    ctx.drawImage(image,x-clip.anchor[0]*scale,y-clip.anchor[1]*scale,size,size);
    return true;
  }
  return {load,draw};
}
