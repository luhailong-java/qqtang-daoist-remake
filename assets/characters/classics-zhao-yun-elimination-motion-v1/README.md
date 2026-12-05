# 赵云四向对局淘汰过渡

赵云在对局淘汰时先沉肩屈膝，前脚踩稳，右手用红缨枪支撑，后膝接着落地。新作四张沿用原道家 Q 版赵云的银铠、青金披风、朱砂腰结和战斗视向。

| 朝向 | 新中相 | 三相 APNG | 图集左上 |
| --- | --- | --- | --- |
| 东，面朝屏幕右 | [单帧](eliminate-mid-e.png) | [东向预览](eliminate-e-preview.apng) | (0, 0) |
| 北，背对观者 | [单帧](eliminate-mid-n.png) | [北向预览](eliminate-n-preview.apng) | (256, 0) |
| 西，面朝屏幕左 | [单帧](eliminate-mid-w.png) | [西向预览](eliminate-w-preview.apng) | (0, 256) |
| 南，面对观者 | [单帧](eliminate-mid-s.png) | [南向预览](eliminate-s-preview.apng) | (256, 256) |

新帧为 256 × 256 RGBA，[图集](elimination-mid-2x2.png)为 512 × 512 RGBA。共用脚底锚点的左上原点坐标为 (128, 224)，左下原点的归一化值为 (0.5, 0.125)。[握点与支点](support-points.png)标出实际画面各点，[清单](manifest.json)记录这些点、相对共用锚点的偏移和裁切时的定位偏移。

| 朝向 | 握枪 | 枪尾 | 支撑靴 | 后趾 |
| --- | --- | --- | --- | --- |
| E | (84, 144) | (86, 222) | (152, 221) | (75, 219) |
| N | (169, 150) | (169, 223) | (140, 222) | (98, 223) |
| W | (90, 156) | (92, 222) | (119, 222) | (158, 220) |
| S | (86, 156) | (87, 222) | (149, 222) | (112, 221) |

[三相对照](three-phase-contact.png)逐行排列旧站姿、新中相、旧单膝末帧。每向的预览分别停留 90、125、260 毫秒，播放一次。预览时序待目验。对局接入可按 `eliminated` 当时朝向取相应新帧，放到已有两端之间并沿用角色最后的格子和锚点。

从项目根目录以含 Pillow 的 Python 运行 `python -B assets/characters/classics-zhao-yun-elimination-motion-v1/prepare.py --check`，复验参考与原图哈希、透明度、接地、图集回切和四组三相动图。[逐图参考及母图](REFERENCE_IMAGES.md)。已做离线画面检查，待用户目验。
