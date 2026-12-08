# 墨绢灯蝶的四级和七级原生动作

墨绢灯蝶为《灵葫大作战》新设计。固定 `config/PetCfg.ini` 将 Pet25023 的四级登记为 Model 45，七级登记为 Model 46。两级延续原生悬浮动作，并逐帧保留身体与地面投影的距离。

| 阶段 | 原创造型与动作 | 原生回读 |
| --- | --- | --- |
| 四级 Model 45 | 青穗小灯、两片短绢翅和软触须，侧向展翅高度和灯坠分别摆动。 | [悬停](45/stand/contact.png) · [飞行](45/walk/contact.png) |
| 七级 Model 46 | 墨紫上翅、玉绿下翅、额金环和长穗。巡游时左右翼错相收放，长穗随方向飘转。 | [悬停](46/stand/contact.png) · [飞行](46/walk/contact.png) |

实看的项目参考为[兰绢蝶翼](../../items/wing-adornments/spirit-wings-a/25-orchid-butterfly-wings.png)的双片翼、绢面反光和翼脉，以及[云灯童原画](../../characters/motion-generated/transformations/avatar-45-cloud-lantern-spirit/qa/master-ivory.jpg)的纸灯结构、青玉描边和奶白灯面。

四条站走资源共 96 个原生帧位，保留原生帧几何、像素模式、朝向索引和复帧。独立装配、重复应用及逐字节还原通过。实机召唤、成长切换与飞行节拍待验收。 [固定登记与逐帧坐标](overlay/art-evidence.json) · [安装清单](overlay/manifest.json) · [试装回执](overlay/fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-pet-growth-ink-lantern-moth-v1/prepare.py --check
```
