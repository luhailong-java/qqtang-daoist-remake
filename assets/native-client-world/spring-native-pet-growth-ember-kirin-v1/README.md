# 丹麟火骓的四级和七级原生动作

原生 Pet25030 的四级和七级分别登记为 Model 49 与 Model 50。幼体以柿红圆鳞、微卷金角和玉铃领饰为识别特征。成体的五重鬃焰、长踝和金纹环尾进一步展开。传统描金铜釉的高光留在角、鳞缘和玉扣，角色在对局尺寸下保持清楚的前后肢。

| 阶段 | 动作用途 | 原生读回 |
| --- | --- | --- |
| 四级 Model 49 | 站立时鬃焰先回正，移动时低身抬足。 | [站立](49/stand/contact.png) · [行走](49/walk/contact.png) |
| 七级 Model 50 | 幼成两阶使用不同跨度。成体迈步时，金尾在后拍摆动。 | [站立](50/stand/contact.png) · [行走](50/walk/contact.png) |

内置 ImageGen 实际传入两张项目原画。[霜纹玉驹成体四向行动用作奔走姿态和游戏视角参考](../spring-native-pet-growth-frost-colt-v1/124/walk/contact.png) · [原创火纹用作橘红与暖金的色彩和柔边参考](../../native-client-effects/flames-own-v1/single-phase-masters/F021-v1.png) · [透明母稿](master.png) · [生成回执](generation.json) · [实际提示词](prompt.txt)

正、东、北视角独立作画，西向沿原生镜像规则。保留每帧画布、绘制位置和复帧关系。四条路径的原帧没有登记分离地影，仍依照原生几何装配。隔离安装、重复应用和字节恢复已验证。原生召唤与成长切换待实机验收。[逐帧记录](overlay/art-evidence.json) · [安装清单](overlay/manifest.json) · [隔离回执](overlay/fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-pet-growth-ember-kirin-v1/prepare.py --check
```
