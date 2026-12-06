# 四条共用原画的原生地图站立路径

水域 5021、练习地图 15002、通用 17080 和 17081 在固定源包中与已交付的同组图元逐字节相等。项目同编号画稿也各自共用相同原画文件。四条路径采用已经读回的原创帧，保留各自的图元编号与地图引用。 [源路径、原画及共用关系](source-geometry.json)

`python -B assets/maps/spring-native-standing-aliases-v1/prepare.py --check` 逐一复验原创导出和原生帧位。配有固定原始存档时可加 `--verify-source` 核对原始字节。

四条站立路径均已写入指定原生客户端并读回。 [安装回执](installation-receipt.json)
