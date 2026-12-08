# 蓝叶月鹿的四级和七级原生动作

原生 Pet25057 的四级和七级分别登记为 Model 95 与 Model 96。幼体保留低身、短足与圆叶，深紫扇尾是背向的主要识别特征。成体延长颈和腿部，上仰的蓝玉叶更大，颈环增添蓝紫毛层和暖金月扣。头叶、步态与尾部使用不同节拍。

| 阶段 | 动作用途 | 原生读回 |
| --- | --- | --- |
| 四级 Model 95 | 站立时冠叶轻摆，行进时以短步移动。 | [站立](95/stand/contact.png) · [行走](95/walk/contact.png) |
| 七级 Model 96 | 长腿拉开步幅，尖叶与月扣在对局尺寸下保持可辨。 | [站立](96/stand/contact.png) · [行走](96/walk/contact.png) |

内置 ImageGen 实际传入两张项目原画。[月芽鹿原生动作图参考四足的接地与原生视角](../spring-native-pet-growth-moonbud-deer-v1/38/walk/contact.png) · [宝蓝星屑项目原画参考蓝晶色阶和高光](../../items/footprints/icons/4722-sapphire-starbursts.png) · [透明母稿](master.png) · [生成回执](generation.json) · [实际提示词](prompt.txt)

正、东、北视角独立作画，西向沿原生镜像规则。保留每帧画布、绘制位置和复帧关系。96 个原生帧位各自保留低透明度地影，完整核对遮挡范围。隔离安装、重复应用和字节恢复已验证。原生召唤与成长切换待实机验收。[逐帧记录](overlay/art-evidence.json) · [安装清单](overlay/manifest.json) · [隔离回执](overlay/fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-pet-growth-sapphire-moondeer-v1/prepare.py --check
```
