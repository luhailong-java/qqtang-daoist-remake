# 诸葛亮原生四向站走

Role20 的默认发帽、脸、衣身和靴子沿用固定客户端对 `12001` 的路由。八张原生 DIMG 共 112 帧。站姿使用四向项目原画，走路使用每向两张分开的项目跑步原画及对应站姿过渡。保留原生帧窗、像素模式、顺序、方向数、偏移和复用关系。

羽扇和握持手随衣身槽。左右向的衣身窗口只有 18 像素宽，侧向羽扇也随原生比例收窄。共享 head、body、foot 和换装层级由原客户端提供。发帽和衣身已有染色层，待按新彩层复核和更新。

- 原画依据见 [四向站姿清单](../../../characters/classics-zhuge-liang-stand-directions-v1/manifest.json) 和 [四向跑步清单](../../../characters/classics-zhuge-liang-run-v1/manifest.json)。
- [四向合成预览](native-contact.png) 汇集了站姿及走路的六个原生帧位。
- [固定原包夹具回执](zhuge-locomotion-stock-v1/fixture-receipt.json) 和 [指定客户端副本夹具回执](zhuge-locomotion-live-v1/fixture-receipt.json) 记录了安装、再次安装和还原。实机、染色及换装验收待补。

在项目根目录复验固定资源包

```powershell
python -B assets/native-client-characters/player-pilot-v1/classics-zhuge-liang-native-locomotion-v1/prepare.py --check --fixture
```
