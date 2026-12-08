# 绯铃岁果的四级和七级原生动作

原生 Pet25907 的四级和七级分别登记为 Model 113 与 Model 114。小岁果以亮柿红、杏色果面、金叶绳结和两枚纸翼识别。成体的果面增添石榴红瓣脉，双翼长出形似折纸的不同层片。斜向和背向都能看到翅根玉扣，果身保持原生宽窄与位置。

| 阶段 | 动作用途 | 原生读回 |
| --- | --- | --- |
| 四级 Model 113 | 纸翼轻折，转身时露出两侧小玉扣。 | [站立](113/stand/contact.png) · [行走](113/walk/contact.png) |
| 七级 Model 114 | 双翼沿不同拍点展开，顶端绳结缓慢回摆。 | [站立](114/stand/contact.png) · [行走](114/walk/contact.png) |

内置 ImageGen 实际传入两张项目原画。[桃灵项目原画用于果面浅杏血色和柔光](../../items/battlefield/masters/25-peach-spirit.png) · [墨灯飞蛾原生动作供折翼和对局视角参考](../spring-native-pet-growth-ink-lantern-moth-v1/46/walk/contact.png) · [透明母稿](master.png) · [生成回执](generation.json) · [实际提示词](prompt.txt)

正、东、北视角独立作画，西向沿原生镜像规则。保留每帧画布、绘制位置和复帧关系。原生资料的四条路径没有分离低透明度影层。绘制位置及动作重复关系逐帧匹配。隔离安装、重复应用和字节恢复已验证。原生召唤与成长切换待实机验收。[逐帧记录](overlay/art-evidence.json) · [安装清单](overlay/manifest.json) · [隔离回执](overlay/fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-pet-growth-crimson-wingfruit-v1/prepare.py --check
```
