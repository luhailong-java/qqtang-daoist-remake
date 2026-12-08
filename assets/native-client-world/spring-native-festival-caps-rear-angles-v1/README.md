# 春节帽饰的独立后视

为十四款原先暂缓的动物帽、布罩和圆盔重建背面。以同编号原创原画的绒面、丝布、甲片、耳朵与系带绘制，帽后露出帽缝、皮毛、甲片或后领，角色转身时保留可辨认的冠饰和轮廓。正面和侧向继续用同幅原创原画配准。

28 条原生站走路径共 672 个非空帧。原生挂点、帧窗、非像素字节和原有复帧、镜像关系保留。林冲、关羽和赵云通过 4,032 项原生叠放检查，Alpha 32／128 两档没有新增面部遮挡，原有帽发接触保留。已通过隔离安装、读回、重复应用和逐字节恢复。实装清单使用独立备份目录，实机穿戴和播放节拍待走查。 [部署清单](festival-caps-rear-loose-transaction-v1/manifest.json) · [试装与恢复](overlay/fixture-receipt.json) · [逐帧证据](render-evidence.json)

青云护目飞行帽的后片和米雪灵鼠绒帽的南向、北向已在后续批次完成。 [补画与叠放](../spring-native-festival-caps-direction-refinement-v1/README.md)

| 帽饰 | 使用的原创库存图 | 重建后视 | 地图站走预览 |
| --- | --- | --- | --- |
| 116 金翎雏冠 | [原画](../../items/hats/spirit-creatures-c/116-gold-chick-hood.png) | [后片](116/rear-projection.png) | [原生叠放](116/native-contact.png) |
| 191 霜耳灵狼帽 | [原画](../../items/hats/spirit-creatures-c/191-frost-wolf-hood.png) | [后片](191/rear-projection.png) | [原生叠放](191/native-contact.png) |
| 238 玉穹探行盔 | [原画](../../items/hats/ceremony-journey-e/238-ivory-jade-explorer-helmet.png) | [后片](238/rear-projection.png) | [原生叠放](238/native-contact.png) |
| 253 赤鳞蜥盔 | [原画](../../items/hats/spirit-creatures-c/253-cinnabar-dinosaur-hood.png) | [后片](253/rear-projection.png) | [原生叠放](253/native-contact.png) |
| 1084 蓝玉鲨灵盔 | [原画](../../native-client-ui/cap-extra-v1/painted-cells/class-019.png) | [后片](1084/rear-projection.png) | [原生叠放](1084/native-contact.png) |
| 1087 青羽鹦鹉头饰 | [原画](../../native-client-ui/cap-extra-v1/painted-cells/class-020.png) | [后片](1087/rear-projection.png) | [原生叠放](1087/native-contact.png) |
| 1193 绒白熊猫头套 | [原画](../../native-client-ui/cap-extra-v1/painted-cells/class-040.png) | [后片](1193/rear-projection.png) | [原生叠放](1193/native-contact.png) |
| 1243 桃豚绒帽 | [原画](../../native-client-ui/cap-extra-v1/painted-cells/class-048.png) | [后片](1243/rear-projection.png) | [原生叠放](1243/native-contact.png) |
| 1245 杏云灵犬帽 | [原画](../../native-client-ui/cap-extra-v1/painted-cells/class-356.png) | [后片](1245/rear-projection.png) | [原生叠放](1245/native-contact.png) |
| 1305 霜灰灵狼帽 | [原画](../../native-client-ui/cap-extra-v1/painted-cells/class-055.png) | [后片](1305/rear-projection.png) | [原生叠放](1305/native-contact.png) |
| 1474 桃雪双团绒帽 | [原画](../../native-client-ui/cap-extra-v1/painted-cells/class-066.png) | [后片](1474/rear-projection.png) | [原生叠放](1474/native-contact.png) |
| 1534 桃豚绒发带 | [原画](../../native-client-ui/cap-extra-v1/painted-cells/class-074.png) | [后片](1534/rear-projection.png) | [原生叠放](1534/native-contact.png) |
| 2477 桃雪灵狸帽 | [原画](../../native-client-ui/cap-extra-v1/painted-cells/class-199.png) | [后片](2477/rear-projection.png) | [原生叠放](2477/native-contact.png) |
| 4339 云牧奶牛帽 | [原画](../../native-client-ui/cap-extra-v1/painted-cells/class-330.png) | [后片](4339/rear-projection.png) | [原生叠放](4339/native-contact.png) |

从仓库根目录使用具有 Pillow 的 Python 执行复验。

```powershell
python -B assets/native-client-world/spring-native-festival-caps-rear-angles-v1/prepare.py --check --fixture
```
