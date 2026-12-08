# 莲铃童子的两级原生动作

莲铃童子是《灵葫大作战》新设计的原创灵伴。固定 `config/PetCfg.ini` 将 Pet25017 的四级登记为 Model 33，七级为 Model 34。两级分别保留原生的低身爬行和二足站走。

| 阶段 | 原创造型与动作 | 原生回读 |
| --- | --- | --- |
| 四级 Model 33 | 小叶帽、软莲布和领口小扣，前掌和后膝交替支撑，爬行时掌心向前落地。 | [停歇](33/stand/contact.png) · [爬行](33/walk/contact.png) |
| 七级 Model 34 | 莲瓣裙裾、偏结发冠和手持铜铃，双脚交替起落，铜铃随手臂摆动。 | [站立](34/stand/contact.png) · [行走](34/walk/contact.png) |

实看的项目原画包括[莲童商品卡草稿](../../items/petcards/icons/28028-lotus-baby-boy-card.png)的暖肤、深发、莲瓣及青玉色系，以及[箬鼓竹灵的四向行走](../spring-native-pet-growth-bamboo-drum-v1/29/walk/contact.png)的七级身体方向与支撑脚参考。固定商业登记沿用已有配置。

四条松散资源共 96 帧位，保留原生像素模式、帧位、复帧、朝向和地面位置。逐帧回读、隔离安装、重复应用和还原均通过。召唤、成长触发和实际播放节拍待实机验收。 [原画与逐帧记录](overlay/art-evidence.json) · [安装清单](overlay/manifest.json) · [隔离试装](overlay/fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-pet-growth-lotus-toddler-v1/prepare.py --check
```
