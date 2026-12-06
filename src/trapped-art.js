import {CLASSIC_CHARACTER_APPEARANCES,matchesClassicCharacterFrame} from './classic-character-identity.js';
const FOLDER = 'assets/characters/classics-independent-trapped-v1/';
const editions = {
  development: {manifest: 'assets/characters/trapped/v2/manifest.json', frames: new Map()},
  independent: {manifest: FOLDER + 'manifest.json', frames: new Map()},
};

export function loadTrappedArt({independent = false} = {}) {
  const edition = independent ? editions.independent : editions.development;
  edition.pending ??= fetch('./' + edition.manifest).then(async response => {
    if (!response.ok) return;
    const manifest = await response.json();
    if (manifest.schemaVersion !== 1 || manifest.state !== 'trapped' || !Array.isArray(manifest.frames)) return;

    await Promise.allSettled(manifest.frames.map(async frame => {
      if (!matchesClassicCharacterFrame(frame.characterId, frame)) return;
      if (independent && (frame.file !== FOLDER + frame.appearanceIdentity + '.png' || frame.width !== 256 || frame.height !== 256)) return;
      const image = new Image();
      image.src = './' + frame.file;
      await image.decode();
      if (image.naturalWidth === 256 && image.naturalHeight === 256) edition.frames.set(frame.characterId, image);
    }));
  }).catch(() => {});
  return edition.pending;
}

export function drawTrappedArt(ctx, characterId, centerX, centerY, {independent = false} = {}) {
  const edition = independent ? editions.independent : editions.development;
  const image = edition.frames.get(characterId);
  if (!image) return false;
  ctx.drawImage(image, centerX - 38, centerY - 38, 76, 76);
  return true;
}

const actionPhases = {
  capture: ['01-enclose','02-sealed','03-lean-left','04-lean-right'],
  escape: ['01-crack','02-open','03-land','04-ready'],
};
export const INDEPENDENT_BUBBLE_MOTION = Object.freeze(Object.fromEntries(
  Object.entries(CLASSIC_CHARACTER_APPEARANCES).map(([id,{slug}])=>[id,Object.freeze(Object.fromEntries(
    Object.keys(actionPhases).map(action=>[action,`assets/characters/classics-${slug}-bubble-${action}-v1/manifest.json`]),
  ))]),
));

export function independentBubbleMotionClip(data,path) {
  const match = /^assets\/characters\/classics-(guan-yu|lin-chong|sun-wukong|zhao-yun)-bubble-(capture|escape)-v1\/manifest\.json$/.exec(path);
  if (!match) throw new Error('Unrecognized Spring bubble animation path');
  const [,identity,action] = match;
  const anchor = data.groundTopLeftPx ?? data.groundAnchorTopLeftPx;
  if (data.schemaVersion !== 1 || (data.identity ?? data.character) !== identity
    || anchor?.[0] !== 128 || anchor?.[1] !== 224 || data.frames?.length !== 4) {
    throw new Error('Invalid Spring bubble animation contract: '+path);
  }
  const entryTimes = data.entryTimes ?? (action === 'capture' ? data.preview?.previewDurationMs?.slice(1,3)
    : data.preview?.previewDurationMs?.slice(1,5));
  const loopTimes = data.loopTimes ?? (action === 'capture' ? data.preview?.holdLoopPreviewMs : []);
  if (entryTimes?.length !== (action === 'capture' ? 2 : 4) || loopTimes?.length !== (action === 'capture' ? 4 : 0)
    || ![...entryTimes,...loopTimes].every(ms=>Number.isInteger(ms)&&ms>0&&ms<=500)) {
    throw new Error('Invalid Spring bubble animation timing: '+path);
  }
  const folder = path.slice(0,path.lastIndexOf('/')+1);
  const frames = actionPhases[action].map((phase,index)=>{
    const {file,sha256,size}=data.frames[index];
    if (file !== folder+phase+'.png' || !/^[a-f0-9]{64}$/.test(sha256)
      || size?.[0] !== 256 || size?.[1] !== 256) throw new Error('Invalid Spring bubble animation frame: '+file);
    return {file,sha256,size};
  });
  return {schemaVersion:1,identity,groundTopLeftPx:[128,224],frames,entryTimes,loopTimes};
}

function frameNumber(times, age) {
  for (let index=0;index<times.length;index++) {
    if (age<times[index]) return index;
    age-=times[index];
  }
  return -1;
}

export function createIndependentBubbleMotion({fetchImpl=globalThis.fetch,createImage=()=>new globalThis.Image()}={}) {
  const clips=new Map();
  let pending;

  async function loadClip(id,action,path) {
    const response=await fetchImpl('./'+path);
    if(!response.ok) return;
    const {frames,entryTimes,loopTimes}=independentBubbleMotionClip(await response.json(),path);
    const images=await Promise.all(frames.map(async ({file})=>{
      const image=createImage();
      image.src='./'+file;
      await image.decode();
      if(image.naturalWidth!==256||image.naturalHeight!==256)throw new Error('Invalid bubble animation PNG dimensions');
      return image;
    }));
    clips.set(id+'/'+action,{images,entryTimes,loopTimes});
  }

  function load() {
    pending??=Promise.allSettled(Object.entries(INDEPENDENT_BUBBLE_MOTION).flatMap(([id,paths])=>
      Object.entries(paths).map(([action,path])=>loadClip(id,action,path))));
    return pending;
  }

  function draw(ctx,id,action,age,rootX,rootY,size,reducedMotion=false) {
    if(!Number.isFinite(age)||age<0||(reducedMotion&&action==='escape')) return false;
    const clip=clips.get(id+'/'+action);
    if(!clip) return false;
    let index=frameNumber(clip.entryTimes,age);
    if(action==='capture') {
      if(reducedMotion) index=1;
      else if(index<0) {
        const loopAge=age-clip.entryTimes.reduce((sum,ms)=>sum+ms,0);
        const total=clip.loopTimes.reduce((sum,ms)=>sum+ms,0);
        index=[1,2,1,3][frameNumber(clip.loopTimes,loopAge%total)];
      }
    }
    if(index<0) return false;
    ctx.drawImage(clip.images[index],rootX-size/2,rootY-size*224/256,size,size);
    return true;
  }

  return {load,draw};
}

export const independentBubbleMotion = createIndependentBubbleMotion();
