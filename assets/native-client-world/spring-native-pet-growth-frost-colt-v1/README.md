# 霜纹玉驹的四级和七级原生动作

固定 `config/PetCfg.ini` 将 Pet25912 的四级、七级分别登记为 Model 123 和 124。新绘的冰玉小马从霜鬃幼驹成长为铺青玉鞍毯、佩双铃的霜纹玉驹。独立的正面、侧面、背身原画分别配准到原生画布与四蹄站走姿态。

| 阶段 | 原生动作 | 逐帧回读 |
| --- | --- | --- |
| 四级 Model 123 | 短鬃、玉珠颈结和幼蹄，四蹄轮流落位，鬃尖轻摆。 | [站立](123/stand/contact.png) · [行走](123/walk/contact.png) |
| 七级 Model 124 | 冰青长鬃、青玉鞍毯和铜铃，前后蹄角度随步幅独立变化，支撑蹄保持原生落位。 | [站立](124/stand/contact.png) · [行走](124/walk/contact.png) |

内置 ImageGen 实际传入[象牙灵马的前背原画](../spring-native-fpack129-ivory-horse-v1/ivory-horse-front-and-back-source.png)，参考正背面鬃与耳的关系，传入[云木摇马原画](../../items/surroundings/icons/3825-cloud-wood-rocking-horse.png)，参考侧向马首、鞍毯边缘及四足比例。实际输入路径、提示词及哈希见[生成回执](generation.json)和[完整提示词](prompt.txt)。[透明六视图母稿](master.png)保存在当前目录。

四项 BGRA 松散资源共 96 帧，保留原生画布、帧偏移、方向、复帧和接地窗口。原生回读、隔离安装、重复应用及逐字节恢复通过。召唤、成长切换和对局播放待实机验收。 [逐帧与配置证据](overlay/art-evidence.json) · [安装清单](overlay/manifest.json) · [试装回执](overlay/fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-pet-growth-frost-colt-v1/prepare.py --check
```
