# 浮雕与探险石物破坏动画

六件地图物件补齐 17 个原生破坏帧位，对应 52 张地图的 1,784 处正向摆位。普通场景的浮雕、陶罐和竹牌延续各自已接入的材质与轮廓。探险三件石物的碎片继续带着原图的花瓣、点纹或苔痕，便于玩家在原生尺寸辨认。 [原生解码总览](native-contact.png)

| 图元与用途 | 逐帧实际输出 |
| --- | --- |
| 17101 蓝星浮雕台，六角星纹从整石分为两片 | [站姿续接](17101/die-00.png) · [星纹开裂](17101/die-01.png) · [斜裂分离](17101/die-02.png) |
| 4006 玉金陶罐，顶盖弹起，绿釉罐身裂成残块 | [罐身开裂](4006/die-00.png) · [罐盖与罐壁分离](4006/die-01.png) · [碎片散开](4006/die-02.png) |
| 3018 竹纹石台，浅色正面斜裂，绿金底座接续 | [斜裂](3018/die-00.png) · [台面断为两片](3018/die-01.png) |
| 16109 探险花瓣台，浮雕花和绿色侧角逐步脱落 | [花面裂纹](16109/die-00.png) · [边角开裂](16109/die-01.png) · [花片和台身分离](16109/die-02.png) |
| 16108 探险点纹台，带有亮绿色点纹的两片石面分开 | [点纹面裂纹](16108/die-00.png) · [点纹角抬起](16108/die-01.png) · [台面和底座破裂](16108/die-02.png) |
| 16116 探险苔石墙，块石沿接缝松动，露出苔石底块 | [石缝初裂](16116/die-00.png) · [石块松动](16116/die-01.png) · [石块和底块分离](16116/die-02.png) |

[浮雕与陶罐母版](relief-master.png)实际附入[浮雕、陶罐和竹牌站姿](relief-break-owned-contact.png)。[探险石物母版](exploration-master.png)实际附入[探险三件站姿](exploration-break-owned-contact.png)。两次生成同时附入[既有破坏动画的原生解码预览](../spring-native-cloud-sculpture-breaks-v1/native-contact.png)，延续碎块的色彩和画法。两张母版旁各有完整的参考图、提示词和内置生图回执。 [浮雕生成回执](relief-master.png.generation.json) · [探险生成回执](exploration-master.png.generation.json)

导出沿用原生破坏帧的像素格式、偏移、窗口、非像素字段和帧序。透明边界误差不超过一像素，A8 与 A32 覆盖面积各自误差不超过 12%。17101 首帧与原版站姿在源数据中是同一画面，因此直接采用已接入的项目原创站姿，保持动作入口连续。 [尺寸、帧锚、透明覆盖、地图摆位](art-evidence.json)

`python -B assets/maps/spring-native-relief-exploration-breaks-v1/prepare.py --check --fixture` 可重放原包基线的解码、隔离安装、重复应用和恢复。正式集成时用 `--base-data <固定快照> --overlay relief-exploration-live-v1 --fixture --verify-client-maps <客户端目录>` 复验对应固定快照。 [原包基线夹具回执](relief-exploration-fixture-v1/fixture-receipt.json)
