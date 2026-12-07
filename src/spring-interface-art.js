import {CLASSIC_CHARACTER_APPEARANCES} from './classic-character-identity.js';

export const SPRING_WARDROBE_FOLDER = 'assets/ui/spring-wardrobe-portraits-v1/';
export const SPRING_WARDROBE_ART = Object.freeze(Object.fromEntries(
  Object.values(CLASSIC_CHARACTER_APPEARANCES).map(({slug})=>[slug,Object.freeze({
    jade:`assets/characters/classics-independent-battle-v1/${slug}/s.png`,
    sunset:`${SPRING_WARDROBE_FOLDER}${slug}/sunset.png`,
    moon:`${SPRING_WARDROBE_FOLDER}${slug}/moon.png`,
  })]),
));

export const SPRING_INTERFACE_ART = [
  ['spring-mode-badges-v1', 'frames', {
    classic: 'classic', brawl: 'brawl', bun: 'bun',
    soccer: 'soccer', push: 'push', adventure: 'adventure',
  }],
  ['spring-room-team-choice-v1', 'exports', {
    redTeam: 'red-vermilion-bird', blueTeam: 'blue-jade-fish', selectedTeam: 'selected-mark',
  }],
  ['spring-room-invitation-flags-v1', 'exports', {
    roomJoinable: 'joinable', roomFinished: 'finished',
  }],
  ['spring-player-readiness-v1', 'exports', {
    roomHost: 'host', roomReady: 'ready', roomNotReady: 'not-ready',
  }],
  ['spring-map-preview-states-v1', 'exports', {
    mapLoading: 'loading', mapReady: 'ready', mapFailed: 'failed',
  }],
  ['spring-network-states-v1', 'exports', {
    networkOnline: 'online', networkReconnect: 'reconnecting', networkLost: 'connection-lost',
  }],
  ['spring-sound-toggle-v1', 'exports', {
    soundOn: 'sound-on', soundMuted: 'muted',
  }],
  ['spring-wardrobe-tryon-states-v1', 'exports', {
    wardrobeInUse: 'in-use', wardrobeTryOn: 'try-on',
  }],
];

export const SPRING_INTERFACE_ICONS = Object.fromEntries(SPRING_INTERFACE_ART.flatMap(([folder, , icons]) =>
  Object.entries(icons).map(([name, file]) => [name, `${folder}/${file}`])));
