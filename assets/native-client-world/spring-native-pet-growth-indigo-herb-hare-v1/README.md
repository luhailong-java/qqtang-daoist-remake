# 靛囊药兔的四级和七级原生动作

原生 Pet25056 的四级和七级分别登记为 Model 93 与 Model 94。四级的小兔是青白瓷胎，举着带朱绳的银杏药枝。七级背起金织药囊，深靛短披与青玉扣让它更容易从远处辨认。小兔起步时双足先动，长耳尖与药枝、药囊按各自滞后节拍向回晃。

| 阶段 | 动作用途 | 原生读回 |
| --- | --- | --- |
| 四级 Model 93 | 短步跳行，叶梗随脚步摆动。 | [站立](93/stand/contact.png) · [行走](93/walk/contact.png) |
| 七级 Model 94 | 长耳和药囊各自摆动，确保迎面与背面均看得清挂囊。 | [站立](94/stand/contact.png) · [行走](94/walk/contact.png) |

内置 ImageGen 实际传入两张项目原画。[青芽兔原生动作参考双足、正侧背视角](../spring-native-pet-growth-jade-shoot-hare-v1/74/walk/contact.png) · [冒险锦囊原画参考金织纹与束结](../spring-native-adventure-award-sack-v1/master.png) · [透明母稿](master.png) · [生成回执](generation.json) · [实际提示词](prompt.txt)

正、东、北视角独立作画，西向沿原生镜像规则。保留每帧画布、绘制位置和复帧关系。93 的帧没有独立低透明地影。94 保留原生地影的 48 个位置。隔离安装、重复应用和字节恢复已验证。原生召唤与成长切换待实机验收。[逐帧记录](overlay/art-evidence.json) · [安装清单](overlay/manifest.json) · [隔离回执](overlay/fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-pet-growth-indigo-herb-hare-v1/prepare.py --check
```
