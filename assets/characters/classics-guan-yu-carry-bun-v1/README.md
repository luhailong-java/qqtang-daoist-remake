# 关羽四向抱包关键姿势

关羽保持原有道家 Q 版样貌，以持刀手稳住青龙刀，另一臂托住奶白色云纹包子。东、北、西、南四张均为 256 × 256 透明 RGBA。四向共用脚底地轴 `(128, 224)`，左下归一化为 `(0.5, 0.125)`。图集为 512 × 512，左上东、右上北、左下西、右下南。

| 朝向 | 抱包图 | 站姿与抱包预览 |
| --- | --- | --- |
| 东 | [PNG](carry-e.png) | [单次比较](e-pose-preview.apng) |
| 北 | [PNG](carry-n.png) | [单次比较](n-pose-preview.apng) |
| 西 | [PNG](carry-w.png) | [单次比较](w-pose-preview.apng) |
| 南 | [PNG](carry-s.png) | [单次比较](s-pose-preview.apng) |

现有 `player.carrying` 状态决定持包表现。包子已画进姿势，对采用这些图的帧应配套处理原独立包子叠图。清单中的包子、手与靴底坐标均来自可见画迹，实际装备骨点、包子的分层接入和正式步态待验。每向离线比较按 180、540、180 毫秒展示站姿、抱包、站姿，用于检查落脚与姿态切换。 [实场景 110 与 55 像素对照](scale-preview.png) · [图集](carry-atlas.png) · [切片坐标与哈希](manifest.json) · [实际参考](REFERENCE_IMAGES.md)

```sh
python -B assets/characters/classics-guan-yu-carry-bun-v1/prepare.py --check
```
