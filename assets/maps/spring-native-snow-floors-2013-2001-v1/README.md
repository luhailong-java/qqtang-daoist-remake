# 原生雪地冰面地砖 2001、2013

这两块地砖覆盖 4,875 处第 2 层冰面放置。霜纹保留圆润晶花，冰纹保留斜向冰脉和青玉色层次。两张成图均以本项目已有同编号手绘为源，截去画稿透明留边，用两像素修复重复边。原生解码后均为 40 × 40 全不透明，水平和垂直首尾像素逐个相等。 [3 × 3 实际解码铺贴](repeat-preview.png)

| 编号 | 适用位置 | 原生交付 | 同 ID 画稿和生成记录 |
| --- | --- | --- | --- |
| 2001 霜花冰面 | 17 张地图，2,151 处 | [原生解码](2001/native-00.png) · [DIMG](2001/elem1_stand.img) | [霜花画稿](../snow/pieces/2001-snow-v1.png) · [母图和实传参考记录](../snow/batch-01/sheet-v1.png.generation.json) |
| 2013 冰脉纹 | 20 张地图，2,724 处 | [原生解码](2013/native-00.png) · [DIMG](2013/elem13_stand.img) | [冰脉画稿](../snow/pieces/2013-snow-v1.png) · [母图和实传参考记录](../snow/batch-03/sheet-v1.png.generation.json) |

源注册表的图像号、图层位置、单格占地、`[0,0]` 原生偏移和 68 字节头均通过回读。实际地图和地图定义未纳入补丁。隔离测试通过预检、安装、资源解包校验、重复安装和字节级恢复。两项已装入指定的 QQTang-Local 客户端并联合复验。25 张相关地图文件、客户端程序和未纳入替换的包记录均通过字节核对。 [地图与编码证据](source-geometry.json) · [原包隔离安装回执](snow-floors-fixture-overlay-v1/fixture-receipt.json) · [实际安装和累计读回](installation-receipt.json)

在仓库根目录使用配有 Pillow 13.0 的 Python 执行 `python -B assets/maps/spring-native-snow-floors-2013-2001-v1/prepare.py --check --fixture` 可重跑验证。
