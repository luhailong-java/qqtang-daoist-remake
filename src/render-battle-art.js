// Animation frames follow the game clock. Presentation never mutates game state.
const MANIFESTS = Object.freeze({
  pickups: 'assets/items/battlefield/art.json',
  creatures: 'assets/maps/exploration/creatures/art.json',
  bubbles: 'assets/effects/bubbles/manifest.json',
  flames: 'assets/effects/flames/manifest.json',
  states: 'assets/effects/states/manifest.json',
  props: 'assets/runtime/battle-props-20261112/manifest.json',
  springEffects: 'assets/effects/spring-festival-v1/manifest.json',
  springCreatures: 'assets/creatures/spring-festival-v1/manifest.json',
  springBossArrival: 'assets/creatures/spring-festival-boss-arrival-v1/manifest.json',
});
const springMonsterManifest = name => `assets/creatures/spring-festival-${name}-v1/manifest.json`;
export const SPRING_MONSTER_MOTION_MANIFESTS = Object.freeze({
  normal: Object.freeze({walk: springMonsterManifest('normal-animation'), hit: springMonsterManifest('normal-hit'),
    defeat: springMonsterManifest('normal-defeat'), bump: springMonsterManifest('normal-bump')}),
  boss: Object.freeze({walk: springMonsterManifest('boss-movement'), hit: springMonsterManifest('boss-hit'),
    defeat: springMonsterManifest('boss-defeat'), bump: springMonsterManifest('boss-bump')}),
});
const PICKUP_SCENES = Object.freeze({capacity: 1, range: 2, speed: 3});
// These are original appearances for the synthetic draft waves, not native wave/entity assignments.
const DRAFT_SKINS = Object.freeze({ordinary: 30000, boss: 30006});
const CONTENT_RECTS = Object.freeze({
  30000: Object.freeze([247, 84, 823, 1041]),
  30006: Object.freeze([57, 138, 1181, 1014]),
});
const RESCUE_CUE_DURATION_MS = 320;
const safePath = value => typeof value === 'string' && value.startsWith('assets/')
  && !value.includes('..') && !/[\\?#:\u0000-\u001f]/.test(value);

function asset(entry, manifest, extra = {}) {
  if (!safePath(entry.file) || !entry.file.endsWith('.png') || !/^[a-f0-9]{64}$/.test(entry.sha256 || '')
      || ![entry.width, entry.height].every(n => Number.isInteger(n) && n > 0 && n <= 8192)) {
    throw new Error(`Invalid painted candidate in ${manifest}`);
  }
  const rect = extra.rect || [0, 0, entry.width, entry.height];
  if (rect.some(n => !Number.isFinite(n)) || rect[0] < 0 || rect[1] < 0 || rect[2] <= 0 || rect[3] <= 0
      || rect[0] + rect[2] > entry.width || rect[1] + rect[3] > entry.height) throw new Error('Invalid content rectangle');
  return Object.freeze({file: entry.file, sha256: entry.sha256, width: entry.width, height: entry.height,
    manifest, generationRecord: entry.generationRecord || entry.derivedFrom?.generationRecord || null,
    provenanceRecord: entry.provenanceRecord || (entry.derivedFrom ? entry.file + '.provenance.json' : null),
    sourceRecord: entry.sourceRecord || entry.sourceReferenceRecord || entry.identityMappingRecord || null,
    sourceFrame: entry.sourceFirstFrame || entry.sourceFrame || null,
    representation: 'static-painted-client-candidate', sourceTimingMs: null, visualAccepted: false,
    ...extra, rect: Object.freeze([...rect])});
}

export function springMonsterMotionFrames(data, path) {
  const {canvasWH, groundAnchorXY, schemaVersion} = data;
  const entries = data.frames ?? data.exports;
  const prefix = path.slice(0, path.lastIndexOf('/') + 1);
  if (schemaVersion !== 1 || canvasWH?.[0] !== 384 || canvasWH?.[1] !== 384
    || groundAnchorXY?.[0] !== 192 || groundAnchorXY?.[1] !== 361
    || !Array.isArray(entries) || entries.length !== 4) {
    throw new Error('Invalid Spring monster motion contract: ' + path);
  }
  const frames = entries.map(entry => {
    const {file, sha256} = entry;
    const durationMs = entry.durationMs ?? entry.previewDurationMs;
    if (!safePath(file) || !file.startsWith(prefix) || !/^[a-z]+-[0-9]+\.png$/.test(file.slice(prefix.length))
      || !/^[a-f0-9]{64}$/.test(sha256) || !Number.isInteger(durationMs) || durationMs < 1 || durationMs > 700
      || (entry.groundAnchorXY && (entry.groundAnchorXY[0] !== 192 || entry.groundAnchorXY[1] !== 361))) {
      throw new Error('Invalid Spring monster motion frame: ' + path);
    }
    return {file, sha256, durationMs};
  });
  if (new Set(frames.map(frame => frame.file)).size !== frames.length) {
    throw new Error('Duplicate Spring monster motion frame: ' + path);
  }
  return {schemaVersion: 1, canvasWH: [384, 384], groundAnchorXY: [192, 361], frames};
}

function springEncounter(game) {
  return game?.map === 'spring-lantern-court' && game.mapKind === 'draft-map' && game.mode === 'adventure';
}

function isSpringMonster(game, monster) {
  return springEncounter(game) && monster.entityId == null && monster.sourceEntityId == null
    && /^wave-\d+-monster-\d+$/.test(monster.id);
}

export function observeSpringMonsterMotion(game, history, now, reducedMotion = false) {
  const result = new Map();
  if (!springEncounter(game)) return result;
  const contact = new Map(), defeat = new Map();
  for (const event of game.events) {
    if (event.type === 'damage' && event.by) contact.set(event.by, event.time);
    if (event.type === 'monster-defeated' && event.monsterId) defeat.set(event.monsterId, event.time);
  }
  const present = new Set();
  for (const monster of game.monsters) {
    if (!isSpringMonster(game, monster)) continue;
    present.add(monster.id);
    let previous = history.get(monster.id);
    if (!previous) {
      previous = {x: monster.x, y: monster.y, hp: monster.hp, walkAt: -Infinity, hitAt: -Infinity, finishAt: null};
      history.set(monster.id, previous);
    }
    if (monster.x !== previous.x || monster.y !== previous.y) previous.walkAt = game.time;
    if (monster.hp < previous.hp) previous.hitAt = game.time;
    Object.assign(previous, {x: monster.x, y: monster.y, hp: monster.hp});
    if (game.status === 'finished') previous.finishAt ??= now;
    const defeatAge = game.time - (defeat.get(monster.id) ?? Infinity)
      + (previous.finishAt === null ? 0 : Math.max(0, now - previous.finishAt));
    const stages = !monster.alive ? [['defeat', defeatAge]] : [
      ['hit', game.time - previous.hitAt],
      ['bump', game.time - (contact.get(monster.id) ?? Infinity)],
      ['walk', game.time - previous.walkAt],
    ];
    result.set(monster.id, {stages, reducedMotion});
  }
  for (const id of history.keys()) if (!present.has(id)) history.delete(id);
  return result;
}

export function createBattleArtRuntime({fetchImpl = globalThis.fetch,
  createImage = () => new globalThis.Image(), springFestival = false} = {}) {
  const pickups = new Map(), creatures = new Map(), props = new Map(), images = new Map(), errors = [];
  const spring = new Map();
  const springMonsterMotions = new Map();
  let bossArrival = [];
  let bubble = null, blast = null, heldShield = null, rescueLower = null, rescueUpper = null, loading;

  async function read(manifest, apply) {
    try {
      const response = await fetchImpl('./' + manifest);
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const data = await response.json();
      if (data.schemaVersion !== 1) throw new Error('Unsupported schema');
      apply(data);
    } catch (error) { errors.push({manifest, message: String(error.message || error)}); }
  }
  function readSpring(manifest, ids) {
    return read(manifest, ({exports}) => {
      for (const id of ids) {
        const matches = exports.filter(entry => entry.id === id);
        if (matches.length !== 1) {
          errors.push({manifest, message: 'Invalid Spring Festival slot: ' + id});
          continue;
        }
        try { spring.set(id, asset(matches[0], manifest)); }
        catch (error) { errors.push({manifest, message: error.message}); }
      }
    });
  }
  function load() {
    loading ??= Promise.all([
      ...(springFestival ? [
        readSpring(MANIFESTS.springEffects, ['burst', 'held-shield']),
        readSpring(MANIFESTS.springCreatures, ['normal', 'boss']),
        ...Object.entries(SPRING_MONSTER_MOTION_MANIFESTS).flatMap(([role, motions]) =>
          Object.entries(motions).map(([motion, manifest]) => read(manifest, data => {
            const {frames} = springMonsterMotionFrames(data, manifest);
            const descriptors = frames.map(entry => asset({...entry, width: 384, height: 384}, manifest,
              {durationMs: entry.durationMs}));
            springMonsterMotions.set(role + '/' + motion, descriptors);
          }))),
        read(MANIFESTS.springBossArrival, ({exports,canvasWH,groundAnchorXY}) => {
          const [width,height] = canvasWH;
          if (width!==384 || height!==384 || groundAnchorXY?.[0]!==192 || groundAnchorXY?.[1]!==361
              || exports.length!==4) throw new Error('Invalid Spring boss arrival geometry');
          bossArrival = exports.map(entry => {
            const durationMs = entry.previewDurationMs;
            if (!Number.isInteger(durationMs) || durationMs<=0 || durationMs>700) {
              throw new Error('Invalid Spring boss arrival timing');
            }
            return asset({...entry,width,height},MANIFESTS.springBossArrival,{durationMs});
          });
        }),
      ] : []),
      read(MANIFESTS.pickups, data => {
        const entries = new Map();
        for (const entry of data.pieces) {
          if (!Number.isInteger(entry.sceneId) || entries.has(entry.sceneId)) throw new Error('Invalid scene ID');
          entries.set(entry.sceneId, asset(entry, MANIFESTS.pickups, {sceneId: entry.sceneId}));
        }
        for (const [id, entry] of entries) pickups.set(id, entry);
      }),
      read(MANIFESTS.creatures, data => {
        const entries = new Map();
        for (const entry of data.masters) {
          if (!Number.isInteger(entry.entityId) || entries.has(entry.entityId)) throw new Error('Invalid entity ID');
          entries.set(entry.entityId, asset(entry, MANIFESTS.creatures,
            {artworkCatalogEntityId: entry.entityId, rect: CONTENT_RECTS[entry.entityId],
              displayName: entry.projectOriginalChineseIdentityName}));
        }
        for (const [id, entry] of entries) creatures.set(id, entry);
      }),
      read(MANIFESTS.bubbles, data => {
        const frame = data.clips.find(entry => entry.sourceResource === 'bomb1_stand')?.frames
          .find(entry => entry.frameIndex === 0 && !entry.empty);
        bubble = asset(frame || {}, MANIFESTS.bubbles, {artworkResource: 'bomb1_stand', selectedFrameIndex: 0});
      }),
      read(MANIFESTS.flames, data => {
        // A transparent, newly painted cloud-fire burst is a generic danger-cell appearance.
        // Native flame1-9 directional/endpoint associations remain unverified and are not guessed here.
        const frame = data.resources.find(entry => entry.sourceResource === 'flame10_stand')?.frames
          .find(entry => entry.frameIndex === 0 && !entry.empty);
        blast = asset(frame || {}, MANIFESTS.flames, {artworkResource: 'flame10_stand', selectedFrameIndex: 0});
      }),
      read(MANIFESTS.states, data => {
        const frameOf = (resource, index) => data.resources.find(entry => entry.sourceResource === resource)?.frames
          .find(entry => entry.frameIndex === index && !entry.empty);
        // A static own painting for the existing shield flag. The original lookup, anchor and pace remain unknown.
        const shieldFrame = frameOf('magic3', 2);
        heldShield = asset(shieldFrame || {}, MANIFESTS.states, {artworkResource: 'magic3', selectedFrameIndex: 2});
        // Draw only a complete pair. This local cue has its own placement and duration.
        const lowerFrame = frameOf('magic40', 0), upperFrame = frameOf('magic41', 0);
        if (lowerFrame && upperFrame) {
          const lower = asset(lowerFrame, MANIFESTS.states, {artworkResource: 'magic40', selectedFrameIndex: 0});
          const upper = asset(upperFrame, MANIFESTS.states, {artworkResource: 'magic41', selectedFrameIndex: 0});
          rescueLower = lower;
          rescueUpper = upper;
        }
      }),
      read(MANIFESTS.props, data => {
        const entries = new Map();
        for (const entry of data.pieces) {
          if (!['needle', 'shield', 'bun'].includes(entry.slot) || entries.has(entry.slot)
              || entry.sceneId != null || entry.sourceEntityId != null) throw new Error('Invalid temporary prop slot');
          entries.set(entry.slot, asset(entry, MANIFESTS.props, {slot: entry.slot, sceneId: null,
            sourceEntityId: null, appearanceMapping: 'original-temporary-skin-for-technical-role'}));
        }
        for (const [slot, entry] of entries) props.set(slot, entry);
      }),
    ]).then(() => status());
    return loading;
  }
  function pickupDescriptor(pickup) {
    const typeScene = PICKUP_SCENES[pickup?.type];
    if (pickup?.sceneId !== undefined && pickup.sceneId !== null) {
      if (!Number.isInteger(pickup.sceneId) || (typeScene !== undefined && pickup.sceneId !== typeScene)) return null;
      return pickups.get(pickup.sceneId) || null;
    }
    // Account inventory itemId is deliberately not a scene-factory ID.
    return typeScene === undefined ? props.get(pickup?.type) || null : pickups.get(typeScene) || null;
  }
  function monsterDescriptor(monster, game) {
    if (!monster || typeof monster !== 'object') return null;
    const sourceId = monster?.entityId ?? monster?.sourceEntityId;
    if (sourceId !== undefined && sourceId !== null) {
      if (!Number.isInteger(sourceId)) return null;
      const selected = creatures.get(sourceId);
      return selected ? Object.freeze({asset: selected, sourceEntityId: sourceId,
        appearanceMapping: 'explicit-entity-id'}) : null;
    }
    if (game?.mapKind !== 'draft-map' || game?.mode !== 'adventure') return null;
    const preferred = game.map === 'spring-lantern-court' ? spring.get(monster.boss ? 'boss' : 'normal') : null;
    if (preferred && requestImage(preferred).ready) return Object.freeze({asset: preferred, sourceEntityId: null,
      appearanceMapping: 'spring-festival-skin-for-synthetic-draft-role'});
    const selected = creatures.get(DRAFT_SKINS[monster?.boss ? 'boss' : 'ordinary']);
    return selected ? Object.freeze({asset: selected, sourceEntityId: null,
      appearanceMapping: 'original-temporary-skin-for-synthetic-draft-role'}) : null;
  }
  function requestImage(descriptor) {
    if (!descriptor) return null;
    if (images.has(descriptor.file)) return images.get(descriptor.file);
    const entry = {ready: false, failed: false, image: null, promise: null};
    images.set(descriptor.file, entry);
    entry.promise = (async () => {
      try {
        const image = createImage();
        image.decoding = 'async'; image.src = './' + descriptor.file;
        await image.decode();
        if (image.naturalWidth !== descriptor.width || image.naturalHeight !== descriptor.height) {
          throw new Error('Decoded PNG dimensions differ from its manifest');
        }
        entry.image = image; entry.ready = true;
      } catch (error) { entry.failed = true; errors.push({file: descriptor.file, message: String(error.message || error)}); }
      return entry.ready;
    })();
    return entry;
  }
  function arrivalFrame(monster,game) {
    if (!bossArrival.length || game?.map!=='spring-lantern-court' || game.mapKind!=='draft-map'
        || game.mode!=='adventure' || game.wave!==3 || monster?.id!=='wave-3-monster-1'
        || !monster.boss || monster.entityId!=null || monster.sourceEntityId!=null) return null;
    const wave=game.events?.find(event=>event.type==='wave'&&event.wave===3);
    let elapsed=game.time-wave?.time;
    if (!Number.isFinite(elapsed) || elapsed<0) return null;
    for (const frame of bossArrival) {
      if (elapsed<frame.durationMs) return frame;
      elapsed-=frame.durationMs;
    }
    return null;
  }
  function motionFrame(monster, game, motion) {
    if (!motion || !isSpringMonster(game, monster)) return null;
    const role = monster.boss ? 'boss' : 'normal';
    for (const [stage, age] of motion.stages) {
      if (!Number.isFinite(age) || age < 0 || (stage === 'walk' && motion.reducedMotion)) continue;
      const frames = springMonsterMotions.get(role + '/' + stage);
      if (!frames) continue;
      let elapsed = age;
      for (const frame of frames) {
        if (elapsed < frame.durationMs) {
          return motion.reducedMotion ? frames[stage === 'hit' ? 0 : 1] : frame;
        }
        elapsed -= frame.durationMs;
      }
    }
    return null;
  }
  function monsterEliminationDelay(game) {
    if (!springEncounter(game)) return 0;
    const departed = new Map(game.monsters.filter(monster => !monster.alive && isSpringMonster(game, monster))
      .map(monster => [monster.id, monster]));
    let delay = 0;
    for (const event of game.events) {
      const monster = departed.get(event.monsterId);
      const age = game.time - event.time;
      if (event.type !== 'monster-defeated' || !monster || !Number.isFinite(age) || age < 0) continue;
      const frames = springMonsterMotions.get(monster.boss ? 'boss/defeat' : 'normal/defeat');
      if (frames?.every(frame => requestImage(frame).ready)) {
        const duration = frames.reduce((total, frame) => total + frame.durationMs, 0);
        delay = Math.max(delay, duration - age);
      }
    }
    return delay;
  }
  function draw(ctx, descriptor, x, y, width, height) {
    if (!descriptor) { void load(); return false; }
    if (![x, y, width, height].every(Number.isFinite) || width <= 0 || height <= 0) return false;
    const entry = requestImage(descriptor);
    if (!entry.ready) return false;
    const [sx, sy, sw, sh] = descriptor.rect, scale = Math.min(width / sw, height / sh);
    const w = sw * scale, h = sh * scale;
    ctx.drawImage(entry.image, sx, sy, sw, sh, x + (width - w) / 2, y + (height - h) / 2, w, h);
    return true;
  }
  function drawRescueCue(ctx, elapsedMs, x, y) {
    if (!Number.isFinite(elapsedMs) || elapsedMs < 0 || elapsedMs >= RESCUE_CUE_DURATION_MS) return false;
    if (![x, y].every(Number.isFinite) || !rescueLower || !rescueUpper) return false;
    const lower = requestImage(rescueLower), upper = requestImage(rescueUpper);
    if (!lower.ready || !upper.ready) return false;
    ctx.save();
    try {
      ctx.globalAlpha *= Math.min(1, 2 * (1 - elapsedMs / RESCUE_CUE_DURATION_MS));
      draw(ctx, rescueUpper, x - 48, y - 41, 96, 34);
      draw(ctx, rescueLower, x - 43, y + 13, 86, 41);
    } finally {
      ctx.restore();
    }
    return true;
  }
  async function preloadDefaults() {
    await load();
    await Promise.all([pickups.get(1), pickups.get(2), pickups.get(3), bubble, blast, heldShield,
      rescueLower, rescueUpper, ...props.values(), ...spring.values(), ...bossArrival,
      ...[...springMonsterMotions.values()].flat()]
      .filter(Boolean).map(descriptor => requestImage(descriptor).promise));
    return status();
  }
  function status() {
    return {representation: 'static-painted-client-candidates', visualAccepted: false,
      sourceTimingMs: null, pickupScenes: [...pickups.keys()], temporaryPropSlots: [...props.keys()],
      creatureEntityIds: [...creatures.keys()],
      loadedImages: [...images].filter(([, entry]) => entry.ready).map(([file]) => file), errors: [...errors]};
  }
  return Object.freeze({load, preloadDefaults, status, pickupDescriptor, monsterDescriptor, monsterEliminationDelay,
    propDescriptor: slot => props.get(slot) || null,
    bubbleDescriptor: () => bubble, blastDescriptor: () => blast,
    heldShieldDescriptor: () => heldShield,
    rescueDescriptors: () => [rescueLower, rescueUpper].filter(Boolean),
    drawRescueCue,
    drawPickup: (ctx, pickup, ...bounds) => draw(ctx, pickupDescriptor(pickup), ...bounds),
    drawProp: (ctx, slot, ...bounds) => draw(ctx, props.get(slot), ...bounds),
    drawMonster: (ctx, monster, game, x, y, width, height, motion) => {
      const arrival = monster?.alive !== false ? arrivalFrame(monster, game) : null;
      const animated = arrival || motionFrame(monster, game, motion);
      if (animated && draw(ctx, animated, x, y, width, height)) return true;
      return monster?.alive !== false && draw(ctx, monsterDescriptor(monster, game)?.asset, x, y, width, height);
    },
    drawBubble: (ctx, ...bounds) => draw(ctx, bubble, ...bounds),
    drawBlast: (ctx, ...bounds) => draw(ctx, spring.get('burst'), ...bounds) || draw(ctx, blast, ...bounds),
    drawHeldShield: (ctx, player, ...bounds) => player?.alive === true && player.shield === true
      && player.trappedUntil == null
      && (draw(ctx, spring.get('held-shield'), ...bounds) || draw(ctx, heldShield, ...bounds))});
}

let runtime = createBattleArtRuntime();
export function loadBattleArt({springFestival = false} = {}) {
  if (springFestival) runtime = createBattleArtRuntime({springFestival});
  return runtime.preloadDefaults();
}
export const drawBattlePickup = (...args) => runtime.drawPickup(...args);
export const drawBattleProp = (...args) => runtime.drawProp(...args);
export const drawBattleMonster = (...args) => runtime.drawMonster(...args);
export const springMonsterEliminationDelay = game => runtime.monsterEliminationDelay(game);
export const drawBattleBubble = (...args) => runtime.drawBubble(...args);
export const drawBattleBlast = (...args) => runtime.drawBlast(...args);
export const drawHeldShield = (...args) => runtime.drawHeldShield(...args);
export const drawRescueCue = (...args) => runtime.drawRescueCue(...args);
export const battleArtStatus = () => runtime.status();
