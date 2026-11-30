// Local presentation slots keep their existing protocol IDs and gameplay values.
// This allocation does not assert a bridge to the native numeric RoleID table.
export const CLASSIC_CHARACTER_APPEARANCES = Object.freeze({
  maomao: Object.freeze({slug: 'guan-yu', name: '关羽', identity: '道家Q版关羽', description: '绿巾美髯、青龙偃月刀与玉葫芦，含笑守望同伴。'}),
  asha: Object.freeze({slug: 'lin-chong', name: '林冲', identity: '道家Q版林冲', description: '青灰短武袍、乌冠短髯与红缨长枪，沉稳英气的林教头。'}),
  wukong: Object.freeze({slug: 'sun-wukong', name: '孙悟空', identity: '道家Q版孙悟空', description: '金箍猴相、红巾虎裙与如意金箍棒，灵动自信的小猴王。'}),
  titan: Object.freeze({slug: 'zhao-yun', name: '赵云', identity: '道家Q版赵云', description: '银盔白缨、青蓝短甲与红缨长枪，清朗坚毅的少年武将。'}),
});

export function matchesClassicCharacterFrame(localId, frame) {
  const appearance = CLASSIC_CHARACTER_APPEARANCES[localId];
  return Boolean(appearance && frame?.appearanceIdentity === appearance.slug
    && typeof frame.file === 'string' && frame.file.startsWith('assets/characters/classics-')
    && !frame.file.includes('..'));
}
