// Local presentation slots keep their existing protocol IDs and gameplay values.
// This allocation does not assert a bridge to the native numeric RoleID table.
export const CLASSIC_CHARACTER_APPEARANCES = Object.freeze({
  maomao: Object.freeze({slug: 'guan-yu', name: '关羽', identity: '道家Q版关羽', description: '绿巾美髯、青龙偃月刀与玉葫芦，含笑守望同伴。'}),
  asha: Object.freeze({slug: 'lin-chong', name: '林冲', identity: '道家Q版林冲', description: '青灰短武袍、乌冠短髯与红缨长枪，沉稳英气的林教头。'}),
  wukong: Object.freeze({slug: 'sun-wukong', name: '孙悟空', identity: '道家Q版孙悟空', description: '金箍猴相、红巾虎裙与如意金箍棒，灵动自信的小猴王。'}),
  titan: Object.freeze({slug: 'zhao-yun', name: '赵云', identity: '道家Q版赵云', description: '银盔白缨、青蓝短甲与红缨长枪，清朗坚毅的少年武将。'}),
});

export const CLASSIC_PROFILE_PORTRAITS = Object.freeze({
  'guan-yu': Object.freeze({
    file: 'assets/characters/classics-profile-v1/guan-yu/portrait.png',
    sha256: 'd07e4f9e3a8bacb26d82cb6ae615078be362ce1dc9c80af19052fb7c7039ad47',
  }),
  'lin-chong': Object.freeze({
    file: 'assets/characters/classics-profile-v1/lin-chong/portrait.png',
    sha256: 'c66203b6b448770d1bc844338f0d469c9b140edd3979c60fed8b657ae970c987',
  }),
  'sun-wukong': Object.freeze({
    file: 'assets/characters/classics-profile-v1/sun-wukong/portrait.png',
    sha256: '2883871facd96b5dbfc85f29a8d32c50b17f5e20bf130905b581390c40c1f984',
  }),
  'zhao-yun': Object.freeze({
    file: 'assets/characters/classics-profile-v1/zhao-yun/portrait.png',
    sha256: 'b3e17f4cc52fa38255fb393fed5ed34ec70f1c9480526258d7b940383c935639',
  }),
});

export function matchesClassicCharacterFrame(localId, frame) {
  const appearance = CLASSIC_CHARACTER_APPEARANCES[localId];
  return Boolean(appearance && frame?.appearanceIdentity === appearance.slug
    && typeof frame.file === 'string' && frame.file.startsWith('assets/characters/classics-')
    && !frame.file.includes('..'));
}
