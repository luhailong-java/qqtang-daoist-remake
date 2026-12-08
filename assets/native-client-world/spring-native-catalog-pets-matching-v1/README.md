# 八款灵伴的四向地图姿态

这批使用八张原生模型同编号的原创库存画。正向沿用已有形象，侧方构建偏向视线，背方从源画的绒毛、火纹或果壳取样重建。对跳跃身体、叶片、火冠和耳朵分别保持居中的可见轮廓。行走相位沿用原生位置，原来的地面投影由本批另绘。

| 模型 | 现有原画 | 原生回读 |
| --- | --- | --- |
| 8 桃绒灵猪 | [原画](../../native-client-ui/extra-icons-v1/painted-cells/class-027.png) | [站立](8/stand/contact.png) · [行走](8/walk/contact.png) |
| 10 赤烛灵焰 | [原画](../../native-client-ui/extra-icons-v1/painted-cells/class-010.png) | [站立](10/stand/contact.png) · [行走](10/walk/contact.png) |
| 12 金烛灵焰 | [原画](../../native-client-ui/extra-icons-v1/painted-cells/class-013.png) | [站立](12/stand/contact.png) · [行走](12/walk/contact.png) |
| 14 青蔬灵芽 | [原画](../../native-client-ui/extra-icons-v1/painted-cells/class-015.png) | [站立](14/stand/contact.png) · [行走](14/walk/contact.png) |
| 18 金铃灵犬 | [原画](../../native-client-ui/extra-icons-v1/painted-cells/class-017.png) | [站立](18/stand/contact.png) · [行走](18/walk/contact.png) |
| 109 玉纹绒兔 | [原画](../../native-client-ui/extra-icons-v1/painted-cells/class-011.png) | [站立](109/stand/contact.png) · [行走](109/walk/contact.png) |
| 110 璎珞绒兔 | [原画](../../native-client-ui/extra-icons-v1/painted-cells/class-012.png) | [站立](110/stand/contact.png) · [行走](110/walk/contact.png) |
| 125 栗叶灵童 | [原画](../../native-client-ui/extra-icons-v1/painted-cells/class-014.png) | [站立](125/stand/contact.png) · [行走](125/walk/contact.png) |

16 条已注册的松散站走路径及 376 个原生帧位均从固定档案读取画布、方向、偏移和复帧。保留原有镜像及 RGB565/A32 和 BGRA 像素模式。模型 14 行走保留源文件 37 × 45 的声明画布。每款的实际构图用图、原画出处和宠物等级查找见证据。隔离安装、精确读回、重复安装和逐字节还原均通过。实机召唤、装备同步及跟随节拍待验收。 [类型与原画证据](overlay/art-evidence.json) · [安装清单](overlay/manifest.json) · [隔离试装](overlay/fixture-receipt.json)

在仓库根目录使用具有 Pillow 的 Python 复验。

```powershell
python -B assets/native-client-world/spring-native-catalog-pets-matching-v1/prepare.py --check
```
