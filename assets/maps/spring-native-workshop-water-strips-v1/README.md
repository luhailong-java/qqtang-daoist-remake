# 工坊顶部原生水道

图元 13054 和 13079 分别使用项目同编号的七处泡沫与五处泡沫画稿，保留原生 600×40 和 400×40 像素窗口。四张地图 `pve12_8` 至 `pve15_8` 的第 1 层依次在 x=0、600、1200 像素放置水道，共 12 个原始锚点。画稿的透明边使用已安装的原创水地砖填补，并按左右画稿的逐行水色统一调色。[原生拼接预览](workshop-water-native-contact.png) · [几何与画稿清单](source-geometry.json)

源包的帧头、零偏移及不透明像素格式均已保留。读回后，四张地图原位置的 8 个接点在边界 40 个像素上逐点一致。`python -B assets/maps/spring-native-workshop-water-strips-v1/prepare.py --check` 可重建编码及原生预览。配有固定参考包时可加 `--verify-source`，加 `--verify-client-maps <目录>` 可核对四张已安装地图的字节。原生运行观感仍待实机验收。

两条水道已装入指定客户端并读取封包位置和逐帧像素。 [安装回执](installation-receipt.json)
