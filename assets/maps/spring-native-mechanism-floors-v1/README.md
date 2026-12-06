# 雕塑场与工坊地表

八种原创地表保留按方形、三角形、警戒条和 A／B 字样识别地图位置的细节，同时补齐格栅、下凹检修口和带边缘标记的工坊石地。每个编号沿用同编号原创画稿。 [原生解码预览](native-contact.png)

固定地图数据确认八个编号均只出现在地表层。每块地板保留原生 40 × 40 尺寸、1,600 个不透明像素、原位偏移与 DIMG 帧头。边缘图案按方向保留。 [源窗口与地图记录](source-geometry.json) · [交付清单](manifest.json)

从仓库根目录执行 `python -B assets/maps/spring-native-mechanism-floors-v1/prepare.py --check` 可复验原创资源。使用固定参考包时加 `--verify-source` 可复核原生规格和地图放置。

八条地表已装入指定原生客户端并逐一读回。隔离安装完整恢复了原包和索引。 [安装回执](installation-receipt.json)
