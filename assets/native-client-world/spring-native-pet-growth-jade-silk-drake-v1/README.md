# 玉纱岚龙的两级原生动作

固定 `config/PetCfg.ini` 将 Pet25054 的四级登记为 Model 89、七级登记为 Model 90。原创形体从项目 [翡翠祥龙原画](../../items/entry-effects/world-1658/1658-auspicious-jade-dragon.png) 取材青玉鳞片，并以 [玉蝉翼原画](../../items/wing-adornments/spirit-wings-a/133-jade-cicada-wings.png) 的浅色翅膜和骨线作为参考。幼体有短角、青灰翅和短鳍尾。成长后展开浅金翼膜，并增加长角、翅扣、胸扣和紫铜色尾鳍。四足交替踏地，膜翼和尾段按朝向分别起落。

| 阶段 | 站立 | 行走 |
| --- | --- | --- |
| Model 89 | [四向读回](89/stand/contact.png) | [四向读回](89/walk/contact.png) |
| Model 90 | [四向读回](90/stand/contact.png) | [四向读回](90/walk/contact.png) |

四条 BGRA 资源合计 96 个声明帧。89 的站立和行走分别在 `261400` 与 `263008` 拼接同动作新绘 Model 90 的等偏移后段，保持 `527532` 与 `532112` 字节全长。四方向读回保留帧边界、挂点、镜像和地影。实机召唤、成长与播放待验收。 [原画、逐帧与尾段证据](art-evidence.json) · [固定源契约](source-contract.json) · [独立清单](manifest.json)

```powershell
python -B assets/native-client-world/spring-native-pet-growth-jade-silk-drake-v1/prepare.py --check
```
