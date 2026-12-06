# 推箱车、矿洞宝箱与公共石台破坏动画

五件图元共 14 个可见破坏帧，对应 20 张地图的 497 处正向摆位。推箱车保留单孔红板和车轮，矿洞宝箱保留金纹与粉色宝石。三件公共石台的破坏动作从原图案和配色接续。 [原生解码总览](native-contact.png)

| 图元与用途 | 逐帧文件 |
| --- | --- |
| 17100 米金方框石台 | [站姿接续](17100/die-00.png) · [方框面开裂](17100/die-01.png) · [石面与底座分离](17100/die-02.png) |
| 17102 翼形金纹石台 | [站姿接续](17102/die-00.png) · [金纹面裂开](17102/die-01.png) · [金边断角与底座破裂](17102/die-02.png) |
| 17104 青蓝尖角池 | [站姿接续](17104/die-00.png) · [池面裂开](17104/die-01.png) · [蓝色块与尖角分离](17104/die-02.png) |
| 14114 朱红单孔推箱车 | [车面上角裂散](14114/die-00.png) · [红板碎开、原孔和车轮留存](14114/die-01.png) |
| 4008 金纹宝箱 | [箱身初裂](4008/die-00.png) · [箱盖错开](4008/die-01.png) · [粉色宝石与箱盖分离](4008/die-02.png) |

[公共石台母版](commons-master.png)实际附入[三件石台的原生站姿](commons-break-owned-contact.png)。[推箱车与宝箱母版](rail-and-mine-master.png)实际附入[两件物件的原生站姿](rail-and-mine-break-owned-contact.png)。两张母版同时使用[既有破坏画面](../spring-native-tank-and-ornament-breaks-v1/native-contact.png)匹配材质和碎片节奏。[推箱车首帧修订](rail-opening-master.png)参考原画、前版母图与[现有浮雕破坏画面](../spring-native-relief-exploration-breaks-v1/native-contact.png)。 [石台生成回执](commons-master.png.generation.json) · [推箱车与宝箱生成回执](rail-and-mine-master.png.generation.json) · [首帧修订回执](rail-opening-master.png.generation.json)

每帧保留原生位置、偏移、窗口与非像素字段。三件石台的首帧复用已装入的原创站姿。A8 与 A32 可见边界误差不超过一像素，覆盖面积误差不超过 12%。 [逐帧原生窗口与地图证据](art-evidence.json)

`python -B assets/maps/spring-native-rail-relief-stone-breaks-v1/prepare.py --check --fixture` 可复验原包基线的解码、隔离安装和恢复。加 `--verify-client-maps <目录>` 可比对范围内的实际地图。 [原包基线夹具回执](rail-relief-stone-fixture-v1/fixture-receipt.json)
