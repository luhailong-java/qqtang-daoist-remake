import {matchesClassicCharacterFrame} from './classic-character-identity.js';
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
