// Existing image-repository poses, exported on a shared 256px canvas.
// Every available clip is a client candidate; enabling it is an explicit caller choice.
import {CLASSIC_CHARACTER_APPEARANCES, matchesClassicCharacterFrame} from './classic-character-identity.js';
const aliases = Object.fromEntries(Object.entries(CLASSIC_CHARACTER_APPEARANCES).map(([id, appearance]) => [id, appearance.slug]));
const imageCache = new Map();
const pendingClips = new Map();
const MAX_CACHED_FRAMES = 48;
let manifest = null;
let manifestPromise = null;
let manifestError = null;
const idleFrames = new Map();
const runPoses = new Map();
const alternateRunPoses = new Map();
let idlePromise;
let runPosePromise;
const IDLE_MANIFEST = 'assets/characters/idle/v1/manifest.json';
const INDEPENDENT_IDLE_MANIFEST = 'assets/characters/classics-independent-battle-v1/manifest.json';
const INDEPENDENT_RUN_MANIFEST = 'assets/characters/classics-independent-run-v1/manifest.json';
const ALTERNATE_RUN_MANIFEST = 'assets/characters/classics-independent-run-v2/manifest.json';
const STEP_POSE_DURATION_MS = 150;

export function characterMotionId(id) { return aliases[id] || id; }

export function motionDirection(facing) {
  if (typeof facing === 'string') {
    const value = facing.toUpperCase();
    return ({ UP: 'N', RIGHT: 'E', DOWN: 'S', LEFT: 'W' })[value]
      || (['N', 'E', 'S', 'W'].includes(value) ? value : null);
  }
  if (!facing || (!facing.dx && !facing.dy)) return null;
  return Math.abs(facing.dx || 0) > Math.abs(facing.dy || 0)
    ? (facing.dx < 0 ? 'W' : 'E') : (facing.dy < 0 ? 'N' : 'S');
}

export async function loadCharacterMotion() {
  if (!manifestPromise) {
    manifestPromise = (async () => {
      const response = await fetch('./assets/characters/motion/manifest.json');
      if (!response.ok) throw new Error(`人物动作清单读取失败：${response.status}`);
      const data = await response.json();
      if (data.schemaVersion !== 1 || !data.characters) throw new Error('人物动作清单格式不支持');
      manifest = data;
      return data;
    })().catch(error => { manifestError = error; throw error; });
  }
  return manifestPromise;
}

export function characterMotionStatus(id) {
  if (!CLASSIC_CHARACTER_APPEARANCES[id] && !Object.values(CLASSIC_CHARACTER_APPEARANCES).some(appearance => appearance.slug === id)) return null;
  return manifest?.characters[characterMotionId(id)] || null;
}

export function characterMotionLoadError() { return manifestError; }

function loadPoses(path, target, independent) {
  return fetch('./' + path).then(async response => {
    if (!response.ok) return;
    const data = await response.json();
    if (data.schemaVersion !== 1 || !Array.isArray(data.frames)) return;
    for (const frame of data.frames) {
      if (!matchesClassicCharacterFrame(frame.characterId, frame)) continue;
      if (independent && (!['N', 'E', 'S', 'W'].includes(frame.direction)
        || frame.width !== 256 || frame.height !== 256 || frame.anchor?.[0] !== 128 || frame.anchor?.[1] !== 224
        || !frame.file.startsWith(path.slice(0, path.lastIndexOf('/') + 1)))) continue;
      target.set(`${frame.characterId}/${frame.direction}`, frame);
    }
    if (independent) await Promise.all([...target.values()].map(frame => loadFrame(frame.file)));
  }).catch(() => {});
}

export function loadCharacterIdle({independent = false} = {}) {
  idlePromise ??= loadPoses(independent ? INDEPENDENT_IDLE_MANIFEST : IDLE_MANIFEST, idleFrames, independent);
  return idlePromise;
}

export function loadIndependentRunPoses() {
  runPosePromise ??= Promise.all([
    loadPoses(INDEPENDENT_RUN_MANIFEST, runPoses, true),
    loadPoses(ALTERNATE_RUN_MANIFEST, alternateRunPoses, true),
  ]);
  return runPosePromise;
}

function clipFor(id, { action = 'run', direction = 'S', allowCandidate = false } = {}) {
  const character = characterMotionStatus(id);
  if (!character || (character.adoptionStatus === 'client_candidate' && !allowCandidate)) return null;
  const cardinal = motionDirection(direction);
  return cardinal ? character.clips[action]?.[cardinal] || null : null;
}

function touch(file, entry) {
  imageCache.delete(file);
  imageCache.set(file, entry);
  if (imageCache.size > MAX_CACHED_FRAMES) {
    for (const [key, cached] of imageCache) {
      if (imageCache.size <= MAX_CACHED_FRAMES) break;
      if (cached.ready) imageCache.delete(key);
    }
  }
}

function loadFrame(file) {
  const cached = imageCache.get(file);
  if (cached) { touch(file, cached); return cached.promise; }
  const image = new Image();
  image.decoding = 'async';
  const entry = { image, ready: false, promise: null };
  image.src = file;
  entry.promise = image.decode().then(() => {
    entry.ready = Boolean(image.naturalWidth);
    touch(file, entry);
    return entry.ready ? image : null;
  }).catch(() => { imageCache.delete(file); return null; });
  imageCache.set(file, entry);
  return entry.promise;
}

// Load only the requested action and direction. No diagonals are substituted or mirrored.
export async function preloadCharacterMotion(id, options = {}) {
  await loadCharacterMotion();
  const clip = clipFor(id, options);
  if (!clip) return null;
  const key = `${characterMotionId(id)}/${options.action || 'run'}/${motionDirection(options.direction || 'S')}`;
  if (!pendingClips.has(key)) {
    const request = (async () => {
      let cursor = 0;
      let complete = true;
      const worker = async () => {
        while (cursor < clip.frames.length) {
          const frame = clip.frames[cursor++];
          if (!await loadFrame(frame.file)) complete = false;
        }
      };
      await Promise.all(Array.from({ length: Math.min(4, clip.frames.length) }, worker));
      return complete;
    })().finally(() => pendingClips.delete(key));
    pendingClips.set(key, request);
  }
  return pendingClips.get(key);
}

// A descriptor may exist before its image is decoded. elapsedMs is supplied by the renderer;
// this module never advances gameplay or changes movement, collision or damage timing.
export function getCharacterMotionFrame(id, options = {}) {
  const clip = clipFor(id, options);
  if (!clip?.frames.length) return null;
  const elapsed = Number.isFinite(options.elapsedMs) ? Math.max(0, options.elapsedMs) : 0;
  const loop = options.loop ?? clip.loop;
  const phase = loop ? elapsed % clip.durationMs : Math.min(elapsed, clip.durationMs - 1);
  const index = Math.min(clip.frames.length - 1, Math.floor(phase / clip.frameMs));
  const frame = clip.frames[index];
  const cached = imageCache.get(frame.file);
  if (cached) touch(frame.file, cached);
  return {
    ...frame, index, image: cached?.ready ? cached.image : null,
    canvas: manifest.canvas, anchor: clip.anchor,
    durationMs: clip.durationMs, ended: !loop && elapsed >= clip.durationMs,
    sourceStatus: characterMotionStatus(id).sourceStatus,
    adoptionStatus: 'client_candidate', clientApproved: false,
  };
}

// x/y locate the fixed world root; size is the width AND height of the full source canvas.
// Return false for missing/not-yet-decoded clips so the caller can draw the original still.
export function drawCharacterMotion(ctx, id, x, y, size, options = {}) {
  if (!manifest) { void loadCharacterMotion().catch(() => {}); return false; }
  const frame = getCharacterMotionFrame(id, options);
  if (!frame || !(size > 0)) return false;
  // On a render tick load only the selected frame. Re-preloading every whole
  // clip can churn a bounded cache when several characters face different ways.
  if (!frame.image) { void loadFrame(frame.file); return false; }
  const scale = size / frame.canvas[0];
  ctx.drawImage(frame.image, x - frame.anchor[0] * scale, y - frame.anchor[1] * scale, size, size);
  return true;
}

// A directional still is the fallback while a matching run frame is unavailable.
export function drawCharacterIdle(ctx, id, facing, x, y, size) {
  const frame = idleFrames.get(`${id}/${motionDirection(facing) || 'S'}`);
  return drawPose(ctx, frame, x, y, size);
}

export function drawIndependentRunPose(ctx, id, facing, x, y, size, elapsedMs, phase = 0) {
  const direction = motionDirection(facing);
  if (!direction || !Number.isFinite(elapsedMs) || elapsedMs < 0 || elapsedMs >= STEP_POSE_DURATION_MS) return false;
  const slot = `${id}/${direction}`;
  if (phase === 1 && drawPose(ctx, alternateRunPoses.get(slot), x, y, size)) return true;
  return drawPose(ctx, runPoses.get(slot), x, y, size);
}

function drawPose(ctx, frame, x, y, size) {
  if (!frame || !(size > 0)) return false;
  const entry = imageCache.get(frame.file);
  if (!entry?.ready) { void loadFrame(frame.file); return false; }
  touch(frame.file, entry);
  const scale = size / frame.width;
  ctx.drawImage(entry.image, x - frame.anchor[0] * scale, y - frame.anchor[1] * scale, size, size);
  return true;
}
