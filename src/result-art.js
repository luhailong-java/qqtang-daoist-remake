import {CLASSIC_CHARACTER_APPEARANCES} from './classic-character-identity.js';

const states=Object.freeze({
  victory:Object.freeze({id:'victory',label:'胜利',file:'assets/ui/spring-festival-v2/results/victory.png'}),
  draw:Object.freeze({id:'draw',label:'平局',file:'assets/ui/spring-festival-v2/results/draw.png'}),
  defeat:Object.freeze({id:'defeat',label:'再接再厉',file:'assets/ui/spring-festival-v2/results/defeat.png'})
});

export const SPRING_RESULT_MOTION = Object.freeze(Object.fromEntries(Object.keys(states).map(id =>
  [id, `assets/ui/spring-result-crest-motion-v1/${id}-preview.apng`])));

const characterOutcomes = ['victory', 'defeat'];
const characterIdentities = Object.entries(CLASSIC_CHARACTER_APPEARANCES).map(([id, appearance]) => [id, appearance.slug]);
const characterRoot = 'assets/characters/classics-result-poses-v1/';
export const SPRING_RESULT_CHARACTER_MANIFEST = characterRoot + 'manifest.json';
export const SPRING_RESULT_CHARACTER_TRANSITIONS = Object.freeze(Object.fromEntries(characterIdentities.map(([, identity]) =>
  [identity, `assets/characters/classics-${identity}-result-transitions-v1/manifest.json`])));
const matchesPair = (actual, [x, y]) => Array.isArray(actual) && actual.length === 2 && actual[0] === x && actual[1] === y;

function characterFramePaths(identity, outcome) {
  return [characterRoot + identity + '/' + outcome + '-01.png',
    SPRING_RESULT_CHARACTER_TRANSITIONS[identity].replace('manifest.json', outcome + '-mid.png'),
    characterRoot + identity + '/' + outcome + '-02.png'];
}

function checkedFrame(file, entry, durationMs) {
  if (entry?.file !== file || !/^[a-f0-9]{64}$/.test(entry.sha256)
    || !Number.isInteger(durationMs) || durationMs < 1 || durationMs > 1000) {
    throw new Error('Invalid Spring result character phase: ' + file);
  }
  return {file, sha256: entry.sha256, durationMs};
}

export function resultCharacterClips(source, transitions) {
  if (source?.schemaVersion !== 1 || !matchesPair(source.anchorTopLeftPx, [128, 224])) {
    throw new Error('Invalid Spring result character roots');
  }
  const clips = characterIdentities.flatMap(([characterId, identity]) => {
    const original = source.characters.filter(entry => entry.identity === identity);
    const transition = transitions[identity];
    const anchor = transition?.anchorTopLeftPx ?? transition?.groundAnchorTopLeftPx;
    if (original.length !== 1 || transition?.schemaVersion !== 1 || transition.identity !== identity
      || !matchesPair(anchor, [128, 224])) {
      throw new Error('Invalid Spring result character alignment: ' + identity);
    }
    return characterOutcomes.map(outcome => {
      const [firstPath, midPath, lastPath] = characterFramePaths(identity, outcome);
      const [first, last] = [1, 2].map(order => original[0].frames.find(frame => frame.outcome === outcome && frame.order === order));
      const middle = transition.frames.find(frame => (frame.outcome ?? frame.state) === outcome);
      if (!matchesPair(middle?.size ?? transition.canvasWH, [256, 256])
        || ![first, last].every(frame => frame?.width === 256 && frame.height === 256
          && matchesPair(frame.anchorTopLeftPx, [128, 224])
          && transition.preview.seamInputs.some(input => input.file === frame.file && input.sha256 === frame.sha256))) {
        throw new Error('Invalid Spring result character frame geometry: ' + identity);
      }
      const matchingPreview = transition.preview.animations?.find(clip => clip.phaseOrder?.[0] === outcome + '-01.png');
      const durations = matchingPreview?.previewDurationMs ?? transition.preview.frameMs ?? transition.preview.frameTimesMs;
      const frames = [first, middle, last].map((entry, index) =>
        checkedFrame([firstPath, midPath, lastPath][index], entry, durations?.[index]));
      return {characterId, outcome, frames};
    });
  });
  return {schemaVersion: 1, canvasWH: [256, 256], groundAnchorTopLeftPx: [128, 224], clips};
}

const resultCharacters = new Map();
const decodedFrames = new Set();
let resultCharacterLoad;

export function loadSpringResultCharacters() {
  resultCharacterLoad ??= (async () => {
    const response = await fetch('./' + SPRING_RESULT_CHARACTER_MANIFEST);
    if (!response.ok) return;
    const data = await response.json();
    if (data.schemaVersion !== 1 || !matchesPair(data.canvasWH, [256, 256])
      || !matchesPair(data.groundAnchorTopLeftPx, [128, 224]) || !Array.isArray(data.clips)) return;
    const clips = [];
    for (const [characterId, identity] of characterIdentities) for (const outcome of characterOutcomes) {
      const matches = data.clips.filter(clip => clip.characterId === characterId && clip.outcome === outcome);
      if (matches.length !== 1 || matches[0].frames?.length !== 3) continue;
      const frames = characterFramePaths(identity, outcome).map((file, index) =>
        checkedFrame(file, matches[0].frames[index], matches[0].frames[index].durationMs));
      clips.push({characterId, outcome, frames});
      resultCharacters.set(characterId + '/' + outcome, frames);
    }
    await Promise.allSettled(clips.flatMap(clip => clip.frames).map(async ({file}) => {
      const image = new Image();
      image.decoding = 'async';
      image.src = './' + file;
      await image.decode();
      if (image.naturalWidth === 256 && image.naturalHeight === 256) decodedFrames.add(file);
    }));
  })().catch(() => {});
  return resultCharacterLoad;
}

export function resultCharacterMarkup(characterId, outcome) {
  const frames = resultCharacters.get(characterId + '/' + outcome);
  if (!frames) return '';
  const [start, mid, final] = frames;
  const image = (phase, file) => `<img class="result-pose-${phase}" src="./${file}" width="256" height="256" alt="">`;
  if (!frames.every(frame => decodedFrames.has(frame.file))) {
    return `<span class="result-hero-pose" aria-hidden="true">${image('final', final.file)}</span>`;
  }
  return `<span class="result-hero-pose result-hero-motion" aria-hidden="true" style="--pose-start:${start.durationMs}ms;--pose-mid:${mid.durationMs}ms">${image('final', final.file)}${image('start', start.file)}${image('mid', mid.file)}</span>`;
}

// The authoritative winner selects the artwork; pending/invalid outcomes are not losses.
export function resultPresentation(winnerTeam,playerTeam,mode){
  if(!['red','blue'].includes(playerTeam))return null;
  if(winnerTeam==='draw')return states.draw;
  if(winnerTeam==='monsters'&&mode==='adventure')return states.defeat;
  if(!['red','blue'].includes(winnerTeam))return null;
  return states[winnerTeam===playerTeam?'victory':'defeat'];
}
