# 共用站走头身底层

头部用暖色打底，绘出中性的耳沿和颈侧。身层用低饱和亚麻色处理领口、衣身与褶线。原创绘制四条原生资源 `object/head/head1_stand.img`、`object/head/head1_walk.img`、`object/body/body1_stand.img` 和 `object/body/body1_walk.img`，合计 56 个帧位。逐帧保持原生画框、偏移、透明度、镜像关系与复帧。 [四方向原画预览](native-contact.png) · [原生帧窗与复用记录](render-evidence.json)

从指定客户端读取实际生效的 `.cfg` 或 `.ini` 配置，按每个方向的原生层序合成 18 个共用角色的 544 个站姿和走姿，包括 Role1 和 Role3 的附加背层站姿相位。合成透明度逐字节一致，色彩变化全部落在头身原生窗口内。Role12 的基础造型会直接显示暖色头底和亚麻内层，轮廓沿用原有形状。本机 `.artifacts/native-shared-head-body-review/` 存放 18 个角色的前后对照和逐帧数据。客户端内的运动节拍和换装时的层叠效果待实机验收。

固定包和指定客户端索引 `b89d61e1` 的副本均通过隔离安装、打包资源读回、重复安装及逐字节恢复。 [固定包夹具](shared-head-body-stock-v1/fixture-receipt.json) · [客户端副本夹具](shared-head-body-snapshot-v1/fixture-receipt.json)

```powershell
python -B assets/native-client-characters/player-pilot-v1/classics-native-shared-head-body-locomotion-v1/prepare.py --check --fixture
```
