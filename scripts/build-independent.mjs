import {createHash} from 'node:crypto';
import {lstat,mkdir,mkdtemp,readFile,realpath,rename,rm,writeFile} from 'node:fs/promises';
import path from 'node:path';
import {CLASSIC_CHARACTER_APPEARANCES,CLASSIC_PROFILE_PORTRAITS,matchesClassicCharacterFrame} from '../src/classic-character-identity.js';
import {SPRING_INTERFACE_ART,SPRING_WARDROBE_ART,SPRING_WARDROBE_FOLDER} from '../src/spring-interface-art.js';
import {
  SPRING_RESULT_MOTION,SPRING_RESULT_CHARACTER_MANIFEST,SPRING_RESULT_CHARACTER_TRANSITIONS,resultCharacterClips,
} from '../src/result-art.js';
import {SPRING_BATTLE_EFFECT_MANIFESTS,battleEffectClips} from '../src/spring-battle-effects.js';
import {INDEPENDENT_BATTLE_TIMELINE_MANIFEST,independentBattleTimelines} from '../src/character-motion.js';
import {SPRING_MONSTER_MOTION_MANIFESTS,springMonsterMotionFrames} from '../src/render-battle-art.js';
import {INDEPENDENT_BUBBLE_MOTION,independentBubbleMotionClip} from '../src/trapped-art.js';
import {INDEPENDENT_GAMEPLAY_POSE_MANIFESTS,independentGameplayPoseClip} from '../src/character-actions.js';

const root=await realpath(path.resolve(import.meta.dirname,'..'));
const output=path.join(root,'dist-independent');
const listFile='release-file-list.json';
const {files}=JSON.parse(await readFile(path.join(root,listFile),'utf8'));
const allowed=new Set(Array.isArray(files)?files:[]);
const resultAnimations=new Set(Object.values(SPRING_RESULT_MOTION));
const springBossArrival='assets/creatures/spring-festival-boss-arrival-v1/manifest.json';
const springMonsterMotion=Object.values(SPRING_MONSTER_MOTION_MANIFESTS).flatMap(clips=>Object.values(clips));
const springBubbleMotion=Object.values(INDEPENDENT_BUBBLE_MOTION).flatMap(clips=>Object.values(clips));
const fixedFiles=new Set(['index.html','启动灵葫大作战.cmd','package.json',listFile,'scripts/serve-independent.mjs',
  'server/app.mjs','server/independent-map-catalog.mjs']);
const runtimeJson=new Set(['assets/art.json','assets/audio/original-v1/manifest.json',
  'assets/effects/bubbles/manifest.json','assets/effects/flames/manifest.json',
  'assets/effects/states/manifest.json','assets/items/battlefield/art.json',
  'assets/maps/exploration/creatures/art.json','assets/runtime/battle-props-20261112/manifest.json',
  'assets/effects/spring-festival-v1/manifest.json','assets/creatures/spring-festival-v1/manifest.json',
  'assets/characters/classics-independent-battle-v1/manifest.json',
  'assets/characters/classics-independent-run-v1/manifest.json',
  'assets/characters/classics-independent-run-v2/manifest.json',
  'assets/characters/classics-independent-hurt-v1/manifest.json',
  'assets/effects/spring-festival-player-events-v1/manifest.json',
  'assets/characters/classics-independent-trapped-v1/manifest.json',springBossArrival,
  INDEPENDENT_BATTLE_TIMELINE_MANIFEST,SPRING_RESULT_CHARACTER_MANIFEST,
  ...Object.values(INDEPENDENT_GAMEPLAY_POSE_MANIFESTS),
  ...Object.values(SPRING_BATTLE_EFFECT_MANIFESTS),...springMonsterMotion,...springBubbleMotion]);
const forbidden=/qqtang|native-client|provenance|references?|candidates?|source-(?:decoded|preview)|\b(?:native|legacy|backup|history)\b/i;
const isRuntimeFile=file=>typeof file==='string' && !forbidden.test(file)
  && (fixedFiles.has(file) || runtimeJson.has(file) || resultAnimations.has(file) || /^src\/[a-z0-9-]+\.(?:js|css)$/.test(file)
    || /^assets\/(?:[a-z0-9-]+\/)+[a-z0-9][a-z0-9-]*\.(?:png|wav)$/.test(file));
if(!Array.isArray(files)||allowed.size!==files.length||!files.every(isRuntimeFile)
    ||[...fixedFiles,...runtimeJson].some(file=>!allowed.has(file))){
  throw new Error('Invalid independent runtime file list');
}

async function readSource(file){
  const target=path.join(root,file);
  if(!(await lstat(target)).isFile()||await realpath(target)!==target)throw new Error('Invalid input file: '+file);
  return readFile(target);
}

const readJson=async file=>JSON.parse((await readSource(file)).toString('utf8'));
const hashChecks=new Map();
function trackAsset(file,sha256){
  if(!allowed.has(file)||!/^[a-f0-9]{64}$/.test(sha256))throw new Error('Unlisted or invalid runtime asset: '+file);
  if(hashChecks.has(file)&&hashChecks.get(file)!==sha256)throw new Error('Conflicting asset hashes: '+file);
  hashChecks.set(file,sha256);
  return file;
}
function select(items,key,value){
  const matches=items.filter(item=>item[key]===value);
  if(matches.length!==1)throw new Error('Expected one runtime entry for '+key+' '+value);
  return matches[0];
}
function imageFields(entry){
  const {file,sha256,width,height}=entry;
  return {file:trackAsset(file,sha256),sha256,width,height};
}
async function selectedImages(file,key,idField,ids,entryFields=[]){
  const source=await readJson(file);
  const entries=ids.map(id=>{
    const entry=select(source[key],idField,id);
    return {...imageFields(entry),[idField]:id,...Object.fromEntries(entryFields.map(field=>[field,entry[field]]))};
  });
  return {schemaVersion:1,[key]:entries};
}
async function selectedFrames(file,key,entries){
  const source=await readJson(file);
  const selected=entries.map(([sourceResource,frameIndex])=>{
    const resource=select(source[key],'sourceResource',sourceResource);
    const frame=select(resource.frames,'frameIndex',frameIndex);
    if(frame.empty)throw new Error('Unexpected empty runtime frame: '+sourceResource);
    return {sourceResource,frames:[{...imageFields(frame),frameIndex}]};
  });
  return {schemaVersion:1,[key]:selected};
}
async function selectedAudio(file){
  const source=await readJson(file);
  return {schemaVersion:1,pieces:source.pieces.map(({cue,file,sha256})=>({cue,file:trackAsset(file,sha256),sha256}))};
}
function validateBytes(file,bytes){
  if(/\.a?png$/.test(file)&&!bytes.subarray(0,8).equals(Buffer.from('89504e470d0a1a0a','hex')))throw new Error('Expected a local PNG, not a pointer: '+file);
  if(file.endsWith('.wav')&&(bytes.toString('ascii',0,4)!=='RIFF'||bytes.toString('ascii',8,12)!=='WAVE'))throw new Error('Expected a local WAV, not a pointer: '+file);
  if(hashChecks.has(file)&&createHash('sha256').update(bytes).digest('hex')!==hashChecks.get(file))throw new Error('Runtime asset hash mismatch: '+file);
  if(file.endsWith('.css')){
    for(const [,relative] of bytes.toString('utf8').matchAll(/url\(\s*['"]?(\.\.\/assets\/[a-z0-9_./-]+)/gi)){
      const asset=path.posix.join(path.posix.dirname(file),relative);
      if(!allowed.has(asset))throw new Error('CSS uses an unlisted runtime file: '+asset);
    }
  }
}
async function removeBuildDirectory(directory){
  const info=await lstat(directory).catch(error=>{
    if(error.code==='ENOENT')return null;
    throw error;
  });
  if(!info)return;
  if(path.dirname(directory)!==root||!info.isDirectory()||await realpath(directory)!==directory
      ||(directory!==output&&!/^\.dist-independent-[a-z0-9]+$/i.test(path.basename(directory)))){
    throw new Error('Invalid independent output directory: '+directory);
  }
  await rm(directory,{recursive:true,force:true});
}

const index=(await readSource('index.html')).toString('utf8');
if(!index.includes('</head>')||index.includes('name="linghu-build"'))throw new Error('Invalid independent preview entry');
const art=await readJson('assets/art.json');
for(const key of ['characters','tiles','pickups','effects']){
  for(const entry of art[key].assets.filter(Boolean))trackAsset(entry.file.replace(/^\.\//,''),entry.sha256);
}
const spring=await readJson('assets/ui/spring-festival-v1/manifest.json');
const arenaFloor=await readJson('assets/ui/spring-festival-v1/arena/master-v1.png.generation.json');
for(const {file,sha256} of [spring.courtyard.master,...spring.exports,arenaFloor])trackAsset(file,sha256);
const bossArrival=await readJson(springBossArrival);
const bossFrames=bossArrival.exports.map(({file,sha256,previewDurationMs})=>({
  file:trackAsset(file,sha256),sha256,previewDurationMs,
}));
if(bossFrames.length!==4||bossFrames.reduce((time,frame)=>time+frame.previewDurationMs,0)!==540){
  throw new Error('Expected four authored Spring boss arrival frames in the 540 ms timeline');
}
const springUi='assets/ui/spring-festival-v2';
const [springControls,springHud,springResults,springRoomStates,...springScenes]=await Promise.all([
  readJson(springUi+'/controls/manifest.json'),
  readJson(springUi+'/hud/manifest.json'),
  readJson(springUi+'/results/manifest.json'),
  readJson(springUi+'/room-states/manifest.json'),
  ...['lobby','room','shop'].map(scene=>readJson(springUi+'/scenes/'+scene+'/master-v1.png.generation.json')),
]);
for(const {file,sha256} of [...springControls.controls,...springResults.exports,...springScenes])trackAsset(file,sha256);
const clipManifest=await readJson('assets/ui/spring-result-crest-motion-v1/manifest.json');
for(const [id,file] of Object.entries(SPRING_RESULT_MOTION)){
  const {animation,stillAndReducedMotion}=select(clipManifest.clips,'id',id);
  const still=select(springResults.exports,'file',stillAndReducedMotion.file);
  if(animation.file!==file||animation.playCount!==1||still.sha256!==stillAndReducedMotion.sha256){
    throw new Error('Result animation differs from its supported static crest: '+id);
  }
  trackAsset(file,animation.sha256);
}
for(const {file,sha256} of springHud.exports)trackAsset(springUi+'/hud/'+file,sha256);
for(const {file,sha256} of springRoomStates.exports)trackAsset(springUi+'/room-states/'+file,sha256);
const springInterface='assets/ui/spring-festival-v3';
const currentSpring=await Promise.all(['forms/manifest.json','scoreboard/manifest.json','illustrations.json']
  .map(file=>readJson(springInterface+'/'+file)));
for(const {file,sha256} of currentSpring.flatMap(group=>group.exports))trackAsset(file,sha256);
const springFestival=await Promise.all(['room-signals','court-props']
  .map(group=>readJson('assets/ui/spring-festival-v4/'+group+'/manifest.json')));
for(const {file,sha256} of springFestival.flatMap(group=>group.exports))trackAsset(file,sha256);
const springDialog=await readJson('assets/ui/spring-festival-v5/dialog/manifest.json');
for(const {file,sha256} of springDialog.exports)trackAsset(file,sha256);
const springPause=await readJson('assets/ui/spring-festival-pause-v1/manifest.json');
for(const id of ['resume','wait']){
  const {file,sha256}=select(springPause.exports,'id',id);
  trackAsset(file,sha256);
}
const settingsAssets={
  slider:['volume-track','volume-thumb'],danger:['leave-danger'],toast:['toast'],
};
for(const [group,ids] of Object.entries(settingsAssets)){
  const manifest=await readJson(`assets/ui/spring-festival-settings-v1/${group}/manifest.json`);
  for(const id of ids){
    const {file,sha256}=select(manifest.exports,'id',id);
    trackAsset(file,sha256);
  }
}
for(const {file,sha256} of Object.values(CLASSIC_PROFILE_PORTRAITS))trackAsset(file,sha256);
for(const [folder,key,icons] of SPRING_INTERFACE_ART){
  const prefix=`assets/ui/${folder}/`;
  const manifest=await readJson(prefix+'manifest.json');
  for(const icon of Object.values(icons)){
    const file=`${prefix}${icon}.png`;
    trackAsset(file,select(manifest[key],'file',file).sha256);
  }
}
const wardrobe=await readJson(SPRING_WARDROBE_FOLDER+'manifest.json');
for(const [identity,looks] of Object.entries(SPRING_WARDROBE_ART)){
  for(const skin of ['sunset','moon']){
    const frame=select(wardrobe.frames,'file',looks[skin]);
    if(frame.identity!==identity||frame.skin!==skin||frame.width!==512||frame.height!==512){
      throw new Error('Wardrobe asset differs from its appearance contract: '+looks[skin]);
    }
    trackAsset(frame.file,frame.sha256);
  }
}
const springMotionGroups={
  'spring-readiness-motion-v1':['frames',['ready-still','not-ready-still','ready-ack','ready-settle','cancel-ack','cancel-settle']],
  'spring-reconnect-motion-v1':['frames',['online-still','reconnecting-still','retry-n','retry-se','retry-sw','online-ack']],
  'spring-room-host-handoff-v1':['sharedSpritesAt160Canvas',['arrival','contact','settle','host-still']],
  'spring-toast-ornament-motion-v1':['frames',['enter','hold','exit']],
  'spring-wave-banner-motion-v1':['frames',['01-folded','02-unfurl','03-settled']],
  'spring-adventure-wave-badges-v1':['exports',['wave-1','wave-2','wave-3']],
};
for(const [folder,[key,ids]] of Object.entries(springMotionGroups)){
  const prefix='assets/ui/'+folder+'/';
  const manifest=await readJson(prefix+'manifest.json');
  for(const id of ids){
    const file=prefix+id+'.png';
    trackAsset(file,select(Object.values(manifest[key]),'file',file).sha256);
  }
}
const idleFile='assets/characters/classics-independent-battle-v1/manifest.json';
const runFile='assets/characters/classics-independent-run-v1/manifest.json';
const alternateRunFile='assets/characters/classics-independent-run-v2/manifest.json';
const trappedFile='assets/characters/classics-independent-trapped-v1/manifest.json';
const hurtFile='assets/characters/classics-independent-hurt-v1/manifest.json';
const cueFile='assets/effects/spring-festival-player-events-v1/manifest.json';
const rosterFile='assets/ui/spring-festival-battle-status-v1/manifest.json';
async function selectedPoses(file) {
  const {frames,schemaVersion}=await readJson(file);
  if (schemaVersion!==1 || !Array.isArray(frames) || !frames.length) {
    throw new Error('Spring character artwork missing: '+file);
  }
  const prefix=path.posix.dirname(file)+'/';
  const byHero=new Map();
  const published=frames.map(frame=>{
    const {characterId,appearanceIdentity,direction,width,height,anchor}=frame;
    if (!matchesClassicCharacterFrame(characterId, frame) || !['N','E','S','W'].includes(direction)
        || width!==256 || height!==256 || anchor?.[0]!==128 || anchor?.[1]!==224
        || !frame.file.startsWith(prefix)){
      throw new Error('Invalid Spring character frame: '+frame.file);
    }
    const seen=byHero.get(characterId)??new Set();
    if (seen.has(direction)) throw new Error('Duplicate Spring character direction');
    seen.add(direction);byHero.set(characterId,seen);
    return {...imageFields(frame),characterId,appearanceIdentity,direction,anchor};
  });
  if (Object.keys(CLASSIC_CHARACTER_APPEARANCES).some(id=>byHero.get(id)?.size!==4)){
    throw new Error('Incomplete Spring character direction set: '+file);
  }
  return {schemaVersion:1,frames:published};
}
const [publishedIdle,publishedRun,publishedAlternateRun]=await Promise.all([selectedPoses(idleFile),selectedPoses(runFile),selectedPoses(alternateRunFile)]);
const firstRunDigests=new Map(publishedRun.frames.map(frame=>[`${frame.characterId}/${frame.direction}`,frame.sha256]));
if(publishedAlternateRun.frames.some(frame=>frame.sha256===firstRunDigests.get(`${frame.characterId}/${frame.direction}`))){
  throw new Error('Alternate run cycle reuses the first stride image');
}
const playableIds=Object.keys(CLASSIC_CHARACTER_APPEARANCES);
async function selectedCharacterState(file,state){
  const source=await readJson(file);
  if(source.schemaVersion!==1||source.state!==state||!Array.isArray(source.frames)||source.frames.length!==playableIds.length){
    throw new Error('Incomplete Spring character state: '+state);
  }
  const frames=playableIds.map(characterId=>{
    const frame=select(source.frames,'characterId',characterId);
    const expected=path.posix.dirname(file)+'/'+CLASSIC_CHARACTER_APPEARANCES[characterId].slug+'.png';
    if(!matchesClassicCharacterFrame(characterId,frame)||frame.file!==expected||frame.width!==256||frame.height!==256){
      throw new Error('Invalid Spring character state frame: '+frame.file);
    }
    const entry={...imageFields(frame),characterId,appearanceIdentity:frame.appearanceIdentity};
    if(state==='hurt'){
      if(frame.anchor?.[0]!==128||frame.anchor?.[1]!==224)throw new Error('Invalid hurt anchor: '+frame.file);
      entry.anchor=frame.anchor;
    }
    return entry;
  });
  return {schemaVersion:1,state,frames};
}
function validateCueExports(manifest,file,size){
  for(const entry of manifest.exports){
    if(entry.file!==path.posix.dirname(file)+'/'+entry.id+'.png'||entry.width!==size||entry.height!==size){
      throw new Error('Invalid Spring status art: '+entry.file);
    }
  }
}
const [publishedTrapped,publishedHurt,publishedCues,rosterIcons]=await Promise.all([
  selectedCharacterState(trappedFile,'trapped'),selectedCharacterState(hurtFile,'hurt'),
  selectedImages(cueFile,'exports','id',['damage','rescued','respawn']),
  selectedImages(rosterFile,'exports','id',['trapped','respawn','departed','carrying','active']),
]);
validateCueExports(publishedCues,cueFile,256);
validateCueExports(rosterIcons,rosterFile,96);
const publishedEffects=await Promise.all(Object.entries(SPRING_BATTLE_EFFECT_MANIFESTS).map(async ([group,file])=>{
  const clips=battleEffectClips(group,await readJson(file));
  for(const clip of clips)for(const frame of clip.frames)trackAsset(frame.file,frame.sha256);
  return [file,{schemaVersion:1,clips}];
}));
const publishedHeroTimelines=independentBattleTimelines(await readJson(INDEPENDENT_BATTLE_TIMELINE_MANIFEST));
for(const clip of publishedHeroTimelines.clips)for(const frame of clip.frames)trackAsset(frame.file,frame.sha256);
const publishedMonsters=await Promise.all(springMonsterMotion.map(async file=>{
  const clip=springMonsterMotionFrames(await readJson(file),file);
  for(const frame of clip.frames)trackAsset(frame.file,frame.sha256);
  return [file,clip];
}));
const publishedBubbleMotion=await Promise.all(springBubbleMotion.map(async file=>{
  const clip=independentBubbleMotionClip(await readJson(file),file);
  for(const frame of clip.frames)trackAsset(frame.file,frame.sha256);
  return [file,clip];
}));
const resultTransitionSources=Object.fromEntries(await Promise.all(
  Object.entries(SPRING_RESULT_CHARACTER_TRANSITIONS).map(async ([identity,path])=>[identity,await readJson(path)]),
));
const publishedResultCharacters=resultCharacterClips(await readJson(SPRING_RESULT_CHARACTER_MANIFEST),resultTransitionSources);
for(const clip of publishedResultCharacters.clips)for(const frame of clip.frames)trackAsset(frame.file,frame.sha256);
const publishedGameplayPoses=await Promise.all(Object.entries(INDEPENDENT_GAMEPLAY_POSE_MANIFESTS).map(async ([action,file])=>{
  const clip=independentGameplayPoseClip(action,await readJson(file));
  for(const frame of clip.frames)trackAsset(frame.file,frame.sha256);
  return [file,clip];
}));
const tutorialArt='assets/native-client-ui/spring-tutorial-bubble-art-v1/';
const tutorial=await readJson(tutorialArt+'manifest.json');
const tutorialImages=new Map();
for(const id of ['01-bubble-and-escape','02-team-rescue','03-needle-escape']){
  const page=select(tutorial.pages,'id',id);
  if(page.file!==tutorialArt+id+'.png')throw new Error('Unexpected tutorial art '+id);
  tutorialImages.set(trackAsset('assets/ui/spring-tutorial/'+id+'.png',page.sha256),page.file);
}
const entryArt='assets/ui/spring-festival-entry-controls-v1/';
const [startupArt,loadingArt]=await Promise.all([
  readJson(entryArt+'startup/manifest.json'),readJson(entryArt+'loading/manifest.json'),
]);
for(const id of ['4x3','16x9','20x9']){
  const file=entryArt+'startup/startup-'+id+'.png';
  trackAsset(file,select(startupArt.outputs,'file',file).sha256);
}
for(const part of ['track','fill']){
  const file=entryArt+'loading/progress-'+part+'.png';
  trackAsset(file,select(loadingArt.exports,'file',file).sha256);
}
const independentEntry=index.replace('</head>','<meta name="linghu-build" content="independent"></head>')
  .replace('<div id="app"></div>',`<div id="app"><section class="spring-startup" aria-label="灵葫大作战正在载入">
    <picture class="spring-startup-scene">
      <source media="(min-aspect-ratio: 2/1)" srcset="./${entryArt}startup/startup-20x9.png">
      <source media="(min-aspect-ratio: 3/2)" srcset="./${entryArt}startup/startup-16x9.png">
      <img src="./${entryArt}startup/startup-4x3.png" alt="" width="800" height="600" fetchpriority="high">
    </picture>
    <div class="spring-startup-status"><h1>灵葫大作战</h1><label for="spring-startup-progress">载入游戏</label>
    <progress id="spring-startup-progress" value="0" max="1"></progress></div>
  </section></div>`);
const generated=new Map([
  ['index.html',independentEntry],
  ['package.json',{name:'linghu-independent-preview',private:true,type:'module',
    scripts:{start:'node scripts/serve-independent.mjs'},engines:{node:'>=22'}}],
  ['assets/audio/original-v1/manifest.json',await selectedAudio('assets/audio/original-v1/manifest.json')],
  ['assets/items/battlefield/art.json',await selectedImages('assets/items/battlefield/art.json','pieces','sceneId',[1,2,3])],
  ['assets/maps/exploration/creatures/art.json',await selectedImages('assets/maps/exploration/creatures/art.json',
    'masters','entityId',[30000,30006],['projectOriginalChineseIdentityName'])],
  ['assets/effects/bubbles/manifest.json',await selectedFrames('assets/effects/bubbles/manifest.json','clips',[['bomb1_stand',0]])],
  ['assets/effects/flames/manifest.json',await selectedFrames('assets/effects/flames/manifest.json','resources',[['flame10_stand',0]])],
  ['assets/effects/states/manifest.json',await selectedFrames('assets/effects/states/manifest.json','resources',
    [['magic3',2],['magic40',0],['magic41',0]])],
  ['assets/effects/spring-festival-v1/manifest.json',await selectedImages(
    'assets/effects/spring-festival-v1/manifest.json','exports','id',['burst','held-shield'])],
  ['assets/creatures/spring-festival-v1/manifest.json',await selectedImages(
    'assets/creatures/spring-festival-v1/manifest.json','exports','id',['normal','boss'])],
  [springBossArrival,{schemaVersion:1,canvasWH:bossArrival.canvasWH,groundAnchorXY:bossArrival.groundAnchorXY,exports:bossFrames}],
  [idleFile,publishedIdle],
  [runFile,publishedRun],
  [alternateRunFile,publishedAlternateRun],
  [trappedFile,publishedTrapped],
  [hurtFile,publishedHurt],
  [cueFile,publishedCues],
  [INDEPENDENT_BATTLE_TIMELINE_MANIFEST,publishedHeroTimelines],
  ...publishedEffects,
  ...publishedMonsters,
  ...publishedBubbleMotion,
  [SPRING_RESULT_CHARACTER_MANIFEST,publishedResultCharacters],
  ...publishedGameplayPoses,
  ['assets/runtime/battle-props-20261112/manifest.json',await selectedImages('assets/runtime/battle-props-20261112/manifest.json',
    'pieces','slot',['needle','shield','bun'])],
]);

const temporary=await mkdtemp(path.join(root,'.dist-independent-'));
try{
  const writes=await Promise.allSettled(files.map(async file=>{
    const target=path.join(temporary,file);
    let bytes;
    if(generated.has(file)){
      const content=generated.get(file);
      bytes=typeof content==='string'?content:JSON.stringify(content,null,2)+'\n';
    }else{
      bytes=await readSource(tutorialImages.get(file)??file);
      validateBytes(file,bytes);
    }
    await mkdir(path.dirname(target),{recursive:true});
    await writeFile(target,bytes);
  }));
  const failure=writes.find(result=>result.status==='rejected');
  if(failure)throw failure.reason;
  await removeBuildDirectory(output);
  await rename(temporary,output);
}finally{
  await removeBuildDirectory(temporary);
}
console.log('独立预览包已生成 '+output+'（'+files.length+' 个文件）');
