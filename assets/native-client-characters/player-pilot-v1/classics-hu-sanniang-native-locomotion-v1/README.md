# 扈三娘四向站立与行走

Role18 的 `11801` 发、脸、衣、鞋、帽五层各有四向站立和行走，合计 10 条资源、140 个非空帧。金凤冠、玉石额带、墨玉甲和朱色绶带沿用项目自有母稿和已安装的结果动作。双刀的护手、刀身边和绶尾绘在衣层的原生帧窗内。 [角色绑定、图源和逐帧记录](routing-evidence.json)

保存原生 DIMG 帧窗、偏移、像素格式、重复组和左右镜像。原生解码 PNG 与安装清单逐帧绑定。`--review` 在 `.artifacts` 生成专属层与实际图层顺序的合成图，以及四向行走 APNG。实际对局播放及装备层叠待实机验收。

固定和装配包均有隔离安装、逐帧读回、重装及逐字节恢复证据。 [固定包夹具](hu-sanniang-role18-stock-v1/fixture-receipt.json) · [装配包夹具](hu-sanniang-role18-live-v1/fixture-receipt.json)

```powershell
python -B assets/native-client-characters/player-pilot-v1/classics-hu-sanniang-native-locomotion-v1/prepare.py --fixture --check
```
