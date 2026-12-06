# 推箱火盆、晶簇、左向玉砖原生帧

已按三个图元各自的原生路径导出 14 个帧位。固定客户端的图元注册表逐项确认 `imageID`，每条路径只有 `_stand` 状态。保留地图文件的生产账中，这三个编号的直接摆放记录均为 0。[原生帧预览](native-contact.png) · [源包与帧位证据](source-geometry.json)

- **14031 推箱火盆**保留该图元的五帧尺寸、带符号偏移与地图偏移。源帧像素逐帧与宝藏火盆 10006 一致，帧 Y 偏移各大 17 像素。完整源包头不同，移植时使用推箱火盆自身的原生容器头，再逐帧装入同一套原创铜石火盆。[火盆原画和生成回执](../spring-native-treasure-brazier-v2/README.md)
- **17018 晶簇**的源 DIMG 完整字节与 8018 相同，直接复用同一套已验证原画的四帧容器，保留 17018 自己的图元与地图偏移记录。[8018 所在正式地图动画批次](../spring-native-production-motion-v1/README.md)
- **17137 左向玉砖**以历史内建生图批次的两张原创画面作明暗端点，在固定石框上逐步点亮左向箭头和三道竖纹。原生五态之间只改变新增亮纹内部的像素，外框和透明通道固定。历史回执未披露实际模型或画质，本次复用原画未调用生图 API。[历史生成回执](../animation-continuation-20261112/17137/sequence-v1.png.generation.json)

`python -B assets/maps/spring-native-production-remaining-motion-v1/prepare.py --check` 逐字节复验导出的图像和记录。具备固定参考包时加 `--verify-source` 可复核已登记路径、原生偏移、透明面积和跨路径像素复用依据。[逐帧读回数据](render-evidence.json)

三条原生路径已装入指定客户端并读回 14 个帧位。 [安装回执](installation-receipt.json)
