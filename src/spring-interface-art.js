export const SPRING_INTERFACE_ART = [
  ['spring-mode-badges-v1', 'frames', {
    classic: 'classic', brawl: 'brawl', bun: 'bun',
    soccer: 'soccer', push: 'push', adventure: 'adventure',
  }],
  ['spring-room-team-choice-v1', 'exports', {
    redTeam: 'red-vermilion-bird', blueTeam: 'blue-jade-fish', selectedTeam: 'selected-mark',
  }],
  ['spring-player-readiness-v1', 'exports', {
    roomHost: 'host', roomReady: 'ready', roomNotReady: 'not-ready',
  }],
  ['spring-map-preview-states-v1', 'exports', {
    mapLoading: 'loading', mapReady: 'ready', mapFailed: 'failed',
  }],
  ['spring-network-states-v1', 'exports', {
    networkOnline: 'online', networkReconnect: 'reconnecting',
  }],
  ['spring-sound-toggle-v1', 'exports', {
    soundOn: 'sound-on', soundMuted: 'muted',
  }],
];

export const SPRING_INTERFACE_ICONS = Object.fromEntries(SPRING_INTERFACE_ART.flatMap(([folder, , icons]) =>
  Object.entries(icons).map(([name, file]) => [name, `${folder}/${file}`])));
