# 桃纹灵鹿的两级原生动作

桃纹灵鹿是为《灵葫大作战》绘制的原创四足灵伴。固定 `config/PetCfg.ini` 让 Pet25016、Pet25019 和 Pet25025 共用这条成长线，四级 Model 31，七级 Model 32。模型保留原生低身站走轮廓、地面位置及四向姿态。

| 阶段 | 新造型与动作 | 原生回读 |
| --- | --- | --- |
| 四级 Model 31 | 杏色短角幼鹿、桃花苞与柔软胸绒。四足通过不同相位踏地，短尾顺着步幅摆动。 | [站立](31/stand/contact.png) · [行走](31/walk/contact.png) |
| 七级 Model 32 | 成体有分枝桃花角、更长的背线、清楚的后肢关节、点状斑纹及浅玉颈铃。脚掌和角枝随动作维持原生高度。 | [站立](32/stand/contact.png) · [行走](32/walk/contact.png) |

| 项目参考 | 实际用途 |
| --- | --- |
| [庭院木鹿原画](../../maps/box/pieces/14123-deer-garden-ornament-v2.png) | 桃鹿的角尖圆度、暖木色及叶绿点缀 |
| [杏团幼犬四向动作](../spring-native-catalog-pets-junior-second-v1/17/walk/contact.png) | 地面四足落位、侧身前后腿可见时的层次分配 |

四项松散站走资源共 96 帧位。检查包括原生窗口、偏移、RGB565/A32、四向复帧、隔离安装、重复应用和还原。宠物成长及对局表现仍待实机验收。 [配置、参考与逐帧坐标](overlay/art-evidence.json) · [安装清单](overlay/manifest.json) · [隔离试装回执](overlay/fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-pet-growth-peach-deer-v1/prepare.py --check
```
