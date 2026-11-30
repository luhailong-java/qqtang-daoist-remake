import {SPRING_LANTERN_COURT} from '../src/game.js';

const maps = Object.freeze([]);
const draftMaps = Object.freeze([SPRING_LANTERN_COURT]);

export const independentMapCatalog = Object.freeze({
  defaultMap: SPRING_LANTERN_COURT.id,
  maps,
  draftMaps,
  get(id) {
    return id === SPRING_LANTERN_COURT.id ? SPRING_LANTERN_COURT : null;
  },
  getRuntime() {
    return null;
  },
  publicDirectory() {
    return {maps, draftMaps};
  },
});
