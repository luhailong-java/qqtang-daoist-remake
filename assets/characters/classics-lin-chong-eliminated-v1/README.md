# 林冲对局淘汰四向关键帧

为道家 Q 版林冲补齐对局内的淘汰收势。四个方向都表现为一膝落地、另一只靴子支撑、头肩垂低。红缨枪仍由原战斗站姿的持枪手支撑，帽带、金纹护肩、玉腕和新春红腰带统一保留。

| 单帧 | 朝向 | 图集左上位置 |
| --- | --- | --- |
| `eliminated-e.png` | E，面朝屏幕右，枪在观者左侧 | `(0,0)` |
| `eliminated-n.png` | N，完整背面，枪在观者右侧 | `(256,0)` |
| `eliminated-w.png` | W，面朝屏幕左，枪在观者左侧 | `(0,256)` |
| `eliminated-s.png` | S，面朝观者双眼闭合，枪在观者左侧 | `(256,256)` |

单帧是 256×256 RGBA，`eliminated-atlas.png` 是 512×512 RGBA，四格保持方形画布。共用左上计量的地面轴 `(128,224)`，对应左下归一坐标 `(0.5,0.125)`。各方向另外标出该帧可见靴底支撑点，清单区分地面轴与取样位置。`master-v1.png` 保留 1254×1254 原稿，图集可以逐格回切为原字节像素。

[方向对照](direction-comparison.png) 上行是四向站姿，下行是同视角淘汰。横线标出共用地面轴。`REFERENCE_IMAGES.md` 列出逐图实际参考，原图旁保留真实提示词、图像输入、返回元数据和 SHA-256。重放导出需要 `classics-hurt-directions-v1/prepare.py` 的透明归轴方法及四张站姿，文件均登记在 `manifest.json`。

在仓库根目录通过有 Pillow 的 Python 重放验证。

```powershell
python -B assets/characters/classics-lin-chong-eliminated-v1/prepare.py --check
```

已离线核验本组透明度、实际支撑点、四向区分和图集回切。当前为每方向一张可独立使用的收势终帧，正式显示时长待接入，画面待用户目验。
