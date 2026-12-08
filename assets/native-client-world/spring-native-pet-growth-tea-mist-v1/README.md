# 茶雾灵伴的四级和七级动作

茶雾灵伴是为《灵葫大作战》新设计的原创物种。固定 `config/PetCfg.ini` 将宠物类型 25014 的四级和七级登记为 27、28。两个模型均在原生位置悬浮，并在移动中起落。四级为青釉茶芽精，七级为茶灯灵炉。

| 成长阶段 | 原创造型和动作 | 原生回读 |
| --- | --- | --- |
| 四级 Model 27 | 短壶嘴、双叶茶芽和柔和青釉。巡游时茶气轻摆，身体沿原生位置浮沉。 | [悬停](27/stand/contact.png) · [巡游](27/walk/contact.png) |
| 七级 Model 28 | 青玉釉托、金茶印和悬浮茶灯。壶身保持原生低位，八角茶灯摆动并随原生高位抬升，茶气连接两处。 | [悬停](28/stand/contact.png) · [巡游](28/walk/contact.png) |

| 项目原画参考 | 实际用途 |
| --- | --- |
| [青瓷茶盏精原生四向画](../../creatures/spring-native-teacup-bronze-bell-role71-v1/teacup/native-contact.png) | 自有青釉、金边、壶面弧线和转背时的材质参考 |
| [云灯童原画预览](../../characters/motion-generated/transformations/avatar-45-cloud-lantern-spirit/qa/master-ivory.jpg) | 自有灯罩、玉色配比和米色光照参考 |

四条站走资源共 96 个帧位，保留原生画布、方向、坐标、复帧、RGB565/A32 和悬浮地影。成体茶灯及壶身的两个原生窗口分别核对，源容器与逐帧证据可复验。隔离安装、重复应用和还原通过。实际召唤、成长切换和对局播放待实机验收。 [阶段登记与画作证据](overlay/art-evidence.json) · [源契约](overlay/source-contract.json) · [安装清单](overlay/manifest.json) · [隔离试装](overlay/fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-pet-growth-tea-mist-v1/prepare.py --check
```
