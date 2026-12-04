import {matchesClassicCharacterFrame} from './classic-character-identity.js';

const cueFolder='assets/effects/spring-festival-player-events-v1/';
const hurtFolder='assets/characters/classics-independent-hurt-v1/';
const cueTiming=Object.freeze({
  damage:{duration:230,size:43,offsetY:-37},
  rescued:{duration:470,size:95,offsetY:-15},
  respawn:{duration:540,size:105,offsetY:0},
});
const cueImages=new Map();
const hurtImages=new Map();
let pending;

async function loadImages(folder,key,entries,accept,map){
  try{
    const response=await fetch('./'+folder+'manifest.json');
    if(!response.ok)return;
    const manifest=await response.json();
    if(manifest.schemaVersion!==1||!Array.isArray(manifest[entries]))return;
    await Promise.allSettled(manifest[entries].filter(accept).map(async item=>{
      const image=new Image();
      image.src='./'+item.file;
      await image.decode();
      if(image.naturalWidth===item.width&&image.naturalHeight===item.height)map.set(item[key],image);
    }));
  }catch{
    // Drawing falls back to the regular player art if a manifest is unavailable.
  }
}

export function loadSpringPlayerArt(){
  pending??=Promise.all([
    loadImages(cueFolder,'id','exports',item=>Object.hasOwn(cueTiming,item.id)
      &&item.file===cueFolder+item.id+'.png'&&item.width===256&&item.height===256,cueImages),
    loadImages(hurtFolder,'characterId','frames',item=>matchesClassicCharacterFrame(item.characterId,item)
      &&item.file===hurtFolder+item.appearanceIdentity+'.png'&&item.width===256&&item.height===256
      &&item.anchor?.[0]===128&&item.anchor?.[1]===224,hurtImages),
  ]);
  return pending;
}

export function currentSpringPlayerEvents(events,time){
  const active=new Map();
  if(!Number.isFinite(time))return active;
  for(const event of events){
    if(!Object.hasOwn(cueTiming,event.type)||!event.playerId||!Number.isFinite(event.time))continue;
    const age=time-event.time;
    if(age<0)continue;
    if(age<cueTiming[event.type].duration)active.set(event.playerId,{type:event.type,age});
    else active.delete(event.playerId);
  }
  return active;
}

export function drawSpringHurtPose(ctx,characterId,x,y,size){
  const image=hurtImages.get(characterId);
  if(!image)return false;
  ctx.drawImage(image,x-size/2,y-size*224/256,size,size);
  return true;
}

export function drawSpringPlayerCue(ctx,event,x,y){
  if(!event||!Object.hasOwn(cueTiming,event.type))return false;
  const image=cueImages.get(event.type);
  const timing=cueTiming[event.type];
  if(!image||!Number.isFinite(event.age)||event.age<0||event.age>=timing.duration)return false;
  const size=timing.size;
  ctx.save();
  try{
    ctx.globalAlpha*=Math.min(1,2*(1-event.age/timing.duration));
    ctx.drawImage(image,x-size/2,y+timing.offsetY-size/2,size,size);
  }finally{
    ctx.restore();
  }
  return true;
}
