# 地图摆件的原生透明轮廓配准

21 件已有原创画稿重新对齐原生站立窗口，覆盖城镇门楼、雪地景物、水域船只、猪场路牌和机关摆件等。原画主轮廓按图元占位保留，仅在配准后整理一像素内的透明边缘。 [原生缩览](native-contact.png) · [逐图原画、配准和位置](source-geometry.json)

全部产物保持原生 DIMG 帧头、尺寸和偏移。解码后用 A8 和 A32 两级检查，外框偏差控制在 1 像素内，透明像素覆盖面积偏差控制在 12% 内。独立爆毁和触发状态已列在各自的源记录中，仍待分批接入。

运行 `python -B assets/maps/spring-native-standing-prop-fit-v1/prepare.py --check` 可重建并对照文件。固定社区源包可加 `--verify-source`，使用 `--verify-client-maps` 可以复核指定目录的同名地图文件。

21 条站立资源均已写入指定原生客户端并逐项读回，相关 94 张本机地图逐一核对。 [安装回执](installation-receipt.json)
