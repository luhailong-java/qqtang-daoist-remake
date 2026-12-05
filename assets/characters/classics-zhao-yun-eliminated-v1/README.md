# 赵云四向对局淘汰

赵云在对局淘汰时单膝下落，另一只靴撑地，一手执红缨枪稳住身形。沿用现有道家 Q 版赵云的白羽盔、银铠、玉饰、朱红腰结和青金披风。四个方向沿用战斗站姿的视向。

| 单帧 | 战斗视向 | 图集左上 |
| --- | --- | --- |
| [eliminated-e.png](eliminated-e.png) | E，朝屏幕右 | (0, 0) |
| [eliminated-n.png](eliminated-n.png) | N，背对观者 | (256, 0) |
| [eliminated-w.png](eliminated-w.png) | W，朝屏幕左 | (0, 256) |
| [eliminated-s.png](eliminated-s.png) | S，面朝观者 | (256, 256) |

单帧为 256 × 256 RGBA，脚底锚点按左上原点为 (128, 224)，按左下原点换算为 (0.5, 0.125)。[四格图集](eliminated-2x2.png)为 512 × 512 RGBA，按行切回原单帧。[站姿与淘汰对照](standing-and-eliminated.png)中每对左侧为已有站姿，右侧为新收势，附 64 像素缩览。

本组提供 `eliminated` 对局事件的四向收势关键帧。接入时可按角色离场前最后一次朝向取图，放在最后所在位置，显示时长由接入确认。

使用含 Pillow 的 Python 运行 `python -B assets/characters/classics-zhao-yun-eliminated-v1/prepare.py --check`，可复验原图、参考哈希、膝靴接地、透明度和图集回切。[逐图参考](REFERENCE_IMAGES.md) · [切片与坐标](manifest.json)。已做离线画面检查，待用户目验。
