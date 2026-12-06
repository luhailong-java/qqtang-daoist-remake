# 雪径、冰地与工坊箭头地砖

十九块原创地砖涵盖雪地砾石、青冰边角、四向雪径及工坊箭头踏板，实际用于 22 张地图。保留 40 和 80 像素原生格窗、零帧偏移、占地锚点及有符号格位。2048 的露底处沿用已经装入的 2039 原创霜地，水纹和雪岸使用同编号画稿。 [原生缩览](native-contact.png) · [布局与原画来源](source-geometry.json)

实际地图中同编号且对齐的重复边，按观察到的邻接方向做单像素铺接处理。经过原生颜色编码后重新核对这些相接边。转角图保留原画中的雪岸方向和拐角形状，整张地图风格及交叠效果待实机验收。

运行 `python -B assets/maps/spring-native-snow-terrain-continuation-v1/prepare.py --check` 比较原生导出。固定源样本可加 `--verify-source`，使用 `--verify-client-maps` 与指定根目录可核对安装目录的地图文件。

十九条地砖均已写入指定原生客户端并读回。 [安装回执](installation-receipt.json)
