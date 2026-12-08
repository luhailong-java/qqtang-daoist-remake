# 云脊青麟的四级和七级原生动作

云脊青麟为《灵葫大作战》新设计。固定 `config/PetCfg.ini` 将 Pet25029 的四级登记为 Model 47，七级登记为 Model 48。两级均按原生飞行姿态与四向位置制作。

| 阶段 | 原创造型与动作 | 原生回读 |
| --- | --- | --- |
| 四级 Model 47 | 短角、窄青鳞身、乳白鳞腹和摆动的尾鳍。青麟单独悬浮，沿原生位置保留地面投影。 | [悬停](47/stand/contact.png) · [飞行](47/walk/contact.png) |
| 七级 Model 48 | 云座、宽鳞身、金印、角髯及露爪。云座与身体共用原生图幅，飞行时蛇躯和须尾分别起伏。 | [悬停](48/stand/contact.png) · [飞行](48/walk/contact.png) |

实看的项目参考为[东方玉龙原画](../../items/petcards/icons/28041-jade-eastern-dragon-card.png)的玉鳞、乳白角和暖金胸腹，以及[瑞玉灵龙入场原画](../../items/entry-effects/world-1658/1658-auspicious-jade-dragon.png)的卷尾、螺纹和蛇躯弧度。

四条站走资源共 96 个 BGRA 帧位，保留原生帧几何、像素模式、朝向索引和复帧。独立装配、重复应用及逐字节还原通过。实机召唤、成长切换与飞行节拍待验收。 [固定登记与逐帧坐标](overlay/art-evidence.json) · [安装清单](overlay/manifest.json) · [试装回执](overlay/fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-pet-growth-cloud-spine-loong-v1/prepare.py --check
```
