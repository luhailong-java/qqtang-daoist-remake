# 榫甲石蝎的两级原生动作

榫甲石蝎是《灵葫大作战》新设计的玉石机巧灵伴。固定 `config/PetCfg.ini` 将 Pet25021 的四级登记为 Model 39，七级为 Model 40。两级延续原生的地面节足步态。

| 阶段 | 原创造型与动作 | 原生回读 |
| --- | --- | --- |
| 四级 Model 39 | 低矮玉甲、短尾节和较小的分钳。腿关节依次收放，转身可见后壳与尾根。 | [站立](39/stand/contact.png) · [行走](39/walk/contact.png) |
| 七级 Model 40 | 甲背增加榫形金印，展开长尾弧与上下钳片。脚、钳及尾尖各自改变角度。 | [站立](40/stand/contact.png) · [行走](40/walk/contact.png) |

实看的项目原画包括[玉甲蝎商品卡草稿](../../items/petcards/icons/28032-jade-mechanical-scorpion-card.png)的圆润玉片、金属边和钳片材质，以及[发条灵鼠的触地动作](../../creatures/spring-native-clockwork-mouse-role107-v1/foot-contact.png)的金属节轴与地面视觉层次。固定商业登记沿用已有配置。

四条松散资源共 96 帧位，保留原生像素模式、帧位、复帧、朝向和地面位置。逐帧回读、隔离安装、重复应用和还原均通过。召唤、成长触发和实际播放节拍待实机验收。 [原画与逐帧记录](overlay/art-evidence.json) · [安装清单](overlay/manifest.json) · [隔离试装](overlay/fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-pet-growth-mortise-scorpion-v1/prepare.py --check
```
