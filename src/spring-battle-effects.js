const effectRoot = 'assets/effects/';
const playerCues = Object.freeze({damage: [43, -37], rescued: [95, -15], respawn: [105, 0]});
export const SPRING_BATTLE_EFFECT_MANIFESTS = Object.freeze({
  placement: effectRoot + 'spring-bubble-placement-pulse-v1/manifest.json',
  landing: effectRoot + 'spring-sky-bubble-landing-v1/manifest.json',
  kick: effectRoot + 'spring-bubble-kick-trails-v1/manifest.json',
  breakBubble: effectRoot + 'spring-bubble-break-v1/manifest.json',
  burst: effectRoot + 'spring-cloudfire-burst-v1/manifest.json',
  fire: effectRoot + 'spring-box-fire-row-v1/manifest.json',
  boxTrail: effectRoot + 'spring-box-movement-v1/manifest.json',
  crate: 'assets/maps/spring-festival-gift-crate-break-v1/manifest.json',
  bun: effectRoot + 'spring-bun-objective-cues-v1/manifest.json',
  pickup: effectRoot + 'spring-item-pickup-cues-v1/manifest.json',
  shieldOn: effectRoot + 'spring-jade-shield-activation-v1/manifest.json',
  shieldOff: effectRoot + 'spring-jade-shield-break-v1/manifest.json',
  player: effectRoot + 'spring-player-event-motion-v1/manifest.json',
});

export function battleEffectClips(group, source) {
  if (source.schemaVersion !== 1) throw new Error('Invalid Spring battle effect schema');
  if (source.clips) return source.clips;

  function clip(id, frames, {size = [256, 256], durations, anchor = [128, 128]} = {}) {
    return {id, anchor, frames: frames.map((frame, index) => ({
      file: frame.file, sha256: frame.sha256, size: frame.size ?? size,
      duration: durations?.[index] ?? frame.durationMs ?? frame.previewDurationMs,
    }))};
  }

  switch (group) {
    case 'kick':
    case 'boxTrail':
      return source.frames.map(frame => clip(
        (frame.screenDeltaXY ?? frame.movementDeltaXY).join(','), [frame], {durations: [200]},
      ));
    case 'bun':
      return source.frames.map(frame => clip(frame.event, [frame], {durations: [360]}));
    case 'pickup':
      return source.cues.map(frame => clip(frame.item, [frame], {anchor: [64, 64], durations: [380]}));
    case 'player':
      return source.events.map(event => clip(event.event, event.frames));
    case 'crate':
      return [clip(group, source.frames, {
        anchor: source.groundAnchorTopLeftPx, durations: source.previewFrameTimesMs.slice(1, 4),
      })];
    case 'shieldOn':
      return [clip(group, source.frames.slice(0, 3))];
    default:
      return [clip(group, source.frames)];
  }
}

export function createSpringBattleEffects({fetchImpl = globalThis.fetch,
  createImage = () => new globalThis.Image()} = {}) {
  const clips = new Map();
  let pending;

  async function loadGroup(group, path) {
    const response = await fetchImpl('./' + path);
    if (!response.ok) throw new Error('Could not load Spring battle effect: ' + group);
    const source = await response.json();
    const entries = battleEffectClips(group, source);
    const prefix = path.slice(0, path.lastIndexOf('/') + 1);
    const decoded = await Promise.all(entries.map(async ({id, anchor, frames}) => {
      const loaded = await Promise.all(frames.map(async ({file, size, duration}) => {
        if (typeof file !== 'string' || !file.startsWith(prefix)
            || !/^[a-z0-9-]+\.png$/.test(file.slice(prefix.length))
            || !Number.isInteger(duration) || duration < 1 || duration > 850) {
          throw new Error('Invalid Spring battle effect frame: ' + group);
        }
        const image = createImage();
        image.decoding = 'async';
        image.src = './' + file;
        await image.decode();
        const [width, height] = size;
        if (image.naturalWidth !== width || image.naturalHeight !== height
            || width !== height || ![128, 256].includes(width)) {
          throw new Error('Unexpected Spring battle effect frame size: ' + file);
        }
        return {image, width, end: duration};
      }));
      let total = 0;
      for (const frame of loaded) {
        total += frame.end;
        frame.end = total;
      }
      return [group + '/' + id, {anchor, frames: loaded, total}];
    }));
    for (const [key, clip] of decoded) clips.set(key, clip);
  }

  function load() {
    pending ??= Promise.allSettled(Object.entries(SPRING_BATTLE_EFFECT_MANIFESTS)
      .map(([group, path]) => loadGroup(group, path)));
    return pending;
  }

  function draw(ctx, group, id, age, x, y, size, {still, opacity = 1} = {}) {
    const clip = clips.get(group + '/' + id);
    if (!clip || !Number.isFinite(age) || age < 0 || age >= clip.total) return false;
    const frame = clip.frames[still] ?? clip.frames.find(item => age < item.end);
    if (!frame) return false;
    const [ax, ay] = clip.anchor;
    const scale = size / frame.width;
    ctx.save();
    try {
      ctx.globalAlpha *= opacity;
      ctx.drawImage(frame.image, x - ax * scale, y - ay * scale, size, size);
    } finally {
      ctx.restore();
    }
    return true;
  }

  function forBoard(game, reducedMotion = false) {
    const actorCues = new Map(), kicks = new Map(), groundCues = [];
    for (const event of game.events) {
      const age = game.time - event.time;
      if (!Number.isFinite(age) || age < 0 || age >= 540) continue;
      const {type, playerId} = event;
      if (type === 'bubble-placed' || type === 'sky-bubble' || type === 'box-broken'
          || type === 'box-pushed' || type === 'box-shot'
          || type === 'bun-dropped' || type === 'bun-delivered') {
        groundCues.push({event, age});
      }
      if (type === 'bubble-kicked') kicks.set(event.bombId, {...event, age});
      if (playerId && ['pickup', 'shield-broken', 'bun-taken', 'bun-returned'].includes(type)) {
        const cues = actorCues.get(playerId) ?? new Map();
        const slot = type === 'shield-broken' || event.item === 'shield' ? 'shield' : 'item';
        cues.set(slot, {...event, age});
        actorCues.set(playerId, cues);
      }
    }

    const still = index => reducedMotion ? index : undefined;
    return {
      ground(ctx) {
        for (const {event, age} of groundCues) {
          const {type, x, y} = event;
          const centerX = x * 64 + 32, centerY = y * 64 + 32;
          if (type === 'bubble-placed' || type === 'sky-bubble') {
            const group = type === 'bubble-placed' ? 'placement' : 'landing';
            draw(ctx, group, group, age, centerX, centerY, 96, {still: still(1)});
          } else if (type === 'box-broken' && game.grid[y]?.[x] === 0) {
            draw(ctx, 'crate', 'crate', age, centerX, y * 64 + 55, 64, {still: still(1)});
          } else if (type === 'bun-dropped') {
            draw(ctx, 'bun', type, age, centerX, centerY - 18, 62);
          } else if (type === 'bun-delivered') {
            const base = game.objectives[event.team];
            if (base) draw(ctx, 'bun', type, age, base.x * 64 + 32, base.y * 64 + 20, 72);
          } else if (type === 'box-shot' || type === 'box-pushed') {
            const {from, to} = event;
            const dx = to.x - from.x, dy = to.y - from.y;
            if ((dx === 0) === (dy === 0) || age >= 200) continue;
            const sx = Math.sign(dx), sy = Math.sign(dy);
            for (let step = 0; step < Math.abs(dx) + Math.abs(dy); step++) {
              draw(ctx, 'boxTrail', sx + ',' + sy, age,
                (from.x + step * sx) * 64 + 32, (from.y + step * sy) * 64 + 32, 64,
                {opacity: reducedMotion ? 1 : 1 - age / 200});
            }
          }
        }
      },
      hazard(ctx, blast) {
        const fire = blast.type === 'fire';
        const group = fire ? 'fire' : 'burst';
        const remaining = blast.expiresAt - game.time;
        if (!(remaining > 0)) return false;
        const elapsed = (fire ? 850 : 700) - remaining;
        // Keep the visible cloud across the active interval and use embers for the final 120 ms.
        const frameClock = fire ? elapsed : remaining > 120 ? Math.min(elapsed, 214) : 335 - remaining;
        return draw(ctx, group, group, frameClock,
          blast.x * 64 + 32, blast.y * 64 + 32, fire ? 64 : 84,
          {still: still(fire ? 2 : 1)});
      },
      behindBubble(ctx, bomb) {
        const kick = kicks.get(bomb.id);
        if (kick && (kick.dx === bomb.dx && kick.dy === bomb.dy)) {
          draw(ctx, 'kick', kick.dx + ',' + kick.dy, kick.age, bomb.x * 64 + 32, bomb.y * 64 + 32, 96);
        }
      },
      shield(ctx, player, x, y) {
        const cue = actorCues.get(player.id)?.get('shield');
        if (!cue || player.trappedUntil != null) return false;
        if (player.shield && cue.item === 'shield' && !reducedMotion) {
          return draw(ctx, 'shieldOn', 'shieldOn', cue.age, x, y, 108);
        }
        if (!player.shield && cue.type === 'shield-broken') {
          return draw(ctx, 'shieldOff', 'shieldOff', cue.age, x, y, 108, {still: still(1)});
        }
        return false;
      },
      player(ctx, player, cue, x, y, {compositeBubble = false} = {}) {
        const extra = actorCues.get(player.id)?.get('item');
        if (extra?.type === 'pickup') {
          draw(ctx, 'pickup', extra.item, extra.age, x, y - 54, 38,
            {opacity: reducedMotion ? 1 : Math.max(0, Math.min(1, (380 - extra.age) / 140))});
        } else if (extra) {
          draw(ctx, 'bun', extra.type, extra.age, x + 15, y - 14, 62);
        }
        if (!cue || player.trappedUntil != null) return false;
        if (cue.type === 'rescued' && !reducedMotion && !compositeBubble) {
          draw(ctx, 'breakBubble', 'breakBubble', cue.age, x, y, 94);
        }
        const [size, offset] = playerCues[cue.type];
        return draw(ctx, 'player', cue.type, cue.age, x, y + offset, size, {still: still(1)});
      },
    };
  }

  return {load, forBoard};
}
